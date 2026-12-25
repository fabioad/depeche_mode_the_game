#!/usr/bin/env python3
"""final.py - desenhos da homenagem ao Fletch, no fim da fase 24 (ROTEIRO, secao 12)

- luta_palmas.bin: palmas acima da cabeca, dois quadros por integrante (maos juntas e abertas)
- luta_eras.bin + pal_eras.bin: o Fletch em seis epocas, as palmas, o andar e o aceno da ultima
- fase25.*: o telhado ao amanhecer e o pequeno palco (--cenario; precisa de sfx/ffight_gfx)

Tudo sai dos quadros prontos em game/gfx (montar.py): rode depois dele.
Uso: python3 art/redesenho/final.py [--sprites] [--cenario]
"""
import os
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.normpath(os.path.join(AQUI, '..', '..', 'game', 'gfx'))
sys.path.insert(0, AQUI)
from montar import BASE_JOG, blocos                                           # noqa: E402

PREV = '/tmp/opencode/t'


def quadros(nome):
    """le um luta_*.bin: lista de quadros 64x32 com o indice das cores"""
    b = np.frombuffer(open(f'{GFX}/luta_{nome}.bin', 'rb').read(), np.uint8).reshape(-1, 32)
    sai = []
    for q in range(len(b) // 32):
        g = np.zeros((64, 32), np.uint8)
        for bl in (0, 1):
            k = q * 2 + bl
            for ty in range(4):
                for tx in range(4):
                    d = b[(k // 4) * 64 + ty * 16 + (k % 4) * 4 + tx]
                    bits = np.unpackbits(d.reshape(16, 2), axis=1).reshape(16, 2, 8)
                    g[bl * 32 + ty * 8:bl * 32 + ty * 8 + 8, tx * 8:tx * 8 + 8] = (
                        bits[:8, 0] | bits[:8, 1] << 1 | bits[8:, 0] << 2 | bits[8:, 1] << 3)
        sai.append(g)
    return sai


def salva(nome, lista):
    bl = []
    for g in lista:
        bl += [(g, 0, 0), (g, 0, 32)]
    with open(f'{GFX}/luta_{nome}.bin', 'wb') as f:
        f.write(blocos(bl))


def contorna(g):
    m = g > 0
    g[ndi.binary_dilation(m, np.ones((3, 3), bool)) & ~m] = 1
    return g


# ------------------------------------------------------------------ palmas
def encolhe(g, n):
    """tira n linhas das pernas e desce o resto: abre espaco para as maos acima da cabeca"""
    fora = np.linspace(40, 57, n).astype(int)
    r = np.delete(g, fora, 0)
    return np.concatenate([np.zeros((n, 32), np.uint8), r])


def bracos(cx, topo, ombro_y, manga, mao, juntas):
    """bracos erguidos: do ombro ao cotovelo, do cotovelo a mao. manga = (luz, meio, sombra)"""
    g = np.zeros((64, 32), np.uint8)
    for lado in (-1, 1):
        ombro = (cx + lado * 5.5, ombro_y)
        cot = (cx + lado * (9.5 if juntas else 10.5), topo + 9)
        m = (cx + lado * (1.5 if juntas else 7.5), topo + 1)
        for (ax, ay), (bx, by), larg in ((ombro, cot, 4), (cot, m, 3)):
            for i in np.linspace(0, 1, 60):
                x, y = ax + (bx - ax) * i, ay + (by - ay) * i
                for d in range(larg):
                    xx = int(np.floor(x - larg / 2 + d + .5))
                    c = manga[0] if d == 0 else manga[2] if d == larg - 1 else manga[1]
                    if 1 <= xx <= 30: g[int(round(y)), xx] = c
        x0 = int(round(m[0])) - (1 if lado < 0 else 0)
        for y in range(topo - 2, topo + 2):                          # a mao
            for x in range(x0 - 1, x0 + 2):
                if (y, x) in ((topo - 2, x0 - 1), ) and lado < 0: continue
                if (y, x) in ((topo - 2, x0 + 1), ) and lado > 0: continue
                if 1 <= x <= 30: g[y, x] = mao[0] if x <= x0 else mao[1]
    return g


def limpa(g, linhas, c0, c1):
    """apaga os bracos do quadro: fica so o que esta entre as colunas c0 e c1"""
    g = g.copy()
    a, b = linhas
    g[a:b, :c0] = 0; g[a:b, c1 + 1:] = 0
    return g


def ergue(corpo, cabeca, cx, topo_cab, ombro_y, manga, mao=(5, 4)):
    """dois quadros: maos juntas e maos abertas"""
    sai = []
    corpo = encolhe(corpo, 5); cabeca = np.concatenate([np.zeros((5, 32), np.uint8), cabeca[:-5]])
    for juntas in (True, False):
        g = corpo.copy()
        for camada in (contorna(bracos(cx, topo_cab, ombro_y + 5, manga, mao, juntas)), cabeca):
            m = camada > 0
            g[m] = camada[m]
        sai.append(g)
    return sai


def cabeca(q, l0, l1, c0, c1, dx=0, dy=0):
    r = np.zeros((64, 32), np.uint8)
    r[l0 + dy:l1 + dy, c0 + dx:c1 + dx] = q[l0:l1, c0:c1]
    return r


def veste(g, linhas, troca):
    z = g[linhas[0]:linhas[1]]
    dentro = ndi.binary_erosion(z > 0, np.ones((3, 3), bool), border_value=1)
    n = z.copy()
    for a, b in troca.items(): n[(z == a) & dentro] = b
    g = g.copy(); g[linhas[0]:linhas[1]] = n
    return g


def todas_palmas():
    d, m, f, a, v = (quadros(n) for n in ('dave', 'martin', 'fletch', 'alan', 'vince'))
    tronco = limpa(f[13], (0, 36), 10, 23); tronco[:20] = 0
    r = {}
    dt = limpa(d[7], (0, 34), 9, 24); dt[:16] = 0
    r['dave'] = ergue(dt, cabeca(d[7], 0, 18, 9, 21), 15, 3, 22, (9, 12, 1))
    mt = limpa(m[13], (0, 27), 9, 24); mt[:20] = 0
    vt = limpa(v[13], (0, 33), 9, 21); vt[:18] = 0
    r['martin'] = ergue(mt, cabeca(m[2], 0, 18, 9, 24, 0, 1), 16, 3, 24, (5, 4, 13))
    r['fletch'] = ergue(tronco, cabeca(f[2], 0, 19, 10, 23, 1), 17, 3, 22, (9, 12, 1))
    t = veste(veste(tronco, (20, 36), {1: 14, 12: 11, 9: 11}), (36, 62), {8: 12, 9: 12, 14: 12, 11: 12})
    r['alan'] = ergue(t, cabeca(a[2], 0, 19, 10, 23, 1), 17, 3, 22, (11, 11, 14))
    r['vince'] = ergue(vt, cabeca(v[13], 0, 18, 11, 23), 15, 3, 21, (2, 5, 4))
    return r


def previa(arq, lista, pal, zoom=5):
    o = np.full((64, 34 * len(lista), 3), (60, 70, 90), np.uint8)
    p = np.array(pal, np.uint8)
    for i, g in enumerate(lista):
        z = o[:, i * 34 + 1:i * 34 + 33]; z[g > 0] = p[g[g > 0]]
    os.makedirs(PREV, exist_ok=True)
    Image.fromarray(o).resize((o.shape[1] * zoom, 64 * zoom), 0).save(f'{PREV}/{arq}')


# ------------------------------------------------------------------ o Fletch de cada epoca
# cores da folha das epocas: nada a ver com a paleta da luta
CORES = [(0, 0, 0), (16, 16, 24), (248, 248, 248), (196, 104, 56), (230, 180, 131), (255, 213, 172),
         (112, 62, 34), (156, 88, 46), (57, 74, 115), (34, 46, 74), (224, 148, 84), (98, 98, 110),
         (28, 28, 46), (189, 131, 90), (64, 64, 76), (196, 196, 208)]
RUIVO = {3: 3, 10: 10, 6: 6, 7: 7}
GRISALHO = {3: 15, 10: 2, 6: 14, 7: 11}


def epoca(g, cabelo, roupa, calca, oculos, pescoco=None, gola=36):
    """recolore o quadro: cabelo, roupa (da gola a cintura), calca; oculos = 0, 'claro' ou 'escuro'"""
    r = g.copy(); m = g > 0
    dentro = ndi.binary_erosion(m, np.ones((3, 3), bool))
    cab = np.zeros_like(m); cab[:19] = True
    for a, b in cabelo.items():
        z = (g == a) & cab
        if a in (6, 7): z[12:] = False                      # dali para baixo e sombra do rosto
        r[z] = b
    corpo = np.zeros_like(m); corpo[18:gola] = True
    for a, b in roupa.items(): r[(g == a) & corpo & dentro] = b
    perna = np.zeros_like(m); perna[gola:] = True
    for a, b in calca.items(): r[(g == a) & perna] = b
    if oculos:
        ys, xs = np.nonzero(cab & np.isin(g, (4, 5)))
        r[11, 13:21] = np.where(m[11, 13:21], 1, r[11, 13:21])
        lente = 1 if oculos == 'escuro' else 15
        for y in (12, 13):
            r[y, 16:18] = lente; r[y, 19:21] = lente; r[y, 18] = 1
        if oculos == 'escuro': r[12, 16] = 14; r[12, 19] = 14
        r[14, 16:18] = 1 if oculos == 'claro' else r[14, 16:18]
    return r


def eras():
    f = quadros('fletch')
    idle = f[2].copy()                                             # tronco de quem anda, pernas paradas
    pernas = f[0].copy(); pernas[:37] = 0; maos = idle.copy(); maos[37:] = 0
    tira = idle[37:42].copy(); tira[:, 9:21] = 0
    idle = pernas; m = maos > 0; idle[m] = maos[m]
    z = idle[37:42]; z[tira > 0] = tira[tira > 0]
    camisa = {12: 15, 9: 2, 1: 11}
    couro = {12: 12, 9: 11, 1: 1}
    cinza = {12: 11, 9: 15, 1: 14}
    preto = {12: 12, 9: 9}
    azul = {12: 9, 9: 8, 1: 12}
    terno = {12: 12, 9: 14, 1: 1}
    social = {8: 12, 9: 12, 14: 12, 11: 14}
    r = [epoca(idle, RUIVO, camisa, {}, 0),                        # 1981, Basildon
         epoca(idle, RUIVO, couro, {8: 12, 9: 12}, 0),             # 1986, jaqueta de couro
         epoca(idle, RUIVO, camisa, {8: 12, 9: 12}, 'escuro'),     # 1988, o estadio
         epoca(idle, RUIVO, preto, {8: 12, 9: 12}, 'claro'),       # 1990, Violator
         epoca(idle, RUIVO, azul, {}, 'claro'),                    # 1997, Ultra
         epoca(idle, GRISALHO, terno, social, 'escuro')]           # 2017, Spirit
    # as poses da ultima epoca
    p = todas_palmas()['fletch']
    def velho(g, desce=0):
        g = np.roll(g, -desce, 0)
        g = epoca(g, GRISALHO, terno, social, 'escuro')
        return np.roll(g, desce, 0)
    ult = [velho(x, 5) for x in p]
    anda = [velho(f[k]) for k in (1, 2, 3)]
    # aceno: um braco erguido, balancando
    aceno = []
    for mx, my in ((25, 9), (28, 11)):
        g = velho(idle); g[20:37, 22:] = 0; g[37:42, 23:] = 0
        b = np.zeros((64, 32), np.uint8)
        for (ax, ay), (bx, by), larg in (((20, 23), (26, 22), 4), ((26, 21), (mx, my + 3), 3)):
            for i in np.linspace(0, 1, 60):
                x, y = ax + (bx - ax) * i, ay + (by - ay) * i
                for d in range(larg):
                    if larg == 4: b[int(y - 2 + d), int(x)] = (14, 12, 12, 1)[d]
                    else: b[int(round(y)), int(x - 1 + d)] = (14, 12, 1)[d]
        b[my - 2:my + 2, mx - 1:mx + 2] = 5; b[my - 2:my + 2, mx + 1] = 4
        b = contorna(b); m = b > 0; g[m] = b[m]
        aceno.append(g)
    return r + ult + anda + aceno


# ------------------------------------------------------------------ o telhado ao amanhecer
LUGAR = 256                    # camera parada no palco
# paleta 7, desenhada a mao: predios vizinhos, janelas que se acendem e os instrumentos
P7 = ['000000', '181420', '4a3850', '6c5060', 'b07c68', '342a40', '342a40', '342a40', '342a40', '342a40', '342a40',
      '342a40', 'a83028', '504858', '302838', 'd8c0b0']
CONTORNO, ESCURO, MEDIO, CLARO, JANELA, VERMELHO, TECLA, LUZ, METAL = 1, 2, 3, 4, 5, 12, 13, 14, 15
PASSOS = 8                     # paletas da noite (0) ao amanhecer (7)


def palco_e_predios():
    """192x120 pontos a partir de x = 320, y = 32, ja em cores da paleta 7"""
    X0, Y0 = 320, 32
    g = np.zeros((120, 192), np.uint8)
    r = lambda x, y, w, h, c: g.__setitem__((slice(max(y - Y0, 0), y + h - Y0), slice(max(x - X0, 0), x + w - X0)), c)
    rnd = np.random.RandomState(5)

    def predio(x, y, w, passo_x=8, passo_y=10):
        r(x, y, w, 144 - y, ESCURO); r(x, y, w, 2, CLARO); r(x, y + 2, w, 1, CONTORNO)
        r(x, y, 1, 144 - y, MEDIO); r(x + w - 1, y, 1, 144 - y, CONTORNO)
        r(x, y - 4, w, 4, MEDIO); r(x, y - 4, w, 1, CLARO)                   # mureta do telhado
        for yy in range(y + 7, 136, passo_y):
            for xx in range(x + 5, x + w - 5, passo_x):
                r(xx - 1, yy - 1, 5, 7, CONTORNO); r(xx, yy, 3, 5, JANELA + rnd.randint(7)); r(xx - 1, yy + 6, 5, 1, MEDIO)
    predio(384, 98, 56)
    predio(320, 80, 68)
    predio(436, 68, 76)
    r(344, 66, 14, 10, MEDIO); r(344, 66, 14, 1, CLARO); r(346, 76, 2, 2, CONTORNO); r(354, 76, 2, 2, CONTORNO)  # caixa d'agua
    r(484, 40, 1, 24, MEDIO); r(480, 44, 9, 1, MEDIO); r(482, 48, 5, 1, MEDIO)                                   # antena
    # o fundo do tablado
    r(328, 144, 176, 8, MEDIO); r(328, 144, 176, 1, CLARO); r(328, 151, 176, 1, CONTORNO)
    # pedestal do Dave
    r(369, 98, 2, 52, METAL); r(368, 98, 1, 52, CONTORNO); r(371, 98, 1, 52, CONTORNO)
    r(364, 148, 12, 3, CONTORNO); r(365, 148, 10, 1, METAL)
    r(366, 90, 7, 9, CONTORNO); r(367, 91, 5, 6, METAL); r(368, 92, 2, 3, CLARO)
    # teclado do Fletch, apagado, com os oculos escuros em cima
    x = 392
    for i in range(24):                                                        # pes em X
        for a in (x + 7 + i, x + 31 - i): r(a, 127 + i, 2, 1, METAL); r(a + 2, 127 + i, 1, 1, CONTORNO)
    # o corpo do teclado enche 5x2 ladrilhos (392-431, 112-127): eles ficam na frente do Fletch
    r(x, 112, 40, 16, CONTORNO); r(x + 1, 113, 38, 14, ESCURO); r(x + 1, 113, 38, 1, METAL)
    r(x + 3, 115, 11, 3, LUZ); r(x + 17, 115, 2, 2, LUZ); r(x + 21, 115, 2, 2, LUZ); r(x + 25, 115, 2, 2, LUZ)
    r(x + 1, 120, 38, 7, TECLA)
    for i in range(3, 38, 3): r(x + i, 120, 1, 7, CONTORNO)
    for i in range(3, 37, 3):
        if i // 3 % 7 not in (3, 0): r(x + i, 120, 1, 4, CONTORNO); r(x + i - 1, 120, 2, 3, CONTORNO)
    r(x + 26, 108, 5, 4, CONTORNO); r(x + 32, 108, 5, 4, CONTORNO); r(x + 31, 109, 1, 1, CONTORNO); r(x + 27, 109, 1, 1, METAL); r(x + 33, 109, 1, 1, METAL)
    # amplificador e a guitarra do Martin encostada nele
    r(472, 108, 32, 43, CONTORNO); r(473, 109, 30, 41, ESCURO); r(473, 109, 30, 1, METAL); r(474, 111, 28, 6, MEDIO)
    for i in range(476, 500, 4): r(i, 113, 2, 2, METAL)
    r(475, 119, 26, 29, CONTORNO)
    for yy in range(120, 147, 2):
        for xx in range(476 + yy // 2 % 2, 500, 2): r(xx, yy, 1, 1, MEDIO)
    for i in range(34):                                                        # braco da guitarra
        r(466 + i // 5, 132 - i, 2, 1, CLARO); r(465 + i // 5, 132 - i, 1, 1, CONTORNO); r(468 + i // 5, 132 - i, 1, 1, CONTORNO)
    r(471, 94, 6, 6, CONTORNO); r(472, 95, 4, 4, VERMELHO)
    yy, xx = np.mgrid[0:120, 0:192]; yy = yy + Y0; xx = xx + X0
    corpo = lambda k: (((xx - 464) / (8 + k)) ** 2 + ((yy - 142) / (8 + k)) ** 2 < 1) | (((xx - 466) / (6 + k)) ** 2 + ((yy - 131) / (5 + k)) ** 2 < 1)
    g[corpo(1)] = CONTORNO; g[corpo(0)] = VERMELHO; r(463, 130, 5, 14, METAL); r(464, 133, 3, 2, CONTORNO); r(464, 138, 3, 2, CONTORNO)
    return g


def cenario():
    """BG1 de 512 pontos: o fim do telhado da fase 24 e o tablado; BG2: o ceu com o sol nascendo"""
    import fases_ff as F
    import fases_ff_dados as D
    import snes_bg
    F.LARG = 512
    quente = D.T('140e1c 3c2c48 8c5c68 d89878 f8d8a8', .9)
    s = F.Fase(25)
    a = D.pn(24, quente)
    F.cola(s.bg1, a, 0)
    # a casinha da escada, que separa os dois ceus
    R = lambda x, y, w, h, c: F.ret(s.bg1, x, y, w, h, c)
    R(272, 32, 48, 112, '7c5060')
    for y in range(36, 144, 8):
        R(272, y + 7, 48, 1, '5c3c50')
        for x in range(272 + (y // 8 % 2) * 6, 320, 12): R(x, y, 1, 7, '5c3c50')
    R(272, 32, 2, 112, 'c08878'); R(318, 32, 2, 112, '3c2c48')
    R(268, 24, 56, 8, '906068'); R(268, 24, 56, 2, 'e0a888'); R(268, 31, 56, 1, '140e1c'); R(272, 32, 48, 3, '3c2c48')
    R(284, 82, 25, 62, '140e1c'); R(286, 84, 21, 60, '4c3450'); R(288, 86, 17, 24, '5c3c50'); R(288, 114, 17, 26, '5c3c50')
    R(302, 112, 2, 3, 'f8d8a8'); R(286, 84, 1, 60, '906068')
    R(290, 62, 14, 8, '140e1c'); R(292, 64, 10, 4, 'f8d8a8')                   # luz sobre a porta
    piso = D.T('241828 58404c 886068 c89480 f0c8a0', .95)(D.xadrez(None))[:, :512]
    s.bg1[F.CHAO:] = piso
    grade = D.pc('gradil', quente)                                             # o parapeito continua atras do tablado
    F.cola(s.bg1, grade, 320 - 4)
    # o tablado: tabuas claras, com a beirada
    t = F.solo('taco', D.T('24141c 5c3830 945c40 c88c58 e8b880'))[:, :512]
    s.bg1[152:192, 328:504] = t[8:48, 328:504]
    for y, h, c in ((192, 1, 'f0c890'), (193, 6, '5c3830'), (199, 1, '1c1018')): F.ret(s.bg1, 328, y, 176, h, c)
    F.ret(s.bg1, 327, 152, 1, 48, '1c1018'); F.ret(s.bg1, 504, 152, 1, 48, '1c1018')
    # ceu, sol e a cidade ao longe
    s.fundo('483860 684870 905878 b86c78 d88474 f0a070 f8bc78 f8d890', **D.CIDADE, rec=D.T('3c2c4c 6c4c64 a07078 d09c88'))
    cid = s.bg2.copy()
    s.bg2[:] = F.ceu('483860 684870 905878 b86c78 d88474 f0a070 f8bc78 f8d890', 144)
    ceu = s.bg2.copy()
    yy, xx = np.mgrid[0:224, 0:512] + .5
    d = np.hypot(xx - 218, yy - 82)
    s.bg2[d < 34] = F.rgb('f8c880'); s.bg2[d < 26] = F.rgb('f8e8b8')
    m = np.abs(cid - ceu).max(2) > 1
    topo = cid[np.nonzero(m.any(1))[0][0] + 2]                                 # o ceu do proprio recorte sai
    u, n = np.unique(topo[:, :3].round().astype(int), axis=0, return_counts=True)
    m &= np.abs(cid[..., :3] - u[n.argmax()]).max(2) > 6
    m = ndi.binary_opening(m, np.ones((2, 2)))
    s.bg2[m] = cid[m]; s.bg2[144:] = F.rgb('3c2c4c')
    s.bg2[..., 3] = 255
    for z in (s.bg1, s.bg2): z[..., :3] = z[..., :3].clip(0, 255)
    b1, b2 = s.bg1.astype(np.uint8), s.bg2.astype(np.uint8)
    esp = palco_e_predios()
    # ladrilhos da parte especial
    T = esp.reshape(15, 8, 24, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    unicos, inv = np.unique(T, axis=0, return_inverse=True); inv = inv.ravel()
    usa = T.any(1)
    b1v = b1.copy()
    for i in np.nonzero(usa)[0]:                                               # o que ela cobre inteiro sai do BG1
        y, x = 32 + i // 24 * 8, 320 + i % 24 * 8
        b1v[y:y + 8, x:x + 8] = 0
    # o ceu tem uma paleta so dele; o BG1 usa as outras
    nada = np.zeros((8, 512, 4), np.uint8)
    picb, palb, m2, _ = snes_bg.converte(b2, nada, teto=170, slots=[2])
    pic, pal, m1, _ = snes_bg.converte(b1v, nada, teto=833 - len(unicos) - len(picb) // 32, slots=[0, 3, 4, 5, 6])
    m2 = np.where(m2 & 1023, m2 + len(pic) // 32 - 1, 0).astype(np.uint16)
    pic += picb[32:]; pal = pal[:64] + palb[64:96] + pal[96:]
    n = len(pic) // 32
    u = unicos.reshape(-1, 8, 8); p2 = np.zeros((len(u), 32), np.uint8)
    for b, o in ((0, 0), (1, 1), (2, 16), (3, 17)): p2[:, o:o + 16:2] = np.packbits((u >> b) & 1, axis=2)[:, :, 0]
    m1 = m1.copy()
    for i in np.nonzero(usa)[0]:
        y, x = 4 + i // 24, 40 + i % 24
        frente = 0x2000 if 392 <= x * 8 < 432 and 112 <= y * 8 < 128 else 0    # o teclado, na frente do Fletch
        # e as muretas dos telhados ficam na frente da plateia
        if (x * 8 < 384 and 72 <= y * 8 < 88) or (x * 8 >= 436 and 64 <= y * 8 < 80): frente = 0x2000
        m1[y, x] = (n + inv[i]) | 7 << 10 | frente
    pic += p2.tobytes()
    assert len(pic) <= 832 * 32
    c = np.frombuffer(pal, '<u2').reshape(8, 16).copy()
    c[7] = [int(h[:2], 16) >> 3 | (int(h[2:4], 16) >> 3) << 5 | (int(h[4:], 16) >> 3) << 10 for h in P7]
    R = np.stack([c & 31, c >> 5 & 31, c >> 10 & 31], 2).astype(np.float32)
    cinza = (R @ np.array([.3, .59, .11], np.float32))[..., None] * np.array([.72, .74, .84], np.float32)
    passos = []
    for k in range(PASSOS):
        z = np.rint(cinza + (R - cinza) * k / (PASSOS - 1)).clip(0, 31).astype(np.uint16)
        passos.append(z[..., 0] | z[..., 1] << 5 | z[..., 2] << 10)
    far = np.zeros((32, 64), np.uint16); far[32 - len(m2):] = m2
    base = f'{GFX}/fase25'
    open(base + '.pic', 'wb').write(pic)
    open(base + '.pal', 'wb').write(np.stack(passos).astype('<u2').tobytes())
    open(base + '.map', 'wb').write(m1.T.astype('<u2').tobytes())
    open(base + '.far', 'wb').write(np.concatenate([far[:, :32], far[:, 32:]]).astype('<u2').tobytes())
    print('fase25', len(pic) // 32, 'tiles;', len(unicos), 'especiais')
    # previa: noite e amanhecer
    tl = np.frombuffer(pic, np.uint8).reshape(-1, 32)
    bits = np.unpackbits(tl.reshape(-1, 2, 8, 2), axis=3).reshape(-1, 2, 8, 2, 8)
    ind = bits[:, 0, :, 0] | bits[:, 0, :, 1] << 1 | bits[:, 1, :, 0] << 2 | bits[:, 1, :, 1] << 3

    def pinta(m, pl, fundo=None):
        h, w = m.shape; o = np.zeros((h * 8, w * 8, 3), np.uint8) if fundo is None else fundo.copy()
        for y in range(h):
            for x in range(w):
                e = int(m[y, x]); t = ind[e & 1023]
                if e & 0x4000: t = t[:, ::-1]
                if e & 0x8000: t = t[::-1]
                v = pl[e >> 10 & 7][t]; k = t > 0; z = o[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
                z[k] = np.stack([v & 31, v >> 5 & 31, v >> 10 & 31], 2)[k] * 8
        return o
    q = []
    for k, cam in ((0, 0), (3, 128), (7, LUGAR)):
        pl = passos[k].copy()
        if k == 7: pl[7][5:12] = 0x2BBF
        f = pinta(m2[:, cam // 32:cam // 32 + 32], pl)
        q.append(pinta(m1[:, cam // 8:cam // 8 + 32], pl, f))
    Image.fromarray(np.concatenate(q, 1)).resize((768 * 2, 448), 0).save(f'{PREV}/fase25.png')


def povo():
    """silhuetas da plateia nos telhados: dois grupos de 32x32, com os bracos baixos e no alto"""
    sai = []
    for grupo, xs in enumerate(((4, 12, 21, 28), (3, 11, 18, 27))):
        for alto in (0, 1):
            g = np.zeros((32, 32), np.uint8)
            for i, x in enumerate(xs):
                h = 11 + (i * 5 + grupo * 3) % 4                    # altura da cabeca
                cor = 12 if (i + grupo) % 2 else 14
                P = lambda y, a, b, c=cor: g.__setitem__((slice(y, y + 1), slice(max(x + a, 0), max(x + b, 0))), c)
                for k, (a, b) in enumerate(((-1, 1), (-2, 2), (-2, 2), (-2, 2), (-1, 1), (-2, 2), (-3, 3))): P(h + k, a, b)
                g[h + 7:, max(x - 4, 0):x + 4] = cor                 # ombros
                if alto:                                             # bracos em arco, maos juntas no alto
                    for k, d in enumerate((4, 4, 5, 5, 5, 4, 4, 3, 2, 1)):
                        P(h + 7 - k, -d - 1, -d + 1); P(h + 7 - k, d - 1, d + 1)
                    P(h - 4, -1, 1, 4); P(h - 3, -1, 1, 4)
                g[h, max(x - 1, 0)] = 11                             # um fio de luz no cabelo
            sai.append(g)
    return sai


def main_sprites():
    from montar import pal_bin
    p = todas_palmas()
    lista = [g for n in ('dave', 'martin', 'fletch', 'alan', 'vince') for g in p[n]]
    salva('palmas', lista + [np.zeros((64, 32), np.uint8)] * 6)
    previa('palmas.png', lista, BASE_JOG)
    e = eras()
    salva('eras', e + [np.zeros((64, 32), np.uint8)] * (16 - len(e)))
    open(f'{GFX}/pal_eras.bin', 'wb').write(pal_bin(CORES))
    previa('eras.png', e, CORES)
    pv = povo()
    open(f'{GFX}/povo_til.bin', 'wb').write(blocos([(g, 0, 0) for g in pv]))
    previa('povo.png', [np.concatenate([g, np.zeros_like(g)]) for g in pv], CORES)


if __name__ == '__main__':
    if '--sprites' in sys.argv or len(sys.argv) == 1: main_sprites()
    if '--cenario' in sys.argv or len(sys.argv) == 1: cenario()
