/* gerado por tools/gera_sfx.py: nao editar */
#ifndef SFX_H
#define SFX_H

#define SX_MENU     0
#define SX_AR       1
#define SX_PULA     2
#define SX_SOCO1    3
#define SX_SOCO2    4
#define SX_INIMIGO  5
#define SX_QUEDA    6
#define SX_PEGA     7
#define SX_AUTOG    8
#define SX_FORTE    9
#define SX_ESPECIAL 10
#define SX_TIPOS    11
#define SX_NADA     255
#define SX_PALMA    43      /* numero da fonte: spcLoadEffect */
#define SX_NOTA     44      /* numero da fonte: spcLoadEffect */
#define SX_VOZ_VOL  232

/* conjunto usado por cada musica */
const u8 sx_nivel[24] = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0 };
/* fontes de cada conjunto, na ordem de carregar; as cinco vozes no fim */
const u8 sx_fonte[62] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5, 6, 8, 16, 11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42 };
/* por conjunto: comeco em sx_fonte, quantos golpes, primeira voz e duracao dela (quadros) */
const u8 sx_base[5] = { 0, 16, 30, 43, 55 };
const u8 sx_qtd[5] = { 11, 9, 8, 7, 2 };
const u8 sx_voz[5] = { 11, 25, 38, 50, 57 };
const u8 sx_vdur[5] = { 44, 44, 37, 25, 13 };
/* por conjunto e tipo: posicao carregada, tom (1 = 4 kHz) e duracao (quadros) */
const u8 sx_mapa[55] = { 5, 6, 7, 0, 1, 2, 3, 8, 9, 4, 10, 5, 6, 6, 0, 1, 2, 3, 7, 7, 4, 8, 5, 6, 6, 0, 1, 2, 3, 7, 7, 4, 6, 4, 5, 5, 0, 1, 1, 2, 6, 6, 3, 5, 1, 0, 0, 0, 0, 0, 255, 1, 1, 0, 0 };
const u8 sx_tom[55] = { 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 1, 2, 3, 2, 2, 2, 2, 3, 2, 2, 2, 1, 2, 3, 2, 1, 2, 2, 3, 2, 2, 2, 1, 2, 3, 2, 1, 2, 4, 5, 2, 2, 2, 0, 3, 4, 2, 1 };
const u8 sx_dur[55] = { 4, 8, 10, 13, 14, 11, 21, 16, 22, 21, 25, 4, 8, 6, 13, 14, 11, 21, 16, 11, 21, 23, 4, 7, 5, 13, 14, 11, 21, 11, 8, 21, 13, 2, 5, 3, 8, 9, 9, 16, 8, 5, 11, 9, 4, 3, 3, 6, 6, 6, 0, 3, 2, 6, 11 };
/* por tipo: volume (4 bits altos) e centro */
const u8 sx_vol[11] = { 120, 104, 120, 216, 152, 200, 200, 168, 184, 248, 216 };

#endif
