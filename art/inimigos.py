"""inimigos.py - inimigos e chefes das fases 01 a 05, usados por lutadores.py.

Todos partem do desenho 'security' (cabeca careca e camisa): cada tipo troca as cores
pela paleta e ganha roupa, chapeu e rosto por codigo. Indices da paleta:
1 contorno, 2 branco, 3 cor de destaque, 4/5/13 pele, 6/7 cabelo, 8/9/10 calca,
11/14/12 roupa (claro, medio, escuro), 15 cinza-claro.
"""
PELE = (5, 4, 13)
TIPOS = ('pirata', 'pintor', 'reporter', 'executivo', 'gangue', 'marinheiro', 'grafico',
         'grabb', 'mestre', 'rixa', 'manchete')
MAO_GRANDE = ('executivo', 'grabb', 'rixa')
GORDOS = ('grabb', 'mestre', 'rixa')

PERNAS = {'pirata': ((8, 9, 10), (6, 1)), 'pintor': ((2, 15, 11), (9, 3)),
          'reporter': ((8, 9, 10), (7, 6)), 'executivo': ((11, 14, 12), (14, 1)),
          'gangue': ((8, 9, 10), (2, 15)), 'marinheiro': ((2, 15, 11), (14, 12)),
          'grafico': ((8, 9, 10), (7, 6)), 'grabb': ((11, 14, 12), (14, 1)),
          'mestre': ((2, 15, 11), (9, 3)), 'rixa': ((11, 14, 12), (2, 15)),
          'manchete': ((8, 9, 10), (2, 1))}
MANGA = {'pirata': (2, 15, 11), 'pintor': (2, 15, 11), 'reporter': (11, 14, 12),
         'executivo': (11, 14, 12), 'gangue': PELE, 'marinheiro': (2, 15, 11),
         'grafico': (2, 15, 11), 'grabb': (11, 14, 12), 'mestre': (2, 15, 11),
         'rixa': PELE, 'manchete': (11, 14, 12)}

# paletas (por cima da paleta comum); 'gangue2' e 'mestre2' so trocam a cor
JEANS = {8: (84, 108, 168), 9: (60, 80, 132), 10: (36, 50, 88)}
COURO = {11: (92, 92, 102), 14: (58, 58, 68), 12: (34, 34, 44)}
PALETAS = {
    'pirata': {3: (204, 36, 44), 8: (112, 84, 56), 9: (80, 58, 38), 10: (48, 34, 24), 11: (150, 150, 165)},
    'pintor': {8: (48, 110, 220), 9: (244, 210, 60), 10: (60, 170, 90), 11: (150, 150, 165)},
    'reporter': {11: (206, 182, 140), 14: (170, 144, 104), 12: (116, 94, 64),
                 8: (90, 90, 104), 9: (64, 64, 78), 10: (40, 40, 52)},
    'executivo': {11: (84, 100, 164), 14: (50, 62, 116), 12: (30, 38, 76)},
    'gangue': {3: (216, 36, 40), **JEANS, **COURO},
    'gangue2': {3: (56, 124, 236), **JEANS, **COURO},
    'marinheiro': {9: (40, 72, 168), 8: (80, 112, 204), 10: (24, 40, 100), 11: (150, 150, 165)},
    'grafico': {8: (84, 120, 190), 9: (52, 84, 150), 10: (30, 50, 96), 11: (150, 150, 165)},
    'grabb': {11: (136, 136, 150), 14: (98, 98, 112), 12: (62, 62, 74), 9: (236, 196, 60)},
    'mestre': {5: (255, 240, 130), 4: (244, 208, 60), 13: (196, 148, 28), 8: (48, 110, 220),
               9: (244, 210, 60), 10: (60, 170, 90), 11: (150, 150, 165)},
    'mestre2': {5: (140, 190, 255), 4: (76, 130, 236), 13: (40, 78, 180), 8: (48, 110, 220),
                9: (244, 210, 60), 10: (60, 170, 90), 11: (150, 150, 165)},
    'manchete': {11: (160, 104, 200), 14: (114, 64, 158), 12: (68, 36, 104),
                 8: (78, 78, 92), 9: (50, 50, 62), 10: (30, 30, 40)},
    'mao': {},
}
DE_QUEM = {'rixa': 'gangue'}

MAO_PAL = [(0, 0, 0), (34, 18, 8), (255, 232, 160), (236, 188, 96), (200, 142, 62), (156, 100, 42),
           (112, 66, 28), (74, 42, 20), (104, 156, 128), (96, 96, 110), (62, 62, 74), (236, 236, 240),
           (170, 170, 182), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
# barra de vida do chefe e tiros
EXTRA = [(0, 0, 0), (16, 16, 24), (252, 252, 252), (224, 36, 44), (136, 16, 28), (252, 216, 56),
         (232, 148, 32), (56, 116, 236), (136, 188, 255), (110, 110, 124), (64, 64, 76),
         (240, 230, 200), (64, 176, 92), (136, 92, 48), (88, 56, 28), (196, 196, 208)]


def paleta(nome, base):
    if nome == 'mao':
        return MAO_PAL
    p = list(base)
    for k, c in PALETAS[DE_QUEM.get(nome, nome)].items():
        p[k] = c
    return p


# chapeus e cabelos: (x, y, linhas); '.' mantem, '-' apaga
CHAPEU = {
    'pirata': (9, 3, ('...11111111...', '..1333333331..', '.133233233231.', '.133333333331.', '.111111111111.')),
    'pintor': (8, 2, ('.....11.......', '...111331111...', '..13333333331..', '.1333333333331.',





































































































































































































































1b1bbb1bb11111bb1bbb1bb11111bbb1
1bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb1
1b3333333333333b999999999999bbb1
1b3333333333333b9bbbbbbbbbb9bbb1
1bbbbbbbbbbbbbbb9b99bb9b9bb9bbb1
1b99999b9999999b9bb9999bbbb9bbb1
1bbbbbbbbbbbbbbb9b9999999bb9bbb1
1b9999999b99999b999999999999bbb1
1bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb1
11111111111111111111111111111111'''


def _des(txt, w, h):
    lin = txt.split()
    assert len(lin) == h and all(len(x) == w for x in lin), [(len(x), x) for x in lin if len(x) != w]
    return [[0 if v == '.' else int(v, 16) for v in x] for x in lin]


def extra():
    """na ordem do jogo (main.c: TILE_BARRA...): ponta, barra com 0 a 8 px cheios, ponta, tiros"""
    out = []
    ponta = [[0] * 8 for _ in range(8)]
    for y in range(8):
        ponta[y][7] = 1
        ponta[y][6] = 2 if 0 < y < 7 else 1
        ponta[y][5] = 1 if 0 < y < 7 else 0
    out.append((ponta, 8, 8))
    for n in range(9):
        g = [[0] * 8 for _ in range(8)]
        for x in range(8):
            for y, (cheio, vazio) in enumerate(((1, 1), (2, 2), (11, 4), (5, 4), (5, 10), (6, 10), (2, 2), (1, 1))):
                g[y][x] = cheio if x < n else vazio
        out.append((g, 8, 8))
    out.append(([lin[::-1] for lin in ponta], 8, 8))
    for t in (FITA, TINTA, FOLHA, MOEDA):
        out.append((_des(t, 16, 16), 16, 16))
    out.append((_des(MANCHETE, 32, 16), 32, 16))
    # losango cheio, losango vazio, coracao (main.c: TILE_DIAM 419, TILE_CORACAO 421)
    # indices da paleta EXTRA: 1 contorno, 3 vermelho, 5 ouro, 9 cinza
    diam = _des('''
........
...11...
..1551..
.155551.
15555551
.155551.
..1551..
...11...''', 8, 8)
    vazio = _des('''
........
...11...
..1991..
.19..91.
19....91
.19..91.
..1991..
...11...''', 8, 8)
    cor = _des('''
.33.33..
3333333.
3333333.
.33333..
..333...
...3....
........
........''', 8, 8)
    out.append((diam, 8, 8))
    out.append((vazio, 8, 8))
    out.append((cor, 8, 8))
    return out


# ------------------------------------------------ chefe da fase 03: a Mao de Bronze
def _capsula(g, xa, ya, xb, yb, ra, rb):
    """dedo: linha grossa com volume de metal (luz de cima e da esquerda)"""
    dx, dy = xb - xa, yb - ya
    c2 = dx * dx + dy * dy or 1
    for y in range(64):
        for x in range(64):
            k = max(0, min(1, ((x - xa) * dx + (y - ya) * dy) / c2))
            px, py = x - xa - k * dx, y - ya - k * dy
            d = (px * px + py * py) ** .5
            r = ra + (rb - ra) * k
            if d <= r:
                if d > r - 1.1:
                    g[y][x] = 1
                else:
                    l = (px * .8 + py * .6) / r
                    g[y][x] = 2 if l < -.62 else 3 if l < -.3 else 4 if l < .15 else 5 if l < .5 else 6 if l < .75 else 7


def _punho_terno(g):
    """manga do terno do Sr. Grabb, no alto"""
    for y in range(0, 13):
        a, b = 19 - y // 4, 45 + y // 4
        for x in range(a, b + 1):
            g[y][x] = 1 if x in (a, b) or y == 0 else 9 if x < a + 9 else 10
    for y in range(11, 16):
        for x in range(15, 50):
            g[y][x] = 1 if x in (15, 49) or y in (11, 15) else 11 if x < 40 else 12
    for x in (20, 21):
        g[13][x] = 3


def maos():
    """64x64: punho fechado (no ar) e mao aberta (no chao)"""
    f = [[0] * 64 for _ in range(64)]
    _capsula(f, 32, 24, 32, 38, 18, 21)
    for x in (16, 27, 38, 48):
        _capsula(f, x, 40, x, 55, 7, 7.5)
    _capsula(f, 49, 24, 24, 40, 6.5, 6)
    _punho_terno(f)
