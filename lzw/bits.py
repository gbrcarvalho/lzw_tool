from lzw.formato import BITS_CODIGO


MASCARA_CODIGO = (1 << BITS_CODIGO) - 1
MASCARA_BYTE = 0xFF


class EscritorDeBits:
    """Empacota códigos de largura fixa em bytes, do bit mais significativo para o menos."""

    def __init__(self):
        self._saida = bytearray()
        self._acumulador = 0
        self._bits_no_acumulador = 0

    def escrever(self, codigo):
        """Acrescenta um código de BITS_CODIGO bits ao fluxo."""
        if not 0 <= codigo <= MASCARA_CODIGO:
            raise ValueError(f"código fora da faixa de {BITS_CODIGO} bits: {codigo}")

        self._acumulador = (self._acumulador << BITS_CODIGO) | codigo
        self._bits_no_acumulador += BITS_CODIGO

        while self._bits_no_acumulador >= 8:
            self._bits_no_acumulador -= 8
            self._saida.append((self._acumulador >> self._bits_no_acumulador) & MASCARA_BYTE)
            self._acumulador &= (1 << self._bits_no_acumulador) - 1

    def obter_bytes(self):
        """Retorna os bytes escritos; o último byte, se incompleto, é completado com zeros."""
        saida = bytearray(self._saida)
        if self._bits_no_acumulador > 0:
            saida.append((self._acumulador << (8 - self._bits_no_acumulador)) & MASCARA_BYTE)
        return bytes(saida)


class LeitorDeBits:
    """Lê códigos de largura fixa a partir de bytes, do bit mais significativo para o menos."""

    def __init__(self, dados):
        self._dados = dados
        self._posicao = 0
        self._acumulador = 0
        self._bits_no_acumulador = 0

    def ler(self):
        """Retorna o próximo código, ou None se não houver bits suficientes para um código completo."""
        while self._bits_no_acumulador < BITS_CODIGO:
            if self._posicao >= len(self._dados):
                return None
            self._acumulador = (self._acumulador << 8) | self._dados[self._posicao]
            self._posicao += 1
            self._bits_no_acumulador += 8

        self._bits_no_acumulador -= BITS_CODIGO
        codigo = (self._acumulador >> self._bits_no_acumulador) & MASCARA_CODIGO
        self._acumulador &= (1 << self._bits_no_acumulador) - 1
        return codigo
