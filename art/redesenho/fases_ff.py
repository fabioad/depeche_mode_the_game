#!/usr/bin/env python3
"""fases_ff.py - cenarios das 24 fases montados com pecas do Final Fight
(sfx/ffight_gfx, ver tools/ffight_gfx.py), recoloridas e recombinadas.

Cada fase: pecas do BG1 (com ceu e janelas transparentes), um fundo em BG2 que
rola a 1/4 da velocidade, letreiros com os nomes do jogo, solo e palcos novos.
Tudo e reduzido a 3/4: a tela do arcade tem 384 pontos e a do SNES 256, e assim
portas e paredes ficam no tamanho certo para os nossos personagens.

  python3 art/redesenho/fases_ff.py [fases...]     # grava em game/gfx e previas em /tmp/opencode/st/novo
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
FF = os.path.join(RAIZ, 'sfx', 'ffight_gfx', 'fases')
GFX = os.path.join(RAIZ, 'game', 'gfx')
PREV = '/tmp/opencode/st/novo'
sys.path.insert(0, AQUI)
import snes_bg
from fases24 import PLAT, BUR, TIPO, TP_BU, TP_RUSH, TP_PL

FONTES = os.path.join(AQUI, 'fontes')
_letra = {}


def fonte(corpo):
    """a fonte do placar (Fira Sans Condensed Bold)"""
    if corpo not in _letra:
        _letra[corpo] = ImageFont.truetype(os.path.join(
            RAIZ, 'build_fiel', 'kit_fontes_controles', 'fontes', 'FiraSansCondensed-Bold.otf'), corpo)
    return _letra[corpo]


LARG, ALT, CHAO = 3072, 224, 144
PASTA = ['0_slum', '1_subway', '2_west_side', '3_industrial_area', '4_bay_area', '5_uptown',
         '6_bonus_carro', '7_bonus_vidros']
_cache = {}


# ------------------------------------------------------------------ pecas
def camada(f, b):
    if (f, b) not in _cache:
        _cache[f, b] = np.array(Image.open(f'{FF}/{PASTA[f]}/camada_{b}x{b}.png').convert('RGBA'))
    return _cache[f, b]


def reduz(a):
    """4 -> 3 pontos, media das cores visiveis; mantem o contorno escuro das pecas"""
    h, w = a.shape[0] // 4 * 4, a.shape[1] // 4 * 4
    a = a[:h, :w].astype(np.float32)
    al = (a[..., 3:] > 127).astype(np.float32)
    W = np.array([[3, 1, 0, 0], [0, 2, 2, 0], [0, 0, 1, 3]], np.float32) / 4

    def f(z):
        z = np.einsum('ij,njwc->niwc', W, z.reshape(h // 4, 4, w, -1)).reshape(h // 4 * 3, w, -1)
        return np.einsum('ij,hnjc->hnic', W, z.reshape(len(z), w // 4, 4, -1)).reshape(len(z), w // 4 * 3, -1)
    s = f(al); c = f(a[..., :3] * al) / np.maximum(s, 1e-3)
    return np.concatenate([c, (s >= .5) * 255.], 2)


def P(f, x0, x1, base=192, b=16, y0=0, alto=192):
    """peca: colunas x0..x1 da fase f; a linha `base` vira a linha do chao.
    Devolve 144 linhas (o que ficar acima do desenho e transparente)."""
    a = camada(f, b)[y0:y0 + 256, x0:x1]
    r = np.zeros((alto, x1 - x0, 4), np.uint8)
    ini = base - alto
    a = a[max(ini, 0):base]
    r[alto - len(a):] = a
    if ini < 0 and len(a):                      # parede que chega ao topo continua
        r[:alto - len(a)] = np.where((a[:1, :, 3:] > 0) & (a[1:2, :, 3:] > 0), a[:1], 0)
    return reduz(r)


def hsv(a, h=0, s=1, v=1):
    im = Image.fromarray(a[..., :3].clip(0, 255).astype(np.uint8)).convert('HSV')
    z = np.array(im).astype(np.float32)
    z[..., 0] = (z[..., 0] + h * 255 / 360) % 256
    z[..., 1] = (z[..., 1] * s).clip(0, 255); z[..., 2] = (z[..., 2] * v).clip(0, 255)
    o = a.copy(); o[..., :3] = np.array(Image.fromarray(z.astype(np.uint8), 'HSV').convert('RGB'))
    return o


def tinge(a, cores, k=1.0, gama=1.0):
    """troca as cores por uma rampa (escuro -> claro); k mistura com o original"""
    c = np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in cores.split()], np.float32)
    l = (a[..., :3] @ np.array([.3, .59, .11], np.float32) / 255).clip(0, 1) ** gama
    p = np.linspace(0, 1, len(c)); o = a.copy()
    for i in range(3):
        o[..., i] = np.interp(l, p, c[:, i]) * k + a[..., i] * (1 - k)
    return o


def cola(t, a, x, y=None):
    """a sobre t; y = None encosta no chao"""
    if y is None: y = CHAO - len(a)
    x = int(x); x0, x1 = max(x, 0), min(x + a.shape[1], t.shape[1]); y0, y1 = max(y, 0), min(y + len(a), len(t))
    if x1 <= x0 or y1 <= y0: return
    a = a[y0 - y:y1 - y, x0 - x:x1 - x]; m = a[..., 3] > 0
    t[y0:y1, x0:x1][m] = a[m]


def rgb(s): return [int(s[i:i + 2], 16) for i in (0, 2, 4)] + [255]


def ret(t, x, y, w, h, c): t[max(y, 0):y + h, max(x, 0):x + w] = rgb(c)


GRANDE, MEDIO, PEQUENO = 15, 12, 10


def larg_txt(s, k=PEQUENO): return round(fonte(k).getlength(s)) + 2


def txt(t, x, y, s, cor, k=PEQUENO, sombra=None):
    """texto com o topo das maiusculas na linha y; sombra = contorno de 1 ponto, como no placar"""
    cor = np.array(rgb(cor) if isinstance(cor, str) else cor, np.float32)
    im = Image.new('L', (larg_txt(s, k) + 6, k + 8), 0)
    f = fonte(k); alt = -f.getbbox('H', anchor='ls')[1]
    ImageDraw.Draw(im).text((2, 2 + alt), s, font=f, fill=255, anchor='ls')
    a = np.array(im); corpo = a >= 70
    z = t[y - 2:y - 2 + a.shape[0], x - 1:x - 1 + a.shape[1]]
    h, w = z.shape[:2]; a, corpo = a[:h, :w], corpo[:h, :w]
    if sombra is not None:
        z[ndi.binary_dilation(corpo, np.ones((3, 3))) & ~corpo] = rgb(sombra) if isinstance(sombra, str) else sombra
    meio = corpo & (a < 150)
    z[meio, :3] = z[meio, :3] * .4 + cor[:3] * .6; z[a >= 150] = cor
    z[corpo, 3] = snes_bg.LETRA                 # o conversor nao troca estes tiles por parecidos


def tom(c, lum):
    """a cor c clareada ou escurecida ate a luminosidade lum, sem mudar o matiz"""
    p = np.array([.3, .59, .11]); c = np.array(c[:3], np.float64).clip(4, 255); c = c * lum / (c @ p)
    for _ in range(4):
        e = c.clip(0, 255); c = e + (lum - e @ p)
    return list(c.clip(0, 255)) + [255]


def tam_letreiro(a, b=''):
    w = max(larg_txt(a, GRANDE), larg_txt(b)) + 12
    return (w + 7) // 8 * 8, 32 if b else 24


def letreiro(t, x, y, a, b='', neon=None, hastes=False, claro=1.0):
    """placa no tom da parede em que esta: fundo escuro, moldura media e letra clara do mesmo matiz.
    neon = cor que entra um pouco na moldura e na letra"""
    w, h = tam_letreiro(a, b)
    z = t[max(y - 12, 0):y + h + 12, max(x - 8, 0):x + w + 8]; z = z[z[..., 3] > 0]
    if len(z) < 400: z = t[:CHAO][t[:CHAO, :, 3] > 0]              # placa solta no ceu: tom da fase
    c = z[:, :3].mean(0)
    m = lambda cor, k: list(np.array(cor[:3]) * (1 - k) + np.array(rgb(neon)[:3]) * k) + [255] if neon else cor
    fundo, borda, letra = tom(c, 30), m(tom(c, 96 * claro), .3), m(tom(c, 188 * claro), .22)
    escuro = tom(c, 12)
    if hastes:
        for i in (8, w - 12): t[max(y - 8, 0):y, x + i:x + i + 2] = escuro
    t[y:y + h, x:x + w] = escuro; t[y + 1:y + h - 1, x + 1:x + w - 1] = borda; t[y + 2:y + h - 2, x + 2:x + w - 2] = fundo
    alt = -fonte(GRANDE).getbbox('H', anchor='ls')[1]
    yy = y + (5 if b else (h - alt) // 2)
    txt(t, x + (w - larg_txt(a, GRANDE)) // 2 + 1, yy, a, letra, GRANDE, escuro)
    if b: txt(t, x + (w - larg_txt(b)) // 2 + 1, y + 19, b, tom(letra, 156 * claro), PEQUENO)


# ------------------------------------------------------------------ aberturas
def pano(arq, x0, x1, y0, y1, ceu=None, rec=None, tol=30, livre=None):
    """abertura da fase: recorte das panoramicas do projeto (fontes/), que nao tem nada do
    original. y1 = linha do chao. ceu = (coluna, linha): as cores dessa coluna, do topo ate
    a linha, viram transparencia, para aparecer o fundo que rola atras; da coluna `livre`
    em diante saem tambem os pedacos de ceu fechados (entre fios, por exemplo)"""
    im = Image.open(os.path.join(FONTES, arq)).convert('RGB')
    W = im.width
    pedacos = [(x0, x1)] if x1 <= W else [(x0, W), (0, x1 - W)]
    k = CHAO / (y1 - y0)
    r = np.concatenate([np.array(im.crop((a, y0, b, y1))) for a, b in pedacos], 1)
    larg = round((x1 - x0) * k / 8) * 8
    a = np.array(Image.fromarray(r).resize((larg, CHAO), Image.LANCZOS)).astype(np.float32)
    al = np.ones(a.shape[:2], bool)
    if ceu:
        cx, cy = ceu
        c = np.unique(np.array(im.crop((cx, 0, cx + 8, cy)).resize((1, max(cy // 6, 1)), Image.BOX)).reshape(-1, 3) // 6 * 6 + 3, axis=0)
        m = np.stack([(np.abs(a - z).max(2) < tol) for z in c.astype(np.float32)]).any(0)
        lab, n = ndi.label(m); topo = np.unique(lab[0]); al = ~(np.isin(lab, topo[topo > 0]))
        if livre: al[:104, livre:] &= ~np.stack([(np.abs(a - z).max(2) < tol + 4) for z in c.astype(np.float32)]).any(0)[:104, livre:]
        lab, n = ndi.label(al)                                       # nuvens e estrelas soltas saem junto
        chao = np.unique(lab[-1]); al = np.isin(lab, chao[chao > 0])
        al = ndi.binary_opening(al, np.ones((2, 2))) | (al & (np.arange(CHAO) > CHAO - 3)[:, None])
    a = np.concatenate([a, al[..., None] * 255.], 2)
    return rec(a) if rec else a


# ------------------------------------------------------------- solo e palcos
# solos do original: fase, coluna, periodo e as faixas de linhas, de cima para baixo
SOLOS = dict(
    grade=(0, 352, 128, [(200, 236), (200, 236), (200, 216), (236, 256)]),
    calcada=(0, 2816, 64, [(200, 236), (200, 236), (200, 216), (236, 256)]),
    metro=(1, 512, 64, [(184, 256), (220, 256)]),
    trilho=(1, 3968, 64, [(172, 256), (232, 256)]),
    rua=(2, 384, 64, [(184, 256), (220, 256)]),
    taco=(2, 1088, 128, [(176, 256), (228, 256)]),
    pedra=(4, 3200, 64, [(196, 256), (208, 256)]),
    ladrilho=(4, 4352, 32, [(192, 256), (212, 256)]),
    tapete=(5, 5472, 64, [(188, 256), (216, 256)]),
    fabrica=(7, 192, 64, [(150, 226), (224, 256)]),
    metal=(3, 2592, 32, [(196, 256), (208, 256)]),
    estrada=(5, 2304, 64, [(204, 228), (204, 228), (204, 228), (204, 212), (228, 256)]),
    lona=(1, 4768, 64, [(180, 236), (184, 236)]),
    sala=(0, 1760, 64, [(196, 256), (208, 256)]))
# frentes de palco: fase, coluna, periodo, linhas, tamanho da camada
FRENTES = dict(
    tijolo=(2, 256, 64, 144, 188, 16), balcao=(2, 1360, 128, 126, 170, 16), painel=(5, 5376, 96, 128, 172, 16),
    balaustre=(5, 5024, 32, 184, 228, 16), armario=(3, 2064, 64, 146, 190, 16), trem=(1, 1088, 32, 138, 182, 32),
    alvenaria=(0, 3072, 64, 126, 170, 16), faixa=(7, 0, 32, 224, 256, 16), viga=(3, 896, 128, 0, 32, 16),
    banco=(5, 1600, 64, 140, 184, 16))
Y0 = {3: 2816}


def solo(nome, rec=None, alto=80):
    f, x0, w, fx = SOLOS[nome]
    y = Y0.get(f, 0); a = camada(f, 16)[y:y + 256, x0:x0 + w]
    r = np.concatenate([reduz(a[p:q]) for p, q in fx])
    r = r[:alto] if len(r) >= alto else np.concatenate([r, r[-(alto - len(r)):]])
    r[..., 3] = 255
    r = rec(r) if rec else r
    return np.tile(r, (1, LARG // r.shape[1] + 1, 1))[:, :LARG]


def tampo(nome, rec=None):
    return solo(nome, rec, 40)[:, :SOLOS[nome][2] // 4 * 3]


def frente(nome, rec=None):
    f, x0, w, p, q, b = FRENTES[nome]
    y = Y0.get(f, 512 if b == 32 else 0)
    r = reduz(camada(f, b)[y + p:y + q, x0:x0 + w])
    if len(r) < 32: r = np.concatenate([r, r])[:32]
    r[..., 3] = 255
    return rec(r) if rec else r


def palco(t, x0, x1, topo, frente, luz, sombra):
    """palco solido: tampo de y=112 a 151, frente ate 184, escada de 4 degraus de cada
    lado. E a mesma caixa da fisica (chao_em_xy: 32 px de altura, y 150..183)."""
    x0, x1 = x0 & ~7, (x1 + 7) & ~7
    ri = lambda x, y, w, h, tex: t.__setitem__((slice(y, y + h), slice(x, x + w)), np.tile(tex, (h // tex.shape[0] + 1, w // tex.shape[1] + 1, 1))[:h, :w])
    for s in range(4):                                   # degraus, do fundo da escada para o palco
        h = 8 * s + 6
        for x in (x0 - 32 + 8 * s, x1 + 24 - 8 * s):
            ri(x, 144 - h, 8, 40, topo[:, :8]); ret(t, x, 144 - h, 8, 1, luz)
            ri(x, 184 - h, 8, h, frente[-h:, :8]); ret(t, x, 184 - h, 8, 2, luz)
            fora, dentro = (x, x + 1) if x < x0 else (x + 7, x + 6)
            ret(t, fora, 144 - h, 1, 40, sombra); ret(t, dentro, 144 - h, 1, 40, luz)      # quina do degrau
            ret(t, fora, 184 - h, 1, h, sombra); ret(t, x, 183, 8, 1, sombra)
    w = x1 - x0
    ri(x0, 112, w, 40, topo)
    ri(x0, 152, w, 32, frente)
    ret(t, x0, 112, w, 1, sombra); ret(t, x0, 113, w, 1, luz)
    ret(t, x0, 151, w, 1, luz); ret(t, x0, 152, w, 2, luz); ret(t, x0, 154, w, 1, sombra)
    ret(t, x0, 182, w, 2, sombra)
    for x in (x0, x1 - 2): ret(t, x, 154, 2, 30, sombra)


def buraco(t, x0, x1, borda, terra, fundo='080810'):
    """solo quebrado: cai quem pisa em y < 162"""
    x0, x1 = x0 & ~7, (x1 + 7) & ~7
    rnd = np.random.default_rng(x0)
    cima = np.repeat(rnd.integers(0, 5, 40), 4)[:x1 - x0 + 12]; baixo = np.repeat(rnd.integers(0, 4, 60), 3)[:x1 - x0 + 12]
    for i, x in enumerate(range(x0 - 6, x1 + 6)):
        e = max(0, x0 + 2 - x, x - x1 + 3)
        y0, y1 = 145 + cima[i] // 2 + e, 165 - baixo[i] - e
        if y1 <= y0: continue
        ret(t, x, y0 - 2, 1, 2, borda); ret(t, x, y0, 1, y1 - y0, fundo)
        ret(t, x, y0, 1, min(4 + cima[i], y1 - y0), terra); ret(t, x, y1, 1, 2, borda)


class Fase:
    def __init__(s, n):
        s.n = n
        s.bg1 = np.zeros((ALT, LARG, 4), np.float32)
        s.bg2 = np.zeros((ALT, 512, 4), np.float32)
        s.x = 0

    def poe(s, *pecas, abre=None, volta=None):
        """encosta as pecas da esquerda para a direita, repetindo ate encher a fase.
        abre = abertura (peca 'a'); volta = repete a abertura a cada tantas voltas"""
        s.pos, n = [], 0
        while s.x < LARG:
            if abre is not None and (n == 0 or (volta and n % volta == 0)):
                cola(s.bg1, abre, s.x); s.pos.append((s.x, 'a')); s.x += abre.shape[1]
            n += 1
            for i, a in enumerate(pecas):
                if s.x >= LARG: break
                cola(s.bg1, a, s.x); s.pos.append((s.x, i)); s.x += a.shape[1]
        return s

    def nome(s, i, dx, y, *a, vez=None, **k):
        """letreiro centrado na coluna dx da peca i, em todas as copias (ou so na copia `vez`)"""
        w = tam_letreiro(*a)[0]
        for n, x in enumerate([x for x, j in s.pos if j == i]):
            if (vez is None or n in (vez if isinstance(vez, tuple) else (vez,))) and x + dx + w // 2 < LARG:
                letreiro(s.bg1, max((x + dx - w // 2 + 4) & ~7, 0), y, *a, **k)
        return s

    def lua(s, x, y, r, claro, escuro):
        yy, xx = np.mgrid[-r:r, -r:r] + .5
        d = xx * xx + yy * yy < r * r
        cr = np.zeros_like(d)
        for a, b, c in ((-.4, -.3, .22), (.25, .1, .3), (-.2, .5, .18), (.45, -.45, .15)):
            cr |= (xx / r - a) ** 2 + (yy / r - b) ** 2 < c * c
        z = s.bg2[y:y + 2 * r, x:x + 2 * r]; z[d] = rgb(claro); z[d & (cr | (xx * xx * .8 + (yy - r * .25) ** 2 * .8 > r * r))] = rgb(escuro)
        return s

    def fundo(s, cores, f=None, x0=0, x1=768, y0=0, y1=192, pe=144, rec=None, b=32, alt=144, espelha=False, base=None):
        """BG2: ceu em faixas e, por cima, um recorte do original (largura -> 512)"""
        s.bg2[:] = ceu(cores, alt)
        if f is None: return s
        a = camada(f, b)[y0:y1, x0:x1].astype(np.float32); al = (a[..., 3] > 127) * 1.
        if espelha: a = np.concatenate([a, a[:, ::-1]], 1); al = np.concatenate([al, al[:, ::-1]], 1); x1 = x0 + a.shape[1]
        h = round((y1 - y0) * 512 / (x1 - x0))
        z = lambda c: np.array(Image.fromarray(c.astype(np.float32)).resize((512, h), Image.BOX))
        k = z(al); r = np.stack([z(a[..., i] * al) / np.maximum(k, .01) for i in range(3)] + [(k >= .5) * 255.], 2)
        cola(s.bg2, rec(r) if rec else r, 0, pe - h)
        if base: s.bg2[pe:] = rgb(base)
        return s

    def fecha(s, piso, topo=None, frente=None, borda='c0c0c0', terra='503828'):
        """solo e palcos. O palco usa a textura pedida nas cores do proprio solo: tampo um
        pouco mais claro, frente mais escura e quinas suaves"""
        s.bg1[CHAO:] = piso
        if TIPO[s.n - 1] not in (TP_BU, TP_RUSH):
            z = piso[..., :3].reshape(-1, 3); l = z @ np.array([.3, .59, .11]); o = z[l.argsort()]
            c = [o[int(q * (len(o) - 1))] for q in (.02, .25, .5, .75, .98)]
            m = l.mean(); claro = np.interp(m, (30, 90, 130, 220), (1.35, 1.15, .9, .82))
            rampa = lambda k, a=0: ' '.join('%02x%02x%02x' % tuple(int(v) for v in (np.array(x) * k + a).clip(0, 255)) for x in c)
            esc = lambda t: (lambda g: np.concatenate([(t[..., :3] - g.min()) * 255 / max(np.ptp(g), 1), t[..., 3:]], 2).clip(0, 255))(t[..., :3] @ np.array([.3, .59, .11], np.float32))
            topo = tinge(esc(topo), rampa(claro, 3), .92); frente = tinge(esc(frente), rampa(.62), .85)
            hexa = lambda v: '%02x%02x%02x' % tuple(int(x) for x in v[:3])
            med = z.mean(0); luz = hexa(tom(med, min(m * claro + 34, 215))); sombra = hexa(tom(med, min(m * .28, 40)))
            a, b, d, e = PLAT[s.n - 1]
            palco(s.bg1, a, b, topo, frente, luz, sombra); palco(s.bg1, d, e, topo, frente, luz, sombra)
            if TIPO[s.n - 1] != TP_PL: buraco(s.bg1, *BUR[s.n - 1], borda, terra)
        s.bg2[..., 3] = 255

    def grava(s):
        os.makedirs(PREV, exist_ok=True)
        s.bg1[..., :3] = s.bg1[..., :3].clip(0, 255); s.bg2[..., :3] = s.bg2[..., :3].clip(0, 255)
        snes_bg.grava(f'{GFX}/fase{s.n:02d}', s.bg1.astype(np.uint8), s.bg2.astype(np.uint8), vertical=s.n == 13)


def ceu(cores, linhas=ALT):
    """faixas de ceu (degraus de 8 linhas, sem gastar tiles)"""
    c = [rgb(x) for x in cores.split()]
    r = np.zeros((ALT, 512, 4), np.float32)
    for y in range(ALT): r[y] = c[min(y * len(c) // linhas, len(c) - 1)]
    return r


# ------------------------------------------------------------------- fases
import fases_ff_dados as D        # noqa: E402  (as 24 receitas)


if __name__ == '__main__':
    for n in [int(a) for a in sys.argv[1:]] or range(1, 25):
        print('fase', n)
        D.RECEITA[n]()
