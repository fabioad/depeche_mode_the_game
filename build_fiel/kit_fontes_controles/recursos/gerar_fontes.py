#!/usr/bin/env python3
"""gerar_fontes.py - transforma as fontes do soundtest em dados para o SNES.

Saida em ../kit: texto_dados.asm e texto_dados.h.
Para mudar tamanho ou incluir letras, edite FONTES / LETRAS e rode de novo.
"""
import os
import struct

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FDIR = os.path.join(AQUI, '..', 'fontes')
KIT = os.path.join(AQUI, '..', 'kit')

# nome, arquivo, corpo, altura em tiles, linha de base, espaco extra entre letras, contorno escuro
FONTES = [
    ('TEXTO', 'Medium', 14, 2, 12, 0, False),     # lista, menus, dialogos
    ('FINO', 'Regular', 13, 2, 12, 0, False),     # ajuda e legendas
    ('ROTULO', 'Medium', 11, 2, 12, 2, False),    # rotulos espacados: TOCANDO, FASE 01
    ('TITULO', 'Regular', 24, 3, 19, 0, False),   # nome da musica
    ('LOGO', 'Light', 25, 3, 20, 3, False),       # DEPECHE MODE fino e espacado
    ('HUD', 'Bold', 10, 2, 11, 0, True),          # placar do jogo: menor, com contorno para ler sobre o cenario
    ('MINI', 'Medium', 8, 1, 7, 1, False),        # aviso de fan game no titulo: 8 px de altura, sem botoes
]
LETRAS = [chr(c) for c in range(0x20, 0x7F)] + list('ÁÀÂÃÇÉÊÍÓÔÕÚÜÑáàâãçéêíóôõúüñºª·×')
BOTOES = ['A', 'B', 'X', 'Y', 'L', 'R', 'START', 'SELECT']     # codigos 1..8; 9 = cima/baixo; 11 = esq/dir
COD_V, COD_H = 9, 11


def q4(v):
    return 0 if v < 44 else 1 if v < 112 else 2 if v < 190 else 3


def otf(peso, corpo):
    return ImageFont.truetype(os.path.join(FDIR, f'FiraSansCondensed-{peso}.otf'), corpo)


def letra(f, ch, base, h):
    im = Image.new('L', (48, h), 0)
    ImageDraw.Draw(im).text((4, base), ch, font=f, fill=255, anchor='ls')
    av = max(1, round(f.getlength(ch)))
    caixa = im.point(lambda v: 255 if v >= 44 else 0).getbbox()
    # nada pode sair da largura da letra (senao seria cortado): recua o que sobra
    x0 = 4 if not caixa else min(4, caixa[0])
    x1 = 4 + av if not caixa else max(4 + av, caixa[2])
    return im.crop((x0, 0, x1, h)), x1 - x0


def letra_contorno(f, ch, base, h):
    """letra com 1 px de contorno escuro (cor 1) em volta; miolo claro (3), borda suave (2)"""
    im = Image.new('L', (48, h), 0)
    ImageDraw.Draw(im).text((4, base), ch, font=f, fill=255, anchor='ls')
    av = max(1, round(f.getlength(ch)))
    if ch == ' ':
        av += 2                  # o contorno junta as palavras: espaco mais largo
    px = im.load()
    corpo = {(x, y) for x in range(48) for y in range(h) if px[x, y] >= 70}
    out = Image.new('L', (48, h), 0)
    po = out.load()
    for x, y in corpo:
        po[x, y] = 255 if px[x, y] >= 150 else 150
    for x, y in corpo:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                a, b = x + dx, y + dy
                if 0 <= a < 48 and 0 <= b < h and (a, b) not in corpo:
                    po[a, b] = 80
    caixa = out.getbbox()
    x0 = 4 if not caixa else min(4, caixa[0])
    x1 = 4 + av if not caixa else max(4 + av, caixa[2])
    return out.crop((x0, 0, x1, h)), x1 - x0


def cabe(peso, corpo, ch, base, h):
    """maiuscula acentuada pode passar do topo: diminui so essa letra ate caber"""
    while True:
        f = otf(peso, corpo)
        im = Image.new('L', (48, h + 40), 0)
        ImageDraw.Draw(im).text((4, base + 20), ch, font=f, fill=255, anchor='ls')
        cx = im.point(lambda v: 255 if v >= 112 else 0).getbbox()
        if not cx or (cx[1] >= 20 and cx[3] <= h + 20):
            return f
        corpo -= 1


def botao(nome, h, base):
    f = otf('Bold', 11)
    w = max(13, round(f.getlength(nome)) + 8)
    g = Image.new('L', (w * 4, 52), 0)
    ImageDraw.Draw(g).rounded_rectangle((0, 0, w * 4 - 1, 51), 26, fill=255)
    im = Image.new('L', (w + 1, h), 0)
    im.paste(g.resize((w, 13), Image.LANCZOS), (0, base - 11))
    ImageDraw.Draw(im).text((w / 2, base - 1), nome, font=f, fill=0, anchor='ms')
    return im, w + 1


def setas(vert, h, base):
    im = Image.new('L', (10 if vert else 14, h), 0)
    d = ImageDraw.Draw(im)
    y = base - 12
    for k in range(4):
        if vert:
            d.line((4 - k, y + 2 + k, 4 + k, y + 2 + k), fill=255)
            d.line((4 - k, y + 12 - k, 4 + k, y + 12 - k), fill=255)
        else:
            d.line((k, y + 7 - k, k, y + 7 + k), fill=255)
            d.line((12 - k, y + 7 - k, 12 - k, y + 7 + k), fill=255)
    return im, im.width


def colunas(im, w):
    """colunas de 8 px, cada uma com h linhas de 2 bytes (plano 0, plano 1)"""
    n = (w + 7) // 8
    px, out = im.load(), bytearray()
    for c in range(n):
        for y in range(im.height):
            a = b = 0
            for x in range(8):
                v = q4(px[c * 8 + x, y]) if c * 8 + x < im.width else 0
                a |= (v & 1) << (7 - x)
                b |= (v >> 1) << (7 - x)
            out += bytes([a, b])
    return n, bytes(out)


asm = ['; gerado por recursos/gerar_fontes.py - nao editar', '.include "hdr.asm"', '']
h = ['// gerado por recursos/gerar_fontes.py - nao editar', '#ifndef TEXTO_DADOS_H', '#define TEXTO_DADOS_H',
     '#include <snes.h>', '']
altura = []
for i, (nome, peso, corpo, tiles, base, extra, contorno) in enumerate(FONTES):
    f, alt = otf(peso, corpo), tiles * 8
    ofs, larg, dados = [0] * 256, [0] * 256, bytearray()
    faz = letra_contorno if contorno else letra
    itens = [(ord(c), *faz(cabe(peso, corpo, c, base, alt), c, base, alt)) for c in LETRAS]
    if tiles > 1:
        itens += [(k + 1, *botao(b, alt, base)) for k, b in enumerate(BOTOES)]
        itens += [(COD_V, *setas(True, alt, base)), (COD_H, *setas(False, alt, base))]
    for cod, im, w in itens:
        _, d = colunas(im, w)
        # letra = deslocamento dentro do bloco; largura 0 = nao existe na fonte
        ofs[cod], larg[cod] = 1024 + len(dados), w + (extra if cod > 12 else 0)
        # colunas a desenhar ficam no byte alto da largura
        larg[cod] |= ((w + 7) // 8) << 8
        dados += d
    bloco = struct.pack('<256H', *ofs) + struct.pack('<256H', *larg) + bytes(dados)
    assert len(bloco) <= 32768, (nome, len(bloco))
    asm += [f'.SECTION ".fonte_{nome.lower()}" SUPERFREE', f'fonte_{nome.lower()}:']
    asm += ['.db ' + ','.join(f'${x:02x}' for x in bloco[k:k + 32]) for k in range(0, len(bloco), 32)]
    asm += ['.ENDS', '']
    h += [f'extern char fonte_{nome.lower()};', f'#define FONTE_{nome} {i}']
    altura.append(tiles)
    print(f'{nome:7} {peso} {corpo}px  {len(itens)} letras  {len(bloco)} bytes')
h += ['', f'#define NUM_FONTES {len(FONTES)}',
      'u8 *fonteDados[] = {' + ', '.join(f'(u8 *)&fonte_{x[0].lower()}' for x in FONTES) + '};',
      'u16 fonteExtra[] = {' + ', '.join(str(x[5]) for x in FONTES) + '};',
      'u16 fonteTiles[] = {' + ', '.join(map(str, altura)) + '};', '', '#endif', '']
open(os.path.join(KIT, 'texto_dados.asm'), 'w').write('\n'.join(asm))
open(os.path.join(KIT, 'texto_dados.h'), 'w').write('\n'.join(h))

# amostra para ver as fontes fora do SNES
am = Image.new('RGB', (480, 300), 'black')
d, y = ImageDraw.Draw(am), 8
for nome, peso, corpo, tiles, base, extra, _ in FONTES:
    f = otf(peso, corpo)
    d.text((8, y + base), nome, font=otf('Regular', 11), fill=(120, 120, 120), anchor='ls')
    x = 70
    for c in {'LOGO': 'DEPECHE MODE', 'ROTULO': 'TOCANDO · FASE 01'}.get(nome, 'Ação, música e VOCÊ 0123456789'):
        d.text((round(x), y + base), c, font=f, fill='white', anchor='ls')
        x += f.getlength(c) + extra
    y += tiles * 8 + 16
am = am.crop((0, 0, 480, y)).resize((960, y * 2), 0)
am.save(os.path.join(FDIR, 'amostra.png'))
