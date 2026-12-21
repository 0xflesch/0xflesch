---
title: "Arquivos mentem o nome. Os bytes, não."
date: 2026-12-20T10:00:00-03:00
registro: 1
aliases: ["/01/"]
trilhas: ["forense"]
trilhaSonora: "Original Prankster — The Offspring"
description: "Abri um .mp3 em hexadecimal e ele entregou o formato, a versão, o tamanho da etiqueta, o título da música e até a taxa de bits, tudo nos primeiros 69 bytes."
---

A extensão de um arquivo é só uma sugestão escrita no nome. Quem diz o que o arquivo **é** são os primeiros bytes dele: a assinatura, também chamada de *magic number*. É assim que o comando `file`, os antivírus e as ferramentas de forense identificam um arquivo, independente de como ele foi batizado.

Para ver isso na prática, usei um MP3.

## O arquivo

O `original-prankster.mp3` (está na seção Arquivos, no fim) tem 1 segundo de silêncio e uma etiqueta com o nome da música e da banda. Não tem o áudio original: só o cabeçalho, que é o que importa aqui.

```console
$ xxd original-prankster.mp3 | head -5
00000000: 4944 3303 0000 0000 0037 5449 5432 0000  ID3......7TIT2..
00000010: 0014 0000 004f 7269 6769 6e61 6c20 5072  .....Original Pr
00000020: 616e 6b73 7465 7200 5450 4531 0000 000f  ankster.TPE1....
00000030: 0000 0054 6865 204f 6666 7370 7269 6e67  ...The Offspring
00000040: 00ff fb90 6400 0ff0 0000 6900 0000 0800  ....d.....i.....
```

Três coisas já dão para ver sem saber nada do formato: o arquivo começa com `ID3`, o título e o artista aparecem em texto puro, e em `0x41` surge um `ff fb`. Vamos por partes.

## O cabeçalho ID3

Um MP3 não tem cabeçalho de arquivo próprio. Ele é só uma sequência de quadros de áudio. A etiqueta ID3v2 é um bloco que alguém decidiu colar **na frente** desses quadros para guardar metadados. Os 10 primeiros bytes são sempre:

| bytes | campo | valor aqui |
|---|---|---|
| `49 44 33` | assinatura | “ID3” |
| `03 00` | versão e revisão | ID3v2.3.0 |
| `00` | flags | nenhuma |
| `00 00 00 37` | tamanho da etiqueta | 55 bytes |

### Por que o tamanho é “syncsafe”

O tamanho não é um inteiro comum de 32 bits. Cada um dos 4 bytes usa só os 7 bits de baixo; o bit mais alto é sempre 0. Para montar o número:

```python
tamanho = (b[0] << 21) | (b[1] << 14) | (b[2] << 7) | b[3]
```

O motivo é o áudio. Todo quadro MP3 começa com 11 bits ligados (já já a gente chega lá). Um player que procura o começo do som varre o arquivo atrás de um `ff` seguido de bits altos. Se o tamanho da etiqueta pudesse conter um `ff`, ele imitaria esse sinal. Com o bit mais alto sempre zerado, nenhum byte do tamanho passa de `7f`, e o cabeçalho nunca se confunde com áudio.

A conta fecha bonito: o tamanho **não inclui** os 10 bytes do cabeçalho, então o áudio começa em `10 + 55 = 65 = 0x41`. É exatamente onde aparece o `ff fb`.

### Os frames de texto

Dentro da etiqueta vêm os *frames*. Na versão 2.3 cada um tem 10 bytes de cabeçalho: 4 de identificador, 4 de tamanho (aqui sim um inteiro comum) e 2 de flags.

- `TIT2`, tamanho `0x14` = 20 bytes: 1 byte de codificação (`00`, ISO-8859-1), os 18 caracteres de “Original Prankster” e um `00` no fim.
- `TPE1`, tamanho `0x0f` = 15 bytes: codificação, “The Offspring” (13) e o `00`.

Metadado é dado. Em arquivos reais, a etiqueta costuma carregar também o programa que gerou o arquivo, datas, capa do álbum e às vezes comentários. Vale lembrar disso antes de compartilhar qualquer arquivo.

## O quadro de áudio: `ff fb 90 64`

Em `0x41` começa o primeiro quadro. O cabeçalho dele tem 32 bits:

```text
ff       fb       90       64
11111111 11111011 10010000 01100100
```

| bits | campo | valor |
|---|---|---|
| `11111111 111` | sincronismo | 11 bits ligados |
| `11` | versão | MPEG-1 |
| `01` | camada | Layer III (o “3” do MP3) |
| `1` | proteção | sem CRC |
| `1001` | bitrate | 128 kbps |
| `00` | amostragem | 44,1 kHz |
| `0` · `0` | padding · privado | — |
| `01` | canais | joint stereo |
| `10` · `0` · `1` · `00` | extensão · copyright · original · ênfase | — |

O `file` confirma lendo os mesmos bytes:

```console
$ file original-prankster.mp3
original-prankster.mp3: Audio file with ID3 version 2.3.0, contains: MPEG ADTS, layer III, v1, 128 kbps, 44.1 kHz, JntStereo
```

Para não depender de ninguém, escrevi um leitor de 30 e poucas linhas que faz o mesmo caminho: lê o ID3, pula a etiqueta e decodifica o quadro.

```console
$ python3 le_mp3.py original-prankster.mp3
ID3v2.3.0  flags=00000000  etiqueta=55 bytes
  TIT2: Original Prankster
  TPE1: The Offspring
áudio começa em 0x41: ff fb 90 64
  MPEG-1, Layer III, 128 kbps, 44100 Hz, joint stereo, sem CRC
```

## Cada formato tem a sua assinatura

| início do arquivo | texto | formato |
|---|---|---|
| `4D 5A` | `MZ` | executável Windows (iniciais de Mark Zbikowski) |
| `7F 45 4C 46` | `.ELF` | executável Linux |
| `50 4B 03 04` | `PK..` | ZIP (iniciais de Phil Katz); `.docx`, `.xlsx` e `.apk` também são ZIP |
| `25 50 44 46` | `%PDF` | PDF |
| `89 50 4E 47` | `.PNG` | PNG |
| `FF D8 FF` | `...` | JPEG |
| `49 44 33` | `ID3` | MP3 com etiqueta (sem ela, começa direto no `FF FB`) |

A assinatura do PNG merece um parêntese: `89 50 4E 47 0D 0A 1A 0A`. O `89` tem o bit alto ligado, o que denuncia canais que só transmitem 7 bits; o `0D 0A` e o `0A` denunciam conversões de quebra de linha; o `1A` interrompe o `type` do DOS. A assinatura foi desenhada para detectar corrupção, não só para identificar o formato.

## Por que isso importa em segurança

- **A extensão é só o nome.** Um programa renomeado para `musica.mp3` continua começando com `MZ` ou `7F 45 4C 46`. O teste está no [registro #03]({{< relref "/posts/03-165-bytes" >}}).
- **Validar upload pela extensão é validar o nome, não o arquivo.** O mínimo é conferir o conteúdo, como faz a libmagic, a biblioteca por trás do `file`.
- **E nem a assinatura basta sozinha.** Existem arquivos *poliglotas*, válidos em dois formatos ao mesmo tempo. Por isso, quando importa, o arquivo precisa ser processado (decodificado, convertido, reencodado), não só identificado.

## Roda aí

```console
$ xxd original-prankster.mp3 | head -5
$ file original-prankster.mp3
$ python3 le_mp3.py original-prankster.mp3
```

Sem `xxd`? `hexdump -C arquivo | head -5` mostra o mesmo, em outro formato. Teste com os seus próprios MP3s: a versão do ID3, o tamanho da etiqueta e os frames vão mudar, e é aí que fica divertido.

## Fontes

- [ID3 tag version 2.3.0](https://id3.org/id3v2.3.0), especificação informal (M. Nilsson, 1999)
- [MPEG Audio Frame Header](http://www.mp3-tech.org/programmer/frame_header.html), tabela de bits do cabeçalho do quadro
- [PNG Specification](https://www.w3.org/TR/png/), seção sobre a assinatura do arquivo
- [file / libmagic](https://www.darwinsys.com/file/), identificação de arquivos pelo conteúdo
