// gerado por recursos/gerar_fontes.py - nao editar
#ifndef TEXTO_DADOS_H
#define TEXTO_DADOS_H
#include <snes.h>

extern char fonte_texto;
#define FONTE_TEXTO 0
extern char fonte_fino;
#define FONTE_FINO 1
extern char fonte_rotulo;
#define FONTE_ROTULO 2
extern char fonte_titulo;
#define FONTE_TITULO 3
extern char fonte_logo;
#define FONTE_LOGO 4
extern char fonte_hud;
#define FONTE_HUD 5
extern char fonte_mini;
#define FONTE_MINI 6

#define NUM_FONTES 7
u8 *fonteDados[] = {(u8 *)&fonte_texto, (u8 *)&fonte_fino, (u8 *)&fonte_rotulo, (u8 *)&fonte_titulo, (u8 *)&fonte_logo, (u8 *)&fonte_hud, (u8 *)&fonte_mini};
u16 fonteExtra[] = {0, 0, 2, 0, 3, 0, 1};
u16 fonteTiles[] = {2, 2, 2, 3, 3, 2, 1};

#endif
