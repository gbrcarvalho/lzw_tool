import sys
from dataclasses import dataclass
from pathlib import Path

from lzw import codificador, decodificador, depuracao
from lzw.formato import ErroFormato


CODIGO_SUCESSO = 0
CODIGO_ERRO_EXECUCAO = 1
CODIGO_ERRO_USO = 2

USO = "uso: lzw_tool [--debug] (--com | --desc) arquivo_entrada arquivo_saida"


class ErroUso(Exception):
    """Argumentos de linha de comando inválidos."""


@dataclass(frozen=True)
class Configuracao:
    """Opções de uma execução da CLI, já validadas."""

    modo: str
    debug: bool
    arquivo_entrada: str
    arquivo_saida: str


def interpretar_argumentos(argumentos):
    """Valida os argumentos da linha de comando e devolve a Configuracao correspondente."""
    debug = bool(argumentos) and argumentos[0] == "--debug"
    if debug:
        argumentos = argumentos[1:]

    if len(argumentos) != 3:
        raise ErroUso("são necessários o modo e exatamente dois arquivos")

    modo, arquivo_entrada, arquivo_saida = argumentos
    if modo not in ("--com", "--desc"):
        raise ErroUso(f"modo inválido '{modo}': use --com ou --desc")
    if arquivo_entrada.startswith("--") or arquivo_saida.startswith("--"):
        raise ErroUso("opções como --debug devem vir antes do modo")
    if Path(arquivo_entrada).resolve() == Path(arquivo_saida).resolve():
        raise ErroUso("o arquivo de saída não pode ser o mesmo que o de entrada")

    return Configuracao(modo, debug, arquivo_entrada, arquivo_saida)


def executar(configuracao):
    """Executa a compressão ou a descompressão descrita em configuracao e grava a saída."""
    entrada = Path(configuracao.arquivo_entrada)
    if not entrada.is_file():
        raise FileNotFoundError(f"arquivo de entrada não encontrado: {entrada}")

    dados = entrada.read_bytes()
    receptor = depuracao.criar_receptor_rastro(sys.stdout) if configuracao.debug else None

    if configuracao.modo == "--com":
        resultado = codificador.comprimir(dados, receptor)
    else:
        resultado = decodificador.descomprimir(dados, receptor)

    if receptor is not None:
        receptor.finalizar()

    Path(configuracao.arquivo_saida).write_bytes(resultado)


def main(argumentos=None):
    """Ponto de entrada da linha de comando. Retorna o código de saída."""
    if argumentos is None:
        argumentos = sys.argv[1:]

    try:
        configuracao = interpretar_argumentos(argumentos)
    except ErroUso as erro:
        print(f"lzw_tool: erro: {erro}", file=sys.stderr)
        print(USO, file=sys.stderr)
        return CODIGO_ERRO_USO

    try:
        executar(configuracao)
    except (OSError, ErroFormato) as erro:
        print(f"lzw_tool: erro: {erro}", file=sys.stderr)
        return CODIGO_ERRO_EXECUCAO

    return CODIGO_SUCESSO
