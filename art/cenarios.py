#!/usr/bin/env python3
"""Gera cenarios pixel-art de 12 telas para as cinco fases SNES.

BG1: ruas, predios, interiores, objetos e chao, em mapa de colunas transmitido
conforme a camera anda. BG2: skyline/cielo, 512 px, parallax a 1/4 da camera.
Uso: python3 art/cenarios.py
"""
import math
import os
import random
from PIL import Image

from cenario_base import Tela, converte

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game', 'gfx')
PREV = os.path.join(ROOT, 'art', 'cenarios')
os.makedirs(PREV, exist_ok=True)
W, H = 3072, 224
SOBE = 32     # os predios sobem 32 px (4 tiles): o chao cobre toda a area onde se anda (y 150 a 190)
PISO = 139    # topo do chao


def c(v):
    return v


def chao(t, topo, cor, borda, baixo, junta=None):
    """chao; o que vem antes dele na funcao do trecho e predio (sobe SOBE px)"""
    t.oy = 0
    topo = PISO
    t.r(0, topo, t.w, H - topo, cor)
    t.r(0, topo, t.w, 3, borda)
    t.r(0, 207, t.w, 17, baixo)
    if junta:
        for x in range(0, t.w, 32):
            t.l(((x, topo+4), (x-8, 206)), junta)


def janela(t, x, y, w, h, parede, vidro, luz, escuro):
    t.box(x, y, w, h, parede, luz, escuro)
    t.r(x+3, y+3, w-6, h-6, vidro)
    t.r(x+3, y+3, w-6, 1, luz)
    t.r(x+w//2, y+3, 2, h-6, escuro)
    t.r(x+3, y+h-4, w-6, 1, escuro)


def poste(t, x, y, metal, luz):
    t.box(x, y, 3, 166-y, metal, luz, metal)
    t.box(x-7, y, 18, 3, metal, luz, metal)
    t.e(x-7, y+2, 12, 6, luz)
    t.r(x-5, y+4, 8, 2, metal)


def bill(t, x, y, w, h, bg, borda, titulo, texto, sub=None):
    t.box(x, y, w, h, bg, borda, borda)
    t.mold(x+3,y+3,w-6,h-6,bg,borda)
    t.txt(x+10,y+7,titulo,sub or borda,2)
    if texto: t.txt(x+10,y+h-18,texto,borda,1)


def escada(t, x, y, cor, hi, deg=6):
    for k in range(deg):
        t.box(x+k*13, y-k*6, 13, 6, cor, hi, cor)
    t.l(((x+2,y-1),(x+deg*13,y-deg*6-1)),hi,2)


# ---------- 01: basildon, loja de discos, boate londrina ----------
C1 = dict(sky=(30,35,51), sky2=(54,60,82), far=(64,71,93), near=(39,43,59),
          wall=(107,101,99), wall2=(153,137,116), brick=(119,73,67), mortar=(77,58,58),
          trim=(188,179,151), light=(244,202,108), dark=(29,28,39), road=(48,49,58),
          curb=(124,123,120), mark=(227,203,116), blue=(73,129,164), red=(210,58,82),
          neon=(248,97,128), glass=(50,80,102), green=(64,102,84), pale=(214,214,201))


def bg01(t, p):
    t.grad(0,0,512,160,[p['sky'],p['sky2'],p['far']])
    rnd=random.Random(101)
    for x in range(0,540,20):
        y=rnd.choice((56,64,70,76,82,90))
        col=p['near'] if x%3 else p['far']
        t.r(x,y,19,143-y,col)
        for yy in range(y+7,132,13):
            for xx in range(x+4,x+18,8):
                t.r(xx,yy,3,5,p['light'] if (xx*13+yy)%5 else p['dark'])
    t.r(0,146,512,70,p['near'])


def bairro(t, x0, p, variant):
    t.oy = -SOBE
    r=random.Random(42+variant)
    for i in range(8):
        x=x0+i*128
        tel=r.randrange(18,38,4)
        pared=p['brick'] if (i+variant)%3 else p['wall']
        t.tijolo(x,43+tel,124,123-tel,pared,p['mortar'],p['wall2'])
        t.p(((x,43+tel),(x+10,29+tel),(x+114,29+tel),(x+124,43+tel)),p['dark'])
        t.r(x+7,40+tel,112,3,p['trim'])
        for j in range(2):
            janela(t,x+10+j*59,62+tel,40,38,p['trim'],p['glass'],p['pale'],p['dark'])
            t.r(x+13+j*59,69+tel,34,15,p['blue'] if i%2 else p['light'])
        t.box(x+47,121,34,46,p['dark'],p['trim'],p['mortar'])
        t.r(x+52,125,25,42,p['brick'])
        t.r(x+69,143,2,2,p['light'])
        t.box(x,165,124,5,p['wall'],p['trim'],p['mortar'])
        if i in (1,4,6): poste(t,x+122,61,p['dark'],p['light'])
        if i in (2,5):
            t.box(x+30,175,50,3,p['dark'],p['pale'],p['dark'])
            t.r(x+31,178,2,12,p['dark']);t.r(x+78,178,2,12,p['dark'])
        if i==3:
            bill(t,x+5,37,112,31,p['blue'],p['pale'],'BASILDON','81',p['light'])
    chao(t,171,p['road'],p['curb'],p['dark'],p['mortar'])
    for x in range(x0,x0+1024,66): t.r(x+15,193,27,2,p['mark'])
    t.ruido(x0,142,1024,62,(p['curb'],p['dark']),8,32,16,variant)


def loja(t,x0,p):
    t.oy = -SOBE
    for i in range(4):
        x=x0+i*256
        t.tijolo(x,42,255,129,p['brick'],p['mortar'],p['wall2'])
        t.box(x+4,49,248,5,p['dark'],p['trim'],p['dark'])
        janela(t,x+14,63,80,54,p['trim'],p['glass'],p['pale'],p['dark'])
        janela(t,x+162,63,80,54,p['trim'],p['glass'],p['pale'],p['dark'])
        t.r(x+18,66,72,47,p['near']);t.r(x+166,66,72,47,p['near'])
        for j in range(3):
            t.e(x+24+j*20,76,15,15,p['dark']); t.e(x+29+j*20,81,5,5,p['light'])
            t.e(x+172+j*20,76,15,15,p['dark']);t.e(x+177+j*20,81,5,5,p['red'])
        t.box(x+105,100,46,69,p['dark'],p['trim'],p['dark'])
        t.r(x+110,104,36,59,p['glass'])
        t.r(x+126,104,2,59,p['trim'])
        bill(t,x+71,27,114,34,p['dark'],p['light'],'RECORDS','SYNTHPOP',p['red'])
        t.box(x+98,149,60,3,p['dark'],p['pale'],p['dark'])
        t.r(x+22,120,74,24,p['wall2']);t.txt(x+28,125,'45 RPM',p['dark'])
        for q in range(8): t.box(x+24+q*8,148,5,20,p['dark'],p['trim'],p['dark'])
    chao(t,171,p['road'],p['curb'],p['dark'],p['mortar'])
    for x in range(x0,x0+1024,80): t.r(x+12,193,35,2,p['mark'])


def clube(t,x0,p):
    t.oy = -SOBE
    t.r(x0,32,1024,138,p['dark'])
    for i in range(8):
        x=x0+i*128
        t.box(x,32,128,100,p['brick'],p['wall2'],p['mortar'])
        t.p(((x,32),(x+128,32),(x+116,60),(x+12,60)),p['dark'])
        t.box(x+8,60,112,8,p['blue'],p['pale'],p['dark'])
        t.mold(x+15,75,42,52,p['glass'],p['trim'],3)
        t.mold(x+70,75,42,52,p['glass'],p['trim'],3)
        t.p(((x+18,79),(x+32,79),(x+51,121)),p['red'])
        t.p(((x+73,121),(x+102,79),(x+109,79)),p['red'])
        t.box(x,131,128,7,p['trim'],p['pale'],p['dark'])
        for j in range(3):
            t.r(x+j*40,138,6,32,p['brick'])
            t.r(x+j*40+4,146,2,20,p['neon'])
        t.e(x+55,23,19,18,p['pale']);t.e(x+60,28,9,9,p['neon'])
        if i in (1,4): bill(t,x+7,81,114,36,p['dark'],p['neon'],'DISCO','DANCE',p['blue'])
        if i==7: bill(t,x+5,81,118,36,p['dark'],p['neon'],'THE CLUB','LONDON',p['blue'])
    chao(t,171,p['near'],p['red'],p['dark'])
    for yy in (148,159,170,181,192,203):
        t.r(x0,yy,1024,1,p['red'])
    for x in range(x0,x0+1024,34):
        t.r(x,142,1,65,p['blue'])
        for j in range(6):
            if (x//34+j)%3==0: t.r(x+2,143+j*11,30,7,p['glass'])
    t.r(x0,139,1024,3,p['trim'])


def fase01(t,b,p):
    bg01(b,p);bairro(t,0,p,0);loja(t,1024,p);clube(t,2048,p)


# ---------- 02: estudio branco, corredores, campo de trigo ----------
C2 = dict(sky=(83,95,122),sky2=(180,177,157),far=(218,191,118),near=(151,142,122),
          wall=(224,226,219),wall2=(194,199,199),brick=(242,240,228),mortar=(179,183,181),
          trim=(250,250,240),light=(247,209,96),dark=(35,46,65),road=(203,202,191),
          curb=(155,154,152),mark=(255,246,203),blue=(46,102,202),red=(224,65,57),
          neon=(243,211,94),glass=(118,162,192),green=(77,117,96),pale=(246,238,211))


def bg02(b,p):
    b.grad(0,0,512,150,[p['sky'],p['sky2'],p['far']])
    for x in range(0,512,19):
        y=119+int(6*math.sin(x/18))
        b.p(((x,y),(x+20,y-3),(x+22,164),(x,164)),p['near'])
    for x in range(0,512,36):
        b.l(((x,156),(x+18,107)),p['light'],2)
        b.l(((x+10,157),(x+29,118)),p['pale'],2)


def estudio(t,x0,p):
    t.oy = -SOBE
    t.r(x0,0,1024,171,p['wall'])
    for i in range(8):
        x=x0+i*128
        t.box(x,19,128,8,p['trim'],p['wall2'],p['mortar'])
        t.box(x+3,27,122,99,p['brick'],p['trim'],p['mortar'])
        t.r(x+12,32,101,91,p['wall'])
        t.mold(x+15,42,96,60,p['brick'],p['wall2'],3)
        if i%2:








































































C3 = dict(sky=(68,149,213),sky2=(151,202,222),far=(75,139,169),near=(46,82,120),
          wall=(164,170,159),wall2=(194,192,163),brick=(125,128,128),mortar=(62,81,96),
          trim=(238,223,179),light=(239,198,97),dark=(26,51,76),road=(55,68,83),
          curb=(125,134,139),mark=(233,226,182),blue=(40,107,162),red=(198,74,77),
          neon=(233,172,85),glass=(70,140,181),green=(50,112,83),pale=(245,234,191))


def bg03(b,p):

















































            bill(t,x+8,102,94,28,p['dark'],p['neon'],'MONEY','EVERYTHING',p['light'])
    t.r(x0,134,1024,13,p['mortar'])
    for x in range(x0,x0+1024,64):
        t.r(x,134,7,13,p['wall']);t.r(x+14,136,50,1,p['trim'])
    chao(t,171,p['road'],p['curb'],p['dark'])
    for x in range(x0,x0+1024,64): t.r(x+17,193,34,2,p['mark'])
    for x in range(x0,x0+1024,256):
        t.box(x+11,155,86,13,p['green'],p['pale'],p['dark'])
        t.e(x+22,163,15,12,p['dark']);t.e(x+74,163,15,12,p['dark'])


def praia(t,x0,p):
    t.oy = -SOBE
    t.r(x0,96,1024,72,p['blue'])
    for y in range(97,166,11):
        for x in range(x0,x0+1024,26):
            if (x+y)%3: t.r(x+(y%10),y,14,1,p['sky2'])
    t.r(x0,128,1024,3,p['pale'])
    for i in range(8):
        x=x0+i*128
        if i in (1,3,6):
            t.box(x+4,98,113,5,p['red'],p['pale'],p['dark'])
            for j in range(4): t.r(x+5+j*27,101,25,10,p['pale'] if j%2 else p['red'])
            t.r(x+16,110,3,60,p['dark']);t.r(x+103,110,3,60,p['dark'])
            t.r(x+22,146,71,4,p['green'])
        if i in (2,5):
            t.p(((x+24,156),(x+49,114),(x+82,156)),p['pale'])
            t.r(x+47,153,3,18,p['dark'])
            t.r(x+25,148,58,2,p['red'])
        if i in (0,4):
            t.e(x+20,150,17,15,p['green']);t.e(x+77,153,20,15,p['green'])
    chao(t,171,p['light'],p['pale'],p['near'])
    t.ruido(x0,142,1024,64,(p['far'],p['neon'],p['pale']),30,32,16,9)


def fase03(t,b,p):
    bg03(b,p);cafe(t,0,p);avenida(t,1024,p);praia(t,2048,p)


# ---------- 04: porto, conves, ponte de comando e casario ----------
C4 = dict(sky=(77,93,110),sky2=(130,142,151),far=(177,174,166),near=(77,91,105),
          wall=(87,99,105),wall2=(143,145,142),brick=(103,113,117),mortar=(53,64,70),
          trim=(205,197,179),light=(230,211,153),dark=(27,37,47),road=(77,89,96),
          curb=(130,132,132),mark=(203,190,155),blue=(52,86,111),red=(172,73,70),
          neon=(182,158,130),glass=(70,108,128),green=(68,107,105),pale=(217,219,207))


def bg04(b,p):
















































































C5 = dict(sky=(24,17,39),sky2=(55,40,76),far=(86,64,112),near=(38,32,55),
          wall=(75,69,93),wall2=(111,101,123),brick=(91,81,106),mortar=(41,37,58),
          trim=(196,186,177),light=(230,194,149),dark=(24,22,36),road=(57,55,73),
          curb=(117,111,119),mark=(197,180,165),blue=(78,79,123),red=(189,76,111),
          neon=(230,124,172),glass=(78,72,101),green=(76,107,93),pale=(230,220,203))


def bg05(b,p):












    for i in range(8):
        x=x0+i*128
        t.tijolo(x,45,128,126,p['brick'],p['mortar'],p['wall2'])
        t.mold(x+7,65,114,63,p['glass'],p['trim'],3)
        t.r(x+58,69,3,56,p['dark'])
        for k in range(3):
            t.r(x+13+k*33,77,29,5,p['pale'])
            for j in range(3): t.r(x+14+k*33,87+j*7,25,1,p['wall2'])
        t.box(x,134,128,7,p['wall2'],p['trim'],p['dark'])
        t.r(x+13,144,104,28,p['dark'])
        if i%2:
            t.box(x+12,148,47,18,p['wall2'],p['pale'],p['dark'])
            t.r(x+16,151,39,11,p['pale']);t.r(x+20,154,24,2,p['dark'])
            t.r(x+35,166,3,5,p['dark'])
            t.box(x+68,149,39,6,p['trim'],p['pale'],p['mortar'])
            t.r(x+73,155,2,16,p['dark']);t.r(x+101,155,2,16,p['dark'])
        else:
            t.r(x+64,141,47,27,p['wall2'])
            for j in range(4): t.r(x+67,144+j*5,36,3,p['pale'])
        if i in (2,6): bill(t,x+2,36,124,27,p['dark'],p['neon'],'TABLOID','EXTRA! EXTRA!',p['pale'])
    chao(t,171,p['road'],p['curb'],p['dark'],p['mortar'])
    for x in range(x0,x0+1024,50): t.r(x,183,1,21,p['wall'])


def arquivos(t,x0,p):
    t.oy = -SOBE
    t.r(x0,12,1024,159,p['near'])
    for i in range(8):
        x=x0+i*128
        t.box(x,16,128,141,p['brick'],p['wall2'],p['mortar'])
        t.r(x+10,24,108,112,p['dark'])
        for j in range(3):
            yy=34+j*35
            t.box(x+13,yy,102,5,p['wall2'],p['trim'],p['mortar'])
            for k in range(9):
                xx=x+17+k*11
                t.r(xx,yy-17,9,16,p['pale'])
                t.r(xx+2,yy-15,5,2,p['red'] if (i+j+k)%3 else p['blue'])
                t.r(xx+2,yy-5,5,1,p['wall'])
        t.box(x,144,128,12,p['wall'],p['trim'],p['mortar'])
        if i in (1,4,7):
            t.r(x+10,127,112,10,p['red']);t.txt(x+21,128,'RUMOURS',p['pale'])
    chao(t,171,p['road'],p['curb'],p['dark'])
    for x in range(x0,x0+1024,52):
        t.r(x+6,187,19,1,p['wall2']);t.r(x+35,198,11,1,p['wall2'])


def grafica(t,x0,p):
    t.oy = -SOBE
    t.r(x0,21,1024,150,p['dark'])
    for i in range(8):
        x=x0+i*128
        t.box(x,36,128,122,p['wall'],p['trim'],p['mortar'])
        t.r(x+8,44,111,109,p['near'])
        t.box(x+6,61,116,9,p['trim'],p['pale'],p['dark'])
        t.r(x+3,69,5,90,p['dark'])
        t.r(x+121,69,5,90,p['dark'])
        t.r(x+16,80,96,52,p['glass'])
        for j in range(3):
            xx=x+22+j*31
            t.e(xx,89,26,25,p['dark']);t.e(xx+4,93,18,17,p['wall2'])
            t.e(xx+7,96,12,11,p['trim']);t.e(xx+10,99,6,5,p['dark'])
        t.box(x+13,132,102,8,p['wall2'],p['pale'],p['dark'])
        t.r(x+19,143,90,20,p['road'])
        for j in range(3):
            t.r(x+22+j*29,143,24,16,p['pale'])
            t.r(x+25+j*29,147,17,1,p['dark']);t.r(x+25+j*29,151,10,1,p['dark'])
        if i in (2,5): bill(t,x+16,38,96,22,p['dark'],p['neon'],'PRESS','NO LIES',p['pale'])
    chao(t,171,p['road'],p['curb'],p['dark'])
    for x in range(x0,x0+1024,35):
        t.r(x,185,24,3,p['wall2']);t.r(x,188,27,2,p['dark'])
        t.r(x+4,199,20,2,p['wall'])


def fase05(t,b,p):
    bg05(b,p);redacao(t,0,p);arquivos(t,1024,p);grafica(t,2048,p)


# ---- plano duplo: as mesmas coordenadas de game/main.c (plat_x0, bur_x0) ----
# tiles inteiros de 8 px, em cores que o cenario ja usa, para nao estourar os 832 tiles
PLAT = [
    (360, 520, 2000, 2160),
    (400, 560, 2040, 2200),
    (340, 500, 1980, 2140),
    (420, 580, 2080, 2240),
    (380, 540, 1920, 2080),
]
BUR = [(1380, 1428), (1320, 1368), (1460, 1508), (1280, 1328), (1540, 1588)]
ESC = 32


def cheio(t, x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    x0, y0 = x & ~7, y & ~7
    x1, y1 = (x + w + 7) & ~7, (y + h + 7) & ~7
    t.oy = 0
    t.r(x0, y0, x1 - x0, y1 - y0, c)


def plano_duplo(t, fase, p):
    """palco no fundo da rua, escadas nas pontas e um buraco no meio do caminho"""
    deck, parede, degrau, borda = p['trim'], p['dark'], p['wall'], p['light']
    a, b, c, d = PLAT[fase]
    for x0, x1 in ((a, b), (c, d)):
        cheio(t, x0, 104, x1 - x0, 8, borda)
        cheio(t, x0, 112, x1 - x0, 32, deck)
        cheio(t, x0, 144, x1 - x0, 8, parede)
        for s in range(4):
            cheio(t, x0 - ESC + s * 8, 152 - s * 10, 8, 24 + s * 10, degrau)
        for s in range(4):
            cheio(t, x1 + s * 8, 122 + s * 10, 8, 54 - s * 10, degrau)
    hx0, hx1 = BUR[fase]
    cheio(t, hx0 - 8, 136, hx1 - hx0 + 16, 8, borda)
    cheio(t, hx0 - 8, 168, hx1 - hx0 + 16, 8, borda)
    cheio(t, hx0 - 8, 144, 8, 24, borda)
    cheio(t, hx1, 144, 8, 24, borda)
    cheio(t, hx0, 144, hx1 - hx0, 24, p['dark'])


# ------------------------------------------------------------------ compila
FASES = [(fase01,C1),(fase02,C2),(fase03,C3),(fase04,C4),(fase05,C5)]


def main():
    for i,(faz,p) in enumerate(FASES,1):
        t,b=Tela(W),Tela(512)
        faz(t,b,p)
        plano_duplo(t, i - 1, p)
        # BG1 so vai ate 28 tiles: sobra o ultimo tile para a barra de vida
        t.im.save(os.path.join(PREV,f'fase{i:02d}.png'))
        b.im.save(os.path.join(PREV,f'fase{i:02d}_fundo.png'))
        til,pal,m1,m2=converte(f'fase{i:02d}',t.im,b.im,p['sky'])
        for ext,data in (('pic',til),('pal',pal),('map',m1),('far',m2)):
            open(os.path.join(OUT,f'fase{i:02d}.{ext}'),'wb').write(data)
        for k in range(3):
            t.im.crop((k*1024,0,(k+1)*1024,224)).resize((512,112),Image.Resampling.NEAREST).save(
                os.path.join(PREV,f'fase{i:02d}_trecho{k+1}.png'))
        print(f'fase{i:02d}: {len(til)//32} tiles, {len(m1)//56} colunas BG1, mapa BG2 {len(m2)} bytes')


if __name__=='__main__':
    main()
