from datetime import date, timedelta

from models.cliente import Cliente
from models.contrato_mensal import ContratoMensal
from models.contrato_anual import ContratoAnual


def criar_contratos_exemplo(hoje=None):
    if hoje is None:
        hoje = date.today()

    grafica = Cliente("Grafica Ponto Certo LTDA", "12345678000190", "contato@pontocerto.com", "6133334444")
    joao = Cliente("Joao da Silva", "12345678901", "joao@email.com", "61999998888")
    mercado = Cliente("Mercado Central ME", "98765432000110", "financeiro@central.com", "61988887777")
    ana = Cliente("Ana Beatriz Moreira", "32165498702", "ana.moreira@email.com", "61977776666")
    aurora = Cliente("Transportes Aurora LTDA", "45678912000133", "contratos@aurora.com", "6132225555")
    clinica = Cliente("Clinica Vida Plena ME", "78945612000144", "adm@vidaplena.com", "61966665555")

    return [
        ContratoMensal("001", grafica, 3500.00, hoje - timedelta(days=400), hoje + timedelta(days=10)),
        ContratoMensal("002", joao, 890.50, hoje - timedelta(days=60), hoje + timedelta(days=300)),
        ContratoAnual("003", mercado, 24000.00, hoje - timedelta(days=800), hoje + timedelta(days=30), None, True),
        ContratoAnual("004", grafica, 15000.00, hoje - timedelta(days=500), hoje - timedelta(days=20)),
        ContratoMensal("005", ana, 1200.00, hoje - timedelta(days=200), hoje + timedelta(days=5)),
        ContratoAnual("006", aurora, 48000.00, hoje - timedelta(days=1100), hoje + timedelta(days=40)),
        ContratoMensal("007", clinica, 2750.00, hoje + timedelta(days=15), hoje + timedelta(days=560)),
        ContratoMensal("008", mercado, 640.00, hoje - timedelta(days=450), hoje - timedelta(days=90)),
    ]
