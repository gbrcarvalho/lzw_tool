import random
import unittest

from lzw.bits import EscritorDeBits, LeitorDeBits


class TesteEscritorDeBits(unittest.TestCase):
    def test_dois_codigos_ocupam_tres_bytes(self):
        escritor = EscritorDeBits()
        escritor.escrever(0xABC)
        escritor.escrever(0xDEF)
        self.assertEqual(escritor.obter_bytes(), b"\xAB\xCD\xEF")

    def test_codigo_unico_recebe_padding_zero(self):
        escritor = EscritorDeBits()
        escritor.escrever(0xABC)
        self.assertEqual(escritor.obter_bytes(), b"\xAB\xC0")

    def test_sem_codigos_resulta_em_bytes_vazios(self):
        self.assertEqual(EscritorDeBits().obter_bytes(), b"")

    def test_codigo_fora_da_faixa_levanta_erro(self):
        escritor = EscritorDeBits()
        with self.assertRaises(ValueError):
            escritor.escrever(4096)
        with self.assertRaises(ValueError):
            escritor.escrever(-1)


class TesteLeitorDeBits(unittest.TestCase):
    def test_le_dois_codigos_de_tres_bytes(self):
        leitor = LeitorDeBits(b"\xAB\xCD\xEF")
        self.assertEqual(leitor.ler(), 0xABC)
        self.assertEqual(leitor.ler(), 0xDEF)

    def test_retorna_none_quando_faltam_bits_para_um_codigo(self):
        leitor = LeitorDeBits(b"\xAB\xC0")
        self.assertEqual(leitor.ler(), 0xABC)
        self.assertIsNone(leitor.ler())

    def test_retorna_none_sem_dados(self):
        self.assertIsNone(LeitorDeBits(b"").ler())


class TesteRoundtripDeBits(unittest.TestCase):
    def test_codigos_aleatorios_voltam_iguais(self):
        gerador = random.Random(54)
        codigos = [gerador.randrange(4096) for _ in range(10_000)]

        escritor = EscritorDeBits()
        for codigo in codigos:
            escritor.escrever(codigo)
        leitor = LeitorDeBits(escritor.obter_bytes())

        lidos = [leitor.ler() for _ in codigos]
        self.assertEqual(lidos, codigos)


if __name__ == "__main__":
    unittest.main()
