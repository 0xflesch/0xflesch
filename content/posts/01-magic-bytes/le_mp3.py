"""Lê o cabeçalho ID3v2 de um MP3, lista os frames de texto e decodifica o primeiro quadro de áudio."""
import struct, sys

dados = open(sys.argv[1], 'rb').read()
pos = 0
if dados[:3] == b'ID3':
    versao, revisao, flags = dados[3], dados[4], dados[5]
    b = dados[6:10]                                   # syncsafe: 7 bits úteis por byte
    tamanho = (b[0] << 21) | (b[1] << 14) | (b[2] << 7) | b[3]
    print(f'ID3v2.{versao}.{revisao}  flags={flags:08b}  etiqueta={tamanho} bytes')
    p = 10
    while p < 10 + tamanho and dados[p] != 0:
        fid = dados[p:p+4].decode('latin-1')
        fsize = struct.unpack('>I', dados[p+4:p+8])[0]   # na v2.3 o tamanho do frame é um inteiro comum
        corpo = dados[p+10:p+10+fsize]
        if fid.startswith('T') and corpo[:1] == b'\x00':
            texto = corpo[1:].rstrip(b'\x00').decode('latin-1')
            print(f'  {fid}: {texto}')
        p += 10 + fsize
    pos = 10 + tamanho

h = struct.unpack('>I', dados[pos:pos+4])[0]
assert h >> 21 == 0x7FF, 'sem sincronismo de quadro aqui'
versoes = {3: 'MPEG-1', 2: 'MPEG-2', 0: 'MPEG-2.5'}
camadas = {1: 'Layer III', 2: 'Layer II', 3: 'Layer I'}
bitrates = [None, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]   # MPEG-1 Layer III
amostragens = [44100, 48000, 32000]
canais = ['stereo', 'joint stereo', 'dual channel', 'mono']
print(f'áudio começa em 0x{pos:x}: {dados[pos:pos+4].hex(" ")}')
print(f'  {versoes[(h >> 19) & 3]}, {camadas[(h >> 17) & 3]}, '
      f'{bitrates[(h >> 12) & 15]} kbps, {amostragens[(h >> 10) & 3]} Hz, {canais[(h >> 6) & 3]}, '
      f'{"sem" if (h >> 16) & 1 else "com"} CRC')
