from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class EventoPasso:
    """Avaliação de uma cadeia e o código emitido (compressão) ou lido (descompressão)."""

    numero_passo: int
    cadeia_atual: bytes
    codigo_emitido: int


@dataclass(frozen=True)
class EventoNovaEntrada:
    """Nova entrada adicionada ao dicionário."""

    codigo: int
    codigo_prefixo: int
    byte_sufixo: int
    cadeia: bytes


@dataclass(frozen=True)
class EventoDicionarioCheio:
    """Dicionário atingiu o limite de códigos e passou a ficar congelado."""

    codigo_limite: int


ReceptorEventos = Callable[[object], None] | None
