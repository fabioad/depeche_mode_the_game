/* controles.h - os controles do soundtest, para usar em outros jogos */
#ifndef KIT_CONTROLES_H
#define KIT_CONTROLES_H
#include <snes.h>

/* o que cada botao fazia no soundtest */
#define CTL_CONFIRMA (KEY_A | KEY_START | KEY_X | KEY_Y) /* lista: tocar */
#define CTL_VOLTA (KEY_B | KEY_SELECT)                   /* tocando: voltar a lista */
#define CTL_PARA (KEY_B)                                 /* lista: parar a musica */
#define CTL_PAUSA (KEY_A | KEY_START)                    /* tocando: pausar / continuar */
#define CTL_PROXIMA (KEY_R | KEY_RIGHT | KEY_DOWN)       /* tocando: proxima */
#define CTL_ANTERIOR (KEY_L | KEY_LEFT | KEY_UP)         /* tocando: anterior */

/* ritmo da repeticao ao segurar o direcional (em quadros) */
#define CTL_ESPERA 18
#define CTL_REPETE 5

extern u16 ctlSegura; /* botoes apertados agora */
extern u16 ctlAperta; /* botoes que acabaram de ser apertados */
extern u16 ctlRepete; /* igual, mas o direcional repete se ficar seguro */
extern u16 ctlParado; /* ha quantos quadros ninguem mexe (60 = 1 segundo) */

/* chame uma vez por quadro, depois do WaitForVBlank */
void ctlLe(void);
/* lista da tela: cima/baixo andam 1 e dao a volta; esquerda/direita e L/R pulam.
   Devolve 1 se a escolha mudou */
u16 ctlMenu(u16 *escolha, u16 total, u16 pulo);

#endif
