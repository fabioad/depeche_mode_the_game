#!/usr/bin/env python3
"""para_jogo.py - adapta o soundtest avulso para rodar dentro do jogo.

Gera:
  game/gfx/soundtest.c        (main() -> soundtest_abre(), sai com B/SELECT)
  game/gfx/soundtest_data.h   (copia de data.h)
  game/gfx/soundtest_data.asm (data.asm com .incbin em gfx/soundtest/)
  game/gfx/soundtest/barras.asm
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ST = ROOT / 'soundtest'
GFX = ROOT / 'game' / 'gfx'

src = (ST / 'main.c').read_text()
src = src.replace('#include "data.h"', '#include "soundtest_data.h"')
src = src.replace('void listFrame(void)', 'void listFrame(void)', 1)

# sai do soundtest pelo B na lista (como o jogo espera)
src = src.replace('''    if (hit & KEY_B)
    {
        if (music != MU_STOP)
            stopSong();
        return;
    }''', '''    if (hit & KEY_B)
    {
        if (music != MU_STOP)
            stopSong();
        sair = 1;
        return;
    }''', 1)

src = src.replace('u16 scene, music;', 'u16 scene, music;\nstatic u16 sair;   /* volta ao titulo */', 1)
# o jogo ja inicializou console/SPC: repetir aqui resetava a ROM
src = src.replace('''    consoleInit();
    spcBoot();
    spcSetBank((u8 *)&SOUNDBANK__0);
    spcAllocateSoundRegion(0);

    R8(0x2100) = 0x80;''', '''    /* console e SPC ja inicializados pelo jogo */
    R8(0x2100) = 0x80;''', 1)

src = src.replace('int main(void)\n{\n    u16 i;', 'void soundtest_abre(void)\n{\n    u16 i;', 1)
src = re.sub(r'\n    while \(1\)\n', '\n    while (!sair)\n', src, count=1)
src = src.replace('''            showFrame();
    }
    return 0;
}''', '''            showFrame();
    }
    spcStop();
}''', 1)

(GFX / 'soundtest.c').write_text(src)

# dados
(GFX / 'soundtest_data.h').write_text((ST / 'data.h').read_text())
asm = (ST / 'data.asm').read_text()
asm = re.sub(r'\.incbin\s+"gfx/([^"]+)"', r'.incbin "gfx/soundtest/\1"', asm)
(GFX / 'soundtest_data.asm').write_text(asm)
(GFX / 'soundtest').mkdir(exist_ok=True)
for f in (ST / 'gfx').glob('*.bin'):
    (GFX / 'soundtest' / f.name).write_bytes(f.read_bytes())
(GFX / 'soundtest_barras.asm').write_text((ST / 'barras.asm').read_text())
print('soundtest integrado:', len(src.splitlines()), 'linhas')
