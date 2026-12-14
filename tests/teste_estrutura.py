import contextlib
import io
import unittest

from lzw.cli import main


class TesteEstrutura(unittest.TestCase):
    def test_main_sem_argumentos_retorna_erro_de_uso(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([]), 2)


if __name__ == "__main__":
    unittest.main()
