# Post 03 · gera o ELF x86-64 de 165 bytes que imprime "punks not dead"
import struct
BASE, EH, PH = 0x400000, 64, 56
msg = b"punks not dead\n"
code_off = EH + PH
c1 = bytes.fromhex('b801000000' '89c7')                 # mov eax,1 ; mov edi,eax
c2 = (b'\xba' + struct.pack('<I', len(msg)) +           # mov edx,len
      bytes.fromhex('0f05' 'b83c000000' '31ff' '0f05')) # syscall ; mov eax,60 ; xor edi,edi ; syscall
msg_off = code_off + len(c1) + 7 + len(c2)
lea = bytes.fromhex('488d35') + struct.pack('<i', msg_off - (code_off + len(c1) + 7))  # lea rsi,[rip+X]
total = msg_off + len(msg)
ehdr = (b'\x7fELF' + bytes([2, 1, 1, 0]) + b'\0' * 8 +
        struct.pack('<HHIQQQIHHHHHH', 2, 0x3e, 1, BASE + code_off, EH, 0, 0, EH, PH, 1, 0, 0, 0))
phdr = struct.pack('<IIQQQQQQ', 1, 5, 0, BASE, BASE, total, total, 0x1000)
open('punk', 'wb').write(ehdr + phdr + c1 + lea + c2 + msg)
print(total, 'bytes')
