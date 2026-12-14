from lzw.bits import LeitorDeBits
from lzw.eventos import EventoDicionarioCheio, EventoNovaEntrada, EventoPasso
from lzw.formato import ErroFormato, MAX_CODIGOS, TAMANHO_CABECALHO, ler_cabecalho


PRIMEIRO_CODIGO_COMPOSTO = 256


def descomprimir(dados, receptor_eventos=None):
    """Descomprime dados gerados por comprimir(), validando o cabeçalho e o tamanho original."""
    cabecalho = ler_cabecalho(dados)
    leitor = LeitorDeBits(dados[TAMANHO_CABECALHO:])
    tamanho_original = cabecalho.tamanho_original

    if tamanho_original == 0:
        if leitor.ler() is not None:
            raise ErroFormato("arquivo com dados após cabeçalho de arquivo vazio")
        return b""

    rastreio = receptor_eventos is not None
    tabela_prefixos = [0] * MAX_CODIGOS
    tabela_sufixos = list(range(256)) + [0] * (MAX_CODIGOS - 256)

    primeiro_codigo = leitor.ler()
    if primeiro_codigo is None:
        raise ErroFormato(f"nenhum código para um arquivo de {tamanho_original} bytes")
    if primeiro_codigo > 255:
        raise ErroFormato(f"primeiro código {primeiro_codigo} deve ser um byte de 0 a 255")

    cadeia_anterior = bytes([primeiro_codigo])
    codigo_anterior = primeiro_codigo
    saida = bytearray(cadeia_anterior)
    proximo_codigo = PRIMEIRO_CODIGO_COMPOSTO
    numero_passo = 1
    if rastreio:
        receptor_eventos(EventoPasso(numero_passo, cadeia_anterior, primeiro_codigo))

    while len(saida) < tamanho_original:
        codigo_lido = leitor.ler()
        if codigo_lido is None:
            raise ErroFormato(
                f"dados terminam em {len(saida)} bytes, antes dos {tamanho_original} esperados"
            )

        if codigo_lido < proximo_codigo:
            cadeia = expandir_codigo(codigo_lido, tabela_prefixos, tabela_sufixos)
        elif codigo_lido == proximo_codigo:
            cadeia = cadeia_anterior + cadeia_anterior[:1]
        else:
            raise ErroFormato(
                f"código {codigo_lido} inexistente; próximo código livre é {proximo_codigo}"
            )

        numero_passo += 1
        if rastreio:
            receptor_eventos(EventoPasso(numero_passo, cadeia, codigo_lido))

        if proximo_codigo < MAX_CODIGOS:
            tabela_prefixos[proximo_codigo] = codigo_anterior
            tabela_sufixos[proximo_codigo] = cadeia[0]
            if rastreio:
                nova_cadeia = cadeia_anterior + cadeia[:1]
                receptor_eventos(
                    EventoNovaEntrada(proximo_codigo, codigo_anterior, cadeia[0], nova_cadeia)
                )
            proximo_codigo += 1
            if rastreio and proximo_codigo == MAX_CODIGOS:
                receptor_eventos(EventoDicionarioCheio(MAX_CODIGOS))

        saida.extend(cadeia)
        cadeia_anterior = cadeia
        codigo_anterior = codigo_lido

    if len(saida) != tamanho_original:
        raise ErroFormato(
            f"arquivo descomprimido tem {len(saida)} bytes; esperado {tamanho_original}"
        )
    if leitor.ler() is not None:
        raise ErroFormato("há códigos após os dados necessários para o tamanho original")

    return bytes(saida)


def expandir_codigo(codigo, tabela_prefixos, tabela_sufixos):
    """Reconstrói a cadeia de bytes representada por um código percorrendo prefixos até a raiz."""
    pedacos = bytearray()
    while codigo >= PRIMEIRO_CODIGO_COMPOSTO:
        pedacos.append(tabela_sufixos[codigo])
        codigo = tabela_prefixos[codigo]
    pedacos.append(codigo)
    pedacos.reverse()
    return bytes(pedacos)
