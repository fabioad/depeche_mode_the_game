#!/usr/bin/env python3
"""npcs.py — NPCs e inimigos basicos em 32x64 (versao SNESMaker).

M1 exige: um fa, um paparazzo e o Sr. Grabb 1981.
Adicionado: seguranca (inimigo comum da fase 01).
"""
from dmart import *
from chars_e5 import pal, torso_idle, torso_punch, head_base, draw_legs, draw_shoes

# ---------------------------------------------------------------------------
# paletas NPC
# ---------------------------------------------------------------------------
SKIN = ((250, 212, 170), (228, 178, 132), (188, 134, 92))

# fa euforico: roupa colorida jovem, camiseta rosa, jeans
PAL_FAN = pal(SKIN, ((120, 80, 48), (88, 56, 32), (56, 34, 20)),
              ((250, 130, 170), (220, 80, 130), (170, 48, 92)),   # camiseta rosa
              ((110, 130, 180), (76, 96, 148), (48, 62, 104)),    # jeans
              ((200, 200, 210), (120, 120, 130)),                 # tenis claros
              (32, 24, 30))

# paparazzo: casaco bege, camera na mao, calca marrom
PAL_PAP = pal(SKIN, ((60, 50, 44), (42, 34, 28), (26, 20, 16)),
              ((210, 190, 150), (180, 156, 116), (134, 112, 80)),  # casaco bege
              ((120, 90, 60), (90, 66, 44), (60, 42, 28)),         # calca marrom
              ((70, 60, 50), (40, 34, 28)),
              (34, 26, 22))

# Sr. Grabb 1981: empresario bigodudo de terno cinza, gravata vermelha
PAL_GRABB = pal(((246, 200, 160), (220, 168, 122), (180, 124, 84)),
                ((80, 80, 88), (56, 56, 64), (34, 34, 40)),        # cabelo grisalho
                ((120, 120, 132), (88, 88, 100), (58, 58, 68)),    # terno cinza
                ((100, 100, 112), (72, 72, 84), (46, 46, 56)),     # calca cinza
                ((60, 50, 44), (32, 26, 22)),
                (30, 24, 28))

# seguranca: grande, camisa branca, calca preta, careca
PAL_SEC = pal(((240, 196, 155), (216, 166, 122), (176, 122, 82)),
              ((40, 36, 32), (28, 24, 20), (16, 14, 12)),          # cabelo quase nada
              ((230, 230, 235), (200, 200, 210), (150, 150, 165)),  # camisa branca
              ((56, 56, 68), (36, 36, 46), (20, 20, 28)),
              ((50, 50, 56), (26, 26, 30)),
              (28, 24, 26))


# ---------------------------------------------------------------------------
# cabelos / cabecas especificas
# ---------------------------------------------------------------------------
def hair_fan(sb):
    """fa: cabelo jovem bagunçado"""
    sb.rect(11, 4, 11, 2, HR2)
    sb.rect(12, 4, 5, 1, HR1)
    sb.hline(10, 21, 3, OUT)
    for x, y in ((11, 5), (14, 5), (17, 5), (20, 5), (13, 6), (18, 6)):
        sb.px[y][x] = HR1
    sb.vline(11, 5, 9, HR2); sb.vline(21, 4, 9, HR3)


def hair_paparazzo(sb):
    """paparazzo: cabelo ralo/comeco de calvicie"""
    sb.rect(12, 4, 8, 1, HR2)
    sb.vline(11, 5, 9, HR2); sb.vline(21, 5, 9, HR3)
    sb.hline(11, 21, 3, OUT)


def head_grabb(sb):
    """Sr. Grabb: careca no topo, cabelo grisalho nas laterais, bigode"""
    # laterais grisalhas
    sb.vline(11, 7, 13, HR2); sb.vline(21, 7, 13, HR3)
    sb.rect(11, 7, 2, 2, HR1)
    # bigode preto-grisalho
    sb.rect(14, 14, 5, 1, HR3)
    sb.px[14][13] = HR3; sb.px[14][19] = HR3
    # monoculo/lente? nao — sobrancelhas grossas
    sb.rect(13, 10, 2, 1, HR3); sb.rect(18, 10, 2, 1, HR3)


def head_security(sb):
    """seguranca: careca total + expressao brava"""
    # sem cabelo; contorno da cabeca cobre
    sb.hline(12, 20, 5, OUT)
    sb.px[6][13] = OUT; sb.px[6][19] = OUT
    sb.px[5][14] = SK1  # brilho na careca
    # sobrancelhas grossas bravas
    sb.rect(12, 10, 3, 1, OUT); sb.rect(18, 10, 3, 1, OUT)
    # queixo grande
    sb.rect(14, 16, 5, 1, SK3)


# ---------------------------------------------------------------------------
# torsos especificos
# ---------------------------------------------------------------------------
def torso_fan(sb, cheering=False):
    torso_idle(sb, False)
    if cheering:
        # bracos para cima
        sb.rect(8, 20, 2, 13, T)
        sb.rect(22, 20, 2, 13, T)
        sb.rect(7, 15, 2, 7, UP2)   # braco esq levantado
        sb.rect(23, 15, 2, 7, UP2)
        sb.rect(7, 13, 2, 2, SK2)   # maos
        sb.rect(23, 13, 2, 2, SK2)
        sb.vline(6, 13, 21, OUT); sb.vline(25, 13, 21, OUT)
        sb.vline(9, 14, 20, OUT); sb.vline(22, 14, 20, OUT) if False else None


def torso_paparazzo(sb):
    torso_idle(sb, False)
    # camera na mao direita (caixinha preta na frente do peito)
    sb.rect(19, 24, 5, 4, (30, 30, 36) if False else BT3)
    sb.rect(20, 25, 2, 2, (200, 200, 210) if False else SK1)  # lente
    sb.hline(19, 23, 23, OUT); sb.hline(19, 23, 28, OUT)
    sb.vline(19, 24, 27, OUT); sb.vline(23, 24, 27, OUT)


def torso_grabb(sb):
    torso_idle(sb, False)
    # gravata vermelha
    sb.vline(16, 20, 30, (200, 40, 48) if False else 3)
    sb.px[31][16] = UP3
    # abrir paleto: linhas de lapela
    sb.vline(14, 20, 26, UP3); sb.vline(18, 20, 26, UP3)
    # pança de empresario: tronco mais largo
    sb.rect(10, 30, 12, 6, UP2)
    sb.vline(9, 30, 35, OUT); sb.vline(22, 30, 35, OUT)
    sb.hline(10, 21, 36, UP3)


def torso_security(sb):
    """seguranca: tronco largo e forte"""
    torso_idle(sb, False)
    # alarga tronco
    sb.rect(9, 19, 14, 3, UP2)
    sb.rect(10, 22, 12, 14, UP2)
    sb.vline(9, 19, 36, OUT); sb.vline(22, 19, 36, OUT)
    sb.vline(11, 22, 34, UP1)
    # bracos grossos
    sb.rect(7, 20, 3, 13, UP2)
    sb.rect(23, 20, 3, 13, UP2)
    sb.vline(6, 20, 33, OUT); sb.vline(26, 20, 33, OUT)
    sb.rect(7, 33, 3, 3, SK2); sb.rect(23, 33, 3, 3, SK2)


# ---------------------------------------------------------------------------
# builders
# ---------------------------------------------------------------------------
def make_char(palette, hair_or_head_fn, torso_fn, torso_args, outdir, prefix):
    def build_idle():
        sb = SpriteBuilder()
        draw_legs(sb, 'idle')
        draw_shoes(sb, 'idle')
        torso_fn(sb, *torso_args)
        if torso_fn is not torso_grabb and torso_fn is not torso_security:
            head_base(sb)
        else:
            head_base(sb)
        hair_or_head_fn(sb)
        return sb.frame()

    frames = {'idle': build_idle()}
    sheet([frames['idle']], palette, f'{outdir}/{prefix}_sheet.png', scale=3)
    render_png(frames['idle'], palette, f'{outdir}/{prefix}_idle.png', scale=3)
    print(prefix, 'ok')


if __name__ == '__main__':
    outdir = 'model_sheets'
    make_char(PAL_FAN, hair_fan, torso_fan, (True,), outdir, 'fan')
    make_char(PAL_PAP, hair_paparazzo, torso_paparazzo, (), outdir, 'paparazzo')
    make_char(PAL_GRABB, head_grabb, torso_grabb, (), outdir, 'grabb1981')
    make_char(PAL_SEC, head_security, torso_security, (), outdir, 'security')

