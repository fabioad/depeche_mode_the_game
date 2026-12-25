; video_spc.asm - programa do chip de som para o video de abertura (SPC700).
; Montado por tools/converte_video.py em game/gfx/video_spc.bin.
;
; Toca uma amostra continua (BRR, mono, 32 kHz) guardada em anel de $0400 a FIM; o
; SNES reabastece o anel enquanto a voz 0 toca. Conversa pelas portas:
;   porta 0 = valor diferente do anterior avisa que ha algo novo; o programa repete o valor
;   1 ou 2 = tres bytes nas portas 1 a 3;  $80 = comeca a tocar;  $C0 = cala e volta ao IPL
.MEMORYMAP
	DEFAULTSLOT 0
	SLOTSIZE $200
	SLOT 0 $0200
.ENDME
.ROMBANKMAP
	BANKSTOTAL 1
	BANKSIZE $200
	BANKS 1
.ENDRO
.EMPTYFILL $00
.DEFINE FIM $0400 + 6800 * 9        ; o mesmo ANEL do conversor

.BANK 0 SLOT 0
.ORG 0
.SECTION "PROGRAMA" FORCE
	clrp
	mov x, #$ef
	mov sp, x
	mov $f1, #$00
	mov x, #0
_dsp:
	mov a, !_tabela+x
	cmp a, #$ff
	beq _pronto
	mov $f2, a
	inc x
	mov a, !_tabela+x
	mov $f3, a
	inc x
	bra _dsp
_pronto:
	mov $00, #$00
	mov $01, #$04
	mov y, #0
_espera2:                           ; o SNES poe 2 na porta 0 quando o programa entra
	cmp $f4, #2
	bne _espera2
	mov $02, #2
	mov $f4, #2
_laco:
	mov a, $f4
	cmp a, $02
	beq _laco
	cmp a, $f4                  ; a porta pode ser lida no meio da troca: confirma
	bne _laco
	mov $02, a
	mov x, a
	bmi _comando
	mov a, $f5
	mov [$00]+y, a
	inc y
	bne +
	inc $01
+	mov a, $f6
	mov [$00]+y, a
	inc y
	bne +
	inc $01
+	mov a, $f7
	mov [$00]+y, a
	mov $f4, x
	inc y
	bne +
	inc $01
+	cmp y, #<FIM
	bne _laco
	cmp $01, #>FIM
	bne _laco
	mov y, #0
	mov $01, #$04
	bra _laco
_comando:
	cmp x, #$80
	bne _sai
	mov $f2, #$4c
	mov $f3, #$01
	mov $f4, x
	bra _laco
_sai:
	mov $f2, #$6c
	mov $f3, #$e0
	mov $f1, #$80
	jmp !$ffc0
_tabela:                            ; registradores do DSP
	.db $6c,$20, $4c,$00, $5c,$ff, $0c,127, $1c,127, $2c,0, $3c,0, $2d,0, $3d,0, $4d,0
	.db $5d,$03, $00,127, $01,127, $02,$00, $03,$10, $04,0, $05,0, $07,$7f, $5c,$00, $ff
.ENDS

.ORG $100
.SECTION "DIRETORIO" FORCE
	.dw $0400, $0400
.ENDS
