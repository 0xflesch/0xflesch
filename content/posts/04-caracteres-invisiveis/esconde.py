"""Esconde um texto em caracteres de largura zero: U+200B = bit 0, U+200C = bit 1."""
import sys

visivel, segredo = sys.argv[1], sys.argv[2]
bits = ''.join(f'{b:08b}' for b in segredo.encode('utf-8'))
invisivel = ''.join('\u200c' if b == '1' else '\u200b' for b in bits)
primeira, resto = visivel.split(' ', 1)
print(primeira + invisivel + ' ' + resto)
