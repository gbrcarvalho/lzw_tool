from dataclasses import dataclass


MAGIA = b"LZW1"
VERSAO = 1
BITS_CODIGO = 12
MAX_CODIGOS = 1 << BITS_CODIGO
TAMANHO_CABECALHO = 16


class ErroFormato(Exception):
    """Arquivo comprimido inválido, truncado ou incompatível com este formato."""


@dataclass(frozen=True)
class CabecalhoArquivo:
    """Parâmetros do arquivo comprimido, lidos do cabeçalho."""

    versao: int
    bits_codigo: int
    maximo_codigos: int
    tamanho_original: int


def escrever_cabecalho(tamanho_original):
    """Monta o cabeçalho de TAMANHO_CABECALHO bytes para um arquivo de tamanho_original bytes."""
    return (
        MAGIA
        + bytes([VERSAO, BITS_CODIGO])
        + MAX_CODIGOS.to_bytes(2, "little")
        + tamanho_original.to_bytes(8, "little")
    )


def ler_cabecalho(dados):
    """Lê e valida o cabeçalho do início de dados; levanta ErroFormato se for inválido."""
    if len(dados) < TAMANHO_CABECALHO:
        raise ErroFormato(
            f"arquivo com {len(dados)} bytes, menor que o cabeçalho de {TAMANHO_CABECALHO} bytes"
        )

    magia = bytes(dados[0:4])
    if magia != MAGIA:
        raise ErroFormato(f"magia inválida: esperado {MAGIA!r}, encontrado {magia!r}")

    versao = dados[4]
    if versao != VERSAO:
        raise ErroFormato(f"versão {versao} não suportada: esperado {VERSAO}")

    bits_codigo = dados[5]
    if bits_codigo != BITS_CODIGO:
        raise ErroFormato(f"largura de código {bits_codigo} não suportada: esperado {BITS_CODIGO}")

    maximo_codigos = int.from_bytes(dados[6:8], "little")
    if maximo_codigos != MAX_CODIGOS:
        raise ErroFormato(f"máximo de códigos {maximo_codigos} não suportado: esperado {MAX_CODIGOS}")

    tamanho_original = int.from_bytes(dados[8:16], "little")

    return CabecalhoArquivo(
        versao=versao,
        bits_codigo=bits_codigo,
        maximo_codigos=maximo_codigos,
        tamanho_original=tamanho_original,
    )
