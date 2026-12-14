import unittest

from lzw.formato import (
    BITS_CODIGO,
    ErroFormato,
    MAGIA,
    MAX_CODIGOS,
    TAMANHO_CABECALHO,
    VERSAO,
    escrever_cabecalho,
    ler_cabecalho,
)


class TesteEscreverCabecalho(unittest.TestCase):
    def test_cabecalho_tem_tamanho_fixo(self):
        self.assertEqual(len(escrever_cabecalho(0)), TAMANHO_CABECALHO)

    def test_cabecalho_tem_campos_na_ordem_do_formato(self):
        cabecalho = escrever_cabecalho(0x0102)
        self.assertEqual(cabecalho[0:4], b"LZW1")
        self.assertEqual(cabecalho[4], VERSAO)
        self.assertEqual(cabecalho[5], BITS_CODIGO)
        self.assertEqual(cabecalho[6:8], MAX_CODIGOS.to_bytes(2, "little"))
        self.assertEqual(cabecalho[8:16], b"\x02\x01\x00\x00\x00\x00\x00\x00")


class TesteLerCabecalho(unittest.TestCase):
    def test_roundtrip_preserva_tamanho_original(self):
        cabecalho = ler_cabecalho(escrever_cabecalho(123456789))
        self.assertEqual(cabecalho.tamanho_original, 123456789)
        self.assertEqual(cabecalho.versao, VERSAO)
        self.assertEqual(cabecalho.bits_codigo, BITS_CODIGO)
        self.assertEqual(cabecalho.maximo_codigos, MAX_CODIGOS)

    def test_dados_extras_apos_cabecalho_sao_ignorados(self):
        dados = escrever_cabecalho(3) + b"\xAB\xC0"
        self.assertEqual(ler_cabecalho(dados).tamanho_original, 3)

    def test_arquivo_menor_que_cabecalho_levanta_erro(self):
        with self.assertRaises(ErroFormato):
            ler_cabecalho(MAGIA)

    def test_magia_errada_levanta_erro(self):
        dados = b"XXXX" + escrever_cabecalho(0)[4:]
        with self.assertRaises(ErroFormato):
            ler_cabecalho(dados)

    def test_versao_desconhecida_levanta_erro(self):
        dados = bytearray(escrever_cabecalho(0))
        dados[4] = 9
        with self.assertRaises(ErroFormato):
            ler_cabecalho(bytes(dados))

    def test_largura_de_codigo_diferente_levanta_erro(self):
        dados = bytearray(escrever_cabecalho(0))
        dados[5] = 9
        with self.assertRaises(ErroFormato):
            ler_cabecalho(bytes(dados))

    def test_maximo_de_codigos_diferente_levanta_erro(self):
        dados = bytearray(escrever_cabecalho(0))
        dados[6:8] = (2048).to_bytes(2, "little")
        with self.assertRaises(ErroFormato):
            ler_cabecalho(bytes(dados))


if __name__ == "__main__":
    unittest.main()
