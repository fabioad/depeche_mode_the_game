; efeitos sonoros (socos e gritos): banco gerado por tools/gera_sfx.py, no formato do snesmod
.include "hdr.asm"

.BANK 124
.ORG 0
.SECTION "SFX_BANCO0" FORCE
SFX_BANCO:
.incbin "audio/sfx0.bin"
.ENDS

.BANK 125
.ORG 0
.SECTION "SFX_BANCO1" FORCE
.incbin "audio/sfx1.bin"
.ENDS
