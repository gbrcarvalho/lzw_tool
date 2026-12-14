import random
import unittest

from lzw.codificador import comprimir
from lzw.decodificador import descomprimir
from lzw.eventos import EventoDicionarioCheio, EventoPasso
from lzw.formato import MAX_CODIGOS


TEXTO_CURTO = (
    "Compressão de dados por dicionário: o LZW aprende sequências à medida que lê o arquivo. "
    "Compressão de dados por dicionário repete padrões, e padrões repetidos comprimem melhor."
).encode("utf-8")


def ida_e_volta(dados):
    return descomprimir(comprimir(dados))


class TesteRoundtrip(unittest.TestCase):
    def test_arquivo_vazio(self):
        self.assertEqual(ida_e_volta(b""), b"")

    def test_um_byte(self):
        self.assertEqual(ida_e_volta(b"A"), b"A")

    def test_um_byte_repetido_um_milhao_de_vezes(self):
        dados = b"Z" * 1_000_000
        self.assertEqual(ida_e_volta(dados), dados)

    def test_caso_kwkwk_com_aaaa(self):
        self.assertEqual(ida_e_volta(b"AAAA"), b"AAAA")

    def test_caso_kwkwk_com_ababababa(self):
        self.assertEqual(ida_e_volta(b"ABABABA"), b"ABABABA")

    def test_texto_curto(self):
        self.assertEqual(ida_e_volta(TEXTO_CURTO), TEXTO_CURTO)

    def test_todos_os_bytes_em_ordem(self):
        dados = bytes(range(256)) * 4
        self.assertEqual(ida_e_volta(dados), dados)

    def test_bytes_aleatorios(self):
        dados = random.Random(54).randbytes(50_000)
        self.assertEqual(ida_e_volta(dados), dados)


class TesteDicionarioCheio(unittest.TestCase):
    def setUp(self):
        self.dados = random.Random(2026).randbytes(200_000)

    def test_roundtrip_com_dicionario_congelado(self):
        self.assertEqual(ida_e_volta(self.dados), self.dados)

    def test_evento_de_dicionario_cheio_e_emitido_uma_vez(self):
        eventos = []
        comprimir(self.dados, eventos.append)
        cheios = [e for e in eventos if isinstance(e, EventoDicionarioCheio)]
        self.assertEqual(len(cheios), 1)
        self.assertEqual(cheios[0].codigo_limite, MAX_CODIGOS)


class TesteSimetria(unittest.TestCase):
    def test_codigos_emitidos_sao_os_codigos_lidos(self):
        dados = random.Random(7).randbytes(100_000)

        eventos_compressao = []
        comprimido = comprimir(dados, eventos_compressao.append)

        eventos_descompressao = []
        descomprimir(comprimido, eventos_descompressao.append)

        codigos_emitidos = [e.codigo_emitido for e in eventos_compressao if isinstance(e, EventoPasso)]
        codigos_lidos = [e.codigo_emitido for e in eventos_descompressao if isinstance(e, EventoPasso)]
        self.assertEqual(codigos_emitidos, codigos_lidos)


if __name__ == "__main__":
    unittest.main()
