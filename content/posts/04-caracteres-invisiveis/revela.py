import sys
t = open(sys.argv[1], encoding='utf-8').read()
b = ''.join('1' if c == '\u200c' else '0' for c in t if c in '\u200b\u200c')
print(bytes(int(b[i:i+8], 2) for i in range(0, len(b), 8)).decode())
