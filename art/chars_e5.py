#!/usr/bin/env python3
"""chars_e5.py — integrantes do Depeche Mode era E5 (Violator, 1990) em 32x64.

Referencia visual E5: visual limpo e elegante.
- Dave: cabelo castanho penteado para tras, jaqueta preta, calca preta
- Martin: cachos platinados (loiro quase branco), roupa preta com detalhes
- Fletch: oculos escuros, cabelo castanho curto, o mais alto
- Alan: cabelo liso castanho comprido ate as orelhas, visual tecnico
- Vince: (saiu em 81, mas era E1) — aqui incluido para a fase 01: loiro curto

Estrutura modular: cabeca + torso + pernas montadas por funcoes.
"""
from dmart import *

# ---------------------------------------------------------------------------
# PALETAS por personagem (15 cores + transparente), BGR->RGB normal
# indice: 0 transp, 1 contorno, 2-4 pele, 5-7 cabelo, 8-10 roupa sup, 11-13 calca, 14-15 sapato
# ---------------------------------------------------------------------------
def pal(skin, hair, upper, lower, shoes, outline):
    p = [(0, 0, 0)] * 16
    p[OUT] = outline
    p[SK1], p[SK2], p[SK3] = skin
    p[HR1], p[HR2], p[HR3] = hair
    p[UP1], p[UP2], p[UP3] = upper
    p[BT1], p[BT2], p[BT3] = lower
    p[SH1], p[SH2] = shoes
    return p

SKIN_DAVE = ((252, 214, 172), (228, 178, 132), (188, 134, 92))
SKIN_MARTIN = ((250, 218, 180), (230, 184, 140), (192, 140, 98))
SKIN_FLETCH = ((246, 206, 166), (222, 172, 128), (182, 128, 88))
SKIN_ALAN = ((248, 210, 170), (226, 176, 132), (186, 132, 92))
SKIN_VINCE = ((250, 214, 176), (228, 180, 136), (190, 136, 96))

HAIR_DAVE = ((120, 80, 48), (88, 56, 32), (56, 34, 20))       # castanho escuro
HAIR_MARTIN = ((250, 240, 200), (228, 208, 150), (188, 160, 100))  # platinado
HAIR_FLETCH = ((100, 66, 40), (72, 46, 28), (46, 28, 16))    # castanho
HAIR_ALAN = ((110, 72, 42), (80, 50, 30), (50, 30, 18))      # castanho medio
HAIR_VINCE = ((240, 210, 120), (208, 172, 84), (160, 124, 52))  # loiro

BLACK_LEATHER = ((90, 90, 100), (52, 52, 62), (28, 28, 36))  # couro preto c/ brilho
BLACK_CLOTH = ((70, 70, 82), (42, 42, 54), (24, 24, 32))
BLACK_PANTS = ((56, 56, 68), (36, 36, 46), (20, 20, 28))
JEANS = ((110, 130, 180), (76, 96, 148), (48, 62, 104))
SHOES_BLK = ((70, 70, 78), (34, 34, 40))

PAL_DAVE = pal(SKIN_DAVE, HAIR_DAVE, BLACK_LEATHER, BLACK_PANTS, SHOES_BLK, (30, 22, 30))
PAL_MARTIN = pal(SKIN_MARTIN, HAIR_MARTIN, BLACK_CLOTH, BLACK_PANTS, SHOES_BLK, (26, 20, 28))
PAL_FLETCH = pal(SKIN_FLETCH, HAIR_FLETCH, BLACK_CLOTH, BLACK_PANTS, SHOES_BLK, (26, 20, 28))
PAL_ALAN = pal(SKIN_ALAN, HAIR_ALAN, BLACK_CLOTH, JEANS, SHOES_BLK, (28, 22, 30))
PAL_VINCE = pal(SKIN_VINCE, HAIR_VINCE, ((150, 150, 160), (110, 110, 124), (70, 70, 84)),
                ((120, 120, 134), (88, 88, 102), (56, 56, 68)), SHOES_BLK, (30, 26, 32))


# ---------------------------------------------------------------------------
# CABECAS — centro x=16, topo y=4, rosto olhando para frente-dir (perfil 3/4)
# Cada uma recebe estilo de cabelo caracteristico
# ---------------------------------------------------------------------------
def head_base(sb):
    """rosto base: cranio + pele, sem cabelo nem feicao.
    Cabeca grande ~13px (1/5 da altura), x 10-22, y 5-17."""
    # cranio: elipse larga
    sb.rect(12, 6, 9, 2, SK2)    # topo
    sb.rect(11, 8, 11, 6, SK2)   # laterais
    sb.rect(12, 14, 9, 3, SK2)   # maxilar
    # luz de cima-esquerda
    sb.rect(12, 7, 5, 7, SK1)
    sb.px[8][13] = SK1; sb.px[9][13] = SK1; sb.px[9][14] = SK1
    # sombra direita
    sb.vline(21, 9, 15, SK3)
    sb.px[15][19] = SK3; sb.px[15][20] = SK3; sb.px[16][20] = SK3
    # contorno cranio
    sb.vline(10, 8, 14, OUT); sb.vline(22, 8, 14, OUT)
    sb.hline(12, 20, 5, OUT)
    sb.hline(13, 19, 17, OUT)
    sb.px[7][11] = OUT; sb.px[7][21] = OUT
    sb.px[15][11] = OUT; sb.px[15][21] = OUT
    sb.px[6][13] = OUT; sb.px[6][19] = OUT
    # olhos (y 11-12): pixel escuro duplo — expressivos
    sb.rect(13, 11, 2, 2, OUT)   # olho esq
    sb.px[11][13] = SK1          # brilho olho
    sb.rect(18, 11, 2, 2, OUT)   # olho dir
    # sobrancelhas
    sb.px[10][13] = HR3; sb.px[10][14] = HR3
    sb.px[10][18] = HR3; sb.px[10][19] = HR3
    # nariz
    sb.px[13][16] = SK3; sb.px[12][16] = SK3
    # boca
    sb.rect(15, 15, 3, 1, SK3)
    # orelha esq
    sb.px[11][11] = SK3


def hair_dave_e5(sb):
    """Dave E5: cabelo castanho penteado para tras, alto e volumoso em cima,
    laterais curtas — o visual classico do Violator"""
    # topo alto: sobe ate y2
    sb.rect(12, 2, 9, 3, HR2)
    sb.rect(12, 2, 5, 2, HR1)      # brilho no topo
    sb.hline(11, 21, 1, OUT)
    sb.px[2][11] = OUT; sb.px[2][21] = OUT
    # volume penteado para tras: linhas diagonais
    sb.rect(11, 5, 11, 2, HR2)
    sb.rect(11, 5, 5, 1, HR1)
    # laterais curtas rentes
    sb.rect(11, 7, 2, 3, HR2)
    sb.vline(21, 5, 9, HR3)
    sb.rect(20, 7, 2, 2, HR2)
    # contorno
    sb.vline(10, 4, 8, OUT)
    sb.px[4][11] = OUT; sb.px[4][20] = OUT
    sb.vline(22, 5, 8, OUT)
    # costeletas leves
    sb.px[11][11] = HR2; sb.px[11][21] = HR3


def hair_martin_e5(sb):
    """Martin E5: cachos platinados volumosos"""
    sb.rect(10, 3, 12, 3, HR2)
    sb.rect(11, 3, 5, 2, HR1)
    # cachos laterais
    sb.vline(10, 4, 12, HR2); sb.vline(9, 6, 11, HR2)
    sb.vline(21, 4, 12, HR3); sb.vline(22, 6, 11, HR3)
    # textura de cachos
    for x, y in ((11, 5), (13, 4), (15, 5), (17, 4), (19, 5), (12, 6), (16, 6), (10, 8), (21, 8)):
        sb.px[y][x] = HR1 if x < 16 else HR3
    sb.hline(10, 21, 2, OUT)
    sb.px[5][9] = OUT; sb.px[5][22] = OUT
    sb.vline(9, 6, 11, OUT) if False else None


def hair_fletch_e5(sb):
    """Fletch E5: cabelo curto castanho bem rente + oculos escuros grandes
    estilo aviador (marca registrada)"""
    sb.rect(12, 4, 9, 2, HR2)
    sb.rect(12, 4, 4, 1, HR1)
    sb.hline(11, 21, 3, OUT)
    sb.vline(11, 4, 7, OUT)
    sb.rect(11, 6, 1, 3, HR2)
    sb.vline(21, 4, 8, HR3)
    sb.rect(21, 6, 1, 2, HR2)
    # oculos aviador grandes: cobrem os dois olhos y 10-13
    sb.rect(12, 10, 4, 3, OUT)   # lente esq
    sb.rect(17, 10, 4, 3, OUT)   # lente dir
    sb.hline(16, 16, 11, OUT)    # ponte
    sb.hline(11, 11, 11, OUT)    # haste esq
    sb.hline(21, 22, 11, OUT)    # haste dir
    # brilho nas lentes
    sb.px[11][13] = (90, 90, 110) if False else SK1
    sb.px[11][14] = SK1


def hair_alan_e5(sb):
    """Alan E5: cabelo liso castanho ate as orelhas, repartido"""
    sb.rect(11, 4, 10, 2, HR2)
    sb.rect(11, 4, 4, 2, HR1)
    sb.hline(10, 21, 3, OUT)
    # cortina lisa dos lados ate a mandibula
    sb.vline(10, 4, 14, HR2); sb.vline(11, 6, 13, HR2)
    sb.vline(21, 4, 14, HR3); sb.vline(20, 6, 13, HR2)
    sb.px[15][10] = HR3; sb.px[15][21] = HR3


def hair_vince_e1(sb):
    """Vince E1: loiro curto arrumado, franja lateral"""
    sb.rect(11, 4, 10, 2, HR2)
    sb.rect(11, 4, 6, 2, HR1)
    sb.hline(10, 21, 3, OUT)
    sb.rect(11, 6, 3, 2, HR2)   # franja esq
    sb.vline(21, 4, 8, HR3)


# ---------------------------------------------------------------------------
# TORSOS — y 18-38; bracos variam por pose
# ---------------------------------------------------------------------------
def torso_idle(sb, jacket_open=False):
    """tronco robusto, ombros largos. jacket_open: casaco aberto (Dave)"""
    # pescoco
    sb.rect(14, 16, 5, 3, SK2)
    sb.px[18][14] = SK3; sb.px[18][15] = SK3
    # ombros largos (13px) e tronco
    sb.rect(9, 19, 14, 3, UP2)     # ombros
    sb.rect(10, 22, 12, 14, UP2)   # tronco
    # contorno
    sb.vline(9, 19, 36, OUT); sb.vline(22, 19, 36, OUT)
    sb.hline(9, 22, 18, OUT)
    # luz esq / sombra dir
    sb.vline(10, 22, 34, UP1)
    sb.vline(21, 22, 35, UP3)
    # ziper/gola
    if jacket_open:
        sb.vline(16, 20, 33, SK2)   # peito visivel
        sb.px[20][16] = SK1; sb.px[21][16] = SK1
        sb.vline(15, 20, 33, UP3); sb.vline(17, 20, 33, UP3)
    else:
        sb.vline(16, 20, 34, UP3)   # ziper central
    # bracos parados ao lado do corpo (3px largura — robustos)
    sb.rect(7, 20, 3, 13, UP2)    # braco esq
    sb.vline(6, 20, 33, OUT)
    sb.vline(7, 21, 30, UP1)      # brilho braco
    sb.rect(23, 20, 3, 13, UP2)   # braco dir
    sb.vline(26, 20, 33, OUT)
    sb.vline(25, 22, 32, UP3)
    # maos
    sb.rect(7, 33, 3, 3, SK2)
    sb.rect(23, 33, 3, 3, SK2)
    sb.hline(7, 9, 35, OUT); sb.hline(23, 25, 35, OUT)
    # cintura
    sb.hline(9, 22, 36, UP3)
    sb.hline(10, 21, 37, OUT)


def torso_punch(sb, arm='right'):
    """soco com braco estendido"""
    torso_idle(sb)
    if arm == 'right':
        # limpa braco dir parado
        sb.rect(22, 20, 3, 16, T)
        sb.vline(24, 20, 33, T)
        # braco estendido horizontal
        sb.rect(22, 22, 7, 3, UP2)
        sb.hline(22, 28, 21, OUT); sb.hline(22, 28, 25, OUT)
        # punho
        sb.rect(29, 22, 3, 3, SK2)
        sb.hline(29, 31, 21, OUT); sb.hline(29, 31, 25, OUT)
        sb.vline(31, 22, 24, OUT)


# ---------------------------------------------------------------------------
# MONTAGEM DE FRAMES
# ---------------------------------------------------------------------------
def build_idle(hair_fn, jacket_open=False):
    sb = SpriteBuilder()
    draw_legs(sb, 'idle')
    draw_shoes(sb, 'idle')
    torso_idle(sb, jacket_open)
    head_base(sb)
    hair_fn(sb)
    return sb.frame()


def build_walk(hair_fn, phase, jacket_open=False):
    """phase 0-3: ciclo de andada"""
    sb = SpriteBuilder()
    poses = ['walk1', 'walk2', 'walk3', 'walk2']
    pose = poses[phase % 4]
    draw_legs(sb, pose)
    draw_shoes(sb, pose)
    torso_idle(sb, jacket_open)
    # balanco de bracos: em walk1/walk3 desloca 1px
    if pose in ('walk1', 'walk3'):
        sb.rect(8, 20, 2, 2, T)
        sb.rect(8, 21, 2, 2, UP2)
    head_base(sb)
    hair_fn(sb)
    return sb.frame()


def build_punch(hair_fn, jacket_open=False):
    sb = SpriteBuilder()
    draw_legs(sb, 'idle')
    draw_shoes(sb, 'idle')
    torso_punch(sb, 'right')
    head_base(sb)
    hair_fn(sb)
    return sb.frame()


CHARACTERS = {
    'dave':   (PAL_DAVE, hair_dave_e5, True),
    'martin': (PAL_MARTIN, hair_martin_e5, False),
    'fletch': (PAL_FLETCH, hair_fletch_e5, False),
    'alan':   (PAL_ALAN, hair_alan_e5, False),
    'vince':  (PAL_VINCE, hair_vince_e1, False),
}


def build_all(outdir='model_sheets'):
    for name, (palette, hair_fn, jopen) in CHARACTERS.items():
        frames = {
            'idle': build_idle(hair_fn, jopen),
            'walk1': build_walk(hair_fn, 0, jopen),
            'walk2': build_walk(hair_fn, 1, jopen),
            'walk3': build_walk(hair_fn, 2, jopen),
            'punch': build_punch(hair_fn, jopen),
        }
        order = ['idle', 'walk1', 'walk2', 'walk3', 'punch']
        sheet([frames[k] for k in order], palette,
              f'{outdir}/{name}_e5_sheet.png', scale=3)
        # frames individuais
        for k, fr in frames.items():
            render_png(fr, palette, f'{outdir}/{name}_e5_{k}.png', scale=3)
        print(f'{name}: sheet + {len(frames)} frames')


if __name__ == '__main__':
    build_all()

