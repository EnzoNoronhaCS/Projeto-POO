import tkinter as tk
from tkinter import ttk

from models.cliente import Cliente, validar_documento, validar_nome, validar_email, validar_telefone
from models.contrato import validar_numero, validar_valor, validar_data, validar_periodo, validar_indice
from models.contrato_mensal import ContratoMensal
from models.contrato_anual import ContratoAnual
from gui.formatacao import percentual


class FormularioContrato(tk.Toplevel):
    CAMPOS_CONTRATO = [
        ("numero", "Número do contrato", ""),
        ("valor", "Valor base (R$)", ""),
        ("inicio", "Início da vigência", "dd/mm/aaaa"),
        ("fim", "Fim da vigência", "dd/mm/aaaa"),
        ("indice", "Índice de reajuste (%)", ""),
    ]
    CAMPOS_CLIENTE = [
        ("documento", "CPF ou CNPJ", "somente números ou formatado"),
        ("nome", "Nome", ""),
        ("email", "E-mail", "opcional"),
        ("telefone", "Telefone", "opcional"),
    ]
    CAMPOS_DO_CLIENTE = ("nome", "email", "telefone")

    def __init__(self, master, gerenciador):
        super().__init__(master)
        self.__gerenciador = gerenciador
        self.__resultado = None
        self.__cliente_existente = None
        self.__variaveis = {}
        self.__entradas = {}
        self.__mensagens = {}
        self.__tipo = tk.StringVar(value=ContratoMensal.CODIGO)
        self.__antecipado = tk.BooleanVar(value=False)
        self.__aviso_cliente = tk.StringVar()

        self.title("Novo contrato")
        self.resizable(False, False)
        self.transient(master)

        self.__montar()
        self.__ao_mudar_tipo()

        self.bind("<Return>", lambda evento: self.__salvar())
        self.bind("<Escape>", lambda evento: self.destroy())
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.update_idletasks()
        self.__centralizar(master)
        self.grab_set()
        self.__entradas["numero"].focus_set()

    def get_resultado(self):
        return self.__resultado

    def __montar(self):
        corpo = ttk.Frame(self, padding=16)
        corpo.pack(fill="both", expand=True)

        contrato = ttk.LabelFrame(corpo, text="Contrato", padding=12)
        contrato.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        cliente = ttk.LabelFrame(corpo, text="Cliente", padding=12)
        cliente.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        linha = 0
        ttk.Label(contrato, text="Tipo").grid(row=linha, column=0, sticky="w")
        tipos = ttk.Frame(contrato)
        tipos.grid(row=linha, column=1, sticky="w", pady=(0, 6))
        ttk.Radiobutton(tipos, text="Mensal", value=ContratoMensal.CODIGO, variable=self.__tipo, command=self.__ao_mudar_tipo).pack(side="left")
        ttk.Radiobutton(tipos, text="Anual", value=ContratoAnual.CODIGO, variable=self.__tipo, command=self.__ao_mudar_tipo).pack(side="left", padx=(12, 0))
        linha += 1

        for chave, rotulo, dica in self.CAMPOS_CONTRATO:
            linha = self.__criar_campo(contrato, linha, chave, rotulo, dica)

        self.__caixa_antecipado = ttk.Checkbutton(contrato, text="Pagamento antecipado (10% de desconto)", variable=self.__antecipado)
        self.__caixa_antecipado.grid(row=linha, column=0, columnspan=2, sticky="w", pady=(8, 0))

        linha = 0
        for chave, rotulo, dica in self.CAMPOS_CLIENTE:
            linha = self.__criar_campo(cliente, linha, chave, rotulo, dica)
        ttk.Label(cliente, textvariable=self.__aviso_cliente, style="Aviso.TLabel", wraplength=260).grid(row=linha, column=0, columnspan=2, sticky="w", pady=(4, 0))

        botoes = ttk.Frame(corpo)
        botoes.grid(row=1, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(botoes, text="Cancelar", command=self.destroy).pack(side="right")
        ttk.Button(botoes, text="Salvar contrato", style="Primario.TButton", command=self.__salvar).pack(side="right", padx=(0, 8))

    def __criar_campo(self, pai, linha, chave, rotulo, dica):
        variavel = tk.StringVar()
        ttk.Label(pai, text=rotulo).grid(row=linha, column=0, sticky="w", padx=(0, 12))
        entrada = ttk.Entry(pai, textvariable=variavel, width=28)
        entrada.grid(row=linha, column=1, sticky="we")
        entrada.bind("<FocusOut>", lambda evento: self.__validar_campo(chave))
        variavel.trace_add("write", lambda *args: self.__limpar_erro(chave))
        mensagem = ttk.Label(pai, text=dica, style="Dica.TLabel", wraplength=270)
        mensagem.grid(row=linha + 1, column=1, sticky="w", pady=(0, 6))

        self.__variaveis[chave] = variavel
        self.__entradas[chave] = entrada
        self.__mensagens[chave] = (mensagem, dica)
        return linha + 2

    def __ao_mudar_tipo(self):
        anual = self.__tipo.get() == ContratoAnual.CODIGO
        padrao = ContratoAnual.INDICE_PADRAO if anual else ContratoMensal.INDICE_PADRAO
        forma = "juros compostos" if anual else "juros simples"
        mensagem, dica = self.__mensagens["indice"]
        dica = f"Vazio usa o padrão: {percentual(padrao)} a cada 12 meses, {forma}"
        self.__mensagens["indice"] = (mensagem, dica)
        if str(mensagem.cget("style")) == "Dica.TLabel":
            mensagem.configure(text=dica)
        if anual:
            self.__caixa_antecipado.state(["!disabled"])
        else:
            self.__antecipado.set(False)
            self.__caixa_antecipado.state(["disabled"])

    def __texto(self, chave):
        return self.__variaveis[chave].get().strip()

    def __validar_numero(self):
        numero = validar_numero(self.__texto("numero"))
        if self.__gerenciador.buscar_por_numero(numero) is not None:
            raise ValueError(f"Já existe um contrato com o número {numero}")
        return numero

    def __validar_fim(self):
        fim = validar_data(self.__texto("fim"))
        try:
            inicio = validar_data(self.__texto("inicio"))
        except ValueError:
            return fim
        return validar_periodo(inicio, fim)[1]

    def __validar_indice(self):
        texto = self.__texto("indice").replace("%", "").replace(",", ".")
        if texto == "":
            return None
        try:
            percentual_digitado = float(texto)
        except ValueError:
            raise ValueError("Índice deve ser um número, como 5 ou 4,5")
        return validar_indice(percentual_digitado / 100)

    def __validar_documento(self):
        try:
            documento = validar_documento(self.__texto("documento"))
        except ValueError:
            self.__aplicar_cliente_existente(None)
            raise
        self.__aplicar_cliente_existente(self.__gerenciador.buscar_cliente(documento))
        return documento

    def __validadores(self):
        return {
            "numero": self.__validar_numero,
            "valor": lambda: validar_valor(self.__texto("valor")),
            "inicio": lambda: validar_data(self.__texto("inicio")),
            "fim": self.__validar_fim,
            "indice": self.__validar_indice,
            "documento": self.__validar_documento,
            "nome": lambda: validar_nome(self.__texto("nome")),
            "email": lambda: validar_email(self.__texto("email")),
            "telefone": lambda: validar_telefone(self.__texto("telefone")),
        }

    def __validar_campo(self, chave):
        if chave in self.CAMPOS_DO_CLIENTE and self.__cliente_existente is not None:
            self.__limpar_erro(chave)
            return True, None
        try:
            valor = self.__validadores()[chave]()
        except ValueError as erro:
            self.__mostrar_erro(chave, str(erro))
            return False, None
        self.__limpar_erro(chave)
        return True, valor

    def __mostrar_erro(self, chave, texto):
        mensagem, dica = self.__mensagens[chave]
        mensagem.configure(text=texto, style="Erro.TLabel")

    def __limpar_erro(self, chave):
        mensagem, dica = self.__mensagens[chave]
        mensagem.configure(text=dica, style="Dica.TLabel")

    def __aplicar_cliente_existente(self, cliente):
        anterior = self.__cliente_existente
        self.__cliente_existente = cliente
        if cliente is None:
            self.__aviso_cliente.set("")
            for chave in self.CAMPOS_DO_CLIENTE:
                self.__entradas[chave].state(["!disabled"])
                if anterior is not None:
                    self.__variaveis[chave].set("")
            return
        self.__variaveis["nome"].set(cliente.get_nome())
        self.__variaveis["email"].set(cliente.get_email())
        self.__variaveis["telefone"].set(cliente.get_telefone())
        for chave in self.CAMPOS_DO_CLIENTE:
            self.__entradas[chave].state(["disabled"])
            self.__limpar_erro(chave)
        self.__aviso_cliente.set("Cliente já cadastrado. O contrato será vinculado a ele.")

    def __salvar(self):
        valores = {}
        primeiro_erro = None
        for chave in ("numero", "valor", "inicio", "fim", "indice", "documento", "nome", "email", "telefone"):
            valido, valor = self.__validar_campo(chave)
            valores[chave] = valor
            if not valido and primeiro_erro is None:
                primeiro_erro = chave

        if primeiro_erro is not None:
            self.__entradas[primeiro_erro].focus_set()
            return

        cliente = self.__cliente_existente
        if cliente is None:
            cliente = Cliente(valores["nome"], valores["documento"], valores["email"], valores["telefone"])

        if self.__tipo.get() == ContratoAnual.CODIGO:
            contrato = ContratoAnual(valores["numero"], cliente, valores["valor"], valores["inicio"], valores["fim"], valores["indice"], self.__antecipado.get())
        else:
            contrato = ContratoMensal(valores["numero"], cliente, valores["valor"], valores["inicio"], valores["fim"], valores["indice"])

        self.__resultado = contrato
        self.destroy()

    def __centralizar(self, master):
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
