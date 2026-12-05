from models.cliente import Cliente, validar_documento, validar_nome, validar_email, validar_telefone
from models.contrato import validar_numero, validar_valor, validar_data, validar_periodo, validar_indice
from models.contrato_mensal import ContratoMensal
from models.contrato_anual import ContratoAnual
from services.dados_exemplo import criar_contratos_exemplo


gerenciador = None
repositorio = None

LARGURA = 52


class OperacaoCancelada(Exception):
    pass


def titulo(texto):
    print()
    print(f"  {texto}")
    print(f"  {'─' * (LARGURA - 4)}")


def perguntar(texto, validar):
    while True:
        entrada = input(texto)
        if entrada.strip().lower() == "cancelar":
            raise OperacaoCancelada()
        try:
            return validar(entrada)
        except ValueError as erro:
            print(f"    {erro}")


def validar_numero_novo(entrada):
    numero = validar_numero(entrada)
    if gerenciador.buscar_por_numero(numero) is not None:
        raise ValueError(f"O contrato {numero} já existe")
    return numero


def validar_tipo(entrada):
    escolha = entrada.strip()
    if escolha not in ("1", "2"):
        raise ValueError("Escolha 1 ou 2")
    return escolha


def validar_indice_opcional(entrada):
    if entrada.strip() == "":
        return None
    return validar_indice(entrada)


def validar_sim_nao(entrada):
    resposta = entrada.strip().lower()
    if resposta not in ("s", "n"):
        raise ValueError("Responda s ou n")
    return resposta == "s"


def validar_dias(entrada):
    texto = entrada.strip()
    if texto == "":
        return 45
    if not texto.isdigit():
        raise ValueError("Digite um número inteiro de dias")
    return int(texto)


def salvar():
    try:
        repositorio.salvar(gerenciador)
    except OSError as erro:
        print(f"  Erro ao salvar os dados: {erro}")


def cadastrar_contrato():
    titulo("Novo contrato")
    print("  Digite 'cancelar' a qualquer momento para voltar ao menu.")
    print()

    numero = perguntar("  Número do contrato: ", validar_numero_novo)
    documento = perguntar("  CPF ou CNPJ do cliente: ", validar_documento)

    cliente = gerenciador.buscar_cliente(documento)
    cliente_novo = cliente is None

    if cliente_novo:
        nome = perguntar("  Nome: ", validar_nome)
        email = perguntar("  E-mail (opcional): ", validar_email)
        telefone = perguntar("  Telefone (opcional): ", validar_telefone)
        cliente = Cliente(nome, documento, email, telefone)
    else:
        print(f"  Cliente encontrado: {cliente.get_nome()}")

    tipo = perguntar("  Tipo [1] mensal  [2] anual: ", validar_tipo)
    valor = perguntar("  Valor base: ", validar_valor)
    data_inicio = perguntar("  Início (dd/mm/aaaa): ", validar_data)
    data_fim = perguntar("  Fim (dd/mm/aaaa): ", lambda e: validar_periodo(data_inicio, e)[1])
    indice = perguntar("  Índice de reajuste (opcional): ", validar_indice_opcional)

    if tipo == "2":
        antecipado = perguntar("  Pagamento antecipado? (s/n): ", validar_sim_nao)
        contrato = ContratoAnual(numero, cliente, valor, data_inicio, data_fim, indice, antecipado)
    else:
        contrato = ContratoMensal(numero, cliente, valor, data_inicio, data_fim, indice)

    gerenciador.adicionar(contrato)
    salvar()
    print(f"\n  Cadastrado: {contrato}")


def listar_contratos():
    if len(gerenciador) == 0:
        print("\n  Nenhum contrato cadastrado.")
        return

    titulo(f"{len(gerenciador)} contrato(s)")
    for contrato in gerenciador:
        print(f"  {contrato}")
        print(f"        {contrato.status()}, {contrato.dias_para_vencer()} dia(s)")


def detalhar_contrato():
    numero = input("  Número do contrato: ")
    contrato = gerenciador.buscar_por_numero(numero)
    if contrato is None:
        print("  Contrato não encontrado.")
        return

    cliente = contrato.get_cliente()

    titulo(f"Contrato {contrato.get_numero()}")
    print(f"  Tipo               {contrato.tipo()}")
    print(f"  Cliente            {cliente}")
    print(f"  Contato            {cliente.telefone_formatado()}")
    print(f"  E-mail             {cliente.get_email() or 'não informado'}")
    print()
    print(f"  Vigência           {contrato.get_data_inicio().strftime('%d/%m/%Y')} a {contrato.get_data_fim().strftime('%d/%m/%Y')}")
    print(f"  Duração            {contrato.duracao_em_meses()} meses")
    print(f"  Situação           {contrato.status()}")
    print(f"  Dias para vencer   {contrato.dias_para_vencer()}")
    print()
    print(f"  Valor base         R$ {contrato.get_valor_base():.2f}")
    print(f"  Reajuste           R$ {contrato.calcular_reajuste():.2f}")
    print(f"  Valor atual        R$ {contrato.valor_atual():.2f}")
    print(f"  Equiv. mensal      R$ {contrato.valor_mensal_equivalente():.2f}")


def buscar_por_cliente():
    termo = input("  Nome ou CPF/CNPJ completo: ")
    encontrados = gerenciador.buscar_por_cliente(termo)
    if not encontrados:
        print("  Nenhum contrato encontrado.")
        return

    titulo(f"{len(encontrados)} resultado(s)")
    for contrato in encontrados:
        print(f"  {contrato}")


def listar_vencendo():
    dias = perguntar("  Vencendo em quantos dias? (opcional, padrão 45): ", validar_dias)

    encontrados = gerenciador.listar_vencendo(dias)
    if not encontrados:
        print(f"  Nenhum contrato vence nos próximos {dias} dias.")
        return

    titulo(f"Vencendo em até {dias} dias")
    for contrato in encontrados:
        print(f"  {contrato.dias_para_vencer():>4} dia(s)   {contrato}")


def ver_alertas():
    alertas = gerenciador.gerar_alertas()
    if not alertas:
        print("\n  Nenhum contrato cadastrado.")
        return

    titulo(f"{len(alertas)} alerta(s)")
    for alerta in alertas:
        print(f"  {alerta}")


def renovar_contrato():
    numero = input("  Número do contrato: ")
    contrato = gerenciador.buscar_por_numero(numero)
    if contrato is None:
        print("  Contrato não encontrado.")
        return

    def validar_nova_data(entrada):
        nova = validar_data(entrada)
        if nova <= contrato.get_data_fim():
            raise ValueError("A nova data deve ser posterior ao vencimento atual")
        return nova

    print(f"  Vencimento atual: {contrato.get_data_fim().strftime('%d/%m/%Y')}")
    nova_data = perguntar("  Nova data de fim (dd/mm/aaaa): ", validar_nova_data)
    contrato.renovar(nova_data)
    salvar()
    print(f"\n  Renovado: {contrato}")


def remover_contrato():
    numero = input("  Número do contrato: ")
    removido = gerenciador.remover(numero)
    salvar()
    print(f"\n  Removido: {removido}")


def carregar_exemplos():
    adicionados = 0
    for contrato in criar_contratos_exemplo():
        if contrato.get_numero() in gerenciador:
            continue
        existente = gerenciador.buscar_cliente(contrato.get_cliente().get_documento())
        if existente is not None:
            contrato.set_cliente(existente)
        gerenciador.adicionar(contrato)
        adicionados += 1
    salvar()
    print(f"\n  {adicionados} contrato(s) de exemplo adicionados.")


def menu():
    print()
    print(f"  Gerenciador de contratos{'':>8}{len(gerenciador)} cadastrado(s)")
    print(f"  {'─' * (LARGURA - 4)}")
    print("   1   Cadastrar contrato")
    print("   2   Listar contratos")
    print("   3   Buscar contrato pelo número")
    print("   4   Buscar contratos de um cliente")
    print("   5   Contratos vencendo")
    print("   6   Ver alertas")
    print("   7   Relatório")
    print("   8   Renovar contrato")
    print("   9   Remover contrato")
    print("  10   Carregar dados de exemplo")
    print("   0   Sair")
    print()
    return input("  opção: ").strip()


def executar(gerenciador_carregado, repositorio_usado):
    global gerenciador, repositorio
    gerenciador = gerenciador_carregado
    repositorio = repositorio_usado

    for erro in repositorio.get_erros():
        print(f"  Aviso: linha ignorada ({erro})")

    acoes = {
        "1": cadastrar_contrato,
        "2": listar_contratos,
        "3": detalhar_contrato,
        "4": buscar_por_cliente,
        "5": listar_vencendo,
        "6": ver_alertas,
        "7": lambda: print(gerenciador.relatorio()),
        "8": renovar_contrato,
        "9": remover_contrato,
        "10": carregar_exemplos,
    }

    while True:
        opcao = menu()

        if opcao == "0":
            print("  Encerrando.\n")
            break

        acao = acoes.get(opcao)
        if acao is None:
            print("  Opção inválida.")
            continue

        try:
            acao()
        except OperacaoCancelada:
            print("\n  Operação cancelada.")
        except ValueError as erro:
            print(f"  Erro: {erro}")
        except Exception as erro:
            print(f"  Erro inesperado: {erro}")
