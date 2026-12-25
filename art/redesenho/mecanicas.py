#!/usr/bin/env python3
"""mecanicas.py - figuras das mecanicas das fases 2 e 5 (game/mecanicas.h), na paleta PAL_EXTRA.
  mec_tinta.bin   : 3 pocas em blocos de 32x32; na coluna 12, figuras de 16x16 (4 tiles seguidos por linha):
                    3 borroes e o alvo; na linha 4, o teclado (2 figuras)
  mec_grafica.bin : blocos de 32x32 - fardo de jornal na esteira (64x64), balao de boato, balao furado
Cada arquivo tem 4096 bytes (vai para a VRAM 0x1000).
Uso: python3 art/redesenho/mecanicas.py [previa.png]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from extras import EXTRA, bloco16
from chefes import GFX
from veiculos import blocos

CORES = [(5, 6), (7, 8), (3, 4)]        # amarelo, azul, vermelho: cor e sombra/luz


def img(w, h):
    i = Image.new('L', (w, h), 0)
    return i, ImageDraw.Draw(i)


def contorno(g):
    m = g > 0
    v = np.zeros_like(m)
    v[1:] |= m[:-1]; v[:-1] |= m[1:]; v[:, 1:] |= m[:, :-1]; v[:, :-1] |= m[:, 1:]
    g = g.copy(); g[v & ~m] = 1
    return g


def borrao(c, s):
    i, d = img(16, 16)
    d.ellipse((4, 4, 11, 11), fill=c)
    for x, y, r in ((2, 6, 1), (13, 5, 1), (5, 13, 1), (11, 13, 1), (8, 2, 1)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.line((x, y, 8, 8), fill=c)
    d.arc((5, 5, 10, 10), 20, 120, fill=s)
    d.point((6, 6), fill=2); d.point((7, 5), fill=2)
    return contorno(np.array(i, int))


def poca(c, s):
    i, d = img(32, 16)
    d.ellipse((2, 5, 29, 13), fill=c)
    d.ellipse((1, 7, 9, 11), fill=c); d.ellipse((21, 4, 27, 8), fill=c)
    d.arc((5, 6, 26, 12), 20, 150, fill=s)
    d.line((8, 7, 14, 6), fill=2)
    return contorno(np.array(i, int))


def alvo():
    i, d = img(16, 16)
    d.ellipse((0, 0, 15, 15), fill=1); d.ellipse((1, 1, 14, 14), fill=5)
    d.ellipse((3, 3, 12, 12), fill=1); d.ellipse((4, 4, 11, 11), fill=0)
    return np.array(i, int)


def teclado():
    i, d = img(32, 16)
    d.rectangle((0, 2, 31, 13), fill=1); d.rectangle((1, 3, 30, 6), fill=10)
    for x, c in ((3, 3), (6, 5), (9, 12)): d.rectangle((x, 4, x + 1, 5), fill=c)
    d.rectangle((15, 4, 28, 5), fill=9)
    d.rectangle((1, 7, 30, 12), fill=2)
    for x in range(4, 30, 4): d.line((x, 7, x, 12), fill=9)
    for x in (4, 8, 16, 20, 24): d.rectangle((x, 7, x + 1, 9), fill=1)
    return np.array(i, int)


def fardo():
    """64x64: rolos da esteira, pilha amarrada e o tampo de papel, a 29 pontos do chao"""
    i, d = img(64, 64)
    d.rectangle((1, 18, 62, 62), fill=1)
    d.rectangle((2, 19, 61, 28), fill=11)                    # tampo
    for x in range(6, 58, 13):
        d.rectangle((x, 21, x + 9, 22), fill=10); d.line((x, 24, x + 9, 24), fill=9); d.line((x, 26, x + 7, 26), fill=9)
    for k in range(6):                                       # folhas dobradas
        y = 30 + k * 4
        d.rectangle((2, y, 61, y + 2), fill=11 if k & 1 else 15)
        d.line((2, y + 2, 61, y + 2), fill=9)
    for x in (16, 46): d.rectangle((x, 19, x + 1, 53), fill=4)
    d.rectangle((22, 34, 42, 46), fill=1); d.rectangle((23, 35, 41, 45), fill=2)
    d.rectangle((25, 37, 39, 39), fill=3); d.line((25, 41, 39, 41), fill=10); d.line((25, 43, 35, 43), fill=10)
    d.rectangle((2, 54, 61, 61), fill=10); d.line((2, 54, 61, 54), fill=9)     # esteira
    for x in range(4, 60, 10): d.ellipse((x, 55, x + 6, 61), fill=9, outline=1)
    return np.array(i, int)


def balao(furado):
    i, d = img(32, 32)
    if furado:
        p = [(16, 1), (19, 9), (28, 4), (23, 13), (31, 17), (22, 19), (25, 28), (17, 22), (9, 30), (11, 20), (1, 19), (9, 13), (4, 5), (13, 9)]
        d.polygon(p, fill=5, outline=1)
        d.rectangle((15, 8, 17, 16), fill=3); d.rectangle((15, 19, 17, 21), fill=3)
        return np.array(i, int)
    d.ellipse((1, 1, 30, 22), fill=2)
    d.polygon([(8, 19), (15, 21), (7, 29)], fill=2)
    d.arc((3, 3, 28, 20), 30, 150, fill=15)
    for x in (7, 14, 21): d.rectangle((x, 9, x + 3, 12), fill=3)
    d.line((9, 5, 22, 5), fill=15)
    return contorno(np.array(i, int))


def fim(b):
    assert len(b) <= 4096
    return b + bytes(4096 - len(b))


if __name__ == '__main__':
    fa, vazio = fardo(), np.zeros((32, 32), int)
    ps = [np.vstack([poca(*c), np.zeros((16, 32), int)]) for c in CORES]
    t = teclado()
    f = [borrao(*c) for c in CORES] + [alvo(), t[:, :16], t[:, 16:]]
    b = bytearray(blocos([(p, 0, 0) for p in ps] + [(vazio, 0, 0)]))
    for i, g in enumerate(f[:4]): b[(12 + i * 16) * 32:(16 + i * 16) * 32] = bloco16(g, 0, 0)
    open(f'{GFX}/mec_tinta.bin', 'wb').write(fim(bytes(b) + bloco16(f[4], 0, 0) + bloco16(f[5], 0, 0)))
    f += [p[:16, k:k + 16] for p in ps for k in (0, 16)]
    ls = [(fa, 0, 0), (fa, 32, 0), (balao(0), 0, 0), (balao(1), 0, 0), (fa, 0, 32), (fa, 32, 32), (vazio, 0, 0), (vazio, 0, 0)]
    b = blocos(ls)
    assert len(b) == 4096
    open(f'{GFX}/mec_grafica.bin', 'wb').write(b)
    if len(sys.argv) > 1:
        o = np.zeros((64 + 16, 208), int)
        for i, g in enumerate(f): o[64:80, i * 17:i * 17 + 16] = g
        o[:64, :64] = fa; o[:32, 70:102] = balao(0); o[:32, 106:138] = balao(1)
        a = np.array(EXTRA, np.uint8)[o]; a[o == 0] = (90, 80, 110)
        Image.fromarray(a).resize((208 * 6, 480), 0).save(sys.argv[1])
