#!/usr/bin/env python3
"""lutadores.py - gera os sprites dos lutadores e a flor do titulo para o jogo.

Usa o rosto e o tronco dos desenhos parados (build/sprites/*.png) e refaz por codigo
pernas, caminhada, soco e queda. Cada quadro 32x64 vira 2 sprites de 32x32.
A flor do titulo vem de flower.png (recorte, reducao e quantizacao para 64x64).

Cada quadro ocupa 2 blocos 32x32 (4 blocos por faixa de 16 tiles).
Todos tem os 16 quadros de QUADROS, nessa ordem (o 5 e o caido, 64x32).
Inimigos e chefes novos: art/inimigos.py.   Uso: python3 art/lutadores.py
"""
import os
import struct

import numpy as np
from PIL import Image

import inimigos

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GFX = os.path.join(ROOT, 'game', 'gfx')
SRC = os.path.join(ROOT, 'game', 'gfx')

BASE = [(0, 0, 0), (20, 20, 28), (252, 252, 252), (228, 40, 48), (228, 178, 132), (252, 214, 172),
        (88, 56, 32), (120, 80, 48), (56, 168, 228), (40, 88, 208), (168, 64, 224), (90, 90, 100),
        (30, 30, 40), (188, 134, 92), (70, 70, 78), (200, 200, 210)]
# inimigos: 8 = jeans, 9 e 10 = camiseta rosa do fa
INIM = list(BASE)
INIM[8], INIM[9], INIM[10] = (84, 108, 168), (252, 144, 184), (220, 80, 136)

# pernas: (claro, medio, escuro) perto; a perna de tras usa so os escuros. sapato: (claro, escuro)
PERNAS = {'dave': ((11, 14, 12), (11, 12)), 'security': ((11, 14, 12), (14, 1)),
          'paparazzo': ((7, 6, 6), (14, 12)), 'fan': ((8, 8, 12), (2, 15)),
          'martin': ((14, 12, 1), (14, 12)), 'fletch': ((11, 14, 12), (7, 6)),
          'alan': ((15, 11, 14), (11, 12)), 'vince': ((14, 12, 12), (2, 15))}

# mangas da camisa, para os bracos esticados: (claro, medio, escuro)
MANGA = {'dave': (11, 14, 12), 'security': (2, 15, 11), 'paparazzo': (5, 4, 13), 'fan': (9, 10, 10),
         'martin': (14, 12, 12), 'fletch': (14, 12, 12), 'alan': (14, 12, 12), 'vince': (2, 15, 11)}

# quadros na ordem do jogo (main.c: FR_...); 'caido' e o unico deitado
QUADROS = ('parado', 'passoA', 'meio', 'passoB', 'soco', 'caido', 'soco2', 'chute',
           'pulo', 'voadora', 'descida', 'agarra', 'joelhada', 'arremesso', 'dor', 'agacha')

# integrantes da banda, na ordem do jogo (main.c: DAVE, MARTIN, FLETCH, ALAN, VINCE)
BANDA = ('dave', 'martin', 'fletch', 'alan', 'vince')

# cabelos refeitos: (x, y, linhas em hexadecimal); '.' mantem o desenho original
CABELO = {
    'martin': (7, 0, ('....111.1111.....', '..11F2211F2211...', '.1F22222222222F1.', '1F22F2222F222FF1.',
                      '122222F22222F2FF1', '1F2F2222F22F22FF1', '122F22F22F22F2FF1', '1F2F5F55F44F42FF1',
                      '1F2..........2FF1', '12F..........F2F1', '1F2..........2FF1', '.1F..........2F1.',
                      '..1..........F1..')),
    'vince': (9, 2, ('..1111111111..', '.144DDDDDDD711', '14DDDDDDDDD771', '1DDDDDDDDDD771',
                     '1DD7DDD7DD7771', '1D7..7....7771', '1D.........771', '17..........71')),
    'fletch': (10, 2, ('..11111111..', '.1DD7777771.', '1DD777777771', '177777777661', '17.7....7.61',
                       '17........61')),
}



PERNAS.update(inimigos.PERNAS)
MANGA.update(inimigos.MANGA)


def novo(w=32, h=64):
    return [[0] * w for _ in range(h)]


def carrega(nome):
    im = Image.open(os.path.join(SRC, nome + '.png')).crop((0, 0, 32, 64))
    return [[im.getpixel((x, y)) for x in range(32)] for y in range(64)]


def tronco(nome):
    """linhas 0 a 37 do desenho parado"""
    if nome in inimigos.TIPOS:
        return inimigos.tronco(nome, carrega('security'))
    g = carrega(nome)
    if nome == 'fan':              # corpo refeito: camiseta de manga curta
        corpo = carrega('security')
        for y in range(18, 38):
            for x in range(32):
                c = corpo[y][x]
                braco = x <= 9 or x >= 23
                if c == 15:
                    c = (4 if x < 24 else 13) if braco and y >= 26 else 10
                elif c == 2:
                    c = 9 if y < 33 else 10
                g[y][x] = c
        for y in range(18):        # as maos erguidas ficavam soltas no ar
            for x in list(range(10)) + list(range(22, 32)):
                g[y][x] = 0
        for x in range(12, 20):    # listra clara no peito
            g[24][x] = g[25][x] = 9
    if nome in CABELO:
        x0, y0, linhas = CABELO[nome]
        for y, lin in enumerate(linhas):
            for x, v in enumerate(lin):
                if v != '.':
                    g[y0 + y][x0 + x] = int(v, 16)
        if nome == 'martin':       # fora do cabelo, nada do contorno antigo
            for y in range(2):
                for x in range(32):
                    if not 7 <= x <= 23:
                        g[y][x] = 0
    if nome == 'vince':            # 1981: camisa clara e suspensorio
        for y in range(64):
            for x in range(32):
                c = g[y][x]
                if c == 12:
                    c = 1
                elif y >= 18 and c in (11, 14):
                    c = 15 if c == 11 else 11
                elif 20 <= y < 33 and c == 13 and (x < 8 or x == 10):
                    c = 2
                g[y][x] = c
        for y in range(19, 37):
            g[y][12] = g[y][19] = 3
    elif nome == 'fletch':         # camisa branca por baixo do paleto
        for y, (a, b) in enumerate(((14, 18), (14, 18), (15, 17), (15, 17), (15, 17), (16, 16), (16, 16))):
            for x in range(a, b + 1):
                g[18 + y][x] = 2 if x < b else 15
        for y in range(19, 25):
            g[y][16] = 3 if y < 24 else 2
    elif nome == 'martin':         # couro com correntes prateadas
        for k in range(8):
            g[21 + k][11 + k] = 15 if k % 2 == 0 else 11
            g[29][11 + k] = 11 if k % 2 == 0 else 15
    for y in range(38, 64):
        g[y] = [0] * 32
    return g


def poe(g, x, y, c):
    if 0 <= x < 32 and 0 <= y < 64:
        g[y][x] = c


def perna(g, nome, quadril, joelho, pe, chao, perto):
    """quadril/joelho/pe = centro em x; chao = y da sola"""
    (cl, md, es), (sc, se) = PERNAS[nome]
    if not perto:
        cl, md = md, es
    topo, fim = 37, chao - 4
    meio = (topo + fim) // 2
    for y in range(topo, fim + 1):
        if y <= meio:
            x = quadril + (joelho - quadril) * (y - topo) / max(1, meio - topo)
        else:
            x = joelho + (pe - joelho) * (y - meio) / max(1, fim - meio)
        x = round(x)
        for dx, c in ((-3, 1), (-2, cl), (-1, md), (0, md), (1, md), (2, es), (3, 1)):
            poe(g, x + dx, y, c)
    # sapato com a ponta para a direita
    for dy, (a, b) in enumerate(((-3, 4), (-3, 5), (-3, 6), (-3, 6))):
        y = chao - 3 + dy
        for dx in range(a, b + 1):
            borda = dx in (a, b) or dy == 3
            poe(g, pe + dx, y, 1 if borda else (sc if dy == 0 or (dy == 1 and dx > 0) else se) if perto else se)


def cola(dst, src, dx=0, dy=0):
    for y in range(64):
        for x in range(32):
            if src[y][x]:
                poe(dst, x + dx, y + dy, src[y][x])


def membro(g, pts, raio, cores, contorno=1):
    """braco ou perna em qualquer angulo: linha grossa com contorno e luz de cima"""
    cl, md, es = cores
    for passada in (0, 1):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            dx, dy = xb - xa, yb - ya
            c2 = dx * dx + dy * dy
            for y in range(64):
                for x in range(32):
                    k = max(0, min(1, ((x - xa) * dx + (y - ya) * dy) / c2))
                    px, py = x - xa - k * dx, y - ya - k * dy
                    dist = (px * px + py * py) ** .5
                    if passada == 0 and dist <= raio + 1:
                        poe(g, x, y, contorno)
                    elif passada and dist <= raio:
                        luz = px * .5 + py          # de cima e da esquerda
                        poe(g, x, y, cl if luz < -raio * .55 else es if luz > raio * .55 else md)


def perna2(g, nome, pts, perto):
    (cl, md, es), _ = PERNAS[nome]
    membro(g, pts, 2.3, (cl, md, es) if perto else (md, es, es))


def sapato(g, nome, x0, y0, x1, y1, perto):
    """sapato num retangulo (canto a canto)"""
    _, (sc, se) = PERNAS[nome]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            borda = x in (x0, x1) or y in (y0, y1)
            poe(g, x, y, 1 if borda else sc if perto and (y == y0 + 1 or x == x1 - 1) else se)


def braco2(g, nome, pts):
    """braco em qualquer angulo, com a mao na ponta"""
    manga = MANGA[nome]
    if nome == 'fan':              # manga curta
        membro(g, pts, 1.8, (5, 4, 13))
        (xa, ya), (xb, yb) = pts[0], pts[1]
        membro(g, [(xa, ya), ((xa + xb) / 2, (ya + yb) / 2)], 1.8, manga)
    else:
        membro(g, pts, 1.8, manga)
    x, y = round(pts[-1][0]), round(pts[-1][1])
    ry, rx = (4, 3) if nome in inimigos.MAO_GRANDE else (3, 2)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            borda = abs(dy) == ry or abs(dx) == rx
            poe(g, x + dx, y + dy, 1 if borda else 5 if dy < 0 else 4)


def sem_braco(t):
    """tira o braco da frente do desenho parado"""
    for y in range(19, 37):
        for x in range(23, 32):
            t[y][x] = 0


def luta(g, t, nome, pose):
    """poses de luta: pulo, golpes, agarrao..."""
    if pose == 'soco2':             # outro braco, no estomago
        perna(g, nome, 16, 20, 22, 63, False)
        perna(g, nome, 10, 8, 7, 63, True)
        sem_braco(t)
        cola(g, t, -2, 1)
        braco2(g, nome, [(13, 25), (20, 29), (29, 28)])
    elif pose == 'chute':           # fim do combo: perna alta
        perna(g, nome, 11, 10, 9, 63, False)
        cola(g, t, -5)
        perna2(g, nome, [(11, 37), (25, 30)], True)
        sapato(g, nome, 25, 23, 31, 33, True)
    elif pose == 'pulo':            # pernas encolhidas
        perna2(g, nome, [(17, 38), (22, 44), (18, 50)], False)
        sapato(g, nome, 15, 51, 24, 55, False)
        perna2(g, nome, [(12, 38), (15, 47), (8, 52)], True)
        cola(g, t)
        sapato(g, nome, 3, 52, 11, 56, True)
    elif pose == 'voadora':         # perna da frente esticada
        perna2(g, nome, [(9, 38), (14, 46), (7, 51)], False)
        sapato(g, nome, 2, 51, 10, 55, False)
        cola(g, t, -5)
        perna2(g, nome, [(12, 38), (26, 42)], True)
        sapato(g, nome, 26, 36, 31, 46, True)
    elif pose == 'descida':         # sola para baixo
        perna2(g, nome, [(18, 38), (23, 43), (17, 48)], False)
        sapato(g, nome, 12, 47, 19, 51, False)
        perna2(g, nome, [(14, 38), (15, 56)], True)
        cola(g, t)
        sapato(g, nome, 10, 57, 20, 63, True)
    elif pose == 'agarra':          # os dois bracos para a frente
        perna(g, nome, 15, 19, 20, 63, False)
        perna(g, nome, 9, 7, 6, 63, True)
        sem_braco(t)
        braco2(g, nome, [(16, 22), (29, 20)])
        cola(g, t, -4)
        braco2(g, nome, [(11, 23), (19, 28), (28, 26)])
    elif pose == 'joelhada':        # segura e bate com o joelho
        perna(g, nome, 10, 9, 8, 63, False)
        sem_braco(t)
        braco2(g, nome, [(16, 22), (29, 20)])
        cola(g, t, -5)
        perna2(g, nome, [(11, 39), (24, 37), (21, 48)], True)
        sapato(g, nome, 18, 48, 27, 52, True)
        braco2(g, nome, [(10, 23), (18, 28), (28, 26)])
    elif pose == 'arremesso':       # bracos jogados para a frente e para cima
        perna(g, nome, 16, 21, 23, 63, False)
        perna(g, nome, 10, 7, 4, 63, True)
        sem_braco(t)
        braco2(g, nome, [(16, 24), (28, 13)])
        cola(g, t, -3, 1)
        braco2(g, nome, [(11, 24), (19, 24), (28, 22)])
    elif pose == 'dor':             # corpo jogado para tras
        perna(g, nome, 15, 20, 21, 63, False)
        perna(g, nome, 11, 13, 11, 63, True)
        sem_braco(t)
        for y in range(18):         # cabeca mais atras que o corpo
            t[y] = t[y][3:] + [0] * 3
        cola(g, t, -3, 1)
        braco2(g, nome, [(17, 23), (21, 30), (26, 33)])
    elif pose == 'agacha':          # abaixado: pega objeto, levanta
        perna2(g, nome, [(17, 53), (23, 55), (21, 60)], False)
        sapato(g, nome, 18, 59, 27, 63, False)
        perna2(g, nome, [(12, 53), (17, 56), (10, 60)], True)
        cola(g, t, -1, 16)
        sapato(g, nome, 6, 59, 15, 63, True)


def quadro(nome, pose):
    g, t = novo(), tronco(nome)
    if pose == 'parado':
        perna(g, nome, 18, 19, 19, 63, False)
        perna(g, nome, 13, 12, 11, 63, True)
        cola(g, t)
    elif pose in ('passoA', 'passoB'):
        frente = pose == 'passoA'       # qual perna esta perto da camera na frente
        perna(g, nome, 16, 11 if frente else 20, 7 if frente else 23, 62 if frente else 63, False)
        perna(g, nome, 15, 20 if frente else 11, 23 if frente else 7, 63 if frente else 62, True)
        cola(g, t, 0, 1)
    elif pose == 'meio':
        perna(g, nome, 16, 20, 17, 59, False)
        perna(g, nome, 15, 15, 14, 63, True)
        cola(g, t)
    elif pose in ('acenoA', 'acenoB'):  # braco levantado, dando tchau
        perna(g, nome, 18, 19, 19, 63, False)
        perna(g, nome, 13, 12, 11, 63, True)
        for y in range(20, 37):
            for x in range(23, 32):
                t[y][x] = 0
        cola(g, t)
        incl = 0 if pose == 'acenoA' else 4
        for y in range(4, 25):
            x0 = 23 + incl * (24 - y) // 20
            for k, c in enumerate((1, 2, 15, 11, 1) if y >= 14 else (1, 5, 4, 13, 1)):
                poe(g, x0 + k, y, c)
        x0 = 22 + incl
        for y in range(1, 7):
            for k in range(6):
                borda = y in (1, 6) or k in (0, 5)
                poe(g, x0 + k, y, 1 if borda else 5 if k < 3 else 4)
    elif pose == 'soco':
        perna(g, nome, 15, 19, 20, 63, False)
        perna(g, nome, 9, 7, 6, 63, True)
        for y in range(19, 37):         # tira o braco da frente
            for x in range(23, 32):
                t[y][x] = 0
        cola(g, t, -4)
        manga = MANGA[nome]
        for x in range(14, 32):
            pele = x >= (14 if manga == inimigos.PELE else 22 if nome == 'fan' else 27)
            cores = (5, 4, 4, 13) if pele else (manga[0], manga[1], manga[1], manga[2])
            for k, c in enumerate((1,) + cores + (1,)):
                poe(g, x, 20 + k, c)
        px0, py0, py1 = (25, 17, 28) if nome in inimigos.MAO_GRANDE else (27, 19, 26)
        for k in range(py0, py1 + 1):   # punho
            for x in range(px0, 32):
                borda = k in (py0, py1) or x in (px0, 31)
                poe(g, x, k, 1 if borda else 5 if k < 22 else 4)
    else:
        luta(g, t, nome, pose)
    return g


def caido(nome):
    """parado girado 90 graus, cabeca para a esquerda"""
    p = quadro(nome, 'parado')
    g = novo(64, 32)
    for y in range(64):
        for x in range(32):
            g[min(31, 31 - x + 4)][y] = p[y][x] or g[min(31, 31 - x + 4)][y]
    return g


def tile4(g, x0, y0):
    out = bytearray()
    for pl in (0, 2):
        for y in range(8):
            for b in (pl, pl + 1):
                out.append(sum(((g[y0 + y][x0 + x] >> b) & 1) << (7 - x) for x in range(8)))
    return bytes(out)


def blocos(lista):
    """lista de (grade, x, y) 32x32 -> tiles na ordem da VRAM (16 por linha)"""
    n = (len(lista) + 3) // 4 * 64
    tiles = [bytes(32)] * n
    for b, (g, x0, y0) in enumerate(lista):
        for ty in range(4):
            for tx in range(4):
                tiles[(b // 4) * 64 + ty * 16 + (b % 4) * 4 + tx] = tile4(g, x0 + tx * 8, y0 + ty * 8)
    return b''.join(tiles)


def blocos_linha(lista):
    """lista de (grade, x, y) 32x32 -> quadros 32x64 lineares (32 tiles cada)

    Ordem de OBJ: 4 tiles por linha, 8 linhas para cada metade de 32 px.
    """
    out = bytearray()
    for k in range(0, len(lista), 2):
        for g, x0, y0 in lista[k:k + 2]:
            for ty in range(4):
                for tx in range(4):
                    out += tile4(g, x0 + tx * 8, y0 + ty * 8)
    return bytes(out)


def pal(cores):
    q = [(r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in cores]
    return struct.pack('<16H', *(q + [0] * (16 - len(q))))


# --------------------------------------------------------------------- a flor
FLOR_LADO = 64
FLOR_CORES = 15       # 1 cor transparente + 15 tons
FLOR_FONTE = os.path.join(ROOT, 'flower.png')
FLOR_PAL = [(0, 0, 0)]


def flor():
    """rosa do titulo a partir de flower.png.

    O fundo azul-preto da foto vira transparencia (cor 0). A rosa e recortada,
    encaixada inteira em 64x64 sem distorcer e centralizada na horizontal.
    """
    global FLOR_PAL

    im = Image.open(FLOR_FONTE).convert('RGB')
    a = np.asarray(im).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mascara = (r - b > 6) & (r > 18)          # rosa vermelha x fundo azulado
    ys, xs = np.nonzero(mascara)
    if not len(xs):
        raise SystemExit('flower.png: nenhum pixel da rosa encontrado')

    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    recorte = im.crop((x0, y0, x1, y1))
    mrec = mascara[y0:y1, x0:x1]
    w, h = recorte.size
    escala = min(FLOR_LADO / w, FLOR_LADO / h)
    nw, nh = max(1, round(w * escala)), max(1, round(h * escala))
    pequena = recorte.resize((nw, nh), Image.LANCZOS)
    mpequena = np.asarray(Image.fromarray((mrec * 255).astype(np.uint8))
                          .resize((nw, nh), Image.LANCZOS)) > 110

    # quantiza so os pixels da rosa, senao o fundo rouba cores da paleta
    fg = np.asarray(pequena)[mpequena].reshape(-1, 1, 3)
    q = Image.fromarray(fg).quantize(colors=FLOR_CORES, method=Image.MEDIANCUT,
                                     dither=Image.NONE)
    cores = q.getpalette()
    usos = np.bincount(np.asarray(q).reshape(-1), minlength=FLOR_CORES)
    usadas = [i for i in range(FLOR_CORES) if usos[i]]
    usadas.sort(key=lambda i: cores[3 * i] * .3 + cores[3 * i + 1] * .59 + cores[3 * i + 2] * .11)
    FLOR_PAL = [(0, 0, 0)] + [tuple(cores[3 * i:3 * i + 3]) for i in usadas]

    paleta = np.array(FLOR_PAL, dtype=np.int32)
    rgb = np.asarray(pequena).astype(np.int32)
    dist = ((rgb[:, :, None, :] - paleta[None, None, :, :]) ** 2).sum(axis=3)
    idx = dist.argmin(axis=2)
    idx[~mpequena] = 0

    g = novo(FLOR_LADO, FLOR_LADO)
    ox, oy = (FLOR_LADO - nw) // 2, (FLOR_LADO - nh) // 2
    for y in range(nh):
        for x in range(nw):
            g[oy + y][ox + x] = int(idx[y, x])
    return g


# --------------------------------------------------- letras do placar (8x8)
LETRAS = {
    '0': '01110 10001 10001 10001 10001 01110', '1': '00100 01100 00100 00100 00100 01110',
    '2': '11110 00001 00110 01000 10000 11111', '3': '11110 00001 01110 00001 00001 11110',
    '4': '10010 10010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 11110',
    '6': '01110 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 00100 00100',
    '8': '01110 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 01110',
    'x': '00000 10001 01010 00100 01010 10001', 'P': '11110 10001 10001 11110 10000 10000',
    'R': '11110 10001 10001 11110 10010 10001', 'E': '11111 10000 11110 10000 10000 11111',
    'S': '01111 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100',
    'A': '01110 10001 10001 11111 10001 10001',
    # daqui em diante: nomes, pausa e troca (main.c, tabela LETRA)
    'D': '11110 10001 10001 10001 10001 11110', 'V': '10001 10001 10001 01010 01010 00100',
    'M': '10001 11011 10101 10101 10001 10001', 'I': '01110 00100 00100 00100 00100 01110',
    'N': '10001 11001 10101 10011 10001 10001', 'F': '11111 10000 11110 10000 10000 10000',
    'L': '10000 10000 10000 10000 10000 11111', 'C': '01111 10000 10000 10000 10000 01111',
    'H': '10001 10001 11111 10001 10001 10001', 'U': '10001 10001 10001 10001 10001 01110',
    'caderno': '11111 10001 11111 10001 11111 11111'}


def placar():
    """letra branca (cor 2) com contorno preto (cor 4), para ler sobre o cenario"""
    return letras(LETRAS)


def letras(tabela):
    out = b''
    for pts in tabela.values():
        g = novo(8, 8)
        for y, lin in enumerate(pts.split()):
            for x, v in enumerate(lin):
                if v == '1':
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if not g[y + 1 + dy][x + 1 + dx]:
                                g[y + 1 + dy][x + 1 + dx] = 4
        for y, lin in enumerate(pts.split()):
            for x, v in enumerate(lin):
                if v == '1':
                    g[y + 1][x + 1] = 2
        out += tile4(g, 0, 0)
    return out


# ------------------------------------------ objetos, sombra e faisca (8x8)
COPO = '''
................
................
..111111111111..
..12ffffffff21..
..1f22222222f1..
..128888888891..
..128888888891..
...1288888891...
...1288888891...
...1288888891...
....12888891....
....12888891....
....12999991....
....1ffffff1....
....11111111....
................'''
CHA = '''
......f...f.....
.....f...f......
.....f...f......
......f...f.....
................
..1111111111....
.1677777776111..
.12666666621ff1.
.1222222222f1f1.
.1223322222f1f1.
.122332222ff11..
..1222222ff1....
...11222f11.....
.11111111111111.
.1222222222fff1.
..111111111111..'''
FRUTAS = '''
................
................
......6..111....
...11161145511..
..133311555541..
.13233315554d11.
.13333331544dd1.
.1333333d1111331
.133333dd3233331
..13333733333331
1111111111111111
122222222222fff1
.1222222222fff1.
..11ffffffff11..
....11111111....
................'''
ROSA = '''
.....111111.....
...1133353311...
..133533335331..
..135333533331..
..133335333531..
...1333333331...
....11333311....
......1661......
..11...161..11..
.15311.16.1151..
.1553311611531..
..113331133311..
....1166111.....
......161.......
......161.......
......11........'''
FAISCA = '''
........
.5......
..52...2
...222.2
...22222
....2222
.....222
...22222'''
SOMBRA_PONTA = '''
........
........
.....1.1
..1.1.11
.1.11111
..1.1.11
.....1.1
........'''
SOMBRA_MEIO = '''
........
1.1.1.1.
11111111
11111111
11111111
11111111
1.1.1.1.
........'''
PEDESTAL_PE = '''
.1111...
.1fb1...
.1fb1111
.1fbffff
.1fbbbbb
.1fb1111
.1fb1...
.1111...'''
PEDESTAL_VARA = '''
........
........
11111111
ffffffff
bbbbbbbb
11111111
........
........'''
PEDESTAL_MIC = '''
...1111.
..12ffe1
111ffeec
ff1feeec
bb1eeecc
111eeccc
..1eccc1
...1111.'''


def desenho(txt, lado):
    linhas = txt.split()
    assert len(linhas) == lado and all(len(x) == lado for x in linhas), linhas
    return [[0 if v == '.' else int(v, 16) for v in lin] for lin in linhas]


def itens():
    """na ordem do jogo (main.c: TILE_ITEM...)"""
    out = b''
    for txt in (COPO, CHA, FRUTAS, ROSA):
        g = desenho(txt, 16)
        out += b''.join(tile4(g, x, y) for y in (0, 8) for x in (0, 8))
    for txt in (FAISCA, SOMBRA_PONTA, SOMBRA_MEIO):
        out += tile4(desenho(txt, 8), 0, 0)
    deitado = [desenho(t, 8) for t in (PEDESTAL_PE, PEDESTAL_VARA, PEDESTAL_MIC)]
    em_pe = [[[g[x][7 - y] for x in range(8)] for y in range(8)] for g in deitado]
    for g in deitado + em_pe:
        out += tile4(g, 0, 0)
    return out


def main():
    asm = ['; gerado por art/lutadores.py - nao editar', '.include "hdr.asm"', '']
    arqs = {}
    nomes = BANDA + ('fan', 'security', 'paparazzo') + tuple(inimigos.TIPOS)
    base = len(nomes) * 68
    prev = Image.new('RGB', (15 * 36 + 70, base + 68), (72, 72, 88))
    for i, nome in enumerate(nomes):
        lista, fim = [], []
        for pose in QUADROS:
            if pose == 'caido':
                c = caido(nome)
                lista += [(c, 0, 0), (c, 32, 0)]
            else:
                q = quadro(nome, pose)
                lista += [(q, 0, 0), (q, 0, 32)]
                fim.append((q, 0))
        arqs[f'luta_{nome}'] = blocos(lista)
        P = BASE if nome in BANDA else inimigos.paleta(nome, BASE) if nome in inimigos.TIPOS else INIM
        for k, (q, dy) in enumerate(fim + [(c, 32)]):
            for y, lin in enumerate(q):
                for x, v in enumerate(lin):
                    if v:
                        prev.putpixel((2 + k * 36 + x, 2 + i * 68 + y + dy), P[v])
    ac = [quadro('vince', 'acenoA'), quadro('vince', 'acenoB')]
    arqs['luta_aceno'] = blocos([b for q in ac for b in ((q, 0, 0), (q, 0, 32))])
    for k, q in enumerate(ac):
        for y, lin in enumerate(q):
            for x, v in enumerate(lin):
                if v:
                    prev.putpixel((80 + k * 36 + x, base + 2 + y), BASE[v])
    f = flor()
    for y in range(64):
        for x in range(64):
            prev.putpixel((2 + x, base + 2 + y), FLOR_PAL[f[y][x]])
    arqs['luta_jog_pal'], arqs['luta_ini_pal'] = pal(BASE), pal(INIM)
    arqs['luta_som_pal'] = pal([(0, 0, 0)] + [(44, 44, 54)] * 15)     # silhueta de quem saiu
    arqs['flor_til'] = blocos([(f, 0, 0), (f, 32, 0), (f, 0, 32), (f, 32, 32)])
    arqs['flor_pal'] = pal(FLOR_PAL)
    arqs['placar_til'] = placar()
    arqs['itens_til'] = itens() + letras(inimigos.LETRAS)
    for n in inimigos.PALETAS:
        arqs[f'pal_{n}'] = pal(inimigos.paleta(n, BASE))
    arqs['extra_pal'] = pal(inimigos.EXTRA)
    arqs['extra_til'] = b''.join(tile4(g, x, y) for g, w, h in inimigos.extra()
                                 for y in range(0, h, 8) for x in range(0, w, 8))
    maos = inimigos.maos()
    arqs['mao_til'] = blocos([(m, x, y) for m in maos for y in (0, 32) for x in (0, 32)])
    for k, m in enumerate(maos):
        for y, lin in enumerate(m):
            for x, v in enumerate(lin):
                if v:
                    prev.putpixel((340 + k * 70 + x, base + 2 + y), inimigos.MAO_PAL[v])
    for k, (g, w, h) in enumerate(inimigos.extra()):
        x0, y0 = (490 + k * 9, 2) if k < 11 else (490 + (k - 11) * 18, 14) if k < 15 else (490, 34)
        for y in range(h):
            for x in range(w):
                if g[y][x]:
                    prev.putpixel((x0 + x, base + y0 + y), inimigos.EXTRA[g[y][x]])
    for k, txt in enumerate((COPO, CHA, FRUTAS, ROSA, FAISCA, SOMBRA_PONTA, SOMBRA_MEIO,
                             PEDESTAL_PE, PEDESTAL_VARA, PEDESTAL_MIC)):
        for y, lin in enumerate(desenho(txt, 16 if k < 4 else 8)):
            for x, v in enumerate(lin):
                if v:
                    prev.putpixel((200 + min(k, 4) * 20 + max(0, k - 4) * 12 + x, base + 20 + y), BASE[v])
    for n, dados in arqs.items():
        open(os.path.join(GFX, n + '.bin'), 'wb').write(dados)
        # uma secao por arquivo: nenhum desenho atravessa a fronteira de um banco
        asm += [f'.SECTION ".gfx_{n}" SUPERFREE', f'{n}: .incbin "gfx/{n}.bin"', '.ENDS', '']
    open(os.path.join(GFX, 'lutadores_gfx.asm'), 'w').write('\n'.join(asm))
    prev.resize((prev.width * 4, prev.height * 4), 0).save(os.path.join(ROOT, 'art', 'lutadores_previa.png'))
    print({n: len(d) for n, d in arqs.items()})


if __name__ == '__main__':
    main()
