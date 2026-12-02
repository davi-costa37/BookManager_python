import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from models.livro import Livro, StatusLeitura
from services.livro_service import LivroService
from ui.livro_dialog import LivroDialog


class MainWindow(tk.Tk):
    def __init__(self, service: LivroService) -> None:
        super().__init__()
        self._service = service
        self._livros_atuais: dict[str, Livro] = {}

        self.title("Gerenciador de Livros")
        self.geometry("1040x640")
        self.minsize(880, 520)
        self.configure(bg="#f1f5f9")

        self._var_total = tk.StringVar(value="0")
        self._var_lendo = tk.StringVar(value="0")
        self._var_concluidos = tk.StringVar(value="0")
        self._var_paginas = tk.StringVar(value="0")

        self._var_busca = tk.StringVar()
        self._var_filtro_status = tk.StringVar(value="Todos os Status")

        self._configurar_estilos()
        self._montar_layout()
        self._atualizar_tela()

    def _configurar_estilos(self) -> None:
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#ffffff",
            foreground="#0f172a",
            rowheight=34,
            fieldbackground="#ffffff",
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#1e293b",
            foreground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padding=(8, 8),
        )
        style.map("Treeview.Heading", background=[("active", "#334155")])
        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#0f172a")],
        )

    def _montar_layout(self) -> None:
        root = tk.Frame(self, bg="#f1f5f9", padx=20, pady=16)
        root.pack(fill=tk.BOTH, expand=True)

        # 1. Cabeçalho
        header = tk.Frame(root, bg="#f1f5f9")
        header.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            header,
            text="Gerenciador de Livros",
            bg="#f1f5f9",
            fg="#0f172a",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Organize suas leituras, acompanhe páginas e salve automaticamente em SQLite",
            bg="#f1f5f9",
            fg="#64748b",
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        # 2. Cards de Resumo
        cards_frame = tk.Frame(root, bg="#f1f5f9")
        cards_frame.pack(fill=tk.X, pady=(0, 14))
        for col in range(4):
            cards_frame.columnconfigure(col, weight=1, uniform="cards")

        self._criar_card_resumo(cards_frame, 0, "TOTAL DE LIVROS", self._var_total, "#2563eb")
        self._criar_card_resumo(cards_frame, 1, "LENDO AGORA", self._var_lendo, "#d97706")
        self._criar_card_resumo(cards_frame, 2, "CONCLUÍDOS", self._var_concluidos, "#16a34a")
        self._criar_card_resumo(cards_frame, 3, "PÁGINAS LIDAS", self._var_paginas, "#7c3aed")

        # 3. Barra de Busca, Filtro e Botões
        toolbar = tk.Frame(root, bg="#f1f5f9")
        toolbar.pack(fill=tk.X, pady=(0, 10))

        esquerda = tk.Frame(toolbar, bg="#f1f5f9")
        esquerda.pack(side=tk.LEFT)

        tk.Label(
            esquerda, text="Buscar:", bg="#f1f5f9", fg="#334155", font=("Segoe UI", 9, "bold")
        ).pack(side=tk.LEFT, padx=(0, 6))

        entry_busca = ttk.Entry(esquerda, textvariable=self._var_busca, width=32)
        entry_busca.pack(side=tk.LEFT, padx=(0, 12))
        self._var_busca.trace_add("write", lambda *_: self._atualizar_lista())

        opcoes_filtro = ["Todos os Status"] + [s.value for s in StatusLeitura]
        cmb_filtro = ttk.Combobox(
            esquerda,
            textvariable=self._var_filtro_status,
            values=opcoes_filtro,
            state="readonly",
            width=18,
        )
        cmb_filtro.pack(side=tk.LEFT)
        cmb_filtro.bind("<<ComboboxSelected>>", lambda _: self._atualizar_lista())

        direita = tk.Frame(toolbar, bg="#f1f5f9")
        direita.pack(side=tk.RIGHT)

        self._criar_botao(direita, "Excluir", "#fee2e2", "#b91c1c", self._excluir_selecionado).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self._criar_botao(direita, "+10 Págs", "#dcfce7", "#166534", self._avancar_leitura).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self._criar_botao(direita, "Editar", "#e2e8f0", "#1e293b", self._editar_selecionado).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self._criar_botao(direita, "+ Novo Livro", "#2563eb", "#ffffff", self._adicionar_livro).pack(
            side=tk.LEFT
        )

        # 4. Tabela de Livros
        tabela_container = tk.Frame(root, bg="#ffffff", bd=1, relief=tk.SOLID)
        tabela_container.pack(fill=tk.BOTH, expand=True)

        colunas = ("titulo", "autor", "genero", "ano", "progresso", "status", "nota")
        self._tree = ttk.Treeview(tabela_container, columns=colunas, show="headings", selectmode="browse")

        self._tree.heading("titulo", text="Título", anchor="w")
        self._tree.heading("autor", text="Autor", anchor="w")
        self._tree.heading("genero", text="Gênero", anchor="w")
        self._tree.heading("ano", text="Ano", anchor="center")
        self._tree.heading("progresso", text="Progresso", anchor="center")
        self._tree.heading("status", text="Status", anchor="center")
        self._tree.heading("nota", text="Nota", anchor="center")

        self._tree.column("titulo", width=260, minwidth=180, anchor="w")
        self._tree.column("autor", width=180, minwidth=130, anchor="w")
        self._tree.column("genero", width=120, minwidth=90, anchor="w")
        self._tree.column("ano", width=70, minwidth=60, anchor="center")
        self._tree.column("progresso", width=145, minwidth=120, anchor="center")
        self._tree.column("status", width=110, minwidth=90, anchor="center")
        self._tree.column("nota", width=80, minwidth=70, anchor="center")

        scrollbar = ttk.Scrollbar(tabela_container, orient=tk.VERTICAL, command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._tree.bind("<Double-1>", lambda _: self._editar_selecionado())

    @staticmethod
    def _criar_card_resumo(
        parent: tk.Frame, coluna: int, titulo: str, variavel: tk.StringVar, cor_destaque: str
    ) -> None:
        pad = (0, 8) if coluna < 3 else (0, 0)
        card = tk.Frame(parent, bg="#ffffff", highlightthickness=1, highlightbackground="#e2e8f0")
        card.grid(row=0, column=coluna, sticky="ew", padx=pad)

        faixa = tk.Frame(card, bg=cor_destaque, width=5)
        faixa.pack(side=tk.LEFT, fill=tk.Y)

        conteudo = tk.Frame(card, bg="#ffffff", padx=12, pady=10)
        conteudo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(
            conteudo,
            text=titulo,
            bg="#ffffff",
            fg="#64748b",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w")

        tk.Label(
            conteudo,
            textvariable=variavel,
            bg="#ffffff",
            fg="#0f172a",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

    @staticmethod
    def _criar_botao(
        parent: tk.Frame, texto: str, fundo: str, cor_texto: str, comando: object
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=texto,
            command=comando,  # type: ignore[arg-type]
            bg=fundo,
            fg=cor_texto,
            activebackground=fundo,
            activeforeground=cor_texto,
            relief=tk.FLAT,
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=6,
            cursor="hand2",
        )

    def _atualizar_tela(self) -> None:
        resumo = self._service.obter_resumo()
        self._var_total.set(str(resumo.total_livros))
        self._var_lendo.set(str(resumo.lendo))
        self._var_concluidos.set(str(resumo.concluidos))
        self._var_paginas.set(f"{resumo.paginas_lidas:,}".replace(",", "."))
        self._atualizar_lista()

    def _atualizar_lista(self) -> None:
        filtro_texto = self._var_filtro_status.get()
        filtro_status: Optional[StatusLeitura] = None
        if filtro_texto != "Todos os Status":
            filtro_status = StatusLeitura(filtro_texto)

        livros = self._service.buscar(self._var_busca.get(), filtro_status)
        self._livros_atuais = {livro.id: livro for livro in livros}

        for item in self._tree.get_children():
            self._tree.delete(item)

        for livro in livros:
            self._tree.insert(
                "",
                tk.END,
                iid=livro.id,
                values=(
                    livro.titulo,
                    livro.autor,
                    livro.genero,
                    livro.ano_publicacao,
                    livro.progresso_texto,
                    livro.status.value,
                    livro.nota_texto,
                ),
            )

    def _obter_selecionado(self) -> Optional[Livro]:
        selecionados = self._tree.selection()
        if not selecionados:
            return None
        return self._livros_atuais.get(selecionados[0])

    def _adicionar_livro(self) -> None:
        dialog = LivroDialog(self)
        self.wait_window(dialog)
        if dialog.resultado is not None:
            self._service.adicionar(dialog.resultado)
            self._atualizar_tela()

    def _editar_selecionado(self) -> None:
        livro = self._obter_selecionado()
        if livro is None:
            messagebox.showinfo("Aviso", "Selecione um livro na tabela para editar.", parent=self)
            return

        dialog = LivroDialog(self, livro)
        self.wait_window(dialog)
        if dialog.resultado is not None:
            self._service.atualizar(dialog.resultado)
            self._atualizar_tela()

    def _avancar_leitura(self) -> None:
        livro = self._obter_selecionado()
        if livro is None:
            messagebox.showinfo("Aviso", "Selecione um livro na tabela para avançar páginas.", parent=self)
            return

        self._service.avancar_paginas(livro.id, 10)
        self._atualizar_tela()

    def _excluir_selecionado(self) -> None:
        livro = self._obter_selecionado()
        if livro is None:
            messagebox.showinfo("Aviso", "Selecione um livro na tabela para excluir.", parent=self)
            return

        confirmou = messagebox.askyesno(
            "Confirmar exclusão",
            f'Deseja realmente excluir "{livro.titulo}"?',
            parent=self,
        )
        if confirmou:
            self._service.remover(livro.id)
            self._atualizar_tela()
