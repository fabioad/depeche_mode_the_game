/*----------------------------------------------------------------------------
    Depeche Mode Soundtest - versao de palco
    Abertura -> LISTA (escolher) -> PALCO (tocando, com visualizador)

    As imagens e os dados do visualizador saem de recursos/gerar.py.
----------------------------------------------------------------------------*/
#include <snes.h>
#include "audio/soundbank.h"
#include "soundtest_data.h"

#define R8(a) (*(vuint8 *)(a))
#define R16(a) (*(vuint16 *)(a))

// mapa da VRAM (enderecos em words)
#define VR_BG12 0x0000
#define VR_BG3 0x4000
#define VR_M1_LIST 0x6000 // 32x64
#define VR_M1_SHOW 0x6800
#define VR_M2_BARS 0x6C00
#define VR_M3_LIST 0x7000
#define VR_M3_SHOW 0x7400
#define VR_M3_OPEN 0x7800

#define PRIO 0x2000
#define PAL3(p) ((p) << 10)

#define SC_OPEN 0
#define SC_LIST 1
#define SC_SHOW 2

#define MU_STOP 0  // nada tocando
#define MU_WAIT 1  // vai carregar daqui a pouco
#define MU_START 2 // esperando o SPC comecar
#define MU_PLAY 3
#define MU_PAUSE 4

#define AUTO_OPEN 1500 // 25 s na abertura sem ninguem mexer -> toca sozinho
#define AUTO_LIST 1200 // 20 s na lista sem ninguem mexer -> vai para o palco
#define VOLUME 200
#define DELAY_SKIP 30 // da para pular varias seguidas antes de carregar
#define DELAY_END 90 // pausa entre uma musica e outra
#define FIRST_SONG 12  // musica que o modo automatico usa para comecar

extern char SOUNDBANK__0;
void drawBars(void);

u8 *songBank[] = {(u8 *)&song_0, (u8 *)&song_1, (u8 *)&song_2};

u16 barLev[16];
u16 barMap[320];
u16 barTgt[16];
u16 lvlTab[16];

u8 hdScroll[16];
u8 hdCol0[20];
u8 hdCol1[152];
u8 hdCol2[152];
u8 hdCol3[152];

u16 foot[64];   // rodape da lista (linhas 22-23)
u16 panel[64];  // tempo + progresso do palco (linhas 22-23)
u16 strip[128]; // linha "tocando agora" no BG1 da lista
u16 songPal[PAL_WORDS];

u16 scene, music;
static u16 sair;   /* volta ao titulo */
u16 cur, sel;      // musica atual / selecionada
u16 waitLoad, startCnt;
u16 ordPos, row, rowAcc, rowLen, orders;
u16 fr60, tMin, tS10, tS1;
u16 totMin, totS10, totS1;
u16 rowEnd; // linha em que a musica acaba
u16 progStep, progPx, progDrawn;
u16 pulse, frames, idle, repeat;
s16 scrollY;
u16 dirtyText, dirtyStrip, dirtySel, dirtyState, dirtyPal;
u16 bright;
u16 *palSrc;
u8 *textSrc;
u16 stateBuf[20];
u16 blink;
u16 haltCnt; // quadros ate parar/pausar de verdade (depois do fade)
u16 pad, padHit;

/*--------------------------------------------------------------- utilitarios */

void cgram(u16 *src, u16 first, u16 bytes)
{
    dmaCopyCGram((u8 *)src, first, bytes);
}

// copia as cores da musica s (27 words) para a RAM
void readPal(u16 s)
{
    u16 *p = (u16 *)&pal_song;
    u16 i, o;
    o = s * PAL_WORDS;
    for (i = 0; i < PAL_WORDS; i++)
        songPal[i] = p[o + i];
}

void putTile2(u16 *buf, u16 col, u16 tile, u16 attr)
{
    buf[col] = tile | attr;
    buf[col + 32] = (tile + 1) | attr;
}

void putClock(u16 *buf, u16 col, u16 m, u16 s10, u16 s1, u16 attr)
{
    putTile2(buf, col, T3_CLOCK + m + m, attr);
    putTile2(buf, col + 1, T3_CLOCK + 20, attr);
    putTile2(buf, col + 2, T3_CLOCK + s10 + s10, attr);
    putTile2(buf, col + 3, T3_CLOCK + s1 + s1, attr);
}

/*----------------------------------------------------------- tabelas de HDMA */

// uma entrada "n linhas, cor c no indice idx"; devolve o proximo deslocamento
u16 hdPut(u8 *t, u16 o, u16 n, u16 idx, u16 c)
{
    t[o] = n;
    t[o + 1] = idx;
    t[o + 2] = idx;
    t[o + 3] = c;
    t[o + 4] = c >> 8;
    return o + 5;
}

// posicoes (em bytes) das entradas que mudam de cor
u16 offBar, offStrip;

void hdBuildCol(u8 *t, u16 k)
{
    u16 *f = (u16 *)&list_fade;
    u16 o, i, idx;
    idx = 64 + k;
    o = hdPut(t, 0, 56, idx, 0);
    for (i = 0; i < 12; i++)
        o = hdPut(t, o, 4, idx, f[i * 4 + k - 1]);
    offBar = o;
    o = hdPut(t, o, 16, idx, 0);
    for (i = 12; i > 0; i--)
        o = hdPut(t, o, 4, idx, f[(i - 1) * 4 + k - 1]);
    o = hdPut(t, o, 8, idx, 0);
    offStrip = o;
    o = hdPut(t, o, 16, idx, 0);
    o = hdPut(t, o, 1, idx, 0);
    t[o] = 0;
}

void hdColor(u8 *t, u16 o, u16 c)
{
    t[o + 3] = c;
    t[o + 4] = c >> 8;
}

void hdBuild(void)
{
    u16 o;
    o = hdPut(hdCol0, 0, 104, 0, 0);
    o = hdPut(hdCol0, o, 16, 0, 0);
    o = hdPut(hdCol0, o, 1, 0, 0);
    hdCol0[o] = 0;
    hdBuildCol(hdCol1, 1);
    hdBuildCol(hdCol2, 2);
    hdBuildCol(hdCol3, 3);

    // rolagem do BG1: lista ate a linha 168, depois a linha "tocando agora"
    hdScroll[0] = 127;
    hdScroll[3] = 41;
    hdScroll[6] = 1;
    hdScroll[7] = 319 & 0xFF;
    hdScroll[8] = 319 >> 8;
    hdScroll[9] = 0;
}

void hdScrollSet(void)
{
    u16 v = (scrollY - 41) & 0x3FF;
    hdScroll[1] = v;
    hdScroll[2] = v >> 8;
    hdScroll[4] = v;
    hdScroll[5] = v >> 8;
}

// obs.: so funcionam com endereco constante; o 816-tcc nao zera o banco de um
// ponteiro montado a partir de uma variavel u16
#define HD_CHANNEL(reg, mode, dest, tab) \
    R8(reg) = mode;                      \
    R8(reg + 1) = dest;                  \
    R16(reg + 2) = (u16)tab;             \
    R8(reg + 4) = 0x7E;

#define VOFS(reg, v) \
    R8(reg) = (v);   \
    R8(reg) = (v) >> 8;

void hdOn(void)
{
    HD_CHANNEL(0x4310, 2, 0x0E, hdScroll);
    HD_CHANNEL(0x4320, 3, 0x21, hdCol0);
    HD_CHANNEL(0x4330, 3, 0x21, hdCol1);
    HD_CHANNEL(0x4340, 3, 0x21, hdCol2);
    HD_CHANNEL(0x4350, 3, 0x21, hdCol3);
    R8(0x420C) = 0x3E;
}

/*------------------------------------------------- envios durante o vblank */

// palco: eclipse, barras e texto na cor do disco (direto da ROM)
void upPal(void)
{
    cgram(palSrc, 33, 30);
    cgram(palSrc + 15, 49, 10);
    cgram(palSrc + 20, 9, 6);
}

void stripColor(void)
{
    readPal(cur);
    hdColor(hdCol1, offStrip, songPal[20]);
    hdColor(hdCol2, offStrip, songPal[21]);
    hdColor(hdCol3, offStrip, songPal[22]);
}

// lista: faixa da musica selecionada
void upSel(void)
{
    readPal(sel);
    hdColor(hdCol0, 5, songPal[23]);
    hdColor(hdCol1, offBar, songPal[24]);
    hdColor(hdCol2, offBar, songPal[25]);
    hdColor(hdCol3, offBar, songPal[26]);
}

void buildState(void)
{
    u16 t, i;
    t = T3_ST_LOAD;
    if (music == MU_PLAY)
        t = T3_ST_PLAY;
    if (music == MU_PAUSE)
        t = T3_ST_PAUSE;
    for (i = 0; i < 20; i++)
        stateBuf[i] = (t + i) | PRIO | PAL3(2);
    dirtyState = 1;
}

void buildStrip(void)
{
    u16 *m = (u16 *)&map1_list;
    u16 i, o;
    for (i = 0; i < 64; i++)
        strip[i] = 0;
    if (music == MU_STOP)
        return;
    o = (8 + cur + cur) * 32;
    for (i = 2; i < 22; i++)
    {
        strip[i] = m[o + i];
        strip[32 + i] = m[o + 32 + i];
    }
}

void buildFoot(void)
{
    u16 i, a, b, n;
    for (i = 0; i < 64; i++)
        foot[i] = PRIO;
    if (music == MU_STOP)
    {
        a = T3_INVITE;
        b = T3_INVITE + 30;
        for (i = 1; i < 31; i++)
        {
            foot[i] = a | PRIO | PAL3(0);
            foot[i + 32] = b | PRIO | PAL3(0);
            a++;
            b++;
        }
        return;
    }
    for (i = 0; i < 3; i++)
    {
        n = barLev[2 + i * 5] >> 2;
        if (n > 8)
            n = 8;
        putTile2(foot, 22 + i, T3_MINI + n + n, PRIO | PAL3(2));
    }
    putClock(foot, 26, tMin, tS10, tS1, PRIO | PAL3(2));
}

void buildPanel(void)
{
    u16 i, px, n;
    putClock(panel, 2, tMin, tS10, tS1, PRIO | PAL3(0));
    if (progPx == progDrawn)
        return;
    progDrawn = progPx;
    px = progPx;
    for (i = 7; i < 25; i++)
    {
        n = 8;
        if (px < 8)
            n = px;
        px -= n;
        panel[i] = (T3_PROG + n) | PRIO | PAL3(2);
    }
}

void resetPanel(void)
{
    u16 i;
    for (i = 0; i < 64; i++)
        panel[i] = PRIO;
    putClock(panel, 26, totMin, totS10, totS1, PRIO | PAL3(3));
    progPx = 0;
    progDrawn = 999;
    buildPanel();
}

/*------------------------------------------------------------------ musica */

void clearBars(void)
{
    u16 i;
    for (i = 0; i < 16; i++)
        barTgt[i] = 1;
}

// O driver deixa notas soando quando para no meio; por isso o volume desce antes.
// (a biblioteca le os parametros invertidos: aqui e velocidade, depois alvo)
void fadeTo(u16 vol, u16 speed)
{
    spcFadeModuleVolume(speed, vol);
}

// troca de musica: mostra o nome na hora e carrega o som "delay" quadros depois
void setSong(u16 s, u16 delay)
{
    u16 t;
    cur = s;
    sel = s;
    if (music != MU_STOP)
    {
        if (delay == DELAY_END)
            fadeTo(0, 3); // fim natural: some devagar
        else
            fadeTo(0, 40);
    }
    haltCnt = 0;
    music = MU_WAIT;
    waitLoad = delay;
    orders = songOrders[s];
    rowLen = songRow88[s];
    progStep = songProg[s];
    rowEnd = songEnd[s];
    tMin = 0;
    tS10 = 0;
    tS1 = 0;
    fr60 = 0;
    t = songSecs[s];
    totMin = 0;
    while (t >= 60)
    {
        t -= 60;
        totMin++;
    }
    totS10 = 0;
    while (t >= 10)
    {
        t -= 10;
        totS10++;
    }
    totS1 = t;
    clearBars();
    resetPanel();
    buildStrip();
    textSrc = songBank[s >> 3];
    textSrc += (s & 7) * SZ_SONG;
    palSrc = (u16 *)&pal_song;
    palSrc += s * PAL_WORDS;
    stripColor();
    buildState();
    dirtyText = 2;
    dirtyPal = 1;
    dirtyStrip = 1;
    dirtySel = 1;
}

void nextSong(u16 delay)
{
    if (cur == NUM_TRACKS - 1)
        setSong(0, delay);
    else
        setSong(cur + 1, delay);
}

void prevSong(u16 delay)
{
    if (cur == 0)
        setSong(NUM_TRACKS - 1, delay);
    else
        setSong(cur - 1, delay);
}

void stopSong(void)
{
    fadeTo(0, 40);
    haltCnt = 14;
    music = MU_STOP;
    clearBars();
    buildStrip();
    dirtyStrip = 1;
}

void togglePause(void)
{
    if (music == MU_PLAY)
    {
        fadeTo(0, 40);
        haltCnt = 14;
        music = MU_PAUSE;
        clearBars();
        buildState();
    }
    else if (music == MU_PAUSE)
    {
        if (haltCnt == 0)
            spcResumeMusic();
        haltCnt = 0;
        fadeTo(VOLUME, 40);
        music = MU_PLAY;
        buildState();
    }
}

// le a linha atual do visualizador (16 faixas de 4 bits)
void loadRow(void)
{
    const u8 *p;
    u16 i, v;
    p = ordData[cur];
    v = p[ordPos];
    p = vizData[cur];
    p += (v << 9) + (row << 3);
    for (i = 0; i < 16; i += 2)
    {
        v = *p++;
        barTgt[i] = lvlTab[v & 15];
        barTgt[i + 1] = lvlTab[v >> 4];
    }
    if (barTgt[1] > 30)
        pulse = 7;
    v = ordPos * progStep;
    v += (row * progStep) >> 6;
    progPx = v >> 8;
}

void musicFrame(void)
{
    u16 pos;

    if (haltCnt)
    {
        haltCnt--;
        if (haltCnt == 0)
        {
            if (music == MU_PAUSE)
                spcPauseMusic();
            else
                spcStop();
        }
    }
    if (music == MU_WAIT)
    {
        if (waitLoad)
        {
            waitLoad--;
            return;
        }
        spcLoad(cur);
        spcSetModuleVolume(VOLUME);
        spcPlay(0);
        music = MU_START;
        startCnt = 0;
        return;
    }
    if (music == MU_START)
    {
        startCnt++;
        if (startCnt > 3 && (R8(0x2142) & 0x20))
        {
            music = MU_PLAY;
            ordPos = 0;
            row = 0;
            rowAcc = 0;
            loadRow();
            buildState();
        }
        return;
    }
    if (music != MU_PLAY)
        return;

    pos = R8(0x2143);
    if (pos != ordPos && pos < orders)
    {
        if (pos < ordPos)
        {
            nextSong(DELAY_END); // a musica recomecaria: passa para a proxima
            return;
        }
        ordPos = pos;
        row = 0;
        rowAcc = 0;
        loadRow();
    }
    else
    {
        rowAcc += 256;
        if (rowAcc >= rowLen && row < 63)
        {
            rowAcc -= rowLen;
            row++;
            loadRow();
        }
    }
    if ((ordPos << 6) + row >= rowEnd)
    {
        nextSong(DELAY_END);
        return;
    }
    if (++fr60 == snes_fps)
    {
        fr60 = 0;
        if (++tS1 == 10)
        {
            tS1 = 0;
            if (++tS10 == 6)
            {
                tS10 = 0;
                tMin++;
            }
        }
    }
}

/*--------------------------------------------------------- um quadro completo */

void barsFrame(void)
{
    u16 i, l, t;
    for (i = 0; i < 16; i++)
    {
        l = barLev[i];
        t = barTgt[i];
        if (t > l)
            l += ((t - l) >> 1) + 1;
        else if (l > t)
            l--;
        if (l > BAR_MAX)
            l = BAR_MAX;
        barLev[i] = l;
    }
}

void frame(void)
{
    WaitForVBlank();

    // --- vblank: so DMA, o resto fica para depois
    R8(0x2100) = bright;
    if (dirtyText == 2)
        dmaCopyVram(textSrc, VR_BG3 + T3_TITLE * 8, SZ_TITLE + SZ_ALBUM);
    else if (dirtyText == 1)
        dmaCopyVram(textSrc + SZ_TITLE + SZ_ALBUM, VR_BG3 + T3_NUM * 8, SZ_NUM);
    else if (scene != SC_LIST)
        dmaCopyVram((u8 *)barMap, VR_M2_BARS + 5 * 32, 640);
    if (scene == SC_LIST)
        dmaCopyVram((u8 *)foot, VR_M3_LIST + 22 * 32, 128);
    else if (scene == SC_SHOW)
        dmaCopyVram((u8 *)panel, VR_M3_SHOW + 22 * 32, 128);
    if (dirtyPal)
        upPal();
    if (dirtyState)
    {
        dmaCopyVram((u8 *)stateBuf, VR_M3_SHOW + 32 + 20, 20);
        dmaCopyVram((u8 *)(stateBuf + 10), VR_M3_SHOW + 64 + 20, 20);
    }
    if (dirtyStrip)
        dmaCopyVram((u8 *)strip, VR_M1_LIST + 62 * 32, 128);
    if (blink == 1)
        cgram((u16 *)&pal_base + 1, 17, 6);
    else if (blink == 2)
        cgram((u16 *)&pal_base + 5, 17, 6);
    if (scene == SC_LIST)
    {
        hdScrollSet();
        if (dirtySel)
            upSel();
        dirtySel = 0;
    }
    else
        R8(0x2132) = 0xE0 | pulse;
    if (dirtyText)
        dirtyText--;
    dirtyPal = 0;
    dirtyState = 0;
    dirtyStrip = 0;
    blink = 0;

    // --- resto do quadro
    frames++;
    pad = padsCurrent(0);
    padHit = padsDown(0);
    musicFrame();
    spcProcess();
    barsFrame();
    if (scene == SC_LIST)
        buildFoot();
    else
    {
        drawBars();
        if (scene == SC_SHOW)
            buildPanel();
        if (pulse && (frames & 1))
            pulse--;
    }
}

void fadeOut(void)
{
    while (bright)
    {
        bright--;
        if (bright)
            bright--;
        frame();
    }
    WaitForVBlank();
    R8(0x2100) = 0x80;
}

void fadeIn(void)
{
    while (bright < 15)
    {
        bright++;
        frame();
    }
}

/*------------------------------------------------------------------- telas */

void enterScene(u16 s)
{
    u16 m3;
    fadeOut();
    R8(0x420C) = 0;
    setPaletteColor(0, 0);
    scene = s;
    VOFS(0x210E, 0x3FF);
    VOFS(0x2110, 0x3FF);
    VOFS(0x2112, 0x3FF);
    R8(0x2132) = 0xE0;
    if (s == SC_LIST)
    {
        bgSetMapPtr(0, VR_M1_LIST, SC_32x64);
        bgSetMapPtr(2, VR_M3_LIST, SC_32x32);
        R8(0x212C) = 0x05;
        R8(0x2131) = 0x00;
        scrollY = sel << 4;
        hdScrollSet();
        upSel();
        buildFoot();
        WaitForVBlank(); // ligar HDMA no meio do quadro suja a paleta
        hdOn();
    }
    else
    {
        m3 = VR_M3_SHOW;
        if (s == SC_OPEN)
            m3 = VR_M3_OPEN;
        bgSetMapPtr(0, VR_M1_SHOW, SC_32x32);
        bgSetMapPtr(2, m3, SC_32x32);
        R8(0x212C) = 0x07;
        R8(0x2131) = 0x01; // o brilho do pulso soma so no eclipse (BG1)
        drawBars();
    }
    idle = 0;
    fadeIn();
}

void scrollFrame(void)
{
    s16 goal;
    u16 d;
    goal = sel << 4;
    if (goal > scrollY)
    {
        d = goal - scrollY;
        scrollY += (d + 3) >> 2;
    }
    else if (goal < scrollY)
    {
        d = scrollY - goal;
        scrollY -= (d + 3) >> 2;
    }
}

void listFrame(void)
{
    u16 hit;
    frame();
    hit = padHit;

    // direcional com repeticao automatica
    if (pad & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT))
    {
        repeat++;
        if (repeat > 18)
        {
            repeat = 14;
            hit |= pad & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT);
        }
    }
    else
        repeat = 0;

    if (hit & KEY_DOWN)
    {
        sel++;
        if (sel == NUM_TRACKS)
        {
            sel = 0; // da a volta sem rebobinar a lista
            scrollY -= NUM_TRACKS * 16;
        }
        dirtySel = 1;
    }
    else if (hit & KEY_UP)
    {
        if (sel == 0)
        {
            sel = NUM_TRACKS;
            scrollY += NUM_TRACKS * 16;
        }
        sel--;
        dirtySel = 1;
    }
    else if (hit & (KEY_RIGHT | KEY_R))
    {
        sel += 5;
        if (sel > NUM_TRACKS - 1)
            sel = NUM_TRACKS - 1;
        dirtySel = 1;
    }
    else if (hit & (KEY_LEFT | KEY_L))
    {
        if (sel < 5)
            sel = 5;
        sel -= 5;
        dirtySel = 1;
    }
    scrollFrame();

    if (pad)
        idle = 0;
    else
        idle++;

    if (hit & KEY_B)
    {
        if (music != MU_STOP)
            stopSong();
        sair = 1;
        return;
    }
    if ((hit & (KEY_A | KEY_START | KEY_X | KEY_Y)) || (idle > AUTO_LIST && (music == MU_STOP || music == MU_PLAY)))
    {
        if (music == MU_STOP || (hit && sel != cur))
            setSong(sel, 24);
        else
            sel = cur;
        if (music == MU_PAUSE)
            togglePause();
        enterScene(SC_SHOW);
    }
}

void showFrame(void)
{
    frame();
    if (padHit & (KEY_A | KEY_START))
        togglePause();
    else if (padHit & (KEY_R | KEY_RIGHT | KEY_DOWN))
        nextSong(DELAY_SKIP);
    else if (padHit & (KEY_L | KEY_LEFT | KEY_UP))
        prevSong(DELAY_SKIP);
    else if (padHit & (KEY_B | KEY_SELECT))
    {
        sel = cur;
        enterScene(SC_LIST);
    }
}

void openFrame(void)
{
    u16 i, t;
    frame();
    // ondas calmas nas barras
    for (i = 0; i < 16; i++)
    {
        t = 8 + i;
        if (i < 8)
            t = 23 - i;
        t = ((frames >> 1) - t * 5) & 63; // ondas que saem do eclipse
        if (t > 31)
            t = 63 - t;
        barTgt[i] = 2 + (t >> 1);
    }
    // "Aperte START" piscando devagar
    if ((frames & 31) == 0)
        blink = (frames & 32) ? 1 : 2;
    idle++;
    if (padHit)
    {
        sel = 0;
        clearBars();
        enterScene(SC_LIST);
    }
    else if (idle > AUTO_OPEN)
    {
        clearBars();
        setSong(FIRST_SONG, 24);
        enterScene(SC_SHOW);
    }
}

void soundtest_abre(void)
{
    u16 i;

    sair = 0;
    /* console e SPC ja inicializados pelo jogo */
    R8(0x2100) = 0x80;
    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    R8(0x2100) = 0x80;

    dmaCopyVram((u8 *)&bg1_tiles, VR_BG12, LEN_BG1_TILES);
    dmaCopyVram((u8 *)&bg3_tiles, VR_BG3, LEN_BG3_TILES);
    dmaCopyVram((u8 *)&map1_list, VR_M1_LIST, LEN_MAP1_LIST);
    dmaCopyVram((u8 *)&map1_show, VR_M1_SHOW, LEN_MAP1_SHOW);
    dmaCopyVram((u8 *)&map3_list, VR_M3_LIST, LEN_MAP3_LIST);
    dmaCopyVram((u8 *)&map3_show, VR_M3_SHOW, LEN_MAP3_SHOW);
    dmaCopyVram((u8 *)&map3_open, VR_M3_OPEN, LEN_MAP3_OPEN);
    cgram((u16 *)&pal_base, 0, 256);

    bgSetGfxPtr(0, VR_BG12);
    bgSetGfxPtr(1, VR_BG12);
    bgSetGfxPtr(2, VR_BG3);
    bgSetMapPtr(1, VR_M2_BARS, SC_32x32);
    R8(0x2130) = 0x00;

    for (i = 0; i < 320; i++)
        barMap[i] = 0;
    for (i = 0; i < 16; i++)
    {
        lvlTab[i] = 1 + ((i * 42) >> 4);
        barLev[i] = 1;
    }
    clearBars();

    music = MU_STOP;
    cur = FIRST_SONG;
    sel = 0;
    bright = 0;
    frames = 0;
    pulse = 0;
    scene = SC_OPEN;
    palSrc = (u16 *)&pal_song;
    palSrc += FIRST_SONG * PAL_WORDS;
    blink = 1;
    haltCnt = 0;
    dirtyPal = 1;
    dirtyText = 0;
    dirtyStrip = 0;
    dirtySel = 0;
    dirtyState = 0;
    hdBuild();
    enterScene(SC_OPEN);

    while (!sair)
    {
        if (scene == SC_OPEN)
            openFrame();
        else if (scene == SC_LIST)
            listFrame();
        else
            showFrame();
    }
    fadeOut();          /* termina com a tela apagada */
    R8(0x420C) = 0;     /* desliga o HDMA da lista */
    R8(0x2131) = 0x00;
    R8(0x2132) = 0xE0;
    spcStop();
}
