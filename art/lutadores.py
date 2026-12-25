#!/usr/bin/env python3
"""lutadores.py - gera os sprites dos lutadores e a flor do titulo para o jogo.

Usa o rosto e o tronco dos desenhos parados (build/sprites/*.png) e refaz por codigo
pernas, caminhada, soco e queda. Cada quadro 32x64 vira 2 sprites de 32x32.
A flor do titulo vem de flower.png (recorte, reducao e quantizacao para 64x64).

Blocos 32x32 (4 por faixa de 16 tiles): 0-1 parado, 2-3 4-5 6-7 caminhada,
8-9 soco, 10-11 caido (64x32).   Uso: python3 art/lutadores.py
"""
import os
import struct

import numpy as np
from PIL import Image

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
          'paparazzo': ((7, 6, 6), (14, 12)), 'fan': ((8, 8, 12), (2, 15))}


def novo(w=32, h=64):
    return [[0] * w for _ in range(h)]


def carrega(nome):
    im = Image.open(os.path.join(SRC, nome + '.png')).crop((0, 0, 32, 64))
    return [[im.getpixel((x, y)) for x in range(32)] for y in range(64)]


def tronco(nome):
    """linhas 0 a 37 do desenho parado"""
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
    elif pose == 'soco':
        perna(g, nome, 15, 19, 20, 63, False)
        perna(g, nome, 9, 7, 6, 63, True)
        for y in range(19, 37):         # tira o braco da frente
            for x in range(23, 32):
                t[y][x] = 0
        cola(g, t, -4)
        manga = {'dave': (11, 14, 12), 'security': (2, 15, 11), 'paparazzo': (5, 4, 13), 'fan': (9, 10, 10)}[nome]
        for x in range(14, 32):
            pele = x >= (22 if nome == 'fan' else 27)
            cores = (5, 4, 4, 13) if pele else (manga[0], manga[1], manga[1], manga[2])
            for k, c in enumerate((1,) + cores + (1,)):
                poe(g, x, 20 + k, c)
        for k in range(19, 27):         # punho
            for x in range(27, 32):
                borda = k in (19, 26) or x in (27, 31)
                poe(g, x, k, 1 if borda else 5 if k < 22 else 4)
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
    'A': '01110 10001 10001 11111 10001 10001'}


def placar():
    """letra branca (cor 2) com contorno preto (cor 4), para ler sobre o cenario"""
    out = b''
    for pts in LETRAS.values():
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


def main():
    asm = ['; gerado por art/lutadores.py - nao editar', '.include "hdr.asm"', '']
    arqs = {}
    prev = Image.new('RGB', (6 * 36 + 34, 4 * 68 + 68), (72, 72, 88))
    poses = ('parado', 'passoA', 'meio', 'passoB', 'soco')
    for i, nome in enumerate(('dave', 'fan', 'security', 'paparazzo')):
        qs = [quadro(nome, p) for p in poses]
        c = caido(nome)
        lista = [b for q in qs for b in ((q, 0, 0), (q, 0, 32))] + [(c, 0, 0), (c, 32, 0)]
        arqs[f'luta_{nome}'] = blocos(lista)
        P = BASE if nome == 'dave' else INIM
        for k, q in enumerate(qs + [c]):
            for y, lin in enumerate(q):
                for x, v in enumerate(lin):
                    if v:
                        prev.putpixel((2 + k * 36 + x, 2 + i * 68 + y + (32 if k == 5 else 0)), P[v])
    f = flor()
    for y in range(64):
        for x in range(64):
            prev.putpixel((2 + x, 4 * 68 + 2 + y), FLOR_PAL[f[y][x]])
    arqs['luta_jog_pal'], arqs['luta_ini_pal'] = pal(BASE), pal(INIM)
    arqs['flor_til'] = blocos([(f, 0, 0), (f, 32, 0), (f, 0, 32), (f, 32, 32)])
    arqs['flor_pal'] = pal(FLOR_PAL)
    arqs['placar_til'] = placar()
    asm.append('.SECTION ".luta_gfx" SUPERFREE')
    for n, dados in arqs.items():
        open(os.path.join(GFX, n + '.bin'), 'wb').write(dados)
        asm.append(f'{n}: .incbin "gfx/{n}.bin"')
    asm += ['.ENDS', '']
    open(os.path.join(GFX, 'lutadores_gfx.asm'), 'w').write('\n'.join(asm))
    prev.resize((prev.width * 4, prev.height * 4), 0).save(os.path.join(ROOT, 'art', 'lutadores_previa.png'))
    print({n: len(d) for n, d in arqs.items()})


if __name__ == '__main__':
    main()

































































































































































































































































































































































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
