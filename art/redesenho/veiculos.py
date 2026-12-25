#!/usr/bin/env python3
"""veiculos.py - chefes que nao sao pessoas (ROTEIRO, secao 11): desenhados por codigo.

128x64 virados para a esquerda: sedan (11), onibus (16), guincho (19), desgovernado (21).
Dois quadros de 64x64: helicoptero (07), avalanche (13), telao (23).
Todos com 4096 bytes: blocos 32x32 na ordem de mao_til.bin (256 a 383 na VRAM).

Uso: python3 art/redesenho/veiculos.py [previa.png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from chefes import GFX, H, grava_pal                                           # noqa: E402
from montar import blocos                                                      # noqa: E402


class Papel:
    """desenho com indices de cor, sem suavizar"""
    def __init__(self, w, h):
        self.im = Image.new('P', (w, h), 0); self.d = ImageDraw.Draw(self.im)

    def pol(self, c, *p): self.d.polygon([p[i:i + 2] for i in range(0, len(p), 2)], fill=c)
    def ret(self, c, a, b, x, y): self.d.rectangle((a, b, x, y), fill=c)
    def lin(self, c, *p): self.d.line(p, fill=c)
    def el(self, c, a, b, x, y): self.d.ellipse((a, b, x, y), fill=c)

    def roda(self, x, y, r, pneu, aro, luz):
        self.el(1, x - r - 1, y - r - 1, x + r + 1, y + r + 1); self.el(pneu, x - r, y - r, x + r, y + r)
        self.el(1, x - r + 3, y - r + 3, x + r - 3, y + r - 3); self.el(aro, x - r + 4, y - r + 4, x + r - 4, y + r - 4)
        self.lin(luz, x - 2, y - r + 5, x + 1, y - r + 5); self.ret(1, x, y, x, y)

    def fim(self):
        g = np.array(self.im); m = g > 0
        v = np.zeros_like(m); v[1:] |= m[:-1]; v[:-1] |= m[1:]; v[:, 1:] |= m[:, :-1]; v[:, :-1] |= m[:, 1:]
        g[v & ~m] = 1
        return g


# 1 contorno, 2-5 lataria (luz -> sombra), 6-7 vidro, 8 cromado claro, 9 cromado escuro,
# 10 farol, 11 lanterna, 12 pneu, 13-15 livres
def carro(amassado):
    p = Papel(128, 64)
    # cabine
    p.pol(4, 38, 31, 50, 15, 88, 15, 101, 31)
    p.lin(2, 51, 14, 87, 14); p.lin(3, 50, 15, 88, 15)
    p.pol(6, 42, 30, 52, 18, 67, 18, 67, 30); p.pol(6, 71, 30, 71, 18, 86, 18, 95, 30)
    p.pol(7, 48, 30, 56, 18, 60, 18, 52, 30); p.pol(7, 76, 30, 82, 18, 85, 18, 80, 30)
    # corpo
    p.pol(3, 3, 37, 8, 32, 40, 30, 100, 30, 122, 32, 126, 36, 126, 48, 3, 48)
    p.lin(2, 8, 32, 40, 30, 100, 30, 122, 32); p.lin(2, 8, 33, 40, 31, 100, 31, 121, 33)
    p.ret(4, 3, 41, 126, 45); p.ret(5, 5, 46, 124, 49)
    p.lin(8, 4, 40, 125, 40); p.lin(9, 4, 41, 125, 41)
    for x in (40, 69, 99): p.lin(5, x, 32, x, 48)
    p.ret(8, 60, 35, 64, 35); p.ret(8, 90, 35, 94, 35)
    # frente e traseira
    p.ret(9, 1, 43, 12, 47); p.lin(8, 1, 43, 12, 43); p.ret(9, 116, 43, 127, 47); p.lin(8, 116, 43, 127, 43)
    p.ret(10, 3, 35, 7, 39); p.ret(8, 3, 34, 7, 34); p.ret(11, 123, 34, 126, 39)
    for x in (27, 101): p.el(1, x - 12, 36, x + 12, 60)
    p.ret(0, 12, 50, 116, 63)
    p.ret(1, 40, 50, 88, 51)
    for x in (27, 101): p.roda(x, 51, 10, 12, 9, 8)
    if amassado:                                     # vidro trincado, para-choque torto, ferrugem
        p.lin(8, 52, 20, 58, 25, 55, 30); p.lin(8, 58, 25, 66, 22); p.lin(8, 58, 25, 65, 29)
        for a in ((12, 34, 18, 36), (46, 43, 53, 47), (76, 34, 84, 36), (106, 43, 112, 46)): p.ret(13, *a)
        p.ret(14, 47, 44, 51, 46); p.ret(14, 78, 35, 81, 35)
        p.pol(1, 74, 44, 79, 42, 84, 45, 79, 47); p.ret(0, 1, 43, 2, 47)
    else:
        p.lin(2, 44, 33, 66, 33); p.lin(2, 73, 33, 96, 33)
    return p.fim()


def onibus():
    p = Papel(128, 64)
    p.pol(3, 1, 20, 5, 4, 126, 4, 126, 50, 1, 50)
    p.lin(2, 6, 4, 126, 4); p.ret(2, 6, 5, 126, 6)
    p.ret(4, 1, 34, 126, 44); p.ret(5, 1, 45, 126, 50)
    p.pol(13, 1, 32, 126, 26, 126, 32, 1, 38); p.pol(14, 1, 39, 126, 33, 126, 35, 1, 41)
    p.pol(6, 3, 23, 7, 9, 15, 9, 15, 26, 3, 27); p.pol(7, 6, 23, 10, 9, 13, 9, 9, 24)
    for x in range(20, 120, 17):
        p.ret(1, x - 1, 9, x + 14, 22); p.ret(6, x, 10, x + 13, 21); p.pol(7, x + 2, 21, x + 7, 10, x + 10, 10, x + 5, 21)
    p.ret(10, 1, 42, 5, 46); p.ret(8, 1, 48, 10, 50); p.ret(11, 124, 38, 126, 43)
    for x in (52, 72): p.ret(9, x, 40, x + 15, 48); p.lin(8, x, 40, x + 15, 40)
    for x in (26, 105): p.el(1, x - 11, 39, x + 11, 61)
    p.ret(0, 1, 52, 126, 63); p.ret(1, 38, 51, 92, 52)
    for x in (26, 105): p.roda(x, 52, 9, 12, 9, 8)
    return p.fim()


def guincho():
    p = Papel(128, 64)
    p.ret(5, 40, 40, 124, 47); p.ret(3, 44, 34, 124, 40); p.lin(2, 44, 34, 124, 34)           # prancha
    for x in range(46, 124, 8): p.pol(13, x, 40, x + 4, 34, x + 7, 34, x + 3, 40)
    p.pol(4, 6, 48, 6, 32, 12, 28, 17, 12, 42, 12, 42, 48)                                     # cabine
    p.pol(3, 6, 32, 12, 28, 17, 12, 42, 12, 42, 34, 6, 38); p.lin(2, 17, 12, 42, 12); p.lin(2, 17, 13, 42, 13)
    p.pol(6, 15, 27, 19, 16, 27, 16, 27, 27); p.ret(6, 30, 16, 38, 27); p.pol(7, 18, 27, 23, 16, 25, 16, 21, 27)
    p.lin(5, 29, 28, 29, 47); p.ret(8, 32, 31, 35, 31)
    p.ret(11, 26, 8, 34, 11); p.lin(10, 27, 8, 30, 8)                                          # giroflex
    p.ret(10, 5, 35, 9, 39); p.ret(9, 3, 44, 16, 48); p.lin(8, 3, 44, 16, 44)
    p.pol(9, 58, 34, 64, 34, 112, 8, 116, 12); p.lin(8, 58, 33, 112, 7); p.pol(5, 80, 34, 86, 34, 92, 20, 88, 20)   # lanca
    p.el(9, 109, 5, 118, 14); p.el(1, 112, 8, 115, 11)
    p.lin(8, 118, 11, 118, 24); p.lin(1, 117, 11, 117, 24)                                     # cabo e gancho
    p.ret(10, 115, 24, 120, 27); p.lin(10, 119, 28, 121, 31); p.lin(10, 121, 31, 118, 34); p.lin(10, 118, 34, 114, 33); p.lin(10, 114, 33, 114, 30)
    p.ret(11, 122, 41, 125, 45)
    for x in (24, 84, 106): p.el(1, x - 11, 38, x + 11, 60)
    p.ret(0, 1, 50, 126, 63); p.ret(1, 38, 49, 72, 50)
    for x in (24, 84, 106): p.roda(x, 51, 9, 12, 9, 8)
    return p.fim()


def helicoptero(k):
    p = Papel(64, 64)
    p.pol(4, 34, 24, 62, 19, 62, 23, 36, 32); p.lin(3, 34, 24, 62, 19)
    p.pol(3, 58, 10, 62, 10, 62, 24, 58, 22); p.el(9, 55, 12 + k, 63, 20 - k)
    p.el(3, 6, 15, 44, 40); p.el(4, 8, 24, 43, 40); p.el(5, 12, 32, 38, 40); p.el(2, 12, 16, 36, 24); p.el(3, 13, 18, 37, 28)
    p.pol(6, 8, 28, 11, 20, 18, 17, 22, 17, 22, 29, 8, 30); p.pol(7, 12, 28, 16, 18, 19, 18, 15, 29)
    p.ret(1, 25, 20, 34, 31); p.ret(6, 26, 21, 33, 27); p.ret(13, 25, 33, 38, 35)
    p.ret(9, 24, 11, 27, 16)
    if k: p.lin(8, 0, 11, 52, 11); p.lin(9, 6, 12, 46, 12)
    else: p.lin(8, 12, 11, 40, 11); p.lin(9, 0, 10, 51, 10)
    p.lin(9, 12, 43, 38, 43); p.lin(9, 16, 39, 14, 43); p.lin(9, 32, 39, 34, 43)
    p.lin(8, 25, 43, 25, 50); p.ret(10, 22, 50, 28, 52)
    p.lin(10, 25, 53, 25, 60); p.lin(10, 25, 61, 20, 61); p.lin(10, 19, 60, 19, 56); p.lin(10, 26, 53, 26, 60); p.lin(10, 20, 62, 25, 62)
    return p.fim()


def avalanche(k):
    """nuvem de barulho: rolos de neve com ondas de som, cara fechada e, no chao, tonta"""
    p = Papel(64, 64)
    for x, y, r in ((14, 40, 13), (30, 46, 15), (48, 42, 14), (18, 24, 14), (36, 18, 16), (50, 28, 12), (32, 32, 20)):
        y += k * 3
        p.el(5, x - r, y - r, x + r, y + r); p.el(4, x - r + 1, y - r, x + r - 2, y + r - 3)
    for x, y, r in ((14, 38, 10), (30, 44, 12), (48, 40, 11), (18, 22, 11), (36, 16, 13), (50, 26, 9)):
        y += k * 3
        p.el(3, x - r, y - r, x + r - 1, y + r - 2); p.el(2, x - r + 2, y - r + 1, x + r - 5, y + r - 7)
    y = k * 3
    if k == 0:
        p.pol(1, 16, 22, 28, 28, 26, 34, 18, 32); p.pol(1, 48, 22, 36, 28, 38, 34, 46, 32)
        p.pol(11, 19, 26, 26, 30, 24, 32, 20, 31); p.pol(11, 45, 26, 38, 30, 40, 32, 44, 31)
        p.pol(1, 20, 40, 44, 40, 40, 53, 24, 53)
        for x in range(23, 42, 4): p.pol(2, x, 41, x + 3, 41, x + 1, 45)
        p.ret(11, 27, 49, 37, 51)
    else:
        for x in (22, 42):
            p.lin(1, x - 4, 26 + y, x + 4, 34 + y); p.lin(1, x + 4, 26 + y, x - 4, 34 + y)
            p.lin(1, x - 3, 26 + y, x + 5, 34 + y); p.lin(1, x + 5, 26 + y, x - 3, 34 + y)
        p.el(1, 26, 40 + y, 38, 49 + y); p.el(11, 28, 44 + y, 36, 48 + y)
    return p.fim()


def telao(k):
    """o telao da GrabbStream: o rosto do Sr. Grabb na tela; no chao, a tela falha"""
    p = Papel(64, 64)
    p.ret(9, 2, 6, 61, 52); p.lin(8, 2, 6, 61, 6); p.lin(8, 2, 6, 2, 52); p.ret(5, 5, 9, 58, 46)
    p.ret(1, 6, 10, 57, 45)
    p.ret(13 if k == 0 else 7, 7, 11, 56, 44)
    for x in range(7, 56, 10): p.ret(14 if x > 7 else 11, x, 11, x + 8, 14)              # as abas
    if k == 0:
        p.el(2, 21, 16, 43, 43); p.pol(8, 21, 24, 23, 15, 41, 15, 43, 24, 40, 20, 24, 20)      # cabelo grisalho
        p.ret(1, 25, 25, 29, 27); p.ret(1, 35, 25, 39, 27); p.lin(1, 24, 22, 30, 24); p.lin(1, 40, 22, 34, 24)
        p.ret(10, 26, 26, 27, 26); p.ret(10, 36, 26, 37, 26); p.lin(3, 32, 26, 32, 31); p.lin(3, 32, 31, 30, 31)
        p.pol(1, 25, 34, 39, 34, 36, 40, 28, 40); p.ret(10, 27, 35, 37, 36); p.lin(9, 25, 33, 39, 33); p.ret(9, 31, 41, 33, 43)
    else:
        for y, x, w, c in ((17, 8, 40, 6), (20, 20, 34, 10), (24, 7, 26, 6), (27, 16, 38, 13), (31, 26, 28, 6), (34, 9, 30, 10), (38, 22, 34, 6), (41, 8, 22, 13)):
            p.ret(c, x, y, x + w, y + 1)
        p.lin(10, 30, 12, 26, 22, 34, 27, 29, 43); p.lin(1, 31, 12, 27, 22, 35, 27, 30, 43)
    p.ret(11 if k == 0 else 9, 54, 49, 56, 50); p.ret(9, 24, 53, 39, 57); p.ret(5, 26, 54, 37, 58); p.ret(8, 18, 59, 45, 60)
    return p.fim()


CROMO = H('c8d0e0 787c90')
FAROL = H('f8f0a0 e03030 383440')
TUDO = {
    'sedan': ([carro(0)], H('10101a 8088a8 383848 262634 181824 506890 90b0d8') + CROMO + FAROL + H('302030 201820 ffffff')),
    'onibus': ([onibus()], H('10101a b0b8c8 6c7488 4c5268 343848 283858 6880b0') + CROMO + FAROL + H('a82038 e0b850 ffffff')),
    'guincho': ([guincho()], H('10101a f8d878 e0a030 a86820 684018 304868 88b0d0') + CROMO + FAROL + H('302430 201820 ffffff')),
    'desgovernado': ([carro(1)], H('10101a c89078 985048 6c3438 442028 405068 88a0b8') + CROMO + FAROL + H('805838 503020 ffffff')),
    'helicoptero': ([helicoptero(0), helicoptero(1)], H('10101a 9090b8 58587c 3c3c58 282840 7088a8 b8d0e8') + CROMO + H('f8c838 e03030 383440 d02838 802030 ffffff')),
    'avalanche': ([avalanche(0), avalanche(1)], H('10101a f8f8f8 c8d8f0 90a8d0 607098 506890 90b0d8') + CROMO + FAROL + H('302030 201820 ffffff')),
    'telao': ([telao(0), telao(1)], H('10101a f0c8a0 b08060 382838 282838 40e0e8 204868') + CROMO + H('f8f8c0 f04048 383440 6830a0 9860d0 ffffff')),
}


def grava(nome, gs, pal):
    ls = []
    for g in gs:
        for y in (0, 32):
            for x in range(0, g.shape[1], 32): ls.append((g, x, y))
    b = blocos(ls)
    assert len(b) == 4096, (nome, len(b))
    open(f'{GFX}/maq_{nome}.bin', 'wb').write(b)
    grava_pal(nome, [(0, 0, 0)] + pal)


if __name__ == '__main__':
    z = 4
    im = Image.new('RGB', (2 * 132 * z, 4 * 68 * z), (90, 100, 110))
    for i, (n, (gs, pal)) in enumerate(TUDO.items()):
        grava(n, gs, pal)
        g = np.concatenate(gs, 1); a = np.array([(0, 0, 0)] + pal, np.uint8)[g]; a[g == 0] = (90, 100, 110)
        im.paste(Image.fromarray(a).resize((128 * z, 64 * z), 0), ((i % 2) * 132 * z, (i // 2) * 68 * z))
    if len(sys.argv) > 1: im.save(sys.argv[1])
