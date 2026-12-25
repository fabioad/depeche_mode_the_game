.include "hdr.asm"

.accu 16
.index 16
.16bit

; void enviaQuadro(u8 *origem, u16 vram);
; copia um quadro de lutador (64x32 px = 4 faixas de 8 tiles) para a VRAM.
; So dentro do vblank ou com a tela apagada. Usa o canal 0 de DMA.
.SECTION ".quadro_text" SUPERFREE
enviaQuadro:
	php
	sep #$20
	lda #$80
	sta.l $2115
	lda 7,s
	sta.l $4304
	lda #$01
	sta.l $4300
	lda #$18
	sta.l $4301
.REDEFINE faixa 0
.REPT 4
	rep #$20
	lda 9,s
	clc
	adc #(faixa * 256)
	sta.l $2116
	lda 5,s
	clc
	adc #(faixa * 512)
	sta.l $4302
	lda #256
	sta.l $4305
	sep #$20
	lda #$01
	sta.l $420b
.REDEFINE faixa faixa + 1
.ENDR
	plp
	rtl
.ENDS
