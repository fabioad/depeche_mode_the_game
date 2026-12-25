/* texto.c - fontes do soundtest (ver texto.h) */
#include <snes.h>
#include "texto.h"
#include "texto_dados.h"

#define R8(a) (*(vuint8 *)(a))
#define R16(a) (*(vuint16 *)(a))
#define MAX_CAMPOS 24
#define PAL(c) ((4 + (c)) << 10)

/* usados pelo texto_blit.asm */
u8 *txSrc;
u16 txDst, txMul, txTiles, txSalto, txT, txL;
u16 txBuf[784]; /* ate 32x3 tiles */

u16 txMapa[96];
u16 txCol[MAX_CAMPOS], txLin[MAX_CAMPOS], txLarg[MAX_CAMPOS], txFonte[MAX_CAMPOS], txTile[MAX_CAMPOS];
u16 txNum, txLivre;

void txtColuna(void);

void txtCor(u16 cor, u16 r, u16 g, u16 b)
{
    u16 c[3];
    u16 k;
    c[2] = r | (g << 5) | (b << 10);
    k = (r >> 1) + (r >> 3);
    c[1] = k;
    k = (g >> 1) + (g >> 3);
    c[1] |= k << 5;
    k = (b >> 1) + (b >> 3);
    c[1] |= k << 10;
    c[0] = (r >> 2) | ((g >> 2) << 5) | ((b >> 2) << 10);
    dmaCopyCGram((u8 *)c, 17 + (cor << 2), 6);
}

void txtCores(void)
{
    txtCor(COR_BRANCO, 30, 30, 28);
    txtCor(COR_CINZA, 21, 21, 20);
    txtCor(COR_DESTAQUE, 29, 6, 7);
    txtCor(COR_APAGADO, 11, 11, 11);
}

void txtLimpa(void)
{
    u16 i;
    WaitForVBlank();
    R8(0x2100) = 0x80;
    R8(0x2115) = 0x80;
    R16(0x2116) = TXT_GFX;
    for (i = 0; i < 8; i++)
        R16(0x2118) = 0;
    R16(0x2116) = TXT_MAP;
    for (i = 0; i < 1024; i++)
        R16(0x2118) = 0x2000;
    txNum = 0;
    txLivre = 1;
}

void txtInicia(void)
{
    txtLimpa();
    bgSetGfxPtr(2, TXT_GFX);
    bgSetMapPtr(2, TXT_MAP, SC_32x32);
    R8(0x2111) = 0;
    R8(0x2111) = 0;
    R8(0x2112) = 0xFF;
    R8(0x2112) = 0x03;
    txtCores();
}

u16 txtCampo(u16 coluna, u16 linha, u16 largura, u16 fonte)
{
    u16 n = txNum;
    if (n >= MAX_CAMPOS)
        return MAX_CAMPOS - 1;
    txCol[n] = coluna;
    txLin[n] = linha;
    txLarg[n] = largura;
    txFonte[n] = fonte;
    txTile[n] = txLivre;
    txLivre += largura * fonteTiles[fonte];
    txNum++;
    return n;
}

/* proximo caractere (UTF-8 -> tabela da fonte) */
u8 *txP;
u16 txtLetra(void)
{
    u16 c;
    c = *txP++;
    if (c == 0xC3)
    {
        c = *txP++;
        c += 0x40;
    }
    else if (c == 0xC2)
        c = *txP++;
    return c & 0xFF;
}

u16 txtLargura(u16 fonte, char *texto)
{
    u16 *tab = (u16 *)fonteDados[fonte];
    u16 x = 0;
    u16 c;
    txP = (u8 *)texto;
    c = txtLetra();
    while (c)
    {
        x += tab[256 + c] & 0xFF;
        c = txtLetra();
    }
    if (x)
        x -= fonteExtra[fonte]; /* o espaco depois da ultima letra nao conta */
    return x;
}

void txtMapa(u16 campo, u16 cor)
{
    u16 i, t, n;
    n = txLarg[campo] * fonteTiles[txFonte[campo]];
    t = txTile[campo] | 0x2000 | PAL(cor);
    for (i = 0; i < n; i++)
        txMapa[i] = t + i;
}

/* so dentro do vblank */
void txtEnviaMapa(u16 campo)
{
    u16 k, n, v, b;
    u8 *p = (u8 *)txMapa;
    n = fonteTiles[txFonte[campo]];
    b = txLarg[campo] << 1;
    v = TXT_MAP + (txLin[campo] << 5) + txCol[campo];
    for (k = 0; k < n; k++)
    {
        dmaCopyVram(p, v, b);
        p += b;
        v += 32;
    }
}

void txtEscreve(u16 campo, u16 cor, u16 alinha, char *texto)
{
    u8 *base;
    u16 *tab;
    u16 x, c, w, n, k, px, alt, fonte, total, dst;

    fonte = txFonte[campo];
    base = fonteDados[fonte];
    tab = (u16 *)base;
    txTiles = fonteTiles[fonte];
    alt = txTiles << 4; /* bytes de uma coluna da letra */
    px = txLarg[campo] << 3;
    total = (txLarg[campo] * txTiles) << 4;
    txSalto = (txLarg[campo] << 4) - 16;

    n = (total >> 1) + 8;
    for (k = 0; k < n; k++)
        txBuf[k] = 0;

    x = 0;
    if (alinha)
    {
        w = txtLargura(fonte, texto);
        if (w < px)
        {
            x = px - w;
            if (alinha == CENTRO)
                x >>= 1;
        }
    }
    txP = (u8 *)texto;
    c = txtLetra();
    while (c)
    {
        w = tab[256 + c];
        n = w >> 8;
        w &= 0xFF;
        if (x + w > px + fonteExtra[fonte]) /* o espaco da ultima letra pode sobrar */
            break;
        txSrc = base + tab[c];
        txMul = x & 7;
        if (txMul)
            txMul = 256 >> txMul;
        dst = (x >> 3) << 4;
        for (k = 0; k < n; k++)
        {
            txDst = dst;
            txtColuna();
            txSrc += alt;
            dst += 16;
        }
        x += w;
        c = txtLetra();
    }

    txtMapa(campo, cor);
    WaitForVBlank();
    dmaCopyVram((u8 *)txBuf, TXT_GFX + (txTile[campo] << 3), total);
    txtEnviaMapa(campo);
}

void txtPinta(u16 campo, u16 cor)
{
    txtMapa(campo, cor);
    WaitForVBlank();
    txtEnviaMapa(campo);
}

void txtApaga(u16 campo)
{
    txtEscreve(campo, 0, 0, "");
}
