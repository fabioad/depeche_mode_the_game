#!/usr/bin/env python3
"""inimigos.py - redesenhos dos inimigos e chefes (14 tipos + a Mao de Bronze).

- Os prompts ficam em fontes/inim_<nome>.txt e as folhas geradas em
  fontes/inim_<nome>.png (grade 4x4, 16 poses na ordem de lutadores.QUADROS).
- A mao de Bronze e um caso especial: 2 quadros 64x64 (punho / mao aberta)
  em fontes/inim_mao.png, virados para mao_til.bin (blocos 32x32, 2 quadros).
- paletas: os tipos que compartilham paleta no motor sao quantizados contra a
  MESMA paleta (INI_PAL para fan/security/paparazzo; GANGUE_PAL para
  gangue/rixa e o swap GANGUE2_PAL; MESTRE_PAL para mestre/mestre2).
  Os demais tipos derivam a propria paleta de 15 cores da folha gerada.

Uso:
  python3 inimigos.py --prompts          # (re)grava os .txt em fontes/
  python3 inimigos.py --gerar [nomes...] # chama o OpenRouter (2K, 1 folha por tipo)
  python3 inimigos.py --montar           # processa as folhas, grava out/ e previas
  python3 inimigos.py --gravar           # copia os .bin para a copia de build
"""
import os
import sys
import shutil
import struct
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')
OUT = os.path.join(AQUI, 'out')
sys.path.insert(0, AQUI)
import gerar
import montar

# nome no motor -> descricao visual (arquetipo mantido, traco novo)
PERSONAGENS = {
    'fan': "FAN, an excitable 1981 new-wave fan: shaggy mousy-brown hair, pale skin, bright pink T-shirt with a lighter pink chest stripe, straight blue jeans, white sneakers. Energetic, adoring, slightly goofy.",
    'security': "SECURITY, a burly nightclub bouncer: shaved head with short stubble, square jaw, thick neck, broad shoulders; tight crisp white short-sleeved dress shirt, dark charcoal trousers, heavy black shoes, black belt; stern glare.",
    'paparazzo': "PAPARAZZO, a sleazy 1980s tabloid photographer: oily dark slicked-back hair, dark sunglasses, khaki multi-pocket photographer's jacket over a dark shirt, brown trousers, dark shoes; a small vintage black 35mm camera hangs on a strap at the center of his chest. Slimy grin.",
    'pirata': "PIRATA, a cassette-tape pirate and bootlegger: red bandana with small white polka dots tied around his head, black eye patch over one eye, stubble, red-and-white horizontally striped long-sleeve shirt, brown trousers, dark boots. Sneaky smirk.",
    'pintor': "PAINTER, an eccentric house painter: red beret, thin pencil mustache, white painter's smock splattered with bright paint blots of red, blue and yellow, light grey overalls with paint stains, paint smears on one cheek, red sneakers. Cheerful and messy.",
    'reporter': "REPORTER, a 1980s tabloid journalist: beige fedora with a red band, tan trench coat with wide lapels, white shirt and red tie, dark trousers, brown shoes, sharp toothy grin, a press card tucked in his hat band.",
    'executivo': "EXECUTIVE, a smarmy 1980s corporate shark: slicked dark-brown hair, navy-blue pinstripe suit (jacket and trousers), white shirt, bright red tie, brown shoes, oversized grasping hands with big knuckles. Arrogant smile.",
    'gangue': "GANGUE, a street punk brawler: black leather biker vest studded with silver studs worn over a bare chest and bare muscular arms, a bright red bandana tied around his head with a small knot, blue jeans, white sneakers, sneering tough guy.",
    'marinheiro': "SAILOR, a rowdy navy sailor on shore leave: white sailor cap (gob hat), blue-and-white horizontally striped long-sleeve shirt with a blue neckerchief, white bell-bottom trousers, black shoes, burly, cocky grin.",
    'grafico': "PRINT-SHOP WORKER, a pressman from a newspaper plant: blue mechanic's cap, blue denim overalls over a white shirt with rolled sleeves, brown work boots, ink smudges on the apron, sturdy and grumpy.",
    'grabb': "MR. GRABB, the recurring villain, a 1981 nightclub owner and music mogul: slicked-back grey hair, grey mustache and goatee, sharp grey double-breasted suit, white shirt, red tie, red pocket square, black shoes, huge grasping hands, heavyset, smug grin.",
    'mestre': "MASTER PAINTER (one of the Painters boss duo), a burly flamboyant artist: red beret, thick handlebar mustache, white painter's smock covered in bold paint splashes of red, blue and yellow, light grey trousers, red work boots, blue paint splash on one shoulder. Heavy, theatrical, menacing.",
    'rixa': "RIXA (one of the Rixa Brothers boss duo), a heavyset street brawler twin: bright red bandana tied around his head, thick black beard, white tank top with a red horizontal chest stripe, black trousers, white sneakers, bare muscular arms, huge fists. Brutish.",
    'manchete': "LORD HEADLINE, a pompous newspaper magnate: purple top hat with a red band, white walrus mustache and white sideburns, monocle, purple tailcoat over a white waistcoat with tiny newspaper print, white shirt, red bow tie, black trousers, black shoes, heavyset, arrogant.",
}

POSES = [
    "Idle: standing in a ready fighting stance facing right, fists raised in a guard, feet apart.",
    "Walk stride A, facing right: front leg forward, opposite arm forward, normal brawler walk.",
    "Walk passing pose, facing right: legs passing each other, mid-stride, arms swinging.",
    "Walk stride B, facing right: opposite leg forward, same brawler walk.",
    "Punch A: straight punch to the right, lead arm fully extended with a clenched fist, front leg lunged forward, torso twisted.",
    "Fallen: lying flat on his back on the floor, body horizontal and stretched out, arms near the body, head to the left, feet to the right.",
    "Punch B: opposite-arm hook punch to the right, arm bent at the elbow, torso twisted the other way, other arm guarding.",
    "Kick: high front kick to the right with one leg fully extended horizontally, arms balanced and raised.",
    "Jump: jumping straight up in the air, knees tucked, both arms raised.",
    "Flying kick: leaping forward kick to the right in the air, one leg extended, body leaning back.",
    "Descending attack: dropping down from the air with a downward angled kick, body compact, facing right.",
    "Grab: stepping forward with both arms stretched out to the right, hands open to seize an opponent.",
    "Knee strike: standing on one leg, driving the other knee up, both hands pulling an imaginary opponent down.",
    "Throw: both arms thrust forward to the right, torso leaning forward, as if hurling an opponent away.",
    "Hurt: recoiling backwards in pain, head back, chest pushed out, arms flung up and back.",
    "Crouch: crouching low in a compact defensive guard, knees deeply bent, fists up.",
]

CABECALHO = ("Create a NEW 2048x2048 pixel-art sprite sheet in a 4 columns x 4 rows grid (16 equal cells). "
             "Pure flat chroma-key green background (#00FF00) filling every gap, no grid lines, no labels, "
             "no text, no floor, no shadows, no props. Each cell has exactly ONE full-body pose of the same "
             "character, centered in its cell, entirely visible with a clear green margin around the figure, "
             "feet not cropped.\n\n"
             "Character: {char} 16-bit SNES arcade beat 'em up pixel art in the style of Final Fight "
             "(Capcom, 1990): crisp 1px dark outlines, cel shading, limited palette, clean readable silhouette, "
             "sturdy arcade brawler proportions.\n\n"
             "Poses, left to right, top row then bottom row:\n{poses}\n\n"
             "All standing poses are three-quarter view facing right, feet at the same baseline inside each cell. "
             "No weapon or item in the hands, no extra characters.")

PROMPT_MAO = (
    "Create a NEW wide 16:9 pixel-art sprite sheet in a 2 columns x 1 row grid (2 equal cells). "
    "Pure flat chroma-key green background (#00FF00) filling every gap, no grid lines, no labels, no text, "
    "no floor, no shadows. Each cell has exactly ONE pose of the SAME giant bronze statue hand, centered, "
    "entirely visible with a clear green margin around it.\n\n"
    "Character: THE BRONZE HAND, a colossal ancient bronze sculpture of a human hand brought to life: "
    "aged bronze with a warm golden-brown metal ramp, bright top-left highlights, deep shadows and patches of "
    "green verdigris patina; thick sculpted fingers, weathered knuckles. A grey pinstripe suit sleeve cuff "
    "(the villain's arm) grips the wrist at the top edge of each cell. 16-bit SNES arcade pixel art in the "
    "style of Final Fight (Capcom, 1990), crisp dark outlines, cel shading.\n\n"
    "Poses, left to right:\n"
    "1. Clenched fist: the giant bronze hand closed into a massive fist, knuckles toward the viewer, "
    "fingers folded, suit cuff at the top, as if about to smash downward.\n"
    "2. Open palm: the same giant bronze hand open flat with all fingers spread wide and pointing down, "
    "palm pressed toward the ground, suit cuff at the top.\n\n"
    "Both frames are the same size and aligned at the top."
)


def prompts():
    os.makedirs(FONTES, exist_ok=True)
    for nome, char in PERSONAGENS.items():
        poses = '\n'.join(f'{i + 1}. {p}' for i, p in enumerate(POSES))
        txt = CABECALHO.format(char=char, poses=poses)
        open(os.path.join(FONTES, f'inim_{nome}.txt'), 'w').write(txt)
    open(os.path.join(FONTES, 'inim_mao.txt'), 'w').write(PROMPT_MAO)
    print('prompts gravados em', FONTES)


def gerar_um(nome):
    if nome == 'mao':
        return gerar.gera(open(os.path.join(FONTES, 'inim_mao.txt')).read(), [],
                          os.path.join(FONTES, 'inim_mao.png'), proporcao='16:9', tamanho='2K')
    return gerar.gera(open(os.path.join(FONTES, f'inim_{nome}.txt')).read(), [],
                      os.path.join(FONTES, f'inim_{nome}.png'), proporcao='1:1', tamanho='2K')


def gerar_lista(nomes):
    for n in nomes:
        alvo = os.path.join(FONTES, f'inim_{n}.png')
        if os.path.exists(alvo) and os.path.getsize(alvo) > 20000:
            print('ja existe', alvo)
            continue
        print('gerando', n, '...')
        gerar_um(n)


# ===========================================================================
# paletas fixas (indice 0 = transparente/nao usado; 1 = contorno)
# ===========================================================================
OUTLINE = (20, 18, 26)

INI_PAL = [(0, 0, 0),
           (22, 20, 28), (252, 252, 252), (198, 202, 214), (132, 136, 152), (74, 76, 92),
           (32, 32, 44), (252, 214, 170), (224, 166, 120), (170, 112, 74), (108, 70, 44),
           (56, 36, 24), (252, 148, 188), (214, 72, 132), (72, 100, 168), (176, 140, 92)]

GANGUE_PAL = [(0, 0, 0),
              (20, 16, 22), (250, 250, 250), (222, 46, 48), (250, 206, 162), (220, 160, 112),
              (164, 106, 70), (190, 194, 206), (120, 124, 138), (72, 100, 168), (44, 64, 112),
              (26, 26, 36), (62, 62, 78), (58, 40, 30), (110, 78, 54), (148, 152, 168)]
GANGUE2_PAL = list(GANGUE_PAL)
GANGUE2_PAL[3] = (64, 112, 232)          # bandana/faixa: vermelho -> azul

MESTRE_PAL = [(0, 0, 0),
              (20, 16, 24), (250, 248, 244), (226, 52, 48), (58, 104, 214), (246, 206, 64),
              (250, 206, 160), (222, 158, 110), (166, 104, 68), (82, 52, 34), (198, 200, 210),
              (140, 144, 158), (72, 74, 90), (58, 158, 86), (255, 228, 196), (30, 28, 36)]
MESTRE2_PAL = list(MESTRE_PAL)
MESTRE2_PAL[3], MESTRE2_PAL[4] = MESTRE_PAL[4], MESTRE_PAL[3]   # vermelho <-> azul

MAO_PAL = [(0, 0, 0), (34, 18, 8), (255, 232, 160), (236, 188, 96), (200, 142, 62),
           (156, 100, 42), (112, 66, 28), (74, 42, 20), (104, 156, 128), (96, 96, 110),
           (62, 62, 74), (236, 236, 240), (170, 170, 182), (0, 0, 0), (0, 0, 0), (0, 0, 0)]

# tipos com paleta propria derivada da folha
PAL_PROPRIAS = ('pirata', 'pintor', 'reporter', 'executivo', 'marinheiro', 'grafico', 'grabb', 'manchete')


FORCADAS = {
    'reporter': [(216, 44, 44)],
    'executivo': [(224, 44, 52)],
    'grabb': [(216, 44, 50)],
    'manchete': [(212, 40, 64)],
    'pintor': [(214, 54, 50), (56, 104, 214), (246, 206, 64)],
}


def paleta_auto(frames, n=14, forcadas=()):
    """ate 14 cores por median cut sobre todos os pixels opacos dos 16 quadros;
    'forcadas' entram no fim (destaques que o median cut engoliria)"""
    n = n - len(forcadas)
    px = np.concatenate([rgb[a].astype(np.uint8) for rgb, a in frames if a.any()])
    N = len(px)
    cols = 256
    rows = (N + cols - 1) // cols
    buf = np.zeros((rows * cols, 3), dtype=np.uint8)
    buf[:N] = px
    imq = Image.fromarray(buf.reshape(rows, cols, 3), 'RGB').quantize(
        colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = imq.getpalette()
    cores = [(pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]) for i in range(n)]
    cores.sort(key=lambda c: -(0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]))
    return [(0, 0, 0), OUTLINE] + cores + list(forcadas)


def encaixa_q(rgb, alfa, larg, alt, base_y, pal):
    q = montar.quantiza(rgb, alfa, pal)
    g = np.zeros((alt, larg), dtype=np.int32)
    nh, nw = q.shape
    x = round((larg - nw) / 2)
    y = base_y - nh
    g[y:y + nh, x:x + nw] = q
    m = g > 0
    g[ndi.binary_dilation(m, np.ones((3, 3), bool)) & ~m] = 1
    return g


def le_folha(nome, alto=57, alto_caido=28):
    """recorta as 16 poses da folha 4x4 e devolve (rgb, alfa) reduzidos,
    todas na escala da pose em pe (montar.alto_na_escala)"""
    path = os.path.join(FONTES, f'inim_{nome}.png')
    poses = montar.celulas(path, 4, 4)
    deit = montar.deitado(path, (768, 768))
    if deit is not None:
        poses[5] = deit
    frames = []
    for i, p in enumerate(poses):
        if p is None:
            raise SystemExit(f'inim_{nome}: quadro {i} nao encontrado')
        if i == 5:
            frames.append(montar.reduz(p, min(alto_caido, montar.alto_na_escala(p, poses[0], alto)), 60, 60))
        else:
            frames.append(montar.reduz(p, montar.alto_na_escala(p, poses[0], alto), 30, 30))
    return frames


def processa(nome):
    """-> (lista de (grade, deitado), paleta de 16 cores)"""
    frames = le_folha(nome)
    if nome in ('fan', 'security', 'paparazzo'):
        pal = INI_PAL
    elif nome in ('gangue', 'rixa'):
        pal = GANGUE_PAL
    elif nome == 'mestre':
        pal = MESTRE_PAL
    else:
        pal = paleta_auto(frames, forcadas=FORCADAS.get(nome, ()))
    qs = []
    for i, (rgb, alfa) in enumerate(frames):
        if i == 5:
            qs.append((encaixa_q(rgb, alfa, 64, 32, 30, pal), True))
        else:
            qs.append((encaixa_q(rgb, alfa, 32, 64, 62, pal), False))
    return qs, pal


def processa_mao():
    """2 quadros 64x64 (punho, mao aberta) na paleta MAO_PAL"""
    path = os.path.join(FONTES, 'inim_mao.png')
    poses = montar.celulas(path, 2, 1)
    quadros_ = []
    for i, p in enumerate(poses):
        if p is None:
            raise SystemExit(f'inim_mao: quadro {i} nao encontrado')
        rgb, alfa = montar.reduz(p, 62, 62, 62)
        q = montar.quantiza(rgb, alfa, MAO_PAL)
        g = np.zeros((64, 64), dtype=np.int32)
        nh, nw = q.shape
        x = round((64 - nw) / 2)
        y = round((64 - nh) / 2)
        g[y:y + nh, x:x + nw] = q
        m = g > 0
        g[ndi.binary_dilation(m, np.ones((3, 3), bool)) & ~m] = 1
        quadros_.append(g)
    return quadros_


def escreve_pal(nome, pal):
    open(os.path.join(OUT, nome), 'wb').write(montar.pal_bin(pal))


def previa_inimigos(tudo, caminho, zoom=2):
    """uma linha por tipo; 'tudo' = lista de (rotulo, qs, pal)"""
    passo, w, h = 66, 16 * 66 + 2, len(tudo) * 68 + 2
    out = Image.new('RGB', (w, h), (28, 28, 38))
    for li, (rot, qs, pal) in enumerate(tudo):
        for k, (g, deit) in enumerate(qs):
            x0 = 2 + k * passo
            y0 = 2 + li * 68
            if deit:
                for y in range(32):
                    for x in range(64):
                        if g[y, x]:
                            out.putpixel((x0 + x, y0 + y + 32), pal[g[y, x]])
            else:
                for y in range(64):
                    for x in range(32):
                        if g[y, x]:
                            out.putpixel((x0 + x, y0 + y), pal[g[y, x]])
        for x in range(0, 32):
            out.putpixel((2 + x, y0 + 64), (90, 90, 110))
    out.resize((w * zoom, h * zoom), Image.NEAREST).save(caminho)
    return caminho


def montar_tudo():
    os.makedirs(OUT, exist_ok=True)
    linhas = []
    feito = {}
    for nome in PERSONAGENS:
        qs, pal = processa(nome)
        feito[nome] = (qs, pal)
        linhas.append((nome, qs, pal))
        if nome == 'gangue':
            feito['gangue2'] = (qs, GANGUE2_PAL)
            linhas.append(('gangue2', qs, GANGUE2_PAL))
        if nome == 'mestre':
            feito['mestre2'] = (qs, MESTRE2_PAL)
            linhas.append(('mestre2', qs, MESTRE2_PAL))
        if nome == 'rixa':
            feito['rixa2'] = (qs, GANGUE2_PAL)
            linhas.append(('rixa2', qs, GANGUE2_PAL))
    previa_inimigos(linhas, os.path.join(OUT, 'previa_inimigos.png'))
    maos = processa_mao()
    # previa da mao (2 quadros 64x64, x3)
    pm = Image.new('RGB', (2 * 70 + 4, 70 + 4), (28, 28, 38))
    for k, g in enumerate(maos):
        for y in range(64):
            for x in range(64):
                if g[y, x]:
                    pm.putpixel((4 + k * 70 + x, 4 + y), MAO_PAL[g[y, x]])
    pm.resize((pm.width * 3, pm.height * 3), Image.NEAREST).save(os.path.join(OUT, 'previa_mao.png'))
    return feito, maos


def grava_tudo(feito, maos):
    """grava os bins/paletas em out/ e copia para a copia de build"""
    for nome in PERSONAGENS:
        if nome == 'mao':
            continue
        qs, pal = feito[nome]
        montar.grava(nome, qs)
    # a Mao de Bronze: blocos 32x32 na ordem (0,0),(32,0),(0,32),(32,32) por quadro
    lista = [(m, x, y) for m in maos for y in (0, 32) for x in (0, 32)]
    dados = montar.blocos(lista)
    assert len(dados) == 4096, len(dados)
    open(os.path.join(OUT, 'mao_til.bin'), 'wb').write(dados)
    # paletas
    escreve_pal('luta_ini_pal.bin', INI_PAL)
    escreve_pal('pal_gangue.bin', GANGUE_PAL)
    escreve_pal('pal_gangue2.bin', GANGUE2_PAL)
    escreve_pal('pal_mestre.bin', MESTRE_PAL)
    escreve_pal('pal_mestre2.bin', MESTRE2_PAL)
    escreve_pal('pal_mao.bin', MAO_PAL)
    for nome in PAL_PROPRIAS:
        _, pal = feito[nome]
        escreve_pal(f'pal_{nome}.bin', pal)
    print('gravados em', OUT)
    # copia para a copia de build
    dst = os.environ.get('DM_BUILD')
    if not dst and os.path.exists('/tmp/dm-build-path'):
        dst = open('/tmp/dm-build-path').read().strip()
    if not dst:
        raise SystemExit('defina DM_BUILD=<copia da build>')
    gfx = os.path.join(dst, 'game', 'gfx')
    arqs = [f'luta_{n}.bin' for n in PERSONAGENS if n != 'mao'] + ['mao_til.bin', 'luta_ini_pal.bin',
            'pal_gangue.bin', 'pal_gangue2.bin', 'pal_mestre.bin', 'pal_mestre2.bin', 'pal_mao.bin'] + \
           [f'pal_{n}.bin' for n in PAL_PROPRIAS]
    for a in arqs:
        shutil.copyfile(os.path.join(OUT, a), os.path.join(gfx, a))
    print(f'{len(arqs)} arquivos copiados para {gfx}')


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--montar' in args or '--gravar' in args:
        feito, maos = montar_tudo()
        print({n: len(qs) for n, (qs, pal) in feito.items()})
        if '--gravar' in args:
            grava_tudo(feito, maos)
    elif '--prompts' in args:
        prompts()
    elif '--gerar' in args:
        prompts()
        nomes = [a for a in args if a != '--gerar'] or list(PERSONAGENS) + ['mao']
        gerar_lista(nomes)
