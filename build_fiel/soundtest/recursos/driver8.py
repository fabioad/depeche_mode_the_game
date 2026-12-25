#!/usr/bin/env python3
"""driver8.py rom.sfc - libera os 8 canais de musica do driver de som na ROM.

O PVSnesLib instalado foi modificado para tocar so 6 canais (7 e 8 reservados a
efeitos). O soundtest nao usa efeitos, entao aqui a musica volta a ter os 8.
So altera esta ROM; o SDK fica como esta.
"""
import sys
ASSIN, OFS = bytes.fromhex('cd00e800afc8f0d0'), 0x45D     # inicio do driver; "cmp x,#6"
rom = bytearray(open(sys.argv[1], 'rb').read())
i = rom.find(ASSIN)
if i < 0 or rom.count(ASSIN) != 1:
    sys.exit('driver8: error: driver de som nao encontrado na ROM')
op = bytes(rom[i + OFS:i + OFS + 2])
if op == b'\xc8\x06':
    rom[i + OFS + 1] = 8
    open(sys.argv[1], 'wb').write(rom)
    print('driver8: 8 canais liberados')
elif 0xc8 == op[0] and op[1] == 8 or b'\xc8\x08' in rom[i + 0x420:i + 0x470]:
    print('driver8: ja toca 8 canais')
else:
    sys.exit('driver8: error: driver diferente do esperado')
