"""cenario_base.py - ferramentas de desenho e conversao dos cenarios (ver cenarios.py)."""
import os
import random
import struct

from PIL import Image, ImageDraw

import inimigos
from lutadores import LETRAS

ALT = 224
FONTE = dict(LETRAS)
FONTE.update(inimigos.LETRAS)
FONTE['!'] = '00100 00100 00100 00100 00000 00100'
FONTE['-'] = '00000 00000 11111 00000 00000 00000'
FONTE["'"] = '00100 00100 00000 00000 00000 00000'


class _Desenho:
    """ImageDraw com deslocamento vertical (Tela.oy)"""

    def __init__(s, tela):
        s.t = tela
        s.d = ImageDraw.Draw(tela.im)

    def _pts(s, pts):
        if pts and isinstance(pts[0], (tuple, list)):
            return [(x, y + s.t.oy) for x, y in pts]
        return [v + s.t.oy if k & 1 else v for k, v in enumerate(pts)]

    def rectangle(s, xy, **k):
        s.d.rectangle(s._pts(list(xy)), **k)

    def ellipse(s, xy, **k):
        s.d.ellipse(s._pts(list(xy)), **k)

    def polygon(s, pts, **k):
        s.d.polygon(s._pts(list(pts)), **k)

    def line(s, pts, **k):
        s.d.line(s._pts(list(pts)), **k)

    def point(s, xy, **k):
        s.d.point((xy[0], xy[1] + s.t.oy), **k)


class Tela:
    """folha de desenho sem suavizacao; o que nao for pintado fica transparente"""

    def __init__(s, larg, alt=ALT):
        s.w, s.h = larg, alt
        s.im = Image.new('RGBA', (larg, alt), (0, 0, 0, 0))
        s.oy = 0
        s.d = _Desenho(s)

    def r(s, x, y, w, h, c):
        if w > 0 and h > 0:
            s.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def e(s, x, y, w, h, c):
        s.d.ellipse((x, y, x + w - 1, y + h - 1), fill=c)

    def p(s, pts, c):
        s.d.polygon(pts, fill=c)

    def l(s, pts, c, w=1):
        s.d.line(pts, fill=c, width=w)

    def pt(s, x, y, c):
        s.d.point((x, y), fill=c)

    def box(s, x, y, w, h, c, hi, lo):
        """bloco com luz em cima e a esquerda, sombra embaixo e a direita"""
        s.r(x, y, w, h, c)
        s.r(x, y, w, 1, hi)
        s.r(x, y, 1, h, hi)
        s.r(x, y + h - 1, w, 1, lo)
        s.r(x + w - 1, y, 1, h, lo)

    def mold(s, x, y, w, h, c, borda, g=1):
        s.r(x, y, w, h, borda)
        s.r(x + g, y + g, w - 2 * g, h - 2 * g, c)

    def grad(s, x, y, w, h, cores):
        """degrade vertical pontilhado"""
        n = len(cores) - 1
        for yy in range(h):
            t = yy / max(1, h - 1) * n
            i = min(n - 1, int(t))
            f = t - i
            for xx in range(w):
                lim = ((.2, .7), (.95, .45))[yy & 1][xx & 1]
                s.d.point((x + xx, y + yy), fill=cores[i + 1] if f > lim else cores[i])

    def tijolo(s, x, y, w, h, c, junta, hi):
        s.r(x, y, w, h, c)
        for yy in range(h):
            if yy % 4 == 3:
                s.r(x, y + yy, w, 1, junta)
            elif yy % 4 == 0:
                for xx in range(0, w):
                    k = xx % 8
                    if k == (0 if yy % 8 < 4 else 4):
                        s.d.point((x + xx, y + yy), fill=hi)
        for yy in range(h):
            if yy % 4 != 3:
                for xx in range(7 if yy % 8 < 4 else 3, w, 8):
                    s.d.point((x + xx, y + yy), fill=junta)

    def txt(s, x, y, t, c, k=1, sombra=None):
        if sombra is not None:
            s.txt(x + k, y + k, t, sombra, k)
        for ch in t:
            if ch in FONTE:
                for yy, lin in enumerate(FONTE[ch].split()):
                    for xx, v in enumerate(lin):
                        if v == '1':
                            s.r(x + xx * k, y + yy * k, k, k, c)
            x += 6 * k if ch != ' ' else 4 * k

    def ruido(s, x, y, w, h, cores, n, px=32, py=16, sem=1):
        """salpicado que se repete a cada px x py pixels"""
        rnd = random.Random(sem)
        pts = [(rnd.randrange(px), rnd.randrange(py), rnd.choice(cores)) for _ in range(n)]
        for oy in range(0, h, py):
            for ox in range(0, w, px):
                for a, b, c in pts:
                    if ox + a < w and oy + b < h:
                        s.d.point((x + ox + a, y + oy + b), fill=c)

    def apaga(s, x, y, w, h):
        s.im.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        s.d = _Desenho(s)

    def cola(s, outra, x, y, vira=False):
        im = outra.im.transpose(Image.FLIP_LEFT_RIGHT) if vira else outra.im
        s.im.paste(im, (x, y), im)
        s.d = _Desenho(s)


# ------------------------------------------------------------- conversao
def _q(c):
    return (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10


def _blocos(im):
    """lista por coluna: cada bloco 8x8 = tupla de 64 cores SNES (None = transparente)"""
    px = im.load()
    out = []
    for tx in range(im.width // 8):
        col = []
        for ty in range(im.height // 8):
            b = []
            for y in range(8):
                for x in range(8):
                    c = px[tx * 8 + x, ty * 8 + y]
                    b.append(_q(c) if c[3] > 127 else None)
            col.append(tuple(b))
        out.append(col)
    return out


def _perto(a, b):
    return sum(((a >> k & 31) - (b >> k & 31)) ** 2 for k in (0, 5, 10))


def converte(nome, frente, fundo, cor0):
    """frente (BG1) e fundo (BG2) -> tiles, paletas, mapas; dividem tiles e paletas"""
    bl = [_blocos(frente), _blocos(fundo)]
    usos = {}
    for b in bl:
        for col in b:
            for t in col:
                s = frozenset(c for c in t if c is not None)
                usos[s] = usos.get(s, 0) + 1
    # nenhum bloco com mais de 15 cores: junta as mais parecidas
    troca = {}
    for s in list(usos):
        m = {}
        v = set(s)
        while len(v) > 15:
            a, b = min(((a, b) for a in v for b in v if a < b), key=lambda p: _perto(*p))
            v.discard(b)
            m[b] = a
        if m:
            troca[s] = m
    conj = sorted({frozenset(set(s) - set(troca.get(s, {}))) for s in usos}, key=len, reverse=True)
    conj = [s for s in conj if s and not any(s < o for o in conj)]

    def monta(ordem):
        pals, erro = [], 0
        for s in ordem:
            ok = [p for p in pals if len(p | s) <= 15]
            igual = [p for p in ok if s <= p]
            if igual:
                continue
            if ok and (len(pals) >= 7 or max(len(p & s) for p in ok) >= min(3, len(s) - 1)):
                max(ok, key=lambda p: (len(p & s) * 3 - len(p | s))).update(s)
            elif len(pals) < 7:
                pals.append(set(s))
            elif ok:
                max(ok, key=lambda p: len(p & s)).update(s)
            else:
                erro += 1
        return pals, erro

    rnd = random.Random(7)
    melhor = monta(conj)
    for _ in range(400):
        if melhor[1] == 0:
            break
        o = conj[:]
        rnd.shuffle(o)
        o.sort(key=lambda s: -len(s) + rnd.random() * 4)
        t = monta(o)
        if t[1] < melhor[1]:
            melhor = t
    pals = [sorted(p) for p in melhor[0]]
    while len(pals) < 7:
        pals.append([])
    # a paleta 1 (cores 16 a 31) fica livre: e onde o texto do placar (BG3) tem as cores
    pals.insert(1, [])

    cache = {}

    def escolhe(s):
        if s not in cache:
            cache[s] = min(range(8), key=lambda k: (sum(min([_perto(c, d) for d in pals[k]] or [9999]) for c in s), k))
        return cache[s]

    tiles, dados, mapas, remap = {}, [], [], 0

    def novo(idx):
        for f, g in ((0, idx), (1, vh(idx)), (2, vv(idx)), (3, vv(vh(idx)))):
            if g in tiles:
                return tiles[g] | f << 14
        tiles[idx] = len(dados)
        dados.append(idx)
        return tiles[idx]

    def vh(i):
        return tuple(i[y * 8 + 7 - x] for y in range(8) for x in range(8))

    def vv(i):
        return tuple(i[(7 - y) * 8 + x] for y in range(8) for x in range(8))

    novo((0,) * 64)
    for b in bl:
        mapa = []
        for col in b:
            lin = []
            for t in col:
                s = frozenset(c for c in t if c is not None)
                m = troca.get(s, {})

                def real(c):
                    while c in m:
                        c = m[c]
                    return c
                s2 = frozenset(real(c) for c in s)
                k = escolhe(s2)
                tab = {}
                for c in s:
                    r = real(c)
                    if r in pals[k]:
                        tab[c] = pals[k].index(r) + 1
                    else:
                        remap += 1
                        tab[c] = min(range(len(pals[k])), key=lambda i: _perto(pals[k][i], r)) + 1
                w = novo(tuple(0 if c is None else tab[c] for c in t))
                lin.append(w | k << 10 if w & 1023 else w)
            mapa.append(lin)
        mapas.append(mapa)

    def tile4(i):
        o = bytearray()
        for pl in (0, 2):
            for y in range(8):
                for b in (pl, pl + 1):
                    o.append(sum((i[y * 8 + x] >> b & 1) << (7 - x) for x in range(8)))
        return bytes(o)

    til = b''.join(tile4(i) for i in dados)
    pal = b''.join(struct.pack('<16H', *([_q(cor0)] + p + [0] * (15 - len(p)))) for p in pals)
    # BG1 em colunas (o jogo envia uma por vez); BG2 = 64x32 pronto para a VRAM
    m1 = b''.join(struct.pack('<28H', *c) for c in mapas[0])
    m2 = b''
    for pag in (0, 32):
        for y in range(32):
            m2 += struct.pack('<32H', *(mapas[1][pag + x][y] if y < 28 else 0 for x in range(32)))
    print(f'{nome}: {len(dados)} tiles, cores por paleta {[len(p) for p in pals]}, '
          f'sem paleta {melhor[1]}, cores trocadas {remap}')
    if len(dados) > 832:      # depois disso comecam os tiles do texto do placar (0x5400)
        raise SystemExit(f'{nome}: passou de 832 tiles')
    return til, pal, m1, m2
