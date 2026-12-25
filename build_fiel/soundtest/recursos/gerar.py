#!/usr/bin/env python3
"""gerar.py - gera todo o visual e os dados do visualizador da ROM de soundtest.

  - textos (Fira Sans, licenca OFL) ja rasterizados com suavizacao -> tiles 2bpp/4bpp
  - o eclipse da tela "palco", desenhado por codigo
  - a linha do tempo do visualizador: 16 faixas x 64 linhas por pattern, lida dos .it

Saida: gfx/*.bin, data.asm e data.h (na pasta soundtest/).  Uso: python3 recursos/gerar.py
"""
import glob
import math
import os
import random
import struct

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GFX = os.path.join(ROOT, 'gfx')
FDIR = '/usr/share/fonts/opentype/fira/'
FONTS = {os.path.basename(p).lower(): p for p in glob.glob(FDIR + '*')}

# arquivo .it, titulo, disco, ano, cor de destaque
BLUE, GOLD = (112, 200, 240), (236, 196, 92)
TRACKS = [
    ('Just Can\'t Get Enough', 'Speak & Spell', 1981, (112, 200, 240)),
    ('Leave in Silence', 'A Broken Frame', 1982, (236, 196, 92)),
    ('Everything Counts', 'Construction Time Again', 1983, (104, 160, 240)),
    ('People Are People', 'Some Great Reward', 1984, (244, 152, 88)),
    ('Blasphemous Rumours', 'Some Great Reward', 1984, (244, 152, 88)),
    ('Stripped', 'Black Celebration', 1986, (184, 136, 240)),
    ('Black Celebration', 'Black Celebration', 1986, (184, 136, 240)),
    ('A Question of Lust', 'Black Celebration', 1986, (184, 136, 240)),
    ('Strangelove', 'Music for the Masses', 1987, (255, 112, 56)),
    ('Never Let Me Down Again', 'Music for the Masses', 1987, (255, 112, 56)),
    ('Behind the Wheel', 'Music for the Masses', 1987, (255, 112, 56)),
    ('Personal Jesus', 'Violator', 1990, (240, 48, 56)),
    ('Enjoy the Silence', 'Violator', 1990, (240, 48, 56)),
    ('Halo', 'Violator', 1990, (240, 48, 56)),
    ('Walking in My Shoes', 'Songs of Faith and Devotion', 1993, (224, 104, 176)),
    ('In Your Room', 'Songs of Faith and Devotion', 1993, (224, 104, 176)),
    ('It\'s No Good', 'Ultra', 1997, (72, 208, 192)),
    ('Home', 'Ultra', 1997, (72, 208, 192)),
    ('Dream On', 'Exciter', 2001, (144, 216, 88)),
    ('Precious', 'Playing the Angel', 2005, (240, 128, 144)),
    ('Wrong', 'Sounds of the Universe', 2009, (248, 216, 72)),
    ('Soothe My Soul', 'Delta Machine', 2013, (96, 152, 255)),
    ('Cover Me', 'Spirit', 2017, (232, 136, 72)),
    ('Ghosts Again', 'Memento Mori', 2023, (232, 228, 216)),
]
N = len(TRACKS)


def font(name, size):
    return ImageFont.truetype(FONTS[name.lower() + '.otf'], size)


MED, REG, LIGHT = 'FiraSansCondensed-Medium', 'FiraSansCondensed-Regular', 'FiraSansCondensed-Light'


def text_w(s, f, track=0):
    return sum(f.getlength(c) for c in s) + track * (len(s) - 1) if track else f.getlength(s)


def draw_text(im, x, base, s, f, track=0):
    """Texto com a linha de base em y=base."""
    d = ImageDraw.Draw(im)
    if not track:
        d.text((x, base), s, font=f, fill=255, anchor='ls')
        return
    for c in s:
        d.text((round(x), base), c, font=f, fill=255, anchor='ls')
        x += f.getlength(c) + track


def new(w, h):
    return Image.new('L', (w, h), 0)


def q4(v):
    """cinza 0..255 -> indice 0..3 (suavizacao)"""
    return 0 if v < 44 else 1 if v < 112 else 2 if v < 190 else 3


def tile_idx(im, tx, ty, q=q4):
    px = im.load()
    return tuple(q(px[tx * 8 + x, ty * 8 + y]) for y in range(8) for x in range(8))


def enc(tile, bpp):
    out = bytearray()
    for pl in range(0, bpp, 2):
        for y in range(8):
            for b in (pl, pl + 1):
                out.append(sum(((tile[y * 8 + x] >> b) & 1) << (7 - x) for x in range(8)))
    return bytes(out)


def bgr(c):
    r, g, b = [max(0, min(31, int(round(v / 255 * 31)))) for v in c]
    return r | g << 5 | b << 10


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


BLANK = (0,) * 64
OUT = {}         # nome -> bytes (vira secao .incbin)
DEF = {}         # constantes do data.h

# ---------------------------------------------------------------------------
# BG3 (2bpp): textos fixos de todas as telas
# ---------------------------------------------------------------------------
pool3, pool3_i = [BLANK], {BLANK: 0}


def put3(t):
    if t not in pool3_i:
        pool3_i[t] = len(pool3)
        pool3.append(t)
    return pool3_i[t]


def raw3(tiles):
    """tiles consecutivos, sem deduplicar (fontes, medidores)"""
    base = len(pool3)
    pool3.extend(tiles)
    return base


PRIO = 0x2000
P_WHITE, P_DIM, P_ACC, P_GREY, P_BLINK = 0, 1, 2, 3, 4


class Map3:
    def __init__(self):
        self.m = [PRIO] * 1024

    def blit(self, im, tx, ty, pal):
        for y in range(im.height // 8):
            for x in range(im.width // 8):
                t = put3(tile_idx(im, x, y))
                if t:
                    self.m[(ty + y) * 32 + tx + x] = t | pal << 10 | PRIO

    def bytes(self):
        return struct.pack('<1024H', *self.m)


def line_img(w, h, s, f, base, x=0, track=0, align='l'):
    im = new(w, h)
    tw = text_w(s, f, track)
    if align == 'c':
        x = round((w - tw) / 2)
    elif align == 'r':
        x = round(w - tw)
    draw_text(im, x, base, s, f, track)
    return im


def button(im, x, label, f):
    """botao do controle: pilula branca com a letra vazada; devolve o x final"""
    w = max(13, round(f.getlength(label)) + 8)
    big = Image.new('L', (w * 4, 13 * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * 4 - 1, 51), 26, fill=255)
    im.paste(big.resize((w, 13), Image.LANCZOS), (x, 1))
    ImageDraw.Draw(im).text((x + w / 2, 11), label, font=f, fill=0, anchor='ms')
    return x + w


def dpad(im, x, both):
    d = ImageDraw.Draw(im)
    if both == 'v':
        for k in range(4):
            d.line((x + 4 - k, 2 + k, x + 4 + k, 2 + k), fill=255)
            d.line((x + 4 - k, 12 - k, x + 4 + k, 12 - k), fill=255)
        return x + 9
    for k in range(4):
        d.line((x + k, 7 - k, x + k, 7 + k), fill=255)
        d.line((x + 12 - k, 7 - k, x + 12 - k, 7 + k), fill=255)
    return x + 13


def hints(items):
    """[(tipo, rotulo, texto)] -> barra de ajuda 256x16 centralizada"""
    fb, ft = font('FiraSansCondensed-Bold', 11), font(REG, 13)

    def lay(im, x):
        for i, (kind, lab, txt) in enumerate(items):
            x += 13 if i else 0
            if kind == 'pad':
                x = dpad(im, x, lab)
            else:
                for j, l in enumerate(lab.split()):
                    x = button(im, x + (2 if j else 0), l, fb)
            x += 4
            draw_text(im, x, 12, txt, ft)
            x += round(ft.getlength(txt))
        return x
    w = lay(new(400, 16), 0)
    assert w <= 240, w
    im = new(256, 16)
    lay(im, (256 - w) // 2)
    return im


# fonte do relogio (8x16): 0-9 e ':'
fnum = font(MED, 14)
clock = []
for ch in '0123456789:':
    im = new(8, 16)
    ImageDraw.Draw(im).text((4, 12), ch, font=fnum, fill=255, anchor='ms')
    clock += [tile_idx(im, 0, 0), tile_idx(im, 0, 1)]
DEF['T3_CLOCK'] = raw3(clock)

# barra de progresso: 2 px de altura; 0..8 pixels cheios (3 = cheio, 1 = trilho)
prog = []
for n in range(9):
    t = [0] * 64
    for y in (6, 7):
        for x in range(8):
            t[y * 8 + x] = 3 if x < n else 1
    prog.append(tuple(t))
DEF['T3_PROG'] = raw3(prog)

# mini equalizador (2 tiles de altura -> 8 niveis em 8 px, base na linha 12)
mini = []
for n in range(9):
    im = new(8, 16)
    ImageDraw.Draw(im).rectangle((1, 12 - n, 5, 12), fill=255)
    mini += [tile_idx(im, 0, 0), tile_idx(im, 0, 1)]
DEF['T3_MINI'] = raw3(mini)

# rotulos de estado (10x2 tiles, alinhados a direita)
for nm, s in (('PLAY', 'TOCANDO'), ('PAUSE', 'EM PAUSA'), ('LOAD', 'CARREGANDO')):
    im = line_img(80, 16, s, font(MED, 11), 12, track=1, align='r')
    DEF['T3_ST_' + nm] = raw3([tile_idx(im, x, y) for y in range(2) for x in range(10)])

# --- tela LISTA
mlist = Map3()
mlist.blit(line_img(256, 32, 'DEPECHE MODE', font(LIGHT, 25), 21, x=15, track=3), 0, 1, P_WHITE)
mlist.blit(line_img(176, 16, f'{N} músicas, de 1981 a 2023', font(REG, 13), 14), 2, 4, P_GREY)
mlist.blit(hints([('pad', 'v', 'Escolher'), ('b', 'A', 'Tocar'), ('b', 'B', 'Parar')]), 0, 25, P_WHITE)
# convite, mostrado no rodape enquanto nada toca
inv = line_img(240, 16, 'Escolha uma música e aperte A', font(REG, 14), 12, align='c')
DEF['T3_INVITE'] = raw3([tile_idx(inv, x, y) for y in range(2) for x in range(30)])

# --- tela PALCO
mshow = Map3()
mshow.blit(line_img(128, 16, 'DEPECHE MODE', font(MED, 11), 12, track=2), 2, 1, P_WHITE)
mshow.blit(hints([('b', 'A', 'Pausar'), ('b', 'L R', 'Trocar música'), ('b', 'B', 'Lista')]), 0, 25, P_WHITE)

# --- ABERTURA
mopen = Map3()
mopen.blit(line_img(256, 32, 'DEPECHE MODE', font(LIGHT, 31), 28, track=3, align='c'), 0, 16, P_WHITE)
mopen.blit(line_img(256, 16, 'SOUNDTEST', font(MED, 13), 13, track=7, align='c'), 0, 20, P_GREY)
st = new(256, 16)
fa, fb = font(MED, 15), font('FiraSansCondensed-Bold', 11)
wa = round(fa.getlength('Aperte'))
wt = wa + 6 + max(13, round(fb.getlength('START')) + 8)
x0 = (256 - wt) // 2
draw_text(st, x0, 12, 'Aperte', fa)
button(st, x0 + wa + 6, 'START', fb)
mopen.blit(st, 0, 23, P_BLINK)
mopen.blit(line_img(256, 16, 'Tributo de fã, sem vínculo com a banda', font(REG, 11), 12, align='c'), 0, 25, P_DIM)

# areas dinamicas (trocadas a cada musica por DMA)
TIT_W, ALB_W = 30, 30
DEF['T3_TITLE'] = len(pool3)
pool3 += [BLANK] * (TIT_W * 3)
DEF['T3_ALBUM'] = len(pool3)
pool3 += [BLANK] * (ALB_W * 2)
DEF['T3_NUM'] = len(pool3)
pool3 += [BLANK] * 36
for y in range(3):
    for x in range(TIT_W):
        mshow.m[(17 + y) * 32 + 1 + x] = (DEF['T3_TITLE'] + y * TIT_W + x) | P_WHITE << 10 | PRIO
for y in range(2):
    for x in range(ALB_W):
        mshow.m[(20 + y) * 32 + 1 + x] = (DEF['T3_ALBUM'] + y * ALB_W + x) | P_ACC << 10 | PRIO
for y in range(6):
    for x in range(6):
        mshow.m[(7 + y) * 32 + 13 + x] = (DEF['T3_NUM'] + y * 6 + x) | P_WHITE << 10 | PRIO
for x in range(18):
    mshow.m[22 * 32 + 7 + x] = DEF['T3_PROG'] | P_ACC << 10 | PRIO
assert len(pool3) <= 1024, len(pool3)
OUT['bg3_tiles'] = b''.join(enc(t, 2) for t in pool3)
OUT['map3_list'], OUT['map3_show'], OUT['map3_open'] = mlist.bytes(), mshow.bytes(), mopen.bytes()

# textos por musica: titulo 30x3, disco 30x2, numero 6x6
song_gfx = []
for i, (title, album, year, acc) in enumerate(TRACKS):
    sz = 25
    while text_w(title, font(REG, sz)) > 232:
        sz -= 1
    a = line_img(240, 24, title, font(REG, sz), 18, align='c')
    b = line_img(240, 16, f'{album}, {year}', font(MED, 13), 11, align='c')
    c = new(48, 48)
    ImageDraw.Draw(c).text((24, 38), f'{i + 1:02d}', font=font(LIGHT, 40), fill=255, anchor='ms')
    blob = b''
    for im in (a, b, c):
        blob += b''.join(enc(tile_idx(im, x, y), 2)
                         for y in range(im.height // 8) for x in range(im.width // 8))
    song_gfx.append(blob)
SG = len(song_gfx[0])
DEF['SZ_TITLE'], DEF['SZ_ALBUM'], DEF['SZ_NUM'] = TIT_W * 3 * 16, ALB_W * 2 * 16, 36 * 16
DEF['SZ_SONG'] = SG
DEF['SONGS_BANK'] = 8                  # 8 musicas por banco de 32 KB
for k in range(3):
    OUT[f'song_{k}'] = b''.join(song_gfx[k * 8:k * 8 + 8])
    assert len(OUT[f'song_{k}']) <= 32768

# ---------------------------------------------------------------------------
# BG1/BG2 (4bpp): lista, eclipse, barras do visualizador
# ---------------------------------------------------------------------------
pool4, pool4_i = [BLANK], {BLANK: 0}


def put4(t):
    if t not in pool4_i:
        pool4_i[t] = len(pool4)
        pool4.append(t)
    return pool4_i[t]


PAL_ECL, PAL_BAR, PAL_LIST = 2, 3, 4
m1 = [PAL_LIST << 10] * 2048          # 32x64: cada musica ocupa 16 px, a partir de y=64
flist, fnumr = font(MED, 14), font(REG, 14)
for i, (title, album, year, acc) in enumerate(TRACKS):
    im = new(256, 16)
    draw_text(im, 16, 12, f'{i + 1:02d}', fnumr)
    draw_text(im, 41, 12, title, flist)
    draw_text(im, round(240 - fnumr.getlength(str(year))), 12, str(year), fnumr)
    for y in range(2):
        for x in range(32):
            m1[(8 + i * 2 + y) * 32 + x] = put4(tile_idx(im, x, y)) | PAL_LIST << 10
# a lista da a volta: 3 ultimas antes da primeira, 3 primeiras depois da ultima
for k in range(6):
    m1[(2 + k) * 32:(3 + k) * 32] = m1[(8 + N * 2 - 6 + k) * 32:(9 + N * 2 - 6 + k) * 32]
    m1[(8 + N * 2 + k) * 32:(9 + N * 2 + k) * 32] = m1[(8 + k) * 32:(9 + k) * 32]
OUT['map1_list'] = struct.pack('<2048H', *m1)
n_list = len(pool4)

# --- eclipse: disco escuro, aro de luz, coroa com raios e grao de filme
R, CX, CY, W, H = 40.0, 64.0, 56.0, 128, 112
rnd = random.Random(1981)
rays = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(6, 26), rnd.uniform(.15, .5)) for _ in range(22)]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
ecl = Image.new('L', (W, H), 0)
ep = ecl.load()
for y in range(H):
    for x in range(W):
        acc_v = 0
        for sx, sy in ((.25, .25), (.75, .25), (.25, .75), (.75, .75)):
            dx, dy = x + sx - CX, y + sy - CY
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            glint = max(0.0, math.cos(a + 0.75)) ** 6           # brilho maior no alto a direita
            if r < R:
                v = math.exp(-((r - R) / .8) ** 2) * (.75 + .25 * glint)
            else:
                d = r - R
                ray = sum(w * max(0, math.cos(a - t)) ** (k * 6) for t, k, w in rays)
                fall = math.exp(-d / (3.0 + 2.4 * ray + 3.2 * glint))
                edge = max(0.0, 1 - max(0, r - 47) / 9)         # some antes das bordas do quadro
                v = fall * (.60 + .40 * glint) * edge
                v = max(v, math.exp(-(d / 1.3) ** 2) * (.8 + .2 * glint))
            acc_v += min(1, v) / 4
        if acc_v > .02:
            acc_v += rnd.gauss(0, .022)
        lv = max(0, acc_v) ** .85 * 15
        n = int(lv + (BAYER[y % 4][x % 4] + .5) / 16)
        ep[x, y] = max(0, min(15, n))
mshow1 = [0] * 1024
for y in range(H // 8):
    for x in range(W // 8):
        t = put4(tile_idx(ecl, x, y, q=lambda v: v))
        mshow1[(3 + y) * 32 + 8 + x] = t | (PAL_ECL << 10 if t else 0)
OUT['map1_show'] = struct.pack('<1024H', *mshow1)

# --- barras: 5 celulas por lado do eixo, cada celula com a sua cor (1=eixo .. 5=ponta)
NB, CELLS = 16, 5
DEF['BAR_MAX'] = CELLS * 8
bar = {}
for k in range(CELLS):
    for n in range(1, 9):
        t = [0] * 64
        for y in range(8 - n, 8):           # cresce para cima; embaixo usa espelho vertical
            for x in range(1, 6):
                t[y * 8 + x] = k + 1
        bar[k, n] = put4(tuple(t))
coltab = []
for lv in range(CELLS * 8 + 1):
    for k in range(8):                       # 8 palavras por nivel (so 5 usadas)
        n = max(0, min(8, lv - k * 8)) if k < CELLS else 0
        coltab.append((bar[k, n] | PAL_BAR << 10) if n else 0)
OUT['bar_tab'] = struct.pack(f'<{len(coltab)}H', *coltab)
assert len(pool4) <= 1024, len(pool4)
OUT['bg1_tiles'] = b''.join(enc(t, 4) for t in pool4)
print(f'BG3 {len(pool3)} tiles, BG1/2 {len(pool4)} tiles (lista {n_list})')

# ---------------------------------------------------------------------------
# cores por musica: 5 barras, 15 do eclipse, 3+3 de texto, 4 da faixa da lista
# ---------------------------------------------------------------------------
BONE = (244, 240, 230)
BLACK = (0, 0, 0)
base_pal = [0] * 128


def aa(c):
    return [bgr(mix(BLACK, c, t)) for t in (.28, .60, 1)]


base_pal[1:4] = aa(BONE)
base_pal[5:8] = aa((104, 104, 104))
base_pal[13:16] = aa((168, 166, 160))
OUT['pal_base'] = struct.pack('<128H', *base_pal)

pal_song = b''
for (_, _, _, acc) in TRACKS:
    ecl_p = []
    for k in range(1, 16):
        t = k / 15
        c = mix(BLACK, acc, t / .62) if t < .62 else mix(acc, BONE, (t - .62) / .38)
        ecl_p.append(bgr(c))
    bars = [bgr(mix(BONE, acc, t)) for t in (0, .35, .7, 1, 1)]
    bars[4] = bgr(mix(BLACK, acc, .72))
    txt = aa(acc)
    # faixa da lista: fundo na cor do disco + texto preto suavizado (3 niveis)
    stripe = [bgr(acc)] + [bgr(mix(acc, BLACK, t)) for t in (.28, .62, 1)]
    words = ecl_p + bars + txt + stripe          # 15 + 5 + 3 + 4 = 27
    pal_song += struct.pack('<27H', *words)
DEF['PAL_WORDS'] = 27
OUT['pal_song'] = pal_song

# cor do texto da lista por linha de tela (some nas bordas): 7 passos de 4 linhas
fade = []
for s in range(12):
    t = min(1, (s + 1) / 12) ** 1.2 * .86
    fade += aa(mix(BLACK, BONE, t)) + [0]
OUT['list_fade'] = struct.pack(f'<{len(fade)}H', *fade)

# ---------------------------------------------------------------------------
# visualizador: energia de 16 faixas por linha, a partir dos modulos .it
# ---------------------------------------------------------------------------
DRUM = {'kick': ([1, 1, .8, .45, .2], 0), 'tom': ([.5, .9, .8, .5], 2),
        'snare': ([.35, .7, .9, 1, .8, .6, .4], 5), 'hat': ([.4, .75, .9, .6], 12),
        'ohat': ([.4, .7, .9, .9, .8], 11), 'crash': ([.5, .7, .9, 1, 1, .9, .8], 9)}


def read_it(path):
    d = open(path, 'rb').read()
    o, ni, ns, np_ = struct.unpack('<HHHH', d[32:40])
    speed, bpm = d[50], d[51]
    orders = [x for x in d[0xC0:0xC0 + o] if x < 254]
    p = 0xC0 + o
    inst = [d[q + 4:q + 16].split(b'\0')[0].decode()
            for q in struct.unpack(f'<{ni}I', d[p:p + 4 * ni])]
    p += 4 * ni + 4 * ns
    pats = []
    for q in struct.unpack(f'<{np_}I', d[p:p + 4 * np_]):
        ln, rows = struct.unpack('<HH', d[q:q + 4])
        b = d[q + 8:q + 8 + ln]
        cells, j, r = [[] for _ in range(rows)], 0, 0
        mask, ln_, li, lv, lc = {}, {}, {}, {}, {}
        while j < len(b) and r < rows:
            c = b[j]; j += 1
            if not c:
                r += 1
                continue
            ch = (c - 1) & 63
            if c & 128:
                mask[ch] = b[j]; j += 1
            m = mask[ch]
            note = ins = vol = None
            if m & 1: ln_[ch] = note = b[j]; j += 1
            if m & 2: li[ch] = ins = b[j]; j += 1
            if m & 4: lv[ch] = vol = b[j]; j += 1
            if m & 8: lc[ch] = b[j:j + 2]; j += 2
            if m & 16: note = ln_.get(ch)
            if m & 32: ins = li.get(ch)
            if m & 64: vol = lv.get(ch)
            cells[r].append((ch, note, ins, vol))
        assert rows == 64
        pats.append(cells)
    return orders, pats, inst, speed, bpm


songs = []
its = sorted(glob.glob(os.path.join(ROOT, 'audio', '*.it')))
assert len(its) == N
for si, path in enumerate(its):
    orders, pats, inst, speed, bpm = read_it(path)
    ns = sorted(n for p in pats for r in p for (_, n, i, _) in r
                if n and n < 120 and i and inst[i - 1] not in DRUM and inst[i - 1] != 'hum')
    lo, hi = ns[len(ns) // 50], ns[-1 - len(ns) // 50]
    hi = max(hi, lo + 24)
    blob = bytearray()
    for p in pats:
        voice = {}
        dr = [0.0] * 16
        for r in p:
            dr = [v * .42 for v in dr]
            for ch, note, ins, vol in r:
                if note is None:
                    continue
                if note >= 120:
                    voice.pop(ch, None)
                    continue
                name = inst[ins - 1] if ins else ''
                v = (64 if vol is None or vol > 64 else vol) / 64
                if name in DRUM:
                    prof, at = DRUM[name]
                    for k, e in enumerate(prof):
                        if at + k < 16:
                            dr[at + k] = max(dr[at + k], e * (.55 + .45 * v))
                    voice.pop(ch, None)
                elif name == 'hum':
                    voice[ch] = 'hum'
                else:
                    voice[ch] = [note, .42 + .50 * v]
            lev = list(dr)
            for ch, vv in voice.items():
                if vv == 'hum':          # o hmmm aparece como uma ondinha baixa e parada
                    for b in range(1, 8):
                        lev[b] = max(lev[b], .22 - .05 * abs(b - 4))
                    continue
                pos = (vv[0] - lo) / (hi - lo) * 11 + 1
                for off, g in ((0, 1), (3, .42), (5, .22)):      # fundamental + harmonicos
                    for b in range(16):
                        dist = abs(b - (pos + off))
                        if dist < 2:
                            lev[b] = max(lev[b], vv[1] * g * (1 - dist / 2) ** .8)
                vv[1] *= .86
            q = [min(15, int(round(x * 15))) for x in lev]
            for b in range(0, 16, 2):
                blob.append(q[b] | q[b + 1] << 4)
    assert len(blob) <= 32768, path
    OUT[f'viz_{si:02d}'] = bytes(blob)
    OUT[f'ord_{si:02d}'] = bytes(orders)
    row_s = speed * min(256, 20480 // bpm) * 125e-6     # o timer do SPC vai ate 256
    # a musica acaba 3 s depois da ultima nota (os modulos tem silencio sobrando no fim)
    last = max(o * 64 + r for o, pt in enumerate(orders) for r, cells in enumerate(pats[pt])
               if any(n and n < 120 and not (i and inst[i - 1] == 'hum') and (v or 64) > 2 for _, n, i, v in cells))
    end = min(len(orders) * 64 - 1, last + round(3 / row_s))
    total = round(end * row_s)
    songs.append((len(orders), round(row_s * 60.0988 * 256), total, end))

# ---------------------------------------------------------------------------
# saida
# ---------------------------------------------------------------------------
for f in glob.glob(os.path.join(GFX, '*.bin')):
    os.remove(f)
asm = ['; gerado por recursos/gerar.py - nao editar', '.include "hdr.asm"', '']
small = []
for name, data in OUT.items():
    open(os.path.join(GFX, name + '.bin'), 'wb').write(data)
    if len(data) < 256:
        small.append(name)
        continue
    asm += [f'.SECTION ".dados_{name}" SUPERFREE', f'{name}: .incbin "gfx/{name}.bin"', '.ENDS', '']
asm += ['.SECTION ".dados_pequenos" SUPERFREE']
asm += [f'{n}: .incbin "gfx/{n}.bin"' for n in small] + ['.ENDS', '']
open(os.path.join(ROOT, 'data.asm'), 'w').write('\n'.join(asm))

h = ['// gerado por recursos/gerar.py - nao editar', '#ifndef DATA_H', '#define DATA_H', '#include <snes.h>', '']
h += [f'#define {k} {v}' for k, v in DEF.items()]
h += [f'#define NUM_TRACKS {N}', '']
h += [f'extern char {n};' for n in OUT]
h += [f'#define LEN_{n.upper()} {len(d)}' for n, d in OUT.items() if not n.startswith(('viz_', 'ord_'))]
h += ['', 'const u8 *vizData[] = {' + ', '.join(f'(u8*)&viz_{i:02d}' for i in range(N)) + '};',
      'const u8 *ordData[] = {' + ', '.join(f'(u8*)&ord_{i:02d}' for i in range(N)) + '};',
      'const u16 songOrders[] = {' + ', '.join(str(s[0]) for s in songs) + '};',
      'const u16 songRow88[] = {' + ', '.join(str(s[1]) for s in songs) + '};',
      'const u16 songSecs[] = {' + ', '.join(str(s[2]) for s in songs) + '};',
      'const u16 songProg[] = {' + ', '.join(str(144 * 256 * 64 // s[3]) for s in songs) + '};',
      'const u16 songEnd[] = {' + ', '.join(str(s[3]) for s in songs) + '};',
      '', '#endif', '']
open(os.path.join(ROOT, 'data.h'), 'w').write('\n'.join(h))
print('dados:', sum(map(len, OUT.values())) // 1024, 'KB')
