#!/usr/bin/env python3
"""esc_vertical.py - fase 13 (Enjoy the Silence / ESC): cenário VERTICAL
256x1024 (32x128 tiles) a partir de fontes/fase13-vertical.jpg.

O motor rola o BG1 na vertical (VOFS) e faz streaming das linhas do mapa numa
grade 32x64 (SC_32x64). Aqui geramos, com o mesmo orçamento (<= 832 tiles, 7
subpaletas de 15 cores), os arquivos no formato do motor:

  out/fase13.pic  - tiles 4bpp (ate 830 tiles + o tile zero)
  out/fase13.pal  - 8 paletas x 16 cores (slot 0 = grupo 0, slot 1 vazia -
                    reservada ao texto do placar, slots 2..7 = grupos 1..6)
  out/fase13.map  - mapa em linhas: 128 linhas x 32 colunas x 2 bytes
                    (tile | flip << 14 | slot << 10)
  out/fase13.far  - BG2 64x32 zerado (fundo inativo)
"""
import os
import sys
import struct
import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')
OUT = os.path.join(AQUI, 'out')
sys.path.insert(0, AQUI)
import stages as S

LARG, ALT = 256, 1024
SLOTS = [0, 2, 3, 4, 5, 6, 7]      # grupo -> slot de paleta no BG


def q15(c):
    return (int(c[0]) >> 3) | (int(c[1]) >> 3) << 5 | (int(c[2]) >> 3) << 10


def tile4(ind):
    o = bytearray()
    for pl in (0, 2):
        for y in range(8):
            for b in (pl, pl + 1):
                o.append(sum(((int(ind[y, x]) >> b) & 1) << (7 - x) for x in range(8)))
    return bytes(o)


def processa(K=820):
    im = Image.open(os.path.join(FONTES, 'fase13-vertical.jpg')).convert('RGB').resize((LARG, ALT), Image.LANCZOS)
    im = im.filter(ImageFilter.MedianFilter(3))
    idx, pal, cor_grupo, pal_grupo = S.paleta_grupos(im, n_total=90, grupos=7, cap=15)
    q, tg = S.aplica_grupos(im, idx, pal, cor_grupo, pal_grupo, verbose=True)
    C, lab = S.vq_tiles(q, K)
    Cq = S.quantiza_centros(C, tg, pal_grupo, lab)
    ty, tx = ALT // 8, LARG // 8
    Rq = S.remonta(Cq, lab, ty, tx, )
    # normaliza: cada tile inteiro num unico grupo (o do centro)
    # (Rq ja usa as cores do grupo do centro; garante consistencia)
    rmse = float(((Rq.astype(float) - q) ** 2).mean()) ** .5
    # mapas cor -> grupo e cor -> indice na paleta do grupo
    rgb2g = {}
    cor_idx = {}
    for g, cores in enumerate(pal_grupo):
        for i, c in enumerate(cores):
            t = tuple(int(v) for v in c)
            rgb2g[t] = g
            cor_idx[(g, t)] = i + 1
    # dedup de tiles com flip
    tiles = [np.zeros((8, 8), dtype=np.int32)]      # tile 0 = vazio
    vistos = {}
    mapa = np.zeros((ty, tx), dtype=np.uint16)
    T = Rq.reshape(ty, 8, tx, 8, 3).transpose(0, 2, 1, 3, 4)   # (ty, tx, 8, 8, 3)
    for y in range(ty):
        for x in range(tx):
            bloco = T[y, x]
            g = rgb2g[tuple(int(v) for v in bloco[0, 0])]
            ind = np.zeros((8, 8), dtype=np.int32)
            for yy in range(8):
                for xx in range(8):
                    ind[yy, xx] = cor_idx[(g, tuple(int(v) for v in bloco[yy, xx]))]
            # procura nas 4 orientacoes
            achou = None
            orient = [ind, ind[:, ::-1], ind[::-1, :], ind[::-1, ::-1]]
            for f in range(4):
                key = orient[f].tobytes()
                if key in vistos:
                    achou = (vistos[key], f)
                    break
            if achou is None:
                if len(tiles) >= 831:
                    raise SystemExit('passou de 831 tiles')
                ti = len(tiles)
                tiles.append(ind)
                vistos[ind.tobytes()] = ti
                mapa[y, x] = ti | (SLOTS[g] << 10)
            else:
                ti, f = achou
                mapa[y, x] = ti | (f << 14) | (SLOTS[g] << 10)
    # confere que cada tile tem um so grupo (pixels sao do grupo do slot)
    n = len(tiles)
    print('fase13 vertical: tiles', n, 'grupos', [len(p) for p in pal_grupo], 'rmse', round(rmse, 2))
    if n > 832:
        raise SystemExit('passou de 832 tiles')
    # empacota
    cor0 = tuple(int(v) for v in pal_grupo[0][0])
    pals = [None] * 8
    pals[1] = []
    for g in range(7):
        pals[SLOTS[g]] = [tuple(int(v) for v in c) for c in pal_grupo[g]]
    palb = b''
    for p in pals:
        vals = [q15(cor0)] + [q15(c) for c in p]
        vals += [0] * (16 - len(vals))
        palb += struct.pack('<16H', *vals)
    pic = b''.join(tile4(t) for t in tiles)
    mapb = mapa.astype('<u2').tobytes()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'fase13.pic'), 'wb').write(pic)
    open(os.path.join(OUT, 'fase13.pal'), 'wb').write(palb)
    open(os.path.join(OUT, 'fase13.map'), 'wb').write(mapb)
    open(os.path.join(OUT, 'fase13.far'), 'wb').write(bytes(4096))
    Image.fromarray(Rq).save(os.path.join(OUT, 'previa_fase13.png'))
    return n


if __name__ == '__main__':
    for K in (820, 806, 790, 760):
        try:
            n = processa(K)
            break
        except SystemExit as e:
            print('  !!', e, '- tentando K menor')
            K -= 14
