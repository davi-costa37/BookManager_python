
from dataclasses import dataclass
from pathlib import Path
import sqlite3
import sys
from typing import Optional

from models.livro import Livro, StatusLeitura


@dataclass
class ResumoBiblioteca:
    total_livros: int
    lendo: int
    concluidos: int
    paginas_lidas: int


class LivroService:
    def __init__(self, caminho_banco: Optional[Path] = None) -> None:
        if caminho_banco is None:
            if getattr(sys, "frozen", False):
                pasta_base = Path(sys.executable).resolve().parent
            else:
                pasta_base = Path(__file__).resolve().parent.parent
            caminho_banco = pasta_base / "biblioteca.db" 

        self._caminho_banco = Path(caminho_banco)
        banco_novo = not self._caminho_banco.exists()
        self._inicializar_banco(popular_exemplos=banco_novo)

    def _conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._caminho_banco)
        conn.row_factory = sqlite3.Row
        return conn

    def _inicializar_banco(self, popular_exemplos: bool) -> None:
        with self._conectar() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS livros (
                    id TEXT PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    genero TEXT NOT NULL,
                    ano_publicacao INTEGER NOT NULL,
                    paginas_totais INTEGER NOT NULL,
                    paginas_lidas INTEGER NOT NULL,
                    nota INTEGER NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
            if popular_exemplos:
                for livro in self._criar_exemplos_iniciais():
                    self._inserir_registro(conn, livro)

    def buscar(
        self, termo: str = "", filtro_status: Optional[StatusLeitura] = None
    ) -> list[Livro]:
        query = "SELECT * FROM livros WHERE 1=1"
        params: list[object] = []

        if termo.strip():
            like = f"%{termo.strip()}%"
            query += " AND (titulo LIKE ? OR autor LIKE ? OR genero LIKE ?)"
            params.extend([like, like, like])

        if filtro_status is not None:
            query += " AND status = ?"
            params.append(filtro_status.value)

        query += " ORDER BY CASE WHEN status = 'Lendo' THEN 0 ELSE 1 END, titulo COLLATE NOCASE ASC"

        with self._conectar() as conn:
            rows = conn.execute(query, params).fetchall()

        return [self._row_para_livro(row) for row in rows]

    def adicionar(self, livro: Livro) -> None:
        self._normalizar_progresso(livro)
        with self._conectar() as conn:
            self._inserir_registro(conn, livro)

    def atualizar(self, livro: Livro) -> None:
        self._normalizar_progresso(livro)
        with self._conectar() as conn:
            conn.execute(
                """
                UPDATE livros
                SET titulo = ?, autor = ?, genero = ?, ano_publicacao = ?,
                    paginas_totais = ?, paginas_lidas = ?, nota = ?, status = ?
                WHERE id = ?
                """,
                (
                    livro.titulo,
                    livro.autor,
                    livro.genero,
                    livro.ano_publicacao,
                    livro.paginas_totais,
                    livro.paginas_lidas,
                    livro.nota,
                    livro.status.value,
                    livro.id,
                ),
            )

    def remover(self, livro_id: str) -> None:
        with self._conectar() as conn:
            conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))

    def avancar_paginas(self, livro_id: str, quantidade: int = 10) -> None:
        with self._conectar() as conn:
            row = conn.execute("SELECT * FROM livros WHERE id = ?", (livro_id,)).fetchone()
            if row is None:
                return
            livro = self._row_para_livro(row)

        livro.paginas_lidas = min(livro.paginas_totais, livro.paginas_lidas + quantidade)
        if livro.paginas_lidas > 0 and livro.status == StatusLeitura.QUERO_LER:
            livro.status = StatusLeitura.LENDO
        self.atualizar(livro)

    def obter_resumo(self) -> ResumoBiblioteca:
        with self._conectar() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS lendo,
                    COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS concluidos,
                    COALESCE(SUM(paginas_lidas), 0) AS paginas
                FROM livros
                """,
                (StatusLeitura.LENDO.value, StatusLeitura.CONCLUIDO.value),
            ).fetchone()

        return ResumoBiblioteca(
            total_livros=int(row["total"]),
            lendo=int(row["lendo"]),
            concluidos=int(row["concluidos"]),
            paginas_lidas=int(row["paginas"]),
        )

    @staticmethod
    def _normalizar_progresso(livro: Livro) -> None:
        if livro.paginas_lidas > livro.paginas_totais:
            livro.paginas_lidas = livro.paginas_totais
        if livro.paginas_totais > 0 and livro.paginas_lidas == livro.paginas_totais:
            livro.status = StatusLeitura.CONCLUIDO

    @staticmethod
    def _inserir_registro(conn: sqlite3.Connection, livro: Livro) -> None:
        conn.execute(
            """
            INSERT INTO livros (
                id, titulo, autor, genero, ano_publicacao,
                paginas_totais, paginas_lidas, nota, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                livro.id,
                livro.titulo,
                livro.autor,
                livro.genero,
                livro.ano_publicacao,
                livro.paginas_totais,
                livro.paginas_lidas,
                livro.nota,
                livro.status.value,
            ),
        )

    @staticmethod
    def _row_para_livro(row: sqlite3.Row) -> Livro:
        return Livro(
            id=row["id"],
            titulo=row["titulo"],
            autor=row["autor"],
            genero=row["genero"],
            ano_publicacao=int(row["ano_publicacao"]),
            paginas_totais=int(row["paginas_totais"]),
            paginas_lidas=int(row["paginas_lidas"]),
            nota=int(row["nota"]),
            status=StatusLeitura(row["status"]),
        )

    @staticmethod
    def _criar_exemplos_iniciais() -> list[Livro]:
        return [
            Livro(
                titulo="Código Limpo",
                autor="Robert C. Martin",
                genero="Tecnologia",
                ano_publicacao=2008,
                paginas_totais=425,
                paginas_lidas=180,
                status=StatusLeitura.LENDO,
                nota=5,
            ),
            Livro(
                titulo="O Hobbit",
                autor="J.R.R. Tolkien",
                genero="Fantasia",
                ano_publicacao=1937,
                paginas_totais=336,
                paginas_lidas=336,
                status=StatusLeitura.CONCLUIDO,
                nota=5,
            ),
            Livro(
                titulo="Entendendo Algoritmos",
                autor="Aditya Y. Bhargava",
                genero="Computação",
                ano_publicacao=2017,
                paginas_totais=264,
                paginas_lidas=0,
                status=StatusLeitura.QUERO_LER,
                nota=0,
            ),
        ]
