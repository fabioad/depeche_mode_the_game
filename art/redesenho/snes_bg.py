#!/usr/bin/env python3
"""snes_bg.py - converte um cenario (BG1 RGBA 3072x224 + BG2 512x224) para o formato
do motor: 7 paletas de 15 cores (a 1 fica livre para o placar) e ate 832 tiles 8x8.

Primeiro escolhe as paletas olhando os tiles inteiros (nao cores soltas); depois, se
sobram tiles, troca os menos usados pelos mais parecidos. O resto continua nitido.
"""
import struct
import numpy as np

SLOTS = [0, 2, 3, 4, 5, 6, 7]
TETO = 832
LETRA = 250                                          # alfa que marca os tiles com texto, os ultimos a serem trocados
PESO = np.array([0.55, 0.77, 0.35], np.float32)      # o olho ve mais o verde


def _tiles(a):
    h, w = a.shape[0] // 8, a.shape[1] // 8
    return a.reshape(h, 8, w, 8, -1).transpose(0, 2, 1, 3, 4).reshape(h * w, 64, -1)


def _kmeans(p, w, k, it=14):
    """cores (pesadas) -> ate k cores; comeca pelas mais distantes"""
    u, inv = np.unique(p, axis=0, return_inverse=True)
    w = np.bincount(inv.ravel(), w)
    if len(u) <= k:
        return u
    c = [u[w.argmax()]]
    d = ((u - c[0]) ** 2).sum(1)
    for _ in range(k - 1):
        i = (d * np.sqrt(w)).argmax()
        c.append(u[i]); d = np.minimum(d, ((u - u[i]) ** 2).sum(1))
    c = np.array(c, np.float32)
    for _ in range(it):
        g = ((u[:, None] - c[None]) ** 2).sum(2).argmin(1)
        for i in range(k):
            m = g == i
            if m.any():
                c[i] = (u[m] * w[m, None]).sum(0) / w[m].sum()
    return c


def _erro(T, M, c):
    """erro por tile usando a paleta c, e os indices"""
    D = ((T[:, :, None] - c[None, None]) ** 2).sum(3)
    return (D.min(2) * M).sum(1), D.argmin(2)


def converte(bg1, bg2, cor0=(0, 0, 0), verbose=True, teto=TETO, slots=SLOTS):
    NP = len(slots)
    q = lambda a: np.minimum((a[..., :3].astype(int) + 4) >> 3, 31).astype(np.float32)
    A = np.concatenate([_tiles(bg1), _tiles(bg2)])
    T = q(A) * PESO
    M = (A[..., 3] > 127)
    T[~M] = 0
    chave = np.concatenate([T.reshape(len(T), -1), M], 1)
    _, ini, inv, cnt = np.unique(chave, axis=0, return_index=True, return_inverse=True, return_counts=True)
    inv = inv.ravel(); T, M = T[ini], M[ini]
    # o fundo quase sempre esta coberto: pesa menos na disputa por tiles
    n1 = bg1.shape[0] // 8 * (bg1.shape[1] // 8)
    cnt = np.bincount(inv, np.where(np.arange(len(A)) < n1, 1, .5))
    letra = np.bincount(inv, (A[..., 3] == LETRA).any(1)) > 0
    w = np.sqrt(cnt).astype(np.float32) * np.where(letra, 2, 1)
    cnt = cnt * np.where(letra, 40, 1)
    cheio = M.any(1)
    # ---- paletas
    n = M.sum(1).clip(1)
    med = T.sum(1) / n[:, None]
    C = _kmeans(med[cheio], w[cheio], NP)
    g = ((med[:, None] - C[None]) ** 2).sum(2).argmin(1)
    pals = [None] * NP
    for passo in range(16):
        for k in range(NP):
            m = (g == k) & cheio
            if not m.any():                  # paleta sem uso: fica com os piores tiles
                m = np.zeros(len(T), bool); m[(E.min(0) * w).argsort()[-12:]] = True
            mm = M[m]
            pals[k] = np.unique(np.rint(_kmeans(T[m][mm], np.repeat(w[m], 64).reshape(-1, 64)[mm], 15) / PESO).clip(0, 31), axis=0) * PESO
        E = np.stack([_erro(T, M, c)[0] for c in pals])
        novo = E.argmin(0)
        if (novo == g).all():
            break
        g = novo
    ind = np.zeros((len(T), 64), np.uint8)
    for k in range(NP):
        m = g == k
        if m.any():
            ind[m] = (_erro(T[m], M[m], pals[k])[1] + 1) * M[m]
    # ---- tiles iguais (contando espelhos)
    P = ind.reshape(-1, 8, 8)
    ori = np.stack([P, P[:, :, ::-1], P[:, ::-1], P[:, ::-1, ::-1]], 1).reshape(len(P), 4, 64)
    vistos, tile, flip, dados = {bytes(64): 0}, [], [], [np.zeros(64, np.uint8)]
    for i in range(len(P)):
        for f in range(4):
            b = ori[i, f].tobytes()
            if b in vistos:
                tile.append(vistos[b]); flip.append(f); break
        else:
            vistos[ori[i, 0].tobytes()] = len(dados)
            tile.append(len(dados)); flip.append(0); dados.append(ori[i, 0])
    tile, flip, pal = np.array(tile), np.array(flip), g.copy()
    unicos = len(dados)
    # ---- troca os menos importantes ate caber
    if unicos > teto:
        R = np.zeros((len(P), 64, 4), np.float32)          # como cada entrada aparece
        for i in range(len(P)):
            R[i, :, :3] = pals[pal[i]][np.maximum(ind[i], 1).astype(int) - 1] * M[i][:, None] if M[i].any() else 0
            R[i, :, 3] = M[i] * 24
        F = R.reshape(-1, 8, 8, 4)
        X = R.reshape(len(P), -1)
        D = None
        for f, Y in enumerate((F, F[:, :, ::-1], F[:, ::-1], F[:, ::-1, ::-1])):
            Y = Y.reshape(len(P), -1)
            d = (X * X).sum(1)[:, None] + (Y * Y).sum(1)[None] - 2 * X @ Y.T
            if D is None: D, Df = d, np.zeros(d.shape, np.uint8)
            else:
                m = d < D - 1e-3; D[m] = d[m]; Df[m] = f
        rep = np.array([np.nonzero(tile == t)[0][0] if (tile == t).any() else -1 for t in range(unicos)])
        c = np.zeros((len(P), unicos), np.float32); c[:, 0] = (X * X).sum(1)
        c[:, 1:] = D[:, rep[1:]]
        c = np.maximum(c, 0) * cnt[:, None]
        c[np.arange(len(P)), tile] = 0
        vivo = np.ones(unicos, bool); atual = tile.copy(); custo = c[np.arange(len(P)), atual].copy()
        while vivo.sum() > teto:
            # perda de apagar t: as entradas dele vao para o segundo melhor
            cv = np.where(vivo[None], c, np.inf); cv[np.arange(len(P)), atual] = np.inf
            s = cv.argmin(1); perda = np.bincount(atual, cv[np.arange(len(P)), s] - custo, minlength=unicos)
            perda[~vivo] = np.inf; perda[0] = np.inf
            # varios por volta, desde que nao dependam um do outro
            falta = int(vivo.sum() - teto); mudou = set()
            for t in perda.argsort()[:max(1, min(falta, 40))]:
                es = np.nonzero(atual == t)[0]
                if t in mudou or not vivo[s[es]].all(): continue
                for e in es:
                    atual[e] = s[e]; custo[e] = c[e, s[e]]; mudou.add(int(s[e]))
                vivo[t] = False
        nt = np.cumsum(vivo) - 1
        for i in np.nonzero(atual != tile)[0]:
            t = atual[i]
            if t == 0: flip[i] = 0
            else:
                r = rep[t]; f2 = Df[i, r]; flip[i] = f2 ^ flip[r]; pal[i] = pal[r]
        tile = nt[atual]; dados = [dados[t] for t in np.nonzero(vivo)[0]]
    ent = np.where(tile == 0, 0, tile | (flip << 14) | (np.array(slots)[pal] << 10)).astype(np.uint16)[inv]
    if verbose:
        print(f'  tiles {unicos} -> {len(dados)}, cores {[len(p) for p in pals]}')
    # ---- arquivos
    I = np.array(dados).reshape(-1, 8, 8)
    pic = np.zeros((len(I), 32), np.uint8)
    for b, o in ((0, 0), (1, 1), (2, 16), (3, 17)):
        pic[:, o:o + 16:2] = np.packbits((I >> b) & 1, axis=2)[:, :, 0]
    q15 = lambda c: int(c[0]) | int(c[1]) << 5 | int(c[2]) << 10
    pp = {slots[k]: np.rint(pals[k] / PESO) for k in range(NP)}
    z = q15([v >> 3 for v in cor0])
    palb = b''.join(struct.pack('<16H', z, *([q15(c) for c in pp.get(s, [])] + [0] * 15)[:15]) for s in range(8))
    return pic.tobytes(), palb, ent[:n1].reshape(bg1.shape[0] // 8, -1), ent[n1:].reshape(bg2.shape[0] // 8, -1)


def grava(base, bg1, bg2, cor0=(0, 0, 0), vertical=False, teto=TETO):
    pic, pal, m1, m2 = converte(bg1, bg2, cor0, teto=teto)
    assert len(pic) <= TETO * 32
    far = np.zeros((32, 64), np.uint16); far[32 - len(m2):] = m2      # o motor mostra o BG2 a partir da linha 32
    open(base + '.pic', 'wb').write(pic)
    open(base + '.pal', 'wb').write(pal)
    open(base + '.map', 'wb').write((m1 if vertical else m1.T).astype('<u2').tobytes())
    open(base + '.far', 'wb').write(np.concatenate([far[:, :32], far[:, 32:]]).astype('<u2').tobytes())
