;============================================================================
; barras.asm - monta o tilemap do visualizador (16 barras espelhadas no eixo)
;   entrada: barLev[16] (0..40)   saida: barMap[10][32]
;============================================================================
.include "hdr.asm"

.accu 16
.index 16
.16bit

.SECTION ".barras_texto" SUPERFREE

.MACRO UMA_BARRA ARGS num, col
    lda.w barLev + num * 2
    asl a
    asl a
    asl a
    asl a
    tax
    .REPEAT 5 INDEX k
    lda.l bar_tab + k * 2, x
    sta.w barMap + (4 - k) * 64 + col * 2
    ora.w #$8000                    ; espelho vertical abaixo do eixo
    sta.w barMap + (5 + k) * 64 + col * 2
    .ENDR
.ENDM

; void drawBars(void)
drawBars:
    php
    phb
    rep #$30
    phx
    pea $7e7e
    plb
    plb
    .REPEAT 8 INDEX i
    UMA_BARRA i, (1 + i)
    .ENDR
    .REPEAT 8 INDEX i
    UMA_BARRA (8 + i), (23 + i)
    .ENDR
    plx
    plb
    plp
    rtl

.ENDS
