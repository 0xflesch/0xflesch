---
title: "Esta frase esconde 120 caracteres."
date: 2026-12-20T13:00:00-03:00
registro: 4
aliases: ["/04/"]
trilhas: ["privacidade", "forense"]
trilhaSonora: "Know Your Enemy — Green Day"
description: "Caracteres de largura zero viram zeros e uns que ninguém vê, sobrevivem ao copiar e colar e podem marcar um texto com a identidade de quem o recebeu. Como funciona, como detectar e como limpar."
---

Esta mensagem parece normal:

```text
reunião confirmada: sexta, 10h.
```

São 32 caracteres visíveis, contando a quebra de linha. O arquivo tem 152.

```console
$ wc -m -c limpa.txt mensagem.txt
 32  33 limpa.txt
152 393 mensagem.txt
```

(Use um terminal em UTF-8 para o `wc -m` contar caracteres e não bytes. Se precisar, rode com `LC_ALL=C.UTF-8`.)

## Os bytes contam outra história

```console
$ xxd mensagem.txt | head -3
00000000: 7265 756e 69c3 a36f e280 8be2 808c e280  reuni..o........
00000010: 8ce2 808b e280 8ce2 808b e280 8ce2 808c  ................
00000020: e280 8be2 808c e280 8ce2 808b e280 8ce2  ................
```

Depois de `reuni` e do `ã` (que em UTF-8 ocupa dois bytes, `c3 a3`) e do `o`, começa uma sequência que só alterna dois padrões de 3 bytes: `e2 80 8b` e `e2 80 8c`. São dois caracteres Unicode que não desenham nada na tela:

| código | nome | em UTF-8 | uso aqui |
|---|---|---|---|
| `U+200B` | ZERO WIDTH SPACE | `e2 80 8b` | bit 0 |
| `U+200C` | ZERO WIDTH NON-JOINER | `e2 80 8c` | bit 1 |

Eles existem por bons motivos: o primeiro indica onde uma palavra longa pode quebrar de linha, o segundo impede que duas letras se liguem em escritas como o persa. Mas, como não aparecem, servem para esconder informação.

### Por que 3 bytes

Em UTF-8, caracteres entre `U+0800` e `U+FFFF` usam o molde `1110xxxx 10xxxxxx 10xxxxxx`. O `U+200B` em binário é `0010 000000 001011`. Encaixando os bits no molde: `11100010 10000000 10001011`, ou seja, `e2 80 8b`.

## O esquema

Cada byte do segredo vira 8 caracteres invisíveis. A letra `k`, por exemplo, é `0x6b`, que em binário é `01101011`:

```text
0 → U+200B   1 → U+200C   1 → U+200C   0 → U+200B
1 → U+200C   0 → U+200B   1 → U+200C   1 → U+200C
```

O segredo aqui é `know your enemy`: 15 letras × 8 bits = **120 caracteres invisíveis**, 360 bytes, todos colados depois de “reunião”.

```python {title="esconde.py"}
import sys

visivel, segredo = sys.argv[1], sys.argv[2]
bits = ''.join(f'{b:08b}' for b in segredo.encode('utf-8'))
invisivel = ''.join('\u200c' if b == '1' else '\u200b' for b in bits)
primeira, resto = visivel.split(' ', 1)
print(primeira + invisivel + ' ' + resto)
```

```python {title="revela.py"}
import sys
t = open(sys.argv[1], encoding='utf-8').read()
b = ''.join('1' if c == '\u200c' else '0' for c in t if c in '\u200b\u200c')
print(bytes(int(b[i:i+8], 2) for i in range(0, len(b), 8)).decode())
```

```console
$ python3 esconde.py 'reunião confirmada: sexta, 10h.' 'know your enemy' > mensagem.txt
$ python3 revela.py mensagem.txt
know your enemy
```

## Para que isso serve

**Rastrear vazamento (canary trap).** Você manda o mesmo texto para dez pessoas, cada uma com um identificador invisível diferente. Se o texto aparecer copiado e colado em outro lugar, o identificador vai junto e aponta de qual cópia ele saiu. A técnica de mandar versões ligeiramente diferentes para descobrir quem vazou é antiga em contrainteligência; os caracteres invisíveis só a tornam imperceptível.

**O outro lado.** Qualquer texto que você copia de algum lugar pode estar carregando um identificador sem você saber. É uma questão de privacidade: o que você repassa pode dizer de onde veio, e de quem.

**Os limites.**

- Print de tela não carrega nada: o identificador só sobrevive enquanto o texto for texto.
- Alguns aplicativos e sistemas removem ou normalizam esses caracteres.
- Colar “sem formatação” **não** resolve. Eles não são formatação, são caracteres como quaisquer outros.

## Detectar e limpar

O `cat -v` mostra os bytes fora do ASCII em vez de desenhá-los:

```console
$ cat -v mensagem.txt | head -c 40
reuniM-CM-#oM-bM-^@M-^KM-bM-^@M-^LM-bM-^
```

O `grep` com expressões no estilo Perl encontra qualquer um deles. Incluí também o `U+200D` (zero width joiner), o `U+2060` (word joiner) e o `U+FEFF` (o BOM, que no meio de um texto também é invisível):

```console
$ grep -cP '[\x{200B}-\x{200D}\x{2060}\x{FEFF}]' mensagem.txt limpa.txt
mensagem.txt:1
limpa.txt:0
```

E o `perl` remove todos de uma vez:

```console
$ perl -CSD -pe 's/[\x{200B}-\x{200D}\x{2060}\x{FEFF}]//g' mensagem.txt > limpo.txt
$ cmp limpo.txt limpa.txt && echo "idêntico ao original"
idêntico ao original
```

{{< aviso titulo="um cuidado" >}}
Remover esses caracteres de qualquer texto pode quebrar escritas que precisam deles, como persa, árabe, hindi e alguns emojis compostos, que usam o `U+200D`. Para texto em português, pode limpar sem medo.
{{< /aviso >}}

## Roda aí

Baixe o `esconde.py`, o `revela.py` e a `mensagem.txt` na seção Arquivos. Teste esconder seu nome numa frase, colar em um app de mensagens, copiar de volta e rodar o `revela.py`. Cada app trata esses caracteres de um jeito, e o resultado diz muito sobre ele.

## Fontes

- [Unicode: tabela General Punctuation (U+2000–U+206F)](https://www.unicode.org/charts/PDF/U2000.pdf), onde estão o `U+200B` e o `U+200C`
- [Canary trap](https://en.wikipedia.org/wiki/Canary_trap), a técnica de rastrear vazamentos com versões diferentes de um mesmo texto
