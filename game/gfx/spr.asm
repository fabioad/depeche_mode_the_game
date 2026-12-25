.include "hdr.asm"

.accu 16
.index 16
.16bit

; void spr(s16 x, s16 y, u16 tile, u16 attr, u16 grande);
; escreve o sprite numero spr_n na copia da OAM e avanca spr_n.
; Em assembly porque roda dezenas de vezes por quadro.
.SECTION ".spr_text" SUPERFREE
spr:
	phx
	lda.l spr_n
	cmp #128                ; a OAM so tem 128
	bcs _spr_sai
	asl a
	asl a
	tax
	sep #$20
	lda 6,s                 ; x
	sta.l oamMemory,x
	lda 8,s                 ; y
	sta.l oamMemory+1,x
	lda 10,s                ; tile
	sta.l oamMemory+2,x
	lda 11,s                ; bit 8 do tile | atributos
	ora 12,s
	sta.l oamMemory+3,x
	lda 14,s                ; tamanho
	beq _spr_pequeno
	lda 7,s                 ; bit 8 do x
	and #$01
	ora #$02
	bra _spr_bits
_spr_pequeno:
	lda 7,s
	and #$01
_spr_bits:
	rep #$20
	and #$0003              ; os 2 bits deste sprite na 2a tabela
	sta.b tcc__r0
	lda.l spr_n
	and #$0003
	beq _spr_primeiro       ; o primeiro de cada 4 zera o byte
	ldx.b tcc__r0
	beq _spr_fim            ; nada a ligar: o caso mais comum
	asl a
	asl a
	ora.b tcc__r0
	tax
	lda.l _spr_giro,x
	sta.b tcc__r0
	lda.l spr_n
	lsr a
	lsr a
	tax
	sep #$20
	lda.b tcc__r0
	ora.l oamMemory+512,x
	sta.l oamMemory+512,x
	rep #$20
	bra _spr_fim
_spr_primeiro:
	lda.l spr_n
	lsr a
	lsr a
	tax
	sep #$20
	lda.b tcc__r0
	sta.l oamMemory+512,x
	rep #$20
_spr_fim:
	lda.l spr_n
	inc a
	sta.l spr_n
_spr_sai:
	plx
	rtl
_spr_giro:                      ; bits << (2 * posicao no grupo de 4)
	.db 0,1,2,3, 0,4,8,12, 0,16,32,48, 0,64,128,192
.ENDS

; void zera_ram(void) - zera $7E2000-$7E7FFF (as variaveis sem valor inicial do C).
; O crt0 do SDK deveria fazer isso, mas so zera a parte do primeiro modulo ligado:
; sem esta rotina elas comecam com o lixo que houver na memoria ao ligar.
; Chamar antes de tudo, com as interrupcoes ainda desligadas. Usa o canal 0 de DMA.
.SECTION ".zera_ram_text" SUPERFREE
zera_ram:
    php
    sep #$20
.accu 8
    lda #$00
    sta.l $002183
    sta.l $002181
    lda #$20
    sta.l $002182           ; destino: $7E2000
    lda #$08
    sta.l $004300           ; mesmo byte de origem, um registrador
    lda #$80
    sta.l $004301           ; para $2180 (porta da WRAM)
    lda #<zera_byte
    sta.l $004302
    lda #>zera_byte
    sta.l $004303
    lda #:zera_byte
    sta.l $004304
    lda #$00
    sta.l $004305
    lda #$60
    sta.l $004306           ; $6000 bytes
    lda #$01
    sta.l $00420B
    plp
    rtl
zera_byte:
    .db 0
.accu 16
.ENDS
