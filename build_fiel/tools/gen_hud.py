#!/usr/bin/env python3
"""Reconstroi gfx/hud.pic e gfx/hud.pal (coracoes do placar) + hud_gfx.asm.

O hud.pic original foi gerado fora do projeto (a partir de um PNG de coracoes)
e so restou o .asm no historico; estes 4 tiles reproduzem o formato esperado
pelo main.c: TILE_HUD (cheio), TILE_HUD+1 (vazio) e mais 2 livres.
"""
import pathlib
import struct

GFX = pathlib.Path(__file__).resolve().parent.parent / 'game' / 'gfx'

CHEIO = ['........', '.11..11.', '12211221', '12222221',
         '12222221', '.122221.', '..1221..', '...11...']


def tile(linhas, cor):
    out = bytearray()
    for y in range(8):
        for x in range(0, 8, 2):
            a = cor if linhas[y][x] in '12' else 0
            b = cor if linhas[y][x + 1] in '12' else 0
            out.append(a | (b << 4))
    return bytes(out)


def main():
    dados = tile(CHEIO, 2) + tile(CHEIO, 1)
    dados += bytes(64 - len(dados))
    assert len(dados) == 64
    (GFX / 'hud.pic').write_bytes(dados)
    cores = [0, 0x7FFF, 0x001F, 0x000F] + [0] * 12
    (GFX / 'hud.pal').write_bytes(b''.join(struct.pack('<H', v) for v in cores))
    (GFX / 'hud_gfx.asm').write_text(
        '; hud tiles (coracoes) - gerado por tools/gen_hud.py\n'
        '.include "hdr.asm"\n'
        '.SECTION "GFX_HUD" SUPERFREE\n\n'
        'hud_til:\n.incbin "gfx/hud.pic"\n'
        'hud_tilend:\n\n'
        'hud_pal:\n.incbin "gfx/hud.pal"\n'
        'hud_palend:\n\n'
        '.ENDS\n')
    print('hud.pic 64 bytes, hud.pal 32 bytes, hud_gfx.asm')


if __name__ == '__main__':
    main()
