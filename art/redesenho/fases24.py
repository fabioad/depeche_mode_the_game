#!/usr/bin/env python3
"""fases24.py - dados das 24 fases compartilhados entre o redesenho (stages.py)
e a implementacao no motor (impl_fases.py -> main.c + bg_gfx.asm).

PLAT/BUR tem de ser identicos aos arrays plat_x0/plat_x1/bur_x0/bur_x1 de main.c:
o engine usa o indice current_stage (0..23).
"""

# (platA_x0, platA_x1, platB_x0, platB_x1) - 24 fases
PLAT = [
    (360, 520, 2000, 2160),   # 01
    (400, 560, 2040, 2200),   # 02
    (340, 500, 1980, 2140),   # 03
    (420, 580, 2080, 2240),   # 04
    (380, 540, 1920, 2080),   # 05
    (440, 600, 1980, 2140),   # 06
    (360, 520, 2060, 2220),   # 07
    (420, 580, 1900, 2060),   # 08
    (480, 640, 2040, 2200),   # 09
    (340, 500, 2120, 2280),   # 10
    (400, 560, 1960, 2120),   # 11
    (460, 620, 2080, 2240),   # 12
    (360, 520, 2020, 2180),   # 13
    (420, 580, 1840, 2000),   # 14
    (380, 540, 2040, 2200),   # 15
    (440, 600, 2140, 2300),   # 16
    (360, 520, 1960, 2120),   # 17
    (400, 560, 2080, 2240),   # 18
    (480, 640, 1880, 2040),   # 19
    (420, 580, 2020, 2180),   # 20
    (340, 500, 2100, 2260),   # 21
    (380, 540, 1940, 2100),   # 22
    (460, 620, 2060, 2220),   # 23
    (400, 560, 1980, 2140),   # 24
]

# (bur_x0, bur_x1) - 24 fases
BUR = [
    (1380, 1428), (1320, 1368), (1460, 1508), (1280, 1328), (1540, 1588),
    (1320, 1368), (1420, 1468), (1280, 1328), (1500, 1548), (1360, 1408),
    (1260, 1308), (1440, 1488), (1340, 1388), (1520, 1568), (1300, 1348),
    (1400, 1448), (1280, 1328), (1460, 1508), (1360, 1408), (1520, 1568),
    (1300, 1348), (1420, 1468), (1280, 1328), (1480, 1528),
]

# ondas (8 ondas x 6 slots) - os 5 modelos ja balanceados das fases 01-05
ONDAS = [
    [1,1,0,0,0,0, 1,1,1,0,0,0, 1,2,1,0,0,0, 3,1,1,3,0,0, 2,1,2,0,0,0, 3,2,1,3,0,0, 1,1,2,1,3,0, 2,3,2,3,1,0],
    [1,1,0,0,0,0, 1,2,1,0,0,0, 2,2,1,0,0,0, 3,1,1,0,0,0, 1,2,3,1,0,0, 2,3,2,1,0,0, 1,1,1,2,3,0, 3,2,1,3,1,2],
    [1,1,0,0,0,0, 2,1,1,0,0,0, 2,2,1,0,0,0, 3,1,2,1,0,0, 1,1,3,1,0,0, 2,3,1,2,0,0, 3,3,1,1,2,0, 1,2,3,1,2,1],
    [1,2,0,0,0,0, 1,2,1,0,0,0, 3,3,1,0,0,0, 2,2,1,1,0,0, 3,1,2,3,0,0, 1,1,2,2,0,0, 3,2,3,1,2,0, 1,2,1,2,3,3],
    [1,1,0,0,0,0, 3,1,1,0,0,0, 2,3,2,0,0,0, 3,3,1,0,0,0, 1,2,1,3,0,0, 2,2,3,3,0,0, 1,3,2,1,3,0, 3,2,1,3,2,3],
]

# itens (10 por fase, nas posicoes fixas ob_x[10])
ITENS = [
    "OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_COPO, OB_FRUTAS, OB_PEDESTAL, OB_CHA, OB_COPO, OB_FRUTAS",
    "OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS",
    "OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS",
    "OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS",
    "OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA",
]

# fases 06..24 (indice 5..23): dados de formacao, inimigos comuns (3), chefe(s),
# ajudantes (tipo 1..3, quantidade), nomes do chefe, modelo de ondas e de itens
NOVAS = [
    dict(i=5, title="Stripped", place="The scrapyard, 1986", place_pt="O ferro-velho, 1986",
         desc="Berlin in winter; the sound gets stripped down", desc_pt="Berlim no inverno; o som fica mais seco",
         ano=(19, 86), tipos=("T_PIRATA", "T_GANGUE", "T_SEGURANCA"), chefe=("T_GRABB", "255"), ajuda=(1, 2),
         nome="THE PROJECTIONIST", nome_pt="O PROJECIONISTA", ondas=0, itens=1),
    dict(i=6, title="Black Celebration", place="The rooftops, 1986", place_pt="Os telhados, 1986",
         desc="A whole album about the night", desc_pt="Um álbum inteiro sobre a noite",
         ano=(19, 86), tipos=("T_GANGUE", "T_PAPARAZZO", "T_GANGUE2"), chefe=("T_GRABB", "255"), ajuda=(2, 2),
         nome="GRABB RECORDS", nome_pt="GRAVAÇÕES GRABB", ondas=1, itens=2),
    dict(i=7, title="A Question of Lust", place="Backstage, 1986", place_pt="Bastidores, 1986",
         desc="Martin sings alone under the red light", desc_pt="Martin canta sozinho sob a luz vermelha",
         ano=(19, 86), tipos=("T_SEGURANCA", "T_REPORTER", "T_GRAFICO"), chefe=("T_MANCHETE", "255"), ajuda=(1, 2),
         nome="THE TOUR ACCOUNTANT", nome_pt="O CONTADOR DA TURNÊ", ondas=2, itens=3),
    dict(i=8, title="Strangelove", place="The deco avenue, 1987", place_pt="A avenida art déco, 1987",
         desc="Black and white with one red megaphone", desc_pt="Preto e branco com um megafone vermelho",
         ano=(19, 87), tipos=("T_REPORTER", "T_EXECUTIVO", "T_PAPARAZZO"), chefe=("T_RIXA", "255"), ajuda=(2, 2),
         nome="THE MEGAPHONE", nome_pt="O MEGAFONE", ondas=3, itens=4),
    dict(i=9, title="Never Let Me Down Again", place="The stadium gates, 1987", place_pt="Os portões do estádio, 1987",
         desc="The biggest tour reaches the stadium", desc_pt="A maior turnê chega ao estádio",
         ano=(19, 87), tipos=("T_SEGURANCA", "T_GANGUE", "T_FA"), chefe=("T_GRABB", "255"), ajuda=(3, 2),
         nome="THE STADIUM PROMOTER", nome_pt="O PROMOTOR DO ESTÁDIO", ondas=0, itens=0),
    dict(i=10, title="Behind the Wheel", place="The desert highway, 1987", place_pt="A estrada do deserto, 1987",
         desc="A black sedan on an endless road", desc_pt="Um sedã preto numa estrada sem fim",
         ano=(19, 87), tipos=("T_GANGUE2", "T_PIRATA", "T_EXECUTIVO"), chefe=("T_RIXA", "255"), ajuda=(1, 2),
         nome="THE BLACK SEDAN", nome_pt="O SEDÃ PRETO", ondas=1, itens=1),
    dict(i=11, title="Personal Jesus", place="The desert motel, 1990", place_pt="O motel do deserto, 1990",
         desc="A gas station far from everything", desc_pt="Um posto de gasolina longe de tudo",
         ano=(19, 90), tipos=("T_GANGUE", "T_GANGUE2", "T_EXECUTIVO"), chefe=("T_RIXA2", "255"), ajuda=(2, 2),
         nome="THE CORRUPT SHERIFF", nome_pt="O XERIFE CORRUPTO", ondas=2, itens=2),
    dict(i=12, title="Enjoy the Silence", place="The highlands, 1990", place_pt="As terras altas, 1990",
         desc="The king walks with his deck chair", desc_pt="O rei caminha com sua espreguiçadeira",
         ano=(19, 90), tipos=("T_PIRATA", "T_MARINHEIRO", "T_GANGUE"), chefe=("T_MESTRE", "T_MESTRE2"), ajuda=(0, 0),
         nome="THE NOISE AVALANCHE", nome_pt="A AVALANCHE DE RUÍDO", ondas=3, itens=3),
    dict(i=13, title="Halo", place="The circus, 1990", place_pt="O circo, 1990",
         desc="The travelling circus on the arid plain", desc_pt="O circo itinerante no descampado árido",
         ano=(19, 90), tipos=("T_FA", "T_PINTOR", "T_MARINHEIRO"), chefe=("T_MESTRE", "255"), ajuda=(3, 2),
         nome="THE STRONGEST MAN", nome_pt="O HOMEM MAIS FORTE", ondas=4, itens=4),
    dict(i=14, title="Walking in My Shoes", place="The purgatory mount, 1993", place_pt="O monte do purgatório, 1993",
         desc="Paper-cut mountains under a burning sky", desc_pt="Montanhas de papel sob um céu em chamas",
         ano=(19, 93), tipos=("T_GANGUE", "T_GANGUE2", "T_PAPARAZZO"), chefe=("T_GRABB", "T_RIXA"), ajuda=(0, 0),
         nome="THE INQUISITOR", nome_pt="O INQUISIDOR", ondas=0, itens=0),
    dict(i=15, title="In Your Room", place="The dark room, 1993", place_pt="O quarto escuro, 1993",
         desc="The longest tour behind every door", desc_pt="A turnê mais longa atrás de cada porta",
         ano=(19, 93), tipos=("T_SEGURANCA", "T_REPORTER", "T_GRAFICO"), chefe=("T_RIXA", "T_RIXA2"), ajuda=(0, 0),
         nome="THE TOUR ITSELF", nome_pt="A PRÓPRIA TURNÊ", ondas=1, itens=1),
    dict(i=16, title="It's No Good", place="The roadside lounge, 1997", place_pt="O lounge de beira de estrada, 1997",
         desc="Neon, cheap contracts and a comeback", desc_pt="Néon, contratos baratos e a volta",
         ano=(19, 97), tipos=("T_EXECUTIVO", "T_REPORTER", "T_GANGUE"), chefe=("T_GRABB", "T_MESTRE"), ajuda=(0, 0),
         nome="GRABB ENTERTAINMENT", nome_pt="GRABB ENTRETENIMENTO", ondas=2, itens=2),
    dict(i=17, title="Home", place="Rooms for rent, 1997", place_pt="Quartos para alugar, 1997",
         desc="Martin crosses the building room by room", desc_pt="Martin atravessa o prédio quarto a quarto",
         ano=(19, 97), tipos=("T_EXECUTIVO", "T_PAPARAZZO", "T_GRAFICO"), chefe=("T_MANCHETE", "255"), ajuda=(1, 2),
         nome="THE PALE TENANT", nome_pt="O INQUILINO PÁLIDO", ondas=3, itens=3),
    dict(i=18, title="Dream On", place="The night desert road, 2001", place_pt="A estrada noturna, 2001",
         desc="The band inside a car at night", desc_pt="A banda dentro de um carro à noite",
         ano=(20, 1), tipos=("T_PIRATA", "T_GANGUE", "T_GANGUE2"), chefe=("T_GRABB", "255"), ajuda=(2, 2),
         nome="THE TOW TRUCK", nome_pt="O GUINCHO", ondas=4, itens=4),
    dict(i=19, title="Precious", place="The golden arena, 2005", place_pt="A arena dourada, 2005",
         desc="An angel on a golden stage", desc_pt="Um anjo num palco dourado",
         ano=(20, 5), tipos=("T_SEGURANCA", "T_FA", "T_PINTOR"), chefe=("T_MANCHETE", "255"), ajuda=(3, 2),
         nome="THE COLLECTOR", nome_pt="O COLECIONADOR", ondas=0, itens=0),
    dict(i=20, title="Wrong", place="The steep street, 2009", place_pt="A ladeira, 2009",
         desc="A runaway car down the hill", desc_pt="Um carro desgovernado ladeira abaixo",
         ano=(20, 9), tipos=("T_GANGUE", "T_GANGUE2", "T_PIRATA"), chefe=("T_RIXA", "255"), ajuda=(1, 2),
         nome="THE RUNAWAY CAR", nome_pt="O CARRO DESGOVERNADO", ondas=1, itens=1),
    dict(i=21, title="Soothe My Soul", place="The black and white club, 2013", place_pt="O clube em preto e branco, 2013",
         desc="One spotlight, one old microphone", desc_pt="Um holofote, um microfone antigo",
         ano=(20, 13), tipos=("T_GANGUE", "T_FA", "T_SEGURANCA"), chefe=("T_MANCHETE", "255"), ajuda=(2, 2),
         nome="THE CRITIC", nome_pt="O CRÍTICO", ondas=2, itens=2),
    dict(i=22, title="Cover Me", place="The red planet, 2017", place_pt="O planeta vermelho, 2017",
         desc="Domes under a teal sky", desc_pt="Cúpulas sob um céu de estanho",
         ano=(20, 17), tipos=("T_EXECUTIVO", "T_GRAFICO", "T_PIRATA"), chefe=("T_GRABB", "255"), ajuda=(3, 2),
         nome="GRABBSTREAM", nome_pt="GRABBSTREAM", ondas=3, itens=3),
    dict(i=23, title="Ghosts Again", place="The rooftop, 2023", place_pt="O telhado, 2023",
         desc="A chess game against time", desc_pt="Uma partida de xadrez contra o tempo",
         ano=(20, 23), tipos=("T_GANGUE", "T_GANGUE2", "T_PAPARAZZO"), chefe=("T_GRABB", "255"), ajuda=(2, 3),
         nome="GRABB LEGACY", nome_pt="GRABB LEGACY", ondas=4, itens=4),
]

# tipos de fase (espelham o enum TP_* do main.c)
TP_PD, TP_PL, TP_BU, TP_AUTO, TP_RUSH, TP_FIM, TP_ESC = 0, 1, 2, 3, 4, 5, 6
TIPO = [TP_PD, TP_PD, TP_PD, TP_PD, TP_PL, TP_PD, TP_PL, TP_PD, TP_PD, TP_PD,
        TP_AUTO, TP_PD, TP_ESC, TP_BU, TP_PD, TP_RUSH, TP_PD, TP_PL, TP_AUTO,
        TP_PD, TP_AUTO, TP_BU, TP_PL, TP_FIM]

assert len(PLAT) == 24 and len(BUR) == 24 and len(NOVAS) == 19 and len(TIPO) == 24
