/* chefes.h - os chefes proprios das fases 06 a 24 (ROTEIRO, secao 11). Incluido por main.c.
   Desenhos: art/redesenho/chefes.py (pessoas) e veiculos.py (maquinas).

   Pessoas: lutam como os outros (ia) e, de tempos em tempos, fazem uma acao so delas:
   estado FS_CHEFE, com a acao em golpe e a espera ate a proxima em acao_t[].
   Maquinas: estado FS_MAO, como a Mao de Bronze. So levam dano em MAO_CHAO. */
#ifndef CHEFES_H
#define CHEFES_H

enum { CA_FEIXE, CA_ILUSAO, CA_MOEDAS, CA_GRITO, CA_INGRESSO, CA_INVESTE, CA_LACO, CA_ESTRELA,
       CA_HALTER, CA_SALTO, CA_CONTRATO, CA_SOME, CA_REDOMA, CA_RESENHA };

#define TILE_FX 256          /* chefes_fx.bin: 4 tiles por figura, na ordem dos tiros */
#define FX_LACO 260
#define FX_LUZ  284
#define FX_DOMO 288          /* topo; + 4 = lado */
#define FX_CORDA 296

s16 alvo_x[5], alvo_y[5];
u16 conta_ac[5];             /* quantas acoes ja fez */

/* ---- dano ---- */
/* 1 = o golpe nao pega */
u16 chefe_esquiva(Fighter *f) {
    if (f->state == FS_CHEFE && f->golpe == CA_SOME && f->t < 50) return 1;
    return 0;
}

/* o Homem Mais Forte so sente de verdade quando esta cansado */
u16 chefe_dano(Fighter *f, u16 dmg) {
    if (f->tipo == T_FORTE && dorme[f->n] == 0 && dmg > 1) return dmg >> 1;
    if (f->tipo == T_CONTADOR) publico_sobe(50);       /* cai dinheiro do cofre */
    return dmg;
}

/* ---- acoes das pessoas ---- */
/* nao deixa o chefe terminar uma acao fora da tela */
void na_tela(Fighter *f) {
    if (f->x < camx + 4) f->x = camx + 4;
    if (f->x > camx + 220) f->x = camx + 220;
}

void acao(Fighter *e, u16 ac, u16 quadro, u16 espera) {
    muda(e, FS_CHEFE, quadro);
    e->golpe = ac;
    e->bateu = 0;
    e->combo = 0;
    acao_t[e->n] = espera;
    conta_ac[e->n]++;
}

/* chamada por ia() quando o chefe esta livre; 1 = ja resolveu este quadro */
u16 chefe_ia(Fighter *e, Fighter *a, u16 adx, u16 ady, u16 lado) {
    u16 n = e->n, tp = e->tipo, c = conta_ac[e->n], q = 210;
    if (dorme[n]) return 1;
    if (acao_t[n]) {
        if (tp == T_CONTADOR && adx < 96) return ia_foge(e, lado);
        return 0;
    }
    if (dist(e->x, camx + 112) > 116) return 0;        /* ainda esta entrando */
    if (e->hp < (e->hp_max >> 1)) q = 140;
    e->hflip = (lado == KEY_LEFT) ? 1 : 0;
    if (tp == T_PROJ) {
        if (c & 1) acao(e, CA_ILUSAO, FR_PULO, q);
        else if (adx > 30) acao(e, CA_FEIXE, FR_PUNCH, q);
        else return 0;
    } else if (tp == T_CONTADOR) {
        if (ady > 14) return 0;
        acao(e, CA_MOEDAS, FR_ARREM, q >> 1);
    } else if (tp == T_MEGAFONE) {
        if (ady > 16) return 0;
        acao(e, CA_GRITO, FR_ARREM, q);
    } else if (tp == T_PROMOTOR) {
        if (c & 1) {
            if (ady > 12) return 0;
            acao(e, CA_INVESTE, FR_AGACHA, q);
        } else acao(e, CA_INGRESSO, FR_ARREM, q);
    } else if (tp == T_XERIFE) {
        if (ady > 12) return 0;
        if (c & 1) acao(e, CA_LACO, FR_PULO, q);
        else acao(e, CA_ESTRELA, FR_PUNCH, q);
    } else if (tp == T_FORTE) {
        if (adx < 40) return 0;
        acao(e, CA_HALTER, FR_PULO, q + 60);
    } else if (tp == T_INQUIS) {
        acao(e, CA_SALTO, FR_AGACHA, q);
    } else if (tp == T_ENCAPUZ) {
        acao(e, CA_SALTO, FR_AGACHA, 300 + (n << 5));
    } else if (tp == T_LOUNGE) {
        if (c & 1) {
            if (ady > 12) return 0;
            acao(e, CA_INVESTE, FR_AGACHA, q);
        } else acao(e, CA_CONTRATO, FR_ARREM, q);
    } else if (tp == T_LEGADO) {
        acao(e, CA_CONTRATO, FR_ARREM, q);
    } else if (tp == T_PALIDO) {
        acao(e, CA_SOME, FR_IDLE, q);
    } else if (tp == T_COLEC) {
        acao(e, CA_REDOMA, FR_PULO, q);
    } else if (tp == T_CRITICO) {
        acao(e, CA_RESENHA, FR_ARREM, q);
    } else return 0;
    alvo_x[n] = a->x;
    alvo_y[n] = a->y;
    return 1;
}

/* tiro que cai do alto em (x, y) */
void chuva(u16 tipo, s16 x, s16 y) {
    Tiro *o;
    if (x < camx) x = camx;
    if (x > camx + 224) x = camx + 224;
    o = tiro_novo(tipo, x, y, 0);
    if (o == 0) return;
    o->reto = 0;
    o->z = 800;
    o->vz = 0;
    o->vel = 0;
}

/* tres de uma vez, abrindo para cima e para baixo */
void leque(Fighter *f, u16 tipo) {
    s16 v, x = f->x;
    Tiro *o;
    if (f->hflip) x -= 16; else x += 16;
    for (v = -1; v < 2; v++) {
        o = tiro_novo(tipo, x, f->y, f->hflip);
        if (o) o->vy = v;
    }
}

/* tudo o que estiver no chao perto de (x, y) */
void impacto(s16 x, s16 y, u16 raio) {
    Fighter *p = lut;
    u16 k;
    shake_t = 8;
    som(SX_FORTE);
    for (k = 0; k < 2; k++) {
        if (p->active && p->z + chao_f[k] < 160) {
            if (dist(p->x, x) < raio && dist(p->y, y) < 16) fighter_hit(p, 1, (p->x < x) ? 1 : 0, DERRUBA);
        }
        p++;
    }
}

s16 feixe_x(Fighter *f) {
    s16 d = 24 + ((f->t - 20) << 1);
    return f->hflip ? f->x - d : f->x + d;
}

void chefe_acao(Fighter *f) {
    u16 ac = f->golpe, t = f->t, n = f->n, brava, k;
    s16 d, x;
    Tiro *o;
    Fighter *p;
    brava = (f->hp < (f->hp_max >> 1)) ? 1 : 0;
    if (ac == CA_FEIXE) {                       /* o feixe varre o chao a frente dele */
        if (t == 20) som(SX_ESPECIAL);
        if (t >= 20) {
            x = feixe_x(f);
            p = lut;
            for (k = 0; k < 2; k++) {
                if (p->active && dist(p->x, x) < 16 && dist(p->y, f->y) < 16 && p->z < 200)
                    fighter_hit(p, 1, f->hflip, 0);
                p++;
            }
        }
        if (t > 90) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_ILUSAO) {
        if (t == 16) {
            som(SX_AR);
            if (player2.active) {               /* a dois: uma ilusao por vez, para nao pesar */
                brava = 0;
                if (enemies[0].active + enemies[1].active + enemies[2].active > 1) brava = 9;
            }
            for (k = 0; k <= brava && brava < 2; k++) {
                p = entra(T_PROJ, f->pal, k);
                if (p) {
                    p->hp = 1;
                    p->chefe = 0;
                    p->x = camx + (k ? 24 : 200);
                    faisca(p);
                }
            }
        }
        if (t > 32) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_MOEDAS) {
        if (t == 8 || t == 18 || t == 28) {
            som(SX_AR);
            f->frame = (t == 18) ? FR_PUNCH : FR_ARREM;
            o = tiro_novo(TI_CALC, f->hflip ? f->x - 14 : f->x + 14, f->y, f->hflip);
            if (o) o->vel = 14 + (t >> 1);
        }
        if (t > 38) {
            muda(f, FS_IDLE, FR_IDLE);
            if ((conta_ac[n] & 3) == 0) dorme[n] = 110;      /* fugiu demais: sem folego */
        }
    } else if (ac == CA_GRITO) {
        if (t == 12 || t == 28 || (t == 44 && brava)) {
            som(SX_FORTE);
            shake_t = 6;
            tiro_novo(TI_ONDAS, f->hflip ? f->x - 18 : f->x + 18, f->y, f->hflip);
        }
        if (t > (brava ? 60 : 44)) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_INGRESSO || ac == CA_CONTRATO) {
        if (t == 12 || (t == 34 && brava)) {
            som(SX_AR);
            leque(f, ac == CA_INGRESSO ? TI_INGRESSO : TI_FOLHA);
        }
        if (t > (brava ? 48 : 28)) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_INVESTE) {
        if (t < 22) return;
        f->frame = FR_AGARRA;
        if (t == 22) som(SX_AR);
        desliza(f, f->hflip, 4);
        na_tela(f);
        if (f->bateu == 0) f->bateu = golpeia(f, 10, 20, 1, DERRUBA);
        if (t > 54) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_LACO) {
        if (t == 18) {
            f->frame = FR_ARREM;
            som(SX_AR);
            tiro_novo(TI_LACO, f->hflip ? f->x - 16 : f->x + 16, f->y, f->hflip);
        }
        if (t > 60 && laco_t == 0) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_ESTRELA) {
        if (t == 14 || t == 26 || (t == 38 && brava)) {
            som(SX_AR);
            tiro_novo(TI_ESTRELA, f->hflip ? f->x - 16 : f->x + 16, f->y, f->hflip);
        }
        if (t > 48) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_HALTER) {               /* tres halteres e fica sem folego */
        if (t == 20 || t == 48 || t == 76) {
            p = alvo(f);
            f->hflip = (p->x < f->x) ? 1 : 0;
            f->frame = FR_ARREM;
            som(SX_AR);
            o = tiro_novo(TI_HALTER, f->x, p->y, f->hflip);
            if (o) { d = dist(p->x, f->x) >> 2; o->vel = d < 10 ? 10 : d > 40 ? 40 : d; }
        }
        if (t == 34 || t == 62) f->frame = FR_PULO;
        if (t > 92) {
            muda(f, FS_IDLE, FR_IDLE);
            dorme[n] = brava ? 90 : 130;
        }
    } else if (ac == CA_SALTO) {
        if (t < 14) return;
        if (t < 46) {                           /* parabola de 32 quadros ate onde o alvo estava */
            f->frame = (t < 30) ? FR_PULO : FR_DESCIDA;
            k = t - 14;
            f->z = k * (32 - k) * 2;
            d = alvo_x[n] - f->x;
            f->x += d / (s16)(47 - t);
            d = alvo_y[n] - f->y;
            f->y += d / (s16)(47 - t);
        } else if (t == 46) {
            f->z = 0;
            f->frame = FR_AGACHA;
            chao_f[n] = chao_em_xy(f->x, f->y);
            impacto(f->x, f->y, f->tipo == T_INQUIS ? 40 : 28);
        } else if (t > (brava ? 58 : 76)) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_SOME) {
        if (t == 2) som(SX_AR);
        if (t == 34) {                          /* volta pelas costas de quem ele persegue */
            p = alvo(f);
            f->hflip = p->hflip;
            f->x = p->x;
            if (p->hflip) f->x += 28; else f->x -= 28;
            f->y = p->y;
            na_tela(f);
            f->hflip = (p->x < f->x) ? 1 : 0;
            chao_f[n] = chao_em_xy(f->x, f->y);
        }
        if (t == 52) f->frame = FR_SOCO2;
        if (t == 56 && golpeia(f, 20, 24, 1, 0)) {
            p = alvo(f);
            devocao[p->n] = 0;                  /* o toque dele apaga a Devocao */
        }
        if (t > (brava ? 70 : 90)) muda(f, FS_IDLE, FR_IDLE);
    } else if (ac == CA_REDOMA) {
        if (t == 18 || (t == 36 && brava)) {
            som(SX_AR);
            p = alvo(f);
            chuva(TI_REDOMA, p->x, p->y);
        }
        if (t > 52) muda(f, FS_IDLE, FR_IDLE);
    } else {                                    /* CA_RESENHA */
        if (t == 10) { som(SX_AR); leque(f, TI_RESENHA); }
        if (t == 30) {
            p = alvo(f);
            f->frame = FR_PULO;
            chuva(TI_RESENHA, p->x, p->y);
            if (brava) chuva(TI_RESENHA, p->x + 40, p->y);
        }
        if (t > 54) muda(f, FS_IDLE, FR_IDLE);
    }
}

/* ---- laco do xerife e redoma do colecionador ---- */
u16 preso_pad(u16 j, u16 pad) {
    preso_t[j]--;
    if (pad) {                                  /* apertar botoes: escapa antes */
        if (preso_t[j] > 10) preso_t[j] -= 10; else preso_t[j] = 0;
    }
    return 0;
}

void chefes_passo(void) {
    u16 k;
    Fighter *p;
    p = enemies;
    for (k = 2; k < 5; k++) {
        if (acao_t[k]) acao_t[k]--;
        /* depois que entrou, golpe nenhum joga o chefe para fora da tela */
        if (p->active && p->chefe && p->state != FS_MAO) {
            if (conta_ac[k]) na_tela(p);
            else if (dist(p->x, camx + 112) < 100) conta_ac[k] = 4;
        }
        p++;
    }
    if (laco_t) {
        laco_t--;
        p = lut + laco_j;
        if (p->active && laco_e->active && laco_e->state == FS_CHEFE) {
            if (dist(p->x, laco_e->x) > 26) {
                if (p->x < laco_e->x) p->x += 4; else p->x -= 4;
                p->y = laco_e->y;
            } else {
                laco_t = 0;
                p->inv = 0;
                muda(laco_e, FS_IDLE, FR_IDLE);
                laco_e->espera = 0;
            }
        } else laco_t = 0;
    }
}

void chefes_limpa(void) {
    u16 k;
    for (k = 0; k < 5; k++) { acao_t[k] = 60; conta_ac[k] = 0; }
    preso_t[0] = 0;
    preso_t[1] = 0;
    laco_t = 0;
    chefe_fila = 255;
}

/* ---- maquinas ---- */
u16 veiculo(Fighter *f) {
    return f->tipo >= T_SEDA;
}

/* meia largura, somada ao alcance do golpe */
u16 maq_larg(Fighter *f) {
    if (f->tipo >= T_SEDA) return 46;
    return 16;
}

void veiculo_volta(Fighter *e) {                /* saiu da tela: espera e vem do outro lado */
    e->plano = VE_AVISA;
    e->t = 0;
    e->vdir ^= 1;
    e->x = e->vdir ? camx + 330 : camx - 106;
}

void veiculo_passo(Fighter *e) {
    Fighter *a, *p;
    u16 k, v, brava, lento;
    if (e->inv) e->inv--;
    e->t++;
    brava = (e->hp < (e->hp_max >> 1)) ? 1 : 0;
    e->hflip = e->vdir ^ 1;                     /* o desenho olha para a esquerda */
    if (e->tipo == T_CARRO) e->hflip ^= 1;      /* este desce a ladeira de re */
    if (e->plano == MAO_MORTA) {
        if ((e->t & 7) == 0) { faisca(e); shake_t = 4; }
        if ((e->t & 31) == 1) som(SX_FORTE);
        if (e->t > 100) e->active = 0;
        return;
    }
    if (e->plano == VE_AVISA) {
        if (e->t == 1) som(SX_AR);
        a = alvo(e);
        if (e->t < 34) {
            if (e->y < a->y) e->y++;
            if (e->y > a->y) e->y--;
        }
        if (e->t > (brava ? 40 : 60)) {
            e->t = 0;
            e->plano = VE_PASSA;
            if (e->tipo == T_CARRO && (e->golpe & 1)) { e->plano = VE_EMPURRA; e->espera = e->hp; }
        }
        return;
    }
    if (e->plano == MAO_CHAO) {                 /* parado, com o motor fumegando */
        if ((e->t & 15) == 0) faisca(e);
        a = alvo(e);
        if (e->t == 40 || e->t == 100) {
            if (e->tipo == T_SEDA) {            /* alguem atira contratos da janela */
                Tiro *o = tiro_novo(TI_FOLHA, e->x, e->y, (a->x < e->x) ? 1 : 0);
                if (o) { som(SX_AR); if (a->y < e->y - 8) o->vy = -1; if (a->y > e->y + 8) o->vy = 1; }
            } else if (e->tipo == T_ONIBUS) {   /* cai equipamento do teto */
                chuva(TI_RUIDO, a->x, a->y);
                chuva(TI_RUIDO, a->x + 48, a->y);
                if (e->t == 100) obj_novo(OB_PEDESTAL, camx + 112, 176, USOS_ARMA);
            } else if (dist(a->x, e->x) < 90) { /* o gancho do guincho balanca */
                shake_t = 4;
                p = lut;
                for (k = 0; k < 2; k++) {
                    if (p->active && dist(p->y, e->y) < 18 && dist(p->x, e->x) < 76) {
                        if ((p->x > e->x) == (e->vdir != 0)) fighter_hit(p, 1, e->vdir ^ 1, DERRUBA);
                    }
                    p++;
                }
            }
        }
        if (e->t > (brava ? 130 : 170)) { e->plano = VE_PASSA; e->golpe = 0; e->t = 0; e->bateu = 1; }
        return;
    }
    /* andando */
    lento = (e->plano == VE_EMPURRA) ? 1 : 0;
    v = brava ? 6 : 5;
    if (e->tipo == T_ONIBUS) v--;
    if (lento) v = 1;
    if (e->vdir) e->x -= v; else e->x += v;
    if (lento == 0 && (e->t & 7) == 0) shake_t = 2;
    p = lut;
    for (k = 0; k < 2; k++) {
        if (p->active && dist(p->x, e->x) < 54 && dist(p->y, e->y) < 13 && p->z + chao_f[k] < 170) {
            if (lento) {                        /* segura o carro, mas ele empurra */
                if (e->vdir) p->x = e->x - 54; else p->x = e->x + 54;
                if (p->x < camx + XMIN || p->x > camx + XMAX) {
                    prende(p);
                    fighter_hit(p, 1, e->vdir ^ 1, DERRUBA);
                }
            } else if (fighter_hit(p, 1, e->vdir, DERRUBA) && e->tipo == T_GUINCHO) devocao[k] = 0;   /* reboca os instrumentos */
        }
        p++;
    }
    if (lento) {
        if (e->espera > e->hp + 45) {           /* empurraram de volta */
            e->vdir ^= 1;
            e->plano = VE_PASSA;
            e->bateu = 1;
            shake_t = 8;
            som(SX_FORTE);
        }
    } else if (e->bateu == 0 && e->golpe >= (brava ? 3 : 2) && e->tipo != T_CARRO && dist(e->x, camx + 112) < 8) {
        e->plano = MAO_CHAO;                    /* freia no meio da rua */
        e->t = 0;
        shake_t = 10;
        som(SX_FORTE);
        return;
    }
    if (dist(e->x, camx + 112) > 200) {
        if (e->vdir ? (e->x < camx) : (e->x > camx + 112)) {
            e->golpe++;
            e->bateu = 0;
            veiculo_volta(e);
        }
    }
}

/* helicoptero, avalanche e telao caem como a Mao; aqui o que cada um faz a mais */
void maq_chuva(Fighter *e, Fighter *a) {
    u16 k;
    u16 tp = e->tipo;
    if (tp == T_HELI) {
        for (k = 0; k < 3; k++) chuva(TI_FITA, a->x - 60 + k * 60, a->y);
    } else if (tp == T_AVAL) {
        for (k = 0; k < 4; k++) chuva(TI_RUIDO, camx + 16 + (k << 6) + (rnd() & 15), a->y);
    } else if (tp == T_TELAO) {
        chuva(TI_FOLHA, a->x, a->y);
        chuva(TI_MOEDA, a->x - 40, a->y);
        chuva(TI_MOEDA, a->x + 40, a->y);
    } else {
        for (k = 0; k < 4; k++) chuva(TI_MOEDA, camx + 36 + (k << 6) - (rnd() & 31), a->y);
    }
}

void maq_caiu(Fighter *e) {
    shake_t = 8;
    if (e->tipo == T_AVAL) {                    /* a onda de ruido corre para os dois lados */
        tiro_novo(TI_ONDAS, e->x - 30, e->y, 1);
        tiro_novo(TI_ONDAS, e->x + 30, e->y, 0);
    } else if (e->tipo == T_TELAO) {            /* as abas falsas tambem caem */
        impacto(e->x - 76, e->y, 28);
        impacto(e->x + 76, e->y, 28);
    }
}

/* poe a maquina em campo */
void maq_entra(Fighter *e) {
    e->state = FS_MAO;
    e->t = 0;
    e->golpe = 0;
    if (veiculo(e)) {
        e->vdir = 0;
        e->y = 174;
        veiculo_volta(e);
        return;
    }
    e->x = camx + 170;
    e->y = 172;
    if (ftipo == TP_ESC) e->y += camy;
    e->z = MAO_ALTO;
    e->plano = MAO_PAIRA;
}

/* ---- desenho ---- */
void bloco32(s16 x, s16 y, u16 t, u16 a) {
    if (x <= -32 || x >= SCREEN_W) return;
    spr(x, y, t, a, 1);
}

void desenha_veiculo(Fighter *f, s16 x) {
    u16 a, k, t;
    s16 y = f->y - 60;
    if (f->plano == VE_AVISA) {                 /* seta piscando na borda por onde ele vem */
        if (framecnt & 4) {
            x = f->vdir ? 244 : 4;
            spr(x, y + 36, TILE_FAISCA, 0x30, 0);
            spr(x, y + 44, TILE_FAISCA, 0xB0, 0);
        }
        return;
    }
    if (f->plano == MAO_MORTA && (framecnt & 2)) return;
    if (f->plano == MAO_CHAO && (framecnt & 8)) y++;
    a = 0x30 | (f->pal << 1);
    x -= 48;
    t = TILE_MAO;
    if (f->hflip) { a |= 0x40; t += 12; }
    for (k = 0; k < 4; k++) {
        bloco32(x, y, t, a);
        bloco32(x, y + 32, t + 64, a);
        x += 32;
        if (f->hflip) t -= 4; else t += 4;
    }
}

/* o telao se divide em abas: duas falsas, uma por quadro, que so o olho junta */
void desenha_abas(s16 x, s16 y, u16 a) {
    x += (framecnt & 1) ? 76 : -76;
    bloco32(x, y, TILE_MAO, a);
    bloco32(x + 32, y, TILE_MAO + 4, a);
    bloco32(x, y + 32, TILE_MAO + 8, a);
    bloco32(x + 32, y + 32, TILE_MAO + 12, a);
}

/* 1 = este quadro nao desenha o chefe (fica so a sombra) */
u16 chefe_oculto(Fighter *f, s16 x) {
    if (f->tipo == T_ENCAPUZ && f->state <= FS_WALK) {      /* fora do disco de luz so a sombra aparece */
        if (dist(x, 112) > 76 && (framecnt & 7)) return 1;
        return 0;
    }
    if (f->state == FS_CHEFE && f->golpe == CA_SOME) {
        if (f->t >= 16 && f->t < 36) return 1;
        if (f->t < 50) return framecnt & 1;
    }
    return 0;
}

void desenha_chefes(void) {
    Fighter *f = enemies;
    u16 k, j;
    s16 x, y, fx, fy;
    for (k = (current_stage == 5) ? 0 : MAXE; k < MAXE; k++) {      /* so o Projecionista */
        if (f->active && f->state == FS_CHEFE && f->golpe == CA_FEIXE && f->t >= 20) {
            x = f->x - camx;
            if (f->hflip) x -= 8; else x += 24;
            y = f->y - 50;
            fx = feixe_x(f) - camx + 8;
            fy = f->y - 12;
            {                                   /* metade dos pontos por quadro */
                s16 px = x << 3, py = y << 3, ux = fx - x, uy = fy - y;
                if (framecnt & 1) { px += ux; py += uy; }
                ux <<= 1;
                uy <<= 1;
                for (j = 0; j < 4; j++) {
                    x = px >> 3;
                    if (x > -16 && x < SCREEN_W) spr16(x, py >> 3, FX_LUZ, ATTR_X2);
                    px += ux;
                    py += uy;
                }
            }
            if (fx > 0 && fx < SCREEN_W - 16) { spr16(fx - 8, fy, FX_LUZ, ATTR_X2); spr16(fx + 8, fy, FX_LUZ, ATTR_X2); }
        }
        f++;
    }
    f = lut;
    for (k = (current_stage == 19) ? 0 : 2; k < 2; k++) {           /* so o Colecionador */
        if (f->active && preso_t[k]) {          /* dentro da redoma */
            x = f->x - camx;
            y = f->y - ((f->z + chao_f[k]) >> 3);
            spr16(x, y - 72, FX_DOMO, ATTR_X2);
            spr(x + 24, y - 72, FX_DOMO, ATTR_X2 | 0x40, 0); spr(x + 16, y - 72, FX_DOMO + 1, ATTR_X2 | 0x40, 0);
            spr(x + 24, y - 64, FX_DOMO + 2, ATTR_X2 | 0x40, 0); spr(x + 16, y - 64, FX_DOMO + 3, ATTR_X2 | 0x40, 0);
            for (j = 0; j < 7; j++) {
                spr(x, y - 56 + (j << 3), FX_DOMO + 4, ATTR_X2, 0);
                spr(x + 24, y - 56 + (j << 3), FX_DOMO + 4, ATTR_X2 | 0x40, 0);
            }
        }
        f++;
    }
    if (laco_t) {                               /* a corda, do xerife ate quem foi pego */
        f = lut + laco_j;
        x = f->x - camx + 12;
        fx = laco_e->x - camx + 12;
        y = f->y - 36;
        spr16(x - 4, y - 5, FX_LACO, ATTR_X2);
        if (x > fx) { fy = x; x = fx; fx = fy; }
        for (x += 8; x < fx; x += 8) spr(x, y, FX_CORDA, ATTR_X2, 0);
    }
}

#endif
