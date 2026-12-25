/* final.h - depois da fase 24: a homenagem ao Fletch e os creditos (ROTEIRO, secao 12).
   Incluido por main.c. Desenhos: art/redesenho/final.py; sons soltos: tools/gera_sfx.py. */
#ifndef FINAL_H
#define FINAL_H

extern unsigned char bg25_til, bg25_tilend, bg25_pal, bg25_map, bg25_far;
extern unsigned char pal_eras, povo_til;

#define CORPO_ERAS   21      /* 0-5 epocas, 6-7 palmas, 8-10 andar, 11-12 aceno */
#define PAL_ERAS     1
#define COR15(r, g, b) ((r) | ((g) << 5) | ((b) << 10))

/* ---- a cena no telhado --------------------------------------------------------------- */
enum { HA_ANDA, HA_LUGAR, HA_SILENCIO, HA_PALMAS, HA_TECLADO, HA_FLETCH, HA_SOME };
#define HM_CAM 256           /* camera parada diante do tablado */
#define HM_PALMAS 16         /* palmas ate o teclado acender */
u16 hm_ato, hm_t, hm_n, hm_palma, hm_passo, hm_pal_ok, hm_som, hm_dica, hm_brilho, hm_clap;
u16 hm_c[2], hm_lado[2], hm_anda[2], hm_mexe[2];
s16 hm_x[2], hm_y[2], hm_fx, hm_povo;
u16 hm_p7[16];               /* paleta 7: predios, janelas, teclado (final.py) */
const u16 hm_lugar[2] = { 336, 436 };     /* Dave no pedestal, Martin na guitarra */

/* paleta do passo (0 = noite em preto e branco, 7 = amanhecer) com as luzes ja acesas */
void hom_cores(void) {
    u16 i;
    u8 *o = (u8 *)&bg25_pal + (hm_passo << 8) + 224;
    for (i = 0; i < 16; i++) {
        if (i >= 5 && i <= 11 && hm_n > i - 5) continue;      /* janela acesa */
        if ((i == 13 || i == 14) && hm_ato > HA_PALMAS) continue;
        hm_p7[i] = o[i << 1] | ((u16)o[(i << 1) + 1] << 8);
    }
    hm_pal_ok = 0;
}

void hom_palma(void) {
    hm_palma = 0;
    if (hm_ato == HA_PALMAS) {
        if (hm_n < 7) hm_p7[5 + hm_n] = COR15(25, 17, 7);
        else if (hm_n < 14) hm_p7[5 + hm_n - 7] = COR15(31, 28, 13);
        hm_n++;
    }
    hm_pal_ok = 0;
    spcEffect(2, hm_som, 0xD8);
}

/* pede o quadro q para o ator j; no maximo QD_MAX trocas por vblank */
void hom_quadro(u16 j, u16 q) {
    if (q == qd_pedido[j] || qd_livre == 0) return;
    qd_livre--;
    qd_pedido[j] = q;
}

void hom_spr(u16 j, s16 x, s16 y, u16 a) {
    if (x < -32 || x > 255) return;
    spr(x, y, qd_tile[j], a, 1);
    spr(x, y + 32, qd_tile[j] + 4, a, 1);
}

void hom_inicia(void) {
    u16 i, k;
    u8 *o, *d;
    setScreenOff();
    txtLimpa();
    spr_limpa();
    hud_vazio();
    dmaCopyVram((u8 *)&bg25_til, CEN_GFX, (u16)(&bg25_tilend - &bg25_til));
    dmaCopyVram((u8 *)&bg25_far, CEN_BG2, 4096);
    o = (u8 *)&bg25_map;
    for (i = 0; i < 64; i++) {
        d = (u8 *)cen_coluna;
        for (k = 0; k < CEN_COL; k++) *d++ = *o++;
        cen_grava(i);
    }
    dmaCopyVram((u8 *)&povo_til, 0x1000, 2048);
    dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
    dmaCopyCGram((u8 *)&pal_eras, 128 + PAL_ERAS * 16, 32);
    for (k = 0; k < 5; k++) { qd_pedido[k] = 0xFFFF; qd_feito[k] = 0xFFFF; }
    bgSetGfxPtr(0, CEN_GFX);
    bgSetGfxPtr(1, CEN_GFX);
    bgSetMapPtr(0, CEN_BG1, SC_64x32);
    bgSetMapPtr(1, CEN_BG2, SC_64x32);
    *(vuint8 *)0x212C = 0x17;
    hm_dica = txtCampo(12, 25, 8, FONTE_FINO);

    /* o som da palma e o do teclado entram depois dos golpes e das vozes da fase */
    hm_som = sx_qtd[som_n];
    for (k = 0; k < 2; k++) if (voz_de[k] != NINGUEM) hm_som++;
    spcSetBank((u8 *)&SFX_BANCO);
    spcLoadEffect(SX_PALMA);
    spcLoadEffect(SX_NOTA);
    spcSetBank((u8 *)&SOUNDBANK__0);

    camx = 0;
    hm_ato = HA_ANDA; hm_t = 0; hm_n = 0; hm_palma = 255; hm_passo = 0; hm_povo = 32;
    hm_brilho = 0; hm_clap = 0; hm_fx = 396;
    hm_c[0] = pers[0];
    hm_c[1] = (pers[0] == DAVE) ? MARTIN : DAVE;
    hm_x[0] = 60; hm_y[0] = 172;
    hm_x[1] = 24; hm_y[1] = 184;
    hm_lado[0] = 0; hm_lado[1] = 0;
    hm_anda[0] = 0; hm_anda[1] = 0;
    hom_cores();
}

/* anda ate (x, y); devolve 1 quando chegou */
u16 hom_vai(u16 j, s16 x, s16 y) {
    s16 v = 1 + (framecnt & 1);
    u16 ok = 1;
    if (hm_x[j] + 2 < x) { hm_x[j] += v; hm_lado[j] = 0; ok = 0; }
    else if (hm_x[j] > x + 2) { hm_x[j] -= v; hm_lado[j] = 1; ok = 0; }
    if (hm_y[j] + 1 < y) { hm_y[j]++; ok = 0; }
    else if (hm_y[j] > y + 1) { hm_y[j]--; ok = 0; }
    if (ok == 0) hm_mexe[j] = 1;
    return ok;
}

void hom_controla(u16 j, u16 held) {
    s16 v = 1 + (framecnt & 1);
    if ((held & PAD_DIR) == 0) return;
    if (held & KEY_LEFT)  { hm_x[j] -= v; hm_lado[j] = 1; }
    if (held & KEY_RIGHT) { hm_x[j] += v; hm_lado[j] = 0; }
    if (held & KEY_UP)    hm_y[j]--;
    if (held & KEY_DOWN)  hm_y[j]++;
    if (hm_x[j] < camx + 8) hm_x[j] = camx + 8;
    if (hm_x[j] > camx + 216) hm_x[j] = camx + 216;
    if (hm_y[j] < 156) hm_y[j] = 156;
    if (hm_y[j] > 208) hm_y[j] = 208;
    hm_mexe[j] = 1;
}

void hom_ato(u16 a) {
    hm_ato = a;
    hm_t = 0;
}

void hom_desenha(void) {
    u16 j, k, q, a;
    s16 x;
    qd_livre = QD_MAX;
    for (k = 0; k < 2; k++) {              /* quem esta mais perto da camera vem antes na OAM */
        j = k;
        if (hm_y[1] > hm_y[0]) j = 1 - k;
        if (hm_mexe[j]) {
            hm_anda[j]++;
            q = (hm_c[j] << 4) + passos[(hm_anda[j] >> 3) & 3];
        } else if (hm_palma < 48) {
            q = (CORPO_PALMAS << 4) + (hm_c[j] << 1);       /* DAVE e MARTIN: quadros 0 a 3 */
            if (hm_palma > 7) q++;
        } else q = (hm_c[j] << 4) + FR_WALK2;
        hom_quadro(j, q);
        a = hm_lado[j] ? 0x70 : 0x30;
        hom_spr(j, hm_x[j] - camx, hm_y[j] - 64, a);
    }
    if (hm_ato == HA_FLETCH && hm_t > 8) hom_spr(2, hm_fx - camx, 86, 0x20 | (PAL_ERAS << 1) | (hm_clap & 0x40));
    if (hm_povo < 32) {                    /* a plateia, atras das muretas */
        k = (hm_palma < 14) ? 4 : 0;
        a = 0x20 | (PAL_ERAS << 1);
        x = 52 + hm_povo;
        spr(322 - camx, x, TILE_INIMIGO + k, a, 1);
        spr(354 - camx, x, TILE_INIMIGO + 8 + k, a, 1);
        x -= 12;
        spr(440 - camx, x, TILE_INIMIGO + 8 + k, a | 0x40, 1);
        spr(476 - camx, x, TILE_INIMIGO + k, a | 0x40, 1);
    }
    spr_fim();
}

/* o Fletch passa pelas epocas, bate palmas com os dois, acena e sai andando */
void hom_fletch(void) {
    u16 q, e;
    hm_clap = 0;                           /* bit 0x40 = olhando para a esquerda */
    if (hm_t < 384) {                      /* seis epocas de 64 quadros, com uma troca que pisca */
        e = hm_t >> 6;
        q = e;
        if (e && (hm_t & 63) < 10 && (hm_t & 2)) q = e - 1;
    } else if (hm_t < 576) {               /* quatro palmas de 48 quadros */
        e = (hm_t - 384) % 48;
        if (e == 8) hom_palma();
        q = (e >= 8 && e < 16) ? 6 : 7;
    } else if (hm_t < 736) {               /* acena para um e para o outro */
        q = 11 + ((hm_t >> 3) & 1);
        if (hm_t < 656) hm_clap = 0x40;
    } else {
        q = 8 + ((hm_t >> 3) & 3);
        if (q == 11) q = 9;
        if (hm_t & 1) hm_fx++;
        hm_fx++;
        if ((hm_t & 3) == 0) hm_fx--;
    }
    hom_quadro(2, (CORPO_ERAS << 4) + q);
}

/* um quadro da cena; devolve 1 no fim */
u16 hom_passo(u16 pad0, u16 held0, u16 pad1, u16 held1) {
    u16 a, b, n;
    s16 c;
    framecnt++;
    hm_t++;
    if (hm_brilho < 15 && hm_ato < HA_SOME) { if ((framecnt & 3) == 0) { hm_brilho++; setBrightness(hm_brilho); } }
    if (hm_palma < 255) hm_palma++;
    hm_mexe[0] = 0; hm_mexe[1] = 0;
    if ((pad0 | pad1) & KEY_START) {       /* quem ja viu pode adiantar */
        if (hm_ato < HA_SOME && hm_brilho == 15) {
            if (hm_ato < HA_SILENCIO) spcFadeModuleVolume(20, 0);
            hom_ato(HA_SOME);
        }
    }
    if (hm_ato == HA_ANDA) {
        a = (vidas[0] == 0) ? 1 : 0;       /* so o jogador 2 chegou ao fim: ele conduz */
        b = 1 - a;
        hom_controla(a, a ? held1 : held0);
        if (a == 0 && p2_entrou && vidas[1]) hom_controla(1, held1);
        else if (dist(hm_x[a], hm_x[b]) > 44 || dist(hm_y[a], hm_y[b]) > 24)
            hom_vai(b, hm_x[a] - (hm_lado[a] ? -36 : 36), hm_y[a] > 196 ? 206 : hm_y[a] + 10);
        c = hm_x[a] - 100;
        if (c > HM_CAM) c = HM_CAM;
        if (c > camx) camx = c;
        if (hm_x[b] < camx + 8) hm_x[b] = camx + 8;
        n = camx >> 5;
        if (n > 7) n = 7;
        if (n != hm_passo) { hm_passo = n; hom_cores(); }
        if (camx == HM_CAM && hm_x[a] > 350) {
            hom_ato(HA_LUGAR);
            spcFadeModuleVolume(4, 0);     /* a musica vai sumindo */
        }
    } else if (hm_ato == HA_LUGAR) {
        n = 1;
        for (a = 0; a < 2; a++) if (hom_vai(a, hm_lugar[hm_c[a]], 176) == 0) n = 0;
        if (n || hm_t > 400) {
            for (a = 0; a < 2; a++) hm_lado[a] = hm_c[a];     /* os dois de frente para o teclado */
            hom_ato(HA_SILENCIO);
        }
    } else if (hm_ato == HA_SILENCIO) {
        if (hm_t > 300) {
            hom_ato(HA_PALMAS);
            txtEscreve(hm_dica, COR_BRANCO, CENTRO, BT_Y);
        }
    } else if (hm_ato == HA_PALMAS) {
        *(vuint8 *)0x212C = (hm_palma > 60 && (hm_t & 32)) ? 0x13 : 0x17;      /* o botao pisca */
        if (((pad0 | pad1) & (KEY_Y | KEY_X | KEY_A | KEY_B)) && hm_palma > 9 && hm_n < HM_PALMAS) hom_palma();
        if (hm_n >= 4 && hm_povo > 0 && (hm_t & 1)) hm_povo--;
        if ((hm_n >= HM_PALMAS && hm_palma > 40) || hm_t > 1200) {
            txtApaga(hm_dica);
            *(vuint8 *)0x212C = 0x17;
            for (a = 0; a < 7; a++) hm_p7[5 + a] = (a & 1) ? COR15(29, 21, 9) : COR15(31, 28, 13);
            hm_n = HM_PALMAS;
            hom_ato(HA_TECLADO);
            hm_p7[13] = COR15(31, 31, 29);                     /* o teclado se acende sozinho */
            hm_p7[14] = COR15(8, 28, 31);
            hm_pal_ok = 0;
            spcEffect(1, hm_som + 1, 0xD8);
        }
    } else if (hm_ato == HA_TECLADO) {
        if (hm_povo > 0 && (hm_t & 1)) hm_povo--;
        if (hm_t > 100) { hom_ato(HA_FLETCH); hom_quadro(2, CORPO_ERAS << 4); }
    } else if (hm_ato == HA_FLETCH) {
        hom_fletch();
        if (hm_fx > camx + 260) { hom_ato(HA_SOME); spcEffect(1, hm_som + 1, 0xC8); hm_brilho = 40; }
    } else {                               /* o teclado continua aceso; a tela escurece devagar */
        if (hm_brilho > 15) hm_brilho--;
        else if ((hm_t & 7) == 0) {
            if (hm_brilho == 0) return 1;
            hm_brilho--;
            setBrightness(hm_brilho);
        }
    }
    hom_desenha();
    return 0;
}

/* no vblank: rolagem e cores */
void hom_vblank(void) {
    bgSetScroll(0, camx, 0);
    bgSetScroll(1, camx >> 2, CEN_BG2_Y);
    if (hm_pal_ok == 0 && qd_n < 2) {
        hm_pal_ok = 1;
        dmaCopyCGram((u8 *)&bg25_pal + (hm_passo << 8), 0, 32);
        dmaCopyCGram((u8 *)&bg25_pal + (hm_passo << 8) + 64, 32, 160);    /* a 1 e do texto */
        dmaCopyCGram((u8 *)hm_p7, 112, 32);
    }
}

/* ---- telas de texto do final ---------------------------------------------------------- */
enum { FP_TEMPO, FP_FLETCH, FP_TODOS, FP_CRED1, FP_CRED2, FP_CRED3, FP_PARA, FP_FIM, FIM_PAGS };
/* quadros ate passar sozinha; 0 = espera START */
const u16 fim_dura[FIM_PAGS] = { 0, 720, 1200, 420, 420, 420, 420, 0 };
s16 td_x[5];
const u8 td_c[5] = { FLETCH, DAVE, MARTIN, ALAN, VINCE };
const s16 td_lugar[5] = { 112, 64, 160, 20, 204 };
const s16 td_vem[5]   = { 260, 64, 160, -36, 260 };
const u16 td_hora[5]  = { 60, 0, 0, 230, 330 };

void tela_fim_pag(u16 p) {
    u16 i;
    tela_limpa(TM_TEXTO);
    if (p == FP_TEMPO) {
        linha(3, FONTE_ROTULO, COR_DESTAQUE, "2023");
        linha(6, FONTE_TITULO, COR_BRANCO, TX("The game against Time", "Contra o Tempo"));
        linha(11, FONTE_TEXTO, COR_BRANCO, TX("Nobody wins against Time.", "Ninguém vence o Tempo."));
        linha(13, FONTE_TEXTO, COR_BRANCO, TX("He stands up, nods to the two", "Ele se levanta, cumprimenta os dois"));
        linha(15, FONTE_TEXTO, COR_BRANCO, TX("and walks away. Dawn is breaking.", "e vai embora. Está amanhecendo."));
        linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Continue", BT_START " Continuar"));
    } else if (p == FP_FLETCH) {
        linha(14, FONTE_TITULO, COR_BRANCO, "Andrew \"Fletch\" Fletcher");
        linha(17, FONTE_TEXTO, COR_DESTAQUE, "1961 - 2022");
        linha(20, FONTE_FINO, COR_BRANCO, TX("Founder, keyboard player and the mediator", "Fundador, tecladista e o mediador"));
        linha(22, FONTE_FINO, COR_BRANCO, TX("who kept the band together.", "que manteve a banda unida."));
        spr_flor(96, 32);
    } else if (p == FP_TODOS) {
        linha(4, FONTE_TITULO, COR_BRANCO, TX("All five on stage again.", "Os cinco outra vez."));
        dmaCopyCGram((u8 *)&luta_jog_pal, 128 + PAL_JOGADOR * 16, 32);
        dmaCopyCGram((u8 *)&pal_eras, 128 + PAL_ERAS * 16, 32);
        setPaletteColor(0, COR15(5, 4, 9));    /* no preto puro as roupas escuras sumiam */
        for (i = 0; i < 5; i++) { qd_pedido[i] = 0xFFFF; qd_feito[i] = 0xFFFF; td_x[i] = td_vem[i]; }
        musica_toca(MOD_13_ENJOY_THE_SILENCE);
        som_entrega();
        hm_som = sx_qtd[som_n];
        spcSetBank((u8 *)&SFX_BANCO);
        spcLoadEffect(SX_PALMA);
        spcSetBank((u8 *)&SOUNDBANK__0);
        hm_palma = 255;
    } else if (p == FP_CRED1) {
        linha(3, FONTE_TITULO, COR_DESTAQUE, "DEPECHE MODE");
        linha(6, FONTE_ROTULO, COR_BRANCO, "THE TRIBUTE GAME");
        linha(19, FONTE_FINO, COR_CINZA, TX("Created and programmed by", "Criação e programação"));
        linha(21, FONTE_TEXTO, COR_BRANCO, "FABIOADEV TECNOLOGIA");
        spr_flor(96, 76);
    } else if (p == FP_CRED2) {
        linha(4, FONTE_FINO, COR_CINZA, TX("Music", "Músicas"));
        linha(6, FONTE_TEXTO, COR_BRANCO, "Depeche Mode");
        linha(19, FONTE_FINO, COR_CINZA, TX("MIDI arrangements by fans,", "Arranjos em MIDI feitos por fãs,"));
        linha(21, FONTE_FINO, COR_CINZA, TX("with Super Nintendo sounds", "com timbres de Super Nintendo"));
        spr_flor(96, 76);
    } else if (p == FP_CRED3) {
        linha(5, FONTE_TEXTO, COR_BRANCO, TX("Unofficial, non-profit fan project", "Projeto de fã, não oficial, sem lucro"));
        linha(19, FONTE_FINO, COR_CINZA, TX("Songs, names and images", "Músicas, nomes e imagens"));
        linha(21, FONTE_FINO, COR_CINZA, TX("belong to their owners", "pertencem aos seus donos"));
        spr_flor(96, 76);
    } else if (p == FP_PARA) {
        linha(12, FONTE_TITULO, COR_BRANCO, TX("For Fletch.", "Para o Fletch."));
    } else {
        linha(8, FONTE_TITULO, COR_DESTAQUE, TX("THE END", "FIM"));
        linha(13, FONTE_TEXTO, COR_BRANCO, TX("Thank you for playing.", "Obrigado por jogar."));
        linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Back to title", BT_START " Voltar ao título"));
    }
    setBrightness(0);
    fim_t = 0;
}

/* os cinco voltam, um a um, e batem palmas no ritmo */
void todos_passo(void) {
    u16 i, q, j;
    s16 d;
    framecnt++;
    if (hm_palma < 255) hm_palma++;
    if (fim_t > 460 && (fim_t & 63) == 0) { hm_palma = 0; spcEffect(2, hm_som, 0x98); }
    qd_livre = QD_MAX;
    for (i = 0; i < 5; i++) {
        j = td_c[i];
        d = td_lugar[i] - td_x[i];
        if (d && fim_t > td_hora[i]) {
            if (d > 0) td_x[i]++; else td_x[i]--;
            q = passos[(framecnt >> 3) & 3];
            if (j == FLETCH) { if (q == FR_WALK1) q = 8; else if (q == FR_WALK3) q = 10; else q = 9; }
        } else if (hm_palma < 40) {
            q = (hm_palma < 8) ? 0 : 1;
            if (j == FLETCH) q += 6;
            else q += (CORPO_PALMAS << 4) + (j << 1) - (j << 4);     /* a conta de baixo soma o corpo */
        } else q = (j == FLETCH) ? 5 : FR_WALK2;
        q += ((j == FLETCH) ? CORPO_ERAS : j) << 4;
        hom_quadro(i, q);
        hom_spr(i, td_x[i], 104, (d < 0) ? 0x70 | ((j == FLETCH) ? PAL_ERAS << 1 : 0) : 0x30 | ((j == FLETCH) ? PAL_ERAS << 1 : 0));
    }
    spr_fim();
}

/* devolve 1 quando a ultima tela terminou */
u16 fim_passo(u16 pad) {
    u16 b, dura;
    fim_t++;
    b = fim_t >> 1;
    if (b < 16) setBrightness(b);
    if (fim_pag == FP_TODOS) todos_passo();
    dura = fim_dura[fim_pag];
    if (dura) {
        if (fim_t + 30 > dura) setBrightness((dura - fim_t) >> 1);
        if (fim_t >= dura) return 1;
    }
    return fim_t > 45 && (pad & KEY_START);
}

#endif
