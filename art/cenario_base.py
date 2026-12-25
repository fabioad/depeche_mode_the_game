"""cenario_base.py - ferramentas de desenho e conversao dos cenarios (ver cenarios.py)."""
import os
import random
import struct

from PIL import Image, ImageDraw

import inimigos
from lutadores import LETRAS

ALT = 224
FONTE = dict(LETRAS)
FONTE.update(inimigos.LETRAS)
FONTE['!'] = '00100 00100 00100 00100 00000 00100'
FONTE['-'] = '00000 00000 11111 00000 00000 00000'
FONTE["'"] = '00100 00100 00000 00000 00000 00000'


class _Desenho:
    """ImageDraw com deslocamento vertical (Tela.oy)"""

    def __init__(s, tela):
        s.t = tela
        s.d = ImageDraw.Draw(tela.im)

    def _pts(s, pts):
        if pts and isinstance(pts[0], (tuple, list)):
            return [(x, y + s.t.oy) for x, y in pts]
        return [v + s.t.oy if k & 1 else v for k, v in enumerate(pts)]

    def rectangle(s, xy, **k):
        s.d.rectangle(s._pts(list(xy)), **k)

    def ellipse(s, xy, **k):
        s.d.ellipse(s._pts(list(xy)), **k)

    def polygon(s, pts, **k):
        s.d.polygon(s._pts(list(pts)), **k)

    def line(s, pts, **k):
        s.d.line(s._pts(list(pts)), **k)

    def point(s, xy, **k):
        s.d.point((xy[0], xy[1] + s.t.oy), **k)


class Tela:
    """folha de desenho sem suavizacao; o que nao for pintado fica transparente"""

    def __init__(s, larg, alt=ALT):
        s.w, s.h = larg, alt
        s.im = Image.new('RGBA', (larg, alt), (0, 0, 0, 0))
        s.oy = 0
        s.d = _Desenho(s)

    def r(s, x, y, w, h, c):
        if w > 0 and h > 0:
            s.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def e(s, x, y, w, h, c):
        s.d.ellipse((x, y, x + w - 1, y + h - 1), fill=c)

    def p(s, pts, c):
        s.d.polygon(pts, fill=c)

    def l(s, pts, c, w=1):
        s.d.line(pts, fill=c, width=w)

    def pt(s, x, y, c):
        s.d.point((x, y), fill=c)

    def box(s, x, y, w, h, c, hi, lo):
        """bloco com luz em cima e a esquerda, sombra embaixo e a direita"""
        s.r(x, y, w, h, c)
        s.r(x, y, w, 1, hi)
        s.r(x, y, 1, h, hi)
        s.r(x, y + h - 1, w, 1, lo)
        s.r(x + w - 1, y, 1, h, lo)

    def mold(s, x, y, w, h, c, borda, g=1):
