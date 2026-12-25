#!/usr/bin/env python3
"""chefes.py - chefes proprios das fases 06 a 24 (ROTEIRO, secao 11)

Pessoas: partem dos quadros prontos em game/gfx (inimigos.py), com outras cores e
outra cabeca (chapeu, capuz, bico, megafone): luta_<nome>.bin + pal_<nome>.bin.
So de cor: pal_palido (18), pal_legado (24).
Maquinas (veiculos.py) sao desenhadas por codigo.

Uso: python3 art/redesenho/chefes.py [previa.png]
"""
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from final import GFX, quadros, salva                                         # noqa: E402

PRETO = (16, 16, 24)


def H(*c):
    return [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in ' '.join(c).split()]


def le_pal(n):
    b = open(f'{GFX}/{n}.bin', 'rb').read()
    v = [b[2 * i] | b[2 * i + 1] << 8 for i in range(16)]
    return [((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8) for c in v]


def grava_pal(n, pal):
    pal = [PRETO if i == 0 else p for i, p in enumerate(pal)] + [(0, 0, 0)] * (16 - len(pal))
    with open(f'{GFX}/pal_{n}.bin', 'wb') as f:
        for r, g, b in pal:
            f.write((min(r >> 3, 31) | min(g >> 3, 31) << 5 | min(b >> 3, 31) << 10).to_bytes(2, 'little'))


# cabeca (esquerda, direita, topo) em cada quadro; None = caido
CAB = {
    'grafico': [(12, 21, 4), (14, 22, 4), (13, 22, 4), (13, 22, 4), (12, 19, 4), None, (11, 17, 4), (6, 12, 4),
                (11, 21, 8), (8, 14, 22), (12, 21, 11), (12, 19, 4), (10, 19, 4), (13, 20, 4), (6, 15, 8), (15, 24, 15)],
    'executivo': [(11, 20, 4), (14, 23, 4), (13, 23, 4), (14, 23, 4), (12, 18, 4), None, (11, 18, 4), (4, 10, 4),
                  (13, 23, 10), (9, 15, 19), (18, 28, 15), (13, 19, 8), (10, 21, 4), (13, 19, 9), (8, 16, 9), (13, 23, 18)],
    'security': [(11, 19, 4), (13, 22, 4), (13, 22, 4), (13, 22, 4), (13, 19, 4), None, (10, 17, 4), (6, 12, 4),
                 (13, 22, 9), (8, 14, 20), (17, 27, 13), (12, 18, 8), (10, 20, 4), (13, 19, 8), (9, 17, 10), (13, 22, 16)],
    'grabb': [(11, 20, 4), (13, 22, 4), (13, 22, 4), (13, 22, 4), (11, 18, 4), None, (10, 17, 4), (7, 14, 4),
              (12, 20, 8), (8, 15, 16), (18, 28, 8), (11, 18, 4), (10, 21, 4), (12, 19, 4), (10, 18, 9), (13, 22, 14)],
    'rixa': [(10, 19, 4), (13, 22, 4), (13, 22, 4), (13, 23, 4), (12, 18, 4), None, (12, 18, 4), (6, 13, 4),
             (12, 22, 9), (8, 15, 18), (17, 27, 12), (13, 19, 8), (10, 20, 4), (13, 19, 8), (9, 17, 9), (13, 22, 14)],
    'reporter': [(10, 20, 4), (12, 22, 4), (11, 21, 4), (13, 23, 4), (10, 17, 4), None, (10, 18, 4), (6, 13, 4),
                 (11, 21, 6), (9, 16, 14), (19, 29, 11), (11, 19, 4), (9, 20, 4), (11, 19, 4), (6, 15, 6), (12, 23, 13)],
    'manchete': [(10, 19, 4), (12, 22, 4), (10, 19, 4), (12, 22, 4), (10, 17, 4), None, (11, 18, 4), (8, 14, 4),
                 (12, 21, 4), (9, 15, 14), (19, 29, 4), (11, 18, 4), (10, 20, 4), (12, 19, 4), (9, 20, 7), (14, 23, 11)],
    'pintor': [(11, 21, 4), (12, 22, 4), (11, 21, 4), (12, 22, 4), (12, 19, 4), None, (10, 17, 5), (6, 13, 5),
               (11, 21, 7), (7, 14, 16), (15, 25, 13), (11, 18, 6), (9, 19, 4), (12, 19, 4), (9, 16, 9), (13, 23, 11)],
}
# quadro caido, girado para ficar de pe (cabeca para cima)
CAIDO = {'grafico': (5, 14, 2), 'executivo': (5, 14, 2), 'security': (5, 14, 2), 'grabb': (4, 14, 2),
         'rixa': (4, 14, 2), 'reporter': (4, 15, 2), 'manchete': (5, 15, 2), 'pintor': (5, 15, 2)}
PALETA = {'security': 'luta_ini_pal', 'rixa': 'pal_gangue'}


class Tela:
    """um quadro em RGB; mapa = indice original de cada ponto (-1 = novo)"""
    def __init__(self, g, pal):
        self.g = g.astype(int)
        self.rgb = np.array(pal, int)[g]
        self.on = g > 0

    def p(self, x, y, c):
        h, w = self.on.shape
        if 0 <= x < w and 0 <= y < h:
            self.on[y, x] = True; self.rgb[y, x] = c; self.g[y, x] = -1

    def linha(self, x0, x1, y, c):
        for x in range(x0, x1 + 1): self.p(x, y, c)

    def apaga(self, x0, x1, y0, y1):
        self.on[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1] = False
        self.g[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1] = 0

    def troca(self, indices, rampa, orig, onde=None):
        """as cores 'indices' viram a rampa (clara -> escura), pela luminosidade"""
        l = {i: orig[i][0] * .3 + orig[i][1] * .59 + orig[i][2] * .11 for i in indices}
        a, b = max(l.values()), min(l.values())
        for i in indices:
            c = rampa[int(round((a - l[i]) / max(a - b, 1) * (len(rampa) - 1)))]
            m = self.g == i
            if onde is not None: m &= onde
            self.rgb[m] = c

    def contorno(self):
        """so em volta do que foi desenhado aqui: o resto ja tem contorno"""
        m = self.on & (self.g == -1)
        v = np.zeros_like(m)
        v[1:] |= m[:-1]; v[:-1] |= m[1:]; v[:, 1:] |= m[:, :-1]; v[:, :-1] |= m[:, 1:]
        n = v & ~self.on
        self.rgb[n] = PRETO; self.on = self.on | n

    def zona(self, x0, x1, y0, y1):
        z = np.zeros(self.on.shape, bool)
        z[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1] = True
        return z


def junta(telas):
    """as cores de todos os quadros em no maximo 15, juntando as mais parecidas"""
    cont = {}
    for t in telas:
        for c, n in zip(*np.unique((t.rgb[t.on] & 0xF8), axis=0, return_counts=True)):
            c = tuple(int(v) for v in c); cont[c] = cont.get(c, 0) + int(n)
    para = {c: c for c in cont}
    while len(cont) > 15:
        cs = list(cont); m = None
        for i in range(len(cs)):
            for j in range(i):
                a, b = cs[i], cs[j]
                d = sum((x - y) ** 2 for x, y in zip(a, b)) * min(cont[a], cont[b]) ** .7
                if m is None or d < m[0]: m = (d, a, b)
        _, a, b = m
        if cont[a] > cont[b]: a, b = b, a
        cont[b] += cont.pop(a)
        for k, v in para.items():
            if v == a: para[k] = b
    cores = sorted(cont, key=sum)
    ind = {c: i + 1 for i, c in enumerate(cores)}
    gs = []
    for t in telas:
        g = np.zeros(t.on.shape, np.uint8)
        for y, x in zip(*np.nonzero(t.on)):
            g[y, x] = ind[para[tuple(int(v) & 0xF8 for v in t.rgb[y, x])]]
        gs.append(g)
    return gs, [(0, 0, 0)] + cores


def pessoa(nome, base, corpo, cabeca):
    """corpo(tela, orig) troca as cores; cabeca(tela, l, r, t, orig, k) desenha por cima"""
    orig = le_pal(PALETA.get(base, f'pal_{base}'))
    telas = []
    for k, g in enumerate(quadros(base)):
        if k == 5:                          # caido: a metade da cabeca gira, e desenhada em pe e volta
            alto = Tela(np.rot90(g[:32], -1), orig)
            corpo(alto, orig, CAIDO[base]); cabeca(alto, *CAIDO[base], orig, k); alto.contorno()
            baixo = Tela(g[32:], orig); corpo(baixo, orig, None)
            t = Tela(g, orig)
            t.rgb = np.concatenate([np.rot90(alto.rgb), baixo.rgb]); t.on = np.concatenate([np.rot90(alto.on), baixo.on])
        else:
            t = Tela(g, orig); corpo(t, orig, CAB[base][k]); cabeca(t, *CAB[base][k], orig, k); t.contorno()
        telas.append(t)
    gs, pal = junta(telas)
    salva(nome, gs); grava_pal(nome, pal)
    return gs, pal


# ------------------------------------------------------------ roupas e cabecas
TERNO_EX = (4, 5, 7, 8, 10, 11, 12, 13, 14)
TERNO_GR = (4, 5, 7, 8, 9, 10, 11, 12, 13)
CASACO_RE = (2, 3, 4, 5, 6, 7, 8, 9)


def oculos(t, l, r, y, lente, brilho=None):
    m = max(l + (r - l) // 2, l + 2)
    t.linha(m - 1, r, y, lente); t.linha(m, r, y + 1, lente)
    if brilho: t.p(r - 1, y, brilho); t.p(m, y, brilho)


def chapeu_cowboy(t, l, r, y, c):
    """c = (luz, meio, sombra, fita); y = linha da aba"""
    m = (l + r) // 2
    for d, (a, b) in enumerate(((l, r), (l, r), (l, r), (l + 1, r - 1), (l + 1, r - 1))):
        for x in range(a, b + 1): t.p(x, y - 1 - d, c[0] if x < m else c[1])
    t.linha(l, r, y - 1, c[3]); t.p(m, y - 5, c[2]); t.p(m, y - 4, c[2])
    t.linha(l - 3, r + 3, y, c[1]); t.linha(l - 1, r + 1, y + 1, c[2])
    for x in (l - 4, r + 4): t.p(x, y - 1, c[0])


def projecionista():
    def corpo(t, o, cx):
        t.troca((4, 5, 7, 8, 9, 11, 12, 14), H('88889c 606074 484858 343444 242432'), o)
        t.troca((2,), H('d8c8a0'), o)

    def cab(t, l, r, y, o, k):
        t.linha(l, r, y + 1, (200, 48, 40)); t.linha(l, r, y + 2, (136, 24, 32))
        oculos(t, l, r, y + 6, (248, 216, 72), (255, 255, 232))
    return pessoa('projecionista', 'grafico', corpo, cab)


def contador():
    def corpo(t, o, cx):
        t.troca(TERNO_EX, H('a89058 806838 604c28 443418 302410'), o)
        t.troca((9,), H('383028'), o); t.troca((15,), H('38a058'), o)

    def cab(t, l, r, y, o, k):
        t.troca((9,), H('e8b890'), o, t.zona(l - 1, r + 1, y, y + 3))
        for x in range(l, r + 1):
            for yy in range(y, y + 4):
                if t.on[yy, x] and t.g[yy, x] != 1: t.p(x, yy, (232, 192, 152) if yy < y + 3 else (200, 144, 104))
        for yy in range(y + 4, y + 8): t.p(l, yy, (184, 184, 184)); t.p(l + 1, yy, (136, 136, 144))
        t.linha(l + 1, r + 3, y + 4, (72, 200, 104)); t.linha(l + 1, r + 2, y + 5, (32, 128, 72))
        t.p(r - 1, y + 6, (248, 248, 248)); t.p(r, y + 6, (248, 248, 248))
    return pessoa('contador', 'executivo', corpo, cab)


def megafone():
    def corpo(t, o, cx):
        t.troca(TERNO_EX, H('a8a8b0 808088 606068 444450 2c2c38'), o)
        t.troca((9,), H('202028'), o); t.troca((2, 3, 6), H('f0f0f0 a8a8b0 606068'), o)

    def cab(t, l, r, y, o, k):
        t.apaga(l - 1, r + 1, y - 2, y + 9)
        cy = y + 5
        for x in range(l - 2, r + 6):                    # o cone, da boca pequena para a grande
            d = x - (l - 2); n = (r + 6) - (l - 2)
            h = 2 + int(5.4 * (d / n) ** 1.3)
            for yy in range(-h, h + 1):
                t.p(x, cy + yy, (248, 104, 88) if yy < -h // 2 else (216, 40, 48) if yy < h // 2 else (136, 16, 32))
        for yy in range(-7, 8): t.p(r + 6, cy + yy, (248, 248, 248)); t.p(r + 5, cy + yy, (184, 184, 192))
        for yy in range(-3, 4): t.p(r + 5, cy + yy, (64, 16, 24))
        for yy in range(6, 10): t.linha(l + 2, l + 4, y + yy, (96, 96, 104))
    return pessoa('megafone', 'executivo', corpo, cab)


def promotor():
    def corpo(t, o, cx):
        z = t.zona(cx[0] - 2, cx[1] + 2, 0, cx[2] + 11) if cx else np.zeros(t.on.shape, bool)
        t.troca(TERNO_GR, H('f8f0d8 e0d0a8 c0a878 98804c 685430'), o, ~z)
        t.troca((2, 3, 6), H('e8b088 b87850 804c38'), o); t.troca((14,), H('704020'), o)
        t.troca((15,), H('4070d8'), o)

    def cab(t, l, r, y, o, k):
        t.troca(TERNO_GR, H('b87850 804c38'), o, t.zona(l - 1, r + 1, y + 3, y + 11))
        chapeu_cowboy(t, l, r, y + 3, H('f8f8f0 d8d0c0 988868 d03838'))
        oculos(t, l, r, y + 6, (32, 32, 48))
    return pessoa('promotor', 'grabb', corpo, cab)


def xerife():
    def corpo(t, o, cx):
        t.troca((2, 3, 4, 14), H('d8b070 b88c50 886438 644828'), o)
        t.troca((5, 6), H('5c4c80 383058'), o)
        if cx: 
            l, r, y = cx
            x = l + (3 if r - l > 7 else 1)
            for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)): t.p(x + dx, y + 17 + dy, (248, 224, 80))

    def cab(t, l, r, y, o, k):
        chapeu_cowboy(t, l, r, y + 3, H('b07840 885828 583818 e8c048'))
        m = (l + r) // 2
        t.linha(m, r, y + 9, (72, 40, 24)); t.p(m, y + 10, (72, 40, 24)); t.p(r, y + 10, (72, 40, 24))
    return pessoa('xerife', 'security', corpo, cab)


def forte():
    def corpo(t, o, cx):
        z = t.zona(cx[0] - 5, cx[1] + 2, 0, cx[2] + 13) if cx else np.zeros(t.on.shape, bool)
        t.troca((2, 7, 8, 15), H('f8d060 e0a838 a87020 a87020'), o, ~z)
        n = (t.g == 2) & ~z
        for y, x in zip(*np.nonzero(n)):
            if (x * 5 + y * 3) % 11 == 0 or (x * 5 + y * 3) % 11 == 5 and y % 2: t.rgb[y, x] = (136, 72, 24)
        t.troca((11, 12, 13, 14), H('b03040 882030 601828 401020'), o, ~z)
        t.troca((3,), H('401020'), o, ~z)

    def cab(t, l, r, y, o, k):
        m = (l + r) // 2
        for yy in range(y, y + 13):                      # sem lenco nem barba: careca de bigodao
            for x in range(l - 6, r + 3):
                if not (0 <= x < 32 and yy < 64 and t.on[yy, x]): continue
                v = t.g[yy, x]
                if x < l - 1:
                    if yy < y + 9 and v in (1, 3, 11): t.on[yy, x] = False
                elif l <= x <= r and yy > y and (v == 3 or yy > y + 6 and v in (1, 11, 12, 13, 14) or yy < y + 4):
                    t.p(x, yy, (248, 208, 168) if yy < y + 3 and l < x < r else (160, 104, 64) if x == l or yy > y + 10 else (216, 160, 112))
        t.linha(m - 1, r + 1, y + 8, (80, 40, 24)); t.linha(m, r, y + 9, (80, 40, 24))
        t.p(m - 2, y + 7, (80, 40, 24)); t.p(r + 1, y + 7, (80, 40, 24))
    return pessoa('forte', 'rixa', corpo, cab)


def encapuzado():
    def corpo(t, o, cx):
        t.troca(CASACO_RE, H('b070e0 8c48c0 6c309c 502078 381458'), o)
        t.troca((10, 15), H('381458'), o); t.troca((11, 13, 14), H('302040 201428'), o); t.troca((12,), H('281038'), o)

    def cab(t, l, r, y, o, k):
        t.apaga(l - 3, r + 3, y - 1, y + 5)
        m = (l + r) // 2
        for d in range(-3, 13):                          # o capuz, com a ponta para tras
            a = l - 1 + max(0, 2 - d) - (1 if d > 8 else 0); b = r + 1 - max(0, 3 - d)
            if d < 0: a, b = l + d + 2, l + d + 5
            for x in range(a, b + 1):
                t.p(x, y + d, (176, 112, 224) if x < a + 2 else (140, 72, 192) if x < m else (108, 48, 156))
        for d in range(3, 11):
            for x in range(m - 1, r + 1): t.p(x, y + d, (208, 40, 40) if d < 8 else (144, 24, 32))
        for x in (m, r - 1): t.p(x, y + 5, (248, 240, 200)); t.p(x, y + 6, PRETO)
    return pessoa('encapuzado', 'reporter', corpo, cab)


def inquisidor():
    def corpo(t, o, cx):
        t.troca((5, 6, 7, 8, 9, 10), H('d04040 a82434 801828 581020 380c18'), o)
        t.troca((2, 3, 4), H('505060 383848 282834'), o); t.troca((15,), H('e8c060'), o)

    def cab(t, l, r, y, o, k):
        t.troca((5, 6, 7, 8, 9, 10), H('505060 383848 282834'), o, t.zona(l - 4, r + 5, y - 1, y + 9))
        t.troca((15,), H('d04040'), o, t.zona(l - 4, r + 5, y - 1, y + 9))
        m = (l + r) // 2
        for d in range(9, 16):
            for x in range(l, r + 1): t.p(x, y + d, (232, 216, 176) if x > m - 1 else (56, 56, 72))
        for d in range(0, 8):                            # o bico
            for h in range(0, max(1, 4 - d // 2)):
                t.p(r + 1 + d, y + 11 + d // 2 + h, (248, 240, 208) if h == 0 else (200, 168, 120) if h < 3 else (136, 104, 72))
        t.p(r - 1, y + 11, (208, 40, 40)); t.p(r - 2, y + 11, PRETO); t.p(r, y + 11, PRETO); t.p(r - 1, y + 10, PRETO); t.p(r - 1, y + 12, PRETO)
    return pessoa('inquisidor', 'manchete', corpo, cab)


def lounge():
    def corpo(t, o, cx):
        z = t.zona(cx[0] - 2, cx[1] + 2, 0, cx[2] + 11) if cx else np.zeros(t.on.shape, bool)
        t.troca(TERNO_GR, H('f088c8 d04ca0 a03080 702060 481444'), o, ~z)
        n = np.isin(t.g, TERNO_GR) & ~z
        for y, x in zip(*np.nonzero(n)):                 # lantejoulas
            if (x * 7 + y * 5) % 13 == 0: t.rgb[y, x] = (255, 232, 248)
        t.troca((2, 3, 6), H('e8b088 b87850 804c38'), o); t.troca((15,), H('f8d848'), o)

    def cab(t, l, r, y, o, k):
        t.troca(TERNO_GR, H('b87850 804c38'), o, t.zona(l - 1, r + 1, y + 4, y + 11))
        for d in range(-2, 4):                           # topete
            a, b = (l, r) if d >= 0 else (l + 2, r + 1)
            for x in range(a, b + 1): t.p(x, y + d, (112, 64, 40) if d in (-1, 0) and x > l + 2 else (56, 32, 28))
        t.linha(l, l + 1, y + 4, (56, 32, 28)); t.linha(l, l + 1, y + 5, (56, 32, 28)); t.p(l, y + 6, (56, 32, 28))
        oculos(t, l, r, y + 5, (240, 184, 48), (255, 232, 248))
    return pessoa('lounge', 'grabb', corpo, cab)


def colecionador():
    def corpo(t, o, cx):
        t.troca(CASACO_RE, H('70b088 4c8c68 34684c 244c3c 18342c'), o)
        t.troca((10, 15), H('e8c048'), o); t.troca((11, 13, 14), H('503828 302018'), o); t.troca((12,), H('201810'), o)

    def cab(t, l, r, y, o, k):
        t.apaga(l - 3, r + 3, y - 1, y + 5)
        m = (l + r) // 2
        for d in range(-3, 4):                           # cartola baixa, com fita dourada
            for x in range(l, r + 1): t.p(x, y + d, (232, 192, 72) if d == 3 else (80, 64, 72) if x < l + 3 else (48, 36, 44))
        t.linha(l - 3, r + 3, y + 4, (48, 36, 44)); t.linha(l, r, y + 5, (24, 20, 28))
        for d in range(6, 13):
            for x in range(l + 1, r + 1): t.p(x, y + d, (232, 192, 152) if x > m - 1 else (184, 184, 184) if d < 9 else (192, 136, 104))
        t.p(m, y + 7, PRETO)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): t.p(r - 1 + dx, y + 7 + dy, (232, 192, 72))
        t.p(r - 1, y + 7, (255, 255, 255)); t.linha(m, r, y + 10, (136, 136, 144))
    return pessoa('colecionador', 'reporter', corpo, cab)


def critico():
    def corpo(t, o, cx):
        t.troca((2, 3, 5, 6, 7, 9, 10, 14, 15), H('787880 5c5c64 484850 34343c 24242c'), o)
        t.troca((11, 13), H('303038 1c1c24'), o)
        if cx:
            l, r, y = cx
            for d in range(12, 15): t.linha(l, r - 1, y + d, (216, 40, 48) if d < 14 else (136, 16, 32))

    def cab(t, l, r, y, o, k):
        t.linha(l + 2, r - 3, y + 1, (104, 104, 112))
        oculos(t, l, r, y + 7, PRETO, (248, 248, 248))
    return pessoa('critico', 'pintor', corpo, cab)


def so_cor():
    """mesmo corpo, outra paleta (o corpo da Seguranca e o do Sr. Grabb)"""
    p = le_pal('luta_ini_pal')
    for i, c in zip((2, 3, 4, 14), H('404858 303848 242a38 242a38')): p[i] = c
    for i, c in zip((5, 6), H('282830 181820')): p[i] = c
    for i, c in zip((7, 8, 9, 10, 11), H('f8f8f8 d0dce8 98a8c0 607090 384058')): p[i] = c
    grava_pal('palido', p)
    p = le_pal('pal_grabb')
    for i, c in zip((4, 5, 7, 8, 9, 10, 12, 13, 14), H('d8d8e0 b0a060 988848 786838 68583c 584830 403424 302820 181418')): p[i] = c
    p[2], p[3], p[6], p[11] = H('e8d8d0 c0a8a0 988078 584840')
    grava_pal('legado', p)


TODOS = (projecionista, contador, megafone, promotor, xerife, forte, encapuzado, inquisidor, lounge, colecionador, critico)

if __name__ == '__main__':
    z = 3
    im = Image.new('RGB', (16 * (32 * z + 4), len(TODOS) * (64 * z + 4)), (60, 70, 90))
    for r, f in enumerate(TODOS):
        gs, pal = f()
        for k, g in enumerate(gs):
            a = np.array(pal, np.uint8)[g]; a[g == 0] = (60, 70, 90)
            im.paste(Image.fromarray(a).resize((32 * z, 64 * z), 0), (k * (32 * z + 4), r * (64 * z + 4)))
        print(f.__name__, len(pal), 'cores')
    so_cor()
    if len(sys.argv) > 1: im.save(sys.argv[1])
