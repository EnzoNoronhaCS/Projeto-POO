SITUACOES = {
    "ativo": "Ativo",
    "vencido": "Vencido",
    "nao iniciado": "Não iniciado",
}

NIVEIS = {
    "vencido": "Vencido",
    "urgente": "Urgente",
    "atencao": "Atenção",
    "informativo": "Em dia",
}


def moeda(valor):
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def data(valor):
    return valor.strftime("%d/%m/%Y")


def situacao(contrato):
    return SITUACOES.get(contrato.status(), contrato.status())


def tipo_curto(contrato):
    return contrato.tipo().replace("Contrato ", "").capitalize()


def percentual(indice):
    texto = f"{indice * 100:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{texto}%"


