/*----------------------------------------------------------------------------
 Depeche Mode — The Game
 M4/M5 — tela-titulo + Sound Test + motor beat'em up (trilha B PVSnesLib).
 Ver docs/m3_decisao_arquitetura.md e docs/m4_m5_relatorio.md.
----------------------------------------------------------------------------*/
#include <snes.h>
#include "audio/soundbank.h"
#include "audio/sfx.h"
void som(u16 n);
void som_agora(u16 n, u16 quadros);
void som_golpes(u16 musica);
#include "gfx/kit/texto.h"

/* tela do soundtest (gfx/soundtest): volta quando apertarem B na lista */
void soundtest_abre(void);
void video_som_prepara(void);   /* gfx/video.asm */
u16 video_toca(void);
void zera_ram(void);

#define NUM_TRACKS 24

const u16 tracks[NUM_TRACKS] = {
    MOD_01_JUST_CANT_GET_ENOUGH, MOD_02_LEAVE_IN_SILENCE,
    MOD_03_EVERYTHING_COUNTS, MOD_04_PEOPLE_ARE_PEOPLE,
    MOD_05_BLASPHEMOUS_RUMOURS, MOD_06_STRIPPED,
    MOD_07_BLACK_CELEBRATION, MOD_08_QUESTION_OF_LUST,
    MOD_09_STRANGELOVE, MOD_10_NEVER_LET_ME_DOWN,
    MOD_11_BEHIND_THE_WHEEL, MOD_12_PERSONAL_JESUS,
    MOD_13_ENJOY_THE_SILENCE, MOD_14_HALO,
    MOD_15_WALKING_IN_MY_SHOES, MOD_16_IN_YOUR_ROOM,
    MOD_17_ITS_NO_GOOD, MOD_18_HOME,
    MOD_19_DREAM_ON, MOD_20_PRECIOUS,
    MOD_21_WRONG, MOD_22_SOOTHE_MY_SOUL,
    MOD_23_COVER_ME, MOD_24_GHOSTS_AGAIN
};

extern u16 snes_vblank_count;
extern char SOUNDBANK__0;
extern char SFX_BANCO;
extern unsigned char bg1_til, bg1_tilend, bg1_pal, bg1_map, bg1_far;
extern unsigned char bg2_til, bg2_tilend, bg2_pal, bg2_map, bg2_far;
extern unsigned char bg3_til, bg3_tilend, bg3_pal, bg3_map, bg3_far;
extern unsigned char bg4_til, bg4_tilend, bg4_pal, bg4_map, bg4_far;
extern unsigned char bg5_til, bg5_tilend, bg5_pal, bg5_map, bg5_far;
extern unsigned char bg6_til, bg6_tilend, bg6_pal, bg6_map, bg6_far;
extern unsigned char bg7_til, bg7_tilend, bg7_pal, bg7_map, bg7_far;
extern unsigned char bg8_til, bg8_tilend, bg8_pal, bg8_map, bg8_far;
extern unsigned char bg9_til, bg9_tilend, bg9_pal, bg9_map, bg9_far;
extern unsigned char bg10_til, bg10_tilend, bg10_pal, bg10_map, bg10_far;
extern unsigned char bg11_til, bg11_tilend, bg11_pal, bg11_map, bg11_far;
extern unsigned char bg12_til, bg12_tilend, bg12_pal, bg12_map, bg12_far;
extern unsigned char bg13_til, bg13_tilend, bg13_pal, bg13_map, bg13_far;
extern unsigned char bg14_til, bg14_tilend, bg14_pal, bg14_map, bg14_far;
extern unsigned char bg15_til, bg15_tilend, bg15_pal, bg15_map, bg15_far;
extern unsigned char bg16_til, bg16_tilend, bg16_pal, bg16_map, bg16_far;
extern unsigned char bg17_til, bg17_tilend, bg17_pal, bg17_map, bg17_far;
extern unsigned char bg18_til, bg18_tilend, bg18_pal, bg18_map, bg18_far;
extern unsigned char bg19_til, bg19_tilend, bg19_pal, bg19_map, bg19_far;
extern unsigned char bg20_til, bg20_tilend, bg20_pal, bg20_map, bg20_far;
extern unsigned char bg21_til, bg21_tilend, bg21_pal, bg21_map, bg21_far;
extern unsigned char bg22_til, bg22_tilend, bg22_pal, bg22_map, bg22_far;
extern unsigned char bg23_til, bg23_tilend, bg23_pal, bg23_map, bg23_far;
extern unsigned char bg24_til, bg24_tilend, bg24_pal, bg24_map, bg24_far;
/* lutadores e flor: gerados por art/lutadores.py */
extern unsigned char luta_dave, luta_martin, luta_fletch, luta_alan, luta_vince, luta_aceno;
extern unsigned char luta_fan, luta_security, luta_paparazzo, luta_pirata, luta_pintor, luta_reporter;
extern unsigned char luta_executivo, luta_gangue, luta_marinheiro, luta_grafico;
extern unsigned char luta_palmas, luta_eras, luta_grabb, luta_mestre, luta_rixa, luta_manchete, mao_til, extra_til, extra_pal;
extern unsigned char pal_pirata, pal_pintor, pal_reporter, pal_executivo, pal_gangue, pal_gangue2;
extern unsigned char pal_marinheiro, pal_grafico, pal_grabb, pal_mestre, pal_mestre2, pal_manchete, pal_mao;
extern unsigned char luta_jog_pal, luta_ini_pal, luta_som_pal, flor_til, flor_pal, placar_til, itens_til;
extern unsigned char hud_til, hud_tilend;
/* chefes proprios (chefes.h) */
extern unsigned char luta_projecionista, luta_contador, luta_megafone, luta_promotor, luta_xerife, luta_forte, luta_encapuzado, luta_inquisidor, luta_lounge, luta_colecionador, luta_critico;
extern unsigned char pal_projecionista, pal_contador, pal_megafone, pal_promotor, pal_xerife, pal_forte, pal_encapuzado, pal_inquisidor, pal_lounge, pal_colecionador, pal_critico, pal_helicoptero, pal_avalanche, pal_telao, pal_sedan, pal_onibus, pal_guincho, pal_desgovernado;
extern unsigned char maq_helicoptero, maq_avalanche, maq_telao, maq_sedan, maq_onibus, maq_guincho, maq_desgovernado, chefes_fx, pal_palido, pal_legado;
extern unsigned char mec_tinta, mec_grafica;      /* mecanicas.h */
extern unsigned char extra2_til;   /* MECANICAS-X2 */
extern unsigned char hud_pal, hud_palend;

enum { MENU_START, MENU_CONTINUE, MENU_SOUNDTEST, MENU_LANGUAGE, MENU_ITENS };
#define MENU_FASE 9   /* escolha de fase, acima de START; so depois do codigo */

/* idioma dos textos; o padrao e ingles */
#define IDIOMA_EN 0
#define IDIOMA_PT 1
u16 idioma = IDIOMA_EN;
#define ESPERA_TITULO 20   /* segundos parado no titulo ate comecar a demonstracao (demo.h) */
#define TX(en, pt) (idioma == IDIOMA_PT ? (pt) : (en))
enum { ST_INTRO, ST_TITLE, ST_GAME, ST_CLEAR, ST_FORMATION, ST_OVER, ST_DESPEDIDA, ST_FIM, ST_RITMO, ST_HOMENAGEM };

/* M6: tabela de dados por fase (bloco B1 = fases 1..5 jogaveis em sequencia) */
typedef struct {
    u8 music;        /* indice na tabela tracks[] */
    const char *title;    /* titulo da formacao */
    const char *place;    /* nome do lugar (ingles, portugues) */
    const char *place_pt;
    const char *desc;     /* frase de contexto (ingles, portugues) */
    const char *desc_pt;
    u8 year_hi;      /* ano / 100 */
    u8 year_lo;      /* ano % 100 */
} StageDef;

#define NSTAGES 24
/* ---- mecanicas especiais das fases (MECANICAS-B) ---- */
enum { TP_PD, TP_PL, TP_BU, TP_AUTO, TP_RUSH, TP_FIM, TP_ESC };
const u8 fase_tipo[24] = { 0,0,0,0,1,0,1,0,0,0,3,0,6,2,0,4,0,1,3,0,3,2,1,5 };
s16 auto_cam = 0;
u16 auto_resto = 0;
u16 furia_t[2] = { 0, 0 };
u8 furia_feita[2] = { 0, 0 };
u8 pal_tinta[6 * 32];   /* fase 15: a paleta do Dave em cada nivel de vermelho */
u8 *pal_vez;            /* a que vai no proximo vblank */
u16 telao_t = 0;
u8 telao_c = 0;
u8 desp_alan = 0;
u16 fim_pag = 0, fim_t = 0;
/* ---- mecanicas parte 2 (MECANICAS-C) ---- */
u8 quartos[3] = { 0, 0, 0 };
u8 quartos_acesos = 0;
const s16 lamp_x[3] = { 520, 1500, 2080 };
u8 halo_letras[4] = { 0, 0, 0, 0 };
u8 halo_todas = 0;
const s16 halo_x[4] = { 480, 1150, 1850, 2530 };
u16 caixa_hp = 5;
u16 caixa_t = 0;
u8 abismo_on = 0;
enum { RIT_NENHUM, RIT_AFINACAO, RIT_DANCA, RIT_TEMPO };
u8 rit_tipo = 0, rit_idx = 0, rit_ok = 0, rit_feito = 0;
u16 rit_t = 0;
u8 rit_seq[8];
char rit_buf[8];
/* ---- mecanicas parte 3 (MECANICAS-D) ---- */
u8 circo_fas = 0;
u8 lenco[3] = { 0, 0, 0 };
const s16 lenco_x[3] = { 700, 1600, 2300 };
u16 carro_hp = 0;
u16 carro_t = 0;
u8 carro_on = 0;
u8 shake_t = 0;
/* ---- ESC vertical (MECANICAS-ESC) ---- */
#define ESC_H 1024
s16 camy = 0;
u16 esc_gat = 0;
s16 esc_prox = 0x7FFF;      /* proxima linha do mapa a preparar (decresce) */
u16 esc_linha[32];          /* linha preparada do mapa (32 tiles) */
u16 esc_pronta = 0;
s16 esc_n = 0;

/* ponteiros dos cenarios por fase */
const u8 *stg_til[NSTAGES]  = { &bg1_til, &bg2_til, &bg3_til, &bg4_til, &bg5_til, &bg6_til, &bg7_til, &bg8_til, &bg9_til, &bg10_til, &bg11_til, &bg12_til, &bg13_til, &bg14_til, &bg15_til, &bg16_til, &bg17_til, &bg18_til, &bg19_til, &bg20_til, &bg21_til, &bg22_til, &bg23_til, &bg24_til };
const u8 *stg_tile[NSTAGES] = { &bg1_tilend, &bg2_tilend, &bg3_tilend, &bg4_tilend, &bg5_tilend, &bg6_tilend, &bg7_tilend, &bg8_tilend, &bg9_tilend, &bg10_tilend, &bg11_tilend, &bg12_tilend, &bg13_tilend, &bg14_tilend, &bg15_tilend, &bg16_tilend, &bg17_tilend, &bg18_tilend, &bg19_tilend, &bg20_tilend, &bg21_tilend, &bg22_tilend, &bg23_tilend, &bg24_tilend };
const u8 *stg_pal[NSTAGES]  = { &bg1_pal, &bg2_pal, &bg3_pal, &bg4_pal, &bg5_pal, &bg6_pal, &bg7_pal, &bg8_pal, &bg9_pal, &bg10_pal, &bg11_pal, &bg12_pal, &bg13_pal, &bg14_pal, &bg15_pal, &bg16_pal, &bg17_pal, &bg18_pal, &bg19_pal, &bg20_pal, &bg21_pal, &bg22_pal, &bg23_pal, &bg24_pal };
const u8 *stg_map[NSTAGES]  = { &bg1_map, &bg2_map, &bg3_map, &bg4_map, &bg5_map, &bg6_map, &bg7_map, &bg8_map, &bg9_map, &bg10_map, &bg11_map, &bg12_map, &bg13_map, &bg14_map, &bg15_map, &bg16_map, &bg17_map, &bg18_map, &bg19_map, &bg20_map, &bg21_map, &bg22_map, &bg23_map, &bg24_map };
const u8 *stg_far[NSTAGES]  = { &bg1_far, &bg2_far, &bg3_far, &bg4_far, &bg5_far, &bg6_far, &bg7_far, &bg8_far, &bg9_far, &bg10_far, &bg11_far, &bg12_far, &bg13_far, &bg14_far, &bg15_far, &bg16_far, &bg17_far, &bg18_far, &bg19_far, &bg20_far, &bg21_far, &bg22_far, &bg23_far, &bg24_far };

/* VRAM: tiles BG1 e BG2 juntos em 0x2000 (ate 1024 tiles; acima de 768 eles ocupam a
   area da fonte, que nao aparece durante a luta e e redesenhada em cada tela de texto).
   BG2 64x32 em 0x6000; BG1 64x32 em 0x6800: um anel de 64 colunas, o dobro da tela, para
   que a coluna que entra pela direita nunca seja a mesma que ainda aparece na esquerda. */
#define CEN_GFX 0x2000
#define CEN_BG2 0x6000
#define CEN_BG1 0x6800
#define CEN_COL 56
#define CEN_LARG 384
#define CEN_FRENTE 48     /* colunas preparadas a frente da camera (menos de 64 - 33) */
#define CEN_BG2_Y 32      /* o fundo sobe junto com os predios */
s16 camx = 0;         /* posicao da camera no mundo */
s16 cam_tela = 0;     /* camera do ultimo quadro desenhado (os sprites saem no vblank seguinte) */
u8 current_stage = 0;   /* fase atual (0 = fase 01) */
u16 qd_n = 0;            /* quadros enviados neste vblank */
u16 cen_prox = 0;         /* proxima coluna do mapa a mandar para a VRAM */
u16 cen_coluna[28];      /* coluna preparada antes do vblank */
u16 cen_col = 0;         /* indice da coluna pronta */
u16 cen_pronta = 0;      /* 1 = coluna pronta para ir a VRAM */

/* copia a coluna col do mapa da fase (ROM) para cen_coluna */
void cen_le(u16 col) {
    u8 *src = (u8 *)stg_map[current_stage] + col * CEN_COL;
    u8 *dst = (u8 *)cen_coluna;
    u16 i;
    for (i = 0; i < CEN_COL; i++) dst[i] = src[i];
}

void enviaColuna(u8 *origem, u16 vram);

/* escreve cen_coluna na VRAM como coluna col do anel: endereco sobe de 32 em 32 */
void cen_grava(u16 col) {
    u16 v;
    v = CEN_BG1 + (col & 31);
    if (col & 32) v += 0x400;          /* segunda metade do mapa 64x32 */
    enviaColuna((u8 *)cen_coluna, v);  /* por DMA: a CPU nao terminava dentro do vblank */
}

/* fora do vblank: prepara a proxima coluna que vai entrar */
void cen_prepara(void) {
    u16 col = (camx >> 3) + CEN_FRENTE;
    if (col > CEN_LARG - 1) col = CEN_LARG - 1;
    if (cen_pronta || cen_prox > col) return;
    cen_col = cen_prox;
    cen_le(cen_col);
    cen_pronta = 1;
    cen_prox++;
}

/* no vblank */
void cen_envia(void) {
    if (!cen_pronta) return;
    if (qd_n > 1) return;              /* vblank cheio de quadros: a coluna espera o proximo */
    cen_grava(cen_col);
    cen_pronta = 0;
}

/* ---- ESC vertical: linhas do mapa no BG1 em SC_32x64 (256x512 px) ---- */
/* copia 64 bytes (32 tiles) para a VRAM por DMA (pvsneslib) */
void esc_dma_linha(u16 v, u8 *src) {
    dmaCopyVram(src, v, 64);
}

void esc_grava_linha(u16 row) {
    u16 v, slot = row & 63;
    u8 *src = (u8 *)stg_map[current_stage] + (row << 6);
    v = CEN_BG1 + ((slot & 32) ? 0x400 : 0) + ((slot & 31) << 5);
    esc_dma_linha(v, src);
}

/* carrega as linhas visiveis + margem (tela apagada, no inicio da fase) */
void esc_inicia(void) {
    s16 r, base = camy >> 3;
    for (r = base; r < base + 36 && r < ESC_H / 8; r++) esc_grava_linha((u16)r);
    esc_prox = base - 1;
    esc_pronta = 0;
}

/* fora do vblank: copia a proxima linha que vai entrar no topo */
void esc_prepara(void) {
    u16 i;
    u8 *src;
    if (esc_pronta || esc_prox < 0) return;
    if ((camy >> 3) > esc_prox + 4) return;
    src = (u8 *)stg_map[current_stage] + ((u16)esc_prox << 6);
    for (i = 0; i < 32; i++) esc_linha[i] = src[i * 2] | ((u16)src[i * 2 + 1] << 8);
    esc_n = esc_prox;
    esc_pronta = 1;
    esc_prox--;
}

/* no vblank: grava a linha preparada no slot do mapa */
void esc_envia(void) {
    u16 v, slot;
    if (!esc_pronta) return;
    slot = (u16)esc_n & 63;
    v = CEN_BG1 + ((slot & 32) ? 0x400 : 0) + ((slot & 31) << 5);
    esc_dma_linha(v, (u8 *)esc_linha);
    esc_pronta = 0;
}

const StageDef stages[NSTAGES] = {
    { 0, "Just Can't Get Enough", "Basildon, 1981", "Basildon, 1981",
      "Four young men discover synthesizers", "Quatro jovens descobrem os sintetizadores",
      19, 81 },
    { 1, "Leave in Silence", "The broken frame, 1982", "A moldura quebrada, 1982",
      "Martin writes the songs; Alan Wilder joins", "Martin assume as canções; chega Alan Wilder",
      19, 82 },
    { 2, "Everything Counts", "Berlin, 1983", "Berlim, 1983",
      "Industrial sounds speak of power", "O som industrial fala de poder",
      19, 83 },
    { 3, "People Are People", "The ship, 1984", "O navio, 1984",
      "The first international hit", "O primeiro sucesso internacional",
      19, 84 },
    { 4, "Blasphemous Rumours", "The print shop, 1984", "A gráfica, 1984",
      "The press loves a controversy", "A imprensa adora uma polêmica",
      19, 84 },
    { 5, "Stripped", "The scrapyard, 1986", "O ferro-velho, 1986",
      "Berlin in winter; the sound gets stripped down", "Berlim no inverno; o som fica mais seco",
      19, 86 },
    { 6, "Black Celebration", "The rooftops, 1986", "Os telhados, 1986",
      "A whole album about the night", "Um álbum inteiro sobre a noite",
      19, 86 },
    { 7, "A Question of Lust", "Backstage, 1986", "Bastidores, 1986",
      "Martin sings alone under the red light", "Martin canta sozinho sob a luz vermelha",
      19, 86 },
    { 8, "Strangelove", "The deco avenue, 1987", "A avenida art déco, 1987",
      "Black and white with one red megaphone", "Preto e branco com um megafone vermelho",
      19, 87 },
    { 9, "Never Let Me Down Again", "The stadium gates, 1987", "Os portões do estádio, 1987",
      "The biggest tour reaches the stadium", "A maior turnê chega ao estádio",
      19, 87 },
    { 10, "Behind the Wheel", "The desert highway, 1987", "A estrada do deserto, 1987",
      "A black sedan on an endless road", "Um sedã preto numa estrada sem fim",
      19, 87 },
    { 11, "Personal Jesus", "The desert motel, 1990", "O motel do deserto, 1990",
      "A gas station far from everything", "Um posto de gasolina longe de tudo",
      19, 90 },
    { 12, "Enjoy the Silence", "The highlands, 1990", "As terras altas, 1990",
      "The king walks with his deck chair", "O rei caminha com sua espreguiçadeira",
      19, 90 },
    { 13, "Halo", "The circus, 1990", "O circo, 1990",
      "The travelling circus on the arid plain", "O circo itinerante no descampado árido",
      19, 90 },
    { 14, "Walking in My Shoes", "The purgatory mount, 1993", "O monte do purgatório, 1993",
      "Paper-cut mountains under a burning sky", "Montanhas de papel sob um céu em chamas",
      19, 93 },
    { 15, "In Your Room", "The dark room, 1993", "O quarto escuro, 1993",
      "The longest tour behind every door", "A turnê mais longa atrás de cada porta",
      19, 93 },
    { 16, "It's No Good", "The roadside lounge, 1997", "O lounge de beira de estrada, 1997",
      "Neon, cheap contracts and a comeback", "Néon, contratos baratos e a volta",
      19, 97 },
    { 17, "Home", "Rooms for rent, 1997", "Quartos para alugar, 1997",
      "Martin crosses the building room by room", "Martin atravessa o prédio quarto a quarto",
      19, 97 },
    { 18, "Dream On", "The night desert road, 2001", "A estrada noturna, 2001",
      "The band inside a car at night", "A banda dentro de um carro à noite",
      20, 1 },
    { 19, "Precious", "The golden arena, 2005", "A arena dourada, 2005",
      "An angel on a golden stage", "Um anjo num palco dourado",
      20, 5 },
    { 20, "Wrong", "The steep street, 2009", "A ladeira, 2009",
      "A runaway car down the hill", "Um carro desgovernado ladeira abaixo",
      20, 9 },
    { 21, "Soothe My Soul", "The black and white club, 2013", "O clube em preto e branco, 2013",
      "One spotlight, one old microphone", "Um holofote, um microfone antigo",
      20, 13 },
    { 22, "Cover Me", "The red planet, 2017", "O planeta vermelho, 2017",
      "Domes under a teal sky", "Cúpulas sob um céu de estanho",
      20, 17 },
    { 23, "Ghosts Again", "The rooftop, 2023", "O telhado, 2023",
      "A chess game against time", "Uma partida de xadrez contra o tempo",
      20, 23 },
};

/* ---- estado do lutador (x anda na tela, y = profundidade, z = altura) ---- */
/* gfx/rapido.asm (ordena) conhece o tamanho (72) e as posicoes de y e active */
typedef struct sFighter {
    s16 x, y;        /* posicao no mundo */
    s16 z, vz;       /* altura e velocidade vertical, em 1/8 de pixel */
    u16 voa;         /* velocidade horizontal no ar, em 1/8 de pixel */
    u16 vdir;        /* lado do voo: 1 = esquerda */
    u16 resto;       /* fracao do passo */
    u16 state;       /* FS_... */
    u16 t;           /* quadros neste estado */
    u16 frame;       /* desenho: FR_... */
    u16 passo;       /* etapa da caminhada (0..3) */
    u16 hflip;       /* 1 = olhando para a esquerda */
    s16 hp;          /* vida */
    u16 inv;         /* quadros sem levar dano */
    u16 active;      /* 1 = presente na luta */
    u16 inimigo;     /* 1 = inimigo da fase */
    u16 n;           /* posicao em lut[] (0 e 1 = jogadores) */
    u16 espera;      /* inimigo: quadros ate poder atacar de novo */
    u16 plano;       /* inimigo: PL_... */
    u16 chefe;       /* inimigo: 1 = chefe da fase */
    u16 golpe;       /* golpe em andamento: G_... */
    u16 combo;       /* golpes seguidos que acertaram */
    u16 janela;      /* quadros para continuar o combo */
    u16 fila;        /* apertou ataque durante o golpe */
    u16 bateu;       /* este pulo ou especial ja acertou */
    u16 arma;        /* golpes que o pedestal ainda aguenta (0 = mao vazia) */
    u16 lancado;     /* 1 = voando, derruba os colegas */
    u16 mash;        /* preso: botoes apertados; segurando: golpes dados */
    u16 tipo;        /* inimigo: T_... */
    u16 pal;         /* inimigo: paleta de sprites */
    u16 lento;       /* jogador: quadros sujo de tinta (anda devagar) */
    u16 tonto;       /* jogador: quadros ofuscado pelo flash (esquerda e direita trocadas) */
    u16 hp_max;      /* chefe: vida no comeco */
    struct sFighter *par;   /* quem segura ou quem esta preso (0 = ninguem) */
} Fighter;

/* a ordem importa: ate FS_WALK aceita comando; ate FS_HURT pode ser agarrado */
enum { FS_IDLE, FS_WALK, FS_PUNCH, FS_HURT, FS_JUMP, FS_JCHUTE, FS_JBAIXO,
       FS_AGARRA, FS_JOELHO, FS_ARREM, FS_ESPECIAL, FS_PEGA, FS_TIRO,
       FS_PROPRIO, FS_PALCO,       /* golpe do integrante (X) e provocacao: golpes.h */
       FS_CHEFE,                   /* acao propria de um chefe: chefes.h */
       FS_PRESO, FS_KDOWN, FS_GETUP, FS_MAO, FS_DANCA };

#define MAXE 3
Fighter lut[5];              /* 0 e 1 = jogadores; 2 a 4 = inimigos */
#define player  lut[0]       /* controle 1 */
#define player2 lut[1]       /* controle 2 */
#define enemies (lut + 2)
#define VIDAS 5
#define CORACOES 5
u16 vidas[2] = { VIDAS, 0 };  /* vidas de cada jogador */
u16 p2_entrou = 0;            /* 1 = o jogador 2 apertou START */
u16 demo = 0;                 /* demonstracao, a CPU joga pelos dois (demo.h): 1 = carregando, 2 = na tela */

/* ---- a banda (ROTEIRO, secoes 6 e 7) ----------------------------------- */
enum { DAVE, MARTIN, FLETCH, ALAN, VINCE, NBANDA };
#define ACENO 5          /* desenho extra: Vince dando tchau */
#define NINGUEM 255
/* corpos: a banda, o aceno e os inimigos (tp_corpo) */
const u8 *corpo_til[33] = { &luta_dave, &luta_martin, &luta_fletch, &luta_alan, &luta_vince, &luta_aceno,
    &luta_fan, &luta_security, &luta_paparazzo, &luta_pirata, &luta_pintor, &luta_reporter, &luta_executivo,
    &luta_gangue, &luta_marinheiro, &luta_grafico, &luta_grabb, &luta_mestre, &luta_rixa, &luta_manchete,
    &luta_palmas, &luta_eras,      /* final.h */
    &luta_projecionista, &luta_contador, &luta_megafone, &luta_promotor, &luta_xerife, &luta_forte, &luta_encapuzado, &luta_inquisidor, &luta_lounge, &luta_colecionador, &luta_critico };
char *banda_nome[NBANDA] = { "DAVE", "MARTIN", "FLETCH", "ALAN", "VINCE" };

/* quem pode ser escolhido em cada uma das 24 fases */
#define E_D 1
#define E_M 2
#define E_F 4
#define E_A 8
#define E_V 16
const u8 elenco[24] = {
    E_D | E_M | E_F | E_V,                                             /* 01: Vince sai no fim */
    E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, /* 02-16: entra Alan */
    E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A,
    E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A,
    E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A,
    E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A, E_D | E_M | E_F | E_A,
    E_D | E_M | E_F,                                                   /* 17 */
    E_M,                                                               /* 18: Martin solo */
    E_D | E_M | E_F, E_D | E_M | E_F,                                  /* 19-20 */
    E_M | E_F,                                                         /* 21: Dave so no final */
    E_D | E_M | E_F, E_D | E_M | E_F,                                  /* 22-23 */
    E_D | E_M                                                          /* 24 */
};

/* atributos (estrelas do roteiro): dano do soco, passo em 1/8 de pixel, alcance e
   quadros sem levar dano depois de um golpe (defesa) */
const u8 at_forca[NBANDA]   = {  5,  3,  4,  4,  3 };
const u8 at_passo[NBANDA]   = { 10,  9,  8, 12, 10 };
const u8 at_alcance[NBANDA] = { 24, 32, 28, 22, 28 };
const u8 at_combo[NBANDA]   = {  4,  3,  4,  6,  6 };   /* golpes ate o que derruba, contando com ele */
const u8 at_defesa[NBANDA]  = { 42, 50, 75, 50, 42 };

u16 pers[2] = { DAVE, MARTIN };         /* integrante em campo de cada jogador */
u16 reserva[2] = { MARTIN, NINGUEM };   /* integrante nos bastidores (quem joga sozinho) */
u16 res_hp[2] = { 5, 5 };               /* coracoes do reserva */
u16 res_t[2] = { 0, 0 };                /* tempo de descanso do reserva */
u16 troca_t[2] = { 0, 0 };              /* espera ate poder trocar de novo */
u16 passo_resto[2] = { 0, 0 };
u16 pausa = 0;
u16 ftipo = 0;                          /* fase_tipo da fase atual (fase_limites) */

/* Na VRAM fica so o quadro atual de cada lutador; ele e trocado no vblank quando o
   pedido muda. Pedido = corpo * 16 + quadro (FR_...). */
void enviaQuadro(u8 *origem, u16 vram);
u16 qd_pedido[5] = { 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF };
u16 qd_feito[5] = { 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF };
const u16 qd_tile[5] = { 0, 8, 64, 72, 128 };          /* onde fica o quadro de cada um */
const u16 qd_vram[5] = { 0, 0x80, 0x400, 0x480, 0x800 };
#define QD_MAX 3         /* quadros que cabem num vblank (1 KB cada) */
u16 qd_livre = 0;

/* endereco do quadro q de um integrante (2 quadros por bloco de 2048 bytes) */
u8 *quadro_de(u16 c, u16 q) {
    u16 o = (q >> 1) << 11;
    if (q & 1) o += 256;
    return (u8 *)corpo_til[c] + o;
}


void envia_quadros(void) {
    u16 j, k;
    qd_n = 0;
    for (j = 0; j < 5; j++) {
        k = qd_pedido[j];
        if (k != qd_feito[j]) {
            qd_feito[j] = k;
            qd_n++;
            enviaQuadro(quadro_de(k >> 4, k & 15), qd_vram[j]);
        }
    }
}

/* 1 se o jogador esta na partida */
u16 joga(u16 j) {
    if (j) return p2_entrou && vidas[1];
    return vidas[0] != 0;
}

u16 over_t = 0;               /* tempo na tela de continue / fim de jogo */
u16 over_n = 0;               /* contagem do continue (9 a 0) */
u16 over_fim = 0;             /* 1 = a contagem acabou: tela de fim de jogo */
u16 framecnt = 0;    /* contador de frames no jogo (pisca/anim) */
u8 bgloaded = 0;     /* 0 = cenario ainda nao copiado p/ VRAM */
u16 intro_t = 0;     /* timer da abertura (frames) */
u8 introphase = 0;   /* fase da abertura */

/* ---- sprites -----------------------------------------------------------
   Tamanhos 8x8 (pequeno) e 32x32 (grande). VRAM (words):
   0x0000 quadro de cada lutador (qd_vram) | 0x0C00 flor | 0x1000 Mao de Bronze, so na fase 03
   (ou formacao) | 0x1800 barra do chefe e tiros | 0x1C00 coracoes e letras | 0x1DE0 objetos
   Numero menor na OAM = desenhado na frente. */
#define TILE_FLOR    192
#define TILE_INIMIGO 256   /* formacao e despedida */
#define TILE_MAO     256   /* punho; + 64 = mao aberta */
#define TILE_BARRA   384   /* ponta, barra com 0 a 8 px cheios, ponta */
#define TILE_TIRO    395   /* 4 tiles cada: fita, tinta, folha, moeda; manchete = 8 */
#define TILE_HUD     448
#define TILE_NUM     450   /* 0 a 9, depois x P R E S T A D V M I N F L C H U caderno */
#define TILE_ITEM    478   /* 4 itens de 4 tiles */
#define TILE_FAISCA  494
#define TILE_SOMBRA  495   /* ponta, meio */
#define TILE_PEDESTAL 497  /* deitado: pe, vara, microfone; em pe: pe, vara, microfone */
#define L_X 10
#define L_P 11
#define L_R 12
#define L_E 13
#define L_S 14
#define L_T 15
#define L_A 16
#define L_CADERNO 27
#define PAL_JOGADOR  0
#define PAL_INIMIGO  1     /* 1 a 3: os tres tipos da fase; 4 e 5: chefes */
#define PAL_CHEFE    4
#define PAL_EXTRA    7     /* barra do chefe e tiros */
#define PAL_SOMBRA   2
#define PAL_FLOR     5
#define PAL_HUD      6
#define TILE_X2      422    /* sprites extras em 0x1A60 (tiles 422-447, paleta PAL_EXTRA) */
#define ATTR_X2      (0x30 | (PAL_EXTRA << 1))
u16 spr_n = 0;     /* proximo sprite livre neste quadro */
u16 hud_n = 0;     /* sprites do placar, sempre os primeiros da OAM */
u16 hud_ch[5] = { 0xFFFF, 0, 0, 0, 0 };   /* o que o placar esta mostrando */
u16 spr_ant = 0;   /* quantos foram usados no quadro anterior */

/* escreve um sprite direto na copia da OAM (o vblank envia sozinho): gfx/spr.asm */
void spr(s16 x, s16 y, u16 tile, u16 attr, u16 grande);

/* esconde os que sobraram do quadro anterior */
void spr_fim(void) {
    u16 i;
    for (i = spr_n; i < spr_ant; i++) {
        oamMemory[(i << 2) + 1] = 240;
        if ((i & 3) == 0) oamMemory[512 + (i >> 2)] = 0;
    }
    spr_ant = spr_n;
    spr_n = 0;
}

void spr_limpa(void) {
    hud_ch[0] = 0xFFFF;
    spr_n = 0;
    spr_ant = 128;
    spr_fim();
}

/* ---- placar: coracoes em cima, "1P x10" embaixo ---- */
#define ATTR_HUD (0x30 | (PAL_HUD << 1))
void letra(s16 x, s16 y, u16 n) {
    spr(x, y, TILE_NUM + n, ATTR_HUD, 0);
}

/* palavra curta com as letras do placar (so as que existem no desenho) */
const u8 LETRA[26] = { 16, 53, 24, 17, 13, 22, 54, 25, 20, 55, 56, 23, 19, 21, 57, 11, 57, 12, 14, 15, 26, 18, 59, 58, 60, 61 };   /* Q nao tem desenho: usa o O */
void palavra(s16 x, s16 y, char *t) {
    u16 c;
    c = *t;
    while (c) {
        if (c != ' ') letra(x, y, LETRA[c - 'A']);
        x += 7;
        t++;
        c = *t;
    }
}

const u8 press[11] = { L_P, L_R, L_E, L_S, L_S, 255, L_S, L_T, L_A, L_R, L_T };
void press_start(s16 x, s16 y) {
    u16 i;
    for (i = 0; i < 11; i++) {
        if (press[i] != 255) letra(x, y, press[i]);
        x += 7;
    }
}

/* flor do titulo: 64x64 em 4 sprites de 32x32 */
void spr_flor(s16 x, s16 y) {
    u16 a = 0x30 | (PAL_FLOR << 1);
    spr(x, y, TILE_FLOR, a, 1);
    spr(x + 32, y, TILE_FLOR + 4, a, 1);
    spr(x, y + 32, TILE_FLOR + 8, a, 1);
    spr(x + 32, y + 32, TILE_FLOR + 12, a, 1);
    spr_fim();
}

/* ---- telas de texto: fontes do kit, tudo centralizado em x = 128 ---- */
#define TM_TEXTO 0x14   /* BG3 (texto) + sprites */
#define TM_JOGO  0x11   /* BG1 (cenario) + sprites */
u16 cp_a, cp_b, cp_c, cp_d;   /* campos da tela atual */
char fasebuf[12];

/* limpa e apaga a tela; quem chama desenha e depois usa setScreenOn() */
void tela_limpa(u8 camadas) {
    txtLimpa();
    txtCores();
    bgSetScroll(0, 0, 0);
    setPaletteColor(0, 0);
    spr_limpa();
    *(vuint8 *)0x212C = camadas;
}

/* texto centralizado na largura toda da tela */
u16 linha(u16 y, u16 fonte, u16 cor, char *t) {
    u16 c = txtCampo(0, y, 32, fonte);
    txtEscreve(c, cor, CENTRO, t);
    return c;
}

char *nome_fase(u8 n) {
    u16 i = 0;
    char *t = TX("STAGE ", "FASE ");
    while (t[i]) { fasebuf[i] = t[i]; i++; }
    fasebuf[i] = '0' + (n + 1) / 10;
    fasebuf[i + 1] = '0' + (n + 1) % 10;
    fasebuf[i + 2] = 0;
    return fasebuf;
}

void tela_intro(char *l1, char *l2, u16 cor2) {
    tela_limpa(TM_TEXTO);
    linha(12, FONTE_TEXTO, COR_BRANCO, l1);
    linha(14, FONTE_TEXTO, cor2, l2);
    setScreenOn();
}

u16 cp_fase, cp_ajuda, cp_en, cp_pt;   /* campos do titulo */

u16 menu_cor(u16 item, u16 sel) {
    if (item == sel) return COR_DESTAQUE;
    return COR_CINZA;
}

u8 start_stage = 0;   /* fase inicial escolhida no titulo */
u16 fase_liberada = 0;   /* 1 = o codigo foi digitado: a escolha de fase aparece no titulo */
u16 fase_marcada = 0xFFFF;   /* como o campo da fase esta desenhado agora */
char fasebuf2[24];

/* ---- progresso salvo na bateria do cartucho ----------------------------------------
   Guarda a fase mais longe ja alcancada, a ultima em que se jogou e o idioma. Duas copias:
   se a energia cair durante a gravacao de uma, a outra continua valendo. */
#define SV_TAM 8
#define SV_COPIA 16          /* distancia entre as duas copias */
u16 progresso = 0;           /* fase mais longe alcancada; 0 = nada salvo ainda */
u16 cont_fase = 0;           /* fase mostrada em CONTINUE */
u8 sv[SV_TAM];               /* 'D' 'M' versao progresso cont_fase idioma soma ~soma */

u16 salva_soma(void) {
    u16 i, s = 0x5A;
    for (i = 0; i < SV_TAM - 2; i++) s += sv[i];
    return s & 0xFF;
}

void salva_grava(void) {
    u16 s;
    sv[0] = 'D';
    sv[1] = 'M';
    sv[2] = 1;
    sv[3] = progresso;
    sv[4] = cont_fase;
    sv[5] = idioma;
    s = salva_soma();
    sv[6] = s;
    sv[7] = s ^ 0xFF;
    consoleCopySramWithOffset(sv, SV_TAM, 0);
    consoleCopySramWithOffset(sv, SV_TAM, SV_COPIA);
}

/* le uma copia; devolve 1 se ela esta inteira */
u16 salva_le(u16 onde) {
    u16 s;
    consoleLoadSramWithOffset(sv, SV_TAM, onde);
    s = salva_soma();
    if (sv[0] != 'D') return 0;
    if (sv[1] != 'M') return 0;
    if (sv[2] != 1) return 0;
    if (sv[6] != s) return 0;
    if (sv[7] != (s ^ 0xFF)) return 0;
    if (sv[3] >= NSTAGES) return 0;
    if (sv[4] > sv[3]) return 0;
    if (sv[5] > IDIOMA_PT) return 0;
    return 1;
}

void salva_carrega(void) {
    u16 ok;
    ok = salva_le(0);
    if (ok == 0) ok = salva_le(SV_COPIA);
    if (ok == 0) return;             /* cartucho novo ou sem bateria: comeca do zero */
    progresso = sv[3];
    cont_fase = sv[4];
    idioma = sv[5];
}

/* passa para a fase seguinte e salva */
void fase_avanca(void) {
    current_stage++;
    if (current_stage >= NSTAGES) return;
    cont_fase = current_stage;
    if (cont_fase > progresso) progresso = cont_fase;
    salva_grava();
}

/* cima, cima, baixo, baixo, esquerda, direita, esquerda, direita, B, A */
#define COD_N 10
const u16 codigo[COD_N] = { KEY_UP, KEY_UP, KEY_DOWN, KEY_DOWN, KEY_LEFT, KEY_RIGHT,
                            KEY_LEFT, KEY_RIGHT, KEY_B, KEY_A };
u16 cod_i = 0;          /* quantas teclas do codigo ja vieram certas */

/* uma tecla nova no titulo; devolve 1 quando o codigo fica completo */
u16 codigo_passo(u16 pad) {
    pad &= KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_X | KEY_Y |
           KEY_L | KEY_R | KEY_SELECT | KEY_START;
    if (!pad) return 0;
    if (pad & codigo[cod_i]) {
        cod_i++;
        if (cod_i == COD_N) { cod_i = 0; return 1; }
        return 0;
    }
    if ((pad & KEY_UP) && cod_i >= 2) cod_i = 2;   /* mais um cima: ainda vale cima, cima */
    else if (pad & KEY_UP) cod_i = 1;
    else cod_i = 0;
    return 0;
}

/* fase no canto do titulo: escondida sem o codigo; com setas quando escolhida */
void fase_pinta(u16 sel) {
    u16 i, k, m;
    char *t;
    m = fase_liberada ? (sel == MENU_FASE ? 2 : 1) : 0;
    m |= start_stage << 4;
    if (m == fase_marcada) return;
    fase_marcada = m;
    if (!fase_liberada) { txtEscreve(cp_fase, COR_APAGADO, DIREITA, ""); return; }
    t = nome_fase(start_stage);
    if (sel != MENU_FASE) { txtEscreve(cp_fase, COR_APAGADO, DIREITA, t); return; }
    k = 0;
    fasebuf2[k++] = BT_LADOS[0];
    fasebuf2[k++] = ' ';
    for (i = 0; t[i]; i++) fasebuf2[k++] = t[i];
    fasebuf2[k] = 0;
    txtEscreve(cp_fase, COR_DESTAQUE, DIREITA, fasebuf2);
}

/* CONTINUE com a fase; so existe quando ha progresso salvo */
u16 cp_cont, cp_fan1, cp_fan2, cp_fan3;
char contbuf[28];

void cont_pinta(u16 sel) {
    u16 i, k;
    char *t = "CONTINUE  ";
    if (!progresso) return;
    k = 0;
    for (i = 0; t[i]; i++) contbuf[k++] = t[i];
    t = nome_fase(cont_fase);
    for (i = 0; t[i]; i++) contbuf[k++] = t[i];
    contbuf[k] = 0;
    txtEscreve(cp_cont, menu_cor(MENU_CONTINUE, sel), CENTRO, contbuf);
}

/* 1 se os lados trocam a fase neste item (a ajuda mostra as setas) */
u16 tem_lados(u16 sel) {
    if (sel == MENU_FASE) return 1;
    if (sel == MENU_CONTINUE) return 1;
    return 0;
}

u16 ajuda_era = 0;

void ajuda_pinta(u16 sel) {
    ajuda_era = tem_lados(sel);
    if (ajuda_era)
        txtEscreve(cp_ajuda, COR_BRANCO, CENTRO,
                   TX(BT_LADOS " Stage   " BT_CIMABAIXO " Choose   " BT_START " Confirm",
                      BT_LADOS " Fase   " BT_CIMABAIXO " Escolher   " BT_START " Confirmar"));
    else
        txtEscreve(cp_ajuda, COR_BRANCO, CENTRO,
                   TX(BT_CIMABAIXO " Choose   " BT_START " Confirm",
                      BT_CIMABAIXO " Escolher   " BT_START " Confirmar"));
}

void menu_pinta(u16 sel) {
    txtPinta(cp_a, menu_cor(MENU_START, sel));
    if (progresso) txtPinta(cp_cont, menu_cor(MENU_CONTINUE, sel));
    txtPinta(cp_b, menu_cor(MENU_SOUNDTEST, sel));
    txtPinta(cp_c, menu_cor(MENU_LANGUAGE, sel));
    fase_pinta(sel);
    if (ajuda_era != tem_lados(sel)) ajuda_pinta(sel);
}

/* partes do titulo que mudam com o idioma */
void titulo_idioma(u16 sel) {
    txtPinta(cp_en, idioma == IDIOMA_EN ? COR_BRANCO : COR_APAGADO);
    txtPinta(cp_pt, idioma == IDIOMA_PT ? COR_BRANCO : COR_APAGADO);
    fase_marcada = 0xFFFF;                /* "STAGE" ou "FASE" muda com o idioma */
    fase_pinta(sel);
    cont_pinta(sel);
    txtEscreve(cp_fan1, COR_CINZA, ESQUERDA, TX("FAN-MADE GAME", "JOGO DE FÃ"));
    txtEscreve(cp_fan2, COR_CINZA, ESQUERDA, TX("UNOFFICIAL", "NÃO OFICIAL"));
    txtEscreve(cp_fan3, COR_CINZA, ESQUERDA, TX("NON-PROFIT", "SEM FINS LUCRATIVOS"));
    ajuda_pinta(sel);
}

/* aviso = 0: titulo normal; senao o aviso entra no lugar de THE GAME */
void tela_titulo(u16 sel, u16 fase, char *aviso) {
    u16 y;
    tela_limpa(TM_TEXTO);
    dmaCopyCGram((u8 *)&flor_pal, 128 + PAL_FLOR * 16, 32);   /* o segundo chefe usa essa paleta */
    cp_fase = txtCampo(17, 1, 13, FONTE_ROTULO);
    fase_marcada = 0xFFFF;
    linha(10, FONTE_LOGO, COR_BRANCO, "DEPECHE MODE");
    if (aviso)
        linha(13, FONTE_ROTULO, COR_DESTAQUE, aviso);
    else
        linha(13, FONTE_ROTULO, COR_CINZA, "THE TRIBUTE GAME");
    /* aviso de fan game: canto superior esquerdo, na fonte menor */
    cp_fan1 = txtCampo(1, 1, 12, FONTE_MINI);
    cp_fan2 = txtCampo(1, 2, 12, FONTE_MINI);
    cp_fan3 = txtCampo(1, 3, 12, FONTE_MINI);
    y = 16;
    if (progresso) y = 15;                /* mais um item: o menu comeca uma linha acima */
    cp_a = linha(y, FONTE_TEXTO, COR_CINZA, "START");
    y += 2;
    if (progresso) { cp_cont = txtCampo(0, y, 32, FONTE_TEXTO); y += 2; }
    cp_b = linha(y, FONTE_TEXTO, COR_CINZA, "SOUND TEST");
    y += 2;
    cp_c = linha(y, FONTE_TEXTO, COR_CINZA, "LANGUAGE");
    y += 2;
    cp_en = txtCampo(3, y, 12, FONTE_ROTULO);
    txtEscreve(cp_en, COR_APAGADO, CENTRO, "ENGLISH");
    cp_pt = txtCampo(15, y, 12, FONTE_ROTULO);
    txtEscreve(cp_pt, COR_APAGADO, CENTRO, "PORTUGUESE");
    cp_ajuda = txtCampo(0, 25, 32, FONTE_FINO);
    if (sel == MENU_FASE && !fase_liberada) sel = MENU_START;
    menu_pinta(sel);
    titulo_idioma(sel);
    spr_flor(96, 8);
    WaitForVBlank();
    setScreenOn();
}



/* ---- tela de Formacao: escolha dos integrantes --------------------------- */
u16 fm_cor[2] = { 0, 0 };          /* integrante sob o cursor de cada jogador */
u16 fm_n[2] = { 0, 0 };            /* quantos ja escolheu */
u16 fm_pick[4] = { 0, 0, 0, 0 };   /* escolhas: [jogador * 2 + ordem] */
u16 fm_x[NBANDA] = { 0, 0, 0, 0, 0 };   /* centro de cada um na tela (0 = nao aparece) */
u16 fm_mascara = 0;
u16 fm_unico = 0;                  /* 1 = so um integrante disponivel */
u16 fm_pronto = 0;
u16 fm_t = 0;
u16 cp_fm = 0;

/* 1 se o integrante ja deixou a banda na fase n (0 = fase 01) */
u16 saiu(u16 c, u16 n) {
    if (c == VINCE) return n >= 1;
    if (c == ALAN) return n >= 16;
    if (c == FLETCH) return n >= 23;
    return 0;
}

char *legenda_saida(u16 n) {
    if (n < 1) return 0;
    if (n == 1 && progresso < 2) return TX("Someone will audition for keyboards", "Alguém vai fazer teste de teclado");
    if (n < 16) return TX("Vince took another path", "Vince seguiu outro caminho");
    if (n < 23) return TX("Alan and Vince took another path", "Alan e Vince seguiram outro caminho");
    return TX("In memory of Fletch", "Em memória de Fletch");
}

/* quantos integrantes cada jogador escolhe: 2 sozinho (troca no SELECT), 1 em dupla */
u16 fm_precisa(void) {
    if (fm_unico || (joga(0) && joga(1))) return 1;
    return 2;
}

u16 fm_escolhido(u16 c) {
    u16 j, k;
    for (j = 0; j < 2; j++)
        for (k = 0; k < fm_n[j]; k++)
            if (fm_pick[(j << 1) + k] == c) return 1;
    return 0;
}

/* pode ser escolhido agora? */
u16 fm_livre(u16 c) {
    if (!(fm_mascara & (1 << c))) return 0;
    if (fm_unico) return 1;
    /* fase 08: alguem tem de ser o Martin */
    if (current_stage == 7 && c != MARTIN && !fm_escolhido(MARTIN)) return 0;
    if (current_stage == 15 && c != MARTIN && !fm_escolhido(MARTIN)) return 0;   /* RUSH: Martin obrigatorio */
    return !fm_escolhido(c);
}

void fm_move(u16 j, u16 direita) {
    u16 k, c;
    c = fm_cor[j];
    for (k = 0; k < NBANDA; k++) {
        if (direita) c = (c == NBANDA - 1) ? 0 : c + 1;
        else         c = c ? c - 1 : NBANDA - 1;
        if (fm_livre(c)) { fm_cor[j] = c; return; }
    }
}

/* tira o cursor de quem nao pode mais ser escolhido */
void fm_acerta(void) {
    u16 j;
    for (j = 0; j < 2; j++)
        if (!fm_livre(fm_cor[j])) fm_move(j, 1);
}

u16 fm_todos(void) {
    u16 j, n;
    n = fm_precisa();
    for (j = 0; j < 2; j++)
        if (joga(j) && fm_n[j] < n) return 0;
    return 1;
}

void fm_ajuda(void) {
    if (fm_pronto)
        txtEscreve(cp_fm, COR_DESTAQUE, CENTRO, TX(BT_START " Begin   " BT_B " Back", BT_START " Começar   " BT_B " Voltar"));
    else if (fm_precisa() == 2)
        txtEscreve(cp_fm, COR_BRANCO, CENTRO, TX(BT_LADOS " Choose two   " BT_A " Confirm", BT_LADOS " Escolha dois   " BT_A " Confirmar"));
    else
        txtEscreve(cp_fm, COR_BRANCO, CENTRO, TX(BT_LADOS " Choose   " BT_A " Confirm", BT_LADOS " Escolher   " BT_A " Confirmar"));
}

void tela_formacao(u8 n) {
    const StageDef *sd = &stages[n];
    u16 c, k, col, larg, cor, bit;
    char *leg;
    tela_limpa(TM_TEXTO);
    linha(1, FONTE_ROTULO, COR_DESTAQUE, nome_fase(n));
    linha(3, FONTE_TITULO, COR_BRANCO, (char *)sd->title);
    linha(6, FONTE_FINO, COR_CINZA, (char *)TX(sd->place, sd->place_pt));
    linha(8, FONTE_FINO, COR_BRANCO, (char *)TX(sd->desc, sd->desc_pt));

    /* quatro ou cinco integrantes lado a lado (Alan so aparece a partir da fase 02) */
    fm_mascara = elenco[n];
    if (n == 1 && progresso < 2) fm_mascara &= ~E_A;      /* o Alan chega na audicao, no meio da fase */
    if (n) { larg = 6; col = 1; } else { larg = 7; col = 2; }
    k = 0;
    for (c = 0; c < NBANDA; c++) {
        fm_x[c] = 0;
        if (c == ALAN && n == 0) continue;
        fm_x[c] = (col << 3) + (larg << 2);
        bit = fm_mascara & (1 << c);
        if (bit) k++;
        cor = bit ? COR_BRANCO : COR_APAGADO;
        txtEscreve(txtCampo(col, 20, larg, FONTE_FINO), cor, CENTRO, banda_nome[c]);
        col += larg;
    }
    fm_unico = (k < 2);
    leg = legenda_saida(n);
    if (leg) linha(22, FONTE_FINO, COR_APAGADO, leg);
    cp_fm = txtCampo(0, 25, 32, FONTE_FINO);

    for (c = 0; c < NBANDA; c++)     /* parados, na area do inimigo */
        enviaQuadro(quadro_de(c, 0), 0x1000 + ((c >> 1) << 10) + ((c & 1) << 7));
    dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
    dmaCopyCGram((u8 *)&luta_som_pal, 128 + PAL_SOMBRA * 16, 32);

    fm_n[0] = 0;
    fm_n[1] = 0;
    fm_pronto = 0;
    fm_t = 0;
    fm_cor[0] = pers[0];
    fm_cor[1] = pers[1];
    fm_acerta();
    fm_ajuda();
    WaitForVBlank();
    setScreenOn();
}

/* um quadro da escolha; devolve 1 quando a fase deve comecar */
u16 formacao_passo(u16 pad0, u16 pad1) {
    u16 j, pad, antes, mudou;
    fm_t++;
    mudou = 0;
    antes = fm_pronto;
    if (!p2_entrou && (pad1 & KEY_START)) {     /* o jogador 2 entra aqui tambem */
        p2_entrou = 1;
        vidas[1] = VIDAS;
        if (fm_n[0] > 1) fm_n[0] = 1;           /* o reserva do jogador 1 fica livre */
        fm_acerta();
        pad1 = 0;
        mudou = 1;
    }
    if (fm_pronto && ((pad0 | pad1) & KEY_START)) {
        for (j = 0; j < 2; j++) {
            if (!joga(j)) continue;
            pers[j] = fm_pick[j << 1];
            reserva[j] = fm_n[j] > 1 ? fm_pick[(j << 1) + 1] : NINGUEM;
        }
        som_agora(SX_PEGA, 12);
        return 1;
    }
    for (j = 0; j < 2; j++) {
        if (!joga(j)) continue;
        pad = j ? pad1 : pad0;
        if ((pad & KEY_B) && fm_n[j]) {         /* desfaz */
            fm_n[j]--;
            som(SX_AR);
            fm_cor[j] = fm_pick[(j << 1) + fm_n[j]];
            fm_acerta();
        } else if (fm_n[j] < fm_precisa()) {
            if (pad & (KEY_LEFT | KEY_RIGHT)) som(SX_MENU);
            if (pad & KEY_LEFT) fm_move(j, 0);
            if (pad & KEY_RIGHT) fm_move(j, 1);
            if (pad & (KEY_A | KEY_START)) {
                fm_pick[(j << 1) + fm_n[j]] = fm_cor[j];
                som(SX_PEGA);
                fm_n[j]++;
                /* o proximo cursor comeca no reserva da fase anterior */
                if (fm_n[j] == 1 && reserva[j] != NINGUEM) fm_cor[j] = reserva[j];
                fm_acerta();
            }
        }
    }
    fm_pronto = fm_todos();
    if (mudou || fm_pronto != antes) fm_ajuda();
    return 0;
}

/* marca "1P" ou "2P" em cima do integrante; coracao = ja escolhido */
void fm_marca(u16 j, u16 c, u16 certo) {
    s16 x = fm_x[c] - 7;
    if (joga(0) && joga(1)) x += j ? 11 : -13;
    letra(x, 85, j + 1);
    letra(x + 7, 85, L_P);
    if (certo) spr(x + 16, 85, TILE_HUD, ATTR_HUD, 0);
}

void formacao_desenha(void) {
    u16 c, j, k, t, a, n;
    n = fm_precisa();
    for (j = 0; j < 2; j++) {
        if (!joga(j)) continue;
        for (k = 0; k < fm_n[j]; k++) fm_marca(j, fm_pick[(j << 1) + k], 1);
        if (fm_n[j] < n && (fm_t & 16)) fm_marca(j, fm_cor[j], 0);
    }
    if (!p2_entrou && (fm_t & 32)) press_start(172, 10);
    for (c = 0; c < NBANDA; c++) {
        if (!fm_x[c]) continue;
        a = 0x30;
        if (!(fm_mascara & (1 << c))) a |= PAL_SOMBRA << 1;
        t = TILE_INIMIGO + ((c >> 1) << 6) + ((c & 1) << 3);
        for (j = 0; j < 2; j++)      /* sob o cursor: anda no lugar */
            if (joga(j) && fm_n[j] < n && fm_cor[j] == c) {
                k = (fm_t >> 3) & 3;
                qd_pedido[j] = (c << 4) + (k == 3 ? 2 : k + 1);
                t = j << 3;
                break;
            }
        spr(fm_x[c] - 15, 96, t, a, 1);
        spr(fm_x[c] - 15, 128, t + 4, a, 1);
    }
    spr_fim();
}

/* ---- despedida do Vince, no fim da fase 01 -------------------------------- */
u16 dp_t = 0;
s16 dp_x = 0;

void tela_despedida(void) {
    tela_limpa(TM_TEXTO);
    linha(2, FONTE_ROTULO, COR_DESTAQUE, "1981");
    linha(4, FONTE_TITULO, COR_BRANCO, TX("Vince says goodbye", "Vince se despede"));
    linha(8, FONTE_FINO, COR_BRANCO, TX("He leaves Martin the songbook", "Ele deixa o caderno de canções com Martin"));
    linha(10, FONTE_FINO, COR_BRANCO, TX("and goes on to start new bands", "e segue para criar novas bandas"));
    linha(25, FONTE_FINO, COR_BRANCO, TX(BT_START " Continue", BT_START " Continuar"));
    enviaQuadro(quadro_de(MARTIN, 0), 0x1000);
    enviaQuadro(quadro_de(VINCE, 0), 0);
    qd_feito[0] = VINCE << 4;
    dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
    dp_t = 0;
    dp_x = 140;
    WaitForVBlank();
    setScreenOn();
}

/* anima um quadro; devolve 1 quando o Vince ja saiu da tela */
u16 despedida_passo(void) {
    u16 q, a, k;
    a = 0x70;                           /* olhando para o Martin */
    q = VINCE << 4;
    dp_t++;
    if (dp_t < 60) {
    } else if (dp_t < 160) {            /* estende o caderno */
        q += 4;
    } else if (dp_t < 190) {
        a = 0x30;
    } else if (dp_t < 310) {            /* tchau */
        a = 0x30;
        q = (ACENO << 4) + ((dp_t >> 4) & 1);
    } else {                            /* vai embora pela direita */
        a = 0x30;
        k = (dp_t >> 3) & 3;
        q += (k == 3) ? 2 : k + 1;
        if (dp_x < 272) dp_x++;
    }
    qd_pedido[0] = q;
    if (dp_t >= 72) {                   /* o caderno passa de mao em mao */
        k = dp_t - 72;
        if (k > 88) k = 88;
        letra(134 - (k >> 2), 135 + (k >> 3), L_CADERNO);
    }
    if (dp_x < 256) {
        spr(dp_x, 112, 0, a, 1);
        spr(dp_x, 144, 4, a, 1);
    }
    spr(94, 112, TILE_INIMIGO, 0x30, 1);
    spr(94, 144, TILE_INIMIGO + 4, 0x30, 1);
    spr_fim();
    return dp_x >= 272 && dp_t > 520;
}


/* ---- despedida do Alan, no fim da fase 16 -------------------------------- */
void tela_despedida_alan(void) {
    tela_limpa(TM_TEXTO);
    linha(2, FONTE_ROTULO, COR_DESTAQUE, "1995");
    linha(4, FONTE_TITULO, COR_BRANCO, TX("Alan says goodbye", "Alan se despede"));
    linha(8, FONTE_FINO, COR_BRANCO, TX("He leaves the band the sampler", "Ele deixa o sampler para a banda"));
    linha(10, FONTE_FINO, COR_BRANCO, TX("and follows his own path in music", "e segue seu próprio caminho na música"));
    linha(25, FONTE_FINO, COR_BRANCO, TX(BT_START " Continue", BT_START " Continuar"));
    enviaQuadro(quadro_de(FLETCH, 0), 0x1000);
    enviaQuadro(quadro_de(ALAN, 0), 0);
    qd_feito[0] = ALAN << 4;
    dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
    dp_t = 0;
    dp_x = 140;
    WaitForVBlank();
    setScreenOn();
}

/* anima o Alan saindo; devolve 1 quando ja saiu da tela */
u16 despedida_passo_alan(void) {
    u16 q, a, k;
    a = 0x70;
    q = ALAN << 4;
    dp_t++;
    if (dp_t < 60) {
    } else if (dp_t < 170) {            /* entrega o sampler */
        q += 15;
    } else if (dp_t < 200) {
        a = 0x30;
    } else {                            /* vai embora pela direita */
        a = 0x30;
        k = (dp_t >> 3) & 3;
        q += (k == 3) ? 2 : k + 1;
        if (dp_x < 272) dp_x++;
    }
    qd_pedido[0] = q;
    if (dp_x < 256) {
        spr(dp_x, 112, 0, a, 1);
        spr(dp_x, 144, 4, a, 1);
    }
    spr(94, 112, TILE_INIMIGO, 0x30, 1);
    spr(94, 144, TILE_INIMIGO + 4, 0x30, 1);
    spr_fim();
    return dp_x >= 272 && dp_t > 520;
}

/* ---- Walking in My Shoes: tinta vermelha no Dave ------------------------- */
/* os seis niveis de uma vez, no comeco da fase: as divisoes gastariam meio quadro cada */
void tinta_prepara(void) {
    u16 i, c, r, g, b, w, niv;
    u8 *d = pal_tinta;
    for (niv = 0; niv < 6; niv++) {
        for (i = 0; i < 16; i++) {
            c = ((u8 *)&luta_jog_pal)[i * 2] | (((u16)((u8 *)&luta_jog_pal)[i * 2 + 1]) << 8);
            r = c & 31; g = (c >> 5) & 31; b = (c >> 10) & 31;
            r = r + ((31 - r) * niv) / 5;
            if (r > 31) r = 31;
            g = g - (g * niv) / 6;
            b = b - (b * niv) / 6;
            w = r | (g << 5) | (b << 10);
            *d++ = w & 255;
            *d++ = w >> 8;
        }
    }
    pal_vez = pal_tinta;
}

/* ---- continue: contagem de 9 a 0 ------------------------------------------ */
#define CONTINUE_DE 9
u16 cp_conta = 0;
char conta_buf[2];

void continue_conta(void) {
    conta_buf[0] = '0' + over_n;
    conta_buf[1] = 0;
    txtEscreve(cp_conta, COR_DESTAQUE, CENTRO, conta_buf);
}

void tela_fim(void);

void tela_continue(void) {
    over_t = 0;
    over_n = CONTINUE_DE;
    over_fim = 0;
    tela_limpa(TM_TEXTO);
    linha(5, FONTE_ROTULO, COR_CINZA, nome_fase(current_stage));
    linha(8, FONTE_TITULO, COR_BRANCO, "Continue?");
    cp_conta = txtCampo(0, 13, 32, FONTE_TITULO);
    continue_conta();
    linha(20, FONTE_FINO, COR_CINZA, TX("The stage restarts, audience at zero",
                                        "A fase recomeça, público do zero"));
    linha(25, FONTE_FINO, COR_BRANCO, TX(BT_START " Continue", BT_START " Continuar"));
    setScreenOn();
}

/* um quadro da contagem; devolve 1 se alguem continuou. No zero passa para o fim de jogo */
u16 continue_passo(u16 pad) {
    over_t++;
    if (pad & KEY_START) return 1;
    if (over_t < snes_fps) return 0;
    over_t = 0;
    if (over_n) {
        over_n--;
        continue_conta();
    } else {
        over_fim = 1;
        tela_fim();
    }
    return 0;
}

void tela_fim(void) {
    tela_limpa(TM_TEXTO);
    linha(11, FONTE_TITULO, COR_DESTAQUE, TX("Game over", "Fim de jogo"));
    linha(16, FONTE_FINO, COR_BRANCO, TX(BT_START " Back to title", BT_START " Voltar ao título"));
    setScreenOn();
}

void tela_completa(u8 n) {
    const StageDef *sd = &stages[n];
    tela_limpa(TM_TEXTO);
    linha(7, FONTE_ROTULO, COR_CINZA, nome_fase(n));
    linha(9, FONTE_TITULO, COR_BRANCO, (char *)sd->title);
    linha(13, FONTE_TEXTO, COR_DESTAQUE, TX("Complete!", "Completa!"));
    linha(21, FONTE_FINO, COR_BRANCO, TX(BT_START " Next stage", BT_START " Próxima fase"));
    setScreenOn();
}


#define FR_IDLE  0
#define FR_WALK1 1
#define FR_WALK2 2
#define FR_WALK3 3
#define FR_PUNCH 4
#define FR_CAIDO 5
#define FR_SOCO2 6
#define FR_CHUTE 7
#define FR_PULO  8
#define FR_VOADORA 9
#define FR_DESCIDA 10
#define FR_AGARRA 11
#define FR_JOELHO 12
#define FR_ARREM 13
#define FR_DOR   14
#define FR_AGACHA 15
/* MECANICAS-PULO */

/* ---- tipos de inimigo (desenhos em art/inimigos.py) ---- */
enum { T_FA, T_SEGURANCA, T_PAPARAZZO, T_PIRATA, T_PINTOR, T_REPORTER, T_EXECUTIVO,
       T_GANGUE, T_GANGUE2, T_MARINHEIRO, T_GRAFICO,
       T_GRABB, T_MESTRE, T_MESTRE2, T_RIXA, T_RIXA2, T_MANCHETE, T_MAO,
       /* chefes.h: pessoas, maquinas que caem e, a partir de T_SEDA, veiculos */
       T_PROJ, T_CONTADOR, T_MEGAFONE, T_PROMOTOR, T_XERIFE, T_FORTE, T_ENCAPUZ, T_INQUIS, T_LOUNGE, T_COLEC, T_CRITICO, T_PALIDO, T_LEGADO,
       T_HELI, T_AVAL, T_TELAO, T_SEDA, T_ONIBUS, T_GUINCHO, T_CARRO, NTIPOS };
/* tiros */
enum { TI_NADA, TI_FITA, TI_TINTA, TI_FOLHA, TI_MOEDA, TI_MANCHETE, TI_FLASH,
       TI_ESTRELA, TI_LACO, TI_HALTER, TI_INGRESSO, TI_REDOMA, TI_RESENHA, TI_CALC, TI_ONDAS, TI_RUIDO };

const u16 tp_corpo[NTIPOS] = { 6, 7, 8, 9, 10, 11, 12, 13, 13, 14, 15, 16, 17, 17, 18, 18, 19, 0,
                              22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 7, 16, 0, 0, 0, 0, 0, 0, 0 };
const u8 *tp_pal[NTIPOS] = { &luta_ini_pal, &luta_ini_pal, &luta_ini_pal, &pal_pirata, &pal_pintor,
    &pal_reporter, &pal_executivo, &pal_gangue, &pal_gangue2, &pal_marinheiro, &pal_grafico,
    &pal_grabb, &pal_mestre, &pal_mestre2, &pal_gangue, &pal_gangue2, &pal_manchete, &pal_mao,
    &pal_projecionista, &pal_contador, &pal_megafone, &pal_promotor, &pal_xerife, &pal_forte, &pal_encapuzado, &pal_inquisidor, &pal_lounge, &pal_colecionador, &pal_critico, &pal_palido, &pal_legado, &pal_helicoptero, &pal_avalanche, &pal_telao, &pal_sedan, &pal_onibus, &pal_guincho, &pal_desgovernado };
/* vida (os comuns ganham mais 2 por fase), passo em 1/8 de pixel, alcance do soco */
const u16 tp_hp[NTIPOS]  = { 16, 26, 18, 18, 20, 20, 24, 18, 18, 20, 22, 150, 90, 90, 100, 100, 170, 160,
                              160, 120, 130, 150, 130, 170, 60, 110, 160, 160, 150, 150, 130, 150, 160, 170, 170, 190, 180, 180 };
const u16 tp_vel[NTIPOS] = { 7, 5, 7, 7, 6, 6, 6, 8, 8, 7, 6, 7, 7, 7, 9, 9, 6, 0,
                              6, 8, 6, 7, 7, 5, 7, 8, 7, 6, 6, 7, 7, 0, 0, 0, 0, 0, 0, 0 };
const u16 tp_alc[NTIPOS] = { 24, 24, 24, 24, 24, 32, 32, 24, 24, 24, 26, 30, 26, 26, 28, 28, 28, 0,
                              26, 28, 28, 30, 28, 30, 30, 30, 30, 30, 26, 28, 30, 0, 0, 0, 0, 0, 0, 0 };
/* perto do alvo: chance de agarrar (em 8) e quadros entre ataques */
const u16 tp_agarra[NTIPOS] = { 5, 4, 2, 1, 1, 2, 5, 2, 2, 3, 2, 3, 2, 2, 3, 3, 1, 0,
                              2, 1, 1, 3, 2, 4, 2, 1, 3, 2, 1, 3, 4, 0, 0, 0, 0, 0, 0, 0 };
const u16 tp_espera[NTIPOS] = { 55, 60, 60, 60, 55, 50, 55, 42, 42, 50, 55, 45, 45, 45, 36, 36, 50, 0,
                              48, 55, 50, 45, 45, 55, 48, 42, 45, 48, 48, 45, 45, 0, 0, 0, 0, 0, 0, 0 };
/* de longe: pula quando (sorteio & mascara) == 0, e o que atira */
const u16 tp_pula[NTIPOS] = { 63, 0xFFFF, 63, 63, 127, 127, 127, 15, 15, 31, 63, 127, 63, 63, 15, 15, 31, 0,
                              127, 65535, 127, 63, 63, 65535, 63, 31, 63, 127, 63, 65535, 127, 0, 0, 0, 0, 0, 0, 0 };
const u16 tp_tiro[NTIPOS] = { 0, 0, TI_FLASH, TI_FITA, TI_TINTA, 0, 0, 0, 0, 0, 0,
                              TI_FOLHA, TI_TINTA, TI_TINTA, 0, 0, TI_MANCHETE, 0,
                              0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };

/* os tres inimigos comuns de cada fase */
const u8 fase_tipos[NSTAGES * 3] = {
    T_FA, T_SEGURANCA, T_PIRATA,
    T_PINTOR, T_REPORTER, T_SEGURANCA,
    T_EXECUTIVO, T_PAPARAZZO, T_SEGURANCA,
    T_GANGUE, T_GANGUE2, T_MARINHEIRO,
    T_PAPARAZZO, T_REPORTER, T_GRAFICO,
    T_PIRATA, T_GANGUE, T_SEGURANCA,
    T_GANGUE, T_PAPARAZZO, T_GANGUE2,
    T_SEGURANCA, T_REPORTER, T_GRAFICO,
    T_REPORTER, T_EXECUTIVO, T_PAPARAZZO,
    T_SEGURANCA, T_GANGUE, T_FA,
    T_GANGUE2, T_PIRATA, T_EXECUTIVO,
    T_GANGUE, T_GANGUE2, T_EXECUTIVO,
    T_PIRATA, T_MARINHEIRO, T_GANGUE,
    T_FA, T_PINTOR, T_MARINHEIRO,
    T_GANGUE, T_GANGUE2, T_PAPARAZZO,
    T_SEGURANCA, T_REPORTER, T_GRAFICO,
    T_EXECUTIVO, T_REPORTER, T_GANGUE,
    T_EXECUTIVO, T_PAPARAZZO, T_GRAFICO,
    T_PIRATA, T_GANGUE, T_GANGUE2,
    T_SEGURANCA, T_FA, T_PINTOR,
    T_GANGUE, T_GANGUE2, T_PIRATA,
    T_GANGUE, T_FA, T_SEGURANCA,
    T_EXECUTIVO, T_GRAFICO, T_PIRATA,
    T_GANGUE, T_GANGUE2, T_PAPARAZZO,
};
/* as 8 ondas: 1 a 3 = um dos tres tipos, 0 = fim */
#define ONDA_MAX 6
const u8 fase_ondas[NSTAGES * 48] = {
    1,1,0,0,0,0,1,1,1,0,0,0,1,2,1,0,0,0,3,1,1,3,0,0,2,1,2,0,0,0,3,2,1,3,0,0,1,1,2,1,3,0,2,3,2,3,1,0,
    1,1,0,0,0,0,1,2,1,0,0,0,2,2,1,0,0,0,3,1,1,0,0,0,1,2,3,1,0,0,2,3,2,1,0,0,1,1,1,2,3,0,3,2,1,3,1,2,
    1,1,0,0,0,0,2,1,1,0,0,0,2,2,1,0,0,0,3,1,2,1,0,0,1,1,3,1,0,0,2,3,1,2,0,0,3,3,1,1,2,0,1,2,3,1,2,1,
    1,2,0,0,0,0,1,2,1,0,0,0,3,3,1,0,0,0,2,2,1,1,0,0,3,1,2,3,0,0,1,1,2,2,0,0,3,2,3,1,2,0,1,2,1,2,3,3,
    1,1,0,0,0,0,3,1,1,0,0,0,2,3,2,0,0,0,3,3,1,0,0,0,1,2,1,3,0,0,2,2,3,3,0,0,1,3,2,1,3,0,3,2,1,3,2,3,
    1,1,0,0,0,0,1,1,1,0,0,0,1,2,1,0,0,0,3,1,1,3,0,0,2,1,2,0,0,0,3,2,1,3,0,0,1,1,2,1,3,0,2,3,2,3,1,0,
    1,1,0,0,0,0,1,2,1,0,0,0,2,2,1,0,0,0,3,1,1,0,0,0,1,2,3,1,0,0,2,3,2,1,0,0,1,1,1,2,3,0,3,2,1,3,1,2,
    1,1,0,0,0,0,2,1,1,0,0,0,2,2,1,0,0,0,3,1,2,1,0,0,1,1,3,1,0,0,2,3,1,2,0,0,3,3,1,1,2,0,1,2,3,1,2,1,
    1,2,0,0,0,0,1,2,1,0,0,0,3,3,1,0,0,0,2,2,1,1,0,0,3,1,2,3,0,0,1,1,2,2,0,0,3,2,3,1,2,0,1,2,1,2,3,3,
    1,1,0,0,0,0,1,1,1,0,0,0,1,2,1,0,0,0,3,1,1,3,0,0,2,1,2,0,0,0,3,2,1,3,0,0,1,1,2,1,3,0,2,3,2,3,1,0,
    1,1,0,0,0,0,1,2,1,0,0,0,2,2,1,0,0,0,3,1,1,0,0,0,1,2,3,1,0,0,2,3,2,1,0,0,1,1,1,2,3,0,3,2,1,3,1,2,
    1,1,0,0,0,0,2,1,1,0,0,0,2,2,1,0,0,0,3,1,2,1,0,0,1,1,3,1,0,0,2,3,1,2,0,0,3,3,1,1,2,0,1,2,3,1,2,1,
    1,2,0,0,0,0,1,2,1,0,0,0,3,3,1,0,0,0,2,2,1,1,0,0,3,1,2,3,0,0,1,1,2,2,0,0,3,2,3,1,2,0,1,2,1,2,3,3,
    1,1,0,0,0,0,3,1,1,0,0,0,2,3,2,0,0,0,3,3,1,0,0,0,1,2,1,3,0,0,2,2,3,3,0,0,1,3,2,1,3,0,3,2,1,3,2,3,
    1,1,0,0,0,0,1,1,1,0,0,0,1,2,1,0,0,0,3,1,1,3,0,0,2,1,2,0,0,0,3,2,1,3,0,0,1,1,2,1,3,0,2,3,2,3,1,0,
    1,1,0,0,0,0,1,2,1,0,0,0,2,2,1,0,0,0,3,1,1,0,0,0,1,2,3,1,0,0,2,3,2,1,0,0,1,1,1,2,3,0,3,2,1,3,1,2,
    1,1,0,0,0,0,2,1,1,0,0,0,2,2,1,0,0,0,3,1,2,1,0,0,1,1,3,1,0,0,2,3,1,2,0,0,3,3,1,1,2,0,1,2,3,1,2,1,
    1,2,0,0,0,0,1,2,1,0,0,0,3,3,1,0,0,0,2,2,1,1,0,0,3,1,2,3,0,0,1,1,2,2,0,0,3,2,3,1,2,0,1,2,1,2,3,3,
    1,1,0,0,0,0,3,1,1,0,0,0,2,3,2,0,0,0,3,3,1,0,0,0,1,2,1,3,0,0,2,2,3,3,0,0,1,3,2,1,3,0,3,2,1,3,2,3,
    1,1,0,0,0,0,1,1,1,0,0,0,1,2,1,0,0,0,3,1,1,3,0,0,2,1,2,0,0,0,3,2,1,3,0,0,1,1,2,1,3,0,2,3,2,3,1,0,
    1,1,0,0,0,0,1,2,1,0,0,0,2,2,1,0,0,0,3,1,1,0,0,0,1,2,3,1,0,0,2,3,2,1,0,0,1,1,1,2,3,0,3,2,1,3,1,2,
    1,1,0,0,0,0,2,1,1,0,0,0,2,2,1,0,0,0,3,1,2,1,0,0,1,1,3,1,0,0,2,3,1,2,0,0,3,3,1,1,2,0,1,2,3,1,2,1,
    1,2,0,0,0,0,1,2,1,0,0,0,3,3,1,0,0,0,2,2,1,1,0,0,3,1,2,3,0,0,1,1,2,2,0,0,3,2,3,1,2,0,1,2,1,2,3,3,
    1,1,0,0,0,0,3,1,1,0,0,0,2,3,2,0,0,0,3,3,1,0,0,0,1,2,1,3,0,0,2,2,3,3,0,0,1,3,2,1,3,0,3,2,1,3,2,3,
};
/* chefes (um ou dois), ajudantes que ele chama (qual dos tres tipos, quantos) */
const u8 fase_chefe[NSTAGES * 2] = {
    T_GRABB, 255,
    T_MESTRE, T_MESTRE2,
    T_MAO, 255,
    T_RIXA, T_RIXA2,
    T_MANCHETE, 255,
    T_PROJ, 255,
    T_HELI, 255,
    T_CONTADOR, 255,
    T_MEGAFONE, 255,
    T_PROMOTOR, 255,
    T_SEDA, 255,
    T_XERIFE, 255,
    T_AVAL, 255,
    T_FORTE, 255,
    T_ENCAPUZ, T_ENCAPUZ,
    T_MEGAFONE, 255,
    T_LOUNGE, 255,
    T_PALIDO, 255,
    T_GUINCHO, 255,
    T_COLEC, 255,
    T_CARRO, 255,
    T_CRITICO, 255,
    T_TELAO, 255,
    T_LEGADO, T_MAO
};
/* quem entra quando os primeiros caem: o Inquisidor (15) e o onibus da turne (16) */
u16 fila_da_fase(void) {
    if (current_stage == 14) return T_INQUIS;
    if (current_stage == 15) return T_ONIBUS;
    return 255;
}
/* desenho de 4 KB da maquina de cada fase; 0 = as figuras que os chefes atiram */
const u8 *fase_maq[NSTAGES] = {
    0, &mec_tinta, &mao_til, 0, &mec_grafica, 0, &maq_helicoptero, 0, 0, 0, &maq_sedan, 0, &maq_avalanche, 0, 0, &maq_onibus,
    0, 0, &maq_guincho, 0, &maq_desgovernado, 0, &maq_telao, &mao_til
};
const u8 fase_ajuda[NSTAGES * 2] = {
    2, 3,
    0, 0,
    1, 3,
    0, 0,
    1, 3,
    1, 2,
    2, 2,
    1, 2,
    2, 2,
    3, 2,
    1, 2,
    2, 2,
    0, 0,
    3, 2,
    0, 0,
    3, 2,
    1, 2,
    1, 2,
    2, 2,
    3, 2,
    1, 2,
    2, 2,
    3, 2,
    2, 3
};
char *chefe_nome[NSTAGES] = {
    "MR. GRABB",
    "THE PAINTERS",
    "THE BRONZE HAND",
    "RIXA BROTHERS",
    "LORD HEADLINE",
    "THE PROJECTIONIST",
    "GRABB RECORDS",
    "THE TOUR ACCOUNTANT",
    "THE MEGAPHONE",
    "THE STADIUM PROMOTER",
    "THE BLACK SEDAN",
    "THE CORRUPT SHERIFF",
    "THE NOISE AVALANCHE",
    "THE STRONGEST MAN",
    "THE INQUISITOR",
    "THE TOUR ITSELF",
    "GRABB ENTERTAINMENT",
    "THE PALE TENANT",
    "THE TOW TRUCK",
    "THE COLLECTOR",
    "THE RUNAWAY CAR",
    "THE CRITIC",
    "GRABBSTREAM",
    "GRABB LEGACY"
};
char *chefe_nome_pt[NSTAGES] = {
    "SR. GRABB",
    "OS PINTORES",
    "A MÃO DE BRONZE",
    "IRMÃOS RIXA",
    "LORDE MANCHETE",
    "O PROJECIONISTA",
    "GRAVAÇÕES GRABB",
    "O CONTADOR DA TURNÊ",
    "O MEGAFONE",
    "O PROMOTOR DO ESTÁDIO",
    "O SEDÃ PRETO",
    "O XERIFE CORRUPTO",
    "A AVALANCHE DE RUÍDO",
    "O HOMEM MAIS FORTE",
    "O INQUISIDOR",
    "A PRÓPRIA TURNÊ",
    "GRABB ENTRETENIMENTO",
    "O INQUILINO PÁLIDO",
    "O GUINCHO",
    "O COLECIONADOR",
    "O CARRO DESGOVERNADO",
    "O CRÍTICO",
    "GRABBSTREAM",
    "GRABB LEGACY"
};

u16 on_i = 0;        /* proximo inimigo em fase_ondas[] */
u16 on_n = 0;        /* quantos ainda faltam entrar */
u16 on_t = 0;        /* espera ate o proximo */
u16 on_lado = 0;     /* alterna os lados da tela */
u16 chefe_on = 0;    /* 1 = lutando com o chefe, 2 = chefe derrotado */
u16 chefe_hp = 0, chefe_max = 1;
u16 chefe_px = 0;    /* pixels cheios da barra (0 a 128) */

/* ---- bloco B1: plano duplo, devocao, publico, fas encantados ----
   A altura do chao fica fora do Fighter para nao mudar o tamanho do struct
   (o testador le lut[] com passo fixo). chao_f em 1/8 de pixel, como z. */
#define Y_BURACO 162          /* so o fundo da rua tem buraco; a calcada da frente e segura */
#define ESCADA   32
#define Z_ALTO   256          /* 32 px */
#define Y_PLATO  183          /* MECANICAS-PLAT2: fundo do palco; y maior = rua na frente */
#define DEV_MAX  4
#define PUB_FA   200
#define TILE_DIAM    419      /* losango cheio; +1 vazio */
#define TILE_CORACAO 421
#define ATTR_BARRA (0x30 | (PAL_EXTRA << 1))
s16 chao_f[5];
s16 segx[5], segy[5];
u16 devocao[2];
u16 publico = 0;
u16 prov_t[2];
s16 cor_x[4], cor_y[4];
u16 cor_t[4];
u16 cor_vivo = 0;              /* quadros ate o ultimo coracao sumir */
u16 cp_pub;
u16 pub_visto = 0xFFFF;
u16 pub_idioma = 0xFFFF;
char pub_buf[16];
/* 2 plataformas por fase; as escadas sao ESCADA px de cada lado. Igual a art/cenarios.py */
const s16 plat_x0[NSTAGES * 2] = {
    360, 2000, 400, 2040, 340, 1980, 420, 2080, 380, 1920, 440, 1980, 360, 2060, 420, 1900, 480, 2040, 340, 2120, 400, 1960, 460, 2080, 360, 2020, 420, 1840, 380, 2040, 440, 2140, 360, 1960, 400, 2080, 480, 1880, 420, 2020, 340, 2100, 380, 1940, 460, 2060, 400, 1980
};
const s16 plat_x1[NSTAGES * 2] = {
    520, 2160, 560, 2200, 500, 2140, 580, 2240, 540, 2080, 600, 2140, 520, 2220, 580, 2060, 640, 2200, 500, 2280, 560, 2120, 620, 2240, 520, 2180, 580, 2000, 540, 2200, 600, 2300, 520, 2120, 560, 2240, 640, 2040, 580, 2180, 500, 2260, 540, 2100, 620, 2220, 560, 2140
};
const s16 bur_x0[NSTAGES] = {
    1380, 1320, 1460, 1280, 1540, 1320, 1420, 1280, 1500, 1360, 1260, 1440, 1340, 1520, 1300, 1400, 1280, 1460, 1360, 1520, 1300, 1420, 1280, 1480
};
const s16 bur_x1[NSTAGES] = {
    1428, 1368, 1508, 1328, 1588, 1368, 1468, 1328, 1548, 1408, 1308, 1488, 1388, 1568, 1348, 1448, 1328, 1508, 1408, 1568, 1348, 1468, 1328, 1528
};

void dev_sobe(u16 j);
void publico_sobe(u16 n);
void encanta(Fighter *f);
void chao_anda(Fighter *f, s16 ox, s16 oy);
void chao_pousou(Fighter *f);
void chao_assenta(Fighter *f);
void provoca(Fighter *f);
u16 borda_arrem(Fighter *f, Fighter *p, u16 esq);
u16 empurra(Fighter *e);
s16 chao_em(s16 x);
u16 no_buraco(s16 x, s16 y);
void ordena(void);
s16 pl_ini[2], bu_ini;         /* limites dos palcos (com as escadas) e do buraco */
u16 pl_larg[2], bu_larg;
s16 perto_bu = 0;            /* y a partir do qual nao ha buraco (0 = fase sem buraco) */
u16 ord_n, ord_o[5], ord_y[5];
u16 voador = 0xFFFF;           /* tipo de inimigo que flutua nesta fase */
u8 sobe[5];                   /* pulando com CIMA apertado: tenta subir no palco pela frente */
s16 chao_em_xy(s16 x, s16 y);
s16 piso(Fighter *f);          /* o mesmo, contando os fardos da esteira (mecanicas.h) */
u16 esteira_leva(s16 dx);      /* bit k = lut[k] saiu de cima; bit 15 = alguem em cima */
void sombra(s16 x, s16 y);

/* limites da fase: a camera rola na horizontal e trava em cada onda ate os inimigos
   serem derrotados */
#define FLOOR_TOP    150
#define FLOOR_BOTTOM 190
#define XMIN 8
#define XMAX 216
#define WORLD_W    3072
#define SCREEN_W   256
#define CAM_MAX    (WORLD_W - SCREEN_W)


u16 wave = 0;         /* onda atual (NUM_WAVES - 1 = chefe) */
u16 wave_lock = 0;    /* 1 = camera travada ate limpar a onda */
#define NUM_WAVES 9   /* 8 ondas e o chefe */
#define ONDA_INICIO 200   /* onde comeca a primeira onda e a distancia entre elas */
#define ONDA_PASSO  330
s16 gatilho = ONDA_INICIO;
s16 lock_x = 0;       /* limite direito do jogador durante o lock */
u8 formation_drawn = 0;  /* 1 = tela de formacao ja desenhada */

/* ==== motor de luta =======================================================
   Jogadores e inimigos usam as mesmas funcoes: o jogador manda pelo controle e
   o inimigo por um "controle" montado em ia(). Alturas (z, vz) e velocidades
   (voa) em 1/8 de pixel. */
#define PAD_ATAQUE (KEY_A | KEY_Y)
#define PAD_PULO   KEY_B
#define PAD_DIR    (KEY_LEFT | KEY_RIGHT | KEY_UP | KEY_DOWN)

/* tipos de golpe (bits) */
#define DERRUBA 1     /* joga no chao */
#define FURA    2     /* segue um combo: vale mesmo com a vitima piscando */
#define VOLTA   4     /* acerta dos dois lados */

/* golpe em andamento */
#define G_SOCO  0
#define G_SOCO2 1
#define G_FINAL 2
#define G_ARMA  3

/* planos do inimigo */
#define PL_NADA    0
#define PL_AGARRAR 1
#define PL_COMBO   2

/* Mao de Bronze (chefe da fase 03): etapas, em plano */
#define MAO_PAIRA 0
#define MAO_CAI   1
#define MAO_CHAO  2      /* so aqui leva dano */
#define MAO_SOBE  3
#define MAO_MORTA 4
#define MAO_ALTO  480    /* 60 px */
/* etapas dos veiculos (chefes.h): MAO_CHAO = parado, MAO_MORTA = quebrou */
#define VE_AVISA   5     /* fora da tela, aponta a faixa por onde vem */
#define VE_PASSA   6
#define VE_EMPURRA 7     /* carro desgovernado: vem devagar, de re, e leva dano */

#define DIST_AGARRA 18    /* encostou: agarra */
#define DIST_PRESO  20    /* distancia entre quem segura e quem esta preso */
#define GRAVIDADE   2
#define IMPULSO     36    /* pulo de 43 px, 36 quadros no ar */
#define FUGA        6     /* apertos de botao para escapar de um agarrao */
#define TEMPO_DOR   18

#define COMBO_INIMIGO 3   /* 2 socos e o chute */
#define GOLPES_PRESO  3   /* golpes no inimigo agarrado ate ele cair */

u16 semente = 0x2A5D;
u16 rnd(void) {
    if (semente & 1) semente = (semente >> 1) ^ 0xB400;
    else semente >>= 1;
    return semente;
}

u16 dist(s16 a, s16 b);            /* |a - b|, em gfx/rapido.asm */

/* ---- objetos no chao ---- */
#define OB_NADA     0
#define OB_COPO     1
#define OB_CHA      2
#define OB_FRUTAS   3
#define OB_ROSA     4
#define OB_PEDESTAL 5
#define USOS_ARMA   10
#define MAXOBJ      8
typedef struct {
    s16 x, y;
    u16 tipo;
    u16 usos;        /* pedestal: golpes que ainda aguenta */
    s16 alto;        /* piso em que esta (palco, escada ou rua), como chao_f */
} Objeto;
Objeto objs[MAXOBJ];
u16 objs_n = 0;      /* quantos objetos ha em objs[] */
Objeto *arma_chao;   /* pedestal no chao que esta na tela (0 = nenhum) */

const u16 ob_cura[5] = { 0, 1, 2, 3, 5 };     /* coracoes que cada item devolve */
#define OB_FASE 10
const s16 ob_x[OB_FASE] = { 130, 340, 640, 930, 1210, 1500, 1790, 2090, 2390, 2660 };
u16 ob_prox = 0;     /* proximo objeto da fase a aparecer */
const u16 ob_fase[NSTAGES * OB_FASE] = {
    OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_COPO, OB_FRUTAS, OB_PEDESTAL, OB_CHA, OB_COPO, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA,
    OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_COPO, OB_FRUTAS, OB_PEDESTAL, OB_CHA, OB_COPO, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA,
    OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_COPO, OB_FRUTAS, OB_PEDESTAL, OB_CHA, OB_COPO, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA,
    OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_COPO, OB_FRUTAS, OB_PEDESTAL, OB_CHA, OB_COPO, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_PEDESTAL, OB_CHA, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS,
    OB_COPO, OB_PEDESTAL, OB_CHA, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_FRUTAS,
    OB_CHA, OB_PEDESTAL, OB_COPO, OB_CHA, OB_PEDESTAL, OB_FRUTAS, OB_COPO, OB_PEDESTAL, OB_CHA, OB_ROSA,
};

void obj_novo(u16 tipo, s16 x, s16 y, u16 usos) {
    Objeto *o = objs;
    u16 k;
    for (k = 0; k < MAXOBJ; k++) {
        if (o->tipo == OB_NADA) {
            if (no_buraco(x, y)) y = Y_BURACO;      /* ao alcance de quem esta na beira */
            o->tipo = tipo; o->x = x; o->y = y; o->usos = usos;
            o->alto = chao_em_xy(x, y);
            objs_n++;
            return;
        }
        o++;
    }
}

void objs_limpa(void) {
    u16 k;
    Objeto *o = objs;
    for (k = 0; k < MAXOBJ; k++) { o->tipo = OB_NADA; o++; }
    objs_n = 0;
    ob_prox = 0;
}

/* poe no chao os objetos que a camera alcancou, tira os que ficaram para tras e
   acha um pedestal para os inimigos */
void objs_passo(void) {
    Objeto *o = objs;
    u16 k;
    s16 x, y;
    if (ftipo == TP_ESC) return;
    if (ob_prox < OB_FASE) {
        x = ob_x[ob_prox];
        if (x < camx + 270) {
            y = (ob_prox & 1) ? 162 : 184;
            if (current_stage == 4) y = 178;   /* plano unico: na linha dos jogadores */
            obj_novo(ob_fase[current_stage * OB_FASE + ob_prox], x, y, USOS_ARMA);
            ob_prox++;
        }
    }
    arma_chao = 0;
    for (k = objs_n; k; ) {
        if (o->tipo != OB_NADA) {
            k--;
            x = o->x - camx;
            if (x < -40) { o->tipo = OB_NADA; objs_n--; }
            else if (o->tipo == OB_PEDESTAL && x > 0 && x < 224) arma_chao = o;
        }
        o++;
    }
}

/* ---- efeitos sonoros ------------------------------------------------------------
   Dois canais: um golpe (ou item, pulo, menu...) e uma voz podem soar juntos. Cada quadro toca no maximo um
   golpe (o mais forte pedido) e uma voz. Os sons e tabelas vem de tools/gera_sfx.py. */
u16 som_ped = 0;               /* golpe pedido neste quadro (SX_... + 1) */
u16 voz_ped = 0;               /* voz pedida neste quadro (integrante + 1) */
u16 som_t = 0;                 /* quadros que faltam do golpe e da voz */
u16 voz_t = 0;
u16 som_n = 0;                 /* conjunto de sons carregado (sx_nivel) */
u16 som_vez = 0;               /* alterna os dois socos */
u16 som_pegou = 0;             /* o ultimo golpe acertou alguem que apanha (fa nao conta) */
u16 som_caiu = 0;              /* ... e derrubou um inimigo */
u16 voz_de[2] = { NINGUEM, NINGUEM };   /* integrantes com a voz na memoria */

void som(u16 n) {
    if (n >= som_ped) som_ped = n + 1;
}

/* som de um golpe que pegou em f */
void som_golpe(Fighter *f, u16 cai) {
    som_pegou = 1;
    if (cai) {
        som(SX_FORTE);
        if (f->inimigo) som_caiu = 1;
    } else if (f->inimigo == 0) {
        som(SX_INIMIGO);
    } else {
        som_vez ^= 1;
        if (som_vez) som(SX_SOCO1);
        else som(SX_SOCO2);
    }
}

/* quem o jogador 2 assume se entrar no meio da fase sem ninguem nos bastidores */
u16 outro_integrante(void) {
    u16 c;
    for (c = 0; c < NBANDA; c++)
        if ((elenco[current_stage] & (1 << c)) && c != pers[0]) return c;
    return pers[0];
}

void voz_poe(u16 c) {
    if (c == NINGUEM) return;
    if (voz_de[0] == c) return;
    if (voz_de[0] == NINGUEM) { voz_de[0] = c; return; }
    if (voz_de[1] == NINGUEM) voz_de[1] = c;
}

/* entrega ao chip de som os pedidos na fila (o spcFlush do SDK trava: volta com rts de uma
   rotina que termina em rtl). Cada quadro leva um ou mais pedidos. */
void som_entrega(void) {
    u16 i;
    for (i = 0; i < 4; i++) {
        WaitForVBlank();
        spcProcess();
    }
}

/* depois da musica (spcLoad) e antes do spcPlay: os golpes */
void som_golpes(u16 musica) {
    u16 k, b;
    som_n = sx_nivel[musica];
    spcSetBank((u8 *)&SFX_BANCO);
    b = sx_base[som_n];
    for (k = 0; k < sx_qtd[som_n]; k++) spcLoadEffect(sx_fonte[b + k]);
    spcSetBank((u8 *)&SOUNDBANK__0);
}

/* no comeco da fase, com a musica tocando: as vozes de quem esta nela. O driver para uns
   centesimos de segundo enquanto recebe cada uma; a tela esta apagada nessa hora. */
void som_vozes(void) {
    u16 k, b;
    som_ped = 0; voz_ped = 0; som_t = 0; voz_t = 0;
    voz_de[0] = NINGUEM;
    voz_de[1] = NINGUEM;
    if (joga(0)) voz_poe(pers[0]);
    if (joga(1)) voz_poe(pers[1]);
    if (joga(0)) voz_poe(reserva[0]);
    if (joga(1)) voz_poe(reserva[1]);
    if (p2_entrou == 0) voz_poe(outro_integrante());
    som_entrega();
    spcSetBank((u8 *)&SFX_BANCO);
    b = sx_voz[som_n];
    for (k = 0; k < 2; k++)
        if (voz_de[k] != NINGUEM) spcLoadEffect(sx_fonte[b + voz_de[k]]);
    spcSetBank((u8 *)&SOUNDBANK__0);
}

/* uma vez por quadro de luta: toca o que foi pedido */
void som_passo(void) {
    u16 n, k, ocupado;
    if (som_t) som_t--;
    if (voz_t) voz_t--;
    if (som_ped) {
        n = som_ped - 1;
        k = som_n * SX_TIPOS + n;
        ocupado = 0;
        if (voz_t) ocupado = som_t;       /* um terceiro som cortaria a voz */
        if (sx_mapa[k] == SX_NADA) ocupado = 99;
        /* falta pouco para o canal vagar: espera (o baque logo depois do grito) */
        if (ocupado == 0 || ocupado > 8) som_ped = 0;
        if (ocupado == 0) {
            spcEffect(sx_tom[k], sx_mapa[k], sx_vol[n]);
            som_t = sx_dur[k];
        }
    }
    if (voz_ped) {
        n = voz_ped - 1;
        voz_ped = 0;
        for (k = 0; k < 2; k++) {
            if (voz_de[k] == n) {
                if (voz_t) som_t = sx_vdur[som_n];      /* duas vozes: os dois canais ocupados */
                spcEffect(2, sx_qtd[som_n] + k, SX_VOZ_VOL);
                voz_t = sx_vdur[som_n];
                break;
            }
        }
    }
}

/* nos menus: toca e deixa soar antes de a tela trocar de musica */
void som_agora(u16 n, u16 quadros) {
    som_ped = 0; som_t = 0; voz_t = 0;
    som(n);
    som_passo();
    while (quadros) {
        spcProcess();
        WaitForVBlank();
        quadros--;
    }
}

/* ---- faisca do golpe ---- */
s16 fx_x[2] = { 0, 0 };
s16 fx_y[2] = { 0, 0 };
u16 fx_t[2] = { 0, 0 };
u16 fx_n = 0;
/* mecanicas.h: o que o motor precisa saber das fases 02 a 05 */
#define MP_ALT 228               /* altura dos fardos da esteira; nao pode ser multiplo de 8 (os degraus das escadas sao) */
u16 aviso_n = 0, aviso_t = 0;    /* texto na linha do nome do chefe */
u16 aud = 0;                     /* audicao: 0 = nao houve, 1 = tocando, 2 = feita */
u16 tinta_cor[2], tinta_t[2];
u16 leva[5];                     /* item que o executivo roubou */
u16 paz = 0, paz_t = 0, paz_px = 0;      /* gangues: 1 = brigando entre si, 2 = fizeram as pazes */
u16 mp_on;                       /* fase 05: fardo de jornal na esteira */
s16 mp_x;
u16 acao_t[5];       /* chefes.h: quadros ate a proxima acao do chefe */
u16 preso_t[2];      /* jogador dentro da redoma do Colecionador */
u16 laco_t = 0, laco_j = 0;      /* jogador puxado pelo laco do Xerife */
Fighter *laco_e = 0;
u16 chefe_fila = 255;            /* chefe que ainda vai entrar */
u16 dorme[5];        /* quadros parado (palmas do Fletch, balada do Martin) */

void faisca(Fighter *f) {
    fx_x[fx_n] = f->x + 8;
    fx_y[fx_n] = f->y - 50 - ((f->z + chao_f[f->n]) >> 3);
    fx_t[fx_n] = 8;
    fx_n ^= 1;
}

/* ---- basico ---- */
void muda(Fighter *f, u16 estado, u16 quadro) {
    f->state = estado;
    f->frame = quadro;
    f->t = 0;
}

void fighter_reset(Fighter *f, s16 x, s16 y, u16 hflip) {
    f->x = x; f->y = y;
    f->z = 0; f->vz = 0; f->voa = 0; f->vdir = 0; f->resto = 0;
    muda(f, FS_IDLE, FR_IDLE);
    f->hflip = hflip;
    f->hp = CORACOES; f->inv = 0; f->active = 1; f->passo = 0; f->espera = 30;
    f->plano = PL_NADA; f->chefe = 0;
    f->golpe = 0; f->combo = 0; f->janela = 0; f->fila = 0; f->bateu = 0;
    f->arma = 0; f->lancado = 0; f->mash = 0;
    f->tipo = 0; f->pal = PAL_INIMIGO; f->lento = 0; f->tonto = 0; f->hp_max = 1;
    f->par = 0;
    chao_f[f->n] = 0;
    segx[f->n] = x;
    segy[f->n] = y;
}

u16 velocidade(Fighter *f) {
    if (f->inimigo) return tp_vel[f->tipo];
    if (f->lento) return at_passo[pers[f->n]] >> 1;
    if (tinta_cor[f->n]) {                 /* fase 02: amarelo corre, azul arrasta */
        if (tinta_cor[f->n] == 1) return at_passo[pers[f->n]] + (at_passo[pers[f->n]] >> 1);
        if (tinta_cor[f->n] == 2) return at_passo[pers[f->n]] >> 1;
    }
    return at_passo[pers[f->n]];
}

/* dano de um golpe: jogador pela forca do integrante; inimigo tira um coracao */
u16 dano(Fighter *f, u16 mais) {
    Fighter *d;
    u16 k;
    if (f->inimigo) {
        if (f->tipo == T_RIXA || f->tipo == T_RIXA2) {   /* os gemeos so machucam juntos */
            d = enemies;
            for (k = 0; k < MAXE; k++) {
                if (d != f && d->active && d->chefe && dist(d->x, f->x) > 100) return 0;
                d++;
            }
        }
        return 1;
    }
    k = at_forca[pers[f->n]] + mais;
    if (f->n < 2 && furia_t[f->n]) k = k << 1;
    if (tinta_cor[f->n] == 3) k += k >> 1;      /* tinta vermelha */
    return k;
}

/* socos do combo: metade da forca, para o inimigo inteiro aguentar ate o chute */
u16 dano_soco(Fighter *f) {
    if (f->inimigo) return 1;
    if (tinta_cor[f->n] == 3) return at_forca[pers[f->n]];
    return (at_forca[pers[f->n]] + 1) >> 1;
}

/* nao deixa sair da tela (jogador) ou do mundo (inimigo) */
void prende(Fighter *f) {
    s16 a, b;
    if (f->inimigo) {
        if ((u16)(f->x - 8) < WORLD_W - 24) return;
        a = 8;
        b = WORLD_W - 16;
    } else {
        a = camx + XMIN;
        b = camx + XMAX;
        if (wave_lock && ftipo != TP_ESC && b > lock_x) b = lock_x;
        if (b > WORLD_W - 16) b = WORLD_W - 16;
    }
    if (f->x < a) f->x = a;
    if (f->x > b) f->x = b;
}

/* move no ar; devolve 1 quando toca o chao */
u16 fisica(Fighter *f) {
    u16 d;
    u16 g = GRAVIDADE;
    if (f->inimigo == 0) {
        if (current_stage == 22) g = 1;                                       /* Marte: baixa gravidade */
        else if (current_stage == 19 && pers[f->n] == MARTIN && f->vz < 0) g = 1;  /* asas: planar */
    }
    f->vz -= g;
    f->z += f->vz;
    if (f->voa) {
        d = f->resto + f->voa;
        f->resto = d & 7;
        d >>= 3;
        if (f->vdir) f->x -= d; else f->x += d;
        prende(f);
    }
    if (sobe[f->n]) {                  /* da rua para o palco: so quando os pes ja passaram do tampo */
        s16 nt = chao_em(f->x);
        if (nt == 0 && current_stage == 4) { if (mp_on && dist(f->x, mp_x) < 30) nt = MP_ALT; }
        if (nt > 0 && f->z + chao_f[f->n] >= nt && f->y > Y_PLATO - 6) f->y--;
    }
    {
        s16 nf = piso(f);
        if (nf != chao_f[f->n]) {
            s16 h = f->z + chao_f[f->n];   /* altura no mundo */
            f->z = h - nf;
            if (f->z < 0) f->z = 0;
            chao_f[f->n] = nf;
        }
    }
    if (f->z > 0) return 0;
    f->z = 0;
    f->vz = 0;
    f->voa = 0;
    sobe[f->n] = 0;
    return 1;
}

/* desfaz o agarrao, seja f quem segura ou quem esta preso */
void solto(Fighter *f) {
    f->par = 0;
    if (f->state == FS_PRESO || f->state == FS_AGARRA || f->state == FS_JOELHO) {
        muda(f, FS_IDLE, FR_IDLE);
        f->espera = 30;
        f->plano = PL_NADA;
    }
}
void solta(Fighter *f) {
    Fighter *p = f->par;
    if (p == 0) return;
    solto(p);
    solto(f);
}

/* f cai no chao voando para o lado dir (1 = esquerda) */
void derruba(Fighter *f, u16 dir, u16 voa, s16 vz) {
    solta(f);
    if (f->arma) {
        obj_novo(OB_PEDESTAL, f->x, f->y, f->arma);
        f->arma = 0;
    }
    muda(f, FS_KDOWN, FR_IDLE);
    f->vdir = dir;
    f->voa = voa;
    f->vz = vz;
    if (f->z < 8) f->z = 8;
    f->combo = 0;
    f->lancado = 0;
}

u16 especial(Fighter *f);
u16 chefe_esquiva(Fighter *f);
void larga_roubo(Fighter *f);
u16 briga_soco(Fighter *f);
u16 de_gangue(Fighter *f);
void tinge(u16 j, u16 c);
void poca_poe(s16 x, s16 y, u16 c);
void paz_onda(void);
u16 chefe_dano(Fighter *f, u16 dmg);
u16 maq_larg(Fighter *f);
void chefe_acao(Fighter *f);
Fighter *entra(u16 tipo, u16 pal, u16 esq);

/* aplica um golpe em f; devolve 1 se pegou */
u16 fighter_hit(Fighter *f, u16 dmg, u16 dir, u16 tipo) {
    u16 cai;
    if (!f->active) return 0;
    if (f->inimigo && f->tipo == T_FA) {             /* fa se encanta, nao se fere */
        if (f->state != FS_DANCA) encanta(f);
        return 1;
    }
    if (f->state == FS_MAO) {             /* so quando esta no chao */
        if (f->plano != MAO_CHAO && f->plano != VE_EMPURRA) return 0;
        if (f->inv) return 0;
        f->inv = 8;
        f->hp -= dmg;
        faisca(f);
        som_golpe(f, 0);
        if (f->hp <= 0) { f->hp = 0; f->plano = MAO_MORTA; f->t = 0; }
        return 1;
    }
    if (f->state == FS_KDOWN) return 0;
    if (f->state == FS_GETUP) return 0;
    if (f->inimigo && f->chefe) {
        if (chefe_esquiva(f)) return 0;
        dmg = chefe_dano(f, dmg);
    }
    if (f->state == FS_ESPECIAL) return 0;
    if (f->inv) {
        if ((tipo & FURA) == 0) return 0;
        if (f->state != FS_HURT && f->state != FS_PRESO) return 0;
    }
    if (f->inimigo) {
        if (leva[f->n]) larga_roubo(f);
        if (paz == 1 && de_gangue(f)) { paz = 0; paz_px = 0; aviso_n = 0; }     /* agora e com o jogador */
        if (paz == 2 && de_gangue(f)) return 0;
    }
    f->hp -= dmg;
    if (f->hp < 0) f->hp = 0;
    if (f->chefe == 0) dorme[f->n] = 0;      /* o chefe sem folego continua assim */
    faisca(f);
    cai = tipo & DERRUBA;
    if (f->hp == 0) cai = 1;
    if (f->hp == 0 && f->inimigo && current_stage == 22 && f->tipo == T_GRAFICO && (rnd() & 1)) {
        Fighter *ec = entra(T_GRAFICO, f->pal, 0);      /* bot de comentarios se duplica */
        if (ec) { ec->hp = 3; ec->x = f->x + 18; ec->chefe = 0; }
    }
    if (f->z) cai = 1;
    som_golpe(f, cai);
    /* quadros sem levar dano depois de um golpe (so os jogadores) */
    if (f->inimigo == 0) f->inv = (f->n < 2 && furia_t[f->n]) ? (at_defesa[pers[f->n]] >> 1) : at_defesa[pers[f->n]];
    if (cai) {
        derruba(f, dir, 16, 20);
        if (current_stage == 14 && f->inimigo) {        /* o bloco de encapuzados se desfaz */
            Fighter *eb = enemies;
            u16 kb;
            for (kb = 0; kb < MAXE; kb++) {
                if (eb != f && eb->active && eb->tipo == f->tipo) eb->tonto = 120;
                eb++;
            }
        }
        return 1;
    }
    if (f->state == FS_PRESO) return 1;      /* continua preso */
    if (f->chefe && (rnd() & 7) == 0) {      /* chefe: as vezes revida girando */
        if (especial(f)) return 1;
    }
    if (f->tipo == T_FORTE && f->inimigo && dorme[f->n] == 0) return 1;      /* nem se mexe */
    solta(f);                                /* apanhou: larga quem segurava */
    muda(f, FS_HURT, FR_DOR);
    /* o inimigo nao recua, senao sairia do alcance antes do chute */
    if (f->inimigo == 0) {
        if (dir) f->x -= 4; else f->x += 4;
        prende(f);
    }
    return 1;
}

/* golpe de f em todos os adversarios ao alcance; devolve quantos acertou.
   frente = centro do golpe, alc = meia largura */
u16 golpeia(Fighter *f, s16 frente, u16 alc, u16 dmg, u16 tipo) {
    Fighter *d;
    u16 k, n, m, dir, prof;
    s16 hx = f->x;
    if (paz == 1 && f->inimigo) { if (de_gangue(f)) return briga_soco(f); }
    if (f->hflip) hx -= frente; else hx += frente;
    dir = f->hflip;
    prof = (tipo & VOLTA) ? 20 : 13;
    n = 0;
    if (f->inimigo) { d = lut; k = 2; }
    else { d = enemies; k = MAXE; }
    while (k) {
        if (d->active) {
            m = (d->state == FS_MAO) ? maq_larg(d) : 0;      /* a mao e larga */
            if (dist(chao_f[d->n], chao_f[f->n]) <= 160 &&          /* mesmo nivel */
                dist(d->x, hx) < alc + m && dist(d->y, f->y) < prof + (m ? 16 : 0) && dist(d->z, f->z) < 288) {
                if (tipo & VOLTA) dir = (d->x < f->x) ? 1 : 0;
                n += fighter_hit(d, dmg, dir, tipo);
            }
        }
        d++;
        k--;
    }
    return n;
}

/* ---- golpes ---- */
u16 alcance(Fighter *f) {
    if (f->inimigo) return tp_alc[f->tipo];
    return at_alcance[pers[f->n]];
}

/* o combo so avanca quando o golpe anterior acertou */
void comeca_soco(Fighter *f) {
    u16 max = COMBO_INIMIGO;
    f->fila = 0;
    if (f->inimigo == 0) max = at_combo[pers[f->n]];
    if (f->arma && !(current_stage == 15 && f->inimigo == 0 && pers[f->n] == DAVE)) {
        f->golpe = G_ARMA;
        muda(f, FS_PUNCH, FR_PUNCH);
    } else if (f->combo + 1 >= max) {
        f->golpe = G_FINAL;
        muda(f, FS_PUNCH, FR_CHUTE);
    } else if (f->combo & 1) {
        f->golpe = G_SOCO2;
        muda(f, FS_PUNCH, FR_SOCO2);
    } else {
        f->golpe = G_SOCO;
        muda(f, FS_PUNCH, FR_PUNCH);
    }
}

/* o ultimo golpe do combo: o do Dave gira o pedestal e pega dos dois lados */
u16 golpe_final(Fighter *f, u16 a) {
    if (f->inimigo == 0 && pers[f->n] == DAVE)
        return golpeia(f, 6, a + 12, dano(f, 3), DERRUBA | FURA | VOLTA);
    return golpeia(f, 20, a + 4, dano(f, 3), DERRUBA | FURA);
}

/* o quadro em que o golpe acerta */
void soco_acerta(Fighter *f) {
    u16 n, a;
    a = alcance(f);
    som_pegou = 0;
    som_caiu = 0;
    if (f->golpe == G_ARMA) {
        n = golpeia(f, 32, a + 10, dano(f, 4), DERRUBA);
        if (n) f->arma--;          /* quebra depois de alguns golpes */
        else if (f->inimigo == 0) som(SX_AR);
        return;
    }
    if (f->golpe == G_FINAL)
        n = golpe_final(f, a);
    else if (f->inimigo && f->golpe == G_SOCO2)
        n = golpeia(f, 20, a + 4, 0, FURA);    /* meio do combo: so prende */
    else
        n = golpeia(f, 20, a, dano_soco(f), 0);
    if (n == 0 && f->inimigo == 0) som(SX_AR);      /* golpe no vazio */
    if (n == 0 || f->golpe == G_FINAL)
        f->combo = 0;
    else {
        f->combo++;
        f->janela = 40;
    }
    if (n && f->inimigo == 0) {
        dev_sobe(f->n);
        /* ultimo golpe da sequencia, ou o soco que derrubou: o grito do integrante */
        if (f->golpe == G_FINAL && som_pegou) som_caiu = 1;
        if (som_caiu) voz_ped = pers[f->n] + 1;
    }
}

void pula(Fighter *f, u16 held) {
    solta(f);
    muda(f, FS_JUMP, FR_PULO);
    f->z = 8;
    f->vz = (current_stage == 22 && f->inimigo == 0) ? 30 : IMPULSO;
    f->voa = 0;
    f->bateu = 0;
    f->combo = 0;
    if (f->inimigo == 0) som(SX_PULA);
    sobe[f->n] = 0;
    if ((held & KEY_UP) && f->inimigo == 0) sobe[f->n] = 1;
    if (held & KEY_LEFT)  { f->vdir = 1; f->hflip = 1; f->voa = velocidade(f) + 5; }
    if (held & KEY_RIGHT) { f->vdir = 0; f->hflip = 0; f->voa = velocidade(f) + 5; }
}

/* especial: gira e derruba quem estiver em volta. Gasta um losango de Devocao;
   sem Devocao, custa um coracao, e por isso nao sai no ultimo. Devolve 1 se saiu. */
u16 especial(Fighter *f) {
    if (f->inimigo) {
        if (f->hp < 8) return 0;
    } else if (devocao[f->n] == 0 && f->hp < 2) return 0;
    solta(f);
    muda(f, FS_ESPECIAL, FR_CHUTE);
    som(SX_ESPECIAL);
    f->z = 0; f->vz = 0; f->voa = 0;
    f->bateu = 0;
    f->combo = 0;
    f->vdir = f->hflip;
    return 1;
}

/* pega o que estiver embaixo do lutador; inimigo so quer arma */
u16 pega(Fighter *f) {
    Objeto *o = objs;
    u16 k;
    for (k = objs_n; k; ) {
        if (o->tipo == OB_NADA) { o++; continue; }
        k--;
        if (dist(o->x, f->x) < 20 && dist(o->y, f->y) < 12 && dist(o->alto, chao_f[f->n]) <= 160) {
            if (o->tipo == OB_PEDESTAL) {
                if (f->arma == 0) {
                    f->arma = o->usos;
                    o->tipo = OB_NADA;
                    objs_n--;
                    if (f->inimigo == 0) som(SX_PEGA);
                    muda(f, FS_PEGA, FR_AGACHA);
                    return 1;
                }
            } else if (f->inimigo == 0) {
                f->hp += ob_cura[o->tipo];
                if (f->hp > CORACOES) f->hp = CORACOES;
                if (o->tipo == OB_ROSA) devocao[f->n] = DEV_MAX;
                o->tipo = OB_NADA;
                objs_n--;
                som(SX_PEGA);
                muda(f, FS_PEGA, FR_AGACHA);
                return 1;
            }
        }
        o++;
    }
    return 0;
}

/* ---- agarrao ---- */
void tenta_agarrar(Fighter *f, u16 esq) {
    Fighter *d;
    u16 k;
    s16 dx;
    if ((framecnt ^ f->n) & 1) return;     /* cada um tenta a cada dois quadros, alternados */
    if (f->arma) return;
    if (f->inimigo) {
        if (f->plano != PL_AGARRAR) return;
        d = lut; k = 2;
    } else { d = enemies; k = MAXE; }
    while (k) {
        /* so quem esta em pe, sem piscar e fora de outro agarrao */
        if (d->active && d->state <= FS_HURT && d->inv == 0 && d->par == 0) {
            dx = d->x - f->x;
            if (esq) dx = -dx;
            if (dx >= 0 && dx < DIST_AGARRA && dist(d->y, f->y) < 7 &&
                dist(chao_f[d->n] + d->z, chao_f[f->n] + f->z) < 80) {
                f->par = d;
                d->par = f;
                f->mash = 0;
                d->mash = 0;
                f->plano = PL_NADA;
                f->combo = 0;
                d->combo = 0;
                muda(f, FS_AGARRA, FR_AGARRA);
                muda(d, FS_PRESO, FR_DOR);
                return;
            }
        }
        d++;
        k--;
    }
}

void arremessa(Fighter *f, u16 esq) {
    Fighter *p = f->par;
    u16 dmg;
    if (p == 0) return;
    if (p->inimigo && p->tipo == T_FA) {   /* fa nunca e arremessado: vira autografo */
        encanta(p);
        if (f->inimigo == 0) dev_sobe(f->n);
        muda(f, FS_ARREM, FR_ARREM);
        return;
    }
    if (f->inimigo && f->tipo == T_FA) { solta(f); return; }   /* o abraco do fa nao joga ninguem */
    dmg = dano(f, 4);
    if (f->inimigo == 0 && pers[f->n] == FLETCH && (p->tipo == T_EXECUTIVO || p->chefe))
        dmg = dmg << 1;                    /* contrato rasgado */
    f->hflip = esq;
    if (p->inimigo && borda_arrem(f, p, esq)) {
        /* da borda ou para o buraco: sai da luta na hora */
        derruba(p, esq, 36, 24);
        chao_f[p->n] = 0;
        p->z = Z_ALTO + 64;
        p->hp = 0;
        p->lancado = 2;
        p->hflip = esq ^ 1;
        muda(f, FS_ARREM, FR_ARREM);
        faisca(p);
        som(SX_SOCO2);
        if (f->inimigo == 0) dev_sobe(f->n);
        publico_sobe(40);
        return;
    }
    derruba(p, esq, 30, 22);       /* desfaz o agarrao */
    p->z = 192;                    /* sai da altura dos bracos */
    if (borda_arrem(f, p, esq)) {  /* jogador caindo do alto */
        chao_f[p->n] = 0;
        p->z = Z_ALTO + 48;
    }
    p->hflip = esq ^ 1;
    p->hp -= dmg;
    if (p->hp < 0) p->hp = 0;
    if (p->inimigo) p->lancado = 1;   /* derruba os colegas no caminho */
    muda(f, FS_ARREM, FR_ARREM);
    faisca(p);
    som(SX_SOCO2);
    if (f->inimigo == 0) dev_sobe(f->n);
}

/* inimigo arremessado atropela os outros */
void atropela(Fighter *f) {
    Fighter *d = enemies;
    u16 k;
    for (k = 0; k < MAXE; k++) {
        if (d != f && d->active) {
            if (dist(d->x, f->x) < 24 && dist(d->y, f->y) < 16)
                fighter_hit(d, 6, f->vdir, DERRUBA);
        }
        d++;
    }
}

/* acabou a vida */
void morre(Fighter *f) {
    u16 j, k;
    if (f->inimigo) {
        f->active = 0;
        if (f->chefe) return;
        publico_sobe(20);
        k = rnd() & 15;
        if (current_stage == 1 && f->tipo == T_PINTOR) poca_poe(f->x, f->y, 1 + ((k & 3) == 3 ? 0 : (k & 3)));   /* derrama o balde */
        if (current_stage == 2 && k > 11) k = 0;      /* mais itens para disputar */
        if (k < 3) obj_novo(OB_COPO, f->x, f->y, 0);
        else if (k < 5) obj_novo(OB_PEDESTAL, f->x, f->y, USOS_ARMA);
        return;
    }
    j = f->n;
    if (vidas[j]) vidas[j]--;
    if (vidas[j]) {
        muda(f, FS_IDLE, FR_IDLE);
        f->hp = CORACOES;
        f->inv = 120;              /* 2 segundos piscando, sem levar dano */
        return;
    }
    f->active = 0;
    /* o parceiro segue sozinho e passa a revezar com quem saiu */
    if (joga(j ^ 1) && reserva[j ^ 1] == NINGUEM) {
        reserva[j ^ 1] = pers[j];
        res_hp[j ^ 1] = 3;
        res_t[j ^ 1] = 0;
    }
    reserva[j] = NINGUEM;
}

/* ---- plano duplo, devocao, fas ---- */
void dev_sobe(u16 j) {
    u16 n = 1;
    if (j > 1) return;
    if (current_stage == 5 && pers[j] == telao_c) n = 2;   /* telao projeta o rosto do jogador */
    while (n--) { if (devocao[j] < DEV_MAX) devocao[j]++; }
}

void publico_sobe(u16 n) {
    if (publico >= 65000) return;
    if (n > 65000 - publico) publico = 65000;
    else publico += n;
}

void coracao_poe(s16 x, s16 y) {
    u16 k;
    for (k = 0; k < 4; k++) {
        if (cor_t[k] == 0) {
            cor_x[k] = x;
            cor_y[k] = y;
            cor_t[k] = 28;
            cor_vivo = 28;
            return;
        }
    }
}

/* chao_em, chao_em_xy e no_buraco estao em gfx/rapido.asm e usam os limites da fase,
   guardados aqui uma vez, no comeco dela */
void fase_limites(void) {
    u16 i, b;
    ftipo = fase_tipo[current_stage];
    b = current_stage;
    b = b << 1;
    for (i = 0; i < 2; i++) {
        pl_ini[i] = plat_x0[b + i] - ESCADA;
        pl_larg[i] = plat_x1[b + i] + ESCADA - pl_ini[i];
        if (ftipo == TP_BU || ftipo == TP_RUSH || ftipo == TP_ESC) pl_larg[i] = 0;
    }
    voador = 0xFFFF;
    if (current_stage == 22) voador = T_EXECUTIVO;       /* drone */
    if (current_stage == 14) voador = T_PAPARAZZO;       /* passaro */
    bu_ini = bur_x0[current_stage];
    bu_larg = 0;
    if (ftipo == TP_PD || ftipo == TP_AUTO || ftipo == TP_FIM) bu_larg = bur_x1[current_stage] - bu_ini;
    perto_bu = bu_larg ? Y_BURACO : 0;
}

/* ---- minijogo de ritmo: bonus Afinacao (fase 19) e duelo de danca (22) ---- */
void rit_prompt(void) {
    char *nome;
    if (rit_feito) {
        rit_buf[0] = '0' + rit_ok; rit_buf[1] = '/'; rit_buf[2] = '8'; rit_buf[3] = 0;
        txtEscreve(cp_a, COR_DESTAQUE, CENTRO, rit_buf);
        if (rit_tipo == RIT_AFINACAO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("Bonus audience added!", "Bônus de público somado!"));
        else if (rit_tipo == RIT_TEMPO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("The sun rises! Time leaves.", "O sol nasce! O Tempo vai embora."));
        else if (rit_ok >= 4)
            linha(15, FONTE_FINO, COR_BRANCO, TX("The Critic applauds!", "O Crítico aplaude!"));
        else
            linha(15, FONTE_FINO, COR_BRANCO, TX("The Critic yawns... START to retry", "O Crítico bocejou... START para tentar de novo"));
    } else {
        if (rit_seq[rit_idx] == 0) nome = TX("LEFT", "ESQ");
        else if (rit_seq[rit_idx] == 1) nome = TX("RIGHT", "DIR");
        else if (rit_seq[rit_idx] == 2) nome = "A";
        else nome = "B";
        /* os mesmos dois campos a cada compasso: criar outros encheria a memoria de texto */
        txtEscreve(cp_a, COR_DESTAQUE, CENTRO, nome);
        rit_buf[0] = '0' + (rit_idx + 1); rit_buf[1] = '/'; rit_buf[2] = '8'; rit_buf[3] = 0;
        txtEscreve(cp_b, COR_BRANCO, CENTRO, rit_buf);
    }
}

void rit_desenha(void) {
    tela_limpa(TM_TEXTO);
    if (rit_tipo == RIT_AFINACAO) {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("BONUS - TUNING", "BÔNUS - AFINAÇÃO"));
        linha(4, FONTE_TITULO, COR_BRANCO, TX("Tune the rhythm", "Afine no ritmo"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Press the right button on each beat", "Aperte o botão certo em cada compasso"));
    } else if (rit_tipo == RIT_TEMPO) {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("THE GAME AGAINST TIME", "A PARTIDA CONTRA O TEMPO"));
        linha(4, FONTE_TITULO, COR_BRANCO, TX("Play until dawn", "Jogue até o amanhecer"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Keep the rhythm, move by move", "Siga o ritmo, jogada a jogada"));
    } else {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("DANCE DUEL", "DUELO DE DANÇA"));
        linha(4, FONTE_TITULO, COR_BRANCO, TX("Beat the Critic", "Vença o Crítico"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Follow the rhythm and dance", "Siga o ritmo e dance"));
    }
    linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Continue", BT_START " Continuar"));
    cp_a = txtCampo(0, 12, 32, FONTE_TITULO);
    cp_b = txtCampo(0, 16, 32, FONTE_FINO);
    rit_prompt();
    setScreenOn();
}

void rit_comeca(u8 tipo) {
    u16 i;
    rit_tipo = tipo;
    rit_idx = 0; rit_ok = 0; rit_t = 0; rit_feito = 0;
    for (i = 0; i < 8; i++) rit_seq[i] = rnd() & 3;
    rit_desenha();
}

/* um quadro do minijogo; devolve 1 quando terminou (START na tela do resultado) */
u16 rit_passo(u16 pad) {
    u16 bate, tecla;
    if (rit_feito) {
        if (pad & KEY_START) {
            if (rit_tipo == RIT_DANCA && rit_ok < 4) { rit_comeca(RIT_DANCA); return 0; }
            return 1;
        }
        return 0;
    }
    bate = (rit_tipo == RIT_AFINACAO) ? 32 : 42;   /* ~127 e ~93 BPM a 60 Hz */
    if (pad & (KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B)) {
        tecla = 255;
        if (pad & KEY_LEFT) tecla = 0;
        else if (pad & KEY_RIGHT) tecla = 1;
        else if (pad & KEY_A) tecla = 2;
        else if (pad & KEY_B) tecla = 3;
        if (rit_t < bate * 7 / 10) {
            if (tecla == rit_seq[rit_idx]) rit_ok++;
            rit_idx++;
            rit_t = 0;
            if (rit_idx >= 8) {
                rit_feito = 1;
                publico_sobe(rit_ok * 400 + (rit_ok == 8 ? 2000 : 0));
                rit_desenha();
                return 0;
            }
            rit_prompt();
            return 0;
        }
    }
    rit_t++;
    if (rit_t >= bate) {
        rit_idx++;
        rit_t = 0;
        if (rit_idx >= 8) {
            rit_feito = 1;
            publico_sobe(rit_ok * 400 + (rit_ok == 8 ? 2000 : 0));
            rit_desenha();
        } else {
            rit_prompt();
        }
    }
    return 0;
}

void encanta(Fighter *f) {
    if (f->inimigo == 0 || f->tipo != T_FA) return;
    if (f->state == FS_DANCA) return;
    solta(f);
    muda(f, FS_DANCA, FR_WALK1);
    som(SX_AUTOG);
    f->hp = 1;
    f->combo = 0;
    chao_f[f->n] = 0;
    coracao_poe(f->x, f->y - 52);
    if (current_stage == 13) circo_fas++;
    if (current_stage == 21 && (pers[0] == DAVE || (player2.active && pers[1] == DAVE)))
        publico_sobe(PUB_FA * 2);                        /* Rebolado do Dave */
    else
        publico_sobe(PUB_FA);
}

void abismo(Fighter *f) {
    if (f->inimigo && f->tipo == T_FA) return;
    if (f->state == FS_DANCA) return;
    if (f->inimigo) {
        solta(f);
        f->active = 0;
        publico_sobe(40);
        return;
    }
    if (f->hp > 0) f->hp -= 1;
    solta(f);
    f->x = segx[f->n];
    f->y = segy[f->n];
    f->z = 0;
    f->vz = 0;
    f->voa = 0;
    chao_f[f->n] = chao_em_xy(f->x, f->y);
    f->inv = 90;
    muda(f, FS_IDLE, FR_IDLE);
    if (f->hp <= 0) morre(f);
}

void caiu_alto(Fighter *f, s16 drop) {
    chao_f[f->n] = chao_em_xy(f->x, f->y);
    derruba(f, f->hflip, 8, 10);
    f->z = drop;
    if (f->inimigo == 0 && f->inv < 24) f->inv = 24;
}

void seguro_marca(Fighter *f) {
    s16 x;
    if (f->inimigo) return;
    if (f->z) return;
    if (f->state > FS_WALK) return;
    x = f->x;
    if (f->y < Y_BURACO && x + 28 >= bur_x0[current_stage] && x < bur_x1[current_stage] + 28) return;
    segx[f->n] = f->x;
    segy[f->n] = f->y;
}

void chao_assenta(Fighter *f) {
    if (f->state == FS_MAO) return;
    chao_f[f->n] = piso(f);
    if (f->inimigo && f->tipo == T_FA) {
        if (no_buraco(f->x, f->y)) f->y = Y_BURACO;
        return;
    }
    if (no_buraco(f->x, f->y) && chao_f[f->n] < 64) abismo(f);
}

void chao_pousou(Fighter *f) {
    s16 novo, velho;
    if (f->state == FS_MAO) return;
    if (f->inimigo && f->tipo == T_FA && no_buraco(f->x, f->y)) { f->y = Y_BURACO; return; }
    velho = chao_f[f->n];
    novo = piso(f);
    if (velho >= 192 && novo == 0) { caiu_alto(f, velho); return; }
    chao_f[f->n] = novo;
    if (no_buraco(f->x, f->y) && novo == 0) abismo(f);
    else seguro_marca(f);
}

void chao_anda(Fighter *f, s16 ox, s16 oy) {
    s16 novo, velho;
    if (f->state == FS_MAO || f->state == FS_DANCA) return;
    if (f->inimigo && f->tipo == T_FA && no_buraco(f->x, f->y)) {
        f->x = ox;
        f->y = oy;
        return;
    }
    velho = chao_f[f->n];
    novo = piso(f);
    if (novo == velho && f->y >= perto_bu) {   /* o caso comum: piso igual e longe do buraco */
        if (f->inimigo == 0 && f->z == 0) { segx[f->n] = f->x; segy[f->n] = f->y; }
        return;
    }
    if (f->z == 0 && velho >= 192 && novo == 0 && f->state <= FS_WALK) {
        if (f->y > Y_PLATO || velho == MP_ALT) {          /* saiu pela frente do palco: cai ate o chao */
            chao_f[f->n] = 0;
            f->z = velho;
            f->vz = 0;
            f->voa = 0;
            f->state = FS_JUMP;
            f->frame = FR_DESCIDA;
            f->t = 0;
            f->bateu = 0;
            return;
        }
        caiu_alto(f, velho);
        return;
    }
    chao_f[f->n] = novo;
    if (f->z == 0 && no_buraco(f->x, f->y) && novo < 64) abismo(f);
    else seguro_marca(f);
}

u16 empurra(Fighter *e) {
    u16 i, b;
    s16 a, d, x;
    x = e->x;
    if (e->y < Y_BURACO) {
        a = bur_x0[current_stage];
        d = bur_x1[current_stage];
        if (x >= a - 40 && x < a) return KEY_RIGHT;
        if (x >= d && x < d + 40) return KEY_LEFT;
    }
    if (chao_f[e->n] >= 192) {
        b = current_stage;
        b = b << 1;
        for (i = 0; i < 2; i++) {
            a = plat_x0[b + i];
            d = plat_x1[b + i];
            if (x >= a && x < d) {
                if (x - a < d - x) return KEY_LEFT;
                return KEY_RIGHT;
            }
        }
    }
    return 0;
}

u16 borda_arrem(Fighter *f, Fighter *p, u16 esq) {
    s16 x;
    x = p->x;
    if (esq) x -= 40;
    else x += 40;
    if (p->y < Y_BURACO && x >= bur_x0[current_stage] && x < bur_x1[current_stage]) return 1;
    if (chao_f[f->n] >= 192 && chao_em(x) < 48) return 1;
    return 0;
}

void provoca_extra(Fighter *f);
void provoca(Fighter *f) {
    Fighter *e;
    u16 k;
    if (f->inimigo) return;
    if (current_stage == 15 && pers[f->n] == DAVE) return;   /* RUSH/Montreal: Dave sem voz */
    if (prov_t[f->n]) return;
    prov_t[f->n] = 45;
    if (current_stage == 8) shake_t = 16;                    /* megafones: a tela treme */
    muda(f, FS_PALCO, FR_IDLE);
    dev_sobe(f->n);
    provoca_extra(f);
    if (current_stage == 17) {                      /* Home: a Balada acende as arandelas */
        u16 q;
        for (q = 0; q < 3; q++)
            if (!quartos[q] && dist(f->x, lamp_x[q]) < 80) {
                quartos[q] = 1; quartos_acesos++;
                publico_sobe(1000);
                coracao_poe(lamp_x[q], 120);
            }
    }
    {
        u16 raio = (pers[f->n] == DAVE || pers[f->n] == VINCE) ? 130 : 90;     /* rebolado e dancinha */
        if (current_stage == 7 && pers[f->n] == MARTIN) {
            raio = 180;                                 /* Balada do Martin: raio dobrado */
            if (joga(1 - f->n)) dev_sobe(1 - f->n);     /* e enche a Devocao do parceiro */
        }
        if (current_stage == 8) raio = 140;             /* megafones de Strangelove */
        e = enemies;
        for (k = 0; k < MAXE; k++) {
            if (e->active && e->tipo == T_FA && e->state != FS_DANCA) {
                if (dist(e->x, f->x) < raio && dist(e->y, f->y) < 30) {
                    encanta(e);
                    dev_sobe(f->n);
                }
            }
            e++;
        }
    }
}

void desenha_coracoes(void) {
    u16 k;
    s16 x;
    if (cor_vivo == 0) return;
    cor_vivo--;
    for (k = 0; k < 4; k++) {
        if (cor_t[k]) {
            cor_t[k]--;
            cor_y[k]--;
            x = cor_x[k] - camx;
            if (x > -8 && x < SCREEN_W) spr(x, cor_y[k] - ((ftipo == TP_ESC) ? camy : 0), TILE_CORACAO, ATTR_BARRA, 0);
        }
    }
}

void losangos(s16 x, s16 y, u16 n) {
    u16 k, t;
    for (k = 0; k < DEV_MAX; k++) {
        t = TILE_DIAM;
        if (k >= n) t = TILE_DIAM + 1;
        spr(x, y, t, ATTR_BARRA, 0);
        x += 8;
    }
}

/* ---- tiros dos inimigos ---- */
#define MAXTIRO 6
typedef struct {
    s16 x, y, z, vz;     /* z e vz em 1/8 de pixel, como nos lutadores */
    s16 vy;              /* linhas a cada 4 quadros (leque) */
    u16 vel, vdir;       /* velocidade em 1/8 de pixel; 1 = para a esquerda */
    u16 resto;
    u16 tipo;
    u16 t;
    u16 reto;            /* 1 = vai em linha reta; 0 = cai */
    u16 fig;             /* tile da figura de 16x16 */
    u16 ev;              /* tiros_move: 1 = perto de um jogador, 2 = acabou */
} Tiro;
Tiro tiros[MAXTIRO];
u16 tiros_n = 0;     /* quantos ha no ar */

/* os que vao em linha reta; os outros caem */
u16 tiro_reto(u16 tipo) {
    if (tipo == TI_FOLHA || tipo == TI_MANCHETE || tipo == TI_ESTRELA || tipo == TI_LACO) return 1;
    return tipo == TI_INGRESSO || tipo == TI_RESENHA || tipo == TI_ONDAS;
}

/* o que cada tiro faz com quem ele acertou */
void tiro_efeito(Tiro *o, Fighter *p) {
    u16 tp = o->tipo;
    if (tp == TI_TINTA) {
        if (current_stage == 1) tinge(p->n, ((o->fig - 268) >> 4) + 1);
        else p->lento = 180;
    }
    else if (tp == TI_FOLHA && current_stage == 16) p->lento = 150;       /* preso ao contrato */
    else if (tp == TI_RESENHA) { if (devocao[p->n]) devocao[p->n]--; }
    else if (tp == TI_ONDAS) {
        p->tonto = 50;
        if (o->vdir) p->x -= 20; else p->x += 20;
        prende(p);
    } else if (tp == TI_REDOMA) { preso_t[p->n] = 110; p->inv = 0; }
    else if (tp == TI_LACO) {
        Fighter *e = enemies;
        u16 k;
        for (k = 0; k < MAXE; k++) {
            if (e->active && e->tipo == T_XERIFE) { laco_e = e; laco_j = p->n; laco_t = 60; }
            e++;
        }
    }
}

void tiros_limpa(void) {
    u16 k;
    for (k = 0; k < MAXTIRO; k++) tiros[k].tipo = TI_NADA;
    tiros_n = 0;
}

u16 tiro_reto(u16 tipo);
Tiro *tiro_novo(u16 tipo, s16 x, s16 y, u16 esq) {
    Tiro *o = tiros;
    u16 k;
    for (k = 0; k < MAXTIRO; k++) {
        if (o->tipo == TI_NADA) {
            o->tipo = tipo; o->x = x; o->y = y; o->vdir = esq;
            o->resto = 0; o->t = 0; o->vz = 0; o->vy = 0;
            o->reto = tiro_reto(tipo);
            if (tipo == TI_TINTA && current_stage == 1) {      /* fase 02: amarela, azul ou vermelha */
                k = (rnd() >> 6) & 3;      /* os bits de baixo ja decidiram o tiro */
                if (k == 3) k = framecnt & 1;
                o->fig = 268 + (k << 4);
            } else if (tipo == TI_RUIDO) o->fig = 442;              /* TILE_NOTA, golpes.h */
            else if (tipo >= TI_ESTRELA) o->fig = 256 + ((tipo - TI_ESTRELA) << 2);     /* TILE_FX, chefes.h */
            else o->fig = TILE_TIRO + ((tipo - 1) << 2);
            tiros_n++;
            if (tipo == TI_FOLHA)         { o->z = 224; o->vel = 22; }
            else if (tipo == TI_MANCHETE) { o->z = 32;  o->vel = 20; }   /* rente ao chao: da para pular */
            else if (tipo == TI_MOEDA)    { o->z = 800; o->vel = 0; }
            else if (tipo >= TI_ESTRELA && o->reto) { o->z = 224; o->vel = (tipo == TI_ONDAS) ? 24 : 30; }
            else if (tipo == TI_HALTER)   { o->z = 480; o->vel = 20; o->vz = 14; }
            else { o->z = 240; o->vel = 20; o->vz = 18; }               /* em arco */
            return o;
        }
        o++;
    }
    return 0;
}

/* anda todos e marca em ev os que precisam de atencao (gfx/rapido.asm; Tiro = 26 bytes, MAXTIRO = 6) */
u16 tiros_move(void);

void tiros_passo(void) {
    Tiro *o = tiros;
    Fighter *p;
    u16 k, j, d, tp;
    if (tiros_n == 0) return;
    if (tiros_move() == 0) return;
    for (k = 0; k < MAXTIRO; k++) {
        tp = o->tipo;
        if (tp && o->ev) {
            d = (tp == TI_MANCHETE) ? 22 : 15;
            p = lut;
            for (j = (o->ev & 1) ? 0 : 2; j < 2; j++) {
                if (p->active && dist(p->x, o->x) < d && dist(p->y, o->y) < 11) {
                    s16 z = p->z + chao_f[j];
                    if (z < o->z + 112 && o->z < z + 448) {
                        if (fighter_hit(p, (tp == TI_REDOMA || tp == TI_LACO) ? 0 : 1, o->vdir, tp == TI_HALTER ? DERRUBA : 0)) {
                            tiro_efeito(o, p);
                            o->ev |= 2;
                        }
                    }
                }
                p++;
            }
            if (o->ev & 2) {
                if (tp == TI_HALTER) { shake_t = 6; som(SX_FORTE); }
                if (tp == TI_TINTA && current_stage == 1 && o->z <= 0) poca_poe(o->x, o->y, ((o->fig - 268) >> 4) + 1);
                o->tipo = TI_NADA;
                tiros_n--;
            }
        }
        o++;
    }
}

/* flash do paparazzo: quem estiver na frente fica com o direcional trocado */
void flash(Fighter *f) {
    Fighter *p = lut;
    u16 j;
    faisca(f);
    for (j = 0; j < 2; j++) {
        if (p->active && p->inv == 0 && p->state < FS_KDOWN) {
            if (dist(p->x, f->x) < 100 && dist(p->y, f->y) < 18) {
                if ((p->x < f->x) == (f->hflip != 0)) { p->tonto = 90; faisca(p); }
            }
        }
        p++;
    }
}

#include "golpes.h"

/* ---- tempo de cada estado ---- */
void fighter_statemachine(Fighter *f) {
    Fighter *p;
    u16 st, n;
    if (f->inv) f->inv--;
    if (f->janela) {
        f->janela--;
        if (f->janela == 0) f->combo = 0;
    }
    st = f->state;
    if (st <= FS_WALK) return;
    if (st == FS_KDOWN) {
        if (f->z) {
            u16 lan;
            lan = f->lancado;
            if (lan) atropela(f);
            if (fisica(f)) {
                f->lancado = 0;
                f->t = 0;
                if (lan == 2) { f->active = 0; return; }
                som(SX_QUEDA);
                chao_assenta(f);
            }
            return;
        }
        f->t++;
        if (f->hp == 0) {
            if (f->t > 50) morre(f);
        } else if (f->t > 36) muda(f, FS_GETUP, FR_AGACHA);
        return;
    }
    f->t++;
    if (st == FS_PUNCH) {
        if (f->t == 3) soco_acerta(f);
        n = (f->golpe >= G_FINAL) ? 18 : 12;
        if (f->inimigo == 0) {
            u16 c = pers[f->n];
            if (f->golpe == G_FINAL) {
                if (c == DAVE && (f->t == 6 || f->t == 12)) f->hflip ^= 1;
                if (c == FLETCH && f->t < 9) desliza(f, f->hflip, 2);      /* o ariete */
            } else if (c == ALAN && f->golpe < G_FINAL) n = 8;             /* baquetas */
        }
        if (f->t > n) {
            muda(f, FS_IDLE, FR_IDLE);
            if (f->fila && f->combo) comeca_soco(f);
        }
    } else if (st == FS_HURT) {
        if (f->t > TEMPO_DOR) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_JUMP || st == FS_JCHUTE || st == FS_JBAIXO) {
        if (st == FS_JUMP && f->vz < 0 && f->frame == FR_PULO) f->frame = FR_DESCIDA;
        if (f->bateu == 0) {
            n = 0;
            if (st == FS_JCHUTE) n = golpeia(f, 18, 24, dano(f, 2), DERRUBA);
            if (st == FS_JBAIXO) n = golpeia(f, 4, 24, dano(f, 1), 0);
            if (n) f->bateu = 1;
        }
        if (fisica(f)) {                  /* amortece a queda */
            if (st == FS_JBAIXO && f->inimigo == 0 && pers[f->n] == DAVE) {
                muda(f, FS_PROPRIO, FR_AGACHA);      /* joelhada: continua deslizando */
                f->golpe = G_DESLIZA;
                f->vdir = f->hflip;
                f->bateu = 0;
                chao_pousou(f);
                return;
            }
            muda(f, FS_PEGA, FR_AGACHA);
            f->t = 6;
            chao_pousou(f);
        }
    } else if (st == FS_AGARRA || st == FS_JOELHO) {
        p = f->par;
        if (p == 0 || p->state != FS_PRESO) {
            solta(f);
            muda(f, FS_IDLE, FR_IDLE);
            return;
        }
        p->x = f->x;
        if (f->hflip) p->x -= DIST_PRESO; else p->x += DIST_PRESO;
        p->y = f->y;
        p->hflip = f->hflip ^ 1;
        if (st == FS_JOELHO) {
            if (f->t == 4) {              /* o terceiro golpe derruba */
                f->mash++;
                n = FURA;
                if (f->mash >= GOLPES_PRESO) n = FURA | DERRUBA;
                som_caiu = 0;
                if (fighter_hit(p, dano(f, 0), f->hflip, n) && f->inimigo == 0) {
                    dev_sobe(f->n);
                    if (som_caiu) voz_ped = pers[f->n] + 1;
                }
                if (f->par == 0) muda(f, FS_ARREM, FR_JOELHO);   /* caiu: termina o golpe */
            } else if (f->t > 14) muda(f, FS_AGARRA, FR_AGARRA);
        } else if (f->t > 100) solta(f);
    } else if (st == FS_PRESO) {
        if (f->par == 0) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_PROPRIO || st == FS_PALCO) {
        proprio_passo(f);
    } else if (st == FS_CHEFE) {
        chefe_acao(f);
    } else if (st == FS_ESPECIAL) {
        if (f->inimigo == 0) { especial_passo(f); return; }
        if ((f->t & 3) == 0) f->hflip ^= 1;
        if ((f->t & 7) == 4) {
            n = golpeia(f, 0, 48, dano(f, 5), DERRUBA | VOLTA);
            if (n && f->bateu == 0) {     /* so gasta se acertar */
                f->bateu = 1;
                if (f->chefe == 0) f->hp -= 4;
            }
        }
        if (f->t > 32) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_ARREM) {
        if (f->t > 16) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_TIRO) {
        if (f->t == 10) {
            if (tp_tiro[f->tipo] == TI_FLASH) flash(f);
            else if (tp_tiro[f->tipo]) tiro_novo(tp_tiro[f->tipo], f->hflip ? f->x - 16 : f->x + 16, f->y, f->hflip);
            else if (current_stage == 22 && f->tipo == T_EXECUTIVO) flash(f);   /* drone projeta tela */
        } else if (f->t > 26) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_PEGA) {
        if (f->t > 10) muda(f, FS_IDLE, FR_IDLE);
    } else if (st == FS_GETUP) {
        if (f->t > 14) {
            muda(f, FS_IDLE, FR_IDLE);
            if (f->inimigo == 0) f->inv = 45;
            else if (f->chefe) f->inv = 20;
        }
    } else if (st == FS_DANCA) {
        f->frame = FR_WALK1 + ((f->t >> 3) & 1);
        if ((f->t & 4) == 0) f->hflip = 0;
        else f->hflip = 1;
        if (f->x < camx + 128) f->x -= 2;
        else f->x += 2;
        if ((f->t & 7) == 0) coracao_poe(f->x, f->y - 56);
        if (f->t > 70 || f->x < camx - 40 || f->x > camx + SCREEN_W + 24) f->active = 0;
    }
}

/* caminhada: passo, meio, passo, meio */
const u8 passos[4] = { FR_WALK1, FR_WALK2, FR_WALK3, FR_WALK2 };
void anda(Fighter *f) {
    if (f->state != FS_WALK) { f->state = FS_WALK; f->t = 0; }
    f->t++;
    if (f->t >= 8) {
        f->t = 0;
        f->passo = (f->passo + 1) & 3;
    }
    f->frame = passos[f->passo];
}

/* comandos; pad = apertado agora, held = segurado */
void fighter_input(Fighter *f, u16 pad, u16 held) {
    Fighter *p;
    u16 st, v;
    s16 ox, oy;
    if (!f->active) return;
    if (f->inimigo == 0 && prov_t[f->n]) prov_t[f->n]--;
    if (f->lento) f->lento--;
    if (f->tonto) {
        f->tonto--;
        if (held & (KEY_LEFT | KEY_RIGHT)) held ^= (KEY_LEFT | KEY_RIGHT);
    }
    st = f->state;
    if (st > FS_WALK) {
        if (st == FS_JUMP && (held & KEY_UP) && f->inimigo == 0) sobe[f->n] = 1;
        if (st == FS_PUNCH && (held & PAD_ATAQUE) && f->inimigo == 0 && pers[f->n] == VINCE)
            f->fila = 1;                  /* loop: repete enquanto segura */
        if (pad == 0) return;
        if (st == FS_PUNCH) {
            /* ataque e depois pulo, quase juntos: especial */
            if (pad & PAD_PULO) { if (f->t < 6) especial(f); }
            else if (pad & PAD_ATAQUE) f->fila = 1;
        } else if (st == FS_JUMP) {
            if (pad & PAD_ATAQUE) {
                if (f->t < 6 && (held & PAD_PULO)) { if (especial(f)) return; }
                f->bateu = 0;
                if (f->inimigo == 0) som(SX_AR);
                if (held & KEY_DOWN) muda(f, FS_JBAIXO, FR_DESCIDA);
                else muda(f, FS_JCHUTE, FR_VOADORA);
            }
        } else if (st == FS_AGARRA) {
            if ((pad & PAD_ATAQUE) && (pad & PAD_PULO)) { if (especial(f)) return; }
            if (pad & PAD_ATAQUE) {
                if (held & KEY_LEFT) arremessa(f, 1);
                else if (held & KEY_RIGHT) arremessa(f, 0);
                else if (held & (KEY_UP | KEY_DOWN)) arremessa(f, f->hflip);
                else muda(f, FS_JOELHO, FR_JOELHO);
            } else if (pad & PAD_PULO) pula(f, held);
        } else if (st == FS_PRESO) {
            f->mash++;                    /* apertar botoes: escapa */
            if (f->mash >= FUGA) {
                p = f->par;
                solta(f);
                f->inv = 40;
                if (p) muda(p, FS_HURT, FR_DOR);
            }
        }
        return;
    }

    if (pad & (PAD_ATAQUE | PAD_PULO)) {
        if ((pad & PAD_ATAQUE) && (pad & PAD_PULO)) { if (especial(f)) return; }
        if (pad & PAD_PULO) { pula(f, held); return; }
        if (held & KEY_LEFT) f->hflip = 1;
        if (held & KEY_RIGHT) f->hflip = 0;
        if (pega(f)) return;
        comeca_soco(f);
        return;
    }

    if ((pad & KEY_X) && f->inimigo == 0) { if (proprio(f)) return; }

    /* L ou R: provocacao de palco */
    if ((pad & (KEY_L | KEY_R)) && f->inimigo == 0 && prov_t[f->n] == 0) { provoca(f); return; }
    if ((held & PAD_DIR) == 0) {
        f->state = FS_IDLE;
        f->frame = FR_IDLE;
        f->t = 0;
        return;
    }
    /* o resto do passo fica para o proximo quadro */
    v = f->resto + velocidade(f);
    f->resto = v & 7;
    v >>= 3;
    ox = f->x;
    oy = f->y;
    if (held & KEY_LEFT)  { f->x -= v; f->hflip = 1; }
    if (held & KEY_RIGHT) { f->x += v; f->hflip = 0; }
    if (held & KEY_UP)    f->y -= v;
    if (held & KEY_DOWN)  f->y += v;
    prende(f);
    {
        s16 ft = FLOOR_TOP, fb = FLOOR_BOTTOM;
        if (ftipo == TP_ESC) { ft += camy; fb += camy; }
        if (f->y < ft) f->y = ft;
        if (f->y > fb) f->y = fb;
    }
    if (f->z == 0 && chao_f[f->n] == 0 && oy > Y_PLATO && f->y <= Y_PLATO && chao_em(f->x) > 0)
        f->y = oy;                     /* parede da plataforma: nao sobe por tras dela */
    anda(f);
    if (held & (KEY_LEFT | KEY_RIGHT)) tenta_agarrar(f, f->hflip);
    chao_anda(f, ox, oy);
}

/* ---- inimigos: monta o controle (ia_pad, ia_held) ---- */
u16 ia_pad = 0;
u16 ia_held = 0;
u16 ia_dir[MAXE];

/* anda ate (x, y) */
void ia_vai(Fighter *e, s16 x, s16 y) {
    s16 d = x - e->x;
    if (d > 2) ia_held |= KEY_RIGHT;
    if (d < -2) ia_held |= KEY_LEFT;
    d = y - e->y;
    if (d > 2) ia_held |= KEY_DOWN;
    if (d < -2) ia_held |= KEY_UP;
}

/* jogador ativo mais proximo */
Fighter *alvo(Fighter *e) {
    if (player2.active) {
        if (player.active == 0) return &player2;
        if (dist(player2.x, e->x) < dist(player.x, e->x)) return &player2;
    }
    return &player;
}

/* foge do alvo; devolve 0 se ja esta no canto da tela */
u16 ia_foge(Fighter *e, u16 lado) {
    s16 x = e->x - camx;
    if (lado == KEY_LEFT) {
        if (x > 208) return 0;
        ia_held = KEY_RIGHT;
    } else {
        if (x < 16) return 0;
        ia_held = KEY_LEFT;
    }
    return 1;
}

/* um dos Pintores ataca enquanto o outro joga tinta de longe */
u16 ia_recua(Fighter *e, u16 adx) {
    Fighter *d;
    u16 k;
    if (e->tipo == T_MANCHETE) return adx < 60 && e->espera > 14;
    if (e->tipo != T_MESTRE && e->tipo != T_MESTRE2) return 0;
    if (((framecnt >> 8) & 1) != (e->n & 1)) return 0;
    d = enemies;
    for (k = 0; k < MAXE; k++) {
        if (d != e && d->active && d->chefe) return adx < 110;
        d++;
    }
    return 0;
}

#include "chefes.h"
#include "mecanicas.h"

void ia(Fighter *e) {
    Fighter *a;
    u16 adx, ady, st, lado, r, tp;
    ia_pad = 0;
    ia_held = 0;
    if (e->espera) e->espera--;
    st = e->state;
    tp = e->tipo;
    if (current_stage == 2 && tp == T_EXECUTIVO) { if (mao_grande(e)) return; }
    if (paz && de_gangue(e)) { ia_gangue(e); return; }
    if (current_stage == 22 && tp == T_EXECUTIVO) {
        /* drone de propaganda: flutua, persegue e projeta teloes */
        if (st == FS_HURT || st == FS_KDOWN || st == FS_GETUP || st == FS_AGARRA || st == FS_TIRO) return;
        e->z = 440 + ((framecnt >> 2) & 7) * 12;
        a = alvo(e);
        adx = dist(a->x, e->x);
        lado = (a->x < e->x) ? KEY_LEFT : KEY_RIGHT;
        e->hflip = (lado == KEY_LEFT) ? 1 : 0;
        if (e->espera == 0 && adx > 36 && adx < 140) {
            muda(e, FS_TIRO, FR_PUNCH);
            e->espera = 70;
            return;
        }
        if (adx > 28) { if (lado == KEY_LEFT) ia_held = KEY_LEFT; else ia_held = KEY_RIGHT; }
        return;
    }
    if (current_stage == 14 && tp == T_PAPARAZZO) {
        /* mascarados-passaro (paparazzo): revoada - pairam e dao rasantes */
        a = alvo(e);
        adx = dist(a->x, e->x);
        lado = (a->x < e->x) ? KEY_LEFT : KEY_RIGHT;
        if (st == FS_IDLE || st == FS_WALK) {
            e->z = 360 + ((framecnt >> 2) & 7) * 14;
            e->hflip = (lado == KEY_LEFT) ? 1 : 0;
            if (e->t > 14 && adx < 60) {
                e->t = 0;
                muda(e, FS_JUMP, FR_VOADORA);
                e->vdir = (lado == KEY_LEFT) ? 1 : 0;
                e->z = 300; e->vz = 10;
                e->voa = 38 + (e->n << 2);
                e->bateu = 0;
            } else if (adx > 28) {
                if (lado == KEY_LEFT) ia_held = KEY_LEFT; else ia_held = KEY_RIGHT;
            }
        } else if (st == FS_JUMP) {
            if (adx < 44 || e->z < 120) ia_pad = PAD_ATAQUE;
        }
        return;
    }

    if (st == FS_AGARRA) {                /* bate uma vez e arremessa */
        if (tp == T_FA) return;           /* fa abraca e segura; nao bate nem joga */
        if (e->mash == 0) {
            if (e->t == 24) ia_pad = PAD_ATAQUE;
        } else if (e->t == 20) {
            ia_pad = PAD_ATAQUE;
            r = empurra(e);
            if (r) ia_held = r;
            else ia_held = (rnd() & 1) ? KEY_LEFT : KEY_RIGHT;
            e->espera = 60;
        }
        return;
    }
    if (st > FS_WALK && st != FS_JUMP) return;

    a = alvo(e);
    adx = dist(a->x, e->x);
    ady = dist(a->y, e->y);
    lado = (a->x < e->x) ? KEY_LEFT : KEY_RIGHT;

    if (st == FS_JUMP) {                  /* voadora, ou pisao se estiver em cima */
        if (e->t == 16 && adx < 64) {
            ia_pad = PAD_ATAQUE;
            if (adx < 16) ia_held = KEY_DOWN;
        }
        return;
    }

    /* acertou o primeiro golpe e decidiu continuar */
    if (e->combo && e->plano == PL_COMBO) { ia_pad = PAD_ATAQUE; return; }

    /* pedestal no chao perto: vai buscar */
    if (arma_chao && e->arma == 0 && (e->n & 1)) {
        if (dist(arma_chao->x, e->x) < 90 && dist(arma_chao->alto, chao_f[e->n]) <= 160) {
            if (dist(arma_chao->x, e->x) < 14 && dist(arma_chao->y, e->y) < 9) ia_pad = PAD_ATAQUE;
            else ia_vai(e, arma_chao->x, arma_chao->y);
            return;
        }
    }

    /* alvo caido ou piscando: espera por perto */
    if (a->state >= FS_KDOWN || a->inv > 20) {
        if (adx < 44) { e->hflip = (lado == KEY_LEFT) ? 1 : 0; return; }
        ia_vai(e, a->x, a->y);
        return;
    }

    if (e->chefe && tp > T_MAO) { if (chefe_ia(e, a, adx, ady, lado)) return; }

    if (ia_recua(e, adx)) {
        if (ia_foge(e, lado)) return;
    }

    /* de longe: atira */
    if (tp_tiro[tp] && e->espera == 0 && adx > 52 && adx < 150 && ady < 12) {
        r = rnd() & 15;
        if (e->chefe) r &= 7;
        if (r < 2) {                      /* sorteia a cada dois quadros (enemy_update) */
            e->hflip = (lado == KEY_LEFT) ? 1 : 0;
            muda(e, FS_TIRO, FR_PUNCH);
            e->espera = 60;
            return;
        }
    }

    if (e->plano == PL_AGARRAR) {         /* vai encostando para agarrar */
        if (e->espera == 0) e->plano = PL_NADA;
        ia_vai(e, a->x, a->y);
        ia_held &= ~(KEY_LEFT | KEY_RIGHT);
        ia_held |= lado;
        return;
    }

    if (adx < tp_alc[tp] + 4 && ady < 10) {   /* perto o bastante */
        e->hflip = (lado == KEY_LEFT) ? 1 : 0;
        if (e->espera) return;
        r = rnd() & 7;
        if (e->chefe && r < 2) {
            ia_pad = KEY_A | KEY_B;       /* especial do chefe */
            e->espera = 90;
        } else if (r < tp_agarra[tp] && e->arma == 0) {
            e->plano = PL_AGARRAR;
            e->espera = 40;
        } else {
            ia_pad = PAD_ATAQUE;
            e->espera = tp_espera[tp];
            e->plano = (r & 1) ? PL_COMBO : PL_NADA;
        }
        return;
    }
    /* meia distancia: as vezes pula em cima */
    if (e->espera == 0 && adx > 48 && adx < 90 && ady < 12) {
        if ((rnd() & (tp_pula[tp] >> 1)) == 0) {
            ia_pad = PAD_PULO;
            ia_held = lado;
            e->espera = 50;
            return;
        }
    }
    ia_vai(e, a->x, a->y);
}

/* a Mao de Bronze: paira sobre o jogador, desaba e fica um tempo no chao */
void mao_passo(Fighter *e) {
    Fighter *a, *p;
    u16 k, brava;
    if (veiculo(e)) { veiculo_passo(e); return; }
    e->t++;
    if (e->inv) e->inv--;
    brava = (e->hp < (e->hp_max >> 1)) ? 1 : 0;
    if (e->plano == MAO_PAIRA) {
        a = alvo(e);
        k = 1;
        if (brava && (e->t & 1)) k = 2;
        if (e->x + 2 < a->x) e->x += k;
        if (e->x > a->x + 2) e->x -= k;
        if (e->t & 1) {
            if (e->y < a->y) e->y++;
            if (e->y > a->y) e->y--;
        }
        if (e->t == 30 && (e->golpe & 1)) maq_chuva(e, a);      /* chuva de moedas */
        if (e->t > 160 || (e->t > 70 && dist(e->x, a->x) < 8 && dist(e->y, a->y) < 6)) {
            e->plano = MAO_CAI;
            e->t = 0;
        }
    } else if (e->plano == MAO_CAI) {
        if (e->t < 14) {                         /* treme antes de cair */
            if (e->t & 2) e->x++; else e->x--;
            return;
        }
        e->z -= 56;
        if (e->z > 0) return;
        e->z = 0;
        e->plano = MAO_CHAO;
        e->t = 0;
        e->golpe++;
        som(SX_FORTE);
        maq_caiu(e);
        p = lut;
        for (k = 0; k < 2; k++) {
            if (p->active && p->z + chao_f[p->n] < 160) {
                if (dist(p->x, e->x) < 34 && dist(p->y, e->y) < 16)
                    fighter_hit(p, 1, (p->x < e->x) ? 1 : 0, DERRUBA);
            }
            p++;
        }
    } else if (e->plano == MAO_CHAO) {
        if (e->t > (brava ? 90 : 120)) { e->plano = MAO_SOBE; e->t = 0; }
    } else if (e->plano == MAO_SOBE) {
        e->z += 16;
        if (e->z >= MAO_ALTO) { e->z = MAO_ALTO; e->plano = MAO_PAIRA; e->t = 0; }
    } else {
        if ((e->t & 15) == 0) faisca(e);
        if (e->t > 100) e->active = 0;
    }
}

void enemy_update(void) {
    Fighter *e = enemies;
    u16 k;
    if (mix_t) return;                     /* Mixagem do Alan: a cena esta parada */
    for (k = 0; k < MAXE; k++) {
        if (e->active) {
            if (e->state == FS_MAO) mao_passo(e);
            else {
                fighter_statemachine(e);
                if (e->active && dorme[e->n] && e->state <= FS_WALK) {
                    dorme[e->n]--;
                    e->frame = FR_DOR;
                    e->combo = 0;
                } else if (e->active) {
                    /* andando, cada um decide a cada dois quadros, alternados; no resto do
                       tempo repete o direcional. Golpes e agarroes contam quadros: sempre */
                    if (e->state > FS_WALK || e->combo || ((framecnt + k) & 1)) {
                        ia(e);
                        ia_dir[k] = ia_held;
                    } else {
                        ia_pad = 0;
                        ia_held = ia_dir[k];
                        if (e->espera) e->espera--;
                    }
                    fighter_input(e, ia_pad, ia_held);
                }
            }
        }
        e++;
    }
}

/* 1 se algum inimigo ativo */
u16 enemies_alive(void) {
    u16 ei;
    for (ei = 0; ei < MAXE; ei++) if (enemies[ei].active) return 1;
    return 0;
}

/* ---- ondas de inimigos ---- */
/* poe um inimigo na primeira vaga, entrando pela borda da tela (0 = direita) */
Fighter *entra(u16 tipo, u16 pal, u16 esq) {
    Fighter *e = enemies;
    u16 k;
    s16 x, y;
    for (k = 0; k < MAXE; k++) {
        if (e->active == 0) {
            x = camx + 262;
            if (esq) x = camx - 38;
            if (x < 8) x = camx + 262;
            y = 154 + (rnd() & 31);
            if (ftipo == TP_ESC) y += camy;
            else if (y < Y_BURACO && x >= bur_x0[current_stage] && x < bur_x1[current_stage]) y = 172;
            fighter_reset(e, x, y, esq ^ 1);
            e->tipo = tipo;
            e->pal = pal;
            e->hp = tp_hp[tipo] + (current_stage << 1);
            if (tipo == T_GRAFICO && (rnd() & 1)) e->arma = USOS_ARMA;   /* ja vem armado */
            return e;
        }
        e++;
    }
    return 0;
}

void entra_chefe(u16 tipo, u16 pal) {
    Fighter *e;
    if (tipo == 255) return;
    e = entra(tipo, pal, 0);
    if (e == 0) return;
    e->chefe = 1;
    e->hp = tp_hp[tipo];
    if (current_stage == 23 && tipo == T_MAO) e->hp = 90;           /* a mao do velho Grabb */
    if (current_stage == 15 && tipo == T_MEGAFONE) e->hp = 70;      /* so a primeira sala da turne */
    e->hp_max = e->hp;
    chefe_max += e->hp;
    acao_t[e->n] = 90;
    conta_ac[e->n] = 0;
    if (tp_corpo[tipo] == 0) maq_entra(e);
}

void onda_comeca(void) {
    u16 k;
    on_t = 0;
    on_n = 0;
    if (wave < NUM_WAVES - 1) {
        on_i = current_stage * 48 + wave * ONDA_MAX;
        while (on_n < ONDA_MAX && fase_ondas[on_i + on_n]) on_n++;
        paz_onda();
        return;
    }
    chefe_on = 1;
    chefe_max = 0;
    k = current_stage << 1;
    entra_chefe(fase_chefe[k], PAL_CHEFE);
    entra_chefe(fase_chefe[k + 1], PAL_CHEFE + 1);
    chefe_fila = fila_da_fase();
    if (chefe_fila != 255) chefe_max += tp_hp[chefe_fila];
    chefe_hp = chefe_max;
    chefe_px = 128;
    on_n = fase_ajuda[k + 1];
    on_t = 420;
    if (current_stage == 17) {
        /* Home: cada arandela apagada deixa um reflexo do Inquilino Palido */
        u16 nr = 3 - quartos_acesos, r;
        Fighter *e2;
        if (nr > 2) nr = 2;
        for (r = 0; r < nr; r++) {
            e2 = entra(T_PALIDO, PAL_CHEFE, r & 1);
            if (e2) { e2->hp = 8 + (current_stage << 1); e2->chefe = 0; }
        }
        on_n = 0;
    }
}

/* um quadro da onda; devolve 1 quando ela acaba */
u16 onda_passo(void) {
    Fighter *e;
    u16 k, vivos, soma;
    vivos = 0;
    soma = 0;
    e = enemies;
    for (k = 0; k < MAXE; k++) {
        if (e->active) {
            if (!(current_stage == 17 && e->tipo == T_SEGURANCA)) vivos++;
            if (e->chefe) soma += e->hp;
        }
        e++;
    }
    if (chefe_on == 1) {
        if (chefe_fila != 255) {
            if (soma == 0 && vivos < MAXE) {          /* os primeiros cairam: entra o proximo */
                k = chefe_max;
                entra_chefe(chefe_fila, PAL_CHEFE + 1);
                chefe_max = k;
                soma = tp_hp[chefe_fila];
                chefe_fila = 255;
                on_t = 420;
                vivos++;
            } else soma += tp_hp[chefe_fila];
        }
        if (soma != chefe_hp) {
            chefe_hp = soma;
            chefe_px = (soma << 7) / chefe_max;
            if (soma && chefe_px == 0) chefe_px = 1;
        }
        if (soma == 0) {                  /* sem o chefe, os ajudantes caem */
            chefe_on = 2;
            on_n = 0;
            e = enemies;
            for (k = 0; k < MAXE; k++) {
                if (e->active && e->chefe == 0) { e->hp = 0; derruba(e, e->hflip ^ 1, 16, 20); }
                e++;
            }
        }
    }
    if (on_n == 0) return vivos == 0;
    if (on_t) { on_t--; return 0; }
    k = 3;
    if (wave < 3 && player2.active == 0) k = 2;      /* no comeco, dois de cada vez */
    if (chefe_on) k = 2;
    if (vivos < k) {
        if (chefe_on) {
            k = fase_ajuda[current_stage << 1];
            on_t = 420;
        } else {
            k = fase_ondas[on_i];
            on_i++;
            on_t = (current_stage == 14) ? 8 : 40;
        }
        on_n--;
        if (current_stage != 14) on_lado ^= 1;      /* circo: o bloco vem junto do mesmo lado */
        if (paz == 2 && k < 3) return 0;            /* a gangue ja fez as pazes: nem vem */
        entra(fase_tipos[current_stage * 3 + k - 1], PAL_INIMIGO + k - 1, on_lado);
    }
    return 0;
}

/* ---- desenho ---- */
/* pedestal na mao: em pe, ou deitado no golpe */
void desenha_arma(Fighter *f, s16 x, s16 y) {
    u16 a, k, t;
    if (f->state == FS_PUNCH) {
        a = 0x30;
        if (f->hflip) { a = 0x70; x -= 4; } else x += 28;
        t = TILE_PEDESTAL;
        for (k = 0; k < 4; k++) {
            spr(x, y - 46, t, a, 0);
            if (f->hflip) x -= 8; else x += 8;
            t = (k == 2) ? TILE_PEDESTAL + 2 : TILE_PEDESTAL + 1;
        }
        return;
    }
    if (f->hflip) x += 2; else x += 22;
    t = TILE_PEDESTAL + 5;
    y -= 56;
    for (k = 0; k < 5; k++) {
        spr(x, y, t, 0x30, 0);
        y += 8;
        t = (k == 3) ? TILE_PEDESTAL + 3 : TILE_PEDESTAL + 4;
    }
}

void sombra(s16 x, s16 y) {
    spr(x + 4, y, TILE_SOMBRA, 0x30, 0);
    spr(x + 12, y, TILE_SOMBRA + 1, 0x30, 0);
    spr(x + 20, y, TILE_SOMBRA, 0x70, 0);
}

/* desenho de 16x16 feito de 4 tiles seguidos */
void spr16(s16 x, s16 y, u16 t, u16 a) {
    spr(x, y, t, a, 0);
    spr(x + 8, y, t + 1, a, 0);
    spr(x, y + 8, t + 2, a, 0);
    spr(x + 8, y + 8, t + 3, a, 0);
}

void desenha_mao(Fighter *f, s16 x) {
    u16 t, a;
    s16 y = f->y - 64 - (f->z >> 3);
    if (veiculo(f)) { desenha_veiculo(f, x); return; }
    if (f->plano == MAO_MORTA && (framecnt & 2)) return;
    if (ftipo == TP_ESC) y -= camy;
    t = TILE_MAO;
    if (f->tipo == T_HELI) { if (framecnt & 4) t += 64; }           /* a helice gira */
    else if (f->plano == MAO_CHAO || f->plano == MAO_MORTA) t += 64;
    a = 0x30 | (f->pal << 1);
    x -= 16;
    spr(x, y, t, a, 1);
    spr(x + 32, y, t + 4, a, 1);
    spr(x, y + 32, t + 8, a, 1);
    spr(x + 32, y + 32, t + 12, a, 1);
    if (f->tipo == T_TELAO && f->plano != MAO_CHAO && f->plano != MAO_MORTA) desenha_abas(x, y, a);
    if (f->z) {
        y = f->y - 5;
        if (ftipo == TP_ESC) y -= camy;
        sombra(x + 4, y);
        sombra(x + 28, y);
    }
}

void desenha(Fighter *f, s16 x) {
    u16 a, t, q, n;
    s16 y;
    y = f->y - ((f->z + chao_f[f->n]) >> 3);
    if (ftipo == TP_ESC) y -= camy;
    n = f->n;
    q = f->tipo;
    if (q > T_MAO && f->inimigo) {
        if (f->chefe) {
            if (f->z == 0 && (q == T_PALIDO || q == T_ENCAPUZ)) sombra(x, y - 5);   /* so o Inquilino verdadeiro tem sombra */
            if (chefe_oculto(f, x)) return;
        } else if (q == T_PROJ && (framecnt & 3) == 0) return;      /* ilusao do Projecionista */
    }
    if (f->arma) desenha_arma(f, x, y);
    if (f->lento) spr16(x + 8, y - 42, TILE_TIRO + 4, 0x30 | (PAL_EXTRA << 1));   /* sujo de tinta */
    if ((f->tonto || dorme[n]) && (framecnt & 8)) {                                             /* vendo estrelas */
        spr(x + 4, y - 70, TILE_FAISCA, 0x30, 0);
        spr(x + 20, y - 70, TILE_FAISCA, 0x70, 0);
    }
    a = 0x30;
    if (f->hflip) a = 0x70;
    if (f->inimigo) {
        a |= f->pal << 1;
        q = tp_corpo[f->tipo] << 4;
    } else q = pers[n] << 4;
    if (f->state == FS_KDOWN) q |= FR_CAIDO;
    else if (f->inimigo == 0 && palmas_no_alto(f)) {
        q = (CORPO_PALMAS << 4) | (pers[n] << 1);
        if (f->t & 8) q++;
    } else q |= f->frame;
    if (f->inimigo && f->tipo == voador && f->state != FS_KDOWN) {
        if (current_stage == 22 || f->state != FS_JUMP) q = (q & 0xFFF0) | FR_PULO;
    }
    if (q != qd_pedido[n] && qd_livre) {  /* sem vaga neste vblank, fica o desenho anterior */
        qd_livre--;
        qd_pedido[n] = q;
    }
    t = qd_tile[n];
    q = qd_pedido[n];
    if ((q & 15) == FR_CAIDO && (q >> 4) != CORPO_PALMAS) {       /* caido: 64x32 */
        q = f->hflip ? 4 : 0;
        spr(x - 16, y - 32, t + q, a, 1);
        spr(x + 16, y - 32, t + 4 - q, a, 1);
    } else {
        spr(x, y - 64, t, a, 1);
        spr(x, y - 32, t + 4, a, 1);
    }
    if (f->z) sombra(x, y + (f->z >> 3) - 5);   /* no ar: a sombra mostra onde esta o chao (rua ou palco) */
}

void desenha_tiros(void) {
    Tiro *o = tiros;
    u16 k;
    s16 x, y;
    if (tiros_n == 0) return;
    for (k = 0; k < MAXTIRO; k++) {
        if (o->tipo != TI_NADA) {
            x = o->x - camx;
            if (x > -32 && x < SCREEN_W) {
                y = o->y - 16 - (o->z >> 3);
                if (ftipo == TP_ESC) y -= camy;
                if (o->tipo == TI_MANCHETE) {
                    u16 i, t = TILE_TIRO + 16;
                    for (i = 0; i < 4; i++) {
                        spr(x, y, t, 0x30 | (PAL_EXTRA << 1), 0);
                        spr(x, y + 8, t + 4, 0x30 | (PAL_EXTRA << 1), 0);
                        x += 8;
                        t++;
                    }
                } else if (o->tipo == TI_ONDAS) {
                    u16 a = o->vdir ? (ATTR_X2 | 0x40) : ATTR_X2;
                    spr(x + 12, y - 8, TILE_ONDA, a, 0);
                    spr(x + 12, y, TILE_ONDA + 1, a, 0);
                    spr(x + 12, y + 8, TILE_ONDA + 1, a | 0x80, 0);
                    spr(x + 12, y + 16, TILE_ONDA, a | 0x80, 0);
                } else spr16(x + 8, y, o->fig, ATTR_X2);
            }
        }
        o++;
    }
}

void desenha_objs(void) {
    Objeto *o = objs;
    u16 k;
    s16 x, y;
    for (k = objs_n; k; o++) {
        if (o->tipo == OB_NADA) continue;
        k--;
        x = o->x - camx;
        if (x <= -32 || x >= SCREEN_W) continue;
        y = o->y - (o->alto >> 3);          /* em cima do palco, sobe junto com o piso */
        if (ftipo == TP_ESC) y -= camy;
        if (o->tipo == OB_PEDESTAL) {
            y -= 8;
            spr(x, y, TILE_PEDESTAL, 0x30, 0);
            spr(x + 8, y, TILE_PEDESTAL + 1, 0x30, 0);
            spr(x + 16, y, TILE_PEDESTAL + 1, 0x30, 0);
            spr(x + 24, y, TILE_PEDESTAL + 2, 0x30, 0);
        } else spr16(x + 8, y - 16, TILE_ITEM + ((o->tipo - 1) << 2), 0x30);
    }
}

void desenha_faiscas(void) {
    u16 k;
    s16 x, y;
    for (k = 0; k < 2; k++) {
        if (fx_t[k]) {
            fx_t[k]--;
            x = fx_x[k] - camx;
            y = fx_y[k];
            if (ftipo == TP_ESC) y -= camy;
            if (x > -16 && x < SCREEN_W) {
                spr(x, y, TILE_FAISCA, 0x30, 0);
                spr(x + 8, y, TILE_FAISCA, 0x70, 0);
                spr(x, y + 8, TILE_FAISCA, 0xB0, 0);
                spr(x + 8, y + 8, TILE_FAISCA, 0xF0, 0);
            }
        }
    }
}

void hud_campos(void);

void game_init(void) {
    /* reseta o estado do jogo para a nova fase */
    fase_limites();
    camx = 0; wave = 0; wave_lock = 0; bgloaded = 0;
    camy = 0; esc_gat = 0; esc_prox = 0x7FFF; esc_pronta = 0;
    auto_cam = 0; auto_resto = 0;
    furia_t[0] = 0; furia_t[1] = 0; furia_feita[0] = 0; furia_feita[1] = 0;
    telao_t = 0; telao_c = 0;
    if (ftipo == TP_RUSH) wave = 8;   /* fase RUSH: chefe direto */
    quartos[0] = 0; quartos[1] = 0; quartos[2] = 0; quartos_acesos = 0;
    halo_letras[0] = 0; halo_letras[1] = 0; halo_letras[2] = 0; halo_letras[3] = 0; halo_todas = 0;
    caixa_hp = 5; caixa_t = 0;
    abismo_on = 0;
    circo_fas = 0; lenco[0] = 0; lenco[1] = 0; lenco[2] = 0;
    carro_hp = 6; carro_t = 0; carro_on = 0;
    shake_t = 0;
    hud_campos();
    gatilho = ONDA_INICIO;
    on_n = 0;
    chefe_on = 0;
    /* a tela ja esta apagada (tela_limpa): envia paletas, tiros e barra do chefe */
    dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
    dmaCopyCGram((u8 *)&extra_pal, 128 + PAL_EXTRA * 16, 32);
    dmaCopyVram((u8 *)&extra_til, 0x1800, 38 * 32);   /* barra, tiros, losango e coracao */
    dmaCopyVram((u8 *)&extra2_til, 0x1A60, 26 * 32);
    if (fase_maq[current_stage]) dmaCopyVram((u8 *)fase_maq[current_stage], 0x1000, 4096);
    else dmaCopyVram((u8 *)&chefes_fx, 0x1000, 11 * 128);
    {
        u16 k, c;
        for (k = 0; k < 3; k++)
            dmaCopyCGram((u8 *)tp_pal[fase_tipos[current_stage * 3 + k]], 128 + ((PAL_INIMIGO + k) << 4), 32);
        for (k = 0; k < 2; k++) {
            c = fase_chefe[(current_stage << 1) + k];
            if (c != 255) dmaCopyCGram((u8 *)tp_pal[c], 128 + ((PAL_CHEFE + k) << 4), 32);
        }
        c = fila_da_fase();
        if (c != 255) dmaCopyCGram((u8 *)tp_pal[c], 128 + ((PAL_CHEFE + 1) << 4), 32);
        for (k = 0; k < 5; k++) { qd_pedido[k] = 0xFFFF; qd_feito[k] = 0xFFFF; }
    }
    {
        u16 k;
        for (k = 0; k < 5; k++) {
            lut[k].n = k;
            lut[k].inimigo = (k > 1) ? 1 : 0;
            lut[k].par = 0;
            lut[k].active = 0;
        }
    }
    objs_limpa();
    tiros_limpa();
    golpes_limpa();
    chefes_limpa();
    mec_zera();
    cor_vivo = 0;
    if (current_stage == 14) tinta_prepara();
    fx_t[0] = 0;
    fx_t[1] = 0;
    devocao[0] = 0;
    devocao[1] = 0;
    prov_t[0] = 0;
    prov_t[1] = 0;
    cor_t[0] = 0;
    cor_t[1] = 0;
    cor_t[2] = 0;
    cor_t[3] = 0;
    pub_visto = 0xFFFF;
    semente = snes_vblank_count | 1;
    fighter_reset(&player, 60, 170, 0);
    player.active = vidas[0] ? 1 : 0;
    fighter_reset(&player2, 40, 185, 0);
    player2.active = (p2_entrou && vidas[1]) ? 1 : 0;
    if (ftipo == TP_ESC) {
        camy = ESC_H - 224;
        esc_gat = 650;
        player.y = camy + 170;
        player2.y = camy + 185;
    }
    {
        u16 j;
        for (j = 0; j < 2; j++) {
            res_hp[j] = CORACOES; res_t[j] = 0; troca_t[j] = 0;
        }
        if (joga(0) && joga(1)) { reserva[0] = NINGUEM; reserva[1] = NINGUEM; }
        pausa = 0;
    }
    if (current_stage == 17) {           /* Home: o Inquilino Palido ronda a fase toda */
        Fighter *e0 = entra(T_SEGURANCA, PAL_CHEFE, 0);   /* mesmo corpo, com a paleta do chefe */
        if (e0) { e0->hp = 250; e0->espera = 80; e0->x = 300; }
    }
}

/* SELECT troca o integrante em campo pelo que esta nos bastidores */
void troca(Fighter *f, u16 j, u16 pad) {
    u16 k;
    if (troca_t[j]) troca_t[j]--;
    /* em dois ifs: o compilador gera codigo errado para (A || !B) */
    if (reserva[j] == NINGUEM) return;
    if (f->active == 0) return;
    if (res_hp[j] < CORACOES) {          /* quem descansa ganha um coracao a cada 8 s */
        res_t[j]++;
        if (res_t[j] >= 480) { res_t[j] = 0; res_hp[j]++; }
    }
    if (!(pad & KEY_SELECT) || troca_t[j]) return;
    if (f->state != FS_IDLE && f->state != FS_WALK) return;
    k = pers[j]; pers[j] = reserva[j]; reserva[j] = k;
    k = f->hp; f->hp = res_hp[j]; res_hp[j] = k;
    res_t[j] = 0;
    troca_t[j] = 60;
    if (f->inv < 16) f->inv = 16;
}

/* ---- placar -----------------------------------------------------------------
   Textos no BG3, com a fonte da abertura e do titulo (FONTE_HUD: menor e com contorno);
   barras de energia em sprites. Na luta os tiles do texto comecam no 128 do BG3 (0x5400):
   abaixo disso pode estar o cenario da fase 01. O tile 128 fica vazio e e o fundo do mapa. */
extern u16 txLivre;
extern u16 txTile[], txCol[], txLin[], txLarg[];
extern u16 hc_tudo;
#define HUD_VAZIO 128
#define HC_NOME   0      /* + jogador */
#define HC_VIDAS  2
#define HC_RES    4
#define HC_PRESS  6
#define HC_CHEFE  7
#define HC_PAUSA  8      /* duas linhas */
#define HC_N      10
#define HC_DEMO   90     /* no campo HC_CHEFE: aviso da demonstracao */
u16 hc[HC_N];            /* numero de cada campo */
u16 hc_val[HC_N];        /* o que cada campo mostra agora (0xFFFF = precisa escrever) */
u16 hc_pisca = 0xFFFF;   /* PRESS START: 1 aceso, 0 apagado */
/* ordem de escrita: o PRESS START divide o lugar com o jogador 2, entao vem antes dele */
const u8 hc_ordem[HC_N] = { HC_PRESS, HC_NOME, HC_NOME + 1, HC_VIDAS, HC_VIDAS + 1,
                            HC_RES, HC_RES + 1, HC_CHEFE, HC_PAUSA, HC_PAUSA + 1 };
char hc_buf[8];
const u16 hp_px[CORACOES + 1] = { 0, 11, 22, 34, 45, 56 };   /* energia -> pixels da barra */
const u16 res_px[CORACOES + 1] = { 0, 3, 6, 10, 13, 16 };

/* comeco da fase (tela apagada): mapa do BG3 vazio e os campos do placar */
void hud_vazio(void) {
    u16 i;
    *(vuint8 *)0x2115 = 0x80;
    *(vuint16 *)0x2116 = TXT_GFX + (HUD_VAZIO << 3);
    for (i = 0; i < 8; i++) *(vuint16 *)0x2118 = 0;
    *(vuint16 *)0x2116 = TXT_MAP;
    for (i = 0; i < 1024; i++) *(vuint16 *)0x2118 = HUD_VAZIO;
    txLivre = HUD_VAZIO + 1;
}

void hud_campos(void) {
    u16 i, j;
    hud_vazio();
    for (j = 0; j < 2; j++) {
        hc[HC_NOME + j]  = txtCampo(j ? 21 : 1, 1, 6, FONTE_HUD);
        hc[HC_VIDAS + j] = txtCampo(j ? 27 : 7, 1, 3, FONTE_HUD);   /* termina com a barra */
        hc[HC_RES + j]   = txtCampo(j ? 21 : 1, 4, 6, FONTE_HUD);
    }
    hc[HC_PRESS] = txtCampo(20, 1, 11, FONTE_HUD);
    hc[HC_CHEFE] = txtCampo(0, 24, 32, FONTE_HUD);
    hc[HC_PAUSA] = txtCampo(0, 11, 32, FONTE_HUD);
    hc[HC_PAUSA + 1] = txtCampo(0, 13, 32, FONTE_HUD);
    cp_pub = txtCampo(8, 6, 16, FONTE_HUD);
    for (i = 0; i < HC_N; i++) hc_val[i] = 0xFFFF;
    hc_tudo = 1;
    hc_pisca = 0xFFFF;
    pub_visto = 0xFFFF;
    pub_idioma = 0xFFFF;
}

/* o que cada campo deve mostrar; 0 = nada */
u16 hc_quer(u16 k) {
    u16 j = k & 1;
    if (k < HC_PRESS) {
        if (j && !p2_entrou) return 0;
        if (k < HC_VIDAS) return 1 + pers[j];
        if (k < HC_RES) return 1 + vidas[j];
        if (reserva[j] == NINGUEM) return 0;
        return 1 + reserva[j];
    }
    if (k == HC_PRESS) return p2_entrou ? 0 : 1;
    if (k == HC_CHEFE) {
        if (demo) return HC_DEMO;
        if (chefe_on == 1) return 1;
        return aviso_n ? aviso_n + 1 : 0;
    }
    return pausa;
}

/* placar Publico, compartilhado. Devolve 1 se gastou o quadro escrevendo */
u16 hud_publico(void) {
    u16 n, i, p;
    if (publico == pub_visto && idioma == pub_idioma) return 0;
    pub_visto = publico;
    pub_idioma = idioma;
    i = 0;
    if (idioma == IDIOMA_PT) {
        pub_buf[i++] = 'P';
        pub_buf[i++] = 0xC3;
        pub_buf[i++] = 0x9A;          /* U agudo */
        pub_buf[i++] = 'B';
        pub_buf[i++] = 'L';
        pub_buf[i++] = 'I';
        pub_buf[i++] = 'C';
        pub_buf[i++] = 'O';
    } else {
        pub_buf[i++] = 'P';
        pub_buf[i++] = 'U';
        pub_buf[i++] = 'B';
        pub_buf[i++] = 'L';
        pub_buf[i++] = 'I';
        pub_buf[i++] = 'C';
    }
    pub_buf[i++] = ' ';
    n = publico;
    p = 10000;
    while (p) {
        pub_buf[i++] = '0' + n / p;
        n = n % p;
        p = p / 10;
    }
    pub_buf[i] = 0;
    txtEscreve(cp_pub, COR_BRANCO, CENTRO, pub_buf);
    return 1;
}

/* fora do vblank: reescreve no maximo um campo por quadro (cada escrita gasta 1 quadro) */
u16 hc_tudo = 1;         /* algum campo mudou: conferir todos, na ordem */
u16 hc_vez = 0;
char *pausa_en[NBANDA] = { "X SPIN   SELECT EXIT", "X MUSIC   SELECT EXIT", "X CLAP   SELECT EXIT",
                           "X CHORD   SELECT EXIT", "X ARPEGGIO   SELECT EXIT" };
char *pausa_pt[NBANDA] = { "X PIRUETA   SELECT SAIR", "X MÚSICA   SELECT SAIR", "X PALMAS   SELECT SAIR",
                           "X ACORDE   SELECT SAIR", "X ARPEJO   SELECT SAIR" };

void hud_texto(void) {
    u16 i, k, v, n;
    char *t;
    if (hud_publico()) return;
    if (hc_tudo == 0) {                   /* confere dois por quadro, para nao pesar */
        for (i = 0; i < 2; i++) {
            k = hc_vez;
            hc_vez++;
            if (hc_vez >= HC_N) hc_vez = 0;
            v = hc_quer(k) | (idioma << 12);
            if (v != hc_val[k]) hc_tudo = 1;
        }
        if (hc_tudo == 0) return;
    }
    for (i = 0; i < HC_N; i++) {
        k = hc_ordem[i];
        v = hc_quer(k) | (idioma << 12);
        if (v == hc_val[k]) continue;
        hc_val[k] = v;
        v &= 0xFFF;
        t = "";
        if (v) {
            if (k < HC_VIDAS || (k >= HC_RES && k < HC_PRESS)) t = banda_nome[v - 1];
            else if (k < HC_RES) {
                n = v - 1;
                hc_buf[0] = 0xC3; hc_buf[1] = 0x97;      /* sinal de vezes, em UTF-8 */
                if (n >= 10) { hc_buf[2] = '1'; hc_buf[3] = '0' + n - 10; hc_buf[4] = 0; }
                else { hc_buf[2] = '0' + n; hc_buf[3] = 0; }
                t = hc_buf;
            } else if (k == HC_PRESS) t = "PRESS START";
            else if (v == HC_DEMO) t = TX("DEMO - PRESS START", "DEMO - APERTE START");
            else if (k == HC_CHEFE && v > 1) t = TX(aviso_en[v - 2], aviso_pt[v - 2]);
            else if (k == HC_CHEFE) t = TX(chefe_nome[current_stage], chefe_nome_pt[current_stage]);
            else if (k == HC_PAUSA) t = TX("PAUSE", "PAUSA");
            else t = TX(pausa_en[pers[0]], pausa_pt[pers[0]]);   /* o golpe do botao X e a saida */
        }
        if (k < HC_VIDAS) txtEscreve(hc[k], COR_BRANCO, ESQUERDA, t);
        else if (k < HC_RES) txtEscreve(hc[k], COR_DESTAQUE, DIREITA, t);
        else if (k < HC_PRESS) txtEscreve(hc[k], COR_CINZA, ESQUERDA, t);
        else if (k == HC_PRESS) { txtEscreve(hc[k], COR_BRANCO, DIREITA, t); hc_pisca = 1; }
        else txtEscreve(hc[k], k == HC_PAUSA ? COR_DESTAQUE : COR_BRANCO, CENTRO, t);
        return;
    }
    hc_tudo = 0;
}

/* PRESS START pisca trocando o mapa do campo, sem redesenhar a letra.
   Fora do vblank: monta as duas linhas do mapa. No vblank: so o DMA, porque escrever
   tile por tile passava do tempo e deixava um resto do texto aceso. */
u16 pisca_mapa[22];
u16 pisca_pronta = 0;

void hud_pisca_prepara(void) {
    u16 a, i, n, t;
    pisca_pronta = 0;
    if (hc_val[HC_PRESS] == 0xFFFF || (hc_val[HC_PRESS] & 0xFFF) == 0) return;
    a = (framecnt & 32) ? 1 : 0;
    if (a == hc_pisca) return;
    t = txTile[hc[HC_PRESS]] | 0x2000 | ((4 + COR_BRANCO) << 10);
    n = txLarg[hc[HC_PRESS]] << 1;        /* a linha de baixo continua a sequencia */
    for (i = 0; i < n; i++) {
        if (a) pisca_mapa[i] = t + i;
        else pisca_mapa[i] = HUD_VAZIO;
    }
    pisca_pronta = 1;
}

void hud_pisca(void) {
    u16 c, v, b;
    if (pisca_pronta == 0) return;
    if (qd_n > 1) return;                 /* vblank cheio de quadros: fica para o proximo */
    c = hc[HC_PRESS];
    v = TXT_MAP + (txLin[c] << 5) + txCol[c];
    b = txLarg[c] << 1;
    dmaCopyVram((u8 *)pisca_mapa, v, b);
    dmaCopyVram((u8 *)pisca_mapa + b, v + 32, b);
    hc_pisca = (framecnt & 32) ? 1 : 0;
}

/* barra: ponta, n tiles de 8 px (px cheios), ponta */
void barra(s16 x, s16 y, u16 n, u16 px) {
    u16 k;
    spr(x, y, TILE_BARRA, ATTR_BARRA, 0);
    for (k = 0; k < n; k++) {
        x += 8;
        if (px >= 8) { spr(x, y, TILE_BARRA + 9, ATTR_BARRA, 0); px -= 8; }
        else { spr(x, y, TILE_BARRA + 1 + px, ATTR_BARRA, 0); px = 0; }
    }
    spr(x + 8, y, TILE_BARRA + 10, ATTR_BARRA, 0);
}

/* sprites do placar (so as barras); refeitos apenas quando algum valor muda */
void hud_desenha(void) {
    u16 a, d, e, h1, h2;
    h1 = player.active ? player.hp : 0;
    h2 = player2.active ? player2.hp : 0;
    if (h1 > CORACOES) h1 = CORACOES;
    if (h2 > CORACOES) h2 = CORACOES;
    a = h1 | (h2 << 4) | (p2_entrou << 10);
    d = res_hp[0] | (res_hp[1] << 4) | ((reserva[0] != NINGUEM) << 8) | ((reserva[1] != NINGUEM) << 9);
    e = chefe_on == 1 ? chefe_px + 1 : paz_px;
    {
        u16 dv = devocao[0] | (devocao[1] << 4) | (p2_entrou << 8);
        if (a == hud_ch[0] && d == hud_ch[3] && e == hud_ch[4] && dv == hud_ch[1]) {
            spr_n = hud_n;
            return;
        }
        hud_ch[0] = a; hud_ch[1] = dv; hud_ch[3] = d; hud_ch[4] = e;
    }
    barra(8, 21, 7, hp_px[h1]);
    if (reserva[0] != NINGUEM) barra(58, 34, 2, res_px[res_hp[0] > CORACOES ? CORACOES : res_hp[0]]);
    if (p2_entrou) {
        barra(168, 21, 7, hp_px[h2]);
        if (reserva[1] != NINGUEM) barra(218, 34, 2, res_px[res_hp[1] > CORACOES ? CORACOES : res_hp[1]]);
    }
    if (chefe_on == 1) barra(56, 209, 16, chefe_px);
    else if (paz_px) barra(56, 209, 16, paz_px);        /* quanto falta para as gangues se acertarem */
    losangos(104, 22, devocao[0]);                 /* a direita da barra, longe do nome */
    if (p2_entrou) losangos(200, 30, devocao[1]);
    while (spr_n & 3) spr(0, 240, TILE_HUD, 0, 0);   /* fecha o grupo de 4 da OAM */
    hud_n = spr_n;
}

/* quem esta mais perto da camera (maior y) tem de vir primeiro na OAM,
   porque no SNES o sprite de numero menor fica na frente. */
void game_draw(void) {
    u16 i;
    ordena();
    qd_livre = QD_MAX;
    desenha_faiscas();
    desenha_tiros();
    desenha_golpes();
    desenha_chefes();
    desenha_mec();
    for (i = 0; i < ord_n; i++) {
        Fighter *f = (Fighter *)((u8 *)lut + ord_o[i]);
        s16 sx = f->x - camx;
        if (framecnt & 2) {       /* pisca: sem levar dano, ou derrotado no chao */
            if (f->inv && f->state != FS_ESPECIAL && f->state != FS_MAO) continue;
            if (f->hp == 0 && f->z == 0 && f->t > 24) continue;
        }
        if (f->state == FS_MAO) { desenha_mao(f, sx); continue; }        /* pode ser largo */
        if (sx < -40 || sx > SCREEN_W + 16) continue;    /* fora da tela */
        desenha(f, sx);
    }
    desenha_objs();
    desenha_coracoes();
    desenha_mec_chao();
    if (current_stage == 13) {             /* Halo: placas H A L O */
        u16 k;
        for (k = 0; k < 4; k++) if (!halo_letras[k]) {
            s16 sx = halo_x[k] - camx;
            if (sx > -8 && sx < SCREEN_W) {
                s16 sy = 150 + ((framecnt >> 3) & 3);
                if (k == 0) palavra(sx, sy, "H");
                else if (k == 1) palavra(sx, sy, "A");
                else if (k == 2) palavra(sx, sy, "L");
                else palavra(sx, sy, "O");
            }
        }
    }
    if (current_stage == 19 && caixa_hp > 0) {   /* Precious: a caixinha de musica */
        spr16(176, 150, TILE_X2 + 16, ATTR_X2);
    }
    if (current_stage == 13) {             /* Halo: lencos no varal */
        u16 lk;
        for (lk = 0; lk < 3; lk++) if (!lenco[lk]) {
            s16 sx = lenco_x[lk] - camx;
            if (sx > -16 && sx < SCREEN_W + 8) {
                spr16(sx - 8, 108, TILE_X2 + 8, ATTR_X2);
                spr16(sx - 8, 124, TILE_X2 + 12, ATTR_X2);
            }
        }
    }
    if (current_stage == 5 && carro_hp > 0 && carro_on) {   /* Desmanche: carro velho */
        s16 sx = 760 - camx;
        if (sx > -32 && sx < SCREEN_W + 8) {
            spr16(sx, 132, TILE_X2 + 0, ATTR_X2);
            spr16(sx + 16, 132, TILE_X2 + 4, ATTR_X2);
        }
    }
}

/* desenhos fixos dos sprites (flor e coracoes); chame com a tela apagada */
void sprites_titulo(void) {
    *(vuint8 *)0x2101 = OBJ_SIZE8_L32;   /* tiles em 0x0000, tamanhos 8 e 32 */
    dmaCopyVram((u8 *)&flor_til, 0x0C00, 2048);
    dmaCopyVram((u8 *)&hud_til, 0x1C00, 64);
    dmaCopyVram((u8 *)&extra2_til, 0x1A60, 26 * 32);
    dmaCopyVram((u8 *)&placar_til, 0x1C20, 28 * 32);
    dmaCopyVram((u8 *)&itens_til, 0x1DE0, 34 * 32);
    dmaCopyCGram((u8 *)&flor_pal, 128 + PAL_FLOR * 16, 32);
    dmaCopyCGram((u8 *)&hud_pal, 128 + PAL_HUD * 16, 32);
}

/* musica do comeco ao fim; o volume baixo deixa espaco para os efeitos */
#define MUSICA_VOL 200
void musica_toca(u16 mus) {
    spcStop();
    spcLoad(mus);
    som_golpes(mus);           /* para os sons do menu */
    spcPlay(0);
    spcSetModuleVolume(MUSICA_VOL);
}

/* depois de uma tela que usa a VRAM e a paleta inteiras (soundtest, video): com a tela
   apagada, devolve os sprites e o texto que o titulo e as fases usam */
void volta_vram(void) {
    u16 i;
    *(vuint8 *)0x2100 = 0x80;
    *(vuint8 *)0x2115 = 0x80;
    *(vuint16 *)0x2116 = 0;
    for (i = 0; i < 0x2000; i++)      /* area dos sprites */
        *(vuint16 *)0x2118 = 0;
    qd_feito[0] = 0xFFFF;
    qd_feito[1] = 0xFFFF;
    sprites_titulo();
    txtInicia();
}

void abre_soundtest(void) {
    spr_limpa();
    soundtest_abre();
    volta_vram();
}

/* entrega o chip de som ao video: programa proprio e o comeco do audio */
void video_carrega(void) {
    spcStop();
    som_entrega();
    video_som_prepara();
}

/* primeira tela, ao ligar e depois da demonstracao: aparece e some pelo brilho. O audio do video e carregado
   com a tela acesa, porque leva cerca de um segundo. START passa adiante. */
void logo_abertura(void) {
    u16 b, i;
    tela_limpa(TM_TEXTO);
    linha(12, FONTE_TEXTO, COR_BRANCO, "2027 - FABIOADEV TECNOLOGIA");
    setBrightness(0);
    for (b = 0; b < 16; b++) {
        setBrightness(b);
        for (i = 0; i < 4; i++) WaitForVBlank();
    }
    video_carrega();
    for (i = 0; i < 90; i++) {
        WaitForVBlank();
        if (padsDown(0) & KEY_START) break;
    }
    for (b = 16; b > 0; b--) {
        setBrightness(b - 1);
        for (i = 0; i < 4; i++) WaitForVBlank();
    }
}

/* video de abertura, com o audio dele (video_carrega antes); devolve 1 se apertaram START.
   Na volta o som do jogo esta pronto, sem musica carregada. */
u16 abertura_video(void) {
    u16 r;
    spr_limpa();
    WaitForVBlank();
    r = video_toca();
    spcBoot();
    spcSetBank((u8 *)&SOUNDBANK__0);
    spcAllocateSoundRegion(0);
    *(vuint8 *)0x4200 = 0x81;      /* o spcBoot desliga o NMI */
    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    volta_vram();
    return r;
}

#include "final.h"
#include "demo.h"

int main(void) {
    u16 pad0, padheld0;
    u16 pad1, padheld1;
    u16 menu_sel = MENU_START;
    u16 music_started = 0;
    u16 mexeu = 0;       /* relogio (vblanks) da ultima vez que alguem mexeu no titulo */
    u16 parado;
    u16 state = ST_INTRO;
    u16 video_pronto = 0;   /* o audio do video ja esta carregado */

    zera_ram();          /* antes de tudo: variaveis sem valor inicial comecam em zero */
    consoleInit();

    spcBoot();
    spcSetBank((u8 *)&SOUNDBANK__0);
    spcAllocateSoundRegion(0);

    salva_carrega();
    if (progresso) menu_sel = MENU_CONTINUE;

    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    txtInicia();
    tela_limpa(TM_TEXTO);

    WaitForVBlank();
    sprites_titulo();
    logo_abertura();
    video_pronto = 1;

    while (1) {
        pad0 = padsDown(0);
        padheld0 = padsCurrent(0);
        pad1 = padsDown(1);
        padheld1 = padsCurrent(1);

        if (state != ST_TITLE || padheld0 || padheld1)
            mexeu = snes_vblank_count;

        if (demo) {
            u16 dm = demo_passo(pad0 | pad1 | padheld0 | padheld1);   /* seguro tambem: a carga perde o toque */
            if (dm == 1) {                 /* apertaram um botao: titulo */
                state = ST_TITLE;
                tela_titulo(menu_sel, start_stage, 0);
                musica_toca(MOD_13_ENJOY_THE_SILENCE);
                mexeu = snes_vblank_count;
                continue;
            }
            if (dm == 2) {                 /* acabou: do logo em diante, como ao ligar */
                logo_abertura();
                video_pronto = 1;
                state = ST_INTRO;
                intro_t = 0;
                continue;
            }
        }

        if (state == ST_INTRO) {
            /* abertura P&B simplificada: sequencia de frases do clipe ETS.
               intro_t conta frames; START pula direto pro titulo */
            if (intro_t == 0) {
                /* o video toca com o audio dele; a musica do jogo comeca com as frases
                   (ou com o titulo, se apertarem START) e continua no titulo */
                if (video_pronto == 0) video_carrega();    /* ao ligar, o logo ja carregou */
                video_pronto = 0;
                if (abertura_video()) {
                    state = ST_TITLE;
                    music_started = 1;
                    mexeu = snes_vblank_count;
                    tela_titulo(menu_sel, start_stage, 0);
                    musica_toca(MOD_13_ENJOY_THE_SILENCE);
                    continue;
                }
                musica_toca(MOD_13_ENJOY_THE_SILENCE);
                tela_intro(TX("The king walks the highlands", "O rei caminha nas terras altas"),
                           TX("with his deck chair...", "com sua espreguiçadeira..."), COR_BRANCO);
            }
            intro_t++;
            if (intro_t == 240)
                tela_intro(TX("One by one, his companions", "Um a um, os companheiros"),
                           TX("leave the scene...", "deixam a cena..."), COR_BRANCO);
            if (intro_t == 480)
                tela_intro(TX("Until only the king remains.", "Até só restar o rei."),
                           TX("And the whole kingdom falls silent.", "E o reino inteiro se cala."), COR_CINZA);
            if ((pad0 & KEY_START) || intro_t >= 720) {
                state = ST_TITLE;
                intro_t = 0;
                music_started = 1;  /* a musica da intro continua no titulo */
                tela_titulo(menu_sel, start_stage, 0);
            }
        }
        else if (state == ST_FORMATION) {
            /* tela de formacao: dados da fase, START comeca */
            if (!formation_drawn) {
                tela_formacao(current_stage);
                formation_drawn = 1;
                /* a musica da fase comeca aqui e segue pela fase, sem recomecar */
                spcStop();
                spcLoad(tracks[stages[current_stage].music]);
                som_golpes(tracks[stages[current_stage].music]);
                spcPlay(0);
                spcSetModuleVolume(MUSICA_VOL);
            } else if (formacao_passo(pad0, pad1)) {
                formation_drawn = 0;
                tela_limpa(TM_JOGO);  /* fica apagada ate o cenario carregar */
                state = ST_GAME;
                som_vozes();          /* so agora se sabe quem esta na fase */
                game_init();
            }
        }
        else if (state == ST_OVER) {
            if (over_fim == 0) {
                if (continue_passo(pad0 | pad1)) {
                    /* todos os que estavam na partida voltam com as vidas cheias */
                    vidas[0] = VIDAS;
                    if (p2_entrou) vidas[1] = VIDAS;
                    publico = 0;
                    formation_drawn = 0;
                    state = ST_FORMATION;      /* recomeca a fase pela escolha dos integrantes */
                    spcStop();
                }
            } else {
                /* fim de jogo: START (ou 15 segundos) volta ao titulo */
                over_t++;
                if (((pad0 | pad1) & KEY_START) || over_t > 900) {
                    state = ST_TITLE;
                    tela_titulo(menu_sel, start_stage, 0);
                    musica_toca(MOD_13_ENJOY_THE_SILENCE);
                }
            }
        }
        else if (state == ST_CLEAR) {
            if (((pad0 | pad1) & KEY_START) && (current_stage == 18 || current_stage == 21)) {
                state = ST_RITMO;
                rit_comeca(current_stage == 18 ? RIT_AFINACAO : RIT_DANCA);
            }
            else if ((pad0 | pad1) & KEY_START) {
                fase_avanca();
                if (current_stage >= NSTAGES) {
                    /* fim do bloco implementado: volta ao titulo */
                    state = ST_TITLE;
                    tela_titulo(menu_sel, start_stage, TX("STAGES 01 TO 24 COMPLETE", "FASES 01 A 24 COMPLETAS"));
                    musica_toca(MOD_13_ENJOY_THE_SILENCE);
                } else if (current_stage == 1) {
                    state = ST_DESPEDIDA;      /* fim da fase 01: Vince sai da banda */
                    desp_alan = 0;
                    tela_despedida();
                } else if (current_stage == 16) {
                    state = ST_DESPEDIDA;      /* fim da fase 16: Alan sai da banda */
                    desp_alan = 1;
                    tela_despedida_alan();
                } else {
                    state = ST_FORMATION;
                    spcStop();
                }
            }
        }
        else if (state == ST_DESPEDIDA) {
            u16 saiu_ja;
            saiu_ja = desp_alan ? despedida_passo_alan() : despedida_passo();
            if (saiu_ja || ((pad0 | pad1) & KEY_START)) {
                state = ST_FORMATION;
                spcStop();
            }
        }
        else if (state == ST_RITMO) {
            if (rit_passo(pad0 | pad1)) {
                if (rit_tipo == RIT_TEMPO) {
                    state = ST_FIM;
                    fim_pag = 0;               /* a musica da fase continua na cena do telhado */
                    tela_fim_pag(0);
                } else {
                    fase_avanca();
                    state = ST_FORMATION;
                    spcStop();
                }
            }
        }
        else if (state == ST_FIM) {
            if (fim_passo(pad0 | pad1)) {
                if (fim_pag == FP_TEMPO) {
                    state = ST_HOMENAGEM;
                    hom_inicia();
                } else if (fim_pag + 1 < FIM_PAGS) {
                    fim_pag++;
                    tela_fim_pag(fim_pag);
                } else {
                    state = ST_TITLE;          /* Enjoy the Silence ja esta tocando */
                    tela_titulo(menu_sel, start_stage, TX("STAGES 01 TO 24 COMPLETE", "FASES 01 A 24 COMPLETAS"));
                }
            }
        }
        else if (state == ST_HOMENAGEM) {
            if (hom_passo(pad0, padheld0, pad1, padheld1)) {
                state = ST_FIM;
                fim_pag = FP_FLETCH;
                tela_fim_pag(fim_pag);
            }
        }
        else if (state == ST_TITLE) {
            {
                if (!music_started) {
                    musica_toca(MOD_13_ENJOY_THE_SILENCE);
                    music_started = 1;
                }
                /* codigo secreto: libera a escolha de fase */
                {
                    u16 ia = cod_i;
                    if (codigo_passo(pad0)) {
                        fase_liberada = 1;
                        som(SX_AUTOG);
                        fase_pinta(menu_sel);
                        pad0 = 0;                     /* o A final nao faz mais nada */
                    } else if (ia >= 4 && ia < 8 && cod_i == ia + 1) {
                        pad0 &= ~(KEY_LEFT | KEY_RIGHT);   /* no meio do codigo: lados nao trocam o idioma */
                    }
                }
                if (pad0 & KEY_UP) {
                    if (menu_sel == MENU_FASE) { }
                    else if (menu_sel == MENU_START && fase_liberada) menu_sel = MENU_FASE;
                    else menu_sel = menu_sel ? menu_sel - 1 : MENU_ITENS - 1;
                    if (menu_sel == MENU_CONTINUE && progresso == 0) menu_sel = MENU_START;
                    som(SX_MENU);
                    menu_pinta(menu_sel);
                } else if (pad0 & KEY_DOWN) {
                    if (menu_sel == MENU_FASE) menu_sel = MENU_START;
                    else menu_sel = menu_sel == MENU_ITENS - 1 ? 0 : menu_sel + 1;
                    if (menu_sel == MENU_CONTINUE && progresso == 0) menu_sel = MENU_SOUNDTEST;
                    som(SX_MENU);
                    menu_pinta(menu_sel);
                }
                /* na fase: os lados trocam o numero */
                if (menu_sel == MENU_FASE) {
                    if ((pad0 & KEY_LEFT) && start_stage > 0) { start_stage--; som(SX_MENU); fase_pinta(menu_sel); }
                    if ((pad0 & KEY_RIGHT) && start_stage < NSTAGES - 1) { start_stage++; som(SX_MENU); fase_pinta(menu_sel); }
                }
                /* em CONTINUE: qualquer fase ja alcancada */
                if (menu_sel == MENU_CONTINUE) {
                    if ((pad0 & KEY_LEFT) && cont_fase > 0) { cont_fase--; som(SX_MENU); cont_pinta(menu_sel); }
                    if ((pad0 & KEY_RIGHT) && cont_fase < progresso) { cont_fase++; som(SX_MENU); cont_pinta(menu_sel); }
                }
                /* 20 segundos sem ninguem mexer: demonstracao, e depois a abertura */
                parado = snes_vblank_count - mexeu;
                if (parado >= snes_fps * ESPERA_TITULO) {
                    demo_comeca();
                    state = ST_GAME;
                    continue;
                }
                /* LANGUAGE: START, A ou os lados trocam o idioma */
                if (menu_sel == MENU_LANGUAGE &&
                    (pad0 & (KEY_START | KEY_A | KEY_LEFT | KEY_RIGHT))) {
                    idioma = idioma == IDIOMA_EN ? IDIOMA_PT : IDIOMA_EN;
                    som(SX_PEGA);
                    titulo_idioma(menu_sel);
                    salva_grava();
                }
                if ((pad0 & KEY_START) && menu_sel != MENU_LANGUAGE) {
                    som_agora(SX_PEGA, 16);
                    if (menu_sel == MENU_SOUNDTEST) {
                        abre_soundtest();
                        mexeu = snes_vblank_count;
                        tela_titulo(menu_sel, start_stage, 0);
                        musica_toca(MOD_13_ENJOY_THE_SILENCE);
                    } else {
                        /* jogo novo ou continuacao: vidas cheias, so o jogador 1 */
                        vidas[0] = VIDAS;
                        vidas[1] = 0;
                        p2_entrou = 0;
                        publico = 0;
                        devocao[0] = 0;
                        devocao[1] = 0;
                        pers[0] = DAVE;
                        pers[1] = MARTIN;
                        reserva[0] = MARTIN;
                        reserva[1] = NINGUEM;
                        /* entra no jogo: tela de formacao antes da fase */
                        current_stage = start_stage;
                        if (menu_sel == MENU_CONTINUE) current_stage = cont_fase;
                        state = ST_FORMATION;
                        spcStop();
                    }
                }
            }
        } else if (state == ST_GAME && pausa) {
            if (((pad0 | pad1) & KEY_START)) { pausa = 0; hc_tudo = 1; som(SX_MENU); }
            else if ((pad0 | pad1) & KEY_SELECT) {     /* desiste: volta ao titulo */
                pausa = 0;
                state = ST_TITLE;
                tela_titulo(menu_sel, start_stage, 0);
                musica_toca(MOD_13_ENJOY_THE_SILENCE);
            }
        } else if (state == ST_GAME) {
            framecnt++;
            if (current_stage == 5) {           /* telao de Stripped: um rosto a cada 20 s */
                telao_t++;
                if (telao_t >= 1200) { telao_t = 0; telao_c++; if (telao_c >= 4) telao_c = 0; }
            }
            if (current_stage == 14) {          /* Walking in My Shoes: furia ao ficar vermelho */
                u16 jj;
                for (jj = 0; jj < 2; jj++) {
                    u16 hpj;
                    if (jj == 0) { if (!player.active) continue; hpj = player.hp; }
                    else { if (!player2.active) continue; hpj = player2.hp; }
                    if (hpj <= 1 && !furia_feita[jj]) { furia_feita[jj] = 1; furia_t[jj] = 600; }
                    else if (hpj > 1) { furia_feita[jj] = 0; furia_t[jj] = 0; }
                    if (furia_t[jj]) furia_t[jj]--;
                }
            }
            if (current_stage == 16) {          /* It's No Good: o corredor escuro */
                if (camx >= 1120 && camx < 1760) {
                    if (!abismo_on) { abismo_on = 1; setBrightness(4); }
                } else if (abismo_on) {
                    abismo_on = 0;
                    setBrightness(15);
                }
            }
            if (current_stage == 13) {          /* Halo: placas H A L O */
                u16 hk;
                for (hk = 0; hk < 4; hk++)
                    if (!halo_letras[hk] && dist(player.x, halo_x[hk]) < 22) {
                        halo_letras[hk] = 1;
                        publico_sobe(500);
                        coracao_poe(halo_x[hk], 140);
                    }
                if (halo_letras[0] & halo_letras[1] & halo_letras[2] & halo_letras[3]) {
                    if (!halo_todas) { halo_todas = 1; publico_sobe(3000); }
                }
            }
            if (current_stage == 19 && caixa_hp > 0) {   /* Precious: escolta da caixinha */
                u8 ei2;
                Fighter *ex;
                ex = enemies;
                for (ei2 = 0; ei2 < MAXE; ei2++) {
                    if (ex->active && ex->hp > 0 && dist(ex->x, camx + 184) < 34) {
                        caixa_t++;
                        if (caixa_t >= 30) { caixa_t = 0; caixa_hp--; coracao_poe(camx + 176, 140); }
                    }
                    ex++;
                }
            }
            if (ftipo == TP_ESC && !wave_lock) {
                s16 ty = player.y - 165;
                if (player2.active && player2.y < player.y) ty = player2.y - 165;
                if (ty < camy) {
                    s16 d = camy - ty;
                    if (d > 4) d = 4;
                    camy -= d;
                }
                if (camy < 0) camy = 0;
                if (camy > ESC_H - 224) camy = ESC_H - 224;
                if (camy <= esc_gat) { wave_lock = 1; onda_comeca(); }
            }
            if (shake_t) shake_t--;
            if (current_stage == 13) {          /* Halo: lencos no varal */
                u16 lk;
                for (lk = 0; lk < 3; lk++)
                    if (!lenco[lk] && dist(player.x, lenco_x[lk]) < 24) {
                        u8 ei3;
                        Fighter *el;
                        lenco[lk] = 1;          /* arrancado: cega quem esta perto */
                        publico_sobe(300);
                        el = enemies;
                        for (ei3 = 0; ei3 < MAXE; ei3++) {
                            if (el->active && dist(el->x, lenco_x[lk]) < 80) el->tonto = 120;
                            el++;
                        }
                    }
            }
            if (current_stage == 17) {          /* o Inquilino Palido foge da luz das arandelas */
                u8 ei4;
                Fighter *et;
                et = enemies;
                for (ei4 = 0; ei4 < MAXE; ei4++) {
                    if (et->active && et->tipo == T_SEGURANCA) {
                        u16 lq;
                        for (lq = 0; lq < 3; lq++)
                            if (quartos[lq] && dist(et->x, lamp_x[lq]) < 100) {
                                if (et->x >= lamp_x[lq]) et->x += 5; else et->x -= 5;
                                et->espera = 60;
                            }
                    }
                    et++;
                }
            }
            if (current_stage == 5 && carro_hp > 0) {   /* bonus Desmanche: carro velho em 30 s */
                if (carro_on) {
                    if (carro_t) carro_t--;
                    if (carro_t == 0) { carro_on = 0; carro_hp = 0; }
                    else if (player.state == FS_PUNCH && player.t == 3 && dist(player.x, 760) < 46) {
                        carro_hp--;
                        som(SX_FORTE);
                        coracao_poe(760, 130);
                        if (carro_hp == 0) {
                            carro_on = 0;
                            publico_sobe(2000);
                            obj_novo(OB_ROSA, 760, 170, 2);
                        }
                    }
                } else if (dist(player.x, 760) < 100) {
                    carro_on = 1; carro_t = 1800;
                }
            }
            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) { pausa = 1; hc_tudo = 1; som(SX_MENU); }
            /* o jogador 2 entra quando apertar START */
            if (!p2_entrou && (pad1 & KEY_START)) {
                s16 nx = player.x - 24;
                if (nx < camx + XMIN) nx = camx + XMIN;
                p2_entrou = 1;
                vidas[1] = VIDAS;
                fighter_reset(&player2, nx, 185, 0);
                player2.inv = 120;
                /* em dupla ninguem reveza: o jogador 2 assume o reserva do jogador 1 */
                if (reserva[0] != NINGUEM) {
                    pers[1] = reserva[0];
                    player2.hp = res_hp[0];
                } else {
                    pers[1] = outro_integrante();
                }
                reserva[0] = NINGUEM;
                reserva[1] = NINGUEM;
            }
            if (aud == 1) {                     /* fase 02: os botoes vao para a audicao */
                aud_passo(pad0 | pad1);
                pad0 = 0; pad1 = 0; padheld0 = 0; padheld1 = 0;
            }
            if (preso_t[0]) { pad0 = preso_pad(0, pad0); padheld0 = 0; }     /* na redoma: so escapar */
            if (preso_t[1]) { pad1 = preso_pad(1, pad1); padheld1 = 0; }
            if (demo) {                         /* a CPU aperta os botoes pelos dois */
                demo_joga(&player);
                pad0 = demo_pad; padheld0 = demo_held;
                demo_joga(&player2);
                pad1 = demo_pad; padheld1 = demo_held;
            }
            troca(&player, 0, pad0);
            troca(&player2, 1, pad1);
            /* maquina de estados dos jogadores + input */
            fighter_statemachine(&player);
            fighter_input(&player, pad0, padheld0);
            if (player2.active) {
                fighter_statemachine(&player2);
                fighter_input(&player2, pad1, padheld1);
            }
            /* jogadores tambem podem acertar um ao outro? nao: coop */
            enemy_update();
            if (mix_t == 0) tiros_passo();
            golpes_passo();
            chefes_passo();
            mec_passo();
            if (pausa == 0) som_passo();        /* na pausa, quem toca e o fim do laco */
            objs_passo();
            if (ftipo == TP_ESC) esc_prepara();
            else cen_prepara();

            /* ninguem mais tem vidas: fim de jogo */
            if (!player.active && !player2.active) {
                state = ST_OVER;
                spcFadeModuleVolume(20, 0);   /* (velocidade, alvo): a musica some */
                tela_continue();
            }

            /* camera: segue o player quando ele passa do centro */
            if (!wave_lock) {
                s16 target = player.x - 100;
                if (player2.active && player2.x > player.x)
                    target = player2.x - 100;
                if (ftipo != TP_ESC && target > camx) camx = target;
                if (ftipo == TP_AUTO) {   /* rolagem automatica */
                    auto_resto++;
                    if (auto_resto >= 2) { auto_resto = 0; if (auto_cam < CAM_MAX) auto_cam++; }
                    if (auto_cam > camx) camx = auto_cam;
                }
                if (camx < 0) camx = 0;
                if (camx > CAM_MAX) camx = CAM_MAX;
                if (player.x < camx + XMIN) player.x = camx + XMIN;
                if (player2.active && player2.x < camx + XMIN) player2.x = camx + XMIN;
                /* ao chegar no gatilho, a camera trava e a onda comeca */
                if (ftipo != TP_ESC &&
                    camx + 216 >= gatilho &&
                    !(current_stage == 16 && camx >= 1120 && camx < 1760)) {
                    wave_lock = 1;
                    lock_x = gatilho + 8;
                    onda_comeca();
                }
            } else if (onda_passo()) {
                /* onda limpa: destrava e avanca */
                wave_lock = 0;
                wave++;
                gatilho += ONDA_PASSO;
                if (ftipo == TP_ESC) {
                    /* ESC: sobe a montanha; depois de 2 ondas vai ao chefe no cume */
                    if (wave == 2) { wave = 8; esc_gat = 8; }
                    else esc_gat -= 230;
                }
                if (wave >= NUM_WAVES) {
                    wave = 0;
                    if (ftipo == TP_FIM) {
                        /* Ghosts Again: a partida contra o Tempo antes do final */
                        state = ST_RITMO;
                        rit_comeca(RIT_TEMPO);
                    } else {
                        /* fase completa: restaura BG texto e mostra clear */
                        state = ST_CLEAR;
                        if (current_stage == 19 && caixa_hp > 0) publico_sobe(3000);   /* caixinha salva */
                        if (current_stage == 13 && circo_fas >= 4) publico_sobe(3000);  /* encantou os fas */
                        tela_completa(current_stage);
                    }
                }
            }
        }

        if (state == ST_GAME) hud_texto();
        if (state == ST_GAME && current_stage == 14) {   /* Dave fica vermelho conforme apanha */
            u16 niv = CORACOES - (player.hp > CORACOES ? CORACOES : player.hp);
            if (furia_t[0] && (framecnt & 4)) niv = 5;
            pal_vez = pal_tinta + (niv << 5);
        }
        if (state == ST_TITLE || state == ST_FORMATION || pausa) som_passo();
        spcProcess();
        if (state == ST_GAME && bgloaded == 2) hud_pisca_prepara();
        WaitForVBlank();
        envia_quadros();
        if (state == ST_HOMENAGEM) hom_vblank();
        if (ftipo == TP_ESC && bgloaded == 2 && state == ST_GAME) esc_envia();
        if (state == ST_GAME && bgloaded == 2) {
            /* logo no inicio do vblank, com a camera dos sprites que estao saindo agora */
            if (ftipo == TP_ESC) {
                bgSetScroll(0, 0, (camy + ((shake_t & 1) ? 3 : 0)) & 511);
                bgSetScroll(1, 0, ((camy >> 2) + ((shake_t & 2) ? 1 : 0)) & 511);
            } else {
                bgSetScroll(0, (cam_tela + ((shake_t & 1) ? 3 : 0)) & 511, (shake_t & 2) ? 2 : 0);
                bgSetScroll(1, ((cam_tela >> 2) + ((shake_t & 1) ? 1 : 0)) & 511, CEN_BG2_Y + ((shake_t & 2) ? 1 : 0));   /* fundo a 1/4 da velocidade */
            }
            if (ftipo != TP_ESC) cen_envia();
            hud_pisca();
            if (current_stage == 14) dmaCopyCGram(pal_vez, 128 + PAL_JOGADOR * 16, 32);
        }

        if (state == ST_FORMATION && formation_drawn) formacao_desenha();
        if (state == ST_GAME) {
            if (bgloaded == 0) {
                bgloaded = 1;  /* este vblank flushou o texto limpo */
            } else if (bgloaded == 1) {
                /* copia o cenario da fase com a tela DESLIGADA (forced blank) */
                setScreenOff();
                dmaCopyVram((u8 *)stg_til[current_stage], CEN_GFX,
                            (u16)(stg_tile[current_stage] - stg_til[current_stage]));
                dmaCopyVram((u8 *)stg_far[current_stage], CEN_BG2, 4096);
                if (ftipo == TP_ESC) {
                    esc_inicia();
                } else {
                    /* o anel inteiro (64 colunas) com a tela ainda apagada */
                    u16 i;
                    for (i = 0; i < 64; i++) {
                        cen_le(i);
                        cen_grava(i);
                    }
                    cen_prox = 64;
                    cen_pronta = 0;
                }
                cam_tela = camx;
                if (ftipo == TP_ESC) {
                    bgSetScroll(0, 0, camy & 511);
                    bgSetScroll(1, 0, (camy >> 2) & 511);
                } else {
                    bgSetScroll(0, cam_tela & 511, 0);
                    bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);
                }
                /* sem a paleta 1 (cores 16 a 31): sao as cores do texto do placar */
                dmaCopyCGram((u8 *)stg_pal[current_stage], 0, 32);
                dmaCopyCGram((u8 *)stg_pal[current_stage] + 64, 32, 192);
                bgSetGfxPtr(0, CEN_GFX);
                bgSetGfxPtr(1, CEN_GFX);
                bgSetMapPtr(0, CEN_BG1, (ftipo == TP_ESC) ? SC_32x64 : SC_64x32);
                bgSetMapPtr(1, CEN_BG2, SC_64x32);
                *(vuint8 *)0x212C = 0x17;  /* BG1 + BG2 + BG3 (placar) + sprites */
                bgloaded = 3;       /* religa a tela no proximo frame */
            } else if (bgloaded == 3) {
                setScreenOn();
                bgloaded = 2;
            }
            hud_desenha();
            game_draw();
            spr_fim();
            cam_tela = camx;
        }
    }

    return 0;
}
