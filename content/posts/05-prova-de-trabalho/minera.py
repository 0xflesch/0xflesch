import hashlib, sys
dados = (b'0xFlesch | bloco #05 | '
         b'21st century digital boy | nonce=')
h = lambda n: hashlib.sha256(hashlib.sha256(
        dados + str(n).encode()).digest()).hexdigest()
alvo, n = '0' * int(sys.argv[1]), 0
while not h(n).startswith(alvo): n += 1
print(n, h(n))
