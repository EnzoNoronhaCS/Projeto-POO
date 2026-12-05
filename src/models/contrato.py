from datetime import date, datetime

from models.cliente import Cliente


def validar_numero(numero):
    numero = str(numero).strip()
    if numero == "":
        raise ValueError("Número do contrato não pode ser vazio")
    return numero


def validar_valor(valor):
    try:
        convertido = float(str(valor).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Valor do contrato deve ser numérico")
    if convertido <= 0:
        raise ValueError("Valor do contrato deve ser maior que zero")
    return convertido


def validar_data(valor):
    if isinstance(valor, date):
        return valor
    try:
        return datetime.strptime(str(valor).strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"Data inválida: '{valor}'. Use o formato dd/mm/aaaa")


def validar_periodo(data_inicio, data_fim):
    inicio = validar_data(data_inicio)
    fim = validar_data(data_fim)
    if fim <= inicio:
        raise ValueError("Data de fim deve ser posterior à data de início")
    return inicio, fim


def validar_indice(indice):
    try:
        convertido = float(str(indice).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Índice de reajuste deve ser numérico")
    if convertido < 0 or convertido > 1:
        raise ValueError("Índice de reajuste deve estar entre 0 e 1")
    return convertido


def ler_data_iso(texto):
    try:
        return date.fromisoformat(str(texto).strip())
    except ValueError:
        raise ValueError(f"Data inválida no arquivo: '{texto}'")


class Contrato:
    INDICE_PADRAO = 0.0
    CODIGO = None

    def __init__(self, numero, cliente, valor_base, data_inicio, data_fim, indice_reajuste=None):
        self.set_numero(numero)
        self.set_cliente(cliente)
        self.set_valor_base(valor_base)
        self.set_periodo(data_inicio, data_fim)
        self.set_indice_reajuste(indice_reajuste)

    def set_numero(self, numero):
        self.__numero = validar_numero(numero)

    def get_numero(self):
        return self.__numero

    def set_cliente(self, cliente):
        if not isinstance(cliente, Cliente):
            raise ValueError("Contrato precisa de um objeto Cliente válido")
        self.__cliente = cliente

    def get_cliente(self):
        return self.__cliente

    def set_valor_base(self, valor_base):
        self.__valor_base = validar_valor(valor_base)

    def get_valor_base(self):
        return self.__valor_base

    def set_indice_reajuste(self, indice):
        if indice is None:
            indice = self.INDICE_PADRAO
        self.__indice_reajuste = validar_indice(indice)

    def get_indice_reajuste(self):
        return self.__indice_reajuste

    def set_periodo(self, data_inicio, data_fim):
        self.__data_inicio, self.__data_fim = validar_periodo(data_inicio, data_fim)

    def get_data_inicio(self):
        return self.__data_inicio

    def get_data_fim(self):
        return self.__data_fim

    def dias_para_vencer(self, referencia=None):
        if referencia is None:
            referencia = date.today()
        return (self.__data_fim - referencia).days

    def esta_vencido(self, referencia=None):
        return self.dias_para_vencer(referencia) < 0

    def esta_ativo(self, referencia=None):
        if referencia is None:
            referencia = date.today()
        return self.__data_inicio <= referencia <= self.__data_fim

    def status(self, referencia=None):
        if referencia is None:
            referencia = date.today()
        if referencia < self.__data_inicio:
            return "nao iniciado"
        if referencia > self.__data_fim:
            return "vencido"
        return "ativo"

    def duracao_em_meses(self):
        anos = self.__data_fim.year - self.__data_inicio.year
        meses = self.__data_fim.month - self.__data_inicio.month
        total = anos * 12 + meses
        if self.__data_fim.day < self.__data_inicio.day:
            total -= 1
        return max(total, 0)

    def meses_decorridos(self, referencia=None):
        if referencia is None:
            referencia = date.today()
        if referencia > self.__data_fim:
            referencia = self.__data_fim
        if referencia < self.__data_inicio:
            return 0
        anos = referencia.year - self.__data_inicio.year
        meses = referencia.month - self.__data_inicio.month
        total = anos * 12 + meses
        if referencia.day < self.__data_inicio.day:
            total -= 1
        return max(total, 0)

    def ciclos_de_reajuste(self, referencia=None):
        return self.meses_decorridos(referencia) // 12

    def renovar(self, nova_data_fim):
        nova = validar_data(nova_data_fim)
        if nova <= self.__data_fim:
            raise ValueError("A renovação deve estender o contrato")
        self.__data_fim = nova

    def tipo(self):
        return "Contrato"

    def detalhes_especificos(self):
        return []

    def calcular_reajuste(self, referencia=None):
        raise NotImplementedError("Use ContratoMensal ou ContratoAnual")

    def valor_atual(self, referencia=None):
        raise NotImplementedError("Use ContratoMensal ou ContratoAnual")

    def valor_mensal_equivalente(self, referencia=None):
        raise NotImplementedError("Use ContratoMensal ou ContratoAnual")

    def para_registro(self):
        return {
            "numero": self.__numero,
            "tipo": self.CODIGO,
            "documento_cliente": self.__cliente.get_documento(),
            "valor_base": f"{self.__valor_base:.2f}",
            "data_inicio": self.__data_inicio.isoformat(),
            "data_fim": self.__data_fim.isoformat(),
            "indice_reajuste": f"{self.__indice_reajuste:.4f}",
            "pagamento_antecipado": "",
        }

    def aplicar_registro(self, registro):
        pass

    def __eq__(self, outro):
        if not isinstance(outro, Contrato):
            return False
        return self.__numero == outro.get_numero()

    def __hash__(self):
        return hash(self.__numero)

    def __str__(self):
        inicio = self.__data_inicio.strftime("%d/%m/%Y")
        fim = self.__data_fim.strftime("%d/%m/%Y")
        return f"[{self.__numero}] {self.tipo()} | {self.__cliente.get_nome()} | {inicio} a {fim} | R$ {self.__valor_base:.2f}"

    def __repr__(self):
        return self.__str__()
