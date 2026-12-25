/* texto.h - fontes do soundtest para qualquer jogo PVSnesLib (Mode 1, texto no BG3) */
#ifndef KIT_TEXTO_H
#define KIT_TEXTO_H
#include <snes.h>

/* onde o texto mora na VRAM (em words) - ajuste ao seu jogo */
#define TXT_GFX 0x5000 /* tiles: multiplo de 0x1000 */
#define TXT_MAP 0x7000 /* mapa 32x32: multiplo de 0x400 */

/* fontes */
#define FONTE_TEXTO 0  /* menus e dialogos (16 px de altura) */
#define FONTE_FINO 1   /* ajuda e legendas (16 px) */
#define FONTE_ROTULO 2 /* rotulos pequenos e espacados (16 px) */
#define FONTE_TITULO 3 /* titulos grandes (24 px) */
#define FONTE_LOGO 4   /* fino e espacado, como o DEPECHE MODE (24 px) */
#define FONTE_HUD 5    /* placar: menor, com contorno (gera por gerar_fontes.py) */
#define FONTE_MINI 6   /* avisos: a menor (8 px), sem os botoes */

/* cores: usam as cores 16 a 31 da paleta (paletas 4 a 7 do BG3) */
#define COR_BRANCO 0
#define COR_CINZA 1
#define COR_DESTAQUE 2
#define COR_APAGADO 3

#define ESQUERDA 0
#define CENTRO 1
#define DIREITA 2

/* desenhos dos botoes, para usar dentro do texto:  BT_A " Pular" */
#define BT_A "\001"
#define BT_B "\002"
#define BT_X "\003"
#define BT_Y "\004"
#define BT_L "\005"
#define BT_R "\006"
#define BT_START "\007"
#define BT_SELECT "\010"
#define BT_CIMABAIXO "\011"
#define BT_LADOS "\013"

/* prepara o BG3; a tela fica apagada ate voce chamar setScreenOn() */
void txtInicia(void);
/* reserva um espaco na tela (em tiles de 8 px) e devolve o numero dele */
u16 txtCampo(u16 coluna, u16 linha, u16 largura, u16 fonte);
/* escreve (ou troca) o texto do espaco; aceita acentos. Gasta 1 quadro */
void txtEscreve(u16 campo, u16 cor, u16 alinha, char *texto);
/* troca so a cor, sem redesenhar. Gasta 1 quadro */
void txtPinta(u16 campo, u16 cor);
void txtApaga(u16 campo);
/* esquece todos os espacos (troca de tela) */
void txtLimpa(void);
/* muda uma cor: r, g, b de 0 a 31 */
/* volta as 4 cores padrao (se o jogo tiver mexido na paleta) */
void txtCores(void);
void txtCor(u16 cor, u16 r, u16 g, u16 b);
/* largura do texto em pixels */
u16 txtLargura(u16 fonte, char *texto);

#endif
