from lzw.bits import EscritorDeBits
from lzw.eventos import EventoDicionarioCheio, EventoNovaEntrada, EventoPasso
from lzw.formato import MAX_CODIGOS, escrever_cabecalho


PRIMEIRO_CODIGO_COMPOSTO = 256


def comprimir(dados, receptor_eventos=None):
    """Comprime dados com LZW de códigos de 12 bits; o dicionário congela ao atingir MAX_CODIGOS."""
    if not dados:
        return escrever_cabecalho(0)

    rastreio = receptor_eventos is not None
    cadeias = {codigo: bytes([codigo]) for codigo in range(256)} if rastreio else None

    escritor = EscritorDeBits()
    dicionario = {}
    proximo_codigo = PRIMEIRO_CODIGO_COMPOSTO
    numero_passo = 1

    iterador = iter(dados)
    codigo_atual = next(iterador)

    for byte_atual in iterador:
        chave = (codigo_atual << 8) | byte_atual
        codigo_existente = dicionario.get(chave)
        if codigo_existente is not None:
            codigo_atual = codigo_existente
            continue

        escritor.escrever(codigo_atual)
        if rastreio:
            receptor_eventos(EventoPasso(numero_passo, cadeias[codigo_atual], codigo_atual))
            numero_passo += 1

        if proximo_codigo < MAX_CODIGOS:
            dicionario[chave] = proximo_codigo
            if rastreio:
                cadeia = cadeias[codigo_atual] + bytes([byte_atual])
                cadeias[proximo_codigo] = cadeia
                receptor_eventos(EventoNovaEntrada(proximo_codigo, codigo_atual, byte_atual, cadeia))
            proximo_codigo += 1
            if rastreio and proximo_codigo == MAX_CODIGOS:
                receptor_eventos(EventoDicionarioCheio(MAX_CODIGOS))

        codigo_atual = byte_atual

    escritor.escrever(codigo_atual)
    if rastreio:
        receptor_eventos(EventoPasso(numero_passo, cadeias[codigo_atual], codigo_atual))

    return escrever_cabecalho(len(dados)) + escritor.obter_bytes()
