# LZW — Compressão de Dados (MATA54 — 2026.2)

**Integrante:** Gabriel Silva Carvalho - 216122608

Implementação do algoritmo LZW para compressão e descompressão de arquivos binários e de texto, em Python 3.12, usando apenas a biblioteca padrão.

---

## 1. Compilação e execução

### Ambiente de referência (Ubuntu 24.04, Python 3.12, `make`)

```bash
make                                  # torna lzw_tool executável (chmod +x)
./lzw_tool --com entrada.txt saida.lzw
./lzw_tool --desc saida.lzw restaurado.txt
./lzw_tool --debug --com teste.txt teste.lzw
./lzw_tool --debug --desc teste.lzw teste_restaurado.txt
make test                             # executa a suíte de testes
make clean                            # remove __pycache__ e a pasta saida/
```

### Sintaxe

```
lzw_tool [--debug] (--com | --desc) arquivo_entrada arquivo_saida
```

- `--com`: comprime `arquivo_entrada` em `arquivo_saida`.
- `--desc`: descomprime `arquivo_entrada` em `arquivo_saida`.
- `--debug`: opcional, deve ser o primeiro argumento. Imprime na saída padrão o rastro passo a passo (string atual, código emitido ou lido e novas entradas do dicionário).

Códigos de retorno: `0` sucesso; `1` erro de execução (arquivo não encontrado, arquivo comprimido inválido, erro de leitura ou escrita); `2` erro de uso (argumentos inválidos). As mensagens de erro vão para a saída de erro (stderr).

---

## 2. Versão implementada

- **Largura dos códigos:** fixa em **12 bits**, com máximo de **4096 códigos** (0 a 4095).
- **Dicionário cheio:** estratégia de **congelamento**. Ao atingir 4096 entradas, o codificador deixa de inserir novas entradas e continua comprimindo com o que já aprendeu. O decodificador segue exatamente a mesma regra, no mesmo ponto da sequência.
- **Ordem dos bits:** MSB first (do bit mais significativo para o menos significativo). Dois códigos de 12 bits ocupam exatamente 3 bytes.

---

## 3. Estruturas de dados

### Compressão

Dicionário implementado com `dict` do Python, com chave `(código_prefixo << 8) | byte_sufixo` e valor igual ao código. Cada entrada é identificada pelo par (código do prefixo, byte), e não pela string completa. Assim, cada passo da compressão faz uma busca de tempo esperado O(1), independentemente do comprimento das sequências aprendidas.

Usar a string inteira como chave tornaria cada busca proporcional ao seu tamanho, o que o enunciado proíbe.

### Descompressão

Dois vetores de tamanho 4096: `tabela_prefixos` e `tabela_sufixos`. O código lido é usado diretamente como índice, então o acesso a cada entrada é O(1). A cadeia de uma entrada é reconstruída percorrendo a cadeia de prefixos até a raiz (0 a 255) e invertendo o resultado. O custo total dessa expansão é linear no tamanho da saída, porque cada byte produzido é percorrido uma única vez.

O caso especial KwKwK (código lido igual ao próximo código livre) é tratado explicitamente: a cadeia é a cadeia anterior seguida de seu primeiro byte.

---

## 4. Formato do arquivo comprimido

### Cabeçalho (16 bytes)

| Offset | Tamanho | Campo | Valor |
|---|---|---|---|
| 0 | 4 | magia | `LZW1` (ASCII) |
| 4 | 1 | versão | `1` |
| 5 | 1 | bits por código | `12` |
| 6 | 2 | máximo de códigos | `4096`, little-endian |
| 8 | 8 | tamanho original | número de bytes do arquivo de entrada, little-endian |

### Dados

Sequência de códigos de 12 bits, empacotados MSB first. Os códigos são gravados na ordem em que foram emitidos.

- **Padding:** o último byte pode ter bits não usados, preenchidos com zero. Isso ocorre quando o número total de bits não é múltiplo de 8 (sobram 0 ou 4 bits).
- **Término:** o descompressor encerra ao produzir exatamente `tamanho original` bytes. Se faltarem bits para um código completo antes disso, ou se sobrar um código completo depois, o arquivo é considerado malformado e o programa retorna erro.
- **Arquivo vazio:** gera apenas o cabeçalho, com tamanho original zero.

---

## 5. Estratégia de dicionário cheio

O codificador insere uma nova entrada a cada código emitido, enquanto o próximo código livre for menor que 4096. Ao atingir esse limite, o dicionário fica congelado.

O decodificador insere a entrada uma etapa atrás do codificador, porque só conhece a string do novo código depois de lê-lo. Ele usa a mesma condição (próximo código livre menor que 4096), então as duas partes congelam no mesmo ponto da sequência. Essa simetria é verificada por um teste que compara a sequência de códigos emitida com a sequência de códigos lida, em um arquivo que enche o dicionário.

---

## 6. Taxas de compressão

Taxa = tamanho comprimido / tamanho original. Valores abaixo de 1 indicam redução.

### Arquivos de teste (gerados por `tests/gerar_corpus.py`)

| Categoria | Arquivo | Original (bytes) | Comprimido (bytes) | Taxa |
|---|---|---|---|---|
| Redundante | `texto.txt` (código-fonte do projeto, repetido) | 45 540 | 17 539 | 0,385 |
| Redundante | `imagem.bmp` (blocos sintéticos de 32×32 pixels de cor uniforme, 256×256, 24 bits) | 196 662 | 107 418 | 0,546 |
| Já comprimido (simulado) | `binario.bin` (dados aleatórios) | 300 000 | 425 908 | 1,420 |
| Borda | `vazio.bin` | 0 | 16 | — |
| Borda | `um_byte.bin` | 1 | 18 | 18,000 |
| Borda | `byte_repetido.bin` (100 000 bytes iguais) | 100 000 | 687 | 0,007 |

### Arquivos de 20 MB (medidos pelo `lzw_tool`, Windows, Python 3.12)

| Arquivo (20 MB) | Taxa | Compressão | Descompressão |
|---|---|---|---|
| Texto (código-fonte repetido) | 0,280 | 6,1 s | 6,8 s |
| Binário aleatório | 1,420 | 14,4 s | 24,7 s |

O limite estipulado é de 60 s por operação.

### Comentários sobre os resultados

- **Texto e código-fonte** têm muita redundância (palavras e trechos se repetem), e o dicionário aprende rapidamente essas sequências. A taxa fica abaixo de 0,4.
- **Byte repetido** é o caso mais favorável: as sequências crescem rapidamente, e cada código passa a representar um bloco cada vez maior.
- **Binário aleatório** não tem padrão a aprender. Quase todos os códigos cobrem um ou dois bytes, e cada código ocupa 12 bits. Como cada código representa pelo menos um byte, o teto teórico é 12/8 = 1,5. A taxa medida (1,42) fica próxima desse teto, como esperado para arquivos já comprimidos (JPG, PDF, ZIP). O enunciado não penaliza esse comportamento.
- **Arquivos muito pequenos** (vazio e 1 byte) ficam maiores que a entrada por causa do cabeçalho de 16 bytes.
- **BMP:** a imagem sintética é formada por blocos de cor uniforme, então cada linha repete as mesmas sequências de pixels e o dicionário aprende esses padrões. A taxa fica em 0,546. Imagens reais, com áreas uniformes ou padrões repetidos, tendem a reduzir de forma semelhante. Imagens com muito ruído ou detalhe fino reduzem menos.

---

## 7. Testes

A suíte usa `unittest` (biblioteca padrão) e cobre:

- manipulação de bits (empacotamento de 12 bits, padding, leitura parcial);
- cabeçalho do formato (campos, validação e erros);
- roundtrip de arquivos vazios, de 1 byte, repetidos, KwKwK, texto, todos os bytes e aleatórios;
- dicionário cheio (congelamento e evento emitido uma vez);
- simetria entre códigos emitidos e códigos lidos;
- rastro de depuração (tabela do enunciado para `ABABABA`);
- CLI (parâmetros inválidos, códigos de retorno, arquivos malformados, `--debug`);
- integração com o executável `lzw_tool` sobre o corpus de teste, comparando md5 e bytes.

---

## 8. Estrutura do projeto

```
lzw_tool            executável (hashbang #!/usr/bin/env python3)
lzw_tool.bat        execução no Windows (usa .venv)
Makefile            all, test e clean
lzw/
  cli.py            interpretação de argumentos, códigos de retorno
  codificador.py    compressão LZW
  decodificador.py  descompressão LZW
  bits.py           escrita e leitura de códigos de 12 bits
  formato.py        cabeçalho do arquivo e validação
  eventos.py        eventos emitidos pelo algoritmo para rastreio
  depuracao.py      formatação do rastro (--debug)
tests/
  teste_*.py        suíte de testes
  gerar_corpus.py   geração dos arquivos de teste
```

A separação em camadas é intencional: a CLI não conhece detalhes do algoritmo, o algoritmo não imprime nada e só emite eventos quando recebe um receptor, e a depuração é o único módulo que formata o rastro.
