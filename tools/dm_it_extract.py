#!/usr/bin/env python3
"""Extrai os modulos .it de uma ROM SNES com soundbank do snesmod (smconv).

Uso: dm_it_extract.py rom.sfc saida_dir [nomes.txt]

Layout do soundbank (PVSnesLib/snesmod, LoROM):
  +0x0000 u16 n_samples
  +0x0002 u16 n_modules
  +0x0004 tabela de modulos: 3 bytes (addr, bank relativo)
  +0x0184 tabela de fontes: 3 bytes (addr, bank relativo)
Cada modulo: u16 tamanho_em_words, u16 n_fontes, n_fontes*2 (indices),
             depois 2*tamanho bytes de dados carregados em $1A00:
  header 0x268, padroes, instrumentos, samples.
Cada fonte (sample): u16 len (bytes), u16 loop (bytes), dados BRR (9 bytes/bloco).
"""
import struct, sys, os

def u16(d, o): return d[o] | (d[o+1] << 8)

def find_bank(d):
    for k in range(len(d) // 0x8000):
        o = k * 0x8000
        sc, mc = u16(d, o), u16(d, o+2)
        if not (1 <= sc <= 64 and 1 <= mc <= 64):
            continue
        ok = True
        for i in range(mc):
            a = u16(d, o + 4 + 3*i); b = d[o + 6 + 3*i]
            tgt = (k + b) * 0x8000 + (a - 0x8000)
            if not (0 <= tgt < len(d) - 4):
                ok = False; break
        if ok:
            return o
    raise SystemExit('soundbank nao encontrado')

def brr_decode(data):
    """BRR -> lista de amostras 16-bit. Devolve (pcm, loop_flag)."""
    out = []
    p1 = p2 = 0
    loop = False
    for b in range(0, len(data) - 8, 9):
        hdr = data[b]
        rng = (hdr >> 4) & 0x0F
        filt = (hdr >> 2) & 0x03
        if hdr & 0x02: loop = True
        for i in range(8):
            byte = data[b + 1 + i]
            for nib in ((byte >> 4) & 0x0F, byte & 0x0F):
                s = nib - 16 if nib >= 8 else nib
                s = s << rng
                if filt == 0: pred = 0
                elif filt == 1: pred = (p1 * 15) >> 4
                elif filt == 2: pred = (p1 * 61 - p2 * 30) >> 5
                else: pred = (p1 * 115 - p2 * 52) >> 6
                v = s + pred
                v = -32768 if v < -32768 else (32767 if v > 32767 else v)
                out.append(v)
                p2 = p1; p1 = v
    return out, loop

def parse_module(d, spc_bank, addr, bank_delta):
    o = (spc_bank + bank_delta) * 0x8000 + (addr - 0x8000)
    size, nsrc = struct.unpack_from('<HH', d, o)
    srcs = list(struct.unpack_from('<%dH' % nsrc, d, o + 4))
    h = o + 4 + 2 * nsrc
    M = d[h:h + 2 * size]
    return M, srcs

def pattern_rows(M, p):
    """Devolve a lista de linhas; cada linha e uma lista de (canal, mask, bytes)."""
    n = M[p] + 1
    q = p + 1
    rows = []
    for _ in range(n):
        q += 1                    # byte "hint", ignorado pelo driver
        upd = M[q]; q += 1
        row = []
        m = upd
        ch = 0
        while m:
            if m & 1:
                mv = M[q]; q += 1
                data = bytearray([mv])
                if mv & 0x10: data.append(M[q]); q += 1
                if mv & 0x20: data.append(M[q]); q += 1
                if mv & 0x40: data.append(M[q]); q += 1
                if mv & 0x80: data += bytes(M[q:q+2]); q += 2
                row.append((ch, upd, bytes(data)))
            ch += 1
            m >>= 1
        rows.append(row)
    return rows, q

def write_it(path, title, hdr, orders, patterns, insts, smps):
    out = bytearray()
    out += b'IMPM' + title.encode('ascii', 'replace')[:25].ljust(26, b'\0')
    out += struct.pack('<HHHHHHHHH', 0x1004, len(orders) + 1, len(insts), len(smps),
                       len(patterns), 0x0214, 0x0214, 0x0001 | 0x0004 | 0x0008, 0)
    out += struct.pack('<BBBBBB', 128, 48, hdr['speed'], hdr['tempo'], 128, 0)
    out += struct.pack('<HII', 0, 0, 0)
    assert len(out) == 0x40
    out += bytes(hdr['cp'][:8] + [32] * (64 - 8))
    out += bytes([64] * 64)
    out += bytes(orders) + b'\xff'

    ins_ptr = len(out); out += bytes(4 * len(insts))
    smp_ptr = len(out); out += bytes(4 * len(smps))
    pat_ptr = len(out); out += bytes(4 * len(patterns))

    for i, (fadeout, env, smpno) in enumerate(insts):
        off = len(out)
        struct.pack_into('<I', out, ins_ptr + 4*i, off)
        h = bytearray(b'IMPI' + ('ins %02d' % (i+1)).encode().ljust(12, b'\0'))
        h += bytes([0, 0, 0, 0])
        h += struct.pack('<H', min(1024, fadeout * 4))
        h += struct.pack('<bB', 0, 60)
        h += bytes([128, 32, 0, 0])
        h += struct.pack('<H', 0x0214)
        h += bytes([1, 0])
        h += ('ins %02d' % (i+1)).encode().ljust(26, b'\0')
        h += bytes([0, 0, 0, 0])
        h += struct.pack('<H', 0)
        for nn in range(120):
            h += bytes([nn, smpno + 1])
        h += bytes([0x01 if env else 0x00, len(env), 0, 0, 0, 0])
        for k in range(25):
            if k < len(env):
                tick, level = env[k]
                h += struct.pack('<BH', min(64, level), tick)
            else:
                h += bytes(3)
        h += b'\0'
        h += bytes(82 * 2)
        assert len(h) == 0x226, len(h)
        out += h + bytes(4)

    for i, s in enumerate(smps):
        off = len(out)
        struct.pack_into('<I', out, smp_ptr + 4*i, off)
        pcm = s['pcm']
        h = bytearray(b'IMPS' + ('smp %02d' % (i+1)).encode().ljust(12, b'\0'))
        h += bytes([0, 64])
        h += bytes([0x01 | 0x02 | (0x10 if s['loop'] else 0)])
        h += bytes([min(64, s['vol'])])
        h += ('smp %02d' % (i+1)).encode().ljust(26, b'\0')
        h += bytes([0x01, 0])
        n = len(pcm)
        h += struct.pack('<IIII', n, s['loop_start'], s['loop_end'], s['c5'])
        h += struct.pack('<III', 0, 0, 0)
        h += bytes(4)
        assert len(h) == 0x50, len(h)
        out += h

    for i, rows in enumerate(patterns):
        off = len(out)
        struct.pack_into('<I', out, pat_ptr + 4*i, off)
        data = bytearray()
        for row in rows:
            for ch, upd, ev in row:
                data.append(0x80 | (ch + 1))     # canal + "mascara nova"
                data.append((ev[0] >> 4) & 0x0F)  # 1=nota 2=instr 4=vol 8=cmd
                data += ev[1:]
            data.append(0)                        # fim da linha
        out += struct.pack('<HH', len(data), len(rows)) + bytes(4) + data

    for s in smps:
        for v in s['pcm']:
            out += struct.pack('<h', v)

    open(path, 'wb').write(out)

def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    rom, outdir = sys.argv[1], sys.argv[2]
    names = []
    if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
        names = [l.strip() for l in open(sys.argv[3]) if l.strip()]
    d = open(rom, 'rb').read()
    base = find_bank(d)
    spc_bank = base // 0x8000
    nsrc, nmod = u16(d, base), u16(d, base + 2)
    modtab = [(u16(d, base + 4 + 3*i), d[base + 6 + 3*i]) for i in range(nmod)]
    srctab = [(u16(d, base + 0x184 + 3*i), d[base + 0x186 + 3*i]) for i in range(nsrc)]
    os.makedirs(outdir, exist_ok=True)

    # samples globais (BRR) decodificados uma vez
    def get_src(idx):
        a, b = srctab[idx]
        off = (spc_bank + b) * 0x8000 + (a - 0x8000)
        ln, lp = struct.unpack_from('<HH', d, off)
        pcm, loop = brr_decode(d[off + 4:off + 4 + ln])
        return pcm, loop, lp

    for m in range(nmod):
        addr, bank = modtab[m]
        M, srcs = parse_module(d, spc_bank, addr, bank)
        speed, tempo = M[2], M[1]
        vol = M[0]
        cp = list(M[11:19])
        seq = []
        for i in range(200):
            v = M[0x20 + i]
            if v == 0xFF: break
            seq.append(v)
        pats = []
        for i in range(64):
            ptr = (M[0x128 + i] << 8) | M[0xE8 + i]
            if ptr in (0, 0xFFFF) or ptr < 0x1A00: continue
            rows, _ = pattern_rows(M, ptr - 0x1A00)
            pats.append(rows)
        insts = []
        for i in range(64):
            ptr = (M[0x1A8 + i] << 8) | M[0x168 + i]
            if ptr in (0, 0xFFFF) or ptr < 0x1A00: continue
            p = ptr - 0x1A00
            fadeout = M[p]
            smpno = M[p + 1]
            envlen = M[p + 4]
            env = []
            tick = 0
            for k in range(envlen // 4):
                level = M[p + 8 + 4*k]
                delta = M[p + 9 + 4*k]
                tick += delta
                env.append((tick, level))
            insts.append((fadeout, env, smpno))
        smps = []
        for i in range(64):
            ptr = (M[0x228 + i] << 8) | M[0x1E8 + i]
            if ptr in (0, 0xFFFF) or ptr < 0x1A00: continue
            s = ptr - 0x1A00
            # dindex diz qual fonte (do srcs[]) este sample usa
            dindex = M[s + 4]
            if dindex >= len(srcs): dindex = i
            pcm, loop, lp = get_src(srcs[dindex])
            dvol = M[s]
            pb = M[s+2] | (M[s+3] << 8)
            if pb >= 0x8000: pb -= 0x10000
            c5 = int(round(8363.0 * (2.0 ** (pb / 768.0))))
            ls = (lp // 9) * 16 if lp else 0
            smps.append({'pcm': pcm, 'vol': dvol, 'c5': c5,
                         'loop': loop, 'loop_start': ls if loop else 0,
                         'loop_end': len(pcm) if loop else 0})
        title = names[m] if m < len(names) else ('music %02d' % (m + 1))
        titulo = title[3:] if title[:2].isdigit() and title[2:3] == ' ' else title
        fn = os.path.join(outdir, '%02d_%s.it' % (m + 1, titulo.replace(' ', '_').replace('/', '-')))
        write_it(fn, title, {'speed': speed, 'tempo': tempo, 'cp': cp},
                 seq, pats, insts, smps)
        print('%-52s %2d ordens %2d padroes %2d instr %2d samples' %
              (os.path.basename(fn), len(seq), len(pats), len(insts), len(smps)))

if __name__ == '__main__':
    main()
