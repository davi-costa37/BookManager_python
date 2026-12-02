from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class StatusLeitura(str, Enum):
    QUERO_LER = "Quero Ler"
    LENDO = "Lendo"
    CONCLUIDO = "Concluído"
    ABANDONADO = "Abandonado"


@dataclass
class Livro:
    titulo: str
    autor: str
    genero: str = "Geral"
    ano_publicacao: int = field(default_factory=lambda: datetime.now().year)
    paginas_totais: int = 100
    paginas_lidas: int = 0
    nota: int = 0  # 0 = sem avaliação, 1 a 5
    status: StatusLeitura = StatusLeitura.QUERO_LER
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    @property
    def progresso_percentual(self) -> int:
        if self.paginas_totais <= 0:
            return 0
        return round((self.paginas_lidas / self.paginas_totais) * 100)

    @property
    def progresso_texto(self) -> str:
        return f"{self.paginas_lidas} / {self.paginas_totais} ({self.progresso_percentual}%)"

    @property
    def nota_texto(self) -> str:
        return f"{self.nota} / 5 ★" if self.nota > 0 else "-"
