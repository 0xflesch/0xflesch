---
title: "Todos os bits desligados."
date: 2026-12-20T14:00:00-03:00
registro: 5
aliases: ["/05/"]
trilhas: ["cripto"]
trilhaSonora: "21st Century (Digital Boy) — Bad Religion"
description: "Minerei um bloco cujo hash começa com seis zeros (9.130.732 tentativas) e recalculei o hash do primeiro bloco do Bitcoin a partir dos 80 bytes do cabeçalho. Prova de trabalho, sem conversa de preço."
---

Este registro é sobre o mecanismo, não sobre moeda. A **prova de trabalho** é uma ideia simples de explicar e difícil de contornar: provar que você gastou esforço computacional, de um jeito que qualquer pessoa consegue conferir quase de graça.

O nome do perfil é “todos os bits ligados”. Na mineração, o objetivo é o contrário: achar um hash que comece com bits **desligados**.

## A regra do jogo

O SHA-256 transforma qualquer entrada em 256 bits que parecem aleatórios. Mudar um único caractere da entrada muda a saída inteira:

```text
dados = "0xFlesch | bloco #05 | 21st century digital boy | nonce=" + N

N=0  ab60f54820b007aca5635e46d55535f0678f08ec04dc0f654bc0a63f763fceda
N=1  545af98c50626d3a3fafcb5df0825f9771ae3c71a4bf6e3cb0cc3faac2acf58b
```

(Aqui, como no Bitcoin, o hash é aplicado duas vezes: `SHA-256(SHA-256(dados))`.)

A prova de trabalho é: **ache um N que faça o hash começar com uma quantidade de zeros**. Como a saída é imprevisível, não existe atalho. O único jeito é tentar N = 0, 1, 2, 3… até acertar. Esse N se chama *nonce*.

## Minerei aqui

```python {title="minera.py"}
import hashlib, sys
dados = (b'0xFlesch | bloco #05 | '
         b'21st century digital boy | nonce=')
h = lambda n: hashlib.sha256(hashlib.sha256(
        dados + str(n).encode()).digest()).hexdigest()
alvo, n = '0' * int(sys.argv[1]), 0
while not h(n).startswith(alvo): n += 1
print(n, h(n))
```

Rodei para 1 a 6 zeros, cada busca começando do zero:

| zeros | tentativas | média esperada (16ⁿ) | tempo |
|---|---|---|---|
| `0` | 8 | 16 | instantâneo |
| `00` | 315 | 256 | instantâneo |
| `000` | 2.881 | 4.096 | instantâneo |
| `0000` | 7.212 | 65.536 | 0,01 s |
| `00000` | 606.169 | 1.048.576 | 0,7 s |
| `000000` | **9.130.732** | 16.777.216 | 7,7 s |

Python puro, um núcleo, cerca de 1,2 milhão de hashes por segundo.

- **Cada zero a mais multiplica o trabalho por 16.** Um dígito hexadecimal tem 4 bits, e a chance de um dígito sair zero é 1 em 16.
- **Sorte conta.** Com 4 zeros eu achei em 7.212 tentativas, quando a média é 65.536. A média só aparece depois de muitas buscas.

O bloco de seis zeros:

```console
$ python3 minera.py 6
9130731 000000106c21d82a863b5dd4ce6dc8217a53107a8c477a51dc680e516c96520f
```

(O script mostra o nonce que funcionou, 9.130.731. Como a contagem começa em zero, foram 9.130.732 tentativas.)

## Difícil de achar, fácil de conferir

Quem recebe o bloco não precisa repetir os 9 milhões de tentativas. Basta uma conta:

```python
>>> import hashlib
>>> d = b'0xFlesch | bloco #05 | 21st century digital boy | nonce=9130731'
>>> hashlib.sha256(hashlib.sha256(d).digest()).hexdigest()
'000000106c21d82a863b5dd4ce6dc8217a53107a8c477a51dc680e516c96520f'
```

Essa assimetria é a sacada inteira. No Bitcoin, cada bloco aponta para o hash do anterior. Reescrever um bloco antigo obriga a refazer a prova de trabalho dele **e de todos os que vieram depois**. Milhares de máquinas que não confiam umas nas outras conseguem concordar sobre a ordem dos blocos com uma regra simples: vale a cadeia que acumulou mais trabalho.

## Recalculei o primeiro bloco do Bitcoin

O bloco 0, o *gênese*, foi minerado em 3 de janeiro de 2009. O cabeçalho de todo bloco tem 80 bytes, sempre com os mesmos campos:

```text
00000000: 0100 0000 0000 0000 0000 0000 0000 0000
00000010: 0000 0000 0000 0000 0000 0000 0000 0000
00000020: 0000 0000 3ba3 edfd 7a7b 12b2 7ac7 2c3e
00000030: 6776 8f61 7fc8 1bc3 888a 5132 3a9f b8aa
00000040: 4b1e 5e4a 29ab 5f49 ffff 001d 1dac 2b7c
```

| offset | bytes | campo | valor |
|---|---|---|---|
| `0x00` | 4 | versão | 1 |
| `0x04` | 32 | hash do bloco anterior | tudo zero (não há anterior) |
| `0x24` | 32 | merkle root | resumo das transações do bloco |
| `0x44` | 4 | horário | `29ab5f49` → 1231006505 → 03/01/2009 18:15:05 UTC |
| `0x48` | 4 | dificuldade (*bits*) | `0x1d00ffff` |
| `0x4c` | 4 | nonce | `1dac2b7c` → 2.083.236.893 |

Tudo em little-endian, de trás para frente, como no [registro #03]({{< relref "/posts/03-165-bytes" >}}). Aplicando o SHA-256 duas vezes nesses 80 bytes:

```console
$ python3 genesis.py
80 bytes -> 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f
```

É o hash oficial do bloco 0, o mesmo que qualquer explorador de blocos mostra. O hash sai do SHA-256 ao contrário e é exibido invertido por convenção, por isso os zeros aparecem no começo.

### O alvo de dificuldade

O campo `0x1d00ffff` é o alvo num formato compacto: os 3 últimos bytes (`00ffff`) são a mantissa e o primeiro (`0x1d` = 29) diz quantos bytes o número tem. O alvo é `0x00ffff × 256^(29−3)`:

```text
alvo   00000000ffff0000000000000000000000000000000000000000000000000000
gênese 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f
```

O hash precisa ser **menor ou igual** ao alvo, o que exige pelo menos 32 bits zerados no começo. O bloco 0 saiu com 43. No meu Python, achar um hash com os 10 zeros hexadecimais dele levaria uns 11 dias em média. A rede reajusta o alvo a cada 2016 blocos (cerca de duas semanas) para manter um bloco a cada 10 minutos, não importa quanta máquina esteja minerando.

O bloco 0 ainda traz, dentro da sua única transação, a manchete de um jornal daquele dia, uma prova de que ele não foi minerado antes daquela data.

## De onde veio a ideia

A prova de trabalho é mais velha que o Bitcoin. O **Hashcash**, proposto por Adam Back em 1997, usava exatamente esse mecanismo contra spam: cobrar uns segundos de CPU por e-mail é nada para quem manda um, e caro para quem manda um milhão. O artigo do Bitcoin cita o Hashcash como base da sua prova de trabalho.

## Roda aí

```console
$ python3 minera.py 4
$ python3 minera.py 5
$ python3 genesis.py
```

Troque o texto em `dados` pelo seu nome e veja quantas tentativas o seu bloco custa. Com 7 zeros, prepare um café; com 8, deixe rodando e vá dormir.

## Fontes

- [Satoshi Nakamoto (2008): Bitcoin: A Peer-to-Peer Electronic Cash System](https://bitcoin.org/bitcoin.pdf), seção 4, “Proof-of-Work”
- [Adam Back (2002): Hashcash, a Denial of Service Counter-Measure](http://www.hashcash.org/papers/hashcash.pdf)
- [Hashcash](https://en.wikipedia.org/wiki/Hashcash), resumo e histórico (proposto em 1997)
- [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final), especificação do SHA-256
- [Bloco 0 num explorador de blocos](https://mempool.space/block/000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f)
