import tkinter as tk
from tkinter import ttk

from models.alerta import Alerta
from gui.formatacao import moeda, data, situacao, percentual, NIVEIS


class JanelaDetalhes(tk.Toplevel):
    def __init__(self, master, contrato):
        super().__init__(master)
        self.__contrato = contrato
        self.title(f"Contrato {contrato.get_numero()}")
        self.resizable(False, False)
        self.transient(master)
        self.__montar()
        self.bind("<Escape>", lambda evento: self.destroy())
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def __linhas(self):
        contrato = self.__contrato
        cliente = contrato.get_cliente()
        alerta = Alerta(contrato)

        cliente_linhas = [
            ("Nome", cliente.get_nome()),
            ("CNPJ" if cliente.eh_pessoa_juridica() else "CPF", cliente.documento_formatado()),
            ("Telefone", cliente.telefone_formatado()),
            ("E-mail", cliente.get_email() or "não informado"),
        ]

        vigencia = [
            ("Tipo", contrato.tipo()),
            ("Vigência", f"{data(contrato.get_data_inicio())} a {data(contrato.get_data_fim())}"),
            ("Duração", f"{contrato.duracao_em_meses()} meses"),
            ("Situação", situacao(contrato)),
            ("Dias para vencer", str(contrato.dias_para_vencer())),
            ("Alerta", NIVEIS[alerta.get_nivel()]),
        ]

        valores = [
            ("Valor base", moeda(contrato.get_valor_base())),
            ("Índice de reajuste", percentual(contrato.get_indice_reajuste())),
            ("Reajuste acumulado", moeda(contrato.calcular_reajuste())),
            ("Valor atual", moeda(contrato.valor_atual())),
            ("Equivalente mensal", moeda(contrato.valor_mensal_equivalente())),
            ("Total do período", moeda(contrato.valor_total_do_periodo())),
        ] + contrato.detalhes_especificos()

        return [("Cliente", cliente_linhas), ("Vigência", vigencia), ("Valores", valores)]

    def __montar(self):
        corpo = ttk.Frame(self, padding=16)
        corpo.pack(fill="both", expand=True)

        ttk.Label(corpo, text=f"Contrato {self.__contrato.get_numero()}", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(corpo, text=Alerta(self.__contrato).get_mensagem(), style="Dica.TLabel", wraplength=420).pack(anchor="w", pady=(2, 12))

        for titulo, linhas in self.__linhas():
            grupo = ttk.LabelFrame(corpo, text=titulo, padding=(12, 8))
            grupo.pack(fill="x", pady=(0, 10))
            grupo.columnconfigure(0, minsize=170)
            grupo.columnconfigure(1, weight=1)
            for indice, (rotulo, valor) in enumerate(linhas):
                ttk.Label(grupo, text=rotulo, style="Dica.TLabel").grid(row=indice, column=0, sticky="w", pady=1)
                ttk.Label(grupo, text=valor).grid(row=indice, column=1, sticky="w", pady=1)

        ttk.Button(corpo, text="Fechar", command=self.destroy).pack(anchor="e", pady=(6, 0))
