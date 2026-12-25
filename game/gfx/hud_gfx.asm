; hud tiles (coracoes) - gerado por tools/gen_hud.py
.include "hdr.asm"
.SECTION "GFX_HUD" SUPERFREE

hud_til:
.incbin "gfx/hud.pic"
hud_tilend:

hud_pal:
.incbin "gfx/hud.pal"
hud_palend:

.ENDS
