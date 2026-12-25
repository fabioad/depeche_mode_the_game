.include "hdr.asm"

.accu 16
.index 16
.16bit

; Contas do jogo chamadas dezenas de vezes por quadro. O compilador C gera umas 30
; instrucoes para cada uma; aqui sao 6 a 20. Devolvem o resultado em tcc__r0.
; Parametros a partir de 4,s (na ordem da declaracao em C).

; u16 dist(s16 a, s16 b);  |a - b|
.SECTION ".dist_text" SUPERFREE
dist:
	lda 4,s
	sec
	sbc 6,s
	bpl +
	eor #$ffff
	inc a
+	sta.b tcc__r0
	rtl
.ENDS

; s16 chao_em_xy(s16 x, s16 y);  piso em (x, y): na rua, em frente ao palco (y > 183), e 0
; s16 chao_em(s16 x);            altura do palco ou da escada na coluna x, em 1/8 de ponto
; Usa os limites da fase guardados por fase_limites(): pl_ini = pe da escada da esquerda,
; pl_larg = largura com as duas escadas (0 = nao tem palco).
.SECTION ".chao_text" SUPERFREE
chao_em_xy:
	lda 6,s
	cmp #184
	bcc chao_em
	lda #0
	sta.b tcc__r0
	rtl
chao_em:
	lda 4,s
	sec
	sbc.l pl_ini
	cmp.l pl_larg
	bcs _ch_dois
	sta.b tcc__r0
	lda.l pl_larg
	bra _ch_altura
_ch_dois:
	lda 4,s
	sec
	sbc.l pl_ini+2
	cmp.l pl_larg+2
	bcs _ch_rua
	sta.b tcc__r0
	lda.l pl_larg+2
_ch_altura:                     ; a = largura; r0 = distancia do pe da escada
	sec
	sbc.b tcc__r0           ; a = distancia do outro pe
	cmp.b tcc__r0
	bcc +
	lda.b tcc__r0           ; fica com a menor das duas
+	cmp #32
	bcc +
	lda #32
+	asl a
	asl a
	asl a
	sta.b tcc__r0
	rtl
_ch_rua:
	lda #0
	sta.b tcc__r0
	rtl
.ENDS

; u16 no_buraco(s16 x, s16 y);  1 se (x, y) esta em cima do buraco da fase
.SECTION ".buraco_text" SUPERFREE
no_buraco:
	lda 6,s
	cmp #162
	bcs _bu_nao
	lda 4,s
	sec
	sbc.l bu_ini
	cmp.l bu_larg
	bcs _bu_nao
	lda #1
	sta.b tcc__r0
	rtl
_bu_nao:
	lda #0
	sta.b tcc__r0
	rtl
.ENDS

; void ordena(void);  lutadores ativos, do mais perto da camera (maior y) para o mais longe:
; ord_n = quantos; ord_o[] = posicao de cada um dentro de lut (em bytes).
; Conhece a estrutura Fighter: 72 bytes, y em 2, active em 28.
.SECTION ".ordena_text" SUPERFREE
ordena:
	phx
	lda #0
	sta.l ord_n
	tax
_or_um:
	lda.l lut+28,x
	beq _or_prox
	lda.l lut+2,x
	sta.b tcc__r0
	stx.b tcc__r1
	lda.l ord_n
	asl a
	tax
_or_abre:
	cpx #0
	beq _or_poe
	lda.l ord_y-2,x
	cmp.b tcc__r0
	bcs _or_poe
	sta.l ord_y,x
	lda.l ord_o-2,x
	sta.l ord_o,x
	dex
	dex
	bra _or_abre
_or_poe:
	lda.b tcc__r0
	sta.l ord_y,x
	lda.b tcc__r1
	sta.l ord_o,x
	lda.l ord_n
	inc a
	sta.l ord_n
	ldx.b tcc__r1
_or_prox:
	txa
	clc
	adc #72
	tax
	cpx #360
	bcc _or_um
	plx
	rtl
.ENDS

; u16 tiros_move(void);  anda todos os tiros. Tiro = 26 bytes: x y z vz vy vel vdir resto tipo t reto fig ev
; ev: bit 0 = perto de um jogador, bit 1 = acabou. Devolve todos os ev somados (0 = nada a fazer em C).
.SECTION ".tiros_move_text" SUPERFREE
tiros_move:
	phx
	stz.b tcc__r0
	ldx #0
_tm_um:
	lda.l tiros+16,x        ; tipo
	bne +
	brl _tm_prox
+	lda.l tiros+18,x        ; t++
	inc a
	sta.l tiros+18,x
	and #3
	bne +
	lda.l tiros+2,x         ; y += vy, a cada 4 quadros
	clc
	adc.l tiros+8,x
	sta.l tiros+2,x
+	lda.l tiros+14,x        ; d = resto + vel
	clc
	adc.l tiros+10,x
	pha
	and #7
	sta.l tiros+14,x
	pla
	lsr a
	lsr a
	lsr a
	sta.b tcc__r1
	lda.l tiros+12,x        ; para a esquerda?
	beq _tm_dir
	lda.l tiros+0,x
	sec
	sbc.b tcc__r1
	bra _tm_x
_tm_dir:
	lda.l tiros+0,x
	clc
	adc.b tcc__r1
_tm_x:
	sta.l tiros+0,x
	lda.l tiros+20,x        ; os que nao vao em linha reta caem
	bne +
	lda.l tiros+6,x
	dec a
	sta.l tiros+6,x
	clc
	adc.l tiros+4,x
	sta.l tiros+4,x
+	stz.b tcc__r1           ; ev
	lda.l tiros+4,x         ; z <= 0: chegou ao chao
	beq _tm_fim
	bmi _tm_fim
	lda.l tiros+18,x
	cmp #201
	bcs _tm_fim
	lda.l tiros+0,x         ; |x - camx - 112| > 190: saiu
	sec
	sbc.l camx
	clc
	adc #78
	cmp #381
	bcc _tm_perto
_tm_fim:
	lda #2
	sta.b tcc__r1
_tm_perto:
	lda.l lut+28            ; jogador 1
	beq _tm_j2
	lda.l tiros+0,x
	sec
	sbc.l lut
	clc
	adc #22
	cmp #45
	bcs _tm_j2
	lda.l tiros+2,x
	sec
	sbc.l lut+2
	clc
	adc #10
	cmp #21
	bcc _tm_sim
_tm_j2:
	lda.l lut+72+28         ; jogador 2
	beq _tm_poe
	lda.l tiros+0,x
	sec
	sbc.l lut+72
	clc
	adc #22
	cmp #45
	bcs _tm_poe
	lda.l tiros+2,x
	sec
	sbc.l lut+72+2
	clc
	adc #10
	cmp #21
	bcs _tm_poe
_tm_sim:
	inc.b tcc__r1
_tm_poe:
	lda.b tcc__r1
	sta.l tiros+24,x
	ora.b tcc__r0
	sta.b tcc__r0
_tm_prox:
	txa
	clc
	adc #26
	tax
	cpx #156                ; MAXTIRO = 6
	bcs +
	brl _tm_um
+	plx
	rtl
.ENDS

; s16 piso(Fighter *f);  chao_em_xy(f->x, f->y) e, na fase 05, o fardo da esteira (228 = MP_ALT de
; main.c) para quem ja esta na altura dele. Fighter: x em 0, y em 2, z em 4, n em 32.
.SECTION ".piso_text" SUPERFREE
piso:
	phx
	lda 6,s
	tax
	lda.l $7e0002,x
	cmp #184
	bcs _pi_rua
	lda.l $7e0000,x
	pha
	jsl chao_em
	pla
	lda.b tcc__r0
	bne _pi_fim
	lda.l mp_on
	beq _pi_fim             ; r0 ja e 0
	lda.l $7e0000,x         ; |x - mp_x| < 30
	sec
	sbc.l mp_x
	clc
	adc #29
	cmp #59
	bcs _pi_rua
	lda.l $7e0004,x         ; altura no mundo
	sta.b tcc__r1
	lda.l $7e0020,x
	asl a
	tax
	lda.l chao_f,x
	clc
	adc.b tcc__r1
	bmi _pi_rua
	cmp #188
	bcc _pi_rua
	lda #228
	sta.b tcc__r0
	plx
	rtl
_pi_rua:
	stz.b tcc__r0
_pi_fim:
	plx
	rtl
.ENDS

; u16 esteira_leva(s16 dx);  o fardo andou dx: leva quem esta em cima e afasta quem esta na frente.
; Devolve o bit k ligado se lut[k] ficou sem fardo debaixo, e o bit 15 se ha alguem em cima.
.SECTION ".esteira_text" SUPERFREE
esteira_leva:
	phx
	phy
	stz.b tcc__r0
	lda #1
	sta.b tcc__r2
	ldy #0
	ldx #0
_el_um:
	lda.l lut+28,x          ; active
	beq _el_prox
	lda.l lut+4,x           ; z
	bne _el_prox
	lda.l lut+14,x          ; state
	cmp #19                 ; FS_MAO
	beq _el_prox
	stx.b tcc__r3
	tyx
	lda.l chao_f,x
	ldx.b tcc__r3
	sta.b tcc__r1
	lda.l lut+0,x
	sec
	sbc.l mp_x
	clc
	adc #32
	cmp #64
	lda.b tcc__r1
	bcs _el_fora
	cmp #0
	beq _el_frente
	cmp #228
	bne _el_prox
	lda.l lut+0,x
	clc
	adc 8,s
	sta.l lut+0,x
	lda #$8000
	bra _el_marca
_el_frente:
	lda.l lut+2,x
	cmp #184
	bcs _el_prox
	inc a
	inc a
	sta.l lut+2,x
	bra _el_prox
_el_fora:
	cmp #228
	bne _el_prox
	lda.b tcc__r2
_el_marca:
	ora.b tcc__r0
	sta.b tcc__r0
_el_prox:
	asl.b tcc__r2
	iny
	iny
	txa
	clc
	adc #72
	tax
	cpx #360
	bcc _el_um
	ply
	plx
	rtl
.ENDS
