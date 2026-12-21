# Recalcula o hash do bloco 0 do Bitcoin a partir do cabeçalho de 80 bytes
import hashlib, struct
merkle = bytes.fromhex('4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b')[::-1]
cab = (struct.pack('<I', 1) + bytes(32) + merkle +
       struct.pack('<III', 1231006505, 0x1d00ffff, 2083236893))   # versão, anterior, merkle, horário, dificuldade, nonce
h = hashlib.sha256(hashlib.sha256(cab).digest()).digest()
print(len(cab), 'bytes ->', h[::-1].hex())   # exibido de trás pra frente
