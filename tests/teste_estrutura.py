import unittest

from lzw.cli import main


class TesteEstrutura(unittest.TestCase):
    def test_main_retorna_zero(self):
        self.assertEqual(main([]), 0)


if __name__ == "__main__":
    unittest.main()
