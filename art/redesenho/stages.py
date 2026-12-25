#!/usr/bin/env python3
"""stages.py - monta os cenarios (BG1 3072x224 + BG2 512x224) a partir das fontes
geradas por IA em fontes/, com o chao limpo no rodape e <= 832 tiles unicos.

Pipeline: composicao -> linha do chao por trecho (escala o cenario ate y=144) ->
paleta mestre em 7 grupos de <=15 cores -> VQ de tiles 8x8 (dicionario de K tiles)
-> chao procedural alinhado aos tiles -> cenario_base.converte (tiles/paletas/mapas).
"""
import os
import sys
import shutil
import time
import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')
OUT = os.path.join(AQUI, 'out')
ART = os.path.normpath(os.path.join(AQUI, '..', '..', 'build_fiel', 'art'))
sys.path.insert(0, ART)

LARG, ALT = 3072, 224
PISO = 144          # primeira linha do chao (limpo dali para baixo)
TILE = 8
TETO = 832          # limite de tiles unicos (BG1 + BG2 + zero)


def _abre(nome):
    return Image.open(os.path.join(FONTES, nome)).convert('RGB')


def _esc(im, w, h=None):
    if h is None:
        h = round(im.size[1] * w / im.size[0])
    return im.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- composicao
def trechos(fase):
    """lista de (imagem na largura final, linha natural do chao nessa imagem);
    a parte acima da linha do chao e reescalada para 144 px."""
    if fase == 1:
        a = _esc(_abre('fase01-bairro.jpg'), 1024)
        b = _esc(_abre('fase01-loja-clube.jpg'), 2048)
        return [(a, round(a.size[1] * 150 / 224)), (b, round(b.size[1] * 162 / 224))]
    if fase == 2:
        im = _esc(_abre('fase02-mid.jpg'), LARG)
        return [(im, round(im.size[1] * 172 / 224))]
    if fase == 3:
        a = _esc(_abre('fase03-mid.png'), 1536)
        b = _esc(_abre('fase03-fim.jpg'), 1536)
        return [(a, round(a.size[1] * 168 / 224)), (b, round(b.size[1] * 172 / 224))]
    if fase == 4:
        src = _abre('fase04.png')
        W, H = src.size
        pw = W / 3.0
        fs = (160, 180, 180)
        out = []
        for i in range(3):
            p = src.crop((round(i * pw), 0, round((i + 1) * pw), H))
            p = _esc(p, 1024)
            out.append((p, round(p.size[1] * fs[i] / 224)))
        return out
    if fase == 5:
        im = _esc(_abre('fase05-novo.jpg'), LARG)
        return [(im, round(im.size[1] * 172 / 224))]
    if fase in FS_NOVAS:
        im = _esc(_abre(f'fase{fase:02d}-pan.jpg'), LARG)
        return [(im, round(im.size[1] * FS_NOVAS[fase]))]
    raise SystemExit('fase?')


def cenario(fase):
    """cenario 3072x144 (so a parte acima do chao), RGB uint8"""
    tela = Image.new('RGB', (LARG, PISO))
    x = 0
    for im, fs in trechos(fase):
        topo = im.crop((0, 0, im.size[0], fs))
        topo = topo.resize((im.size[0], PISO), Image.LANCZOS)
        tela.paste(topo, (x, 0))
        x += im.size[0]
    assert x == LARG, x
    return tela


# ------------------------------------------------------------ paleta/grupos
def paleta_grupos(im, n_total=90, grupos=7, cap=15, seed=3):
    """quantiza a imagem para n_total cores e reparte as cores em ate 7 grupos de
    <=15 cores (cada tile depois usa so as cores de um grupo = uma subpaleta)."""
    q = im.quantize(colors=n_total, method=Image.Quantize.MEDIANCUT,
                    dither=Image.Dither.NONE)
    idx = np.asarray(q).astype(np.int32)
    pal = np.array(q.getpalette()[:n_total * 3], dtype=np.int32).reshape(-1, 3)
    pal = (pal // 8) * 8
    n = len(pal)
    cnt = np.bincount(idx.ravel(), minlength=n).astype(np.float64)
    usados = cnt > 0
    P = pal[usados].astype(np.float64)
    w = cnt[usados]
    m = len(P)
    rng = np.random.default_rng(seed)
    C = [P[rng.choice(m, p=w / w.sum())]]
    d2 = ((P - C[0]) ** 2).sum(1)
    for _ in range(1, grupos):
        C.append(P[rng.choice(m, p=w * d2 / (w * d2).sum())])
        d2 = np.minimum(d2, ((P - C[-1]) ** 2).sum(1))
    C = np.array(C)
    for _ in range(40):
        D = ((P[:, None, :] - C[None, :, :]) ** 2).sum(2)
        g = D.argmin(1)
        novo = C.copy()
        for k in range(grupos):
            if (g == k).any():
                novo[k] = (P[g == k] * w[g == k, None]).sum(0) / w[g == k].sum()
        if np.allclose(novo, C):
            break
        C = novo
    D = ((P[:, None, :] - C[None, :, :]) ** 2).sum(2)
    g = D.argmin(1).copy()
    for _ in range(400):
        cont = np.bincount(g, minlength=grupos)
        if cont.max() <= cap:
            break
        k = int(cont.argmax())
        membros = np.where(g == k)[0]
        melhor = None
        for i in membros:
            for k2 in range(grupos):
                if k2 == k or cont[k2] >= cap:
                    continue
                perda = D[i, k2] - D[i, k]
                if melhor is None or perda < melhor[0]:
                    melhor = (perda, i, k2)
        g[melhor[1]] = melhor[2]
    cont = np.bincount(g, minlength=grupos)
    assert cont.max() <= cap and cont.sum() == m
    pal_usada = pal[usados]
    cor_grupo = np.zeros(n, dtype=np.int32)
    cor_grupo[usados] = g
    pal_grupo = [pal_usada[g == k] for k in range(grupos)]
    return idx, pal, cor_grupo, pal_grupo


def aplica_grupos(im, idx, pal, cor_grupo, pal_grupo, verbose=True):
    """cada tile 8x8 fica so com as cores de um grupo (o majoritario do tile)"""
    H, W = idx.shape
    rgb = pal[idx].astype(np.uint8)
    gr = cor_grupo[idx]
    ty, tx = H // TILE, W // TILE
    gt = gr.reshape(ty, TILE, tx, TILE).transpose(0, 2, 1, 3).reshape(ty * tx, TILE * TILE)
    votos = np.zeros((ty * tx, len(pal_grupo)), dtype=np.int32)
    for k in range(len(pal_grupo)):
        votos[:, k] = (gt == k).sum(1)
    tile_g = votos.argmax(1)
    out = rgb.copy()
    for k, palk in enumerate(pal_grupo):
        alvo = tile_g == k
        if not alvo.any() or len(palk) == 0:
            continue
        ys, xs = np.divmod(np.where(alvo)[0], tx)
        m = np.zeros((ty, tx), dtype=bool)
        m[ys, xs] = True
        pm = np.repeat(np.repeat(m, TILE, axis=0), TILE, axis=1)
        sub = out[pm].astype(np.int32)
        d = ((sub[:, None, :] - palk[None, :, :].astype(np.int32)) ** 2).sum(2)
        out[pm] = palk[d.argmin(1)]
    if verbose:
        print('  grupos usados por tiles:', np.bincount(tile_g, minlength=len(pal_grupo)).tolist())
    return out, tile_g.reshape(ty, tx)


# ----------------------------------------------------------- VQ de tiles
def vq_tiles(img, K, seed=5, iters=28):
    """k-means dos tiles 8x8; devolve (centros Kx192 float, rotulo de cada tile)"""
    H, W, _ = img.shape
    ty, tx = H // TILE, W // TILE
    T = img.reshape(ty, TILE, tx, TILE, 3).transpose(0, 2, 1, 3, 4).reshape(ty * tx, -1).astype(np.float32)
    N = len(T)
    K = min(K, N)
    rng = np.random.default_rng(seed)
    S = T[rng.choice(N, size=min(N, 3000), replace=False)]
    C = [S[rng.integers(len(S))]]
    d2 = ((S - C[0]) ** 2).sum(1)
    for _ in range(1, K):
        p = d2 / d2.sum() if d2.sum() > 0 else None
        C.append(S[rng.choice(len(S), p=p)])
        d2 = np.minimum(d2, ((S - C[-1]) ** 2).sum(1))
    C = np.array(C, dtype=np.float32)
    T2 = (T * T).sum(1)
    for it in range(iters):
        C2 = (C * C).sum(1)
        D = np.empty((N, K), dtype=np.float32)
        for a in range(0, N, 2048):
            D[a:a + 2048] = T2[a:a + 2048, None] - 2 * T[a:a + 2048] @ C.T + C2[None, :]
        lab = D.argmin(1)
        novo = C.copy()
        for k in range(K):
            m = lab == k
            if m.any():
                novo[k] = T[m].mean(0)
            else:
                i = int(D[np.arange(N), lab].argmax())
                novo[k] = T[i]
        if np.abs(novo - C).max() < 0.01:
            break
        C = novo
    C2 = (C * C).sum(1)
    D = np.empty((N, K), dtype=np.float32)
    for a in range(0, N, 2048):
        D[a:a + 2048] = T2[a:a + 2048, None] - 2 * T[a:a + 2048] @ C.T + C2[None, :]
    lab = D.argmin(1)
    return C, lab


def quantiza_centros(centros, tg, pal_grupo, lab):
    """cada centro recebe o grupo majoritario dos tiles que ele representa e e
    re-quantizado nas cores dessa subpaleta."""
    res = np.zeros_like(centros)
    tgr = tg.ravel()
    for k in range(len(centros)):
        m = lab == k
        if not m.any():
            res[k] = centros[k]
            continue
        g = np.bincount(tgr[m], minlength=len(pal_grupo)).argmax()
        pk = pal_grupo[g].astype(np.float32)
        c = centros[k].reshape(-1, 3)
        d = ((c[:, None, :] - pk[None, :, :]) ** 2).sum(2)
        res[k] = pk[d.argmin(1)].reshape(-1)
    return res


def remonta(centros_q, lab, ty, tx):
    R = centros_q[lab].reshape(ty, tx, TILE, TILE, 3).transpose(0, 2, 1, 3, 4).reshape(ty * TILE, tx * TILE, 3)
    return np.clip(R + 0.5, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------- chao
def _art(s):
    """8 strings de 8 chars -> array 8x8 de chars"""
    linhas = [l for l in s.strip().split('\n')]
    assert len(linhas) == 8 and all(len(l.strip()) == 8 for l in linhas), linhas
    return np.array([list(l.strip()) for l in linhas])


def _paleta_chao(pal_grupo, cores):
    """escolhe o grupo que melhor cobre as cores do chao e mapeia cada cor para
    a cor mais proxima desse grupo. Devolve (dict char->rgb, idx do grupo)."""
    todos = np.concatenate([g for g in pal_grupo if len(g)]).astype(np.int32)
    melhor = None
    for gi, g in enumerate(pal_grupo):
        if len(g) == 0:
            continue
        tot = 0.0
        for c in cores.values():
            d = ((g.astype(np.int32) - np.array(c, dtype=np.int32)) ** 2).sum(1).min()
            tot += float(d)
        if melhor is None or tot < melhor[0]:
            melhor = (tot, gi)
    gi = melhor[1]
    g = pal_grupo[gi].astype(np.int32)
    mapa = {}
    for k, c in cores.items():
        d = ((g - np.array(c, dtype=np.int32)) ** 2).sum(1)
        mapa[k] = tuple(int(v) for v in g[d.argmin()])
    return mapa, gi


def _rgb_tile(art, mapa):
    t = np.zeros((8, 8, 3), dtype=np.uint8)
    for y in range(8):
        for x in range(8):
            t[y, x] = mapa[art[y, x]]
    return t


def faz_chao(fase, pal_grupo):
    """tiles do chao (10 linhas de tiles, 384 colunas). Devolve (dict nome->tile RGB,
    lista 10x384 de nomes)."""
    if fase >= 6:
        return _chao_novo(fase, pal_grupo)
    if fase == 1:
        cores = dict(a=(212, 202, 180), b=(168, 160, 146), c=(112, 108, 112),
                     d=(86, 88, 100), l=(102, 104, 116), k=(68, 70, 82), m=(140, 104, 74))
        art = {
            'calcada': """
aaaaaaam
aaaaaaam
aaaaaaam
aaaaaaam
aaaaaaam
bbbbbbmb
bbbbbbmb
cccccccc""",
            'guia': """
bbbbbbbb
abbbbbbb
abbbbbbb
bbbbbbbb
bbbbbbbb
cbbbbbbb
cccccccc
cccccccc""",
            'asfalto': """
dddddddd
dddddddd
ddlddddd
dddddddd
ddddkddd
dddddddd
dddddddl
dddddddd""",
            'junta': """
cddddddd
dddddddd
dddddddd
dddddlkd
dddddddd
dddddddd
dddddddd
ddkddddd""",
            'asfalto2': """
dddddddd
ddkddddd
dddddddd
dddddddd
ddlddddd
dddddddd
dddddddd
dddddkdd""",
        }
        mapa_idx = {
            'calcada': """
aaaaaaaa
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
bbaaaaaa
bbbbbbbb
cccccccc""",
        }
        # mapa de tiles: 10 linhas x 384 colunas
        rows = []
        rows.append(['calcada'] * 384)
        rows.append(['guia'] * 384)
        for r in range(2, 10):
            lin = []
            for c in range(384):
                if c % 8 == 0:
                    lin.append('junta')
                else:
                    lin.append(['asfalto', 'asfalto2', 'asfalto'][(c + r * 2) % 3])
            rows.append(lin)
    elif fase == 2:
        cores = dict(a=(214, 184, 136), b=(178, 144, 100), c=(128, 100, 66),
                     d=(190, 158, 112), e=(156, 124, 84), f=(104, 82, 56))
        art = {
            'rodape': """
ffffffff
cccccccc
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
bbbbbbbb
cccccccc""",
            'tabua': """
bbbbbbbb
dddddddd
dddddddd
ddeedddd
dddddddd
bbbbbbbb
cccccccc
dddddddd""",
            'piso': """
dddddddd
dddddddd
ddeedddd
dddddddd
dddddddd
bbbbbbbb
dddddddd
dddddddd""",
            'piso2': """
dddddddd
ddeedddd
dddddddd
dddddddd
bbbbbbbb
dddddddd
dddddddd
ddeedddd""",
            'piso3': """
dddddddd
dddddddd
dddddddd
ddeedddd
bbbbbbbb
dddddddd
ddeedddd
dddddddd""",
        }
        rows = [['rodape'] * 384, ['tabua'] * 384]
        for r in range(2, 10):
            lin = []
            for c in range(384):
                if c % 6 == 0:
                    lin.append('piso2')
                elif c % 6 == 3:
                    lin.append('piso3')
                else:
                    lin.append('piso')
            rows.append(lin)
    elif fase == 3:
        cores = dict(a=(240, 212, 156), b=(222, 178, 114), c=(188, 140, 82),
                     d=(244, 228, 186), e=(206, 158, 96), f=(164, 118, 68))
        art = {
            'borda': """
dddddddd
dddddddd
dddddddd
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc""",
            'faixa': """
bbbbbbbb
bbbbbbbb
aabbbbbb
bbbbbbbb
bbbbbbbb
cbbbbbbb
bbbbbbbb
cccccccc""",
            'areia': """
eeeeeeee
eeeeeeee
eebeeeee
eeeeeeee
eeeeeeee
eeeeeebe
eeeeeeee
ebeebeee""",
            'areia2': """
eeeeeeee
ebeeeeee
eeeeeeee
eeeeeeee
eeebeeee
eeeeeeee
eeeeeeee
beeeeeee""",
            'junta': """
cbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbab
bbbbbbbb
bbbbbbbb
bbbbbbbb""",
        }
        rows = [['borda'] * 384, ['faixa'] * 384]
        for r in range(2, 10):
            lin = []
            for c in range(384):
                if c % 8 == 4 and r == 2:
                    lin.append('junta')
                else:
                    lin.append(['areia', 'areia2'][(c * 3 + r) % 2 if c % 3 else 0])
            rows.append(lin)
    elif fase == 4:
        cores = dict(a=(122, 140, 160), b=(88, 102, 122), c=(56, 68, 86),
                     d=(76, 90, 110), e=(104, 120, 140), f=(40, 50, 66), r=(156, 92, 62))
        art = {
            'borda': """
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc
cccccccc
ffffffff
cccccccc""",
            'placa': """
eeeeeeee
ebbbbbbb
ebbbbbbb
ebbbbbbb
ebbbbbbb
ebbbbbbb
ebbbbbbb
bbbbbbbb""",
            'aco': """
dddddddd
ddeddddd
dddddddd
dddddddd
dddddddd
dddddddd
dddddddd
dddddddd""",
            'aco2': """
dddddddd
dddddddd
dddddddd
ddddrddd
dddddddd
dddddddd
dddedddd
dddddddd""",
            'solda': """
fdbbbbbb
ddbbbbbb
ddbbbbbb
ddbbbbbb
ddbbbbbb
ddbbbbbb
ddbbbbbb
ddbbbbrb""",
        }
        rows = [['borda'] * 384, ['placa'] * 384]
        for r in range(2, 10):
            lin = []
            for c in range(384):
                if c % 6 == 0:
                    lin.append('solda')
                elif c % 3 == 0:
                    lin.append('aco2')
                else:
                    lin.append('aco')
            rows.append(lin)
    elif fase == 5:
        cores = dict(a=(104, 86, 132), b=(76, 62, 98), c=(50, 40, 70),
                     d=(86, 70, 112), e=(116, 98, 144), f=(64, 50, 86))
        art = {
            'rodape': """
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc
bbbbbbbb
bbbbbbbb
cccccccc""",
            'xad1': """
cccccccc
cddddddd
cddddddd
cddddddd
cddddddd
cddddddd
cddddddd
cddddddd""",
            'xad2': """
dddddddc
dddddddc
dddddddc
dddddedc
dddddddc
dedddddc
dddddddc
dddddddc""",
            'piso': """
dddddddd
dddddddd
ddeddddd
dddddddd
dddddddd
dddedddd
dddddddd
dddddddd""",
            'piso2': """
dddddddd
dddedddd
dddddddd
dddddddd
dddddddd
dddddddd
dddddddd
dddddedd""",
        }
        rows = [['rodape'] * 384, ['xad1'] * 384]
        for r in range(2, 10):
            lin = []
            for c in range(384):
                if (c + r) % 2 == 0:
                    lin.append('xad2')
                else:
                    lin.append(['piso', 'piso2'][(c + r) % 4 == 1])
            rows.append(lin)
    else:
        raise SystemExit('fase?')
    mapa, gi = _paleta_chao(pal_grupo, cores)
    tiles = {k: _rgb_tile(_art(s), mapa) for k, s in art.items()}
    return tiles, rows


# -------------------------------------------- chao das fases 06..24 (novas)
# fracao da altura da fonte (4:1) onde comeca o chao a cortar
FS_NOVAS = {f: 0.74 for f in range(6, 25)}


def _st_calcada(cores):
    art = {
        'calcada': """
aaaaaaam
aaaaaaam
aaaaaaam
aaaaaaam
aaaaaaam
bbbbbbmb
bbbbbbmb
cccccccc""",
        'guia': """
bbbbbbbb
abbbbbbb
abbbbbbb
bbbbbbbb
bbbbbbbb
cbbbbbbb
cccccccc
cccccccc""",
        'asfalto': """
dddddddd
dddddddd
ddlddddd
dddddddd
ddddkddd
dddddddd
dddddddl
dddddddd""",
        'junta': """
cddddddd
dddddddd
dddddddd
dddddlkd
dddddddd
dddddddd
dddddddd
ddkddddd""",
        'asfalto2': """
dddddddd
ddkddddd
dddddddd
dddddddd
ddlddddd
dddddddd
dddddddd
ddddkddd""",
    }
    rows = [['calcada'] * 384, ['guia'] * 384]
    for r in range(2, 10):
        lin = []
        for c in range(384):
            if c % 8 == 0:
                lin.append('junta')
            else:
                lin.append(['asfalto', 'asfalto2', 'asfalto'][(c + r * 2) % 3])
        rows.append(lin)
    return art, rows


def _st_madeira(cores):
    art = {
        'rodape': """
ffffffff
cccccccc
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
bbbbbbbb
cccccccc""",
        'tabua': """
bbbbbbbb
dddddddd
dddddddd
ddeedddd
dddddddd
bbbbbbbb
cccccccc
dddddddd""",
        'piso': """
dddddddd
dddddddd
ddeedddd
dddddddd
dddddddd
bbbbbbbb
dddddddd
dddddddd""",
        'piso2': """
dddddddd
ddeedddd
dddddddd
dddddddd
bbbbbbbb
dddddddd
dddddddd
ddeedddd""",
        'piso3': """
dddddddd
dddddddd
dddddddd
ddeedddd
bbbbbbbb
dddddddd
ddeedddd
dddddddd""",
    }
    rows = [['rodape'] * 384, ['tabua'] * 384]
    for r in range(2, 10):
        lin = []
        for c in range(384):
            if c % 6 == 0:
                lin.append('piso2')
            elif c % 6 == 3:
                lin.append('piso3')
            else:
                lin.append('piso')
        rows.append(lin)
    return art, rows


def _st_xadrez(cores):
    art = {
        'rodape': """
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc
bbbbbbbb
bbbbbbbb
cccccccc""",
        'claro': """
eeeeeeee
eeeeeeee
eeefeeee
eeeeeeee
eeeeeeee
efeeeeee
eeeeeeee
eeeeeeee""",
        'escuro': """
dddddddd
dddddddd
dddcdddd
dddddddd
dddddddd
ddcddddd
dddddddd
dddddddd""",
    }
    rows = [['rodape'] * 384]
    for r in range(1, 10):
        lin = []
        for c in range(384):
            lin.append('claro' if (c + r) % 2 == 0 else 'escuro')
        rows.append(lin)
    return art, rows


def _st_terra(cores):
    art = {
        'borda': """
aaaaaaaa
abbbbbbb
bbbbbbbb
cbbbbbbb
ccdddddd
dddddddd
dddddddd
dddddddd""",
        'chao': """
dddddddd
dddddddd
ddeddddd
dddddddd
ddddfdfd
dddddddd
dddddddd
dfdddddd""",
        'chao2': """
dddddddd
ddfddddd
dddddddd
dddddedd
dddddddd
dddddddd
dedddddd
dddddddd""",
        'chao3': """
dddddddd
dddddddd
ddddfddd
dddddddd
ddeddddd
dddddddf
dddddddd
dddddddd""",
        'pedra': """
dddddddd
dddddddd
dddfeddd
ddfeeddd
ddfedddd
ddeddddd
dddddddd
dddddddd""",
    }
    rows = [['borda'] * 384]
    for r in range(1, 10):
        lin = []
        for c in range(384):
            if c % 11 == 5 and r % 3 == 1:
                lin.append('pedra')
            else:
                lin.append(['chao', 'chao2', 'chao', 'chao3'][(c * 2 + r * 3) % 4])
        rows.append(lin)
    return art, rows


def _st_lajota(cores):
    art = {
        'borda': """
aaaaaaaa
abbbbbbb
bbbbbbbb
bbbbbbbb
bbcccccc
bbcddddd
ccdddddd
dddddddd""",
        'placaA': """
cbbbbbbb
bbbbbbbb
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd""",
        'placaB': """
cbbbbbbb
bbbbbbbb
dddddddd
dddddddd
dddddddd
dddddddd
dddddddd
dddddddd""",
        'placaC': """
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd
cbdddddd""",
        'placaD': """
dddddddd
dddddddd
ddeddddd
dddddddd
dddddddd
dddddddf
dddddddd
dddddddd""",
        'placaE': """
dddddddd
dddddddd
dddddddd
dddfdddd
dddddddd
dddddedd
dddddddd
dddddddd""",
    }
    rows = [['borda'] * 384]
    for r in range(1, 10):
        lin = []
        for c in range(384):
            if r % 2 == 1 and c % 4 == 0:
                lin.append('placaA')
            elif r % 2 == 1:
                lin.append('placaB')
            elif c % 4 == 0:
                lin.append('placaC')
            else:
                lin.append(['placaD', 'placaE'][(c + r) % 2])
        rows.append(lin)
    return art, rows


def _st_grama(cores):
    art = {
        'borda': """
abaababa
babbbabb
cbccbccb
deeddeed
dddddddd
dddddddd
dddddddd
dddddddd""",
        'caminho': """
dddddddd
ddeddddd
dddddddd
dddddddf
dddddddd
dedddddd
ddddddfd
dddddddd""",
        'caminho2': """
dddddddd
dddfdddd
dddddddd
ddeddddd
dddddddd
dddddddf
dddddddd
dfdddddd""",
        'pedra': """
dddddddd
ddfedddd
dfeedddd
dfefdddd
ddffdddd
dddddddd
dddddddd
dddddddd""",
    }
    rows = [['borda'] * 384]
    for r in range(1, 10):
        lin = []
        for c in range(384):
            if c % 13 == 4 and r % 3 == 2:
                lin.append('pedra')
            else:
                lin.append(['caminho', 'caminho2', 'caminho'][(c * 3 + r * 2) % 3])
        rows.append(lin)
    return art, rows


def _st_pista(cores):
    art = {
        'borda': """
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc
dddddddd
dddddddd
dddddddd""",
        'pista': """
dddddddd
dddddddd
ddlddddd
dddddddd
ddddkddd
dddddddd
dddddddl
dddddddd""",
        'pista2': """
dddddddd
ddkddddd
dddddddd
dddddddd
ddlddddd
dddddddd
dddddddd
ddddkddd""",
        'junta': """
cddddddd
dddddddd
dddddddd
dddddlkd
dddddddd
dddddddd
dddddddd
ddkddddd""",
        'risco': """
dddddddd
dddddddd
mmmmmmmm
mmmmmmmm
dddddddd
dddddddd
dddddddd
dddddddd""",
    }
    rows = [['borda'] * 384]
    for r in range(1, 10):
        lin = []
        for c in range(384):
            if r == 4 and c % 4 in (1, 2):
                lin.append('risco')
            elif c % 9 == 0:
                lin.append('junta')
            else:
                lin.append(['pista', 'pista2', 'pista'][(c + r * 2) % 3])
        rows.append(lin)
    return art, rows


def _st_carpete(cores):
    art = {
        'rodape': """
ffffffff
cccccccc
aaaaaaaa
aaaaaaaa
bbbbbbbb
bbbbbbbb
cccccccc
dddddddd""",
        'faixa': """
cccccccc
aaaaaaaa
bbbbbbbb
cccccccc
dddddddd
dddddddd
dddddddd
dddddddd""",
        'tapete': """
dddeeddd
ddeaaedd
deabbaed
eabbbbae
eabbbbae
deabbaed
ddeaaedd
dddeeddd""",
        'tapete2': """
dddddddd
dddaaddd
ddabbadd
dabbbbad
dabbbbad
ddabbadd
dddaaddd
dddddddd""",
    }
    rows = [['rodape'] * 384, ['faixa'] * 384]
    for r in range(2, 10):
        lin = []
        for c in range(384):
            lin.append('tapete' if (c + r) % 2 == 0 else 'tapete2')
        rows.append(lin)
    return art, rows


_ESTILOS = {'calcada': _st_calcada, 'madeira': _st_madeira, 'xadrez': _st_xadrez,
            'terra': _st_terra, 'lajota': _st_lajota, 'grama': _st_grama,
            'pista': _st_pista, 'carpete': _st_carpete}

CHAO_NOVAS = {
    6: ('terra', dict(a=(150, 172, 196), b=(104, 124, 150), c=(62, 76, 102), d=(72, 80, 96),
                      e=(106, 114, 130), f=(48, 54, 70))),
    7: ('lajota', dict(a=(108, 128, 166), b=(70, 86, 122), c=(36, 44, 72), d=(58, 68, 96),
                       e=(84, 98, 128), f=(40, 48, 74))),
    8: ('madeira', dict(a=(176, 96, 84), b=(136, 66, 64), c=(84, 40, 48), d=(104, 52, 54),
                        e=(132, 68, 64), f=(58, 28, 38))),
    9: ('calcada', dict(a=(206, 206, 212), b=(158, 158, 166), c=(94, 94, 102), d=(52, 52, 60),
                        l=(72, 72, 82), k=(36, 36, 44), m=(118, 118, 126))),
    10: ('calcada', dict(a=(186, 184, 206), b=(142, 140, 170), c=(92, 90, 126), d=(68, 66, 100),
                         l=(92, 90, 124), k=(46, 46, 78), m=(108, 98, 134))),
    11: ('pista', dict(a=(240, 176, 124), b=(208, 132, 96), c=(136, 78, 74), d=(112, 86, 96),
                       l=(144, 112, 112), k=(78, 58, 72), m=(250, 220, 170))),
    12: ('terra', dict(a=(244, 218, 164), b=(224, 188, 124), c=(168, 126, 82), d=(222, 184, 120),
                       e=(244, 216, 160), f=(180, 136, 88))),
    13: ('grama', dict(a=(150, 170, 132), b=(96, 124, 96), c=(136, 108, 158), d=(142, 138, 132),
                       e=(170, 164, 154), f=(100, 96, 94))),
    14: ('terra', dict(a=(240, 204, 142), b=(212, 166, 104), c=(150, 104, 70), d=(210, 166, 106),
                       e=(242, 210, 152), f=(168, 120, 80))),
    15: ('lajota', dict(a=(196, 170, 226), b=(150, 124, 190), c=(78, 60, 122), d=(102, 80, 144),
                        e=(132, 108, 174), f=(64, 48, 104))),
    16: ('madeira', dict(a=(148, 144, 142), b=(110, 106, 106), c=(66, 64, 68), d=(86, 82, 84),
                         e=(110, 106, 106), f=(48, 46, 52))),
    17: ('carpete', dict(a=(232, 178, 96), b=(196, 84, 104), c=(92, 42, 64), d=(120, 52, 74),
                         e=(70, 34, 54), f=(44, 26, 42))),
    18: ('calcada', dict(a=(150, 160, 178), b=(112, 122, 146), c=(74, 84, 110), d=(44, 50, 74),
                         l=(62, 70, 96), k=(30, 36, 58), m=(88, 98, 126))),
    19: ('pista', dict(a=(126, 128, 164), b=(90, 92, 132), c=(54, 56, 98), d=(48, 50, 88),
                       l=(74, 76, 116), k=(34, 36, 68), m=(210, 212, 236))),
    20: ('xadrez', dict(a=(232, 188, 104), b=(170, 126, 72), c=(58, 38, 32), d=(86, 58, 44),
                        e=(116, 82, 54), f=(66, 46, 38))),
    21: ('calcada', dict(a=(184, 166, 148), b=(142, 124, 112), c=(92, 80, 80), d=(54, 52, 68),
                         l=(72, 70, 90), k=(36, 36, 52), m=(108, 90, 84))),
    22: ('xadrez', dict(a=(232, 232, 236), b=(150, 150, 158), c=(40, 40, 48), d=(66, 66, 74),
                        e=(176, 176, 184), f=(88, 88, 96))),
    23: ('terra', dict(a=(230, 150, 112), b=(196, 104, 78), c=(136, 64, 56), d=(190, 96, 72),
                       e=(226, 132, 96), f=(150, 72, 62))),
    24: ('lajota', dict(a=(216, 216, 218), b=(168, 168, 172), c=(112, 112, 118), d=(144, 144, 150),
                        e=(184, 184, 188), f=(100, 100, 106))),
}


def _chao_novo(fase, pal_grupo):
    estilo, cores = CHAO_NOVAS[fase]
    art, rows = _ESTILOS[estilo](cores)
    mapa, gi = _paleta_chao(pal_grupo, cores)
    tiles = {k: _rgb_tile(_art(s), mapa) for k, s in art.items()}
    return tiles, rows


def pinta_chao(tiles, rows):
    out = np.zeros((len(rows) * 8, LARG, 3), dtype=np.uint8)
    for r, lin in enumerate(rows):
        for c, nome in enumerate(lin):
            out[r * 8:(r + 1) * 8, c * 8:(c + 1) * 8] = tiles[nome]
    return out


# ------------------------------------------------------------------- BG2
def faz_bg2(fase, pal_grupo):
    """BG2 512x224 (64x28 tiles): faixas de ceu + silhueta + base, barato em tiles.
    Fica atras do BG1 (opaco), mas e um parallax valido."""
    ceus = {
        1: ((58, 96, 150), (92, 140, 186), (128, 176, 210), (40, 62, 104), (30, 44, 78)),
        2: ((120, 138, 150), (156, 170, 172), (190, 196, 186), (120, 96, 74), (86, 70, 56)),
        3: ((70, 172, 214), (120, 206, 232), (186, 232, 240), (224, 178, 112), (188, 140, 84)),
        4: ((42, 56, 76), (64, 82, 104), (92, 112, 134), (50, 64, 84), (36, 46, 64)),
        5: ((40, 30, 58), (62, 48, 84), (88, 70, 112), (50, 40, 70), (36, 28, 52)),
    }
    if fase in ceus:
        c1, c2, c3, c4, c5 = ceus[fase]
    else:
        cp = sorted([tuple(int(v) for v in c) for g in pal_grupo if len(g) for c in g],
                    key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])
        n = len(cp)
        c5, c4, c1, c2, c3 = cp[0], cp[n // 5], cp[n // 2], cp[(3 * n) // 4], cp[-1]
    cores = dict(s=c1, m=c2, l=c3, k=c4, b=c5, x=tuple(int(v * 0.7) for v in c3))
    # usa o grupo que melhor cobre
    mapa, _ = _paleta_chao(pal_grupo, cores)

    def T(s):
        return _rgb_tile(_art(s), mapa)

    ceu_a = T("""
ssssssss
ssssssss
ssssssss
ssssssss
ssssssss
ssssssss
ssmsssss
ssmsssss""")
    ceu_b = T("""
mmmmmmmm
mmmmmmmm
mmmmmmmm
mmmlmmmm
mmmmmmmm
mmmmmmmm
mmmmmmmm
mmmmmmmm""")
    ceu_c = T("""
llllllll
llllllll
llllllll
llllllll
llllllll
llllllll
llllllll
llllllll""")
    sil_a = T("""
kkkkkkkk
kkkkkkkk
kkkxkkkk
kkkkxkkk
kkkkkkkk
kkkkkkkk
kkkkkkkk
kkkkkkkk""")
    sil_b = T("""
kkkkkkkk
kkkkkkkk
kkkxkkkk
kkkkkkkk
kkkkkkkk
kxkkkkkk
kkkkkkkk
kkkkkkkk""")
    base = T("""
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb""")
    base2 = T("""
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbblll
bbbbbbbb
bbbbbbbb
bbbbbbbb
bbbbbbbb""")
    img = np.zeros((28 * 8, 512, 3), dtype=np.uint8)
    for ty in range(28):
        for tx in range(64):
            if ty < 3:
                t = ceu_a
            elif ty < 9:
                t = ceu_b
            elif ty < 12:
                t = ceu_c
            elif ty < 21:
                h = (tx * 37 + 11) % 7
                alto = 21 - (5 + (tx * 13) % 5)
                if ty >= alto:
                    t = sil_b if (h < 3) else sil_a
                else:
                    t = ceu_c if (h % 3) else ceu_b
            else:
                t = base2 if (tx % 5 == 0 and ty == 21) else base
            img[ty * 8:(ty + 1) * 8, tx * 8:(tx + 1) * 8] = t
    return img


# ------------------------------------------------------------------ montar
# ------------------------------------------------ plano duplo (fases 01..05)
# mesmas coordenadas de build_fiel/game/main.c (plat_x0/x1, bur_x0/x1)
from fases24 import PLAT, BUR, TIPO, TP_PL, TP_BU, TP_RUSH
ESC = 32

# paleta dedicada das plataformas/fosso por fase (7 cores; vira a 7a subpaleta e o
# cenario usa 6 grupos): L luz, D deck, S sombra, K escuro, G degrau, H brilho, x fosso
PLAT_PAL = {
    1: dict(L=(250, 224, 160), D=(196, 146, 92), S=(146, 98, 62), K=(56, 38, 34),
            G=(168, 160, 160), H=(220, 214, 210), x=(30, 20, 28)),
    2: dict(L=(250, 236, 200), D=(204, 160, 104), S=(150, 110, 76), K=(60, 48, 48),
            G=(120, 156, 156), H=(176, 204, 198), x=(28, 22, 26)),
    3: dict(L=(252, 236, 176), D=(214, 166, 104), S=(154, 108, 68), K=(76, 52, 46),
            G=(230, 218, 190), H=(252, 246, 222), x=(38, 26, 30)),
    4: dict(L=(196, 214, 236), D=(116, 138, 168), S=(74, 92, 120), K=(34, 44, 64),
            G=(92, 108, 138), H=(142, 160, 186), x=(18, 24, 38)),
    5: dict(L=(232, 198, 250), D=(132, 96, 180), S=(82, 60, 124), K=(38, 26, 64),
            G=(104, 84, 140), H=(150, 126, 184), x=(18, 10, 30)),
}

ART_PLAT = {
    'topo': """
LLLLLLLL
LLLLLLLL
LLLLLLLL
DDDDDDDD
DDDDDDDD
SSSSSSSS
SSSSSSSS
KKKKKKKK""",
    'frente': """
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD""",
    'painel': """
SDDDDDDD
SDDDDDDD
SDDDDDDD
SDDDDDDD
SDDDDDDD
SDDDDDDD
SDDDDDDD
SDDDDDDD""",
    'frente_base': """
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
DDDDDDDD
SSSSSSSS
SSSSSSSS
KKKKKKKK""",
    'base': """
SSSSSSSS
SSSSSSSS
KKKKKKKK
KKKKKKKK
KKKKKKKK
KKKKKKKK
KKKKKKKK
KKKKKKKK""",
    'degrau_top': """
HHHHHHHK
HHHHHHHK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK""",
    'degrau': """
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK
GGGGGGGK""",
    'mol_topo': """
LLLLLLLL
LLLLLLLL
LLLLLLLL
LLLLLLLL
LLLLLLLL
LLLLLLLL
KKKKKKKK
KKKKKKKK""",
    'mol_base': """
KKKKKKKK
KKKKKKKK
LLLLLLLL
LLLLLLLL
LLLLLLLL
LLLLLLLL
SSSSSSSS
SSSSSSSS""",
    'mol_lado': """
LLLLLLKK
LLLLLLKK
LLLLLLKK
LLLLLLKK
LLLLLLKK
LLLLLLKK
LLLLLLKK
LLLLLLKK""",
    'mol_lado_d': """
KKLLLLLL
KKLLLLLL
KKLLLLLL
KKLLLLLL
KKLLLLLL
KKLLLLLL
KKLLLLLL
KKLLLLLL""",
    'fosso': """
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx""",
    'fosso2': """
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
xxxxxxxx
KKKKKKKK
KKKKKKKK
KKKKKKKK""",
}


def _plat_pal(fase):
    """paleta das plataformas: as 5 primeiras fases tem cores escolhidas a mao;
    as fases 06-24 derivam da paleta do proprio chao (CHAO_NOVAS)"""
    if fase in PLAT_PAL:
        return PLAT_PAL[fase]
    c = CHAO_NOVAS[fase][1]
    L = c.get('a') or c['e']
    D = c['d']
    S = c.get('c') or c.get('f')
    K = c.get('k') or c.get('f') or c['c']
    G = c.get('b') or c.get('e') or c.get('l')
    H = c.get('e') or c.get('l') or c['a']
    x = tuple(int(v * 0.45) for v in K)
    return dict(L=L, D=D, S=S, K=K, G=G, H=H, x=x)


def _plataformas(fase, pal_grupo=None):
    """palcos elevados + escadas nas pontas + buraco, alinhados a grade de 8 px
    como o antigo plano_duplo de cenarios.py. Devolve (tiles, ops) com ops =
    lista de (tx, ty, nome) em tiles de 8 px no quadro 384x28."""
    tipo = TIPO[fase - 1]
    if tipo in (TP_BU, TP_RUSH):      # plano unico: sem palcos nem buraco
        return {}, []
    mapa = _plat_pal(fase)
    tiles = {k: _rgb_tile(_art(s), mapa) for k, s in ART_PLAT.items()}
    ops = []

    def rect(px, py, w, h, nome):
        for ty in range(py // 8, (py + h) // 8):
            for tx in range(px // 8, (px + w) // 8):
                ops.append((tx, ty, nome))

    a, b, c, d = PLAT[fase - 1]
    for x0, x1 in ((a, b), (c, d)):
        sx0 = x0 & ~7
        sx1 = (x1 + 7) & ~7
        w = sx1 - sx0
        for tx in range(sx0 // 8, sx1 // 8):
            col = tx - sx0 // 8
            ops.append((tx, 13, 'topo'))
            for ty in (14, 15, 16):
                ops.append((tx, ty, 'painel' if col % 3 == 0 else 'frente'))
            ops.append((tx, 17, 'frente_base'))
            ops.append((tx, 18, 'base'))
        # escadas: 4 colunas de 8 px de cada lado (topos 120/128/136/152, base 176)
        for s in range(4):
            tl = [152, 136, 128, 120][s]
            colx = (sx0 - ESC + s * 8) // 8
            for ty in range(tl // 8, 176 // 8):
                ops.append((colx, ty, 'degrau_top' if ty == tl // 8 else 'degrau'))
            tr = [120, 128, 136, 152][s]
            colx = (sx1 + s * 8) // 8
            for ty in range(tr // 8, 176 // 8):
                ops.append((colx, ty, 'degrau_top' if ty == tr // 8 else 'degrau'))
    if tipo == TP_PL:                 # PL: palcos sim, buraco nao
        return tiles, ops
    hx0, hx1 = BUR[fase - 1]
    c0 = hx0 & ~7
    c1 = (hx1 + 7) & ~7
    f0, f1 = c0 - 8, c1 + 8
    for tx in range(f0 // 8, f1 // 8):
        ops.append((tx, 17, 'mol_topo'))
        ops.append((tx, 21, 'mol_base'))
    for ty in (18, 19, 20):
        ops.append((f0 // 8, ty, 'mol_lado'))
        ops.append(((f1 - 8) // 8, ty, 'mol_lado_d'))
    for tx in range(c0 // 8, c1 // 8):
        for i, ty in enumerate((18, 19, 20)):
            ops.append((tx, ty, 'fosso2' if i == 2 else 'fosso'))
    return tiles, ops


def pinta_plataformas(img, tiles, ops):
    out = img.copy()
    for tx, ty, nome in ops:
        out[ty * 8:(ty + 1) * 8, tx * 8:(tx + 1) * 8] = tiles[nome]
    return out


def conta_plat(tiles):
    """tiles unicos da plataforma contando flip H/V (como cenario_base.converte)"""
    from cenario_base import _q
    seen = set()
    for t in tiles.values():
        a = np.array([int(_q(tuple(int(v) for v in px))) for px in t.reshape(-1, 3)],
                     dtype=np.int64).reshape(8, 8)
        alt = [a, a[:, ::-1], a[::-1], a[::-1, ::-1]]
        if any(bytes(x.astype(np.uint16)) in seen for x in alt):
            continue
        seen.add(bytes(a.astype(np.uint16)))
    return len(seen)


def monta_fase(fase, K_extra=None, verbose=True, gravar=False):
    t0 = time.time()
    im = cenario(fase)
    im_s = im.filter(ImageFilter.MedianFilter(3))
    grupos = 6    # 1 subpaleta fica para plataformas/fosso
    idx, pal, cor_grupo, pal_grupo = paleta_grupos(im_s, n_total=90, grupos=grupos)
    q, tg = aplica_grupos(im_s, idx, pal, cor_grupo, pal_grupo, verbose=verbose)
    if verbose:
        print('  paleta', len(pal), 'grupos', [len(p) for p in pal_grupo])
    tiles_chao, chao_rows = faz_chao(fase, pal_grupo)
    chao = pinta_chao(tiles_chao, chao_rows)
    bg2 = faz_bg2(fase, pal_grupo)
    # quantos tiles o chao/BG2 gastam (contando flip)
    from cenario_base import _q
    def conta(img):
        T = img.reshape(-1, 8, 8, 3).astype(np.int32)
        seen = set()
        for t in T:
            q5 = tuple(int(_q(v)) for v in t.reshape(-1, 3))
            a = np.array(q5, dtype=np.int64).reshape(8, 8)
            alt = [a, a[:, ::-1], a[::-1], a[::-1, ::-1]]
            if any(bytes(x.astype(np.uint16)) in seen for x in alt):
                continue
            seen.add(bytes(a.astype(np.uint16)))
        return len(seen)
    n_chao = conta(np.ascontiguousarray(chao).reshape(10, 8, 384, 8, 3).transpose(2, 0, 1, 3, 4).reshape(-1, 8, 8, 3))
    n_bg2 = conta(bg2.reshape(28, 8, 64, 8, 3).transpose(2, 0, 1, 3, 4).reshape(-1, 8, 8, 3))
    tiles_plat, ops_plat = _plataformas(fase, pal_grupo)
    n_plat = conta_plat(tiles_plat)
    orcamento = TETO - 1 - n_chao - n_bg2 - n_plat - 6   # -6 de margem
    if K_extra is not None:
        orcamento = K_extra
    if verbose:
        print('  chao', n_chao, 'tiles, bg2', n_bg2, 'tiles, plataformas', n_plat, 'tiles, K scenery', orcamento)
    C, lab = vq_tiles(q, orcamento)
    Cq = quantiza_centros(C, tg, pal_grupo, lab)
    ty, tx = PISO // TILE, LARG // TILE
    Rq = remonta(Cq, lab, ty, tx)
    if verbose:
        print('  rmse', round(float(((Rq.astype(float) - q) ** 2).mean()) ** .5, 2), '%.1fs' % (time.time() - t0))
    full = np.vstack([Rq, chao])
    if ops_plat:
        full = pinta_plataformas(full, tiles_plat, ops_plat)
    rgba = np.dstack([full, np.full(full.shape[:2], 255, dtype=np.uint8)])
    rgba2 = np.dstack([bg2, np.full(bg2.shape[:2], 255, dtype=np.uint8)])
    # converte
    from cenario_base import converte
    cor0 = tuple(int(v) for v in pal_grupo[0][0]) if len(pal_grupo[0]) else (0, 0, 0)
    nome = f'fase{fase:02d}'
    frente = Image.fromarray(rgba, 'RGBA')
    fundo = Image.fromarray(rgba2, 'RGBA')
    til, pl, m1, m2 = converte(nome, frente, fundo, cor0)
    if verbose:
        print(f'  {nome}: {len(til)//32} tiles finais, {len(m1)//56} colunas, {time.time()-t0:.1f}s')
    os.makedirs(OUT, exist_ok=True)
    for ext, data in (('pic', til), ('pal', pl), ('map', m1), ('far', m2)):
        open(os.path.join(OUT, f'{nome}.{ext}'), 'wb').write(data)
    prev = os.path.join(OUT, f'previa_{nome}.png')
    frente.save(prev)
    Image.fromarray(bg2).save(os.path.join(OUT, f'previa_{nome}_bg2.png'))
    return len(til) // 32


def grava(fase, dst=None):
    """copia faseXX.{pic,pal,map,far} para a copia de build (DM_BUILD ou
    /tmp/dm-build-path); build_fiel/ do repositorio nunca e tocado."""
    if dst is None:
        dst = os.environ.get('DM_BUILD')
        if not dst and os.path.exists('/tmp/dm-build-path'):
            dst = open('/tmp/dm-build-path').read().strip()
    if not dst:
        raise SystemExit('defina DM_BUILD=<copia da build> para copiar os arquivos')
    gfx = os.path.join(dst, 'game', 'gfx')
    if not os.path.isdir(gfx):
        raise SystemExit(f'{gfx} nao existe')
    for ext in ('pic', 'pal', 'map', 'far'):
        shutil.copyfile(os.path.join(OUT, f'fase{fase:02d}.{ext}'), os.path.join(gfx, f'fase{fase:02d}.{ext}'))
    print('copiado fase%02d -> %s' % (fase, gfx))


if __name__ == '__main__':
    args = sys.argv[1:]
    gravar_flag = '--gravar' in args
    fases = [int(a) for a in args if not a.startswith('--')] or [1, 2, 3, 4, 5]
    K_forcado = None
    for i in fases:
        # tenta com o orcamento automatico; se passar de 832, reduz e repete
        k = None
        for tent in range(8):
            try:
                n = monta_fase(i, K_extra=k)
                break
            except SystemExit as e:
                if 'passou de 832' not in str(e):
                    raise
                print('  !!', e, '- reduzindo o dicionario')
                k = (k or (TETO - 90)) - 14
        if gravar_flag and i <= 5:
            grava(i)
