.include "hdr.asm"

.accu 16
.index 16
.16bit

; u16 video_toca(void);  toca o video de abertura; devolve 1 se alguem apertou START.
; Os dados vem de tools/converte_video.py, que explica o formato. Usa o BG1 (tiles em 0,
; mapa em $4000 da VRAM), as paletas do fundo e, na RAM, $7F8000 a $7F9FFF.
; Chamar com a tela apagada; na volta a tela esta apagada e a VRAM precisa ser refeita.
; Roda com o NMI desligado: cada vblank inteiro e dos tiles. As duas precisam que os pedidos de
; som ja tenham sido entregues (som_entrega em main.c).
;
; void video_som_prepara(void);  troca o programa do chip de som pelo do video
; (tools/video_spc.asm) e envia o comeco do audio. Leva cerca de um segundo e meio e pode ser
; chamada com uma tela parada acesa. video_toca toca o audio e no fim deixa o chip no
; programa de fabrica (IPL): e preciso chamar spcBoot de novo antes de usar o snesmod.

.DEFINE VD_MAPA $7F8000         ; copia do mapa (1792 bytes)
.DEFINE VD_FILA $7F8800         ; fila de lugares livres na VRAM (1024 palavras)
.DEFINE VD_TAB  $7F9000         ; enderecos dos tiles deste vblank, encostados no fim (128)
.DEFINE VD_PTR  $7F9200         ; variaveis
.DEFINE vd_ini  $7F9200         ; proximo lugar a encher
.DEFINE vd_poe  $7F9202         ; proximo lugar a mostrar
.DEFINE vd_fim  $7F9204         ; onde devolver os lugares que vagam
.DEFINE vd_bri  $7F9206
.DEFINE vd_n    $7F9208
.DEFINE vd_map  $7F920A         ; 1 = o mapa mudou
.DEFINE vd_pad  $7F920C         ; controles no vblank anterior
.DEFINE vd_ret  $7F920E
.DEFINE va_banco $7F9212        ; audio: indice do banco atual (de 2 em 2)
.DEFINE va_resta $7F9214        ; envios que faltam
.DEFINE va_meta $7F9216         ; envios devidos ate este quadro
.DEFINE va_ult  $7F9218         ; ultimo valor posto na porta 0
.DEFINE va_y    $7F921A         ; posicao no banco
.DEFINE vd_ent  $7F9210         ; onde entrar na lista de envios

; a = proxima palavra da lista (ponteiro de 24 bits em tcc__r0); passa de banco sozinho
.MACRO LE
	lda [tcc__r0]
	inc.b tcc__r0
	inc.b tcc__r0
	bne +
	pha
	lda #$8000
	sta.b tcc__r0
	inc.b tcc__r0h
	pla
+
.ENDM

; envia 3 bytes do audio ao chip de som. a de 8 bits, y = posicao, tcc__r4 = banco
.MACRO SOM_ENVIA
	lda.l va_ult
-	cmp.w $2140             ; o envio anterior ja foi guardado?
	bne -
	and #1
	inc a
	sta.l va_ult
	xba
	lda [tcc__r4],y
	iny
	sta.w $2141
	lda [tcc__r4],y
	iny
	sta.w $2142
	lda [tcc__r4],y
	iny
	sta.w $2143
	xba
	sta.w $2140
	cpy #32766
	bne +
	jsr _va_vira
+
.ENDM

.SECTION ".video_text" SUPERFREE
; passa ao banco seguinte do audio
_va_vira:
	phx
	rep #$20
.accu 16
	lda.l va_banco
	inc a
	inc a
	sta.l va_banco
	tax
	lda.l VIDEO_SOM_BANCOS,x
	sta.b tcc__r4h
	sep #$20
.accu 8
	plx
	ldy #0
	rts

video_som_prepara:
	php
	phb
	sei
	sep #$20
	lda #$80
	pha
	plb
	stz.w $4200
	; manda o snesmod voltar ao programa de fabrica (mensagem 7)
	lda #7
	sta.w $2140
	lda.w $2141
	eor #$80
	ora #$01
	cmp.w $2141
	bne +
	eor #$02
+	sta.w $2141
	; programa de fabrica: espera $BBAA e recebe os 512 bytes em $0200
	ldx #$bbaa
-	cpx.w $2140
	bne -
	ldx #$0200
	stx.w $2142
	lda #1
	sta.w $2141
	lda #$cc
	sta.w $2140
-	cmp.w $2140
	bne -
	ldx #0
_va_prog:
	lda.l VIDEO_SPC,x
	sta.w $2141
	txa
	sta.w $2140
-	cmp.w $2140
	bne -
	inx
	cpx #512
	bne _va_prog
	stz.w $2141
	ldx #$0200
	stx.w $2142
	lda #$01                ; o ultimo foi $FF: +2
	sta.w $2140
-	cmp.w $2140
	bne -
	lda #2                  ; o programa do video responde com 2
	sta.w $2140
	sta.l va_ult
	; comeco do audio
	rep #$20
.accu 16
	lda #0
	sta.l va_banco
	sta.l va_meta
	lda #$8000
	sta.b tcc__r4
	lda.l VIDEO_SOM_BANCOS
	sta.b tcc__r4h
	lda.l VIDEO_SOM_TOTAL
	sec
	sbc.l VIDEO_SOM_ANTES
	sta.l va_resta
	lda.l VIDEO_SOM_ANTES
	tax
	ldy #0
	sep #$20
.accu 8
_va_antes:
	SOM_ENVIA
	dex
	bne _va_antes
	lda #$81
	sta.w $4200
	rep #$20
.accu 16
	tya
	sta.l va_y
	plb
	plp
	rtl

video_toca:
	php
	phb
	phd
	sei
	sep #$20
.accu 8
	lda #$80
	pha
	plb
	stz.w $4200               ; sem NMI nem leitura automatica enquanto arruma
	stz.w $420c
	sta.w $2100
	lda #$01
	sta.w $2105               ; modo 1
	stz.w $2106
	lda #$40
	sta.w $2107               ; mapa do BG1 em $4000, 32x32
	stz.w $210b
	stz.w $210d
	stz.w $210d
	lda #$ff
	sta.w $210e
	sta.w $210e
	lda #$01
	sta.w $212c
	stz.w $212d
	stz.w $2123
	stz.w $2130
	stz.w $2131
	lda #$80
	sta.w $2115
	; apaga o tile 0 e o mapa
	rep #$20
.accu 16
	stz.w $2116
	ldx #16
-	stz.w $2118
	dex
	bne -
	lda #$4000
	sta.w $2116
	ldx #1024
-	stz.w $2118
	dex
	bne -
	; paletas
	sep #$20
.accu 8
	stz.w $2121
	stz.w $4350
	lda #$22
	sta.w $4351
	lda #:VIDEO_PAL
	sta.w $4354
	ldx #VIDEO_PAL.w
	stx.w $4352
	ldx #256
	stx.w $4355
	lda #$20
	sta.w $420b
	; tiles: canal 5, a origem anda sozinha de um envio para o outro
	lda #$01
	sta.w $4350
	lda #$18
	sta.w $4351
	lda #:VIDEO_TILES
	sta.w $4354
	ldx #VIDEO_TILES.w
	stx.w $4352
	; mapa: canal 6
	lda #$01
	sta.w $4360
	lda #$18
	sta.w $4361
	lda #$7f
	sta.w $4364
	lda #$01
	sta.w $4200               ; so a leitura dos controles
	rep #$20
.accu 16
	; copia do mapa vazia; fila com os lugares 1 a 1023
	ldx #1790
	lda #0
-	sta.l VD_MAPA,x
	dex
	dex
	bpl -
	ldx #0
	lda #1
-	sta.l VD_FILA,x
	inx
	inx
	inc a
	cmp #1024
	bne -
	txa
	sta.l vd_fim
	lda #0
	sta.l vd_ini
	sta.l vd_poe
	sta.l vd_map
	sta.l vd_ret
	dec a
	sta.l vd_pad
	; o ponteiro do audio (o C pode ter usado os registradores)
	lda #$8000
	sta.b tcc__r4
	lda.l va_banco
	tax
	lda.l VIDEO_SOM_BANCOS,x
	sta.b tcc__r4h
	; comeca a tocar
	sep #$20
.accu 8
	lda.l va_ult
-	cmp.w $2140
	bne -
	lda #$80
	sta.w $2140
	sta.l va_ult
	rep #$20
.accu 16
	lda #VIDEO_LISTA.w
	sta.b tcc__r0
	lda #:VIDEO_LISTA
	sta.b tcc__r0h

_vd_vblank:
	LE
	cmp #$ffff
	bne +
	jmp _vd_fim
+	sta.b tcc__r1
	LE
	sta.l vd_bri
	; enderecos na VRAM dos tiles deste vblank
	lda #128
	sec
	sbc.b tcc__r1
	asl a
	tay                     ; os n enderecos vao para o fim da tabela
	asl a
	sta.b tcc__r2
	asl a
	adc.b tcc__r2             ; 12 bytes de codigo por tile
	adc #_vd_envia.w - 1
	sta.l vd_ent
	lda.l vd_ini
	tax
	lda.b tcc__r1
	beq _vd_tab
	phb
	pea $7f7f
	plb
	plb
-	lda.l VD_FILA,x
	asl a
	asl a
	asl a
	asl a
	sta.w VD_TAB & $ffff,y
	iny
	iny
	inx
	inx
	txa
	and #$07ff
	tax
	dec.b tcc__r1
	bne -
	plb
	txa
	sta.l vd_ini
_vd_tab:
	; trocas no mapa
	LE
	cmp #$ffff
	beq _vd_espera
	sta.b tcc__r1
	inc a
	sta.l vd_map
_vd_troca:
	LE
	tay                     ; posicao | paleta << 10
	and #$03ff
	asl a
	sta.b tcc__r2
	tax
	lda.l VD_MAPA,x
	and #$03ff
	beq +                   ; devolve o lugar do tile que sai
	pha
	lda.l vd_fim
	tax
	pla
	sta.l VD_FILA,x
	txa
	inc a
	inc a
	and #$07ff
	sta.l vd_fim
+	tya
	bmi _vd_preto
	and #$1c00
	sta.b tcc__r3
	lda.l vd_poe
	tax
	inc a
	inc a
	and #$07ff
	sta.l vd_poe
	lda.l VD_FILA,x
	ora.b tcc__r3
	bra +
_vd_preto:
	lda #0
+	ldx.b tcc__r2
	sta.l VD_MAPA,x
	dec.b tcc__r1
	bne _vd_troca

_vd_espera:
	; START apertado agora?
	lda.w $4218
	ora.w $421a
	and #$1000
	tax
	eor #$ffff
	ora.l vd_pad
	eor #$ffff              ; apertado e antes solto
	and #$1000
	beq +
	lda #1
	sta.l vd_ret
	jmp _vd_fim
+	txa
	sta.l vd_pad

	; audio: 100 envios por quadro (o chip gasta 300 bytes), enquanto sobrar tempo antes
	; do vblank; o que nao couber fica para o quadro seguinte
	lda.l va_meta
	clc
	adc #100
	cmp.l va_resta
	bcc +
	lda.l va_resta
+	sta.l va_meta
	tax
	lda.l va_y
	tay
	sep #$20
.accu 8
-	bit.w $4212               ; se passou do tempo, espera o vblank seguinte
	bmi -
	cpx #0
	beq _vd_calado
_vd_som:
	lda.w $2137               ; linha atual
	lda.w $213f
	lda.w $213d
	cmp #214
	bcs _vd_calado
	SOM_ENVIA
	dex
	bne _vd_som
_vd_calado:
	rep #$20
.accu 16
	tya
	sta.l va_y
	; x = devidos que nao foram; os enviados saem do que resta
	stx.b tcc__r2
	lda.l va_meta
	sec
	sbc.b tcc__r2
	eor #$ffff
	sec
	adc.l va_resta
	sta.l va_resta
	txa
	sta.l va_meta

	pea $4300
	pld
	ldy #32
	lda.l vd_bri
	sep #$20
.accu 8
-	bit.w $4212
	bpl -
	sta.w $2100
	rep #$20
.accu 16
	lda.l vd_ent
	pha
	rts                     ; pula os que nao serao usados
_vd_envia:
	; 32 = tamanho do tile e tambem o bit do canal 5 em $420b (e zero em $420c)
.REPT 128 INDEX vi
	lda.l VD_TAB + vi * 2
	sta.w $2116
	sty.b $55
	sty.w $420b
.ENDR
	lda.l vd_map
	beq +
	lda #$4000
	sta.w $2116
	lda #VD_MAPA & $ffff
	sta.b $62
	lda #1792
	sta.b $65
	ldy #$0040
	sty.w $420b
	lda #0
	sta.l vd_map
+	lda.b $52                 ; fim do banco da ROM: passa ao seguinte
	bne +
	lda #$8000
	sta.b $52
	sep #$20
	inc.b $54
	rep #$20
+	lda #0
	tcd
	jmp _vd_vblank

_vd_fim:
	sep #$20
.accu 8
	lda #$80
	sta.w $2100
	; cala o audio e devolve o chip ao programa de fabrica
	lda.l va_ult
-	cmp.w $2140
	bne -
	lda #$c0
	sta.w $2140
	lda.w $4210
	lda #$81
	sta.w $4200
	rep #$20
.accu 16
	lda.l vd_ret
	sta.b tcc__r0
	pld
	plb
	plp
	rtl
.ENDS
