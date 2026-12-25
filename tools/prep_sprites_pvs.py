#!/usr/bin/env python3
"""prep_sprites_pvs.py — prepara os model sheets 32x64 (art/model_sheets, 3x scale RGBA)
para o motor PVSnesLib: reduz ao tamanho real 32x64, converte p/ PNG indexado 16 cores,
e monta uma sheet horizontal de frames para gfx4snes com metasprite.

Uso: python3 tools/prep_sprites_pvs.py dave  -> build/sprites/dave.png (+frames)
"""
import sys, os
from PIL import Image

SRC = 'art/model_sheets'
OUT = 'build/sprites'
# frames de animacao por personagem (ordem da sheet do motor)
POSES = ['idle', 'walk1', 'walk2', 'walk3', 'punch']
# paleta SNES compartilhada (16 cores) — ordem fixa: 0 transparente
# extraida dos model sheets E5
BASE_PALETTE = [
    (0, 0, 0),        # 0 transparente
    (20, 20, 28),     # 1 outline escuro
    (252, 252, 252),  # 2 branco
    (228, 40, 48),    # 3 vermelho
    (228, 178, 132),  # 4 pele
    (252, 214, 172),  # 5 pele clara
    (88, 56, 32),     # 6 cabelo castanho
    (120, 80, 48),    # 7 cabelo claro
    (56, 168, 228),   # 8 azul
    (40, 88, 208),    # 9 azul escuro
    (168, 64, 224),   # 10 roxo
    (90, 90, 100),    # 11 cinza
    (30, 30, 40),     # 12 preto roupa
    (188, 134, 92),   # 13 pele sombra
    (70, 70, 78),     # 14 cinza escuro
    (200, 200, 210),  # 15 cinza claro
]


def nearest(pal, rgb):
    best, bd = 0, 1e9
    for i, c in enumerate(pal):
        d = sum((a - b) ** 2 for a, b in zip(c, rgb))
        if d < bd:
            bd, best = d, i
    return best


def load_frame(char, pose):
    p = os.path.join(SRC, f'{char}_e5_{pose}.png')
    if not os.path.exists(p):
        p = os.path.join(SRC, f'{char}_{pose}.png')  # npcs sem era
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGBA')
    # reduzir 96x192 -> 32x64 (3x downscale)
    im = im.resize((32, 64), Image.NEAREST)
    return im


def build_sheet(char):
    frames = []
    for pose in POSES:
        f = load_frame(char, pose)
        if f is None:
            f = Image.new('RGBA', (32, 64), (0, 0, 0, 0))
        frames.append(f)
    n = len(frames)
    sheet = Image.new('P', (32 * n, 64))
    pal = []
    for c in BASE_PALETTE:
        pal.extend(c)
    pal.extend([0, 0, 0] * (256 - len(BASE_PALETTE)))
    sheet.putpalette(pal)
    spx = sheet.load()
    for fi, f in enumerate(frames):
        fx = f.load()
        for y in range(64):
            for x in range(32):
                r, g, b, a = fx[x, y]
                if a < 128:
                    spx[fi * 32 + x, y] = 0
                else:
                    spx[fi * 32 + x, y] = nearest(BASE_PALETTE, (r, g, b))
    os.makedirs(OUT, exist_ok=True)
    outp = os.path.join(OUT, char + '.png')
    sheet.save(outp)
    print(f'{char}: sheet {32*n}x64, {n} frames -> {outp}')
    return outp


if __name__ == '__main__':
    for char in sys.argv[1:] or ['dave']:
        build_sheet(char)

