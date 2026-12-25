#!/usr/bin/env python3
"""cenas_novas.py - prompts dos cenarios das fases 06 a 24 (roteiro 11.2).

Uso: python3 cenas_novas.py            # grava fontes/faseXX-pan.txt
     python3 cenas_novas.py --gerar [..] # chama o OpenRouter (4:1, 4K) para as
                                          # fases pedidas (ou todas as que faltam)
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')

CENAS = {
    6: ("STRIPPED - Berlin scrapyard at night in winter: an abandoned red-brick industrial hall with tall broken "
        "windows on the left and a rusting old car parked against the wall; then a grove of bare leafless winter "
        "trees under a cold grey sky; then piles of crushed car wrecks, oil drums, chains and scrap metal under "
        "orange sodium streetlights and blue floodlight beams, with a huge dark billboard screen on a wooden "
        "scaffold; a small burning car wreck with a glowing television set on its roof; ending at a ruined brick "
        "building among bare trees at dawn."),
    7: ("BLACK CELEBRATION - rooftops of a 1980s city at night: black silhouettes of skyscrapers with scattered lit "
        "windows and cold blue light, rooftop water towers, TV antennas, ventilation ducts, brick parapets and fire "
        "escapes in the foreground, a pale full moon behind thin clouds in a deep navy sky."),
    8: ("A QUESTION OF LUST - backstage and stage of a 1986 concert tour: heavy red velvet curtains, stage trusses "
        "and rigging with glowing red spotlights, a wooden catwalk, flight cases, guitar racks, makeup mirrors with "
        "bulbs, coiled cables and a dark concrete loading area, all bathed in deep red light and warm shadows."),
    9: ("STRANGELOVE - a 1980s art deco avenue seen from street level, almost entirely in black and white: tall "
        "stepped deco skyscrapers with geometric reliefs and dark windows, blank cinema marquee shapes, ornate "
        "street lamps; the ONLY colour accent is a single bright red megaphone loudspeaker on a pole."),
    10: ("NEVER LET ME DOWN AGAIN - backstage concourse of a huge 1987 stadium at dusk: massive concrete stadium "
         "gates and turnstiles, chain-link fences, tour buses and equipment trucks, stacked road cases, giant "
         "stadium floodlight towers glowing against a deep blue-violet sky, glimpses of the floodlit pitch and "
         "stands beyond the gates."),
    11: ("BEHIND THE WHEEL - an endless American desert highway at sunset: cracked asphalt shoulder, wooden "
         "telephone poles with sagging wires, roadside diner and motel silhouettes with warm neon glow, distant "
         "purple mesas and cacti, a huge orange-pink sky with streaked clouds, the glow of a black vintage sedan's "
         "headlights far down the road."),
    12: ("PERSONAL JESUS - a dusty Sonora desert roadside in 1990: an old wooden motel and gas station with a "
         "weathered porch, a rusty vintage pickup truck, tall saguaro cacti, telephone poles, tumbleweeds, distant "
         "red rock mesas and a blazing bleached sky, warm ochre, sand and faded turquoise tones."),
    13: ("ENJOY THE SILENCE - a dramatic Scottish highland landscape: rocky heather-covered slopes, a winding stone "
         "path, a calm loch, snow-streaked mountains in the distance, a lone stone castle ruin on a hill, heavy "
         "dramatic clouds with patches of blue sky, muted greens, greys and purple heather."),
    14: ("HALO - a travelling 1990 circus camp on a rocky arid plain under an intense blue sky: wooden caravan "
         "trailers with big wheels, clotheslines full of white sheets, a striped big top tent, striped pedestals, "
         "blank banners, a tethered horse carriage, dry scrub and boulders."),
    15: ("WALKING IN MY SHOES - a stylized medieval purgatory made of cut-paper silhouettes: a huge black jagged "
         "mountain with a zigzag path and stone stairways climbing to a gothic tower at the top, a dramatic "
         "electric-blue and magenta sky with glowing orange fire-lit clouds near the peak, rocky ledges and "
         "gothic arches, surreal dreamlike stage."),
    16: ("IN YOUR ROOM - a dark monochrome room with peeling walls and a single bare light bulb hanging on a wire, "
         "several old wooden doors along the wall, a worn armchair, a small table, scattered tour cases, long "
         "shadows and deep black vignette, film-noir black and white tones."),
    17: ("IT'S NO GOOD - a tacky 1997 roadside hotel lounge and motel corridor: leopard-print and stained carpet, "
         "gold-trimmed doors, flickering pink and teal neon tubes, a small stage with red curtains and a disco "
         "ball, a cheap bar with bottles, wood paneling and cigarette haze."),
    18: ("HOME - a 1997 night apartment building shown as a cutaway dollhouse in side view: three storeys of small "
         "rooms with teal-petrol walls, wall sconces, white doors and windows, each room furnished differently "
         "(a boy's room with a glass of milk, a man reading in bed, an old couple, a cello, a card game), flat "
         "brick facade at the sides, palm trees and a blank red neon sign shape, city lights far away in the "
         "night sky; only tiny anonymous shadows inside the upper rooms, nobody on the ground."),
    19: ("DREAM ON - a lonely desert road at night under a huge starry sky and a pale moon: dark scrubland, "
         "silhouetted saguaro cacti, a neon-lit motel sign made of blank glowing shapes, tall highway lamps, "
         "distant mesas, the headlight glow of a vintage car on the roadside, deep blue and silver tones."),
    20: ("PRECIOUS - a grand 2005 arena stage in golden sepia tones: towering blank LED video walls, sweeping "
         "catwalks and ramps, cascading curtains of golden light, huge speaker arrays, art-deco arches, polished "
         "dark floor and warm amber glow."),
    21: ("WRONG - a steep American city street at night in 2009: brick and stone townhouses with lit windows, "
         "closed storefronts with awnings, fire hydrants, trash bins, parked vintage cars along the curb, tall "
         "street lamps casting yellow pools of light, a steep hill street rising in the distance, deep blue "
         "night sky."),
    22: ("SOOTHE MY SOUL - a classic black-and-white nightclub: a small bandstand with an old vintage chrome "
         "microphone on a stand, heavy velvet curtains, a single dramatic spotlight beam, the edge of a "
         "checkered dance floor, round tables in shadow, moody film-noir black, white and silver tones."),
    23: ("COVER ME - a retro-futuristic red planet colony: domed habitats with glowing windows, tall antennas and "
         "satellite dishes, a distant futuristic city on red mesas, dusty red terrain, stars and a dark teal sky, "
         "1970s sci-fi paperback colours of rust red, orange, cream and teal."),
    24: ("GHOSTS AGAIN - a black-and-white rooftop high above a city skyline at dusk: weathered stone parapet, a "
         "huge outdoor chessboard with giant chess pieces at the left, old chimneys and antennas, a vast grey city "
         "skyline fading to a bright horizon in the distance, dramatic monochrome clouds."),
}

CABECALHO = (
    "Create a WIDE panoramic 16-bit SNES pixel-art beat 'em up stage background in the classic style of Final "
    "Fight and Streets of Rage (Capcom / Sega, early 1990s). True 16-bit pixel art: bold 1-2 pixel dark outlines, "
    "flat blocks of colour, simple clean shapes, limited palette, large readable areas, NO realistic textures, NO "
    "painterly gradients, NO tiny clutter; looks like a hand-pixelled SNES game background, not an illustration or "
    "digital painting.\n\n"
    "Scene: {cena}\n\n"
    "Side-view orthogonal scrolling stage seen straight on from street level. The scenery spans the whole width; "
    "its horizon/ground line sits at about 72% of the image height and the bottom 28% is plain flat empty ground "
    "with no objects. No characters, no people, no animals, no HUD, no UI, no readable text, no watermark, no "
    "frame or border. Vary the buildings and props across the width so it reads as a long horizontal stage, with "
    "large clean walls and sky."
)


def prompts():
    os.makedirs(FONTES, exist_ok=True)
    for f, cena in CENAS.items():
        open(os.path.join(FONTES, f'fase{f:02d}-pan.txt'), 'w').write(CABECALHO.format(cena=cena))
    print('prompts das fases 06-24 gravados em', FONTES)


def gerar(fases=None):
    import gerar as G
    prompts()
    for f in (fases or sorted(CENAS)):
        saida = os.path.join(FONTES, f'fase{f:02d}-pan.jpg')
        if os.path.exists(saida) and os.path.getsize(saida) > 50000:
            print('ja existe', saida)
            continue
        print('gerando fase', f, '...')
        G.gera(open(os.path.join(FONTES, f'fase{f:02d}-pan.txt')).read(), [], saida,
               proporcao='4:1', tamanho='2K')


if __name__ == '__main__':
    if '--gerar' in sys.argv:
        fs = [int(a) for a in sys.argv[1:] if a.isdigit()] or None
        gerar(fs)
    else:
        prompts()
