/* golpes.h - o que cada integrante tem de proprio (ROTEIRO, secao 6): o golpe do botao X,
   a provocacao (L ou R) e o especial. Incluido por main.c.

              X                          provocacao (extra)         especial
   DAVE    pirueta, dos dois lados    encanta fas de mais longe  avanca girando o pedestal
   MARTIN  nota (ate a fase 8), riff  balada: adormece em volta  coro: ondas na tela toda
   FLETCH  palmas: atordoa em volta   mediacao: coracoes para o  reuniao: puxa o parceiro, os
                                      parceiro, uma vez por fase dois ficam invenciveis
   ALAN    tres notas em leque        Devocao para o parceiro    mixagem: para a cena e acerta todos
   VINCE   arpejo de tres notas       encanta fas de mais longe  letras giram em volta dele */
#ifndef GOLPES_H
#define GOLPES_H

#define CORPO_PALMAS 20      /* dois quadros por integrante: maos juntas, maos abertas (final.py) */
#define TILE_NOTA 442        /* 16x16; a onda sao os dois tiles seguintes */
#define TILE_ONDA 446

enum { G_PROPRIO = 8, G_DESLIZA };       /* f->golpe em FS_PROPRIO */
enum { NT_NADA, NT_NOTA, NT_RIFF, NT_CORO };

typedef struct {
    s16 x, y, z;             /* z em pixels */
    s16 vy;                  /* linhas a cada 4 quadros */
    u16 tipo, vdir, vel;     /* vel em pixels por quadro */
    u16 t, dano, n;
    u16 pegou;               /* bit de cada inimigo que ja levou (ondas atravessam) */
} Nota;
#define MAXNOTA 6
Nota notas[MAXNOTA];
u16 notas_n = 0;
u16 x_t[2];                  /* espera do golpe do X */
u16 mix_t = 0;               /* Mixagem: quadros que faltam com a cena parada */
Fighter *mix_f = 0;
u16 letras_t[2];             /* Speak & Spell: quadros que faltam */
u16 med_usada[2];            /* mediacao: uma vez por fase */

const u8 x_espera[NBANDA] = { 60, 50, 170, 70, 70 };
/* volta das letras: 16 posicoes, raio 30 x 12 */
const s16 volta_x[16] = { 30, 28, 21, 11, 0, -11, -21, -28, -30, -28, -21, -11, 0, 11, 21, 28 };
const s16 volta_y[16] = { 0, 5, 8, 11, 12, 11, 8, 5, 0, -5, -8, -11, -12, -11, -8, -5 };

void spr16(s16 x, s16 y, u16 t, u16 a);

void golpes_limpa(void) {
    u16 k;
    for (k = 0; k < MAXNOTA; k++) notas[k].tipo = NT_NADA;
    notas_n = 0;
    mix_t = 0;
    for (k = 0; k < 2; k++) { x_t[k] = 0; letras_t[k] = 0; med_usada[k] = 0; }
    for (k = 0; k < 5; k++) dorme[k] = 0;
}

/* anda no meio de um golpe, sem cair do palco nem no buraco */
void desliza(Fighter *f, u16 esq, u16 v) {
    s16 ox = f->x;
    if (esq) f->x -= v; else f->x += v;
    prende(f);
    if (no_buraco(f->x, f->y)) { f->x = ox; return; }
    if (piso(f) != chao_f[f->n]) f->x = ox;
}

void nota_nova(Fighter *f, u16 tipo, u16 esq, s16 z, s16 vy, u16 dmg) {
    Nota *o = notas;
    u16 k;
    for (k = 0; k < MAXNOTA; k++) {
        if (o->tipo == NT_NADA) {
            o->tipo = tipo;
            o->x = f->x;
            if (esq) o->x -= 14; else o->x += 14;
            o->y = f->y;
            o->z = z + (chao_f[f->n] >> 3);
            o->vy = vy;
            o->vdir = esq;
            o->vel = 3;
            o->t = 70;
            if (tipo == NT_RIFF) { o->vel = 4; o->t = 20; }
            if (tipo == NT_CORO) { o->vel = 5; o->t = 60; }
            o->dano = dmg;
            o->n = f->n;
            o->pegou = 0;
            notas_n++;
            return;
        }
        o++;
    }
}

void nota_some(Nota *o) {
    o->tipo = NT_NADA;
    notas_n--;
}

void notas_passo(void) {
    Nota *o = notas;
    Fighter *d;
    u16 k, j, b, tp;
    s16 h;
    for (k = 0; k < MAXNOTA; k++) {
        if (o->tipo != NT_NADA) {
            tp = o->tipo;
            if (o->vdir) o->x -= o->vel; else o->x += o->vel;
            if (o->vy && (o->t & 3) == 0) o->y += o->vy;
            o->t--;
            d = enemies;
            b = 1;
            for (j = 0; j < MAXE; j++) {
                if (d->active && (o->pegou & b) == 0 && dist(d->x, o->x) < ((d->state == FS_MAO) ? maq_larg(d) : 16)) {
                    h = (d->z + chao_f[d->n]) >> 3;
                    if (tp == NT_CORO || (dist(d->y, o->y) < 13 && o->z + 8 > h && o->z < h + 60)) {
                        if (fighter_hit(d, o->dano, o->vdir, tp == NT_NOTA ? 0 : DERRUBA)) {
                            o->pegou |= b;
                            if (tp == NT_NOTA) o->t = 0;
                        }
                    }
                }
                b = b << 1;
                d++;
            }
            if (o->t == 0) nota_some(o);
            else if (dist(o->x, camx + 112) > 170) nota_some(o);
        }
        o++;
    }
}

/* para o inimigo por q quadros; o chefe se recupera logo */
void atordoa(Fighter *f, u16 raio, u16 q) {
    Fighter *d = enemies;
    u16 k;
    for (k = 0; k < MAXE; k++) {
        if (d->active && d->state != FS_MAO && d->state != FS_DANCA && d->tipo != T_FA) {
            if (dist(d->x, f->x) < raio && dist(d->y, f->y) < 30) {
                dorme[d->n] = d->chefe ? q >> 2 : q;
                if (d->state == FS_PUNCH || d->state == FS_TIRO) muda(d, FS_IDLE, FR_IDLE);
                faisca(d);
            }
        }
        d++;
    }
}

/* o outro jogador, se estiver em campo */
Fighter *parceiro(Fighter *f) {
    Fighter *p = lut;
    if (f->n == 0) p++;
    if (p->active == 0) return 0;
    return p;
}

/* botao X; devolve 1 se saiu */
u16 proprio(Fighter *f) {
    u16 c = pers[f->n];
    if (x_t[f->n]) return 0;
    x_t[f->n] = x_espera[c];
    solta(f);
    muda(f, FS_PROPRIO, FR_CHUTE);
    if (c != DAVE) f->frame = FR_SOCO2;
    f->golpe = G_PROPRIO;
    f->combo = 0;
    f->bateu = 0;
    f->vdir = f->hflip;
    if (c == DAVE) som(SX_AR);
    return 1;
}

/* o que a provocacao de cada um faz alem de encantar os fas */
void provoca_extra(Fighter *f) {
    Fighter *p;
    u16 n = f->n;
    u16 c = pers[n];
    if (c == MARTIN) {
        prov_t[n] = 160;                    /* balada */
        atordoa(f, 60, 100);
    } else if (c == ALAN) {
        p = parceiro(f);
        if (p) dev_sobe(p->n);
    } else if (c == FLETCH && med_usada[n] == 0) {
        p = parceiro(f);
        if (p) {
            if (p->hp < CORACOES) {
                p->hp += 3;
                if (p->hp > CORACOES) p->hp = CORACOES;
                med_usada[n] = 1;
                coracao_poe(p->x, p->y - 60);
                som(SX_PEGA);
            }
        } else if (reserva[n] != NINGUEM && res_hp[n] < CORACOES) {
            res_hp[n] += 3;
            if (res_hp[n] > CORACOES) res_hp[n] = CORACOES;
            med_usada[n] = 1;
            coracao_poe(f->x, f->y - 60);
            som(SX_PEGA);
        }
    }
}

/* 1 = desenha com os bracos erguidos */
u16 palmas_no_alto(Fighter *f) {
    if (f->state == FS_PALCO) return 1;
    if (f->state == FS_PROPRIO) return pers[f->n] == FLETCH;
    if (f->state == FS_ESPECIAL) return pers[f->n] != DAVE;
    return 0;
}

void proprio_passo(Fighter *f) {
    u16 c = pers[f->n];
    u16 t = f->t;
    Fighter *p;
    if (f->state == FS_PALCO) {
        if (t > 24) muda(f, FS_IDLE, FR_IDLE);
        return;
    }
    if (f->golpe == G_DESLIZA) {            /* a joelhada do Dave, de joelhos pelo palco */
        desliza(f, f->vdir, 3);
        if (f->bateu == 0 && (t & 3) == 1) f->bateu = golpeia(f, 10, 22, dano(f, 1), DERRUBA);
        if (t > 16) muda(f, FS_IDLE, FR_IDLE);
        return;
    }
    if (c == DAVE) {
        if ((t & 3) == 0) f->hflip ^= 1;
        if (t < 20) desliza(f, f->vdir, 2);
        if (t == 6) golpeia(f, 0, 32, dano_soco(f), VOLTA);
        if (t == 16) golpeia(f, 0, 32, dano(f, 0), VOLTA | DERRUBA | FURA);
        if (t > 24) { f->hflip = f->vdir; muda(f, FS_IDLE, FR_IDLE); }
        return;
    }
    if (c == FLETCH) {
        if (t == 8) {
            som(SX_FORTE);
            atordoa(f, 76, 100);
            p = parceiro(f);
            if (p) dev_sobe(p->n);
        }
        if (t > 30) muda(f, FS_IDLE, FR_IDLE);
        return;
    }
    if (c == MARTIN) {
        if (t == 6) {
            som(SX_AR);
            if (current_stage < 8) nota_nova(f, NT_NOTA, f->vdir, 28, 0, dano(f, 1));
            else nota_nova(f, NT_RIFF, f->vdir, 20, 0, dano(f, 2));
        }
        if (t > 18) muda(f, FS_IDLE, FR_IDLE);
        return;
    }
    if (t == 4 || t == 10 || t == 16) {     /* ALAN: leque; VINCE: escada */
        som(SX_AR);
        f->frame = (t == 10) ? FR_PUNCH : FR_SOCO2;
        if (c == ALAN) nota_nova(f, NT_NOTA, f->vdir, 28, (t == 4) ? -1 : (t == 10) ? 0 : 1, 3);
        else nota_nova(f, NT_NOTA, f->vdir, 14 + t, 0, 3);
    }
    if (t > 22) muda(f, FS_IDLE, FR_IDLE);
}

void gasta(Fighter *f) {
    if (f->bateu) return;
    f->bateu = 1;
    if (devocao[f->n]) devocao[f->n]--;
    else if (f->hp > 1) f->hp--;
}

void especial_passo(Fighter *f) {
    Fighter *p;
    u16 c = pers[f->n];
    u16 t = f->t;
    if (c == DAVE) {
        if ((t & 3) == 0) f->hflip ^= 1;
        desliza(f, f->vdir, 1 + (t & 1));
        if ((t & 7) == 4) { if (golpeia(f, 0, 50, dano(f, 5), DERRUBA | VOLTA)) gasta(f); }
        if (t > 44) { f->hflip = f->vdir; muda(f, FS_IDLE, FR_IDLE); }
    } else if (c == MARTIN) {
        if (t == 8 || t == 26) {
            gasta(f);
            shake_t = 8;
            nota_nova(f, NT_CORO, 0, 0, 0, dano(f, 4));
            nota_nova(f, NT_CORO, 1, 0, 0, dano(f, 4));
        }
        if (t > 40) muda(f, FS_IDLE, FR_IDLE);
    } else if (c == FLETCH) {
        if (t == 2) {
            gasta(f);
            p = parceiro(f);
            if (p) {
                if (p->state != FS_KDOWN && p->z == 0) {
                    solta(p);
                    muda(p, FS_PALCO, FR_IDLE);
                    p->x = f->x + (f->hflip ? 26 : -26);
                    p->y = f->y;
                    prende(p);
                    chao_f[p->n] = chao_em_xy(p->x, p->y);
                }
                p->inv = 120;
            }
        }
        if (t == 10 || t == 26) golpeia(f, 0, parceiro(f) ? 72 : 52, dano(f, 5), DERRUBA | VOLTA);
        if (t > 32) { muda(f, FS_IDLE, FR_IDLE); f->inv = 120; }
    } else if (c == ALAN) {
        if (t == 2) { gasta(f); mix_t = 60; mix_f = f; setBrightness(9); }
        if (t > 62) muda(f, FS_IDLE, FR_IDLE);
    } else {
        if (t == 2) { gasta(f); letras_t[f->n] = 300; }
        if (t > 24) muda(f, FS_IDLE, FR_IDLE);
    }
}

/* uma vez por quadro de luta */
void golpes_passo(void) {
    Fighter *d;
    u16 k;
    if (x_t[0]) x_t[0]--;
    if (x_t[1]) x_t[1]--;
    if (notas_n) notas_passo();
    if (mix_t) {
        mix_t--;
        if (mix_t == 0) {
            setBrightness(15);
            d = enemies;
            for (k = 0; k < MAXE; k++) {
                if (d->active && dist(d->x, camx + 112) < 150)
                    fighter_hit(d, dano(mix_f, 5), (d->x < mix_f->x) ? 1 : 0, DERRUBA);
                d++;
            }
        }
    }
    for (k = 0; k < 2; k++) {
        if (letras_t[k]) {
            letras_t[k]--;
            d = lut + k;
            if (d->active == 0) letras_t[k] = 0;
            else if ((letras_t[k] & 7) == 0) golpeia(d, 0, 36, dano(d, 2), DERRUBA | VOLTA);
        }
    }
}

void desenha_golpes(void) {
    Nota *o = notas;
    Fighter *f;
    u16 k, j, a;
    s16 x, y;
    if (notas_n) {
        for (k = 0; k < MAXNOTA; k++) {
            if (o->tipo != NT_NADA) {
                x = o->x - camx;
                y = o->y - o->z;
                if (ftipo == TP_ESC) y -= camy;
                if (x > -16 && x < SCREEN_W - 8) {
                    if (o->tipo == NT_NOTA) spr16(x + 8, y - 16, TILE_NOTA, ATTR_X2);
                    else {
                        a = o->vdir ? ATTR_X2 | 0x40 : ATTR_X2;
                        j = 1;
                        if (o->tipo == NT_CORO) { j = 3; y = (ftipo == TP_ESC) ? 196 : 200; }
                        while (j) {
                            spr(x + 12, y - 32, TILE_ONDA, a, 0);
                            spr(x + 12, y - 24, TILE_ONDA + 1, a, 0);
                            spr(x + 12, y - 16, TILE_ONDA + 1, a | 0x80, 0);
                            spr(x + 12, y - 8, TILE_ONDA, a | 0x80, 0);
                            y -= 32;
                            j--;
                        }
                    }
                }
            }
            o++;
        }
    }
    f = lut;
    for (k = 0; k < 2; k++) {
        if (f->active) {
            x = f->x - camx;
            y = f->y - ((f->z + chao_f[k]) >> 3);
            if (ftipo == TP_ESC) y -= camy;
            if (letras_t[k] && (letras_t[k] > 60 || (framecnt & 2))) {
                a = (letras_t[k] >> 1) & 15;
                spr(x + 12 + volta_x[a], y - 34 + volta_y[a], TILE_NUM + LETRA[18], ATTR_X2, 0);
                a = (a + 4) & 15;
                spr(x + 12 + volta_x[a], y - 34 + volta_y[a], TILE_NUM + LETRA[15], ATTR_X2, 0);
                a = (a + 4) & 15;
                spr(x + 12 + volta_x[a], y - 34 + volta_y[a], TILE_NUM + LETRA[4], ATTR_X2, 0);
                a = (a + 4) & 15;
                spr(x + 12 + volta_x[a], y - 34 + volta_y[a], TILE_NUM + LETRA[11], ATTR_X2, 0);
            }
            if (f->state == FS_ESPECIAL && pers[k] == DAVE) {     /* o pedestal acima da cabeca */
                a = (f->t >> 2) & 1;
                j = a ? 6 : 3;
                x += 16 - (j << 2);
                y -= 72;
                spr(x, y, TILE_PEDESTAL, 0x30, 0);
                for (a = 1; a + 1 < j; a++) { x += 8; spr(x, y, TILE_PEDESTAL + 1, 0x30, 0); }
                spr(x + 8, y, TILE_PEDESTAL + 2, 0x30, 0);
            }
        }
        f++;
    }
}

#endif
