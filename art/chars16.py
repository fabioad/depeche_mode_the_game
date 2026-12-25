#!/usr/bin/env python3
"""chars16.py — versoes 16x16 dos personagens para o prototipo SNESMaker.

O engine renderiza apenas o tile 16x16 superior de qualquer sprite, entao
o prototipo usa miniaturas estilizadas. A arte final 32x64 e usada no motor
PVSnesLib (M5, metasprites ate 48x88).

Cada personagem: 1 frame idle + 2 frames walk + 1 frame punch.
Saida: JSON com frames indexados pela paleta do projeto + PNGs de referencia.
"""
from PIL import Image
import json, os

# paleta compartilhada do projeto (pal_sprites de fase01)
PAL = [
    (0,0,0), (24,24,32), (248,248,248), (224,40,48), (248,136,40),
    (248,224,48), (64,200,72), (32,128,48), (56,168,248), (40,88,208),
    (168,64,224), (248,128,200), (248,200,152), (168,96,48), (184,192,208), (88,96,120),
]
T = 0; OUT = 1; W2 = 2; RED = 3; SKIN = 12; BROWN = 13; GRAY = 15; GRAYL = 14

# indices de cabelo/roupa reusam cores existentes da pal_sprites:
# cabelo castanho = BROWN(13); platinado = GRAYL(14); loiro = 5(amarelo);
# roupa preta = OUT(1) nao serve -> usar GRAY(15) escuro; pele = SKIN(12)

def base16(hair, hairc, shirt, pants, skin=SKIN):
    """retorna frame 16x16: cabeca grande em cima, corpo minusculo embaixo.
    Estilo 'mini' — chibi de bolso so para prototipo reconhecivel."""
    f = [[T]*16 for _ in range(16)]
    def p(x,y,c):
        if 0<=x<16 and 0<=y<16: f[y][x]=c
    # cabeca x5-10 y1-6
    for y in range(2,7):
        for x in range(5,11):
            p(x,y,skin)
    # cabelo topo
    for x in range(5,11):
        p(x,1,hairc)
    for x in range(4,12):
        if hair=='long': p(x,2,hairc)
    if hair=='curly':
        for x in (4,11): p(x,2,hairc); p(x,3,hairc)
    if hair=='short':
        pass
    if hair=='slick':  # dave: volume no topo
        for x in range(5,11): p(x,0,hairc)
    # olhos
    p(6,4,OUT); p(9,4,OUT)
    # corpo y7-12
    for y in range(7,13):
        for x in range(5,11):
            p(x,y,shirt)
    # bracos
    for y in range(7,11):
        p(4,y,shirt); p(11,y,shirt)
    p(4,11,skin); p(11,11,skin)
    # pernas y13-15
    for y in range(13,16):
        for x in range(5,8): p(x,y,pants)
        for x in range(8,11): p(x,y,pants)
    return f

CHAR16 = {
    'dave':   dict(hair='slick', hairc=BROWN, shirt=GRAY, pants=OUT),
    'martin': dict(hair='curly', hairc=GRAYL, shirt=GRAY, pants=OUT),
    'fletch': dict(hair='short', hairc=BROWN, shirt=GRAY, pants=OUT),
    'alan':   dict(hair='long',  hairc=BROWN, shirt=GRAY, pants=8),
    'vince':  dict(hair='short', hairc=5,     shirt=GRAYL, pants=GRAY),
    # npcs
    'fan':      dict(hair='short', hairc=BROWN, shirt=11, pants=8),
    'paparazzo':dict(hair='short', hairc=OUT,  shirt=13, pants=13),
    'grabb':    dict(hair='short', hairc=GRAYL,shirt=GRAY, pants=GRAY),
    'security': dict(hair='none',  hairc=OUT,  shirt=2,  pants=OUT),
}

def render(f, out, scale=8):
    img = Image.new('RGBA',(16,16),(0,0,0,0))
    for y in range(16):
        for x in range(16):
            c=f[y][x]
            if c==0: continue
            r,g,b = PAL[c] if c<len(PAL) else (255,0,255)
            img.putpixel((x,y),(r,g,b,255))
    img = img.resize((16*scale,16*scale), Image.NEAREST)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)

def frames_json():
    """emite {nome: [frame,...]} pronto para inserir em sprites[].frames"""
    out = {}
    for name, cfg in CHAR16.items():
        idle = base16(**cfg)
        # walk: alternar pernas (linhas 13-15) — deslocar coluna central
        walk = [row[:] for row in idle]
        for y in range(13,16):
            walk[y] = walk[y][:5] + [T] + walk[y][6:10] + [T] + walk[y][11:]
        out[name] = [idle, walk]
    return out

if __name__ == '__main__':
    for name, cfg in CHAR16.items():
        f = base16(**cfg)
        render(f, f'model_sheets/mini_{name}.png')
    json.dump(frames_json(), open('chars16.json','w'))
    print('ok', list(CHAR16))

