#!/usr/bin/env python3
"""hum.py - preenche os silencios das musicas com um "hmmmm" medio-grave e discreto.

Le os modulos originais de ../music/it (que ficam intactos) e grava em audio/.
Os trechos (musica -> linhas do modulo) estao em silencios.json, medidos no audio
real da ROM. O som e sintetizado aqui: tres vozes de boca fechada, levemente
desafinadas entre si, na nota do tom de cada musica.

Uso: python3 recursos/hum.py && python3 recursos/gerar.py && make
"""
import glob
import json
import math
import os
import struct

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(AQUI)
ORIG = os.path.join(os.path.dirname(ROOT), 'music', 'it')
DEST = os.path.join(ROOT, 'audio')

VOL = 40            # volume maximo do hmmm na coluna de volume (0..64)
PICO = 0.22         # amplitude da amostra: e o que deixa o som discreto
FADE_IN, FADE_OUT = 1.1, 0.7    # segundos
DRUMS = {'kick', 'tom', 'snare', 'hat', 'ohat', 'crash'}

LEN, CICLOS = 4096, 160          # laco de ~1 s, multiplo de 16 (BRR)
C5 = round(261.6256 * LEN / CICLOS)


def amostra():
    """vozes 1 ciclo acima/abaixo (batimento lento) + vibrato; tudo fecha no laco"""
    harm = [1, .50, .20, .07, .03]
    out = []
    for i in range(LEN):
        t = i / LEN
        v = 0
        for cyc, g, vib, ph in ((CICLOS, 1, 5, 0), (CICLOS - 1, .55, 4, 1.7), (CICLOS + 1, .55, 6, 3.9)):
            fase = 2 * math.pi * cyc * t + .22 * math.sin(2 * math.pi * vib * t + ph) + ph
            v += g * sum(a * math.sin((h + 1) * fase) for h, a in enumerate(harm))
        out.append(v)
    m = max(map(abs, out))
    return struct.pack(f'<{LEN}h', *(round(v / m * PICO * 32000) for v in out))


def u32(d, p, n):
    return struct.unpack(f'<{n}I', d[p:p + 4 * n])


class IT:
    def __init__(self, path):
        d = open(path, 'rb').read()
        o, ni, ns, np_ = struct.unpack('<HHHH', d[32:40])
        self.head, self.speed, self.bpm = d[:0xC0], d[50], d[51]
        self.orders = [x for x in d[0xC0:0xC0 + o] if x < 254]
        p = 0xC0 + o
        self.ins = [d[q:q + 554] for q in u32(d, p, ni)]
        self.smp = []
        for q in u32(d, p + 4 * ni, ns):
            h = d[q:q + 80]
            n, at = struct.unpack('<I', h[0x30:0x34])[0], struct.unpack('<I', h[0x48:0x4C])[0]
            self.smp.append((h, d[at:at + n * 2]))
        self.names = [x[4:16].split(b'\0')[0].decode() for x in self.ins]
        pats = [self.unpack(d, q) for q in u32(d, p + 4 * ni + 4 * ns, np_)]
        # uma lista corrida de linhas: linha -> {canal: [nota, instr, vol, cmd]}
        self.rows = [{c: list(v) for c, v in r.items()} for k in self.orders for r in pats[k]]

    @staticmethod
    def unpack(d, q):
        ln, nr = struct.unpack('<HH', d[q:q + 4])
        assert nr == 64
        b, j, r, rows, mask = d[q + 8:q + 8 + ln], 0, 0, [{} for _ in range(64)], {}
        while r < 64:
            c = b[j]; j += 1
            if not c:
                r += 1
                continue
            ch = (c - 1) & 63
            if c & 128:
                mask[ch] = b[j]; j += 1
            m, cell = mask[ch], [None] * 4
            assert m < 16
            if m & 1: cell[0] = b[j]; j += 1
            if m & 2: cell[1] = b[j]; j += 1
            if m & 4: cell[2] = b[j]; j += 1
            if m & 8: cell[3] = bytes(b[j:j + 2]); j += 2
            rows[r][ch] = cell
        return rows

    @staticmethod
    def pack(rows):
        out = bytearray()
        for r in rows:
            for ch, (n, i, v, c) in sorted(r.items()):
                m = (n is not None) | (i is not None) << 1 | (v is not None) << 2 | (c is not None) << 3
                if m:
                    out += bytes([(ch + 1) | 128, m]) + bytes(x for x in (n, i, v) if x is not None) + (c or b'')
            out.append(0)
        return bytes(out)

    def save(self, path):
        pats, orders = [], []
        for k in range(0, len(self.rows), 64):
            p = self.pack(self.rows[k:k + 64])
            if p not in pats:
                pats.append(p)
            orders.append(pats.index(p))
        assert len(pats) <= 64, (path, len(pats))
        ob, ni, ns = bytes(orders) + b'\xff', len(self.ins), len(self.smp)
        out = bytearray(self.head)
        struct.pack_into('<HHHH', out, 32, len(ob), ni, ns, len(pats))
        out += ob
        tab = len(out)
        out += bytes(4 * (ni + ns + len(pats)))
        ptr, sh = [], []
        for x in self.ins:
            ptr.append(len(out)); out += x
        for h, _ in self.smp:
            ptr.append(len(out)); sh.append(len(out)); out += h
        for p in pats:
            ptr.append(len(out)); out += struct.pack('<HHI', len(p), 64, 0) + p
        for at, (_, pcm) in zip(sh, self.smp):
            struct.pack_into('<I', out, at + 0x48, len(out)); out += pcm
        struct.pack_into(f'<{len(ptr)}I', out, tab, *ptr)
        open(path, 'wb').write(out)
        return len(pats)

    def add_hum(self, pcm):
        h = bytearray(self.ins[0])
        k = len(self.ins) + 1
        h[4:16] = b'hum'.ljust(12, b'\0')
        h[0x20:0x3A] = b'hum'.ljust(26, b'\0')
        for n in range(120):
            h[0x40 + n * 2 + 1] = k
        h[0x130:0x130 + 82] = bytes([0, 1, 0, 0, 0, 0, 64, 0, 0]).ljust(82, b'\0')   # sem envelope
        self.ins.append(bytes(h))
        s = bytearray(b'IMPS' + b'hum'.ljust(12, b'\0') + bytes([0, 64, 0x13, 64])
                      + b'hum'.ljust(26, b'\0') + bytes([1, 0]))
        s += struct.pack('<IIII', LEN, 0, LEN, C5) + bytes(16)
        assert len(s) == 80
        self.smp.append((bytes(s), pcm))
        return k

    def tonica(self):
        """tom da musica (Krumhansl) -> nota mais proxima entre A2 (110 Hz) e G#3 (208 Hz)"""
        hist = [0.0] * 12
        for r in self.rows:
            for n, i, v, _ in r.values():
                if n is not None and n < 120 and i and self.names[i - 1] not in DRUMS:
                    hist[n % 12] += (v or 40) / 64
        maj = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
        mnr = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]

        def corr(a, b):
            ma, mb = sum(a) / 12, sum(b) / 12
            return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(
                sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b) or 1)
        best = max(range(12), key=lambda t: max(corr(hist[t:] + hist[:t], p) for p in (maj, mnr)))
        return 45 + (best - 45) % 12


def main():
    sil = json.load(open(os.path.join(AQUI, 'silencios.json')))
    pcm = amostra()
    for path in sorted(glob.glob(os.path.join(ORIG, '*.it'))):
        nome = os.path.basename(path)
        dest = os.path.join(DEST, nome)
        it = IT(path)
        trechos = sil.get(nome[:2], [])
        if not trechos:
            it.save(dest)
            continue
        k, nota = it.add_hum(pcm), it.tonica()
        row_s = it.speed * min(256, 20480 // it.bpm) * 125e-6
        fi, fo = max(2, round(FADE_IN / row_s)), max(2, round(FADE_OUT / row_s))
        feitos = []
        for a, b, fim in trechos:            # fim=1: trecho final, quem abaixa o som e a ROM
            # canal que fica livre mais cedo; se ainda tiver nota no trecho, espera por ela
            def ultima(c):
                return max([r for r in range(a, b) if c in it.rows[r] and it.rows[r][c][0] is not None
                            and it.rows[r][c][0] < 120 and (it.rows[r][c][2] or 64) > 2], default=-1)   # volume 1-2 nao se ouve
            c = min(range(7, -1, -1), key=ultima)
            if ultima(c) >= 0:
                a = ultima(c) + max(2, round(.5 / row_s))
            if (b - a) * row_s < 1.5:        # parada curta faz parte da musica: nao mexe
                continue
            for r in range(a, b):
                v = min(1, (r - a + 1) / fi)
                if not fim:
                    v = min(v, (b - r) / (fo + 1))
                cell = it.rows[r].setdefault(c, [None] * 4)
                cell[:3] = [None, None, max(1, round(VOL * v * v if v < 1 else VOL))]
                if r == a:
                    cell[:2] = [nota, k]
            feitos.append(f'{(b - a) * row_s:.1f}s')
            if b < len(it.rows):
                cell = it.rows[b].setdefault(c, [None] * 4)
                if cell[0] is None:
                    cell[:3] = [254, None, None]
        np_ = it.save(dest)
        print(nome[:-3], 'nota', 'C C# D D# E F F# G G# A A# B'.split()[nota % 12],
              feitos, np_, 'patterns')


if __name__ == '__main__':
    main()
