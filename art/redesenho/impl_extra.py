#!/usr/bin/env python3
"""impl_extra.py - instala os sprites proprios (extra2_til.bin: carro velho,
lençol, caixinha de musica) na copia de build e troca os desenhos antigos
(reaproveitados) no main.c:

  - copia out/extra2_til.bin para gfx/ e acrescenta a secao ".gfx_extra2_til"
    em gfx/lutadores_gfx.asm (se ainda nao existir)
  - main.c: extern extra2_til, TILE_X2 (tile 1376 = VRAM 0x5600), carga no
    sprites_titulo(), e os desenhos do carro (Desmanche), dos lencois (Halo)
    e da caixinha (Precious) usam os novos sprites (paleta PAL_EXTRA).

Uso: python3 impl_extra.py [--build DIR]
"""
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'out')
ENG = os.path.join(AQUI, 'engine')


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:80]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-X2' in src:
        print('extras ja instalados')
        return src
    src = troca(src, 'extern unsigned char hud_til, hud_tilend;\n',
                'extern unsigned char hud_til, hud_tilend;\nextern unsigned char extra2_til;   /* MECANICAS-X2 */\n')
    src = troca(src, '#define PAL_HUD      6\n',
                '#define PAL_HUD      6\n#define TILE_X2      422    /* sprites extras em 0x1A60 (tiles 422-441, paleta PAL_EXTRA) */\n#define ATTR_X2      (0x30 | (PAL_EXTRA << 1))\n')
    src = troca(src, '    dmaCopyVram((u8 *)&hud_til, 0x1C00, 64);\n',
                '    dmaCopyVram((u8 *)&hud_til, 0x1C00, 64);\n    dmaCopyVram((u8 *)&extra2_til, 0x1A60, 20 * 32);\n')
    # recarrega os extras no game_init (o titulo sobrescreve a VRAM 0x5600)
    src = troca(src, '    dmaCopyVram((u8 *)&extra_til, 0x1800, 38 * 32);   /* barra, tiros, losango e coracao */\n',
                '    dmaCopyVram((u8 *)&extra_til, 0x1800, 38 * 32);   /* barra, tiros, losango e coracao */\n    dmaCopyVram((u8 *)&extra2_til, 0x1A60, 20 * 32);\n')
    # caixinha (Precious)
    src = troca(src, '        spr16(176, 150, TILE_ITEM + 12, 0x30);',
                '        spr16(176, 150, TILE_X2 + 16, ATTR_X2);')
    # lencos (Halo)
    src = troca(src, '''                spr16(sx - 8, 124, TILE_ITEM, 0x30);
                spr16(sx - 8, 140, TILE_ITEM, 0x30);''', '''                spr16(sx - 8, 108, TILE_X2 + 8, ATTR_X2);
                spr16(sx - 8, 124, TILE_X2 + 12, ATTR_X2);''')
    # carro velho (Desmanche)
    src = troca(src, '''            palavra(sx - 10, 146, "CAR");
            spr(sx, 160, TILE_PEDESTAL, 0x30, 0);
            spr(sx + 8, 160, TILE_PEDESTAL + 1, 0x30, 0);''', '''            spr16(sx, 132, TILE_X2 + 0, ATTR_X2);
            spr16(sx + 16, 132, TILE_X2 + 4, ATTR_X2);''')
    # o "CAR" era o unico uso de palavra() fora do HUD? palavra continua usada nas letras HALO
    return src


def main():
    args = sys.argv[1:]
    build = args[args.index('--build') + 1] if '--build' in args else None
    if not build:
        build = os.environ.get('DM_BUILD')
    if not build and os.path.exists('/tmp/dm-build-path'):
        build = open('/tmp/dm-build-path').read().strip()
    if not build:
        raise SystemExit('defina --build, DM_BUILD ou /tmp/dm-build-path')
    game = os.path.join(build, 'game')
    gfx = os.path.join(game, 'gfx')
    shutil.copyfile(os.path.join(OUT, 'extra2_til.bin'), os.path.join(gfx, 'extra2_til.bin'))
    asm_path = os.path.join(gfx, 'lutadores_gfx.asm')
    asm = open(asm_path, encoding='utf-8').read()
    if 'gfx_extra2_til' not in asm:
        asm += ('\n.SECTION ".gfx_extra2_til" SUPERFREE\n'
                'extra2_til: .incbin "gfx/extra2_til.bin"\n'
                '.ENDS\n')
        open(asm_path, 'w', encoding='utf-8').write(asm)
        # forca o reassembly do lutadores_gfx
        for f in ('gfx/lutadores_gfx.obj',):
            p = os.path.join(game, f)
            if os.path.exists(p):
                os.remove(p)
    mp = os.path.join(game, 'main.c')
    src = open(mp, encoding='utf-8').read()
    novo = patch(src)
    open(mp, 'w', encoding='utf-8').write(novo)
    os.makedirs(ENG, exist_ok=True)
    open(os.path.join(ENG, 'main.c'), 'w', encoding='utf-8').write(novo)
    print('extras instalados em', mp)


if __name__ == '__main__':
    main()
