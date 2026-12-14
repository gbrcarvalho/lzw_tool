import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from lzw import cli
from lzw.codificador import comprimir
from lzw.formato import escrever_cabecalho


class TesteCliBase(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)
        self.entrada = self.pasta / "entrada.txt"
        self.entrada.write_bytes(b"ABABABA")

    def executar(self, argumentos):
        saida = io.StringIO()
        erro = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = cli.main(argumentos)
        return codigo, saida.getvalue(), erro.getvalue()


class TesteCliParametros(TesteCliBase):
    def test_sem_argumentos_retorna_erro_de_uso(self):
        codigo, _, erro = self.executar([])
        self.assertEqual(codigo, 2)
        self.assertIn("uso:", erro)

    def test_modo_ausente_retorna_erro_de_uso(self):
        codigo, _, _ = self.executar([str(self.entrada), str(self.pasta / "saida.lzw")])
        self.assertEqual(codigo, 2)

    def test_modo_invalido_retorna_erro_de_uso(self):
        codigo, _, erro = self.executar(["--zip", str(self.entrada), str(self.pasta / "s")])
        self.assertEqual(codigo, 2)
        self.assertIn("modo inválido", erro)

    def test_debug_depois_do_modo_retorna_erro_de_uso(self):
        codigo, _, _ = self.executar(["--com", "--debug", str(self.entrada), str(self.pasta / "s")])
        self.assertEqual(codigo, 2)

    def test_debug_no_fim_retorna_erro_de_uso(self):
        codigo, _, _ = self.executar(["--com", str(self.entrada), str(self.pasta / "s"), "--debug"])
        self.assertEqual(codigo, 2)

    def test_mesmo_arquivo_de_entrada_e_saida_retorna_erro_de_uso(self):
        codigo, _, _ = self.executar(["--com", str(self.entrada), str(self.entrada)])
        self.assertEqual(codigo, 2)

    def test_arquivo_de_entrada_inexistente_retorna_erro_de_execucao(self):
        inexistente = self.pasta / "nao_existe.txt"
        codigo, _, erro = self.executar(["--com", str(inexistente), str(self.pasta / "s")])
        self.assertEqual(codigo, 1)
        self.assertIn("não encontrado", erro)


class TesteCliExecucao(TesteCliBase):
    def test_roundtrip_pela_cli(self):
        comprimido = self.pasta / "entrada.lzw"
        restaurado = self.pasta / "restaurado.txt"

        self.assertEqual(self.executar(["--com", str(self.entrada), str(comprimido)])[0], 0)
        self.assertEqual(self.executar(["--desc", str(comprimido), str(restaurado)])[0], 0)

        self.assertEqual(restaurado.read_bytes(), b"ABABABA")

    def test_sem_debug_nao_escreve_no_stdout(self):
        _, saida, _ = self.executar(["--com", str(self.entrada), str(self.pasta / "s.lzw")])
        self.assertEqual(saida, "")

    def test_debug_escreve_o_rastro_no_stdout(self):
        codigo, saida, _ = self.executar(
            ["--debug", "--com", str(self.entrada), str(self.pasta / "s.lzw")]
        )
        self.assertEqual(codigo, 0)
        self.assertIn('256 = (65, \'B\') "AB"', saida)

    def test_debug_na_descompressao_escreve_o_rastro(self):
        comprimido = self.pasta / "entrada.lzw"
        self.executar(["--com", str(self.entrada), str(comprimido)])

        codigo, saida, _ = self.executar(
            ["--debug", "--desc", str(comprimido), str(self.pasta / "restaurado.txt")]
        )
        self.assertEqual(codigo, 0)
        self.assertIn("passo", saida)


class TesteCliArquivosMalformados(TesteCliBase):
    def setUp(self):
        super().setUp()
        self.valido = comprimir(b"ABCABCABCABCABCABC")

    def _gravar(self, nome, conteudo):
        caminho = self.pasta / nome
        caminho.write_bytes(conteudo)
        return caminho

    def test_magia_errada_retorna_erro_e_nao_cria_saida(self):
        arquivo = self._gravar("magia.lzw", b"XXXX" + self.valido[4:])
        saida = self.pasta / "magia.txt"

        codigo, _, erro = self.executar(["--desc", str(arquivo), str(saida)])

        self.assertEqual(codigo, 1)
        self.assertIn("magia inválida", erro)
        self.assertFalse(saida.exists())

    def test_arquivo_truncado_retorna_erro(self):
        arquivo = self._gravar("truncado.lzw", self.valido[:-3])
        codigo, _, _ = self.executar(["--desc", str(arquivo), str(self.pasta / "t.txt")])
        self.assertEqual(codigo, 1)

    def test_tamanho_original_inconsistente_retorna_erro(self):
        arquivo = self._gravar("tamanho.lzw", escrever_cabecalho(999) + self.valido[16:])
        codigo, _, _ = self.executar(["--desc", str(arquivo), str(self.pasta / "t.txt")])
        self.assertEqual(codigo, 1)


if __name__ == "__main__":
    unittest.main()
