"""Conta blocos de 16 bytes repetidos no corpo de uma imagem PPM (pula o cabeçalho)."""
import sys
from collections import Counter

cabecalho = int(sys.argv[2]) if len(sys.argv) > 2 else 15
corpo = open(sys.argv[1], 'rb').read()[cabecalho:]
blocos = [corpo[i:i+16] for i in range(0, len(corpo), 16)]
contagem = Counter(blocos)
bloco, vezes = contagem.most_common(1)[0]
print(f'{len(blocos)} blocos, {len(contagem)} diferentes')
print(f'mais comum ({vezes}x): {bloco.hex(" ")}')
