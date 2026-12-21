---
title: "165 bytes. Um programa inteiro."
date: 2026-12-20T12:00:00-03:00
registro: 3
aliases: ["/03/"]
trilhas: ["reversa", "linux"]
trilhaSonora: "Punks Not Dead — The Exploited"
description: "Montei byte a byte um executável Linux que imprime “punks not dead”. Sem compilador, sem libc, sem main: cabeçalho, 30 bytes de código e o texto. O arquivo inteiro cabe numa tela."
---

Um “hello world” compilado com gcc tem dezenas de kilobytes. A maior parte disso é estrutura para o linker, para o depurador e para a biblioteca C. Para o **kernel** rodar um programa, ele precisa de muito menos. Quanto menos?

## Quatro tamanhos para a mesma frase

O mesmo programa em C, que só imprime `punks not dead`:

```c {title="hello.c"}
#include <stdio.h>
int main(void) { puts("punks not dead"); return 0; }
```

| como foi gerado | tamanho |
|---|---|
| `gcc -static` (leva a libc junto) | 785.336 bytes |
| `gcc -O2` (dinâmico, o normal) | 15.960 bytes |
| `gcc -O2` + `strip` (sem símbolos) | 14.472 bytes |
| montado à mão | **165 bytes** |

gcc 13.3, x86-64, Ubuntu 24.04. O manual é uns 97 vezes menor que o normal.

## O arquivo inteiro

```console
$ ./punk
punks not dead
$ xxd punk
00000000: 7f45 4c46 0201 0100 0000 0000 0000 0000  .ELF............
00000010: 0200 3e00 0100 0000 7800 4000 0000 0000  ..>.....x.@.....
00000020: 4000 0000 0000 0000 0000 0000 0000 0000  @...............
00000030: 0000 0000 4000 3800 0100 0000 0000 0000  ....@.8.........
00000040: 0100 0000 0500 0000 0000 0000 0000 0000  ................
00000050: 0000 4000 0000 0000 0000 4000 0000 0000  ..@.......@.....
00000060: a500 0000 0000 0000 a500 0000 0000 0000  ................
00000070: 0010 0000 0000 0000 b801 0000 0089 c748  ...............H
00000080: 8d35 1000 0000 ba0f 0000 000f 05b8 3c00  .5............<.
00000090: 0000 31ff 0f05 7075 6e6b 7320 6e6f 7420  ..1...punks not 
000000a0: 6465 6164 0a                             dead.
```

São quatro partes, uma depois da outra:

| bytes | parte | tamanho |
|---|---|---|
| `0x00`–`0x3f` | cabeçalho ELF | 64 |
| `0x40`–`0x77` | program header | 56 |
| `0x78`–`0x95` | código x86-64 | 30 |
| `0x96`–`0xa4` | o texto | 15 |

## O cabeçalho ELF: o que o kernel confere

Todo número de vários bytes está em **little-endian**: o byte menos significativo vem primeiro. Por isso `78 00 40 00 00 00 00 00` se lê de trás para frente, `0x400078`.

| offset | bytes | campo | significado |
|---|---|---|---|
| `0x00` | `7f 45 4c 46` | assinatura | `0x7f` + “ELF” |
| `0x04` | `02` | classe | 64 bits |
| `0x05` | `01` | ordem | little-endian |
| `0x10` | `02 00` | tipo | executável (`ET_EXEC`) |
| `0x12` | `3e 00` | máquina | x86-64 |
| `0x18` | `78 00 40 00 …` | entrada | começa a executar em `0x400078` |
| `0x20` | `40 00 …` | program headers | começam no offset 64 |
| `0x36` | `38 00` · `01 00` | tamanho · quantidade | 1 program header de 56 bytes |

O resto é zero: não há tabela de seções. Seções servem ao linker e ao depurador; o kernel não lê nenhuma. Por isso o `file` diz “no section header”:

```console
$ file punk
punk: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), statically linked, no section header
```

## O program header: o que carregar e onde

O kernel só precisa saber que pedaço do arquivo copiar para a memória, para onde e com quais permissões.

```console
$ readelf -l punk | grep -A1 LOAD
  LOAD           0x0000000000000000 0x0000000000400000 0x0000000000400000
                 0x00000000000000a5 0x00000000000000a5  R E    0x1000
```

Tipo `LOAD`, a partir do offset 0, no endereço `0x400000`, `0xa5` = 165 bytes, leitura e execução (`R E`). O programa carrega o próprio cabeçalho junto, o que é um desperdício inofensivo: o código começa em `0x400000 + 0x78 = 0x400078`, exatamente o ponto de entrada.

## Os 30 bytes de código

```console
$ objdump -D -M intel -b binary -m i386:x86-64 --start-address=0x78 --stop-address=0x96 punk
  78:	b8 01 00 00 00       	mov    eax,0x1
  7d:	89 c7                	mov    edi,eax
  7f:	48 8d 35 10 00 00 00 	lea    rsi,[rip+0x10]        # 0x96
  86:	ba 0f 00 00 00       	mov    edx,0xf
  8b:	0f 05                	syscall
  8d:	b8 3c 00 00 00       	mov    eax,0x3c
  92:	31 ff                	xor    edi,edi
  94:	0f 05                	syscall
```

No Linux x86-64, a instrução `syscall` chama o kernel. O número da chamada vai em `rax`, e os argumentos em `rdi`, `rsi` e `rdx`, nessa ordem.

1. `rax = 1` é `write`. `edi = 1` é a saída padrão (a tela), `rsi` aponta para o texto, `edx = 15` é o tamanho. Ou seja, `write(1, texto, 15)`.
2. `rax = 0x3c = 60` é `exit`, e `xor edi, edi` zera o código de saída: `exit(0)`.

O `lea rsi, [rip+0x10]` calcula o endereço do texto em relação à instrução seguinte (`0x86 + 0x10 = 0x96`). Assim o código não depende de endereço fixo para achar a frase.

Sem libc, sem `main`, sem runtime. Duas chamadas diretas ao kernel e fim.

## Dá para ir mais longe

165 bytes é a versão legível: cada estrutura está separada e completa. O Brian Raiter documentou em 1999 como chegar a **45 bytes** num executável de 32 bits, sobrepondo o código aos campos do cabeçalho que o kernel ignora. O texto dele é a melhor aula de ELF que existe.

## Roda aí

O dump acima basta para recriar o programa. Copie as 11 linhas do `xxd` (sem o `$ xxd punk`) para um arquivo `dump.txt`, ou baixe o arquivo na seção Arquivos:

```console
$ xxd -r dump.txt > punk
$ chmod +x punk
$ ./punk
punks not dead
$ readelf -h punk
```

Prefere ver como os bytes são montados? O `gera_punk.py` cria o mesmo arquivo a partir de `struct.pack`, campo por campo, com comentários.

{{< aviso titulo="cuidado com binários prontos" >}}
Rode só o que você mesmo montou ou conferiu. Aqui dá para conferir byte a byte, e é justamente por isso que o exemplo é pequeno.
{{< /aviso >}}

## Fontes

- [Brian Raiter: A Whirlwind Tutorial on Creating Really Teensy ELF Executables for Linux](https://www.muppetlabs.com/~breadbox/software/tiny/teensy.html)
- [`man 5 elf`](https://man7.org/linux/man-pages/man5/elf.5.html), formato ELF
- [Tabela de syscalls x86-64 do kernel Linux](https://github.com/torvalds/linux/blob/master/arch/x86/entry/syscalls/syscall_64.tbl)
