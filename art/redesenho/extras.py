#!/usr/bin/env python3
"""extras.py - sprites proprios (16x16/32x16) para as mecanicas, na paleta
PAL_EXTRA (extra_pal, 15 cores + transparente):

  - carro velho (32x16, 8 tiles)     -> bonus "Desmanche" (fase 06)
  - lençol pendurado (16x32, 8 tiles) -> varais do circo (fase 14)
  - caixinha de musica (16x16, 4 tiles) -> escolta (fase 20)

Gera out/extra2_til.bin (20 tiles = 640 bytes, ordem TL,TR,BL,BR por bloco
16x16, compativel com spr16) e out/previa_extras.png.
"""
import os
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'out')

# paleta EXTRA (indice 0 = transparente)
EXTRA = [(0, 0, 0), (16, 16, 24), (252, 252, 252), (224, 36, 44), (136, 16, 28),
         (252, 216, 56), (232, 148, 32), (56, 116, 236), (136, 188, 255), (110, 110, 124),
         (64, 64, 76), (240, 230, 200), (64, 176, 92), (136, 92, 48), (88, 56, 28),
         (196, 196, 208)]


def _grid(linhas, w=None):
    linhas = [l for l in linhas if l.strip('\n') != '' or True]
    linhas = [l.rstrip('\n') for l in linhas]
    if w is None:
        w = len(linhas[0])
    assert all(len(l) == w for l in linhas), [(len(l), l) for l in linhas if len(l) != w]
    return np.array([[0 if ch == '.' else int(ch, 16) for ch in l] for l in linhas], dtype=np.int32)


# carro velho 32x16: lataria marrom-enferrujada, janelas azuis quebradas, rodas
CARRO = _grid([
    "................................",
    "....................111111......",
    ".................11144444411....",
    "...............114444444444411..",
    "............1114444444444444441.",
    "..........114444444444444444441.",
    ".........1444411111111111144441.",
    "........14444118888888881144441.",
    ".......144441188888888888114441.",
    "......1444411888188881888114441.",
    ".....14444111111111111111114441.",
    "....144444444444444444444444441.",
    "...11111111111111111111111111111",
    "...15555111111111111111111155551",
    "...11111.1111111111111111.11111.",
    "....111...1111......1111...111..",
])

# lençol pendurado 16x32 (procedural: pano branco com dobras e barra ondulada)
def _lenco():
    g = np.zeros((32, 16), dtype=np.int32)
    for y in range(32):
        if y == 0:
            for x in range(1, 15):
                g[y, x] = 1
            continue
        if y == 1:
            for x in range(0, 16):
                g[y, x] = 1 if x in (0, 15) else 15
            continue
        fase = (y // 3) & 1
        esq = 2 + (1 if (y > 24 and (y & 1)) else 0)
        dir_ = 13 - (1 if (y > 24 and (y & 1)) else 0)
        for x in range(16):
            if x == esq - 1 or x == dir_ + 1:
                g[y, x] = 1
            elif x < esq or x > dir_:
                g[y, x] = 0
            else:
                # dobras verticais suaves (2 tons de cinza) + barra
                d = (x + (fase if y < 26 else (y & 1))) % 4
                if y >= 30:
                    g[y, x] = 1 if (x + y) & 1 == 0 else 15
                elif d == 0 and 3 <= x <= 12:
                    g[y, x] = 15 if (y % 5) else 9
                elif d == 2 and 4 <= x <= 11 and y % 6 == 0:
                    g[y, x] = 15
                else:
                    g[y, x] = 2
    return g


LENCO = _lenco()

CAIXA = _grid([
    "................",
    "................",
    "......111111....",
    ".....15555551...",
    "....1556666551..",
    "....1567777651..",
    "...111111111111.",
    "...133333333331.",
    "...132333332331.",
    "...133333333331.",
    "...134444444431.",
    "...133333333331.",
    "...111111111111.",
    ".....11....11...",
    "...1111....11...",
    "................",
])


# nota musical 16x16 e a meia onda 8x16 (a outra metade e a mesma, espelhada): golpes da banda
NOTA = _grid([
    "................",
    ".....111111111..",
    ".....155555551..",
    ".....155555551..",
    ".....151111151..",
    ".....151...151..",
    ".....151...151..",
    ".....151...151..",
    ".....151...151..",
    "..111151.111151.",
    ".1225551.1225551",
    ".1255561.1255561",
    ".1555661.1555661",
    ".1566661.1566661",
    "..11111...11111.",
    "................",
])
ONDA = _grid([
    "111.....",
    "1851....",
    ".1851...",
    ".1881...",
    "..1851..",
    "..1881..",
    "..12881.",
    "...1281.",
    "...1281.",
    "...12881",
    "...12881",
    "....1281",
    "....1281",
    "....1281",
    "....1281",
    "....1281",
])


def tile4(g, x0, y0):
    out = bytearray()
    for pl in (0, 2):
        for y in range(8):
            for b in (pl, pl + 1):
                out.append(sum(((int(g[y0 + y][x0 + x]) >> b) & 1) << (7 - x) for x in range(8)))
    return bytes(out)


def bloco16(g, x0, y0):
    """16x16 em 4 tiles: TL, TR, BL, BR"""
    o = b''
    for ty in (0, 8):
        for tx in (0, 8):
            o += tile4(g, x0 + tx, y0 + ty)
    return o


def monta():
    tiles = b''
    tiles += bloco16(CARRO, 0, 0)      # carro esquerda  (tiles 0..3)
    tiles += bloco16(CARRO, 16, 0)     # carro direita   (tiles 4..7)
    tiles += bloco16(LENCO, 0, 0)      # lençol topo     (tiles 8..11)
    tiles += bloco16(LENCO, 0, 16)     # lençol base     (tiles 12..15)
    tiles += bloco16(CAIXA, 0, 0)      # caixinha        (tiles 16..19)
    tiles += bloco16(NOTA, 0, 0)       # nota            (tiles 20..23)
    tiles += tile4(ONDA, 0, 0) + tile4(ONDA, 0, 8)      # onda (24, 25)
    assert len(tiles) == 26 * 32
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'extra2_til.bin'), 'wb').write(tiles)
    # previa: carro + lençol + caixinha lado a lado, 6x
    z = 6
    w = Image.new('RGB', ((2 + 32 + 8 + 16 + 8 + 16 + 2) * z, 34 * z), (34, 34, 44))

    def cola(g, ox, oy):
        for y in range(g.shape[0]):
            for x in range(g.shape[1]):
                if g[y, x]:
                    for dy in range(z):
                        for dx in range(z):
                            w.putpixel((ox + x * z + dx, oy + y * z + dy), EXTRA[int(g[y, x])])
    cola(CARRO, 2 * z, 2 * z)
    cola(LENCO, (2 + 32 + 8) * z, 2 * z)
    cola(CAIXA, (2 + 32 + 8 + 16 + 8) * z, 2 * z)
    w.save(os.path.join(OUT, 'previa_extras.png'))
    print('extra2_til.bin', len(tiles), 'bytes')


if __name__ == '__main__':
    monta()
