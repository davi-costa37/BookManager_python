from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from models.livro import Livro, StatusLeitura


class LivroDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc, livro_para_editar: Optional[Livro] = None) -> None:
        super().__init__(parent)
        self._editando = livro_para_editar is not None
        self._livro_original = livro_para_editar
        self.resultado: Optional[Livro] = None

        self.title("Editar Livro" if self._editando else "Novo Livro")
        self.geometry("440x390")
        self.resizable(False, False)
        self.configure(bg="#ffffff")
        self.transient(parent)
        self.grab_set()

        self._var_titulo = tk.StringVar()
        self._var_autor = tk.StringVar()
        self._var_genero = tk.StringVar(value="Geral")
        self._var_ano = tk.StringVar(value=str(datetime.now().year))
        self._var_totais = tk.StringVar(value="200")
        self._var_lidas = tk.StringVar(value="0")
        self._var_status = tk.StringVar(value=StatusLeitura.QUERO_LER.value)
        self._var_nota = tk.StringVar(value="0")

        self._montar_layout()
        if livro_para_editar is not None:
            self._preencher_campos(livro_para_editar)

        self._centralizar(parent)
        self._entry_titulo.focus_set()

    def _montar_layout(self) -> None:
        container = tk.Frame(self, bg="#ffffff", padx=22, pady=18)
        container.pack(fill=tk.BOTH, expand=True)
        container.columnconfigure(1, weight=1)

        estilo_label = {"bg": "#ffffff", "fg": "#334155", "font": ("Segoe UI", 9, "bold"), "anchor": "w"}

        tk.Label(container, text="Título *:", **estilo_label).grid(row=0, column=0, sticky="w", pady=6)
        self._entry_titulo = ttk.Entry(container, textvariable=self._var_titulo)
        self._entry_titulo.grid(row=0, column=1, sticky="ew", pady=6)

        tk.Label(container, text="Autor *:", **estilo_label).grid(row=1, column=0, sticky="w", pady=6)
        ttk.Entry(container, textvariable=self._var_autor).grid(row=1, column=1, sticky="ew", pady=6)

        tk.Label(container, text="Gênero:", **estilo_label).grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(container, textvariable=self._var_genero).grid(row=2, column=1, sticky="ew", pady=6)

        tk.Label(container, text="Ano:", **estilo_label).grid(row=3, column=0, sticky="w", pady=6)
        ttk.Spinbox(container, from_=1000, to=2100, textvariable=self._var_ano, width=10).grid(
            row=3, column=1, sticky="w", pady=6
        )

        tk.Label(container, text="Total de Páginas:", **estilo_label).grid(row=4, column=0, sticky="w", pady=6)
        ttk.Spinbox(container, from_=1, to=20000, textvariable=self._var_totais, width=10).grid(
            row=4, column=1, sticky="w", pady=6
        )

        tk.Label(container, text="Páginas Lidas:", **estilo_label).grid(row=5, column=0, sticky="w", pady=6)
        ttk.Spinbox(container, from_=0, to=20000, textvariable=self._var_lidas, width=10).grid(
            row=5, column=1, sticky="w", pady=6
        )

        tk.Label(container, text="Status:", **estilo_label).grid(row=6, column=0, sticky="w", pady=6)
        cmb_status = ttk.Combobox(
            container,
            textvariable=self._var_status,
            values=[s.value for s in StatusLeitura],
            state="readonly",
            width=20,
        )
        cmb_status.grid(row=6, column=1, sticky="w", pady=6)

        tk.Label(container, text="Nota (0 a 5):", **estilo_label).grid(row=7, column=0, sticky="w", pady=6)
        ttk.Spinbox(container, from_=0, to=5, textvariable=self._var_nota, width=8).grid(
            row=7, column=1, sticky="w", pady=6
        )

        botoes = tk.Frame(container, bg="#ffffff", pady=12)
        botoes.grid(row=8, column=0, columnspan=2, sticky="e")

        btn_cancelar = tk.Button(
            botoes,
            text="Cancelar",
            command=self.destroy,
            bg="#e2e8f0",
            fg="#1e293b",
            relief=tk.FLAT,
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=6,
            cursor="hand2",
        )
        btn_cancelar.pack(side=tk.LEFT, padx=(0, 8))

        btn_salvar = tk.Button(
            botoes,
            text="Salvar",
            command=self._ao_salvar,
            bg="#2563eb",
            fg="#ffffff",
            relief=tk.FLAT,
            font=("Segoe UI", 9, "bold"),
            padx=16,
            pady=6,
            cursor="hand2",
        )
        btn_salvar.pack(side=tk.LEFT)

        self.bind("<Return>", lambda _: self._ao_salvar())
        self.bind("<Escape>", lambda _: self.destroy())

    def _preencher_campos(self, livro: Livro) -> None:
        self._var_titulo.set(livro.titulo)
        self._var_autor.set(livro.autor)
        self._var_genero.set(livro.genero)
        self._var_ano.set(str(livro.ano_publicacao))
        self._var_totais.set(str(livro.paginas_totais))
        self._var_lidas.set(str(livro.paginas_lidas))
        self._var_status.set(livro.status.value)
        self._var_nota.set(str(livro.nota))

    def _ao_salvar(self) -> None:
        titulo = self._var_titulo.get().strip()
        autor = self._var_autor.get().strip()
        genero = self._var_genero.get().strip() or "Geral"

        if not titulo or not autor:
            messagebox.showwarning(
                "Campos obrigatórios",
                "Preencha pelo menos o Título e o Autor do livro.",
                parent=self,
            )
            return

        try:
            ano = int(self._var_ano.get())
            totais = int(self._var_totais.get())
            lidas = int(self._var_lidas.get())
            nota = int(self._var_nota.get())
        except ValueError:
            messagebox.showwarning(
                "Valores inválidos",
                "Ano, páginas e nota devem ser números inteiros.",
                parent=self,
            )
            return

        if totais <= 0 or lidas < 0 or lidas > totais:
            messagebox.showwarning(
                "Páginas inválidas",
                "O total de páginas deve ser maior que zero e as páginas lidas não podem ultrapassar o total.",
                parent=self,
            )
            return

        if not (0 <= nota <= 5):
            messagebox.showwarning("Nota inválida", "A nota deve estar entre 0 e 5.", parent=self)
            return

        status = StatusLeitura(self._var_status.get())

        if self._livro_original is not None:
            self.resultado = Livro(
                id=self._livro_original.id,
                titulo=titulo,
                autor=autor,
                genero=genero,
                ano_publicacao=ano,
                paginas_totais=totais,
                paginas_lidas=lidas,
                nota=nota,
                status=status,
            )
        else:
            self.resultado = Livro(
                titulo=titulo,
                autor=autor,
                genero=genero,
                ano_publicacao=ano,
                paginas_totais=totais,
                paginas_lidas=lidas,
                nota=nota,
                status=status,
            )

        self.destroy()

    def _centralizar(self, parent: tk.Misc) -> None:
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
