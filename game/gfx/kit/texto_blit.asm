;============================================================================
; texto_blit.asm - desenha uma coluna de 8 px de uma letra em qualquer pixel
;============================================================================
.include "hdr.asm"

.accu 16
.index 16
.16bit

.SECTION ".kit_texto_blit" SUPERFREE

; void txtColuna(void) - entradas: txSrc, txDst, txMul, txTiles, txSalto
txtColuna:
    php
    phb
    rep #$30
    phx
    phy
    pea $7e7e
    plb
    plb
    lda.w txSrc
    sta.b tcc__r9
    lda.w txSrc + 2
    sta.b tcc__r9h
    ldx.w txDst
    ldy.w #0
    lda.w txTiles
    sta.w txT
_tc_tile:
    lda.w #8
    sta.w txL
_tc_linha:
    lda.w txMul
    beq _tc_reto
    sep #$20
.accu 8
    lda [tcc__r9],y
    sta.l $004202
    lda.w txMul
    sta.l $004203           ; letra x 2^(8-desvio): byte alto = parte esquerda
    nop
    nop
    nop
    nop
    lda.l $004217
    ora.w txBuf,x
    sta.w txBuf,x
    lda.l $004216
    ora.w txBuf + 16,x
    sta.w txBuf + 16,x
    iny
    lda [tcc__r9],y
    sta.l $004202
    lda.w txMul
    sta.l $004203
    nop
    nop
    nop
    nop
    lda.l $004217
    ora.w txBuf + 1,x
    sta.w txBuf + 1,x
    lda.l $004216
    ora.w txBuf + 17,x
    sta.w txBuf + 17,x
    iny
    rep #$20
.accu 16
    bra _tc_prox
_tc_reto:
    lda [tcc__r9],y
    ora.w txBuf,x
    sta.w txBuf,x
    iny
    iny
_tc_prox:
    inx
    inx
    dec.w txL
    bne _tc_linha
    txa
    clc
    adc.w txSalto
    tax
    dec.w txT
    bne _tc_tile
    ply
    plx
    plb
    plp
    rtl

.ENDS
