#!/usr/bin/env python3
"""O wlalink grava ROMSIZE 0B mesmo com 128 bancos. Poe 0C (4 MB) e acerta o checksum."""
import sys

rom = bytearray(open(sys.argv[1], 'rb').read())
if len(rom) != 0x400000:
    sys.exit(f'rom4mb: tamanho {len(rom)}, esperado 4194304')
rom[0x7FD7] = 0x0C
s = sum(rom) - rom[0x7FDC] - rom[0x7FDD] - rom[0x7FDE] - rom[0x7FDF]
s = (s + 0x1FE) & 0xFFFF
comp = s ^ 0xFFFF
rom[0x7FDC] = comp & 0xFF
rom[0x7FDD] = comp >> 8
rom[0x7FDE] = s & 0xFF
rom[0x7FDF] = s >> 8
open(sys.argv[1], 'wb').write(rom)
check = sum(rom) & 0xFFFF
if check != s or rom[0x7FD7] != 0x0C:
    sys.exit(f'rom4mb: checksum {check:04x} != {s:04x}')
print(f'rom4mb: 4 MB, checksum {s:04x}')

