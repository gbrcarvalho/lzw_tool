from lzw.eventos import EventoDicionarioCheio, EventoNovaEntrada, EventoPasso


LARGURA_PASSO = 6
LARGURA_STRING = 12
LARGURA_CODIGO = 8


class FormatadorRastro:
    """Recebe os eventos do algoritmo e escreve a tabela passo a passo no fluxo de texto."""

    def __init__(self, fluxo):
        self._fluxo = fluxo
        self._passo_pendente = None
        self._fluxo.write(
            f"{'passo':<{LARGURA_PASSO}} {'string':<{LARGURA_STRING}} "
            f"{'código':<{LARGURA_CODIGO}} nova entrada\n"
        )

    def __call__(self, evento):
        if isinstance(evento, EventoPasso):
            self._descarregar_pendente()
            self._passo_pendente = evento
        elif isinstance(evento, EventoNovaEntrada):
            self._escrever_linha(self._passo_pendente, self._descrever_entrada(evento))
            self._passo_pendente = None
        elif isinstance(evento, EventoDicionarioCheio):
            self._descarregar_pendente()
            self._fluxo.write(f"-- dicionário cheio ({evento.codigo_limite} códigos): congelado --\n")

    def finalizar(self):
        """Escreve o último passo, que não tem nova entrada."""
        self._descarregar_pendente()

    def _descarregar_pendente(self):
        if self._passo_pendente is not None:
            self._escrever_linha(self._passo_pendente, "-")
            self._passo_pendente = None

    def _escrever_linha(self, passo, nova_entrada):
        self._fluxo.write(
            f"{passo.numero_passo:<{LARGURA_PASSO}} "
            f"{_texto_visivel(passo.cadeia_atual):<{LARGURA_STRING}} "
            f"{passo.codigo_emitido:<{LARGURA_CODIGO}} {nova_entrada}\n"
        )

    def _descrever_entrada(self, entrada):
        sufixo = _texto_visivel(bytes([entrada.byte_sufixo]))
        return (
            f"{entrada.codigo} = ({entrada.codigo_prefixo}, '{sufixo}') "
            f'"{_texto_visivel(entrada.cadeia)}"'
        )


def criar_receptor_rastro(fluxo):
    """Cria o receptor de eventos que escreve o rastro em fluxo (use finalizar() ao terminar)."""
    return FormatadorRastro(fluxo)


def _texto_visivel(dados):
    return "".join(chr(byte) if 32 <= byte < 127 else f"\\x{byte:02x}" for byte in dados)
