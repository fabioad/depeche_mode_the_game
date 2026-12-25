#!/usr/bin/env python3
"""converte_video.py - converte o video de abertura (preto e branco) para tiles do SNES.

Uso: python3 tools/converte_video.py [previa.mp4]    (na raiz do projeto; precisa de ffmpeg, numpy, scipy e do
     PVSnesLib, que monta tools/video_spc.asm)
Le   opening/video_corte.mp4
Gera game/gfx/video_tiles.bin, video_lista.bin, video_pal.bin (imagem), video_som.bin,
     video_spc.bin (audio) e game/video_banco.asm

Como funciona
 - 256x224 em 4 bits por ponto. Ha 8 paletas de 15 cinzas e cada tile usa a que melhor
   serve: na pratica a imagem tem os 32 cinzas que o SNES sabe mostrar.
 - Cada posicao da tela so troca de tile quando a imagem ali muda. Os momentos da troca saem
   de uma conta exata (programacao dinamica) que da a menor diferenca para o original com
   TILES trocas no total; o tile gravado e a media dos quadros em que ele fica na tela.
 - Os tiles novos vao antes para lugares livres da VRAM; no quadro certo troca so o mapa.
   Assim a imagem nunca aparece pela metade.
 - O clarear do comeco e feito pelo brilho da tela, nao por quadros.
 - O audio e o do proprio video: BRR mono a 32 kHz. Os primeiros 48 KB entram no chip de som
   antes de comecar; o resto vai aos poucos durante o video (programa em video_spc.asm).

Formato da lista (palavras de 16 bits), um registro por vblank:
   n   tiles a enviar (0xFFFF = fim)
   b   brilho (valor de $2100)
   m   trocas no mapa (0xFFFF = nenhuma), seguidas de m palavras: posicao | paleta << 10,
       ou posicao | 0x8000 para apagar (tile preto)
Os lugares na VRAM nao vao na lista: o jogo tira de uma fila de lugares livres, na ordem.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

from gera_sfx import brr

VIDEO = 'opening/video_corte.mp4'
SAIDA = 'game/gfx/video_'
BANCO = 75                    # primeiro banco livre da ROM
BANCOS_SOM = (93, 94, 95, 101, 102)   # livres na ROM
BLOCO_BANCO = 32766           # bytes de audio por banco (multiplo de 3, o tamanho do envio)
ANEL, ANTES = 6800, 5400      # blocos BRR no anel do chip de som e quantos entram antes
TAXA = 32000
ATRASO = .04                  # no arquivo, a imagem comeca 40 ms depois do audio
TILES = 16384 - 100           # total de tiles gravados (32 bytes cada)
F0 = 9                        # primeiro quadro usado (antes e quase preto)
CLAREIA = 20                  # quadro em que o clarear termina
QUADRO = 60 / 25              # vblanks por quadro
POR_VB, POR_VB_MAPA = 100, 68 # tiles que cabem num vblank (e no que tambem envia o mapa)
VAGAS = 1023                  # lugares na VRAM (o 0 e o tile preto)
PICO = 260                    # trocas no mesmo quadro, no maximo
H, W = 224, 256
NP = H // 8 * W // 8
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def le_video():
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', VIDEO, '-fps_mode', 'passthrough', '-vf',
                        f'hqdn3d=1:1:4:4,scale={W}:{H}:flags=lanczos:out_range=full,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(b, np.uint8).reshape(-1, H, W).astype(np.float32)
    ref = v[CLAREIA + 10]
    for k in range(F0, CLAREIA + 1):                   # desfaz o escurecimento do comeco
        v[k] = np.clip(v[k] * ref[ref > 20].sum() / v[k][ref > 20].sum(), 0, 255)
    v = v[F0:].copy()
    v[v < 8] = 0
    return v


def em_tiles(v):
    return v.reshape(-1, H // 8, 8, W // 8, 8).transpose(1, 3, 0, 2, 4).reshape(NP, len(v), 64)


def trocas(t, alvo):
    """para cada posicao, em que quadros trocar o tile"""
    N = t.shape[1]
    S = np.concatenate([np.zeros((NP, 1, 64)), np.cumsum(t, 1, dtype=np.float64)], 1)
    Q = np.concatenate([np.zeros((NP, 1)), np.cumsum((t.astype(np.float64) ** 2).sum(2), 1)], 1)
    custo = [None] * (N + 1)
    for j in range(1, N + 1):
        n = j - np.arange(j)
        custo[j] = Q[:, j:j + 1] - Q[:, :j] - ((S[:, j:j + 1] - S[:, :j]) ** 2).sum(2) / n
    preto = t.max(2)

    def resolve(lam):
        C, P = np.zeros((NP, N + 1)), np.zeros((NP, N + 1), int)
        for j in range(1, N + 1):
            c = C[:, :j] + custo[j] + lam[:j]
            P[:, j] = c.argmin(1)
            C[:, j] = c.min(1)
        ini = np.zeros((NP, N), bool)
        for a in range(NP):
            j = N
            while j:
                j = P[a, j]
                ini[a, j] = 1
        return ini

    base, extra = 6400., np.ones(N)
    for volta in range(14):
        ini = resolve(base * extra)
        n = ini[:, 1:].sum(0)
        tot = ini.sum()
        print(f'  {volta}: {tot} tiles, pico {n.max()}', flush=True)
        if abs(tot - alvo) < alvo * .01 and tot <= alvo and n.max() <= PICO:
            break
        base *= (tot / (alvo * .995)) ** 1.8
        extra[1:][n > PICO] *= 1.25
    return ini


def niveis(h, k):
    """os k cinzas (1 a 31) que melhor representam o histograma h (0 a 255), com o 0 fixo"""
    x = np.arange(256.)
    L = np.arange(32) * 255 / 31
    ac = [np.concatenate([[0], np.cumsum(h * x ** p)]) for p in range(3)]

    def erro(a, b):              # pontos entre os niveis a e b vao para o mais perto
        m = int(np.ceil((L[a] + L[b]) / 2)) if b < 32 else 256
        lo, hi = int(np.ceil(L[a])), int(np.ceil(L[b])) if b < 32 else 256
        s = 0
        for i, j, l in ((lo, m, L[a]), (m, hi, L[b] if b < 32 else 0)):
            if j > i:
                s += ac[2][j] - ac[2][i] - 2 * l * (ac[1][j] - ac[1][i]) + l * l * (ac[0][j] - ac[0][i])
        return s
    E = np.array([[erro(a, b) if b > a else np.inf for b in range(33)] for a in range(32)])
    D, V = np.full((k + 1, 33), np.inf), np.zeros((k + 1, 33), int)
    D[0, 0] = 0
    for q in range(1, k + 1):
        for b in range(1, 32):
            c = D[q - 1, :32] + E[:, b]
            V[q, b], D[q, b] = c.argmin(), c.min()
    b = int((D[k, :32] + E[:, 32]).argmin())
    r = []
    for q in range(k, 0, -1):
        r.append(b)
        b = V[q, b]
    return r[::-1]


def quantiza(x, pal):
    """erro de cada tile com a paleta (sem pontilhado)"""
    L = np.array([0] + pal) * 255 / 31
    lut = np.abs(np.arange(256)[:, None] - L).min(1) ** 2
    return lut[np.clip(np.round(x), 0, 255).astype(int)].sum(1)


def paletas(x):
    ps = [list(range(1, 16)), list(range(17, 32)), list(range(1, 30, 2)), list(range(3, 32, 2)),
          list(range(5, 20)), list(range(10, 25)), list(range(1, 8)) + list(range(10, 32, 3)),
          list(range(1, 11)) + [14, 18, 22, 26, 31]]
    xi = np.clip(np.round(x), 0, 255).astype(int)
    ant = 1e30
    for _ in range(40):
        e = np.array([quantiza(x, p) for p in ps])
        qual = e.argmin(0)
        tot = e.min(0).sum()
        if tot > ant * .9995:
            break
        ant = tot
        ps = [niveis(np.bincount(xi[qual == p].ravel(), minlength=256).astype(float), 15)
              if (qual == p).any() else ps[p] for p in range(8)]
    print(f'  paletas: erro medio {np.sqrt(tot / x.size):.2f} de 255')
    return ps, qual


def pontos(x, pal):
    """indices 0 a 15, com pontilhado leve so entre cinzas vizinhos"""
    L = np.array([0] + pal) * 255 / 31
    b = np.tile(BAYER, (2, 2)).ravel()
    hi = np.clip(np.searchsorted(L, x), 1, 15)
    lo = hi - 1
    f = (x - L[lo]) / (L[hi] - L[lo])
    forca = np.where(L[hi] - L[lo] < 18, .5, .2)
    return np.where(f > .5 + (b - .5) * forca, hi, lo).astype(np.uint8), L


def planos(ix):
    o = np.zeros((len(ix), 32), np.uint8)
    p = ix.reshape(-1, 8, 8)
    for pl in range(4):
        o[:, (0, 1, 16, 17)[pl]:(16 if pl < 2 else 32):2] = np.packbits(p >> pl & 1, 2)[..., 0]
    return o


def som(antes):
    """audio do video em BRR; `antes` = segundos de tela preta entre o inicio do audio e F0"""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VIDEO, '-f', 's16le', '-ac', '1',
                                      '-ar', str(TAXA), '-'], capture_output=True, check=True).stdout, '<i2') / 32768
    x = x[round((F0 / 25 + ATRASO - antes) * TAXA):]
    # o chip suaviza os agudos ao tocar: compensa (ate 6 dB) antes de gravar
    X = np.fft.rfft(x)
    w = np.linspace(0, np.pi, len(X))
    x = np.fft.irfft(X / np.maximum((1305 + 2 * 372 * np.cos(w)) / 2049, .5), len(x))
    n = int(TAXA * .03)
    x[-n:] *= np.linspace(1, 0, n)
    x = np.pad(x, (0, -len(x) % 16 + 64))
    x = x * (.8 / np.abs(x).max())
    d, sr = brr(x)
    d = bytearray(d)
    fim = len(d) // 9 - 1
    for b in range(ANEL - 1, fim, ANEL):            # fim do anel: segue no comeco dele
        d[b * 9] |= 3
    print(f'  audio: {len(x) / TAXA:.2f} s, {len(d) // 1024} KB, sinal/ruido {sr:.0f} dB, '
          f'nivel medio {20 * np.log10(np.sqrt((x ** 2).mean())):.0f} dB')
    d += bytes(-len(d) % 3)
    assert len(d) <= BLOCO_BANCO * len(BANCOS_SOM), len(d)
    return bytes(d)


def programa_som():
    wla = os.path.expanduser(os.environ.get('PVSNESLIB_HOME', '~/pvsneslib-sdk-4.6')) + '/devkitsnes/bin/'
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([wla + 'wla-spc700', '-o', t + '/p.obj', 'tools/video_spc.asm'], check=True)
        open(t + '/l', 'w').write(f'[objects]\n{t}/p.obj\n')
        subprocess.run([wla + 'wlalink', '-b', t + '/l', t + '/p.bin'], check=True, stdout=subprocess.DEVNULL)
        d = open(t + '/p.bin', 'rb').read()
    assert 0x104 <= len(d) <= 512
    return d.ljust(512, b'\0')


def main():
    v = le_video()
    t = em_tiles(v)
    N = len(v)
    print(N, 'quadros')
    ini = trocas(t, TILES)
    # um tile por trecho: a media dos quadros
    trechos = []                                   # (quadro, posicao, fim)
    for a in range(NP):
        ks = list(np.nonzero(ini[a])[0]) + [N]
        trechos += [(k, a, f) for k, f in zip(ks, ks[1:])]
    trechos.sort()
    medio = np.array([t[a, k:f].mean(0) for k, a, f in trechos])
    vazio = medio.max(1) < 5
    ps, qual = paletas(medio[~vazio])
    qual_t = np.zeros(len(trechos), int)
    qual_t[~vazio] = qual
    ix = np.zeros(medio.shape, np.uint8)
    cor = np.zeros(medio.shape, np.float32)
    for p in range(8):
        s = (~vazio) & (qual_t == p)
        ix[s], L = pontos(medio[s], ps[p])
        cor[s] = L[ix[s]]
    vazio |= ix.max(1) == 0
    print('  tiles gravados', int((~vazio).sum()))

    # ordem dos vblanks: o quadro k entra no vblank quando[k]
    q0 = [i for i, tr in enumerate(trechos) if tr[0] == 0 and not vazio[i]]
    pre = -(-len(q0) // POR_VB) + 3                # a primeira imagem vai com a tela apagada
    quando = {k: pre + round(k * QUADRO) for k in range(N)}
    fim = quando[N - 1] + 3
    por_quadro = [[] for _ in range(N)]
    for i, (k, a, f) in enumerate(trechos):
        por_quadro[k].append(i)
    ordem = [i for q in por_quadro for i in q if not vazio[i]]
    # de tras para a frente: cada tile o mais tarde possivel, sem passar do que cabe
    falta = [(quando[trechos[i][0]], i) for i in ordem]
    limite = [POR_VB_MAPA if any(quando[k] == vb and por_quadro[k] for k in range(N)) else POR_VB
              for vb in range(fim + 1)]
    vb = fim
    cont, banco = [0] * (fim + 1), [None] * (fim + 1)
    for n in range(len(falta) - 1, -1, -1):
        vb = min(vb, falta[n][0])
        # um envio nao pode atravessar o fim de um banco da ROM (1024 tiles)
        while cont[vb] >= limite[vb] or banco[vb] not in (None, n >> 10):
            vb -= 1
        assert vb >= 0, 'os tiles nao cabem no tempo'
        cont[vb] += 1
        banco[vb] = n >> 10
    # confere prazos, tempo e vagas
    livres, usados, ja = VAGAS, np.zeros(NP, bool), 0
    menor, ate = 9999, 0
    for vb in range(fim + 1):
        ja += cont[vb]
        livres -= cont[vb]
        menor = min(menor, livres)
        assert livres >= 0, f'faltam lugares na VRAM no vblank {vb}'
        for k in range(N):
            if quando[k] == vb:
                for i in por_quadro[k]:
                    a = trechos[i][1]
                    livres += usados[a]
                    usados[a] = not vazio[i]
                    ate += not vazio[i]
        assert ja >= ate, f'tile atrasado no vblank {vb}'
    print('  menor sobra de lugares na VRAM', menor, ' maior envio', max(cont))

    lista = []
    kq = {quando[k]: k for k in range(N)}
    f_claro = quando[0] + round((CLAREIA - F0) * QUADRO)
    for vb in range(fim + 1):
        if vb < quando[0]:
            b = 0x80
        else:
            b = min(15, 1 + round(14 * (vb - quando[0]) / (f_claro - quando[0])))
        lista += [cont[vb], b]
        k = kq.get(vb)
        if k is None or not por_quadro[k]:
            lista.append(0xFFFF)
        else:
            lista.append(len(por_quadro[k]))
            for i in por_quadro[k]:
                a = trechos[i][1]
                lista.append(a | (0x8000 if vazio[i] else qual_t[i] << 10))
    for b in range(14, -1, -1):                     # some no fim
        for r in range(3):
            lista += [0, b, 0xFFFF]
    lista.append(0xFFFF)

    tb = planos(ix[ordem]).tobytes()
    lb = np.array(lista, '<u2').tobytes()
    assert len(lb) <= 0x10000, len(lb)
    pal = np.zeros(128, '<u2')
    for p in range(8):
        for c, n in enumerate(ps[p]):
            pal[p * 16 + c + 1] = n * 0x421
    open(SAIDA + 'tiles.bin', 'wb').write(tb)
    open(SAIDA + 'lista.bin', 'wb').write(lb)
    open(SAIDA + 'pal.bin', 'wb').write(pal.tobytes())
    sb = som(quando[0] / 60.0988)
    open(SAIDA + 'som.bin', 'wb').write(sb)
    open(SAIDA + 'spc.bin', 'wb').write(programa_som())
    with open('game/video_banco.asm', 'w') as f:
        f.write('; gerado por tools/converte_video.py: nao editar\n.include "hdr.asm"\n')
        bco = BANCO
        for nome, rot, dados in (('tiles', 'VIDEO_TILES', tb), ('lista', 'VIDEO_LISTA', lb)):
            for o in range(0, len(dados), 0x8000):
                f.write(f'\n.BANK {bco}\n.ORG 0\n.SECTION "{rot}{o >> 15}" FORCE\n')
                if o == 0:
                    f.write(f'{rot}:\n')
                f.write(f'.incbin "gfx/video_{nome}.bin" SKIP {o} READ {min(0x8000, len(dados) - o)}\n.ENDS\n')
                bco += 1
        bs = [sb[o:o + BLOCO_BANCO] for o in range(0, len(sb), BLOCO_BANCO)]
        for k, d in enumerate(bs):
            f.write(f'\n.BANK {BANCOS_SOM[k]}\n.ORG 0\n.SECTION "VIDEO_SOM{k}" FORCE\nVIDEO_SOM{k}:\n'
                    f'.incbin "gfx/video_som.bin" SKIP {k * BLOCO_BANCO} READ {len(d)}\n.ENDS\n')
        f.write('\n; banco de cada parte do audio; total e parte inicial, em envios de 3 bytes\n'
                '.SECTION "VIDEO_SOM_DADOS" SUPERFREE\nVIDEO_SOM_BANCOS:\n.dw '
                + ', '.join(f':VIDEO_SOM{k}' for k in range(len(bs)))
                + f'\nVIDEO_SOM_TOTAL:\n.dw {len(sb) // 3}\nVIDEO_SOM_ANTES:\n.dw {ANTES * 3}\n'
                'VIDEO_SPC:\n.incbin "gfx/video_spc.bin"\n.ENDS\n')
        f.write('\n.SECTION "VIDEO_PAL" SUPERFREE\nVIDEO_PAL:\n.incbin "gfx/video_pal.bin"\n.ENDS\n')
    print(f'  {len(tb) // 1024} KB de tiles + {len(lb) // 1024} KB de lista, bancos {BANCO} a {bco - 1}')

    # refaz a imagem para conferir
    im = np.zeros((N, NP, 64), np.float32)
    for i, (k, a, f) in enumerate(trechos):
        im[k:f, a] = cor[i]
    im = im.reshape(N, H // 8, W // 8, 8, 8).transpose(0, 1, 3, 2, 4).reshape(N, H, W)
    e = ((im - v) ** 2).mean((1, 2))
    print('  PSNR medio %.1f dB, pior quadro %.1f dB' % (10 * np.log10(65025 / e.mean()), 10 * np.log10(65025 / e.max())))
    if len(sys.argv) > 1:
        lado = np.concatenate([v, im], 2).clip(0, 255).astype(np.uint8)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{2 * W}x{H}',
                        '-r', '25', '-i', '-', '-vf', 'scale=iw*2:ih*2:flags=neighbor', '-crf', '12', sys.argv[1]],
                       input=lado.tobytes(), check=True)


main()
