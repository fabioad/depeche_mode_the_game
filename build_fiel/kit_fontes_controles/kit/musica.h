/* musica.h - tocar, pausar e trocar de musica como no soundtest */
#ifndef KIT_MUSICA_H
#define KIT_MUSICA_H
#include <snes.h>

#define MUS_PARADA 0
#define MUS_ESPERA 1  /* vai carregar */
#define MUS_COMECA 2  /* carregou, o som vai sair */
#define MUS_TOCANDO 3
#define MUS_PAUSADA 4

#define MUS_VOLUME 200
#define MUS_TROCA 24 /* quadros de fade antes de carregar a proxima */

extern u16 musEstado;
extern u16 musAtual;
extern u16 musAcabou; /* vira 1 quando a musica recomeca do inicio */

/* banco = &SOUNDBANK__0. Chame ANTES de setMode */
void musInicia(u8 *banco);
/* troca com fade. Carregar trava o jogo por ~1 segundo: faca em transicoes */
void musToca(u16 modulo, u16 espera);
void musPausa(void); /* pausa / continua */
void musPara(void);
/* chame uma vez por quadro */
void musQuadro(void);

#endif
