// gerado por recursos/gerar.py - nao editar
#ifndef DATA_H
#define DATA_H
#include <snes.h>

#define T3_CLOCK 1
#define T3_PROG 23
#define T3_MINI 32
#define T3_ST_PLAY 50
#define T3_ST_PAUSE 70
#define T3_ST_LOAD 90
#define T3_INVITE 246
#define T3_TITLE 556
#define T3_ALBUM 646
#define T3_NUM 706
#define SZ_TITLE 1440
#define SZ_ALBUM 960
#define SZ_NUM 576
#define SZ_SONG 2976
#define SONGS_BANK 8
#define BAR_MAX 40
#define PAL_WORDS 27
#define NUM_TRACKS 24

extern char bg3_tiles;
extern char map3_list;
extern char map3_show;
extern char map3_open;
extern char song_0;
extern char song_1;
extern char song_2;
extern char map1_list;
extern char map1_show;
extern char bar_tab;
extern char bg1_tiles;
extern char pal_base;
extern char pal_song;
extern char list_fade;
extern char viz_00;
extern char ord_00;
extern char viz_01;
extern char ord_01;
extern char viz_02;
extern char ord_02;
extern char viz_03;
extern char ord_03;
extern char viz_04;
extern char ord_04;
extern char viz_05;
extern char ord_05;
extern char viz_06;
extern char ord_06;
extern char viz_07;
extern char ord_07;
extern char viz_08;
extern char ord_08;
extern char viz_09;
extern char ord_09;
extern char viz_10;
extern char ord_10;
extern char viz_11;
extern char ord_11;
extern char viz_12;
extern char ord_12;
extern char viz_13;
extern char ord_13;
extern char viz_14;
extern char ord_14;
extern char viz_15;
extern char ord_15;
extern char viz_16;
extern char ord_16;
extern char viz_17;
extern char ord_17;
extern char viz_18;
extern char ord_18;
extern char viz_19;
extern char ord_19;
extern char viz_20;
extern char ord_20;
extern char viz_21;
extern char ord_21;
extern char viz_22;
extern char ord_22;
extern char viz_23;
extern char ord_23;
#define LEN_BG3_TILES 11872
#define LEN_MAP3_LIST 2048
#define LEN_MAP3_SHOW 2048
#define LEN_MAP3_OPEN 2048
#define LEN_SONG_0 23808
#define LEN_SONG_1 23808
#define LEN_SONG_2 23808
#define LEN_MAP1_LIST 4096
#define LEN_MAP1_SHOW 2048
#define LEN_BAR_TAB 656
#define LEN_BG1_TILES 24224
#define LEN_PAL_BASE 256
#define LEN_PAL_SONG 1296
#define LEN_LIST_FADE 96

const u8 *vizData[] = {(u8*)&viz_00, (u8*)&viz_01, (u8*)&viz_02, (u8*)&viz_03, (u8*)&viz_04, (u8*)&viz_05, (u8*)&viz_06, (u8*)&viz_07, (u8*)&viz_08, (u8*)&viz_09, (u8*)&viz_10, (u8*)&viz_11, (u8*)&viz_12, (u8*)&viz_13, (u8*)&viz_14, (u8*)&viz_15, (u8*)&viz_16, (u8*)&viz_17, (u8*)&viz_18, (u8*)&viz_19, (u8*)&viz_20, (u8*)&viz_21, (u8*)&viz_22, (u8*)&viz_23};
const u8 *ordData[] = {(u8*)&ord_00, (u8*)&ord_01, (u8*)&ord_02, (u8*)&ord_03, (u8*)&ord_04, (u8*)&ord_05, (u8*)&ord_06, (u8*)&ord_07, (u8*)&ord_08, (u8*)&ord_09, (u8*)&ord_10, (u8*)&ord_11, (u8*)&ord_12, (u8*)&ord_13, (u8*)&ord_14, (u8*)&ord_15, (u8*)&ord_16, (u8*)&ord_17, (u8*)&ord_18, (u8*)&ord_19, (u8*)&ord_20, (u8*)&ord_21, (u8*)&ord_22, (u8*)&ord_23};
const u16 songOrders[] = {33, 49, 25, 29, 27, 25, 40, 58, 22, 33, 41, 44, 31, 26, 31, 41, 27, 25, 35, 26, 19, 24, 30, 29};
const u16 songRow88[] = {1765, 1996, 2123, 1927, 2100, 2435, 1500, 1217, 1927, 2100, 1823, 1139, 1996, 2065, 2458, 2331, 2377, 2954, 1812, 2158, 2804, 2481, 2354, 1996};
const u16 songSecs[] = {224, 404, 219, 229, 230, 248, 248, 291, 174, 282, 309, 206, 256, 218, 315, 391, 262, 291, 261, 231, 213, 241, 292, 237};
const u16 songProg[] = {1206, 758, 1484, 1287, 1399, 1502, 928, 641, 1697, 1140, 904, 845, 1195, 1453, 1197, 914, 1388, 1557, 1064, 1434, 2014, 1580, 1237, 1292};
const u16 songEnd[] = {1956, 3110, 1589, 1832, 1686, 1570, 2541, 3679, 1390, 2068, 2607, 2789, 1974, 1623, 1971, 2580, 1699, 1515, 2217, 1645, 1171, 1493, 1907, 1825};

#endif
