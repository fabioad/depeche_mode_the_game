.include "hdr.asm"

.accu 16
.index 16
.16bit

; void spr(s16 x, s16 y, u16 tile, u16 attr, u16 grande);
; escreve o sprite numero spr_n na copia da OAM e avanca spr_n.
; Em assembly porque roda dezenas de vezes por quadro.
.SECTION ".spr_text" SUPERFREE
spr:
	php
	rep #$30
	phx
	phy
	lda.l spr_n
	cmp #128                ; a OAM so tem 128
	bcc _spr_cabe
	brl _spr_sai
_spr_cabe:
	asl a
	asl a
	tax
	sep #$20
	lda 9,s                 ; x
	sta.l oamMemory,x
	lda 11,s                ; y
	sta.l oamMemory+1,x
	lda 13,s                ; tile
	sta.l oamMemory+2,x
	lda 14,s                ; bit 8 do tile | atributos
	ora 15,s
	sta.l oamMemory+3,x
	lda 10,s                ; bit 8 do x
	and #$01
	xba
	lda 17,s                ; tamanho
	beq _spr_pequeno
	xba
	ora #$02
	bra _spr_bits
_spr_pequeno:
	xba
_spr_bits:
	rep #$20
	and #$0003
	tay                     ; y = bits da 2a tabela
	lda.l spr_n
	and #$0003
	beq _spr_primeiro       ; o primeiro de cada 4 zera o byte
	tax
	tya
_spr_gira:
	asl a
	asl a
	dex
	bne _spr_gira
	tay
	lda.l spr_n
	lsr a
	lsr a
	tax
	sep #$20
	tya
	ora.l oamMemory+512,x
	sta.l oamMemory+512,x
	bra _spr_fim
_spr_primeiro:
	lda.l spr_n
	lsr a
	lsr a
	tax
	sep #$20
	tya
	sta.l oamMemory+512,x
_spr_fim:
	rep #$20
	lda.l spr_n
	inc a
	sta.l spr_n
_spr_sai:
	ply
	plx
	plp
	rtl
.ENDS
