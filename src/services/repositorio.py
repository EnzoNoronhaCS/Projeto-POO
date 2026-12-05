import csv
from pathlib import Path

from models.cliente import Cliente
from models.contrato import ler_data_iso
from models.contrato_mensal import ContratoMensal
from models.contrato_anual import ContratoAnual


class RepositorioCSV:
    CAMPOS_CLIENTES = ["documento", "nome", "email", "telefone"]
    CAMPOS_CONTRATOS = [
        "numero",
        "tipo",
        "documento_cliente",
        "valor_base",
        "data_inicio",
        "data_fim",
        "indice_reajuste",
        "pagamento_antecipado",
    ]
    TIPOS = {
        ContratoMensal.CODIGO: ContratoMensal,
        ContratoAnual.CODIGO: ContratoAnual,
    }

    def __init__(self, pasta):
        self.__pasta = Path(pasta)
        self.__arquivo_clientes = self.__pasta / "clientes.csv"
        self.__arquivo_contratos = self.__pasta / "contratos.csv"
        self.__erros = []

    def get_pasta(self):
        return self.__pasta

    def get_erros(self):
        return list(self.__erros)

    def possui_dados(self):
        return self.__arquivo_contratos.exists()

    def salvar(self, gerenciador):
        self.__pasta.mkdir(parents=True, exist_ok=True)
        clientes = [cliente.para_registro() for cliente in gerenciador.listar_clientes()]
        contratos = [contrato.para_registro() for contrato in gerenciador]
        self.__gravar(self.__arquivo_clientes, self.CAMPOS_CLIENTES, clientes)
        self.__gravar(self.__arquivo_contratos, self.CAMPOS_CONTRATOS, contratos)

    def carregar(self):
        self.__erros = []
        clientes = self.__carregar_clientes()
        contratos = []
        numeros = set()

        for linha, registro in self.__ler(self.__arquivo_contratos):
            try:
                contrato = self.__montar_contrato(registro, clientes)
                if contrato.get_numero() in numeros:
                    raise ValueError(f"contrato {contrato.get_numero()} repetido")
                numeros.add(contrato.get_numero())
                contratos.append(contrato)
            except KeyError as erro:
                self.__erros.append(f"contratos.csv, linha {linha}: coluna {erro} ausente")
            except ValueError as erro:
                self.__erros.append(f"contratos.csv, linha {linha}: {erro}")

        return contratos

    def __carregar_clientes(self):
        clientes = {}
        for linha, registro in self.__ler(self.__arquivo_clientes):
            try:
                cliente = Cliente(registro["nome"], registro["documento"], registro["email"], registro["telefone"])
                clientes[cliente.get_documento()] = cliente
            except KeyError as erro:
                self.__erros.append(f"clientes.csv, linha {linha}: coluna {erro} ausente")
            except ValueError as erro:
                self.__erros.append(f"clientes.csv, linha {linha}: {erro}")
        return clientes

    def __montar_contrato(self, registro, clientes):
        classe = self.TIPOS.get(registro["tipo"])
        if classe is None:
            raise ValueError(f"tipo de contrato desconhecido '{registro['tipo']}'")
        cliente = clientes.get(registro["documento_cliente"])
        if cliente is None:
            raise ValueError(f"cliente {registro['documento_cliente']} não encontrado")
        contrato = classe(
            registro["numero"],
            cliente,
            registro["valor_base"],
            ler_data_iso(registro["data_inicio"]),
            ler_data_iso(registro["data_fim"]),
            registro["indice_reajuste"],
        )
        contrato.aplicar_registro(registro)
        return contrato

    def __ler(self, arquivo):
        if not arquivo.exists():
            return []
        with open(arquivo, newline="", encoding="utf-8") as entrada:
            leitor = csv.DictReader(entrada)
            return [(leitor.line_num, registro) for registro in leitor]

    def __gravar(self, arquivo, campos, registros):
        temporario = arquivo.with_suffix(".tmp")
        with open(temporario, "w", newline="", encoding="utf-8") as saida:
            escritor = csv.DictWriter(saida, fieldnames=campos)
            escritor.writeheader()
            escritor.writerows(registros)
        temporario.replace(arquivo)

    def __str__(self):
        return f"RepositorioCSV em {self.__pasta}"
