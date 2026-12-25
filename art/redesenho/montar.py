#!/usr/bin/env python3
"""montar.py - converte as folhas geradas (chroma key) nos quadros do motor.

Cada folha e uma grade regular de poses sobre verde puro. O recorte e feito
celula por celula (mais confiavel que procurar componentes soltos na folha
inteira), a pose e reduzida para 32x64, encaixada na paleta do jogo e
contornada em 1 px, como nos sprites de arcade.

Uso: python3 art/redesenho/montar.py [--gravar]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')
SAIDA = os.path.join(AQUI, 'out')

# paleta dos jogadores: igual a BASE de art/lutadores.py, mas 8/9/10 (que os
# inimigos sobrescrevem em INIM) viram jeans e dourado para os herois
BASE = [(0, 0, 0), (20, 20, 28), (252, 252, 252), (228, 40, 48), (228, 178, 132), (252, 214, 172),
        (88, 56, 32), (120, 80, 48), (56, 168, 228), (40, 88, 208), (168, 64, 224), (90, 90, 100),
        (30, 30, 40), (188, 134, 92), (70, 70, 78), (200, 200, 210)]
BASE_JOG = list(BASE)
BASE_JOG[8] = (62, 78, 118)      # jeans medio
BASE_JOG[9] = (38, 48, 76)       # jeans escuro
BASE_JOG[10] = (208, 164, 68)    # dourado (corrente do Martin)

QUADROS = ('parado', 'passoA', 'meio', 'passoB', 'soco', 'caido', 'soco2', 'chute',
           'pulo', 'voadora', 'descida', 'agarra', 'joelhada', 'arremesso', 'dor', 'agacha')


def verde(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (g > r + 24) & (g > b + 24) & (g > 70)


# as folhas do Alan e do Vince trazem a cabeca do adversario colada na pose do arremesso
SOBRA = {'alan.png': [(811, 1570), (960, 1570), (960, 1780), (826, 1780), (832, 1747), (842, 1735), (850, 1716), (850, 1691), (811, 1691)],
         'vince.jpg': [(512, 1790), (700, 1790), (700, 1822), (695, 1823), (695, 1843), (690, 1844), (690, 1863), (686, 1870),
                       (686, 1880), (681, 1882), (681, 1909), (675, 1911), (675, 1920), (670, 1922), (670, 1935), (512, 1935)]}


def abre(caminho):
    """a folha em RGB, com as sobras cobertas de verde"""
    im = Image.open(caminho).convert('RGB')
    if os.path.basename(caminho) in SOBRA:
        ImageDraw.Draw(im).polygon(SOBRA[os.path.basename(caminho)], fill=(0, 255, 0))
    return im


def celulas(caminho, cols, linhas):
    """devolve a lista de recortes RGBA, um por celula da grade"""
    im = abre(caminho)
    a = np.asarray(im).astype(np.int16)
    corpo = ~verde(a)
    h, w = corpo.shape
    ch, cw = h // linhas, w // cols
    rot = ndi.generate_binary_structure(2, 2)
    saida = []
    for ly in range(linhas):
        for lx in range(cols):
            y0, x0 = ly * ch, lx * cw
            sub = corpo[y0:y0 + ch, x0:x0 + cw]
            lab, n = ndi.label(sub, rot)
            if not n:
                saida.append(None)
                continue
            tam = np.bincount(lab.ravel())
            tam[0] = 0
            k = int(tam.argmax())
            if tam[k] < 0.02 * ch * cw:
                saida.append(None)
                continue
            m = ndi.binary_fill_holes(lab == k)
            m = ndi.binary_erosion(m, np.ones((3, 3), bool))
            ys, xs = np.nonzero(m)
            caixa = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
            saida.append(recorte(a[y0:y0 + ch, x0:x0 + cw], m, caixa))
    return saida


def figuras(caminho):
    """todas as figuras soltas da folha, sem cortar na linha da grade:
    lista de (coluna do centro, linha do centro, recorte)"""
    im = abre(caminho)
    a = np.asarray(im).astype(np.int16)
    lab, n = ndi.label(~verde(a), ndi.generate_binary_structure(2, 2))
    tam = np.bincount(lab.ravel())
    saida = []
    for k, s in enumerate(ndi.find_objects(lab), 1):
        if tam[k] < 15000:
            continue
        m = np.zeros(lab.shape, bool)
        m[s] = ndi.binary_erosion(np.pad(ndi.binary_fill_holes(lab[s] == k), 1), np.ones((3, 3), bool))[1:-1, 1:-1]
        ys, xs = np.nonzero(m)
        caixa = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        saida.append(((caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2, recorte(a, m, caixa)))
    return saida


def passo_do_meio(anda, parado):
    """tronco e bracos de quem anda sobre as pernas da pose parada (Martin)"""
    a, p = np.asarray(anda).copy(), np.asarray(parado)
    cinto = round(len(a) * .535)
    pele = (a[..., 0] > 120) & (a[..., 0] > a[..., 2] + 40) & (a[..., 3] > 0)
    pele[:cinto - 20] = False
    maos = ndi.binary_dilation(pele, np.ones((9, 9), bool)) & (a[..., 3] > 0)

    def tronco(z):                     # alinha pelo cinto, sem contar os bracos
        esc = (z[cinto, :, 3] > 0) & (z[cinto, :, :3].max(1) < 120)
        return int(np.nonzero(esc)[0].mean())
    dx = tronco(a) - tronco(p)
    r = np.zeros((max(len(a), len(p)), a.shape[1] + 200, 4), np.uint8)
    x = 100 + dx
    r[cinto:len(p), x:x + p.shape[1]] = p[cinto:]
    r[:cinto, 100:100 + a.shape[1]] = a[:cinto]
    z = r[:len(a), 100:100 + a.shape[1]]
    z[maos] = a[maos]
    ys, xs = np.nonzero(r[..., 3])
    return Image.fromarray(r[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')


def folha_4x4(nome):
    """Martin e Alan: as poses passam da linha da grade; pega a figura inteira"""
    poses = [None] * 16
    for x, y, im in figuras(acha(nome)):
        poses[int(y // 512) * 4 + int(x // 512)] = im
    # o segundo soco perdeu os pes quando a descida foi refeita: vem da folha original
    poses[6] = next(im for x, y, im in figuras(acha(nome + '-orig')) if y // 512 == 1 and x // 512 == 2)
    if nome == 'alan':                 # seis figuras na primeira linha: parado e cinco passos
        f = [im for x, y, im in sorted((q for q in figuras(acha(nome)) if q[1] < 512), key=lambda q: q[0])]
        poses[:4] = [f[0], f[1], f[5], f[3]]
    else:                              # os tres passos sao iguais
        poses[2] = passo_do_meio(poses[1], poses[0])
    return poses


def recorte(a, m, caixa):
    x0, y0, x1, y1 = caixa
    rgb = a[y0:y1, x0:x1].astype(np.uint8)
    alfa = m[y0:y1, x0:x1]
    # estende as cores do corpo para o fundo: evita halo verde ao reduzir
    if alfa.any() and not alfa.all():
        iy, ix = ndi.distance_transform_edt(~alfa, return_distances=False, return_indices=True)
        rgb = rgb[iy, ix]
    return Image.fromarray(np.dstack([rgb, alfa.astype(np.uint8) * 255]), 'RGBA')


def deitado(caminho, centro):
    """acha a pose deitada: componente bem mais larga que alta, perto do centro"""
    a = np.asarray(Image.open(caminho).convert('RGB')).astype(np.int16)
    corpo = ~verde(a)
    lab, n = ndi.label(corpo, ndi.generate_binary_structure(2, 2))
    tam = np.bincount(lab.ravel())
    melhor, nota = None, -1
    for k, s in enumerate(ndi.find_objects(lab), 1):
        if s is None or tam[k] < 15000:
            continue
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if w < 1.9 * h:
            continue
        cx = (s[1].start + s[1].stop) / 2
        cy = (s[0].start + s[0].stop) / 2
        d = ((cx - centro[0]) ** 2 + (cy - centro[1]) ** 2) ** .5
        nota_k = w * h / (1 + d / 100)
        if nota_k > nota:
            melhor, nota = k, nota_k
    if melhor is None:
        return None
    m = ndi.binary_fill_holes(lab == melhor)
    m = ndi.binary_erosion(m, np.ones((3, 3), bool))
    ys, xs = np.nonzero(m)
    return recorte(a, m, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def componente(caminho, ponto, tam_min=15000):
    """recorta o maior componente solto mais perto de um ponto da folha"""
    a = np.asarray(Image.open(caminho).convert('RGB')).astype(np.int16)
    corpo = ~verde(a)
    lab, n = ndi.label(corpo, ndi.generate_binary_structure(2, 2))
    tam = np.bincount(lab.ravel())
    melhor, nota = None, 1e18
    for k, s in enumerate(ndi.find_objects(lab), 1):
        if s is None or tam[k] < tam_min:
            continue
        cy = (s[0].start + s[0].stop) / 2
        cx = (s[1].start + s[1].stop) / 2
        d = (cx - ponto[0]) ** 2 + (cy - ponto[1]) ** 2
        if d < nota:
            melhor, nota = k, d
    if melhor is None:
        return None
    m = ndi.binary_fill_holes(lab == melhor)
    m = ndi.binary_erosion(m, np.ones((3, 3), bool))
    ys, xs = np.nonzero(m)
    return recorte(a, m, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def reduz(im, alto_alvo, largo_alvo, largo_max):
    """reduz para alto_alvo; se ficar mais largo que largo_max, comprime a largura"""
    w, h = im.size
    nw = max(1, round(w * alto_alvo / h))
    nh = max(1, round(h * alto_alvo / h))
    if nw > largo_max:
        nw = largo_max
    im2 = im.resize((nw, nh), Image.LANCZOS)
    rgb = np.asarray(im2.convert('RGB'))
    alfa = np.asarray(im2.getchannel('A')) > 127
    return rgb, alfa


def alto_na_escala(im, parado, alto=57):
    """altura da pose na mesma escala da pose em pe (que ocupa 'alto' pontos). Sem isso
    o caido, o agachado e o encolhido no ar seriam ampliados ate encher o quadro.
    Diferencas pequenas (andar, socos) ficam em 'alto', para a cabeca nao tremer."""
    h = round(im.size[1] * alto / parado.size[1])
    return h if h < alto * 0.93 else alto


def quantiza(rgb, alfa, pal):
    cores = np.array(pal[1:], dtype=np.int32)
    d = ((rgb[:, :, None, :].astype(np.int32) - cores[None, None]) ** 2).sum(3)
    idx = d.argmin(2) + 1
    return np.where(alfa, idx, 0)


def encaixa(im, larg, alt, alto_alvo, largo_alvo, largo_max, base_y):
    """coloca a pose no quadro, com os pes em base_y, e contorna em 1 px"""
    rgb, alfa = reduz(im, alto_alvo, largo_alvo, largo_max)
    q = quantiza(rgb, alfa, BASE_JOG)
    g = np.zeros((alt, larg), dtype=np.int32)
    nh, nw = q.shape
    x = round((larg - nw) / 2)
    y = base_y - nh
    g[y:y + nh, x:x + nw] = q
    m = g > 0
    g[ndi.binary_dilation(m, np.ones((3, 3), bool)) & ~m] = 1
    return g


def acha(nome):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        p = os.path.join(FONTES, nome + ext)
        if os.path.exists(p):
            return p
    raise SystemExit(f'folha {nome} nao encontrada em {FONTES}')


def quadros(nome):
    """16 quadros 32x64 (o 5 e deitado 64x32, devolvido como duas metades)"""
    if nome == 'dave':
        # Dave e mais extravagante: parada/andado/socos/final vem da folha
        # dave-soco (final de bracos abertos); as acoes de show vem de dave-show
        soco = celulas(os.path.join(FONTES, 'dave-soco.jpg'), 4, 2)
        show = celulas(os.path.join(FONTES, 'dave-show.jpg'), 4, 2)
        poses = list(soco[:5]) + [None, soco[5], soco[6]] + list(show)
        deit = componente(os.path.join(FONTES, 'dave-soco.jpg'), (890, 900))
        if deit is None:
            deit = deitado(os.path.join(FONTES, 'dave-piloto.jpg'), (384, 768))
    else:
        poses = folha_4x4(nome) if nome in ('martin', 'alan') else celulas(acha(nome), 4, 4)
        deit = deitado(acha(nome), (768, 768))
    if deit is not None:
        poses[5] = deit
    saida = []
    for i, p in enumerate(poses):
        if p is None:
            raise SystemExit(f'{nome}: quadro {i} ({QUADROS[i]}) nao encontrado')
        if i == 5:
            alto = min(28, alto_na_escala(p, poses[0]))
            if nome == 'dave':
                alto = 22       # na folha dele o caido foi desenhado menor que o resto
            saida.append((encaixa(p, 64, 32, alto, 60, 60, 30), True))
        else:
            na_escala = (15,) if nome == 'dave' else (9, 15)      # agachado e voadora
            alto = alto_na_escala(p, poses[0]) if i in na_escala else 57
            saida.append((encaixa(p, 32, 64, alto, 30, 30, 62), False))
    return saida


def previa(tudo, caminho, zoom=2):
    """uma linha por heroi, 16 quadros; o caido ocupa 64 px de largura"""
    passo, w, h = 66, 16 * 66 + 2, len(tudo) * 68 + 2
    out = Image.new('RGB', (w, h), (28, 28, 38))
    for li, (nome, qs) in enumerate(tudo.items()):
        for k, (g, deit) in enumerate(qs):
            x0 = 2 + k * passo
            y0 = 2 + li * 68
            if deit:
                for y in range(32):
                    for x in range(64):
                        if g[y, x]:
                            out.putpixel((x0 + x, y0 + y + 32), BASE_JOG[g[y, x]])
            else:
                for y in range(64):
                    for x in range(32):
                        if g[y, x]:
                            out.putpixel((x0 + x, y0 + y), BASE_JOG[g[y, x]])
        for x in range(0, 32):
            out.putpixel((2 + x, y0 + 64), (90, 90, 110))
    out.resize((w * zoom, h * zoom), Image.NEAREST).save(caminho)
    return caminho


def blocos(lista):
    """mesma estrutura de art/lutadores.py: 32x32 em 16 tiles, 4 blocos por linha"""
    def tile4(g, x0, y0):
        out = bytearray()
        for pl in (0, 2):
            for y in range(8):
                for b in (pl, pl + 1):
                    out.append(sum(((int(g[y0 + y][x0 + x]) >> b) & 1) << (7 - x) for x in range(8)))
        return bytes(out)
    n = (len(lista) + 3) // 4 * 64
    tiles = [bytes(32)] * n
    for b, (g, x0, y0) in enumerate(lista):
        for ty in range(4):
            for tx in range(4):
                tiles[(b // 4) * 64 + ty * 16 + (b % 4) * 4 + tx] = tile4(g, x0 + tx * 8, y0 + ty * 8)
    return b''.join(tiles)


def grava(nome, qs):
    lista = []
    for g, deit in qs:
        if deit:
            lista += [(g, 0, 0), (g, 32, 0)]
        else:
            lista += [(g, 0, 0), (g, 0, 32)]
    dados = blocos(lista)
    os.makedirs(SAIDA, exist_ok=True)
    caminho = os.path.join(SAIDA, f'luta_{nome}.bin')
    open(caminho, 'wb').write(dados)
    return caminho, len(dados)


def aceno():
    qs = celulas(os.path.join(FONTES, 'vince-aceno.png'), 2, 1)
    return [(encaixa(p, 32, 64, 57, 30, 30, 62), False) for p in qs]


def pal_bin(cores):
    import struct
    q = [(r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in cores]
    return struct.pack('<16H', *(q + [0] * (16 - len(q))))


def main():
    tudo = {}
    for nome in ('dave', 'martin', 'fletch', 'alan', 'vince'):
        tudo[nome] = quadros(nome)
        print(nome, 'ok')
    tudo['vince_aceno'] = aceno()
    os.makedirs(SAIDA, exist_ok=True)
    print(previa(tudo, os.path.join(SAIDA, 'previa_herois.png')))
    if '--gravar' in sys.argv:
        for nome, qs in tudo.items():
            alvo = 'aceno' if nome == 'vince_aceno' else nome
            print(*grava(alvo, qs))
        open(os.path.join(SAIDA, 'luta_jog_pal.bin'), 'wb').write(pal_bin(BASE_JOG))
        print('luta_jog_pal.bin', 32)


if __name__ == '__main__':
    main()
