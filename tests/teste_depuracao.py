import contextlib
import io
import unittest

from lzw.codificador import comprimir
from lzw.decodificador import descomprimir
from lzw.depuracao import criar_receptor_rastro


def linhas_do_rastro_de_compressao(dados):
    fluxo = io.StringIO()
    receptor = criar_receptor_rastro(fluxo)
    comprimir(dados, receptor)
    receptor.finalizar()
    return [" ".join(linha.split()) for linha in fluxo.getvalue().splitlines()]


class TesteRastroDeCompressao(unittest.TestCase):
    def test_abababa_segue_a_tabela_do_enunciado(self):
        linhas = linhas_do_rastro_de_compressao(b"ABABABA")
        self.assertEqual(
            linhas[1:],
            [
                '1 A 65 256 = (65, \'B\') "AB"',
                '2 B 66 257 = (66, \'A\') "BA"',
                '3 AB 256 258 = (256, \'A\') "ABA"',
                "4 ABA 258 -",
            ],
        )

    def test_cabecalho_do_rastro(self):
        linhas = linhas_do_rastro_de_compressao(b"A")
        self.assertEqual(linhas[0], "passo string código nova entrada")

    def test_sem_receptor_nao_escreve_nada(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            comprimir(b"ABABABA")
        self.assertEqual(saida.getvalue(), "")


class TesteRastroDeDescompressao(unittest.TestCase):
    def test_ultimo_passo_usa_o_caso_kwkwk(self):
        fluxo = io.StringIO()
        receptor = criar_receptor_rastro(fluxo)
        descomprimir(comprimir(b"ABABABA"), receptor)
        receptor.finalizar()
        linhas = [" ".join(linha.split()) for linha in fluxo.getvalue().splitlines()]
        self.assertEqual(linhas[-1], '4 ABA 258 258 = (256, \'A\') "ABA"')


if __name__ == "__main__":
    unittest.main()
