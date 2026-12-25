#!/usr/bin/env python3
"""laco_musicas.py - faz cada musica voltar para depois da introducao, sem o silencio do fim.

Uso: python3 tools/laco_musicas.py         (na raiz do projeto; so mostra os pontos)
Le   game/audio/soundbank.bnk  (banco original, nunca alterado)
Quem grava o que entra na ROM e tools/harmonia.py, que parte do resultado de com_laco().

Os modulos nao tinham ponto de repeticao: tocavam ate o fim, com 3 a 20 segundos de
silencio, e recomecavam da introducao. Aqui a ultima linha antes do corte ganha o comando
"pular para a posicao" (Bxx). A primeira volta toca a musica desde a introducao; as
seguintes comecam na posicao `volta`.

LACOS: (posicao de volta, linha do corte). Cada posicao tem 64 linhas. Os pares foram
escolhidos comparando as notas em volta do corte com as notas em volta da posicao de volta,
para a emenda cair no mesmo trecho da melodia e no mesmo tempo da batida.
"""
import struct
import sys

LACOS = [(12, 1856), (8, 1888), (6, 1488), (6, 1296), (11, 1632), (6, 1200),
         (20, 2416), (18, 3392), (7, 1240), (3, 1596), (17, 2368), (17, 2480),
         (6, 1344), (12, 1408), (9, 1568), (20, 2480), (12, 1600), (9, 1424),
         (8, 1536), (7, 1408), (7, 960), (6, 1392), (14, 1773), (11, 1600)]
SEQ, PT_L, PT_H, BASE = 0x20, 0xE8, 0x128, 0x1A00     # tabelas do modulo e onde ele fica no SPC
OFF = 255                                            # nota "solta a tecla"


def linhas(M, p):
    """[(dica, {canal: [mascara, nota, inst, vol, cmd, par]})] e o fim do padrao"""
    n, q, r = M[p] + 1, p + 1, []
    for _ in range(n):
        dica, upd = M[q], M[q + 1]
        q += 2
        cs = {}
        for c in range(8):
            if upd >> c & 1:
                m = M[q]
                q += 1
                e = [m, None, None, None, None, None]
                for bit, k in ((16, 1), (32, 2), (64, 3)):
                    if m & bit:
                        e[k] = M[q]
                        q += 1
                if m & 128:
                    e[4:6] = M[q:q + 2]
                    q += 2
                cs[c] = e
        r.append((dica, cs))
    return r, q


def monta(rs):
    b = bytearray([len(rs) - 1])
    for dica, cs in rs:
        b += bytes([dica, sum(1 << c for c in cs)])
        for c in sorted(cs):
            b += bytes(v for v in cs[c] if v is not None)
    return bytes(b)


def padrao(M, o):
    return (M[PT_H + o] << 8 | M[PT_L + o]) - BASE


def com_laco(mostra=False):
    """o banco original com o ponto de repeticao em cada musica"""
    d = bytearray(open('game/audio/soundbank.bnk', 'rb').read())
    for i, (volta, corte) in enumerate(LACOS):
        end, bco = struct.unpack_from('<HB', d, 4 + 3 * i)
        o = bco * 0x8000 + end - 0x8000
        tam, nf = struct.unpack_from('<HH', d, o)
        o += 4 + 2 * nf
        M = bytearray(d[o:o + 2 * tam])
        seq = list(M[SEQ:SEQ + 200])
        seq = seq[:seq.index(255)]
        pos, lin = divmod(corte - 1, 64)
        assert 254 not in seq and pos < len(seq) and volta < pos

        # nota que cada canal segura ao chegar na volta (na primeira vez) e no corte
        som, estado = [None] * 8, {}
        proximo = {}
        for k, s in enumerate(seq):
            for l, (_, cs) in enumerate(linhas(M, padrao(M, s))[0]):
                n = k * 64 + l
                if n in (volta * 64, corte):
                    estado[n] = list(som)
                for c, e in cs.items():
                    if e[1] is not None or e[0] & 1:
                        som[c] = e[1] if e[1] is not None and e[1] < 254 else None if e[1] else som[c]
                        if n >= volta * 64:
                            proximo.setdefault(c, n - volta * 64)

        rs, _ = linhas(M, padrao(M, seq[pos]))
        rs = rs[:lin + 1]
        dica, cs = rs[-1]
        cs = {c: list(e) for c, e in cs.items()}
        solta = []
        for c in range(8):
            # nota presa que a volta nao tem e que demoraria a ser trocada
            if estado[corte][c] is not None and proximo.get(c, 999) > 2 \
                    and estado[volta * 64][c] != estado[corte][c] and c not in cs:
                cs[c] = [0x11, OFF, None, None, None, None]
                solta.append(c)
        c = max(cs) if cs else 0
        e = cs.setdefault(c, [0, None, None, None, None, None])
        assert e[4] is None
        e[0] |= 0x88
        e[4:6] = [2, volta]                         # comando B: pular para a posicao
        rs[-1] = (dica, cs)
        novo = monta(rs)

        # o padrao novo ocupa o lugar dos que nao tocam mais
        usados = set(seq[:pos])
        blocos = sorted((padrao(M, s), linhas(M, padrao(M, s))[1]) for s in set(seq) - usados)
        juntos = []
        for a, b in blocos:
            if juntos and juntos[-1][1] == a:
                juntos[-1][1] = b
            else:
                juntos.append([a, b])
        livre = [a for a, b in juntos if b - a >= len(novo)]
        if not livre:
            sys.exit(f'laco_musicas: musica {i + 1}: sem lugar para o padrao novo')
        a = livre[0]
        M[a:a + len(novo)] = novo
        num = seq[pos] if seq[pos] not in usados else (set(seq[pos:]) - usados).pop()
        M[PT_L + num], M[PT_H + num] = (a + BASE) & 255, (a + BASE) >> 8
        M[SEQ + pos] = num
        for k in range(pos + 1, len(seq)):
            M[SEQ + k] = 255
        d[o:o + 2 * tam] = M
        s = M[2] * 2.5 / M[1]
        if mostra:
            print(f'{i + 1:2d}: volta em {volta * 64 * s:5.1f} s, corta em {corte * s:5.1f} s'
                  f' (era {len(seq) * 64 * s:5.1f} s); solta canais {solta}')
    return bytes(d)


if __name__ == '__main__':
    com_laco(True)
