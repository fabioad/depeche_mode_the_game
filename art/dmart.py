#!/usr/bin/env python3
"""dmart.py — biblioteca de pixel art do Depeche Mode - The Game.

Gera sprites 32x64 (versao SNESMaker) dos integrantes nas 9 eras, com o
traco da secao 5.2 do roteiro:
- contorno escuro colorido (nao preto puro)
- rampas de 3-4 tons por material
- luz de cima e da esquerda
- cabeca grande (~1/5 da altura => ~13px num sprite de 64)

Saida: PNGs 32x64 por frame + folhas de animacao horizontais.

Paleta: indices 0-15; 0 = transparente.
Cada personagem define sua propria rampa.
"""
from __future__ import annotations
from PIL import Image
import os

# ---------------------------------------------------------------------------
# indices semanticos da paleta de um personagem (15 cores + transparente)
# ---------------------------------------------------------------------------
T = 0    # transparente
OUT = 1  # contorno escuro colorido (varia por personagem)
SK1 = 2  # pele clara (luz)
SK2 = 3  # pele media
SK3 = 4  # pele sombra
HR1 = 5  # cabelo claro
HR2 = 6  # cabelo medio
HR3 = 7  # cabelo escuro
UP1 = 8  # roupa superior clara
UP2 = 9  # roupa superior media
UP3 = 10 # roupa superior sombra
BT1 = 11 # calca clara
BT2 = 12 # calca media
BT3 = 13 # calca sombra
SH1 = 14 # sapato claro
SH2 = 15 # sapato escuro

W, H = 32, 64

class SpriteBuilder:
    def __init__(self):
        self.px = [[T] * W for _ in range(H)]

    def p(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.p(xx, yy, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def mirror_lr(self):
        """espelha a imagem horizontalmente"""
        self.px = [list(reversed(row)) for row in self.px]

    def frame(self):
        return [row[:] for row in self.px]


def render_png(px, palette, out_path, scale=1):
    h = len(px); w = len(px[0])
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pxo = img.load()
    for y in range(h):
        for x in range(w):
            c = px[y][x]
            if c == 0:
                continue
            r, g, b = palette[c] if c < len(palette) else (255, 0, 255)
            pxo[x, y] = (r, g, b, 255)
    if scale > 1:
        img = img.resize((w * scale, h * scale), Image.NEAREST)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    return img


def sheet(frames, palette, out_path, scale=2):
    """folha horizontal com os frames lado a lado"""
    w, h = W, H
    img = Image.new('RGBA', (w * len(frames), h), (30, 30, 40, 255))
    for i, f in enumerate(frames):
        for y in range(h):
            for x in range(w):
                c = f[y][x]
                if c == 0:
                    continue
                r, g, b = palette[c] if c < len(palette) else (255, 0, 255)
                img.putpixel((i * w + x, y), (r, g, b, 255))
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    return img


# ---------------------------------------------------------------------------
# ANATOMIA BASE 32x64 — proporcoes beat'em up cabeca grande
#   cabeca: y 4-17   (14px ~ 1/4.5 da altura — grande, estilo FFG)
#   tronco: y 18-38
#   pernas: y 39-58
#   pes:    y 59-63
#   centro x = 16; largura de corpo ~14px (x 9-22)
# ---------------------------------------------------------------------------
def draw_legs(sb, pose='idle', c1=BT1, c2=BT2, c3=BT3):
    """pernas robustas (5px de largura). pose: idle|walk1|walk2|walk3"""
    if pose == 'idle':
        # perna esquerda
        sb.rect(10, 39, 5, 19, c2)
        sb.vline(9, 39, 57, OUT)
        sb.vline(15, 39, 57, OUT)
        sb.vline(10, 39, 44, c1)  # luz esq
        sb.vline(14, 44, 57, c3)  # sombra interna
        # perna direita
        sb.rect(17, 39, 5, 19, c2)
        sb.vline(16, 39, 57, OUT)
        sb.vline(22, 39, 57, OUT)
        sb.vline(21, 44, 57, c3)  # sombra dir
        sb.vline(17, 39, 42, c1)
    elif pose == 'walk1':  # perna esq frente, dir tras
        sb.rect(9, 39, 5, 16, c2); sb.vline(8, 39, 54, OUT); sb.vline(14, 39, 54, OUT)
        sb.vline(9, 39, 43, c1)
        sb.rect(18, 39, 5, 14, c3); sb.vline(17, 39, 52, OUT); sb.vline(23, 39, 52, OUT)
    elif pose == 'walk2':  # passando
        sb.rect(11, 39, 5, 17, c2); sb.vline(10, 39, 55, OUT); sb.vline(16, 39, 55, OUT)
        sb.vline(11, 39, 43, c1)
        sb.rect(17, 39, 5, 17, c2); sb.vline(16, 39, 55, OUT); sb.vline(22, 39, 55, OUT)
        sb.vline(21, 43, 55, c3)
    elif pose == 'walk3':  # perna dir frente
        sb.rect(18, 39, 5, 16, c2); sb.vline(17, 39, 54, OUT); sb.vline(23, 39, 54, OUT)
        sb.vline(18, 39, 43, c1)
        sb.rect(9, 39, 5, 14, c3); sb.vline(8, 39, 52, OUT); sb.vline(14, 39, 52, OUT)
    else:
        return draw_legs(sb, 'idle', c1, c2, c3)


def draw_shoes(sb, pose='idle', c1=SH1, c2=SH2):
    if pose in ('idle', 'walk2'):
        sb.rect(10, 58, 6, 5, c2); sb.rect(10, 58, 6, 1, c1)
        sb.rect(16, 58, 6, 5, c2); sb.rect(16, 58, 6, 1, c1)
        sb.hline(9, 15, 63, OUT); sb.hline(16, 22, 63, OUT)
    elif pose == 'walk1':
        sb.rect(9, 55, 6, 4, c2); sb.rect(9, 55, 6, 1, c1)
        sb.rect(17, 53, 6, 4, c2); sb.rect(17, 53, 6, 1, c1)
    elif pose == 'walk3':
        sb.rect(17, 55, 6, 4, c2); sb.rect(17, 55, 6, 1, c1)
        sb.rect(9, 53, 6, 4, c2); sb.rect(9, 53, 6, 1, c1)

