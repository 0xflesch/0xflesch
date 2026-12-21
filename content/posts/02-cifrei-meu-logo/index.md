---
title: "Cifrei meu logo. Ele continuou lá."
date: 2026-12-20T11:00:00-03:00
registro: 2
aliases: ["/02/"]
trilhas: ["cripto"]
trilhaSonora: "Pretty Vacant — Sex Pistols"
description: "AES é seguro. AES no modo errado, não. Cifrei a mesma imagem com AES-ECB e AES-CTR, com a mesma chave, e contei os blocos: 51 diferentes contra 15.552."
---

Um texto cifrado deveria parecer vazio de sentido, ruído puro. Para testar isso, peguei o meu próprio logo e cifrei com AES-128 duas vezes, com **a mesma chave**: uma no modo ECB e outra no modo CTR. O resultado:

{{< imagens arquivos="original.png, aes-ecb.png, aes-ctr.png" alts="Logo original: F de quadrados pretos sobre fundo vermelho | Logo cifrado com AES-ECB: listras coloridas, mas o F continua visível | Logo cifrado com AES-CTR: ruído sem forma nenhuma" legenda="Original · AES-ECB · AES-CTR. Mesma chave, mesma imagem de 288×288 pixels." >}}

No ECB, o F aparece inteiro. Até o bit fora do lugar ganha uma cor própria. No CTR, é ruído.

## Como o experimento foi feito

A imagem está em PPM (P6), o formato de imagem mais simples que existe: um cabeçalho de texto seguido dos pixels crus, 3 bytes (R, G, B) por pixel.

```console
$ head -c 15 logo.ppm | xxd
00000000: 5036 0a32 3838 2032 3838 0a32 3535 0a    P6.288 288.255.
```

O truque é manter o cabeçalho intacto e cifrar só os pixels. Assim o resultado continua sendo uma imagem válida, e dá para **ver** o texto cifrado.

```bash {title="comandos.sh"}
KEY=$(openssl rand -hex 16)
IV=$(openssl rand -hex 16)
head -c 15 logo.ppm > ecb.ppm
tail -c +16 logo.ppm | openssl enc -aes-128-ecb -K "$KEY" -nopad >> ecb.ppm
head -c 15 logo.ppm > ctr.ppm
tail -c +16 logo.ppm | openssl enc -aes-128-ctr -K "$KEY" -iv "$IV" >> ctr.ppm
```

O `-nopad` funciona porque o corpo tem 288 × 288 × 3 = 248.832 bytes, múltiplo exato de 16.

## O que o ECB faz de errado

O AES cifra blocos de 16 bytes. O **modo de operação** decide como encadear esses blocos.

- **ECB:** cada bloco é cifrado sozinho, `C = AES(K, P)`. Mesmo bloco de entrada, mesmo bloco de saída, sempre.
- **CTR:** o AES cifra um contador que muda a cada bloco, e o resultado é combinado com os dados por XOR, `C = P ⊕ AES(K, nonce ‖ contador)`. Blocos de entrada iguais viram saídas diferentes.

A primeira linha da imagem é vermelha. Os 16 primeiros bytes são 5 pixels e um terço:

```text
entrada:  ff 3b 23 ff 3b 23 ff 3b 23 ff 3b 23 ff 3b 23 ff
AES-ECB:  fe 5a ea e9 f6 1b 7a e6 24 94 f5 f9 36 bc ab 02
```

Toda vez que esse bloco aparece na imagem, ele vira exatamente aquilo. Contei os blocos:

```console
$ python3 conta_blocos.py logo.ppm
15552 blocos, 51 diferentes
mais comum (4401x): 23 ff 3b 23 ff 3b 23 ff 3b 23 ff 3b 23 ff 3b 23
$ python3 conta_blocos.py ecb.ppm
15552 blocos, 51 diferentes
mais comum (4401x): 21 e4 e4 52 0f 90 41 57 2a de 7a 64 9e 15 c2 d8
$ python3 conta_blocos.py ctr.ppm
15552 blocos, 15552 diferentes
mais comum (1x): a6 2c 0a f9 bf c0 73 9b ff 5b 70 6e 53 9e 68 40
```

O ECB preservou **exatamente** a estrutura de repetição do original: 51 blocos diferentes antes, 51 depois. Ele trocou cada bloco por outro, como uma tabela de substituição gigante. Quem olha o resultado não sabe as cores, mas vê as formas.

### Por que listras verticais

Um pixel tem 3 bytes e um bloco tem 16. O padrão de uma área de cor uniforme só se repete a cada 48 bytes (o mínimo múltiplo comum de 3 e 16), ou seja, a cada 3 blocos. Por isso cada cor vira um ciclo de 3 blocos cifrados diferentes, e não um bloco só. E como cada linha tem 288 × 3 = 864 bytes, exatamente 54 blocos, o ciclo se alinha de uma linha para a outra e forma listras verticais. Em uma imagem de 600 pixels de largura, por exemplo, as listras saem inclinadas.

## Isso já aconteceu

- **Adobe, 2013.** As senhas de mais de 150 milhões de contas vazaram cifradas com 3DES em ECB, todas com a mesma chave. Senhas iguais viravam textos cifrados iguais, e as dicas de senha estavam em texto claro ao lado. Cruzando as dicas de milhares de usuários com o mesmo bloco cifrado, pesquisadores descobriram as senhas mais comuns sem nunca quebrar o 3DES.
- **Zoom, 2020.** O Citizen Lab mostrou que o áudio e o vídeo das reuniões eram cifrados com uma única chave AES-128 em ECB, compartilhada por todos os participantes, enquanto a documentação falava em AES-256. A empresa migrou depois para AES-256-GCM.

## O que usar

1. **ECB: nunca para dados.** Só faz sentido para cifrar um único bloco, e mesmo assim raramente.
2. **CTR e CBC escondem o padrão**, porque usam um IV ou nonce. Mas não detectam adulteração. No CTR é pior: inverter um bit do texto cifrado inverte exatamente o mesmo bit do texto decifrado, sem erro nenhum.
3. **Use cifra autenticada (AEAD):** AES-GCM ou ChaCha20-Poly1305. Ela cifra **e** detecta qualquer alteração. A regra que não se negocia: o nonce nunca se repete com a mesma chave.

{{< aviso titulo="não é a cifra, é o modo" >}}
O AES não falhou em nenhum dos casos acima. O que falhou foi a escolha do modo. Em criptografia, a maior parte dos problemas reais está em como as peças são montadas, não nas peças.
{{< /aviso >}}

## Roda aí

Baixe o `logo.ppm` e o `comandos.sh` na seção Arquivos, ou converta qualquer imagem sua para PPM (`convert foto.png foto.ppm` com ImageMagick). O tamanho do cabeçalho muda com a resolução: confira com `head -c 20 foto.ppm | xxd` antes de ajustar o `head -c` e o `tail -c`.

## Fontes

- [NIST SP 800-38A](https://csrc.nist.gov/pubs/sp/800/38/a/final), modos de operação de cifras de bloco (ECB, CBC, CFB, OFB, CTR)
- [Citizen Lab (2020): Move Fast and Roll Your Own Crypto](https://citizenlab.ca/2020/04/move-fast-roll-your-own-crypto-a-quick-look-at-the-confidentiality-of-zoom-meetings/)
- [Filippo Valsorda: Analyzing the Adobe leaked passwords](https://filippo.io/analyzing-the-adobe-leaked-passwords)
- [RFC 8439](https://www.rfc-editor.org/rfc/rfc8439), ChaCha20 e Poly1305
