/* mecanicas.h - o que as fases 02 a 05 tem de proprio (ROTEIRO, secao 11.2). Incluido por main.c.
   02 tinta que muda o integrante e a audicao que traz o Alan
   03 executivos que roubam os itens do chao
   04 gangues que brigam entre si e fazem as pazes se ninguem bater nelas
   05 fardos de jornal na esteira (plataformas que andam) e boatos que atordoam
   Desenhos: art/redesenho/mecanicas.py. As variaveis usadas pelo motor ficam em main.c. */
#ifndef MECANICAS_H
#define MECANICAS_H

/* ---- avisos: usam a linha do nome do chefe ---- */
char *aviso_en[6] = {
    "AUDITION: A B X Y ON THE NOTES", "ALAN JOINS THE BAND!", "THE BAND PLAYS ON!",
    "DON'T HIT: THEY'LL MAKE UP", "TOLERANCE +5000", "STOP THE THIEF!"
};
char *aviso_pt[6] = {
    "AUDIÇÃO: A B X Y NAS NOTAS", "ALAN ENTRA NA BANDA!", "A BANDA SEGUE JUNTA!",
    "NÃO BATA: ELES SE ACERTAM", "TOLERÂNCIA +5000", "PEGA LADRÃO!"
};
void aviso(u16 n, u16 t) {
    aviso_n = n;
    aviso_t = t;
}

/* ---- fase 02: tinta ---- */
#define FX_BORRAO 268        /* mec_tinta.bin: amarelo, azul e vermelho, de 16 em 16 tiles */
#define FX_POCA   256        /* blocos de 32x32 */
#define FX_ALVO   316
#define FX_TECLAS 320
#define MAXPOCA 3
s16 poca_x[MAXPOCA], poca_y[MAXPOCA];
u16 poca_c[MAXPOCA], poca_t[MAXPOCA];      /* cor e tempo ate secar, em 3 quadros */
u16 poca_i = 0, poca_v = 0;

/* 1 amarelo = rapido; 2 azul = lento; 3 vermelho = forte; 10 segundos */
void tinge(u16 j, u16 c) {
    if (j > 1) return;
    tinta_cor[j] = c;
    tinta_t[j] = 600;
    som(c == 2 ? SX_QUEDA : SX_PEGA);
}

void poca_poe(s16 x, s16 y, u16 c) {
    poca_x[poca_i] = x;
    poca_y[poca_i] = y;
    poca_c[poca_i] = c;
    poca_t[poca_i] = 160;
    poca_i++;
    if (poca_i >= MAXPOCA) poca_i = 0;
}

/* ---- fase 02: a audicao. As notas correm para o alvo; vale a letra de cada uma ---- */
#define AUD_NOTAS 8
#define AUD_PASSO 64         /* pontos entre as notas: uma a cada 32 quadros */
#define AUD_ALVO  56
#define AUD_Y     84
const u16 aud_bt[4] = { KEY_A, KEY_B, KEY_X, KEY_Y };
const u8 aud_letra[4] = { 0, 1, 23, 24 };
u16 aud_t, aud_i, aud_ok, aud_seq[AUD_NOTAS];

void aud_comeca(void) {
    u16 k;
    aud = 1;
    aud_t = 0;
    aud_i = 0;
    aud_ok = 0;
    for (k = 0; k < AUD_NOTAS; k++) aud_seq[k] = rnd() & 3;
    aviso(1, 900);
}

void aud_fim(void) {
    u16 k, vida;
    aud = 2;
    publico_sobe(aud_ok * 300 + (aud_ok == AUD_NOTAS ? 2000 : 0));
    som(SX_AUTOG);
    vida = (aud_ok > 4) ? CORACOES : 3;
    if (pers[0] != ALAN && pers[1] != ALAN && reserva[0] != ALAN && player2.active == 0) {
        reserva[0] = ALAN;                 /* fica no revezamento: SELECT troca */
        res_hp[0] = vida;
        res_t[0] = 0;
        aviso(2, 240);
        return;
    }
    for (k = 0; k < 2; k++) {
        if (lut[k].active && lut[k].hp < vida) lut[k].hp = vida;
        devocao[k] = DEV_MAX;
    }
    aviso(3, 240);
}

void aud_passo(u16 pad) {
    s16 x;
    u16 d;
    aud_t++;
    x = 232 + aud_i * AUD_PASSO;
    x -= aud_t << 1;
    if (aud_t < 24) return;
    pad &= KEY_A | KEY_B | KEY_X | KEY_Y;
    d = dist(x, AUD_ALVO);
    if (pad && d < 26) {
        if (d < 13 && pad == aud_bt[aud_seq[aud_i]]) {
            aud_ok++;
            som(SX_PEGA);
            coracao_poe(camx + AUD_ALVO + 4, AUD_Y - 8);
        } else som(SX_AR);
        aud_i++;
    } else if (x < AUD_ALVO - 14) {
        aud_i++;
        som(SX_AR);
    }
    if (aud_i >= AUD_NOTAS) aud_fim();
}

/* ---- fase 03: mao-grande ---- */
u16 ob_idade[MAXOBJ];
Objeto *ob_alvo = 0;         /* item esquecido no chao: o proximo a ser roubado */

/* o executivo apanhou: devolve em dobro */
void larga_roubo(Fighter *f) {
    u16 t = leva[f->n];
    leva[f->n] = 0;
    obj_novo(t, f->x - 14, f->y, 0);
    obj_novo(t, f->x + 14, f->y, 0);
    publico_sobe(200);
    aviso_n = 0;
}

/* chamada por ia(); 1 = ja decidiu este quadro */
u16 mao_grande(Fighter *e) {
    Objeto *o;
    if (e->state > FS_WALK) return 0;
    if (leva[e->n]) {                          /* foge para a borda mais perto */
        ia_held = KEY_RIGHT;
        if (camx > 160 && e->x < camx + 112) ia_held = KEY_LEFT;
        return 1;
    }
    if (ob_alvo == 0) return 0;
    o = ob_alvo;
    if (dist(o->x, e->x) < 12 && dist(o->y, e->y) < 8) {
        ob_alvo = 0;
        if (o->tipo == OB_NADA) return 0;
        leva[e->n] = o->tipo;
        o->tipo = OB_NADA;
        objs_n--;
        muda(e, FS_PEGA, FR_AGACHA);
        som(SX_PEGA);
        aviso(6, 150);
    } else ia_vai(e, o->x, o->y);
    return 1;
}

/* ---- fase 04: as gangues ---- */
u16 de_gangue(Fighter *f) {
    return f->tipo == T_GANGUE || f->tipo == T_GANGUE2;
}

void pazes(void) {
    Fighter *e = enemies;
    u16 k;
    paz = 2;
    for (k = 0; k < MAXE; k++) {
        if (e->active && de_gangue(e)) {
            coracao_poe(e->x + 12, e->y - 70);
            if (e->state != FS_KDOWN) muda(e, FS_IDLE, FR_IDLE);
            e->tonto = 0;
        }
        e++;
    }
    som(SX_AUTOG);
    publico_sobe(5000);
    aviso(5, 240);
}

/* chamada por ia(): so para as gangues, enquanto ninguem bateu nelas */
void ia_gangue(Fighter *e) {
    Fighter *d = enemies;
    u16 k;
    if (e->state > FS_WALK) return;
    if (paz == 2) {                            /* saem juntas */
        ia_held = KEY_RIGHT;
        return;
    }
    for (k = 0; k < MAXE; k++) {
        if (d->active && d->tipo != e->tipo && de_gangue(d)) {
            e->hflip = (d->x < e->x) ? 1 : 0;
            if (dist(e->x, camx + 112) > 70) ia_vai(e, camx + 112, 172);      /* a briga e no meio da tela */
            else if (dist(d->x, e->x) < 16) {                                 /* um em cima do outro: abre espaco */
                ia_held = (e->tipo == T_GANGUE) ? KEY_LEFT : KEY_RIGHT;
            } else if (dist(d->x, e->x) < 30 && dist(d->y, e->y) < 8) {
                if (e->espera == 0 && d->state <= FS_WALK) {
                    ia_pad = PAD_ATAQUE;
                    e->espera = 50 + (rnd() & 31);
                }
            } else ia_vai(e, d->x, d->y);
            return;
        }
        d++;
    }
    if (dist(e->x, camx + 112) > 80) ia_vai(e, camx + 112, 172);     /* espera a rival */
}

/* o soco de uma gangue na outra: doi, mas nao tira vida nem conta como golpe do jogador */
u16 briga_soco(Fighter *f) {
    Fighter *d = enemies;
    u16 k;
    for (k = 0; k < MAXE; k++) {
        if (d->active && d->tipo != f->tipo && de_gangue(d) && d->state <= FS_WALK) {
            if (dist(d->x, f->x) < 34 && dist(d->y, f->y) < 12) {
                faisca(d);
                som(SX_INIMIGO);
                muda(d, FS_HURT, FR_DOR);
            }
        }
        d++;
    }
    return 0;
}

/* a onda tem as duas gangues? */
void paz_onda(void) {
    u16 k, t, g;
    paz = 0;
    paz_px = 0;
    if (current_stage != 3 || wave >= NUM_WAVES - 1) return;
    g = 0;
    for (k = 0; k < on_n; k++) {
        t = fase_ondas[on_i + k];
        if (t < 3) g |= t;
    }
    if (g != 3) return;
    paz = 1;
    paz_t = 0;
    aviso(4, 600);
}

/* ---- fase 05: esteira e boatos ---- */
#define FX_FARDO 256
#define FX_BOATO 264
#define FX_FURO  268
/* mp_on, mp_x (um fardo por vez) ficam em main.c; piso() e esteira_leva() em gfx/rapido.asm */
u16 mp_dir, mp_t, mp_novo;
s16 bo_x, bo_y;
u16 bo_t, bo_on;         /* 0 = nenhum, 1 = flutua, 2 = furado */
const u8 bo_sobe[8] = { 0, 2, 4, 5, 6, 5, 4, 2 };

/* o fardo parou de sustentar f: cai em pe */
void piso_cai(Fighter *f) {
    s16 h = chao_f[f->n];
    chao_f[f->n] = 0;
    f->z = h;
    f->vz = 0;
    f->voa = 0;
    if (f->state == FS_KDOWN) return;
    solta(f);
    muda(f, FS_JUMP, FR_DESCIDA);
    f->bateu = 0;
}

void esteira_passo(void) {
    Fighter *f;
    u16 k, r;
    s16 dx;
    if (mp_on == 0) {
        if (mp_t) { mp_t--; return; }
        if ((framecnt & 15) || chefe_on) return;
        if (player2.active && bo_on) return;   /* com dois jogadores, um de cada vez: nao pesa */
        if (chao_em(camx + 270) || chao_em(camx + 330)) return;
        mp_on = 1;
        mp_novo = 1;
        mp_x = camx + 290;
        mp_dir = 1;
        return;
    }
    if ((framecnt & 1) == 0) return;
    if (chao_em(mp_x - 34)) mp_dir = 0;        /* encostou no palco: volta */
    if (mp_dir) dx = -1; else dx = 1;
    mp_x += dx;
    r = esteira_leva(dx);
    if (r) {                                   /* alguem em cima */
        f = lut;
        for (k = 0; k < 5; k++) {
            if (r & 1) piso_cai(f);
            else if (chao_f[k] == MP_ALT && f->active) {
                prende(f);
                if (k < 2 && mp_novo) { mp_novo = 0; publico_sobe(100); }
            }
            r >>= 1;
            f++;
        }
    }
    if (mp_x < camx - 50 || mp_x > camx + 300) { mp_on = 0; mp_t = player2.active ? 240 : 90; }
}

/* o boato anda e e conferido a cada dois quadros; o fardo usa os outros */
void boatos_passo(void) {
    Fighter *p;
    u16 k;
    s16 z;
    if (framecnt & 1) return;
    if (bo_on == 0) {
        if (bo_t) { bo_t--; return; }
        if (wave_lock == 0 || chefe_on) return;
        if (player2.active && mp_on) return;
        bo_on = 1;
        bo_x = camx + 262;
        bo_y = 158 + (rnd() & 31);
        return;
    }
    if (bo_on == 2) {                       /* furado: some logo */
        bo_t--;
        if (bo_t == 0) { bo_on = 0; bo_t = 60 + (rnd() & 63); }
        return;
    }
    bo_x--;
    if (framecnt & 2) bo_x--;
    if (bo_x < camx - 40) { bo_on = 0; bo_t = 60; return; }
    p = lut;
    for (k = 0; k < 2; k++) {
        if (p->active && dist(p->x, bo_x) < 30 && dist(p->y, bo_y) < 13) {
            z = p->z + chao_f[k];
            if (p->state == FS_PUNCH || p->state == FS_JCHUTE || p->state == FS_PROPRIO || p->state == FS_ESPECIAL) {
                bo_on = 2;                  /* desmentido */
                bo_t = 8;
                som(SX_SOCO1);
                publico_sobe(100);
                return;
            }
            if (dist(p->x, bo_x) < 18 && z < 320 && p->inv == 0 && p->state < FS_KDOWN) {
                bo_on = 2;
                bo_t = 8;
                som(SX_QUEDA);
                p->tonto = 150;                /* atordoado: os lados trocam */
                return;
            }
        }
        p++;
    }
}

/* ---- tudo junto ---- */
void mec_zera(void) {
    u16 k;
    aviso_n = 0;
    aviso_t = 0;
    aud = 0;
    paz = 0;
    paz_px = 0;
    for (k = 0; k < 2; k++) {
        tinta_cor[k] = 0; tinta_t[k] = 0;
    }
    mp_on = 0;
    mp_t = 60;
    bo_on = 0;
    bo_t = 45;
    for (k = 0; k < MAXPOCA; k++) poca_t[k] = 0;
    for (k = 0; k < MAXOBJ; k++) ob_idade[k] = 0;
    ob_alvo = 0;
    for (k = 0; k < 5; k++) leva[k] = 0;
}

void mec_passo(void) {
    Fighter *f;
    u16 j, k;
    if (aviso_t) {
        aviso_t--;
        if (aviso_t == 0) aviso_n = 0;
    }
    if (current_stage == 0 || current_stage > 4) return;
    if (current_stage == 1) {
        f = lut;
        for (j = 0; j < 2; j++) {
            if (tinta_t[j]) {
                tinta_t[j]--;
                if (tinta_t[j] == 0) tinta_cor[j] = 0;
            }
            f++;
        }
        poca_v++;                              /* uma poca por quadro */
        if (poca_v >= MAXPOCA) poca_v = 0;
        k = poca_v;
        if (poca_t[k]) {
            poca_t[k]--;
            f = lut;
            for (j = 0; j < 2; j++) {
                if (f->active && f->z == 0 && dist(f->x, poca_x[k]) < 16 && dist(f->y, poca_y[k]) < 8) {
                    tinge(j, poca_c[k]);
                    poca_t[k] = 0;
                }
                f++;
            }
        }
        /* no meio da fase, com a tela livre */
        if (aud == 0 && wave == 4 && wave_lock == 0) aud_comeca();
    } else if (current_stage == 2) {
        Objeto *o = objs;
        if ((framecnt & 15) == 0) {             /* quem ficou mais de 2,5 s no chao, na tela */
            ob_alvo = 0;
            for (k = 0; k < MAXOBJ; k++) {
                if (o->tipo && o->tipo != OB_PEDESTAL && dist(o->x, camx + 112) < 104) {
                    ob_idade[k]++;
                    if (ob_idade[k] > 10) ob_alvo = o;
                } else ob_idade[k] = 0;
                o++;
            }
        }
        if ((leva[2] | leva[3] | leva[4]) == 0) return;
        f = enemies;
        for (k = 2; k < 5; k++) {
            if (leva[k]) {
                if (f->active == 0) leva[k] = 0;
                else if (dist(f->x, camx + 112) > 146) { leva[k] = 0; f->active = 0; }      /* fugiu com o item */
            }
            f++;
        }
    } else if (current_stage == 3) {
        if (paz == 1) {
            j = 0;
            f = enemies;
            for (k = 0; k < MAXE; k++) {
                if (f->active && de_gangue(f)) j = 1;
                f++;
            }
            if (j) paz_t++;
            paz_px = (paz_t >> 5) * 7;          /* 600 quadros = 126 de 128 pontos */
            if (paz_t >= 600) { paz_px = 0; pazes(); }
        } else if (paz == 2) {
            f = enemies;
            for (k = 0; k < MAXE; k++) {
                if (f->active && de_gangue(f) && f->x > camx + 250) f->active = 0;
                f++;
            }
        }
    } else {
        esteira_passo();
        boatos_passo();
    }
}

/* na frente dos lutadores */
void desenha_mec(void) {
    Fighter *f;
    u16 k;
    s16 x, y;
    if (current_stage == 1) {
        f = lut;
        for (k = 0; k < 2; k++) {
            if (f->active && tinta_cor[k] && (tinta_t[k] > 120 || (framecnt & 4))) {
                x = f->x - camx;
                y = f->y - ((f->z + chao_f[k]) >> 3);
                spr16(x + 8, y - 44, FX_BORRAO + ((tinta_cor[k] - 1) << 4), ATTR_X2);
            }
            f++;
        }
        if (aud == 1) {
            spr16(AUD_ALVO, AUD_Y, FX_ALVO, ATTR_X2);
            spr16(AUD_ALVO - 8, AUD_Y - 18, FX_TECLAS, ATTR_X2);
            spr16(AUD_ALVO + 8, AUD_Y - 18, FX_TECLAS + 4, ATTR_X2);
            for (k = aud_i; k < AUD_NOTAS; k++) {
                x = 232 + k * AUD_PASSO;
                x -= aud_t << 1;
                if (x > 240) break;
                spr16(x, AUD_Y, TILE_NOTA, ATTR_X2);
                letra(x + 4, AUD_Y + 18, LETRA[aud_letra[aud_seq[k]]]);
            }
        }
    } else if (current_stage == 2) {
        if ((leva[2] | leva[3] | leva[4]) == 0) return;
        f = enemies;
        for (k = 2; k < 5; k++) {
            if (leva[k] && f->active) {
                x = f->x - camx;
                if (x > -24 && x < SCREEN_W) spr16(x + 8, f->y - ((f->z + chao_f[k]) >> 3) - 78, TILE_ITEM + ((leva[k] - 1) << 2), 0x30);
            }
            f++;
        }
    } else if (current_stage == 4) {
        if (bo_on) {
            x = bo_x - camx;
            y = bo_y - 74 - bo_sobe[(framecnt >> 3) & 7];
            bloco32(x, y, bo_on == 2 ? FX_FURO : FX_BOATO, ATTR_X2);
            if (bo_on == 1) sombra(x, bo_y - 5);
        }
    }
}

/* atras de tudo */
void desenha_mec_chao(void) {
    u16 k;
    s16 x;
    if (current_stage == 1) {
        for (k = 0; k < MAXPOCA; k++) {
            if (poca_t[k] > 30 || (poca_t[k] & 2)) {
                x = poca_x[k] - camx;
                if (x > -32 && x < SCREEN_W) {
                    bloco32(x, poca_y[k] - 12, FX_POCA + ((poca_c[k] - 1) << 2), ATTR_X2);
                }
            }
        }
    } else if (current_stage == 4) {
        if (mp_on) {
            x = mp_x - camx - 16;
            bloco32(x, 123, FX_FARDO, ATTR_X2);
            bloco32(x + 32, 123, FX_FARDO + 4, ATTR_X2);
            bloco32(x, 155, FX_FARDO + 64, ATTR_X2);
            bloco32(x + 32, 155, FX_FARDO + 68, ATTR_X2);
        }
    }
}

#endif
