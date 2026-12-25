#!/usr/bin/env python3
"""harmonia.py - notas longas mais graves, encorpadas e em acorde completo.

Uso: python3 tools/harmonia.py [--teste]            (na raiz do projeto)
Le    game/audio/soundbank.bnk (original, nunca alterado), com o laco de tools/laco_musicas.py
Grava game/audio/sbNN.bin                             (o que entra na ROM do jogo)
      soundtest_harmonia/audio/banco.bin e antigo.bin (ROM que compara novo e antigo)
Com --teste grava so os do soundtest. Depois rode tools/gera_sfx.py: os conjuntos de efeitos
dependem da memoria que cada musica deixa livre.

O defeito: as notas longas repetem um ciclo de onda curto em que os harmonicos de cima sao
mais fortes que a propria nota, entao soam uma ou duas oitavas acima e nao formam acorde.
A referencia (opening/video_corte.mp4) tem o contrario: baixo nas oitavas 1 e 2, tonica,
quinta, oitava e terca entre C3 e C5 e pouca coisa acima de 2 kHz.

  1. notas longas que tocam juntas passam para um pad novo (onda macia, coro, ataque suave)
     e descem de oitava em bloco quando estao acima do registro da referencia;
  2. as melodias dos instrumentos de notas longas mantem a nota e o ataque, com a onda
     refeita: fundamental na frente e agudos contidos;
  3. onde o acorde esta incompleto, canais livres tocam a terca, a quinta ou a tonica que
     faltam, sempre notas do acorde da musica e nunca a um semitom do que esta soando.

Baixo, bateria, frases curtas, andamento e ponto de repeticao ficam como estavam.
"""
import struct
import sys

import numpy as np

sys.path.insert(0, 'tools')
import dm_it_extract as D
from laco_musicas import com_laco

BASE, SEQ, PT, PI, PS = 0x1A00, 0x20, 0xE8, 0x168, 0x1E8
CORTA, SOLTA = 254, 255
BATERIA = {2, 3, 4, 7, 10, 13}                 # fontes sem altura
CICLO = {0: 160, 1: 48, 6: 192, 9: 80, 11: 32, 12: 96, 14: 48, 15: 64}  # amostras por ciclo
TETO = [0, -2, -5, -8, -12, -15, -18, -21, -25, -28]       # dB maximos por harmonico
LONGA = .60                                    # segundos
BATIDA = {7: 8, 11: 6}                         # linhas por tempo (as outras: 4)
NM = 24
BANCOS = 12                                    # de 32 KB, em game/audio/soundbank.asm


# ------------------------------------------------------------------ BRR
def _bloco(alvo, p1, p2, filtros):
    melhor = None
    for f in filtros:
        for r in range(1, 13):
            a, b, e, ns = p1, p2, 0., []
            for t in alvo:
                pr = (0, a * 15 >> 4, a * 61 - b * 30 >> 5, a * 115 - b * 52 >> 6)[f]
                n = int(round((t - pr) / (1 << r)))
                n = -8 if n < -8 else 7 if n > 7 else n
                v = (n << r) + pr
                if not -32000 < v < 32000:
                    e = 1e30
                    break
                ns.append(n & 15)
                e += (v - t) ** 2
                b, a = a, v
            if melhor is None or e < melhor[0]:
                melhor = (e, f, r, ns, a, b)
    return melhor


def brr(x, volta):
    """codifica com laco; o trecho repetido parte do estado em que ele mesmo termina"""
    x = np.asarray(x, float)
    assert len(x) % 16 == 0 and volta % 16 == 0
    nb, nv = len(x) // 16, volta // 16

    def trecho(a, b, p1, p2, primeiro):
        s = bytearray()
        for k in range(a, b):
            e, f, r, ns, p1, p2 = _bloco(x[k * 16:k * 16 + 16], p1, p2, (0,) if primeiro and k == a else (0, 1, 2, 3))
            s.append(r << 4 | f << 2 | 2 | (k == nb - 1))
            s += bytes(ns[i] << 4 | ns[i + 1] for i in range(0, 16, 2))
        return s, p1, p2

    ini, p1, p2 = trecho(0, nv, 0, 0, True)
    melhor = None
    for _ in range(3 if nb - nv > 60 else 10):
        s, q1, q2 = trecho(nv, nb, p1, p2, nv == 0)
        y, _ = D.brr_decode(bytes(ini + s * 6))              # como soa depois de varias voltas
        fim = np.array(y[-(nb - nv) * 16:], float)
        e = ((fim - x[volta:]) ** 2).mean()
        if melhor is None or e < melhor[0]:
            melhor = (e, s)
        p1, p2 = q1, q2
    return bytes(ini + melhor[1]), 10 * np.log10((x[volta:] ** 2).mean() / melhor[0])


# ------------------------------------------------------------------ timbres
def intensidade(ciclo, f0):
    """volume percebido (curva A) de uma onda periodica tocada em f0"""
    X = np.abs(np.fft.rfft(ciclo)) / len(ciclo) * 2
    f = np.arange(len(X)) * f0
    f2 = f ** 2 + 1e-9
    A = 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.26
    return np.sqrt(((X * A)[1:] ** 2).sum())


def soma(n, parciais, pico):
    """soma [(ciclos, ganho)] com as fases que deixam a onda mais cheia para o mesmo pico"""
    t = np.arange(n) / n * 2 * np.pi
    melhor = None
    for semente in range(400):
        r = np.random.RandomState(semente)
        x = sum(g * np.sin(c * t + r.rand() * 6.283) for c, g in parciais)
        a = np.abs(x).max()
        if melhor is None or a < melhor[0]:
            melhor = (a, x)
    return melhor[1] * pico / melhor[0]


def pad():
    """4096 amostras, 128 ciclos: tres vozes desafinadas em 13 centesimos (coro lento)"""
    return soma(4096, [(h * (128 + d), g * 10 ** (db / 20)) for d, g in ((0, 1), (1, .42), (-1, .42))
                       for h, db in enumerate((0, -3, -6, -10, -15, -20, -26, -32), 1)], 28000)


def pad_acorde(terca):
    """2048 amostras: tonica, quinta e terca uma oitava acima, na abertura do video, com coro.
    Devolve a onda e quantos ciclos da tonica ela tem."""
    erro = lambda c: max(abs(1200 * np.log2(round(c * 2 ** (s / 12)) / c / 2 ** (s / 12))) for s in (7, 12 + terca))
    c = min(range(60, 73), key=erro)
    ps = []
    for semi, g, hs in ((0, 1, 7), (7, .72, 5), (12 + terca, .62, 3)):
        k = round(c * 2 ** (semi / 12))
        for desl, gd in ((0, 1), (1, .3), (-1, .3)):
            for h, db in zip(range(1, hs + 1), (0, -4, -7, -12, -18, -24, -30)):
                ps.append((h * k + desl, g * gd * 10 ** (db / 20)))
    return soma(2048, ps, 28000), c, erro(c)


def macia(x, volta, ciclo):
    """mesma amostra com os harmonicos limitados pela curva TETO; o ataque original fica"""
    c = x[volta:volta + ciclo] if (len(x) - volta) >= ciclo else x[volta:]
    X = np.fft.rfft(c)
    X[0] = 0
    if ciclo == 160 and abs(X[1]) < .6 * abs(X[2]):          # laco de dois ciclos
        passo = 2
    else:
        passo = 1
    Y = np.zeros_like(X)
    fund = np.abs(X[passo])
    maior = np.abs(X).max()
    for k in range(passo, len(X), passo):
        h = k // passo
        a = abs(X[k]) / max(fund, .5 * maior)
        lim = 10 ** ((TETO[h - 1] if h <= len(TETO) else -36) / 20)
        if h == 1:
            a = 1
        Y[k] = min(a, lim) * np.exp(1j * np.angle(X[k]))
    y = np.fft.irfft(Y, len(c))
    pico = np.abs(x).max()
    y *= min(pico * 1.05, 27000) / np.abs(y).max()
    s = np.tile(y, len(x) // len(y) + 2)
    fase = volta % len(y)
    s = np.roll(np.tile(y, len(x) // len(y) + 2), fase)[:len(x)]
    # o ataque da original passa para a onda nova ao longo dos ultimos ciclos antes do laco
    m = min(volta, max(2 * len(y), volta // 2))
    g = np.ones(len(x))
    g[:volta - m] = 0
    g[volta - m:volta] = np.linspace(0, 1, m) if m else []
    return x * (1 - g) + s * g, y, c


# ------------------------------------------------------------------ modulos
class Modulo:
    def __init__(s, d, i):
        a, b = D.u16(d, 4 + 3 * i), d[6 + 3 * i]
        M, s.fontes = D.parse_module(d, 0, a, b)
        s.cab = bytearray(M[:0x268])
        seq = list(M[SEQ:SEQ + 200])
        seq = seq[:seq.index(255)]
        s.tam, s.seg, s.antes = [], M[2] * 2.5 / M[1], len(M)
        s.lin = []                                   # [{canal: [nota, inst, vol, cmd, par]}]
        for o in seq:
            rs, _ = D.pattern_rows(M, (M[PT + 64 + o] << 8 | M[PT + o]) - BASE)
            s.tam.append(len(rs))
            ult = {}
            for r in rs:
                cs = {}
                for c, _, b in r:
                    q, e = 1, [None] * 5
                    for bit, k in ((1, 0), (2, 1), (4, 2)):
                        if b[0] >> 4 & bit:
                            ult[c, k] = b[q]
                            q += 1
                        if b[0] & bit:
                            e[k] = ult[c, k]
                    if b[0] & 128:
                        e[3:5] = b[q:q + 2]
                    cs[c] = e
                s.lin.append(cs)

        def tab(t, tam):
            r = []
            for k in range(64):
                p = M[t + 64 + k] << 8 | M[t + k]
                if p in (0, 0xFFFF) or p < BASE:
                    break
                r.append(bytearray(M[p - BASE:p - BASE + tam(p - BASE)]))
            return r
        s.inst = tab(PI, lambda p: 5 + (3 + M[p + 4] if M[p + 4] else 0))
        s.amos = tab(PS, lambda p: 10)
        s.volta = next((e[4] for cs in s.lin for e in cs.values() if e[3] == 2), None)

    def fonte(s, inst):
        return s.fontes[s.amos[s.inst[inst - 1][1]][4]]

    def notas(s):
        """[[ini, fim, canal, nota, fonte, vol, inst]]"""
        cur, out = [None] * 8, []
        for l, cs in enumerate(s.lin):
            for c, e in cs.items():
                if e[0] is None:
                    continue
                if cur[c]:
                    cur[c][1] = l
                    out.append(cur[c])
                    cur[c] = None
                if e[0] < 254:
                    cur[c] = [l, None, c, e[0], s.fonte(e[1]), e[2], e[1]]
        for x in cur:
            if x:
                x[1] = len(s.lin)
                out.append(x)
        return sorted(out)

    def dados(s, curto=True):
        """curto: nota, instrumento e volume iguais aos ultimos do canal vao so na mascara"""
        b, seq, mapa, k = bytearray(s.cab), [], {}, 0
        for t in s.tam:
            p, ult = bytearray([t - 1]), {}
            for cs in s.lin[k:k + t]:
                cs = {c: e for c, e in cs.items() if any(v is not None for v in e)}
                p += bytes([255, sum(1 << c for c in cs)])
                for c in sorted(cs):
                    e = cs[c]
                    m = (e[0] is not None) | (e[1] is not None) * 2 | (e[2] is not None) * 4 | (e[3] is not None) * 8
                    tem = m
                    for bit, i in ((1, 0), (2, 1), (4, 2)):
                        if curto and m & bit and ult.get((c, i)) == e[i]:
                            tem &= ~bit
                        if m & bit:
                            ult[c, i] = e[i]
                    p.append(tem << 4 | m)
                    p += bytes(v for a, v in enumerate(e) if v is not None and tem >> min(a, 3) & 1)
            k += t
            seq.append(mapa.setdefault(bytes(p), len(mapa)))
        assert len(mapa) <= 64
        b[SEQ:SEQ + 200] = bytes(seq) + bytes([255] * (200 - len(seq)))
        for t, l in ((PT, list(mapa)), (PI, s.inst), (PS, s.amos)):
            b[t:t + 128] = bytes(128)
            for i, x in enumerate(l):
                b[t + i], b[t + 64 + i] = (len(b) + BASE) & 255, len(b) + BASE >> 8
                b += x
        return bytes(b) + bytes(len(b) & 1)


# ------------------------------------------------------------------ acordes
def acordes(N, k, W):
    """acorde maior ou menor de cada janela de W linhas (Viterbi) -> [(tonica, terca, certeza)]"""
    nw = (k + W - 1) // W
    C, B, g = np.zeros((nw, 12)), np.zeros((nw, 12)), np.zeros(12)
    for a, b, c, n, s, v, i in N:
        if s in BATERIA:
            continue
        b = min(b, a + (24 if s in (5, 11, 12, 14) else 10 ** 6))
        for w in range(a // W, min(nw, (b - 1) // W + 1)):
            C[w, n % 12] += (min(b, (w + 1) * W) - max(a, w * W)) * (v + 8) / 72
        g[n % 12] += b - a
    for w in range(nw):
        l = [(n, max(a, w * W), min(b, (w + 1) * W) - max(a, w * W)) for a, b, c, n, s, v, i in N
             if s not in BATERIA and a < (w + 1) * W and b > w * W and v > 4]
        if l:
            mi = min(x[0] for x in l)
            for n, a, q in l:
                if n <= mi + 11 and n < 57:
                    B[w, n % 12] += q * (1.5 if a < w * W + W // 4 else 1) * (2 if n == mi else 1)
    tom = max(range(12), key=lambda t: sum(g[(t + i) % 12] for i in (0, 2, 4, 5, 7, 9, 11)))
    esc = {(tom + i) % 12 for i in (0, 2, 4, 5, 7, 9, 11)}
    est = [(r, q) for r in range(12) for q in (3, 4)]
    S, dentro = np.zeros((nw, 24)), np.zeros((nw, 24))
    tot, Bt = C.sum(1) + 1e-6, B.sum(1) + 1e-6
    for j, (r, q) in enumerate(est):
        ch = [r, (r + q) % 12, (r + 7) % 12]
        fora = [p for p in range(12) if p not in ch]
        dentro[:, j] = C[:, ch].sum(1) / tot
        S[:, j] = (C[:, r] + .95 * C[:, ch[1]] + .9 * C[:, ch[2]] - .55 * C[:, fora].sum(1) + .25 * C[:, (r + 10) % 12]) / tot
        S[:, j] += .55 * B[:, r] / Bt + .12 * B[:, ch[2]] / Bt + .08 * B[:, ch[1]] / Bt
        S[:, j] += .12 * sum(p in esc for p in ch) - .36
        S[C.sum(1) < .5, j] = 0
    T, V, P = .35, S[0].copy(), []
    for w in range(1, nw):
        j = V.argmax()
        tr = np.where(V >= V[j] - T, np.arange(24), j)
        P.append(tr)
        V = V[tr] - T * (tr != np.arange(24)) + S[w]
    c = [int(V.argmax())]
    for tr in P[::-1]:
        c.append(int(tr[c[-1]]))
    c = c[::-1]
    return [(*est[j], dentro[w, j]) for w, j in enumerate(c)]


# ------------------------------------------------------------------ arranjo
def arranja(m, i, ganho, fsuave, fpad, faco):
    """muda o modulo m (musica i). ganho: {fonte: (vol do pad, vol da macia)}"""
    N, k, R = m.notas(), len(m.lin), LONGA / m.seg
    N0 = [list(n) for n in N]
    tonal = [n for n in N if n[4] in CICLO]
    longa = lambda n: n[1] - n[0] >= R
    parte = {}
    for j in {n[6] for n in tonal}:
        q = [n for n in tonal if n[6] == j]
        parte[j] = sum(n[1] - n[0] for n in q if longa(n)) / sum(n[1] - n[0] for n in q)

    # quem vira pad: notas longas que soam com outra longa ao menos metade do tempo
    cobre = np.zeros(k + 1, int)
    for n in tonal:
        if longa(n) and n[3] >= 48:
            cobre[n[0]:n[1]] += 1
    epad = [n for n in tonal if longa(n) and n[3] >= 48 and (cobre[n[0]:n[1]] >= 2).mean() >= .5]
    idp = {id(n) for n in epad}
    # frases do mesmo instrumento coladas em notas de pad (acordes mais curtos) acompanham
    for n in tonal:
        if id(n) not in idp and n[3] >= 48 and parte[n[6]] >= .6 and n[1] - n[0] >= R / 2:
            epad.append(n)
            idp.add(id(n))

    grave = {}
    # descida em bloco: grupos do mesmo instrumento separados por silencio
    ds = {'pad': len(epad), 'desceu': 0, 'macias': 0, 'novas': 0, 'trocas': 0, 'canal': 0, 'choque': 0, 'duvida': 0}
    for j in {n[6] for n in epad}:
        q, grupo, fim = sorted(n for n in epad if n[6] == j), [], None
        grupos = []
        for n in q:
            if fim is not None and n[0] > fim + 8:
                grupos.append(grupo)
                grupo = []
            grupo.append(n)
            fim = max(fim or 0, n[1])
        grupos.append(grupo)
        for g in grupos:
            med = np.average([n[3] for n in g], weights=[n[1] - n[0] for n in g])
            d = 0
            while med - d > 66:
                d += 12
            for n in g:
                x = n[3] - d
                while x > 74:
                    x -= 12
                while x < 48:
                    x += 12
                ds['desceu'] += x < n[3]
                grave[id(n)] = 1.3 if x < n[3] else 1            # o ouvido percebe menos o grave
                n[3] = x
    # instrumentos novos do modulo
    m.fontes = list(m.fontes)
    npad = len(m.inst) + 1
    m.amos.append(bytearray(struct.pack('<BBhBBBBBB', 64, 64, PB_PAD, len(m.fontes), 128, 0, 0, 0, 0)))
    m.fontes.append(fpad)
    env = [(20, 4), (64, 40), (52, 0)]
    nos = bytearray()
    for a, (y, t) in enumerate(env):
        nos += struct.pack('<BBh', y, t, round((env[a + 1][0] - y) * 256 / t) if t else 0)
    # sem o ponto de sustentacao (ultimo no) o driver apaga a nota quando o envelope acaba
    m.inst.append(bytearray([20, len(m.amos) - 1, 128, 32, len(nos), len(nos) - 4, 255, 255]) + nos)
    iaco = {}
    for t, (f, pb) in faco.items():
        x = bytearray(m.inst[-1])
        m.amos.append(bytearray(struct.pack('<BBhBBBBBB', 64, 64, pb, len(m.fontes), 128, 0, 0, 0, 0)))
        m.fontes.append(f)
        x[1] = len(m.amos) - 1
        m.inst.append(x)
        iaco[t] = len(m.inst)
    suave = {}

    def isuave(j):
        if j not in suave:
            f = m.fonte(j)
            a = bytearray(m.amos[m.inst[j - 1][1]])
            a[4] = len(m.fontes)
            m.fontes.append(fsuave[f])
            m.amos.append(a)
            x = bytearray(m.inst[j - 1])
            x[1] = len(m.amos) - 1
            m.inst.append(x)
            suave[j] = len(m.inst)
        return suave[j]

    vol = lambda v, g: max(1, min(64, int(round(v * g))))
    antes = {(a, c): nota for (a, b, c, nota, *_) in N0}
    for n in tonal:
        a, b, c, nota, f, v, j = n
        e = m.lin[a][c]
        if id(n) in idp:
            e[0], e[1], e[2] = nota, npad, vol(v, ganho[f][0] * grave[id(n)])
            if b < k and c in m.lin[b] and m.lin[b][c][0] == CORTA:
                m.lin[b][c][0] = SOLTA                          # termina soltando, nao cortando
            n[4], n[5], n[6] = -1, e[2], npad
        elif n[3] >= 48 and (longa(n) or parte[j] >= .15):
            e[1], e[2] = isuave(j), vol(v, ganho[f][1])
            n[5], n[6] = e[2], e[1]
            ds['macias'] += 1

    # notas que faltam no acorde
    W = BATIDA.get(i, 4) * 2
    A = acordes(N0, k, W)
    ocup = np.zeros((9, k + 1), bool)
    for a, b, c, n, s, v, j in N:
        if s in BATERIA:
            am = m.amos[m.inst[j - 1][1]]
            dur = DUR[s] / (8363 * 2 ** (struct.unpack('<h', am[2:4])[0] / 768) * 2 ** ((n - 60) / 12))
            b = min(b, a + int(dur / m.seg) + 1) if s != 7 else b
        ocup[c, a:b] = 1
    evento = np.zeros((8, k + 1), bool)
    trava = np.zeros((8, k + 1), bool)
    for l, cs in enumerate(m.lin):
        for c, e in cs.items():
            evento[c, l] = 1
            trava[c, l] = e[0] is None or e[0] < 254 or e[3] is not None
    sustenta = np.zeros(k + 1, bool)
    vmed = np.zeros(k + 1)
    for n in tonal:
        if longa(n) and n[3] >= 48:
            sustenta[n[0]:n[1]] = 1
            vmed[n[0]:n[1]] = np.maximum(vmed[n[0]:n[1]], n[5])
    melod = [n for n in N if n[4] not in BATERIA]
    corte = {k - 1, (m.volta or 0) * 64}
    prox = [57, 60, 53]
    a = 0
    while a < k - 1:
        if not sustenta[a]:
            a += 1
            continue
        b = a + 1
        while b < k - 1 and sustenta[b] and A[b // W][:2] == A[a // W][:2] and b not in corte:
            b += 1
        ini, a = a, b
        r, q, _ = A[ini // W]
        if (b - ini) * m.seg < .45 or np.mean([A[l // W][2] for l in range(ini, b)]) < .62:
            ds['duvida'] += 1
            continue
        T = b - ini
        cob, alto = np.zeros(12), np.zeros(12)
        for x in melod:
            t = min(b, x[1]) - max(ini, x[0])
            if t > 0:
                cob[x[3] % 12] += t / T
                if 48 <= x[3] <= 74:
                    alto[x[3] % 12] += t / T
        outra = (r + 7 - q) % 12
        ordem = [(r + q) % 12, (r + 7) % 12, r]
        if cob[ordem[0]] < .05 and not terca_certa(A, N0, ini, W, r, q):
            ordem = ordem[1:]                                   # terca nao aparece: fica so a quinta
        falta = [p for p in ordem if alto[p] < .5]
        if not falta:
            continue
        choca = [p for p in falta if cob[(p + 1) % 12] > .12 or cob[(p - 1) % 12] > .12]
        livre = [c for c in range(8) if not ocup[c, ini:b].any() and not trava[c, ini]
                 and not evento[c, ini + 1:b].any() and (not evento[c, b] or not trava[c, b] or m.lin[b].get(c, [None])[0] is not None)]
        falta = [p for p in falta if p not in choca]
        if not falta:
            ds['choque'] += 1
            continue
        inteiro = not choca and len(ordem) == 3 and len(falta) >= (1 if not livre else 2)
        tonica = min((x for x in range(47, 60) if x % 12 == r), key=lambda x: (abs(x - prox[2]), x))
        if livre and inteiro:                                   # acorde inteiro num canal livre
            c = livre[0]                                        # 7 e 8 por ultimo: os golpes os tomam
            v = vol(vmed[ini:b].max(), .8)
            poe(m, c, ini, b, tonica, iaco[q], v)
            prox[2] = tonica
            ocup[c, ini:b] = evento[c, ini] = trava[c, ini] = evento[c, b] = 1
            melod.append([ini, b, c, tonica, -1, v, iaco[q]])
            ds['novas'] += 1
        elif livre:                                             # so uma ou duas notas
            for x, p in enumerate(falta[:min(2, len(livre))]):
                nota = min((y for y in range(50, 68) if y % 12 == p), key=lambda y: (abs(y - prox[x]), y))
                prox[x] = nota
                c, v = livre[x], vol(vmed[ini:b].max(), .62)
                poe(m, c, ini, b, nota, npad, v)
                ocup[c, ini:b] = evento[c, ini] = trava[c, ini] = evento[c, b] = 1
                melod.append([ini, b, c, nota, -1, v, npad])
                ds['novas'] += 1
        elif inteiro:                                           # uma das vozes longas vira o acorde
            cand = []
            for x in N:
                if not (x[4] == -1 or x[4] in CICLO) or x[3] < 48 or not longa(x) or x[3] % 12 not in ordem:
                    continue
                c0, c1 = max(ini, x[0]), min(b, x[1])
                if c1 - c0 < .7 * T:
                    continue
                junto = [y for y in N if y is not x and y[4] not in BATERIA and y[3] >= 48
                         and min(c1, y[1]) - max(c0, y[0]) >= .7 * (c1 - c0)]
                dobra = any(y[3] == x[3] for y in junto)
                oitava = any(y[3] % 12 == x[3] % 12 for y in junto)
                topo = not any(y[3] > x[3] for y in junto)
                if dobra or x[4] == -1 and (oitava or not topo):
                    cand.append((2 * (not dobra) + (not oitava), -(c1 - c0), x[2], c0, c1, x))
            if not cand:
                ds['canal'] += 1
                continue
            *_, c0, c1, x = min(cand, key=lambda y: y[:3])
            c = x[2]
            v = vol(x[5], 1.05 if x[4] == -1 else .9)
            poe(m, c, c0, c1, tonica, iaco[q], v, x if c1 < x[1] else None)
            prox[2] = tonica
            ds['trocas'] += 1
            evento[c, c0] = 1
            melod.append([c0, c1, c, tonica, -1, v, iaco[q]])
        else:
            ds['canal'] += 1
    enxuga(m)
    return ds, A, W


def poe(m, c, a, b, nota, inst, v, resto=None):
    """nota nova no canal c, linhas a..b; `resto`: nota que o canal segurava e volta em b"""
    x = m.lin[a].get(c)
    m.lin[a][c] = [nota, inst, v, *(x[3:5] if x else (None, None))]
    e = m.lin[b].get(c)
    if e is None or e[0] is None:
        fim = [resto[3], resto[6], resto[5]] if resto else [SOLTA, None, None]
        m.lin[b][c] = fim + (e[3:5] if e else [None, None])


def terca_certa(A, N, l, W, r, q):
    """a terca aparece em algum trecho proximo com o mesmo acorde?"""
    for a, b, c, n, s, v, i in N:
        if s not in BATERIA and n % 12 == (r + q) % 12 and abs(a - l) < 16 * W and A[min(a // W, len(A) - 1)][:2] == (r, q):
            return True
    return False


def enxuga(m):
    """tira instrumentos e fontes que ninguem mais usa"""
    ui = sorted({e[1] for cs in m.lin for e in cs.values() if e[1]})
    mi = {j: a + 1 for a, j in enumerate(ui)}
    for cs in m.lin:
        for e in cs.values():
            if e[1]:
                e[1] = mi[e[1]]
    m.inst = [m.inst[j - 1] for j in ui]
    ua = sorted({x[1] for x in m.inst})
    for x in m.inst:
        x[1] = ua.index(x[1])
    m.amos = [bytearray(m.amos[a]) for a in ua]
    fs = []
    for a in m.amos:
        f = m.fontes[a[4]]
        if f not in fs:
            fs.append(f)
        a[4] = fs.index(f)
    m.fontes = fs


PB_PAD, DUR = 0, {}


def main():
    global PB_PAD
    saida = 'soundtest_harmonia/audio'
    d = com_laco()
    open(f'{saida}/antigo.bin', 'wb').write(d)
    ns = D.u16(d, 0)
    fontes, som = [], []
    for i in range(ns):
        o = d[0x186 + 3 * i] * 0x8000 + D.u16(d, 0x184 + 3 * i) - 0x8000
        ln, lp = struct.unpack_from('<HH', d, o)
        fontes.append((ln, lp, d[o + 4:o + 4 + ln]))
        som.append(np.array(D.brr_decode(d[o + 4:o + 4 + ln])[0], float))
        DUR[i] = len(som[-1])
    # pad: um ciclo de 32 amostras em C4
    x = pad()
    b, snr = brr(x, 0)
    fpad = len(fontes)
    fontes.append((len(b), 0, b))
    PB_PAD = round(768 * np.log2(261.626 * 32 / 8363))
    print(f'pad: {len(b)} bytes, ruido -{snr:.0f} dB')
    Ipad = np.sqrt(1 + 2 * .42 ** 2) * intensidade(padciclo(x), 261.6)
    faco = {}
    for t in (3, 4):
        x, c, erro = pad_acorde(t)
        b, snr = brr(x, 0)
        faco[t] = (len(fontes), round(768 * np.log2(261.626 * 2048 / c / 8363)))
        fontes.append((len(b), 0, b))
        print(f'pad com terca {"menor" if t == 3 else "maior"}: {len(b)} bytes, {c} ciclos, desafina {erro:.1f} centesimos, ruido -{snr:.0f} dB')
    ganho, fsuave = {}, {}
    for f, ciclo in CICLO.items():
        lp = fontes[f][1] // 9 * 16
        y, novo, velho = macia(som[f], lp, ciclo)
        b, snr = brr(y, lp)
        fsuave[f] = len(fontes)
        fontes.append((len(b), lp // 16 * 9, b))
        esc = 2 if f == 0 else 1                                # o laco da 0 tem dois ciclos
        Iv, In = intensidade(velho, 261.6 / esc), intensidade(novo, 261.6 / esc)
        ganho[f] = (Iv / Ipad * 10 ** (-1.5 / 20), min(1.6, Iv / In * 10 ** (-1.5 / 20)))
        print(f'fonte {f}: macia {len(b)} bytes, ruido -{snr:.0f} dB, volume pad x{ganho[f][0]:.2f} macia x{ganho[f][1]:.2f}')
    mods, tamf = [], lambda l: sum(len(fontes[f][2]) + 1 & ~1 for f in l)
    for i in range(NM):
        m = Modulo(d, i)
        livre0 = 0xFE00 - BASE - m.antes - tamf(m.fontes)
        ds, A, W = arranja(m, i, ganho, fsuave, fpad, faco)
        b = m.dados()
        livre = 0xFE00 - BASE - len(b) - tamf(m.fontes)
        assert livre > 0
        mods.append((m, b))
        print(f"{i + 1:2d}: {ds['pad']:4d} notas no pad ({ds['desceu']} desceram), {ds['macias']:4d} macias, "
              f"{ds['novas']:3d} vozes novas, {ds['trocas']:3d} vozes viraram acorde "
              f"(sem canal {ds['canal']}, choque {ds['choque']}, duvida {ds['duvida']}); memoria do SPC livre {livre0} -> {livre}")
    # banco: tabelas, musicas, fontes
    o = bytearray(struct.pack('<HH', len(fontes), NM) + bytes(0x300))
    for i, (m, b) in enumerate(mods):
        o[4 + 3 * i:7 + 3 * i] = struct.pack('<HB', 0x8000 + len(o) % 0x8000, len(o) // 0x8000)
        o += struct.pack('<HH', len(b) // 2, len(m.fontes)) + b''.join(struct.pack('<H', f) for f in m.fontes) + b
    for i, (ln, lp, b) in enumerate(fontes):
        o[0x184 + 3 * i:0x187 + 3 * i] = struct.pack('<HB', 0x8000 + len(o) % 0x8000, len(o) // 0x8000)
        o += struct.pack('<HH', ln, lp) + b + bytes(ln & 1)
    o += bytes(-len(o) % 0x8000)
    open(f'{saida}/banco.bin', 'wb').write(o)
    print(f'{saida}/banco.bin: {len(o)} bytes, {len(o) // 0x8000} bancos')
    if '--teste' not in sys.argv:
        assert len(o) == BANCOS * 0x8000, 'mudou o numero de bancos: acerte BANCOS e game/audio/soundbank.asm'
        for k in range(BANCOS):
            open(f'game/audio/sb{k:02d}.bin', 'wb').write(o[k * 0x8000:(k + 1) * 0x8000])


def padciclo(x):
    """um ciclo com o espectro medio do pad"""
    X = np.abs(np.fft.rfft(x)) / len(x) * 2
    Y = np.zeros(17, complex)
    for h in range(1, 9):
        Y[h] = X[h * 128] * 16
    return np.fft.irfft(Y, 32)


if __name__ == '__main__':
    main()
