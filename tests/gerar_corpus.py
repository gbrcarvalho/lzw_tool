import random
import struct
from pathlib import Path


PASTA_CODIGO = Path(__file__).resolve().parent.parent / "lzw"


def gerar_corpus(destino):
    """Grava os arquivos de teste em destino e devolve a lista de caminhos criados."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)

    arquivos = {
        "vazio.bin": b"",
        "um_byte.bin": b"A",
        "byte_repetido.bin": b"Z" * 100_000,
        "texto.txt": _texto_de_codigo_fonte(),
        "imagem.bmp": _bmp_gradiente(256, 256),
        "binario.bin": random.Random(54).randbytes(300_000),
    }

    caminhos = []
    for nome, conteudo in arquivos.items():
        caminho = destino / nome
        caminho.write_bytes(conteudo)
        caminhos.append(caminho)
    return caminhos


def _texto_de_codigo_fonte():
    partes = [arquivo.read_text(encoding="utf-8") for arquivo in sorted(PASTA_CODIGO.glob("*.py"))]
    return "\n".join(partes).encode("utf-8") * 3


def _bmp_gradiente(largura, altura):
    bytes_por_linha = largura * 3
    tamanho_pixels = bytes_por_linha * altura
    tamanho_cabecalhos = 14 + 40
    cabecalho = b"BM" + struct.pack("<IHHI", tamanho_cabecalhos + tamanho_pixels, 0, 0, tamanho_cabecalhos)
    info = struct.pack("<IiiHHIIiiII", 40, largura, altura, 1, 24, 0, tamanho_pixels, 2835, 2835, 0, 0)

    pixels = bytearray()
    for linha in range(altura):
        for coluna in range(largura):
            pixels += bytes([coluna % 256, linha % 256, (coluna + linha) % 256])
    return cabecalho + info + bytes(pixels)


if __name__ == "__main__":
    import sys

    for caminho in gerar_corpus(sys.argv[1] if len(sys.argv) > 1 else "saida/corpus"):
        print(caminho)
