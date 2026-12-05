import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from models.alerta import Alerta
from models.contrato import validar_data
from services.dados_exemplo import criar_contratos_exemplo
from gui.formulario_contrato import FormularioContrato
from gui.janela_detalhes import JanelaDetalhes
from gui.formatacao import moeda, data, situacao, tipo_curto, NIVEIS


class JanelaPrincipal(tk.Tk):
    FILTROS = ("Todos", "Ativos", "Vencendo em 45 dias", "Vencidos", "Não iniciados")
    CORES_NIVEIS = {
        "vencido": "#f6d5d5",
        "urgente": "#fbe1c8",
        "atencao": "#fbf0c4",
        "informativo": "#ffffff",
    }
    COLUNAS_CONTRATOS = (
        ("numero", "Número", 80, "center"),
        ("tipo", "Tipo", 80, "center"),
        ("cliente", "Cliente", 240, "w"),
        ("inicio", "Início", 95, "center"),
        ("fim", "Fim", 95, "center"),
        ("situacao", "Situação", 100, "center"),
        ("dias", "Dias p/ vencer", 105, "center"),
        ("valor", "Valor atual", 125, "e"),
    )
    COLUNAS_ALERTAS = (
        ("nivel", "Nível", 90, "center"),
        ("numero", "Contrato", 80, "center"),
        ("cliente", "Cliente", 230, "w"),
        ("mensagem", "Mensagem", 520, "w"),
    )

    def __init__(self, gerenciador, repositorio):
        super().__init__()
        self.__gerenciador = gerenciador
        self.__repositorio = repositorio
        self.__busca = tk.StringVar()
        self.__filtro = tk.StringVar(value=self.FILTROS[0])
        self.__status = tk.StringVar()
        self.__indicadores = {}

        self.title("Gerenciador de Contratos")
        self.geometry("1060x620")
        self.minsize(900, 520)

        self.__configurar_estilo()
        self.__montar_menu()
        self.__montar()

        self.__busca.trace_add("write", lambda *args: self.__atualizar_contratos())
        self.bind("<Control-n>", lambda evento: self.__novo_contrato())

        self.atualizar()
        self.after(200, self.__avisar_erros_de_carga)

    def __configurar_estilo(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        fonte = ("Segoe UI", 10)
        estilo.configure(".", font=fonte)
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 15, "bold"))
        estilo.configure("Subtitulo.TLabel", font=("Segoe UI", 10), foreground="#5f6368")
        estilo.configure("Dica.TLabel", font=("Segoe UI", 9), foreground="#5f6368")
        estilo.configure("Erro.TLabel", font=("Segoe UI", 9), foreground="#b3261e")
        estilo.configure("Aviso.TLabel", font=("Segoe UI", 9), foreground="#1a5e9a")
        estilo.configure("Indicador.TLabel", font=("Segoe UI", 18, "bold"))
        estilo.configure("Rotulo.TLabel", font=("Segoe UI", 9), foreground="#5f6368")
        estilo.configure("Primario.TButton", font=("Segoe UI", 10, "bold"))
        estilo.configure("Treeview", rowheight=26)
        estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        estilo.map("Treeview", background=[("selected", "#2f5d8a")], foreground=[("selected", "#ffffff")])

    def __montar_menu(self):
        barra = tk.Menu(self)
        arquivo = tk.Menu(barra, tearoff=False)
        arquivo.add_command(label="Novo contrato", accelerator="Ctrl+N", command=self.__novo_contrato)
        arquivo.add_command(label="Carregar dados de exemplo", command=self.__carregar_exemplos)
        arquivo.add_separator()
        arquivo.add_command(label="Sair", command=self.destroy)
        barra.add_cascade(label="Arquivo", menu=arquivo)
        self.config(menu=barra)

    def __montar(self):
        cabecalho = ttk.Frame(self, padding=(16, 12, 16, 4))
        cabecalho.pack(fill="x")
        ttk.Label(cabecalho, text="Gerenciador de Contratos", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(cabecalho, text="Cadastro, reajuste e acompanhamento de vencimentos", style="Subtitulo.TLabel").pack(anchor="w")

        self.__abas = ttk.Notebook(self)
        self.__abas.pack(fill="both", expand=True, padx=16, pady=8)
        self.__abas.add(self.__montar_aba_contratos(), text="  Contratos  ")
        self.__abas.add(self.__montar_aba_alertas(), text="  Alertas  ")
        self.__abas.add(self.__montar_aba_relatorio(), text="  Relatório  ")

        rodape = ttk.Frame(self, padding=(16, 0, 16, 10))
        rodape.pack(fill="x")
        ttk.Label(rodape, textvariable=self.__status, style="Dica.TLabel").pack(anchor="w")

    def __criar_tabela(self, pai, colunas):
        moldura = ttk.Frame(pai)
        tabela = ttk.Treeview(moldura, columns=[chave for chave, *resto in colunas], show="headings", selectmode="browse")
        for chave, titulo, largura, alinhamento in colunas:
            tabela.heading(chave, text=titulo, anchor=alinhamento if alinhamento != "e" else "e")
            tabela.column(chave, width=largura, anchor=alinhamento, stretch=chave in ("cliente", "mensagem"))
        for nivel, cor in self.CORES_NIVEIS.items():
            tabela.tag_configure(nivel, background=cor)
        rolagem = ttk.Scrollbar(moldura, orient="vertical", command=tabela.yview)
        tabela.configure(yscrollcommand=rolagem.set)
        tabela.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")
        return moldura, tabela

    def __montar_aba_contratos(self):
        aba = ttk.Frame(self.__abas, padding=12)

        acoes = ttk.Frame(aba)
        acoes.pack(fill="x", pady=(0, 8))
        ttk.Button(acoes, text="Novo contrato", style="Primario.TButton", command=self.__novo_contrato).pack(side="left")
        ttk.Button(acoes, text="Detalhes", command=self.__abrir_detalhes).pack(side="left", padx=(6, 0))
        ttk.Button(acoes, text="Renovar", command=self.__renovar_contrato).pack(side="left", padx=(6, 0))
        ttk.Button(acoes, text="Remover", command=self.__remover_contrato).pack(side="left", padx=(6, 0))
        ttk.Button(acoes, text="Carregar exemplos", command=self.__carregar_exemplos).pack(side="right")

        filtros = ttk.Frame(aba)
        filtros.pack(fill="x", pady=(0, 10))
        ttk.Label(filtros, text="Buscar").pack(side="left")
        ttk.Entry(filtros, textvariable=self.__busca, width=30).pack(side="left", padx=(6, 16))
        ttk.Label(filtros, text="Mostrar").pack(side="left")
        filtro = ttk.Combobox(filtros, textvariable=self.__filtro, values=self.FILTROS, state="readonly", width=20)
        filtro.pack(side="left", padx=(6, 0))
        filtro.bind("<<ComboboxSelected>>", lambda evento: self.__atualizar_contratos())

        moldura, self.__tabela_contratos = self.__criar_tabela(aba, self.COLUNAS_CONTRATOS)
        moldura.pack(fill="both", expand=True)
        self.__tabela_contratos.bind("<Double-1>", lambda evento: self.__abrir_detalhes())
        self.__tabela_contratos.bind("<Delete>", lambda evento: self.__remover_contrato())

        legenda = ttk.Frame(aba)
        legenda.pack(fill="x", pady=(8, 0))
        for nivel in ("vencido", "urgente", "atencao"):
            tk.Label(legenda, width=2, background=self.CORES_NIVEIS[nivel], relief="solid", borderwidth=1).pack(side="left")
            ttk.Label(legenda, text=NIVEIS[nivel], style="Dica.TLabel").pack(side="left", padx=(4, 14))
        ttk.Label(legenda, text="Duplo clique abre os detalhes", style="Dica.TLabel").pack(side="right")
        return aba

    def __montar_aba_alertas(self):
        aba = ttk.Frame(self.__abas, padding=12)
        ttk.Label(aba, text="Ordenados por gravidade: vencidos primeiro, depois os mais próximos do vencimento.", style="Dica.TLabel").pack(anchor="w", pady=(0, 8))
        moldura, self.__tabela_alertas = self.__criar_tabela(aba, self.COLUNAS_ALERTAS)
        moldura.pack(fill="both", expand=True)
        return aba

    def __montar_aba_relatorio(self):
        aba = ttk.Frame(self.__abas, padding=12)

        cartoes = ttk.Frame(aba)
        cartoes.pack(fill="x")
        indicadores = (
            ("total", "Contratos"),
            ("ativos", "Ativos"),
            ("vencidos", "Vencidos"),
            ("faturamento", "Faturamento mensal previsto"),
        )
        for coluna, (chave, rotulo) in enumerate(indicadores):
            cartao = ttk.LabelFrame(cartoes, padding=(14, 8))
            cartao.grid(row=0, column=coluna, sticky="nsew", padx=(0 if coluna == 0 else 10, 0))
            cartoes.columnconfigure(coluna, weight=1)
            variavel = tk.StringVar(value="-")
            ttk.Label(cartao, textvariable=variavel, style="Indicador.TLabel").pack(anchor="w")
            ttk.Label(cartao, text=rotulo, style="Rotulo.TLabel").pack(anchor="w")
            self.__indicadores[chave] = variavel

        resumo = ttk.LabelFrame(aba, text="Resumo", padding=12)
        resumo.pack(fill="x", pady=(14, 0))
        self.__resumo = tk.StringVar()
        ttk.Label(resumo, textvariable=self.__resumo, justify="left").pack(anchor="w")

        pendencias = ttk.LabelFrame(aba, text="Pendências que exigem ação", padding=12)
        pendencias.pack(fill="both", expand=True, pady=(14, 0))
        self.__lista_pendencias = tk.Listbox(pendencias, borderwidth=0, highlightthickness=0, activestyle="none", font=("Segoe UI", 10))
        self.__lista_pendencias.pack(fill="both", expand=True)
        return aba

    def atualizar(self):
        self.__atualizar_contratos()
        self.__atualizar_alertas()
        self.__atualizar_relatorio()
        if len(self.__gerenciador) == 0:
            self.__status.set("Nenhum contrato cadastrado. Use Novo contrato ou Carregar exemplos.")
            return
        clientes = len(self.__gerenciador.listar_clientes())
        self.__status.set(f"{len(self.__gerenciador)} contrato(s), {clientes} cliente(s). Dados salvos em {self.__repositorio.get_pasta()}")

    def __contratos_visiveis(self):
        filtro = self.__filtro.get()
        if filtro == "Ativos":
            contratos = self.__gerenciador.listar_ativos()
        elif filtro == "Vencendo em 45 dias":
            contratos = self.__gerenciador.listar_vencendo(45)
        elif filtro == "Vencidos":
            contratos = self.__gerenciador.listar_vencidos()
        elif filtro == "Não iniciados":
            contratos = [c for c in self.__gerenciador if c.status() == "nao iniciado"]
        else:
            contratos = self.__gerenciador.listar_todos()

        termo = self.__busca.get().strip().lower()
        if termo == "":
            return contratos
        digitos = "".join(c for c in termo if c.isdigit())
        return [
            c for c in contratos
            if termo in c.get_numero().lower()
            or termo in c.get_cliente().get_nome().lower()
            or (len(digitos) >= 11 and digitos == c.get_cliente().get_documento())
        ]

    def __atualizar_contratos(self):
        tabela = self.__tabela_contratos
        selecionado = tabela.selection()
        tabela.delete(*tabela.get_children())
        for contrato in self.__contratos_visiveis():
            tabela.insert("", "end", iid=contrato.get_numero(), tags=(Alerta(contrato).get_nivel(),), values=(
                contrato.get_numero(),
                tipo_curto(contrato),
                contrato.get_cliente().get_nome(),
                data(contrato.get_data_inicio()),
                data(contrato.get_data_fim()),
                situacao(contrato),
                contrato.dias_para_vencer(),
                moeda(contrato.valor_atual()),
            ))
        if selecionado and tabela.exists(selecionado[0]):
            tabela.selection_set(selecionado[0])

    def __atualizar_alertas(self):
        tabela = self.__tabela_alertas
        tabela.delete(*tabela.get_children())
        for alerta in self.__gerenciador.gerar_alertas():
            contrato = alerta.get_contrato()
            tabela.insert("", "end", tags=(alerta.get_nivel(),), values=(
                NIVEIS[alerta.get_nivel()],
                contrato.get_numero(),
                contrato.get_cliente().get_nome(),
                alerta.get_mensagem(),
            ))

    def __atualizar_relatorio(self):
        gerenciador = self.__gerenciador
        self.__indicadores["total"].set(str(len(gerenciador)))
        self.__indicadores["ativos"].set(str(len(gerenciador.listar_ativos())))
        self.__indicadores["vencidos"].set(str(len(gerenciador.listar_vencidos())))
        self.__indicadores["faturamento"].set(moeda(gerenciador.faturamento_mensal_previsto()))

        linhas = []
        for tipo, quantidade in gerenciador.total_por_tipo().items():
            linhas.append(f"{tipo}: {quantidade}")
        destaque = gerenciador.cliente_com_mais_contratos()
        if destaque is not None:
            linhas.append(f"Cliente com mais contratos: {destaque[0].get_nome()} ({destaque[1]})")
        self.__resumo.set("\n".join(linhas) if linhas else "Nenhum contrato cadastrado.")

        self.__lista_pendencias.delete(0, "end")
        pendentes = gerenciador.alertas_que_exigem_acao()
        for alerta in pendentes:
            self.__lista_pendencias.insert("end", f"{NIVEIS[alerta.get_nivel()]}: {alerta.get_mensagem()}")
            self.__lista_pendencias.itemconfigure("end", background=self.CORES_NIVEIS[alerta.get_nivel()])
        if not pendentes:
            self.__lista_pendencias.insert("end", "Nenhuma pendência.")

    def __salvar(self):
        try:
            self.__repositorio.salvar(self.__gerenciador)
        except OSError as erro:
            messagebox.showerror("Erro ao salvar", f"Não foi possível gravar os dados.\n\n{erro}", parent=self)
            return False
        return True

    def __contrato_selecionado(self):
        selecao = self.__tabela_contratos.selection()
        if not selecao:
            messagebox.showinfo("Nenhum contrato selecionado", "Selecione um contrato na tabela primeiro.", parent=self)
            return None
        return self.__gerenciador.buscar_por_numero(selecao[0])

    def __novo_contrato(self):
        formulario = FormularioContrato(self, self.__gerenciador)
        self.wait_window(formulario)
        contrato = formulario.get_resultado()
        if contrato is None:
            return
        self.__gerenciador.adicionar(contrato)
        self.__salvar()
        self.__abas.select(0)
        self.atualizar()
        if self.__tabela_contratos.exists(contrato.get_numero()):
            self.__tabela_contratos.selection_set(contrato.get_numero())
            self.__tabela_contratos.see(contrato.get_numero())

    def __abrir_detalhes(self):
        contrato = self.__contrato_selecionado()
        if contrato is not None:
            JanelaDetalhes(self, contrato)

    def __renovar_contrato(self):
        contrato = self.__contrato_selecionado()
        if contrato is None:
            return
        while True:
            texto = simpledialog.askstring(
                "Renovar contrato",
                f"Contrato {contrato.get_numero()}, vence em {data(contrato.get_data_fim())}.\n\nNova data de fim (dd/mm/aaaa):",
                parent=self,
            )
            if texto is None:
                return
            try:
                nova = validar_data(texto)
                contrato.renovar(nova)
                break
            except ValueError as erro:
                messagebox.showerror("Data inválida", str(erro), parent=self)
        self.__salvar()
        self.atualizar()

    def __remover_contrato(self):
        contrato = self.__contrato_selecionado()
        if contrato is None:
            return
        confirmado = messagebox.askyesno(
            "Remover contrato",
            f"Remover o contrato {contrato.get_numero()} de {contrato.get_cliente().get_nome()}?\n\nEssa ação não pode ser desfeita.",
            parent=self,
        )
        if not confirmado:
            return
        self.__gerenciador.remover(contrato.get_numero())
        self.__salvar()
        self.atualizar()

    def __carregar_exemplos(self):
        adicionados = 0
        ignorados = 0
        for contrato in criar_contratos_exemplo():
            if contrato.get_numero() in self.__gerenciador:
                ignorados += 1
                continue
            existente = self.__gerenciador.buscar_cliente(contrato.get_cliente().get_documento())
            if existente is not None:
                contrato.set_cliente(existente)
            self.__gerenciador.adicionar(contrato)
            adicionados += 1
        self.__salvar()
        self.atualizar()
        mensagem = f"{adicionados} contrato(s) de exemplo adicionados."
        if ignorados:
            mensagem += f"\n{ignorados} já existiam com o mesmo número e foram mantidos."
        messagebox.showinfo("Dados de exemplo", mensagem, parent=self)

    def __avisar_erros_de_carga(self):
        erros = self.__repositorio.get_erros()
        if not erros:
            return
        detalhes = "\n".join(erros[:10])
        if len(erros) > 10:
            detalhes += f"\n... e mais {len(erros) - 10}"
        messagebox.showwarning("Registros ignorados", f"Algumas linhas dos arquivos de dados não puderam ser lidas e foram ignoradas:\n\n{detalhes}", parent=self)
