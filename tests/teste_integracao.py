import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.gerar_corpus import gerar_corpus


LZW_TOOL = Path(__file__).resolve().parent.parent / "lzw_tool"


def md5_de(caminho):
    return hashlib.md5(Path(caminho).read_bytes()).hexdigest()


class TesteIntegracaoComCorpus(unittest.TestCase):
    def test_todos_os_arquivos_do_corpus_restauram_identicos(self):
        with tempfile.TemporaryDirectory() as pasta:
            pasta = Path(pasta)
            for original in gerar_corpus(pasta / "corpus"):
                with self.subTest(arquivo=original.name):
                    comprimido = pasta / (original.name + ".lzw")
                    restaurado = pasta / (original.name + ".restaurado")

                    self._executar("--com", original, comprimido)
                    self._executar("--desc", comprimido, restaurado)

                    self.assertEqual(md5_de(restaurado), md5_de(original))
                    self.assertEqual(restaurado.read_bytes(), original.read_bytes())

    def _executar(self, modo, entrada, saida):
        resultado = subprocess.run(
            [sys.executable, str(LZW_TOOL), modo, str(entrada), str(saida)],
            capture_output=True,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
