"""As receitas das fases (ver fases_ff.py)."""
import sys
F = sys.modules.get('fases_ff') or sys.modules['__main__']
P, hsv, tinge, cola, letreiro, solo, tampo, frente, Fase, ret, txt, np = (
    F.P, F.hsv, F.tinge, F.cola, F.letreiro, F.solo, F.tampo, F.frente, F.Fase, F.ret, F.txt, F.np)
RECEITA = {}
LENCOS = (700, 1600, 2300)         # lenco_x de main.c

# pecas: fase, coluna inicial, final, linha do chao
PECAS = dict(
    sucata=(0, 96, 320, 190), casa=(0, 336, 848, 188), carros=(0, 2432, 2784, 190), mansao=(0, 2816, 3072, 188),
    estacao=(1, 512, 1024, 188), trem=(1, 128, 512, 188), vagao=(1, 1280, 2048, 184), tunel=(1, 3936, 4480, 174),
    ringue=(1, 4736, 5248, 184),
    vitrines=(2, 352, 704, 190), portabar=(2, 896, 1024, 190), bar=(2, 1024, 1632, 180), portao=(2, 1632, 1760, 180),
    papel=(2, 1760, 2112, 180), estaciona=(2, 2432, 2976, 208), jaula=(2, 3840, 4224, 184),
    oficina=(3, 0, 384, 152), vigas=(3, 896, 1408, 154), cofre=(3, 2048, 2560, 192), cofre2=(3, 2560, 2784, 192),
    poste=(4, 0, 128, 192), lixo=(4, 128, 256, 192), gradil=(4, 8800, 9056, 192), arvore=(4, 3072, 3328, 189),
    motos=(4, 5376, 5888, 192),
    muro=(5, 1536, 2208, 206), palmeiras=(5, 2304, 2816, 206), corredor=(5, 5376, 5888, 190),
    varanda=(5, 6496, 6880, 190), varanda2=(5, 6880, 7136, 190), varanda3=(5, 7424, 7680, 190),
    arcos=(5, 10240, 10496, 208), vitral=(5, 12288, 12768, 200), placa=(5, 0, 256, 192),
    posto=(6, 0, 384, 176), galpao=(7, 128, 640, 158))


def fase(f):
    RECEITA[int(f.__name__[1:])] = f
    return f


def pc(nome, rec=None):
    f, a, b, base = PECAS[nome]
    r = P(f, a, b, base, 16, {3: 2816, 5: 2048 if nome == 'placa' else 0}.get(f, 0))
    if nome == 'muro': r[:4, 140:210, 3] = 0                      # sobra de outra peca
    if nome == 'arcos':                                           # parede lisa vira balaustrada
        lisa = (np.abs(r - r[141, 10]).max(2) < 6) & (np.arange(len(r)) >= 112)[:, None]
        z = np.tile(frente('balaustre'), (1, 9, 1))[:, :r.shape[1]]
        r[112:144][lisa[112:]] = z[:32][lisa[112:]]
    r = rec(r) if rec else r
    if nome == 'placa':                                           # cobre a placa ONE WAY e a da avenida
        r[22:36, 94:112, 3] = 0
        ret(r, 64, 35, 52, 14, '101010'); ret(r, 65, 36, 50, 12, '404040'); txt(r, 73, 39, 'BONG 13', 'c8c8c8')
    return r


# aberturas: arquivo, x0, x1, topo e chao (nos pontos da panoramica), coluna e altura do ceu
PANOS = {
    1: ('fase01-bairro.jpg', 577, 1171, 87, 350, 700, 120, 22), 2: ('fase02-mid.jpg', 0, 2060, 0, 796),
    3: ('fase03.png', 0, 1580, 0, 620), 4: ('fase04.png', 240, 1455, 0, 453), 5: ('fase05-novo.jpg', 0, 1980, 0, 796),
    6: ('fase06-pan.jpg', 0, 1700, 0, 716, 1450, 300, 12), 7: ('fase07-pan.jpg', 190, 1900, 0, 744, 1650, 260),
    8: ('fase08-pan.jpg', 0, 1885, 0, 725), 9: ('fase09-pan.jpg', 850, 2640, 0, 768, 1080, 120),
    10: ('fase10-pan.jpg', 0, 1650, 0, 678, 950, 240), 11: ('fase11-pan.jpg', 1085, 1830, 240, 551, 1500, 460),
    12: ('fase12-pan.jpg', 200, 1110, 0, 716, 1330, 330, 12), 14: ('fase14-pan.jpg', 1815, 3330, 0, 640, 1950, 180),
    15: ('fase15-pan.jpg', 3015, 4700, 0, 815, 3050, 520), 16: ('fase16-pan.jpg', 470, 2215, 0, 777),
    17: ('fase17-pan.jpg', 450, 2272, 0, 725), 18: ('fase18-pan.jpg', 735, 3111, 0, 792),
    19: ('fase19-pan.jpg', 2420, 3950, 0, 763, 2700, 300), 20: ('fase20-pan.jpg', 0, 1980, 0, 773),
    21: ('fase21-pan.jpg', 920, 2310, 0, 706, 1120, 200), 22: ('fase22-pan.jpg', 180, 1860, 0, 706),
    23: ('fase23-pan.jpg', 0, 1720, 0, 782, 860, 240), 24: ('fase24-pan.jpg', 0, 1790, 0, 810)}


def pn(n, rec=None):
    a = PANOS[n]
    return F.pano(*a[:5], ceu=a[5:7] or None, rec=rec, tol=a[7] if len(a) > 7 else 30, livre=a[8] if len(a) > 8 else None)


def faixa(r, x, y, w, h, nome, k=F.MEDIO):
    """escreve o nome no letreiro que ja existe no desenho, com as cores dele"""
    z = r[y:y + h, x:x + w]; c = z[..., :3].mean((0, 1))
    z[:] = F.tom(c, 34)
    alt = -F.fonte(k).getbbox('H', anchor='ls')[1]
    txt(r, x + (w - F.larg_txt(nome, k)) // 2 + 1, y + (h - alt) // 2, nome, F.tom(c, 180), k)
    return r


def vitrine(rec, a, b):
    """as janelas do restaurante, com outro nome no vidro"""
    r = pc('vitrines', rec)
    for x, n in ((0, a), (132, b)):
        ret(r, x + 6, 57, 60, 10, '302830')
        letreiro(r, x + (72 - F.tam_letreiro(n)[0]) // 2, 64, n, neon='f8d060')
    return r


def sala(rec=None):
    """a sala do galpao da fase 1, com o fundo da outra camada"""
    a = P(0, 1616, 2224, 196); b = P(0, 2048, 2496, 196, 32)
    r = np.zeros_like(a); cola(r, b, 60, 0); cola(r, a, 0, 0)
    return rec(r) if rec else r


def telao(s, xs):
    """Stripped: o telao no meio do ferro-velho"""
    for x in xs:
        x = (x + 88) & ~7
        for d in (12, 88): ret(s.bg1, x + d, 88, 5, 56, '181c28'); ret(s.bg1, x + d, 88, 1, 56, '687890')
        ret(s.bg1, x, 36, 104, 56, '101420'); ret(s.bg1, x + 2, 38, 100, 52, '687890'); ret(s.bg1, x + 4, 40, 96, 48, '182030')
        for y in range(40, 88, 2): ret(s.bg1, x + 4, y, 96, 1, '283850')
        txt(s.bg1, x + 14, 62, 'STRIPPED', 'b8c8d8'); txt(s.bg1, x + 14, 73, 'PLAY', '8098b0')
        ret(s.bg1, x + 14, 83, 60, 3, '90a8c0'); ret(s.bg1, x + 14, 83, 24, 3, 'a88868')


def varal(s):
    """Halo: a corda onde o jogo pendura os lencos (lenco_x, y = 108)"""
    for x in LENCOS:
        for d in (-44, 42):
            ret(s.bg1, x + d, 100, 3, 48, '482810'); ret(s.bg1, x + d, 100, 1, 48, 'c08848')
        for i in range(-42, 43): ret(s.bg1, x + i, 104 + (42 * 42 - i * i) // 440, 1, 1, 'f8f0d0')


def xadrez(rec):
    """o tabuleiro de Ghosts Again: ladrilho do original em casas de 32x16"""
    r = solo('ladrilho', T('383840 505058 686870 808088')); c = solo('ladrilho', T('888890 a0a0a8 b8b8c0 d8d8e0'))
    y, x = np.mgrid[0:80, 0:F.LARG]
    m = ((y // 16 + x // 32) & 1) == 1
    r[m] = c[m]
    return r


H = lambda h=0, s=1, v=1: lambda a: hsv(a, h, s, v)
T = lambda c, k=1., g=1.: lambda a: tinge(a, c, k, g)
CIDADE = dict(f=0, x0=0, x1=768, y0=32, y1=192)
NOITE = dict(f=5, x0=4864, x1=5888, y0=64, y1=256)
BAIA = dict(f=4, x0=0, x1=768, y0=64, y1=192)
POVO = dict(f=1, x0=768, x1=1536, y0=96, y1=160)
NUVENS = dict(f=5, x0=1536, x1=2560, y0=0, y1=140)


@fase
def f1():
    """Just Can't Get Enough: Basildon, tijolo laranja num fim de tarde de 1981"""
    s = Fase(1).fundo('5870b8 7080b8 8888b8 a890b0 c898a8 e0a0a0 f0b098 f8c098', **CIDADE, rec=T('302860 605090 a86890 e89890 f8d0a8', .9))
    t = T('201028 602830 a85038 e08850 f8d098', .55)
    casa, m = pc('casa', t), pc('mansao', T('182030 304868 587898 a0b8c0 f0f0d8', .6))
    s.poe(m, pc('carros', H(150)), casa, m, abre=pn(1, T('201028 602830 a85038 e08850 f8d098', .35)), volta=1)
    s.nome('a', 254, 64, 'BASILDON', '81', vez=(0, 2))
    s.nome(0, 110, 64, 'RECORDS', 'SYNTHPOP', vez=0)
    s.nome(2, 186, 64, 'DISCO', 'DANCE', neon='f860c0')
    s.nome(3, 110, 64, 'THE CLUB', 'LONDON', neon='f860c0')
    s.nome('a', 254, 64, 'RECORDS', 'SYNTHPOP', vez=1)
    s.fecha(solo('grade', T('283040 586878 98a0a8 e0dcd0', .8)), tampo('calcada', T('503020 a87048 e8b880 f8e8c0')),
            frente('tijolo', t))
    s.grava()


@fase
def f2():
    """Leave in Silence: o estudio, em trigo e verde-agua"""
    s = Fase(2).fundo('80b8b8 90c0b8 a8c8b0 c8d0a8 e0d098 e8c880', **NUVENS)
    a = T('182828 306058 709880 d0c890 f8f0c8', .8)
    b = T('301810 784820 c08838 f0c868 f8f0b8', .7)
    s.poe(pc('portao', b), pc('papel', a), pc('bar', b), pc('portao', a), abre=pn(2, T('182828 306058 709880 d0c890 f8f0c8', .45)), volta=1)
    s.nome('a', 290, 64, 'STUDIO')
    s.nome(1, 120, 68, 'ALAN', 'AUDITION')
    s.nome(3, 48, 64, 'STUDIO', neon='f8d870')
    s.fecha(solo('taco', T('302010 805830 c89850 e8c880', .8)), tampo('lona', T('184038 388070 80c0a0 d8f0c8')),
            frente('balcao', a), 'c89850', '402810')
    s.grava()


@fase
def f3():
    """Everything Counts: o metro de Berlim, 1983, amarelo e petroleo"""
    s = Fase(3).fundo('101820', None)
    a = T('081018 104048 288078 d0b840 f8f0a0', .75)
    s.poe(pc('trem', T('101018 303850 807880 d0b888 f8f0c0', .9)), pc('tunel', T('101010 483010 a06820 e8b838 f8f0b0', .8)), pc('estacao', a), abre=pn(3, T('182820 485840 a08848 e0c060 f8f0b0', .55)), volta=1)
    s.nome('a', 176, 64, 'CAFE', 'BERLIN')
    s.nome(1, 204, 64, 'MONEY', 'EVERYTHING')
    s.nome(2, 240, 64, 'CAFE', 'BERLIN')
    s.fecha(solo('metro', T('102028 305860 78a098 d8d8a8')), tampo('ladrilho', T('504010 a08020 e8c848 f8f0a0')),
            frente('faixa'), 'f8d840', '403020')
    s.grava()


@fase
def f4():
    """People Are People: a casa de maquinas do navio, com o mar nas vigias"""
    s = Fase(4).fundo('283858 384868 486078 607888 7890a0', **BAIA, rec=T('081828 183858 306888 78a8b8 c8e0d8', .9))
    a = T('100c10 402820 806040 c0a070 f0e0b8', .7)
    s.poe(pc('galpao', T('081420 184858 508888 b0c8a8 f0f0d0', .65)), pc('vigas', T('081020 203850 486888 90b0c0 e8f0e8', .85)), pc('cofre', a), abre=pn(4, T('081420 184050 487888 a0c0b8 f0f0d0', .5)), volta=1)
    s.nome('a', 310, 64, 'ALL ON', 'ONE DECK')
    s.nome(0, 192, 64, 'ALL ON', 'ONE DECK', vez=1)
    s.fecha(solo('fabrica', T('101828 304058 607888 a8b8b8', .8)), tampo('metal', T('402818 906840 d0a870 f8e8c0')),
            frente('armario', a), 'a8b8b8', '283038')
    s.grava()


@fase
def f5():
    """Blasphemous Rumours: a grafica de madrugada, roxo e papel"""
    s = Fase(5).fundo('100818', None)
    a = T('100820 382858 705090 b888b0 f8e0c0', .85)
    b = T('180818 502040 984860 e09080 f8e8c0', .8)
    s.poe(pc('cofre2', b), pc('oficina', a), pc('mansao', b), pc('oficina', a), abre=pn(5, T('100820 382858 705090 b888b0 f8e0c0', .3)), volta=1)
    s.nome(1, 144, 64, 'TABLOID', 'EXTRA! EXTRA!', neon='f860c0')
    s.nome(3, 144, 64, 'PRESS', 'NO LIES', neon='f860c0')
    s.nome(2, 110, 64, 'RUMOURS')
    s.fecha(solo('ladrilho', T('201830 483860 786090 a890b0')), tampo('taco', T('401828 903858 d08078 f8d0a8')),
            frente('painel', a))
    s.grava()


@fase
def f6():
    """Stripped: o ferro-velho de Berlim no inverno"""
    s = Fase(6).fundo('384058 485068 586078 707888 8890a0 a0a8b0', **CIDADE, rec=T('303850 485870 687890 90a0b0', 1))
    a = T('101420 303c50 607088 a0b0c0 f0f8f8', .75)
    s.poe(pc('muro', a), pc('carros', H(180, .8, .9)), pc('casa', T('180810 501818 903830 c07858 e8d8d0', .7)), abre=pn(6, T('101420 303c50 607088 a0b0c0 f0f8f8', .3)), volta=1)
    s.nome(2, 186, 64, 'SCRAP YARD')
    telao(s, [x for x, i in s.pos if i == 1])
    s.fecha(solo('pedra', T('485870 7888a0 b0c0d0 f0f8f8')), tampo('calcada', T('202838 485870 8898b0 d8e8f0')),
            frente('viga', H(0, .9, .9)), 'd8e8f0', '302820')
    s.grava()


@fase
def f7():
    """Black Celebration: telhados na noite azul, a cidade atras"""
    s = Fase(7).fundo('080818 081028 101838 182048 203058', **NOITE, rec=T('040410 101840 284890 60a0d0 f8f0a0', .9))
    s.lua(300, 52, 13, 'e8f0f8', '90b0d0')
    a = T('040810 182840 385070 7098b0 d0e8f0', .85)
    s.poe(pc('gradil', a), pc('vigas', a), pc('poste', a), pc('arcos', a), pc('arcos', a), pc('lixo', a), abre=pn(7, T('040810 182840 385070 7098b0 d0e8f0', .55)), volta=1)
    s.nome(1, 144, 64, 'BLACK', 'CELEBRATION', neon='5088d8', hastes=True)
    s.fecha(solo('calcada', T('081020 203050 486890 90b8d0')), tampo('ladrilho', T('102040 305888 78a8d0 d0f0f8')),
            frente('tijolo', T('080818 202850 485890 88a0c8')), '90b8d0', '182030')
    s.grava()


@fase
def f8():
    """A Question of Lust: bastidores e palco sob luz vermelha"""
    s = Fase(8).fundo('180408 280408 380810 501018 681818', **POVO, pe=118, rec=T('100408 480c18 a02828 f07848', .9))
    a = T('100408 481018 982828 e07048 f8d8a0', .85)
    s.poe(pc('ringue', T('180808 602018 c06830 f8d890', .8)), pc('portao', a), pc('bar', T('100410 401028 883048 d87860 f8e0b0', .8)), abre=pn(8, T('100408 481018 982828 e07048 f8d8a0', .3)), volta=1)
    s.nome('a', 88, 64, 'BACKSTAGE')
    s.nome(0, 192, 64, 'BACKSTAGE', neon='f87048', vez=1)
    s.fecha(solo('taco', T('200808 601818 a83828 d87850', .9)), tampo('lona', T('401008 983820 e08848 f8e0a0')),
            frente('painel', a), 'd87850', '300c10')
    s.grava()


@fase
def f9():
    """Strangelove: a avenida art deco em preto e branco, so o vermelho escapa"""
    cz = T('080808 383838 787878 b8b8b8 f8f8f8')
    s = Fase(9).fundo('f0f0f0 e8e8e8 d8d8d8 c8c8c8', **CIDADE, rec=T('505050 909090 c0c0c0 e8e8e8'))
    s.poe(pc('placa', cz), pc('mansao', cz), pc('muro', cz), pc('poste', cz), pc('arcos', cz), abre=faixa(pn(9), 128, 78, 106, 19, 'STRANGELOVE', F.GRANDE), volta=1)
    s.nome(1, 110, 64, 'STRANGELOVE', vez=1)
    s.fecha(solo('calcada', T('181818 505050 989898 e0e0e0')), tampo('ladrilho', T('606060 a8a8a8 e0e0e0 f8f8f8')),
            frente('balaustre', cz), 'f8f8f8', '303030')
    s.grava()


@fase
def f10():
    """Never Let Me Down Again: os portoes do estadio, 101"""
    s = Fase(10).fundo('282058 382868 503078 703880 984888 c06080 e08078', **POVO, pe=128, base='201838', rec=T('100820 382860 9050a0 f8b078', .9))
    a = T('101028 303060 6868a0 b0a8c0 f8f0d0', .85)
    s.poe(pc('oficina', T('100c20 383058 787098 e0a880 f8f0c0', .8)), pc('motos', T('080818 282848 6868a0 d8c8d8', .7)), pc('jaula', a), abre=pn(10, T('101028 303060 6868a0 b0a8c0 f8f0d0', .5)), volta=1)
    s.nome('a', 116, 64, 'GATE', '101')
    s.nome(0, 144, 64, 'GATE', '101', vez=1)
    for x in [x for x, i in s.pos if i == 2]:
        for d in (120, 168): ret(s.bg1, x + d, 64, 3, 80, '181838'); ret(s.bg1, x + d, 64, 1, 80, '7878a8')
    s.nome(2, 144, 64, 'GATE', '101')
    s.fecha(solo('grade', T('181838 404070 8080a8 d0c8d0')), tampo('metal', T('303060 6868a0 b0a8d0 f8f0f8')),
            frente('trem', a), 'd0c8d0', '282040')
    s.grava()


@fase
def f11():
    """Behind the Wheel: palmeiras e posto no por do sol"""
    s = Fase(11).fundo('602858 883058 b04050 d05848 e87848 f09850 f8b860 f8d078', f=4, x0=1024, x1=1280, espelha=True, y0=60, y1=188, pe=170,
                       rec=T('401848 802850 c85048 f8a050 f8e890', .9))
    a = T('180820 481830 903840 d87850 f8d090', .8)
    b = faixa(faixa(pn(11, T('180820 481830 903840 d87850 f8d090', .3)), 114, 79, 61, 18, 'DINER'), 227, 89, 51, 16, 'MOTEL', F.PEQUENO)
    s.poe(pc('palmeiras', a), pc('posto', T('180c20 502840 985058 e89868 f8e8a8', .8)), abre=b, volta=1)
    s.nome(1, 68, 64, 'DINER', neon='f8d090')
    s.fecha(solo('estrada', T('301828 704048 b87060 f0b880')), tampo('calcada', T('582838 a05850 e09870 f8e0a8')),
            frente('viga', T('300818 882030 d86038 f8c868')), 'f0b880', '401820')
    s.grava()


@fase
def f12():
    """Personal Jesus: o motel do deserto"""
    s = Fase(12).fundo('f0a838 f0b040 f0b848 f8c858 f8d870 f8e898', f=4, x0=1024, x1=1280, espelha=True, y0=60, y1=140, pe=150,
                       rec=T('a04028 c86038 e08848 f0b060'))
    a = T('301810 704828 b88848 e8c880 f8f0c8', .8); v = T('182820 386050 709880 b8c8a0 f8f0c8', .8)
    tr = T('301810 704828 b88848 e8c880 f8f0c8', .3)
    posto = F.pano('fase12-pan.jpg', 1710, 2590, 0, 716, (1330, 330), tr, 12, 1)       # o posto e a caminhonete
    s.poe(pc('carros', T('301008 803018 c06838 e8b070 f8f0c0', .6)), pc('mansao', v), pc('casa', a), abre=np.concatenate([faixa(faixa(pn(12, tr), 82, 53, 92, 21, ''), 82, 60, 92, 14, 'DESERT SUN', F.MEDIO), posto], 1), volta=1)
    s.nome(2, 186, 64, 'DESERT SUN', 'MOTEL')
    s.fecha(solo('estrada', T('885020 c08840 e8c070 f8e8a8')), tampo('taco', T('583018 a06830 d8a058 f8e0a0', .9)),
            frente('alvenaria', T('402010 906030 d0a058 f8e8b0')), 'f8e8a8', '583018')
    s.grava()


@fase
def f14():
    """Halo: o circo no descampado"""
    s = Fase(14).fundo('1068c0 2078d0 3088d8 48a0e0 70b8e8 a0d0f0', f=5, x0=1536, x1=2560, y0=0, y1=140, pe=100)
    s.poe(pc('arvore', T('102008 385018 789030 d8d070', .8)), pc('jaula', T('402010 a05820 e8b048 f8f0b0', .8)), pc('mansao', T('401008 a82820 e07040 f8e8c0', .7)), pc('muro', T('402010 a05820 e8b048 f8f0b0', .8)), abre=pn(14), volta=1)
    s.nome('a', 132, 64, 'HALO', 'CIRCUS')
    s.nome(2, 110, 64, 'HALO', 'CIRCUS')
    varal(s)
    s.fecha(solo('pedra', T('805830 b88850 e0b878 f8e8b0')), None, None)
    s.grava()


@fase
def f15():
    """Walking in My Shoes: arcadas do purgatorio sob ceu magenta"""
    s = Fase(15).fundo('2020a0 3020b0 5018b0 8010b0 b010b0 d818a8 f04090 f88060', **CIDADE, rec=T('180030 400858 b81890 e84090 f89070', 1))
    a = T('0c0818 302050 685090 a898d0 e8e0f8', .9)
    s.poe(pc('arcos', a), pc('vitral', T('100820 382858 7858a0 d0b0d8 f8e8f8', .75)), pc('arcos', a), abre=pn(15, T('0c0818 302050 685090 a898d0 e8e0f8', .5)), volta=1)
    s.fecha(solo('ladrilho', T('201840 504080 9080c0 d8c8f0')), tampo('tapete', T('501048 a02080 e060a0 f8c8d8')),
            frente('balaustre', a), 'd8c8f0', '281040')
    s.grava()


@fase
def f16():
    """In Your Room: o quarto escuro, quase sem cor"""
    a = T('040404 242424 545050 989088 e8e0d0')
    s = Fase(16).fundo('080808', None)
    s.poe(pc('corredor', T('040404 1c1c20 484448 888078 d8d0c0')), sala(a), pc('papel', a), abre=pn(16, a), volta=1)
    s.fecha(solo('taco', T('0c0c0c 343230 686460 a8a098')), None, None)
    s.grava()


@fase
def f17():
    """It's No Good: o lounge, neon rosa e azul-piscina"""
    s = Fase(17).fundo('100818', None)
    a = T('100818 401848 903070 e070a0 f8d0b8', .7); b = T('081820 104858 209090 70d8c0 f0f8d0', .75)
    s.poe(pc('portao', b), pc('corredor', b), pc('portao', a), pc('bar', a), abre=pn(17, T('100818 401848 903070 e070a0 f8d0b8', .5)), volta=1)
    s.nome(0, 48, 64, 'LOUNGE', neon='f860c0')
    s.nome(2, 48, 64, 'LOUNGE', neon='f860c0')
    s.fecha(solo('tapete', T('200828 581848 984070 e0a088')), tampo('ladrilho', T('104048 208890 70d8c8 f0f8e0')),
            frente('painel', a), 'f8c8a0', '301028')
    s.grava()


@fase
def f18():
    """Home: quartos para alugar"""
    s = Fase(18).fundo('080c18 0c1424 101c30 18283c', **NOITE, rec=T('04080c 102030 285058 f8d880', .9))
    a = T('081818 184848 308080 88c0a8 f8f0d0', .8); q = T('180c08 583020 a87048 e8c890 f8f8e8', .8)
    casa = pc('casa', T('180808 582018 a04830 d89868 f8e8c0', .7)); p = pc('papel', a); v = np.concatenate([pc('varanda', a), pc('varanda3', a)], 1)
    # o papel de parede cai onde o jogo tem as arandelas (lamp_x: 520, 1500 e 2080)
    s.poe(pn(18, T('081018 203038 505048 a88860 f8e8c0', .25)), p, v, casa[:, :136], pc('portao', q), p, casa[:, :320], p, v, casa[:, :336])
    s.nome(0, 400, 60, 'ROOMS', 'FOR RENT', neon='f83828')
    s.nome(6, 186, 64, 'ROOMS', 'FOR RENT', neon='f83828')
    s.nome(9, 186, 64, 'ROOMS', 'FOR RENT', neon='f83828')
    s.fecha(solo('taco', T('181010 503020 906040 c8a070')), tampo('tapete', T('103838 287878 68b8a0 d8f0c8')),
            frente('painel', q))
    s.grava()


@fase
def f19():
    """Dream On: a estrada noturna, com a cidade do outro lado da agua"""
    s = Fase(19).fundo('080820 081030 101840 182858 284070 386088', **BAIA, pe=150, rec=T('040818 102048 306090 a0c0d0 f8f0a8', .9))
    s.lua(150, 50, 14, 'f0f0d8', 'b0b8c0')
    a = T('040818 182848 406088 90b8c8 f8f8d0', .75)
    s.poe(pc('gradil', a), pc('arvore', a), pc('motos', a), pc('gradil', a), pc('posto', T('080818 282850 605888 b0a0c0 f8f0c0', .85)), abre=pn(19, T('040818 182848 406088 90b8c8 f8f8d0', .5)), volta=1)
    s.nome('a', 29, 72, 'MOTEL', neon='f8f0a8')
    s.nome(4, 68, 64, 'MOTEL', neon='f8f0a8')
    s.fecha(solo('pedra', T('101838 304068 607898 b0c8d8')), tampo('metro', T('183058 4078a0 90c0d0 f0f8f0')),
            frente('banco', a), 'b0c8d8', '182038')
    s.grava()


@fase
def f20():
    """Precious: a arena dourada"""
    s = Fase(20).fundo('281008 381808 502008 703010 984818', **POVO, pe=130, rec=T('180804 502008 a85818 f8c860', .95))
    a = T('180804 582808 a86018 e8a838 f8f0a8', .85)
    s.poe(pc('corredor', T('200804 702008 b86820 f0b848 f8f8c0', .7)), pc('arcos', a), pc('arcos', a), pc('vitral', a), abre=pn(20, T('180804 582808 a86018 e8a838 f8f0a8', .4)), volta=1)
    s.nome('a', 226, 72, 'PRECIOUS', neon='f8d868')
    s.nome(2, 100, 64, 'PRECIOUS', neon='f8d868')
    s.fecha(solo('ladrilho', T('301004 804010 c88828 f8d870')), tampo('tapete', T('580c10 a82018 e06828 f8d880')),
            frente('balaustre', a), 'f8d870', '401808')
    s.grava()


@fase
def f21():
    """Wrong: a rua de noite, vitrines acesas e carros"""
    s = Fase(21).fundo('081028 0c1838 102048 182c58', **NOITE, rec=T('040814 101c38 284060 f8d070', .9))
    a = H(-150, .8, 1.1); t = T('080c18 283048 506078 a0a090 f8e8a0', .6)
    s.poe(pc('portabar', T('081820 204048 407878 c8b870', .7)), pc('estaciona', T('0c1018 382830 805048 d0a070 f8f0b0', .55)), pc('mansao', t), vitrine(t, 'WRONG', 'WAY'), pc('poste', t), abre=pn(21, T('080c18 283048 506078 a0a090 f8e8a0', .4)), volta=1)
    s.nome('a', 90, 64, 'WRONG'); s.nome('a', 170, 64, 'WAY')
    s.fecha(solo('rua', T('101820 303c48 607078 a0a898')), tampo('calcada', T('283040 586878 a0a8a8 f0e8d0')),
            frente('tijolo', T('180c10 502828 985040 e0a070')), 'a0a898', '282020')
    s.grava()


@fase
def f22():
    """Soothe My Soul: o clube em preto e branco"""
    a = T('040404 303030 707070 b8b8b8 f8f8f8')
    s = Fase(22).fundo('080808 101010 181818', **POVO, pe=118, rec=T('080808 303030 808080 d0d0d0'))
    s.poe(pc('portao', a), pc('ringue', a), pc('papel', a), pc('bar', a), pc('portao', a), abre=pn(22), volta=1)
    s.nome(1, 192, 64, 'SOUL CLUB', neon='f8f8f8')
    s.fecha(solo('ladrilho', T('101010 484848 a0a0a0 f0f0f0')), None, None)
    s.grava()


@fase
def f23():
    """Cover Me: a colonia do planeta vermelho"""
    s = Fase(23).fundo('082830 0c3038 103840 184850 286060', f=4, x0=1024, x1=1280, espelha=True, y0=60, y1=140, pe=150, rec=T('300808 681810 a83820 e07838'))
    a = T('180c10 582018 a84828 e89858 f8e8c0', .85); v = T('081820 184850 408888 a0c8b0 f8f0d0', .85)
    s.poe(pc('vigas', v), pc('cofre', a), pc('galpao', a), pc('cofre2', v), abre=pn(23, T('180c10 582018 a84828 e89858 f8e8c0', .3)), volta=1)
    s.nome(0, 192, 64, 'GRABBSTREAM', neon='f89838', hastes=True)
    s.fecha(solo('metal', T('501810 983820 d87040 f8c890')), tampo('metal', T('104048 308080 80c8b8 f0f8d8')),
            frente('armario', v), 'f8c890', '300c08')
    s.grava()


@fase
def f24():
    """Ghosts Again: o telhado, preto e branco, xadrez contra o tempo"""
    a = T('080808 383840 787880 b8b8c0 f8f8f8')
    s = Fase(24).fundo('505058 686870 808088 a0a0a8 c8c8d0 f0f0f8', **CIDADE, rec=T('484850 787880 a0a0a8 d8d8e0'))
    s.lua(330, 50, 15, 'f8f8f8', 'c0c0c8')
    s.poe(pc('arcos', a), pc('gradil', a), pc('poste', a), pc('gradil', a), pc('lixo', a), pc('vigas', a), abre=pn(24), volta=1)
    s.fecha(xadrez(a), tampo('calcada', T('505058 9090a0 d0d0d8 f8f8f8')),
            frente('balaustre', a), 'f8f8f8', '303038')
    s.grava()


@fase
def f13():
    """Enjoy the Silence: a escadaria do rei, das pedras da vila ao salao dos vitrais.
    Vertical (256x1024). As ondas travam com a camera em 650, 420, 190 e 8: os patamares
    ficam nas linhas em que se luta (camera + 145..200)."""
    L, A = 256, 1024
    t = np.zeros((A, L, 4), np.float32)
    ceu = 'f8d8a0 f0b890 d89898 a880a8 7870a8 5068a0 406090 386080'.split()
    for y in range(A): t[y] = F.rgb(ceu[min(y // 8 * 8 * len(ceu) // 840, 7)])
    ped = T('283040 586070 98a0a0 d8d8c0'); esc = T('181c28 404858 707880 a8a898')
    rei = T('300810 701020 b02830 e87858')
    chao = solo('pedra', ped)[:, :L]; degrau = solo('calcada', esc)[:, :L]; tap = solo('tapete', rei)[:, :L]
    X0, X1 = 48, 208                                             # largura da escada
    # encostas: relva embaixo, urze no meio, neve no alto
    cores = ('102010 285020 587830 a0b050', '181828 403858 785888 b898b8', '304068 6880a8 a8c0d8 f0f8f8')
    for (y0, y1), c in zip(((616, 928), (328, 616), (144, 328)), cores):
        e = np.tile(solo('pedra', T(c))[:64, :L], (6, 1, 1))[:y1 - y0]
        t[y0:y1] = e
        if y1 < 928:                                             # a troca de cor em degraus de mato
            for x in range(0, L, 8): t[y1:y1 + 8 * (x // 8 * 5 % 3), x:x + 8] = e[:8 * (x // 8 * 5 % 3), x:x + 8]
    # vila no pe da escada
    t[928:] = np.concatenate([solo('pedra', T('483828 806848 b89868 e8d8a0')), ] * 2)[:96, :L]
    # degraus de 8 linhas: espelho escuro embaixo, piso claro em cima, tapete no meio
    for y in range(144, 928, 8):
        k = y // 8 % 5 * 8
        t[y:y + 8, X0:X1] = degrau[k:k + 8, X0:X1]
        t[y:y + 8, 80:176] = tap[k:k + 8, 80:176]
        ret(t, X0, y, X1 - X0, 1, 'd8d8c0'); ret(t, 80, y, 96, 1, 'f0a078')
        ret(t, X0, y + 5, X1 - X0, 3, '282c38'); ret(t, 80, y + 5, 96, 3, '580c18')
    for y0, y1 in ((784, 856), (552, 624), (320, 392), (144, 208)):          # patamares
        n = y1 - y0
        t[y0:y1, X0:X1] = chao[:n, X0:X1]; t[y0:y1, 80:176] = tap[:n, 80:176]
        ret(t, X0, y1 - 8, X1 - X0, 2, 'f0f0d8'); ret(t, X0, y1 - 6, X1 - X0, 6, '383c48')
        ret(t, 80, y1 - 8, 96, 2, 'f8c098'); ret(t, 80, y1 - 6, 96, 6, '680c18')
    for x in (78, 176): ret(t, x, 144, 2, 784, 'e8b048')                     # galao dourado
    # parapeito, colunas com estatuas nos patamares e lampioes no meio dos lances
    copa = pc('arvore')[4:100, 24:160]
    for y, c in ((606, cores[0]), (374, cores[1]), (146, cores[2])):              # arvores na encosta
        r = T(c)(copa); cola(t, r, -88, y); cola(t, r[:, ::-1], L - 48, y)
    for y in range(144, 928, 8):
        for x in (X0 - 8, X1): ret(t, x, y, 8, 8, '908880'); ret(t, x, y, 8, 2, 'e0d8c0'); ret(t, x, y + 7, 8, 1, '383038')
    arco = pc('arcos', T('201828 504858 908890 d0c8b8 f8f8e8', .95)); col = arco[:, 156:192]
    lamp = pc('poste', T('101418 384048 788080 d8c890 f8f8d0', .8))[:, 32:76]
    lamp[96:, :15, 3] = 0; lamp[96:, 30:, 3] = 0                 # sem a grade de volta
    for y in (840, 608, 376):
        cola(t, col, 4, y - 144); cola(t, col[:, ::-1], L - 40, y - 144)
    cola(t, lamp, 0, 820); cola(t, lamp[:, ::-1], L - 44, 820)
    # salao dos vitrais no alto
    s = pc('vitral', T('181030 483870 8878a8 d8b8a0 f8f0d0', .75)); s = s[:, 52:308]
    t[:144] = F.rgb('383060'); cola(t, s, 0, 0)
    s2 = Fase(13); s2.bg1 = t; s2.bg2[:] = 0
    s2.grava()
