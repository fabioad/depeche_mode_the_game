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
                      '..111111111111.')),
    'reporter': (7, 1, ('....111111111...', '...1beeeeeeec1..', '...1beeee22ec1..', '...13333333331..',
                        '1111111111111111', '1beeeeeeeeeeecc1', '.11111111111111.')),
    'executivo': (9, 3, ('...11111111...', '..1777666661..', '.177666666661.', '.176666666661.', '.16.......661.',
                         '.16........61.')),
    'gangue': (11, 0, ('....111...', '...13331..', '...13331..', '...13331..', '..1133311.', '...13331..')),
    'marinheiro': (9, 1, ('...111111.....', '..12222221....', '..122222f1....', '.11222222f11..', '.1222222222f1.',
                          '.199999999991.', '..1111111111..')),
    'grafico': (9, 3, ('...1111111....', '..189999991...', '.18999999991..', '.199999999991..', '.1aaaaaaaaaaaa1',
                       '.11111111111111')),
    'grabb': (9, 6, ('..............', '..............', '.1f.......ef1.', '.1f.......ef1.', '.1f........f1.')),
    'mestre': (7, 1, ('......111.......', '...111133111.....', '..133333333331..', '.133333333333331',
                      '.13533333333331.', '..1111111111111.')),
    'rixa': (9, 4, ('...11111111...', '..1333333331..', '.133333333331.', '.1111111111111', '..............1')),
    'manchete': (8, 0, ('...111111111..', '...1beeeeec1..', '...1beeeeec1..', '...1beeeeec1..', '...133333331..',
                        '.1111111111111', '1beeeeeeeeeec1', '.111111111111.')),
}


def poe(g, x, y, linhas):
    for dy, lin in enumerate(linhas):
        for dx, v in enumerate(lin):
            if v != '.' and 0 <= x + dx < 32:
                g[y + dy][x + dx] = 0 if v == '-' else int(v, 16)


def camisa(g, f):
    """recolore a roupa (cores 2 e 15 do desenho base); f(x, y, braco) -> cor"""
    for y in range(18, 38):
        for x in range(32):
            if g[y][x] in (2, 15):
                g[y][x] = f(x, y, x <= 9 or x >= 23, g[y][x] == 2)


def padrao(x, y, braco, claro):
    return 11 if claro or (braco and x in (7, 24)) else 12 if x in (21, 26) or y >= 35 else 14


def engorda(g):
    """tronco largo: barriga e bracos mais para fora"""
    n = [lin[:] for lin in g]
    for y in range(18, 38):
        larg = 1 if y < 22 else 2
        for x in range(32):
            c = 0
            if x < 16:
                c = g[y][min(15, x + larg)] if x + larg < 32 else 0
            else:
                c = g[y][max(16, x - larg)]
            n[y][x] = c
    for y in range(18):          # cabeca um pouco mais larga
        n[y] = g[y][:]
    return n


def tronco(nome, base):
    g = [lin[:] for lin in base]
    for y in range(38, 64):
        g[y] = [0] * 32
    mid = lambda x, y, b, c: padrao(x, y, b, c)
    if nome == 'pirata':
        camisa(g, lambda x, y, b, c: 3 if (y // 3) % 2 else 2 if c or x < 14 else 15)
        for y in (10, 11, 12):           # tapa-olho
            for x in (17, 18, 19):
                g[y][x] = 1
        g[9][20] = g[8][21] = g[9][14] = g[8][13] = 1
    elif nome == 'pintor':
        camisa(g, lambda x, y, b, c: 2 if c or x < 13 else 11 if x in (21, 26) else 15)
        for x, y, c in ((12, 22, 3), (13, 22, 3), (12, 23, 3), (17, 26, 8), (18, 26, 8), (18, 27, 8), (14, 30, 9),
                        (15, 30, 9), (14, 31, 9), (19, 32, 10), (19, 33, 10), (8, 25, 9), (24, 29, 3), (25, 30, 3)):
            g[y][x] = c
        g[13][12] = g[13][13] = 8        # tinta no rosto
        g[12][20] = g[13][20] = 9
    elif nome == 'reporter':
        camisa(g, mid)
        for y in range(19, 37):
            g[y][16] = 12
        poe(g, 13, 18, ('22222', '.232.', '..3..', '..3..', '..3..', '..3..'))
        for x in range(10, 22):
            g[32][x] = 12 if x != 15 else 9
    elif nome == 'executivo':
        camisa(g, lambda x, y, b, c: 12 if x in (21, 26) else 11 if x % 3 == 1 else 14)
        poe(g, 13, 18, ('22222', '22322', '.232.', '.232.', '..3..', '..3..', '..3..'))
    elif nome == 'gangue':
        camisa(g, lambda x, y, b, c: (5 if x in (7, 24) else 13 if x == 26 else 4) if b
               else 3 if 13 <= x <= 17 else padrao(x, y, b, c))
        for y in range(20, 30, 3):       # tachas
            g[y][11] = g[y][19] = 15
    elif nome == 'marinheiro':
        camisa(g, lambda x, y, b, c: 9 if y % 4 == 1 and y > 22 else 2 if x < 14 else 15)
        poe(g, 10, 18, ('999999999999', '.9999999999.', '..99222299..', '...992299...', '....9999....', '.....99.....'))
    elif nome == 'grafico':
        camisa(g, lambda x, y, b, c: 15 if x > 14 or b else 2)
        for y in range(19, 37):
            for x in range(10, 22):
                if (y >= 25 and g[y][x] != 1) or x in (12, 13, 18, 19):
                    g[y][x] = 8 if x in (10, 12) else 10 if x in (19, 21) and y >= 25 else 9
        g[26][13] = g[26][18] = 2
        for x, y in ((14, 14), (20, 11), (15, 29), (17, 32), (25, 26)):   # tinta preta
            g[y][x] = 1
    elif nome == 'grabb':
        camisa(g, mid)
        poe(g, 12, 18, ('2222222', '2223222', '.22322.', '.22322.', '..232..', '...3...', '...3...', '...3...'))
        g = engorda(g)
        for y in (27, 30, 33):
            g[y][16] = 9
        for x in range(12, 21):          # bigode e charuto
            g[14][x] = 6
        g[13][13] = g[13][19] = 6
        poe(g, 18, 15, ('777766', '......'))
        g[15][24] = 3
    elif nome == 'mestre':
        camisa(g, lambda x, y, b, c: 2 if c or x < 13 else 11 if x in (21, 26) else 15)
        for x, y, c in ((11, 21, 3), (12, 21, 3), (11, 22, 3), (12, 22, 3), (12, 23, 3), (17, 24, 8), (18, 24, 8),
                        (17, 25, 8), (18, 25, 8), (18, 26, 8), (13, 28, 10), (14, 28, 10), (13, 29, 10), (19, 30, 9),
                        (18, 30, 9), (19, 31, 9), (14, 33, 3), (15, 33, 3), (8, 24, 8), (8, 25, 8), (25, 22, 3), (25, 28, 10)):
            g[y][x] = c
        g = engorda(g)
        for x in range(13, 19):          # bigodinho
            g[14][x] = 6
    elif nome == 'rixa':
        camisa(g, lambda x, y, b, c: (5 if x in (7, 24) else 13 if x == 26 else 4) if b or (y < 23 and (x < 12 or x > 19))
               else 3 if 23 <= y < 26 else 2 if x < 14 else 15)
        g = engorda(g)
        for y in (13, 14, 15):           # barba
            for x in range(11, 22):
                if g[y][x] in (4, 5, 13):
                    g[y][x] = 6
        for x in (15, 16, 17):
            g[14][x] = 13
    elif nome == 'manchete':
        camisa(g, mid)
        for y in range(19, 36):          # colete de jornal
            for x in range(13, 19):
                g[y][x] = 15 if (y % 3 == 0 and x % 4) else 2
        poe(g, 13, 18, ('313313', '133331', '313313'))
        poe(g, 17, 9, ('.222.', '2...2', '2...2', '.222.', '...2.'))
        for x in range(12, 18):          # bigode branco
            g[14][x] = 2
        g[13][11] = g[13][12] = 2
    if nome in CHAPEU:
        poe(g, *CHAPEU[nome])
    return g


# ------------------------------------------------ letras que faltavam no placar
LETRAS = {
    'B': '11110 10001 11110 10001 10001 11110', 'G': '01111 10000 10011 10001 10001 01111',
    'J': '00111 00010 00010 00010 10010 01100', 'K': '10001 10010 11100 10010 10001 10001',
    'O': '01110 10001 10001 10001 10001 01110', 'X': '10001 01010 00100 00100 01010 10001',
    'W': '10001 10001 10101 10101 11011 10001', 'Y': '10001 01010 00100 00100 00100 00100',
    'Z': '11111 00010 00100 01000 10000 11111'}

# ------------------------------------------------ barra de vida e tiros
FITA = '''
................
................
................
.11111111111111.
.199999999999a1.
.19bbbbbbbbb9a1.
.19b3333333b9a1.
.19bbbbbbbbb9a1.
.19b111b111b9a1.
.19b121b121b9a1.
.19b111b111b9a1.
.19bbbbbbbbb9a1.
.199999999999a1.
.1aaaaaaaaaaaa1.
.11111111111111.
................'''
TINTA = '''
................
......111.......
.....17771..1...
..1.1788771171..
.1711877777771..
..1178777777771.
...187777777771.
.11777777777771.
1777777777777711
.1117777777771..
...17777777771..
..1777177777771.
.17711.17771171.
..11....171..11.
.........1......
................'''
FOLHA = '''
................
...1111111111...
...1bbbbbbbb11..
...1b1111bb1b1..
...1bbbbbbb1111.
...1b11111bbbb1.
...1bbbbbbbbbb1.
...1b111b1111b1.
...1bbbbbbbbbb1.
...1b1111111bb1.
...1bbbbbbbbbb1.
...1b1111bb33b1.
...1bbbbbb33331.
...1bbbbbbb33b1.
...111111111111.
................'''
MOEDA = '''
................
................
.....111111.....
....15555561....
...1555555661...
..155566555661..
..155655655661..
..155655555661..
..155655555661..
..155655655661..
..155566555661..
...1555556661...
....15566661....
.....111111.....
................
................'''
MANCHETE = '''
11111111111111111111111111111111
1bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb1
1b1bbb1bb11111bb1bbb1bb11111bbb1
1b11bb1bb1bbbbbb1bbb1bb1bbbbbbb1
1b1b1b1bb111bbbb1b1b1bb11111bbb1
1b1bb11bb1bbbbbb11b11bbbbbb1bbb1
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
    a = [[0] * 64 for _ in range(64)]
    for xa, ya, xb, yb in ((19, 36, 7, 55), (27, 40, 22, 58), (36, 40, 38, 58), (44, 36, 53, 54)):
        _capsula(a, xa, ya, xb, yb, 6, 5)
    _capsula(a, 47, 24, 59, 34, 6, 4.5)
    _capsula(a, 31, 24, 32, 34, 15, 17)
    _punho_terno(a)
    for g in (f, a):                     # azinhavre
        for x, y in ((24, 30), (25, 31), (26, 31), (40, 27), (41, 28), (36, 44), (20, 46), (33, 35)):
            if g[y][x] > 2:
                g[y][x] = 8
    return [f, a]
