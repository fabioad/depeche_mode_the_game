#!/usr/bin/env python3
"""impl_mecanicas.py - aplica as mecanicas especiais das fases no main.c
(ja com as 24 fases de impl_fases.py) da copia de build.

  - fase_tipo[24]: PD (2 palcos+buraco), PL (palcos sem buraco), BU/RUSH (plano
    unico), AUTO (rolagem automatica), RUSH (chefe direto), FIM (final do jogo)
  - fase 06: o telao escolhe um rosto a cada 20 s e dobra a Devocao de quem e
    o integrante projetado
  - fase 08: Balada do Martin (raio dobrado e enche a Devocao do parceiro)
  - fase 09: megafones amplificam provocacoes
  - fase 15: Dave fica vermelho conforme apanha; todo vermelho -> furia 10 s
    (mais forca, menos defesa)
  - fase 16: despedida do Alan (entrega o sampler e sai) depois do chefe
  - fase 19: asas do Martin planam (queda lenta)
  - fase 20/21/11: fases de rolagem automatica (AUTO)
  - fase 22: Rebolado do Dave encanta o dobro de fas
  - fase 23: baixa gravidade (pulos longos e lentos)
  - fase 24: sequencia final (4 telas) depois de Grabb Legacy

Uso: python3 impl_mecanicas.py [--build DIR]
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(AQUI, 'engine')

GLOBAIS = '''#define NSTAGES 24
/* ---- mecanicas especiais das fases (MECANICAS-B) ---- */
enum { TP_PD, TP_PL, TP_BU, TP_AUTO, TP_RUSH, TP_FIM };
const u8 fase_tipo[24] = { 0,0,0,0,1,0,1,0,0,0,3,0,0,2,0,4,0,1,3,0,3,2,1,5 };
s16 auto_cam = 0;
u16 auto_resto = 0;
u16 furia_t[2] = { 0, 0 };
u8 furia_feita[2] = { 0, 0 };
u8 pal_tmp[32];
u16 telao_t = 0;
u8 telao_c = 0;
u8 desp_alan = 0;
#define FIM_PAGS 4
u16 fim_pag = 0, fim_t = 0;
'''

NOVAS_FUNCOES = '''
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
void pal_tinta_jogador(u16 niv) {
    u16 i, c, r, g, b, w;
    for (i = 0; i < 16; i++) {
        c = ((u8 *)&luta_jog_pal)[i * 2] | (((u16)((u8 *)&luta_jog_pal)[i * 2 + 1]) << 8);
        r = c & 31; g = (c >> 5) & 31; b = (c >> 10) & 31;
        r = r + ((31 - r) * niv) / 5;
        if (r > 31) r = 31;
        g = g - (g * niv) / 6;
        b = b - (b * niv) / 6;
        w = r | (g << 5) | (b << 10);
        pal_tmp[i * 2] = w & 255;
        pal_tmp[i * 2 + 1] = w >> 8;
    }
}

/* ---- Ghosts Again: as telas do final ------------------------------------- */
void tela_fim_pag(u16 p) {
    tela_limpa(TM_TEXTO);
    if (p == 0) {
        linha(3, FONTE_ROTULO, COR_DESTAQUE, "2023");
        linha(6, FONTE_TITULO, COR_BRANCO, TX("The game against Time", "A partida contra o Tempo"));
        linha(11, FONTE_TEXTO, COR_BRANCO, TX("Nobody wins against Time.", "Ninguém vence o Tempo."));
        linha(13, FONTE_TEXTO, COR_BRANCO, TX("You only keep playing until dawn.", "Só se continua jogando até o amanhecer."));
    } else if (p == 1) {
        linha(6, FONTE_TITULO, COR_BRANCO, TX("The sun rises", "O sol nasce"));
        linha(11, FONTE_TEXTO, COR_BRANCO, TX("Time stands up, nods to the two", "O Tempo se levanta, cumprimenta os dois"));
        linha(13, FONTE_TEXTO, COR_BRANCO, TX("and walks away.", "e vai embora."));
    } else if (p == 2) {
        linha(4, FONTE_ROTULO, COR_DESTAQUE, TX("In memory of Fletch", "Em memória de Fletch"));
        linha(8, FONTE_TEXTO, COR_BRANCO, "1961 - 2022");
        linha(12, FONTE_FINO, COR_BRANCO, TX("The keyboard keeps playing.", "O teclado continua tocando."));
    } else {
        linha(4, FONTE_TITULO, COR_DESTAQUE, "DEPECHE MODE");
        linha(6, FONTE_ROTULO, COR_BRANCO, "THE GAME");
        linha(11, FONTE_TEXTO, COR_BRANCO, TX("All five on stage again.", "Os cinco no palco outra vez."));
        linha(13, FONTE_FINO, COR_BRANCO, TX("Thank you for playing.", "Obrigado por jogar."));
        linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Back to title", BT_START " Voltar ao título"));
    }
    if (p < 3) linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Continue", BT_START " Continuar"));
    setScreenOn();
    fim_t = 0;
}

'''


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:70]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-B' in src:
        print('mecanicas ja aplicadas')
        return src
    # 1) enum de estados + globais + fase_tipo
    src = troca(src, 'enum { ST_INTRO, ST_TITLE, ST_GAME, ST_CLEAR, ST_FORMATION, ST_OVER, ST_DESPEDIDA };',
                'enum { ST_INTRO, ST_TITLE, ST_GAME, ST_CLEAR, ST_FORMATION, ST_OVER, ST_DESPEDIDA, ST_FIM };')
    src = troca(src, '#define NSTAGES 24\n', GLOBAIS)
    # 2) game_init: RUSH comeca no chefe; zera rolagem/furia/telao
    src = troca(src, '''    camx = 0; wave = 0; wave_lock = 0; bgloaded = 0;
    hud_campos();''', '''    camx = 0; wave = 0; wave_lock = 0; bgloaded = 0;
    auto_cam = 0; auto_resto = 0;
    furia_t[0] = 0; furia_t[1] = 0; furia_feita[0] = 0; furia_feita[1] = 0;
    telao_t = 0; telao_c = 0;
    if (fase_tipo[current_stage] == TP_RUSH) wave = 8;   /* fase RUSH: chefe direto */
    hud_campos();''')
    # 3) chao_em: BU e RUSH nao tem palcos
    src = troca(src, '''s16 chao_em(s16 x) {
    u16 i, b;
    s16 a, d, w;
    b = current_stage;''', '''s16 chao_em(s16 x) {
    u16 i, b;
    s16 a, d, w;
    if (fase_tipo[current_stage] == TP_BU || fase_tipo[current_stage] == TP_RUSH) return 0;
    b = current_stage;''')
    # 4) no_buraco: so PD/AUTO/FIM tem buraco
    src = troca(src, '''u16 no_buraco(s16 x, s16 y) {
    if (y >= Y_BURACO) return 0;''', '''u16 no_buraco(s16 x, s16 y) {
    u8 tp = fase_tipo[current_stage];
    if (tp != TP_PD && tp != TP_AUTO && tp != TP_FIM) return 0;
    if (y >= Y_BURACO) return 0;''')
    # 5) fisica: gravidade (Marte baixa gravidade; asas do Martin planam)
    src = troca(src, '''u16 fisica(Fighter *f) {
    u16 d;
    f->vz -= GRAVIDADE;''', '''u16 fisica(Fighter *f) {
    u16 d;
    u16 g = GRAVIDADE;
    if (f->inimigo == 0) {
        if (current_stage == 22) g = 1;                                       /* Marte: baixa gravidade */
        else if (current_stage == 19 && pers[f->n] == MARTIN && f->vz < 0) g = 1;  /* asas: planar */
    }
    f->vz -= g;''')
    # 6) pula: impulso na baixa gravidade
    src = troca(src, '''    f->z = 8;
    f->vz = IMPULSO;
    f->voa = 0;
    f->bateu = 0;''', '''    f->z = 8;
    f->vz = (current_stage == 22 && f->inimigo == 0) ? 30 : IMPULSO;
    f->voa = 0;
    f->bateu = 0;''')
    # 7) dano: furia dobra a forca do jogador
    src = troca(src, '''    return at_forca[pers[f->n]] + mais;
}''', '''    k = at_forca[pers[f->n]] + mais;
    if (f->n < 2 && furia_t[f->n]) k = k << 1;
    return k;
}''')
    # 8) fighter_hit: furia reduz a defesa (quadros de invulnerabilidade pela metade)
    src = troca(src, '    if (f->inimigo == 0) f->inv = at_defesa[pers[f->n]];',
                '    if (f->inimigo == 0) f->inv = (f->n < 2 && furia_t[f->n]) ? (at_defesa[pers[f->n]] >> 1) : at_defesa[pers[f->n]];')
    # 9) dev_sobe: telao de Stripped dobra a Devocao do integrante projetado
    src = troca(src, '''void dev_sobe(u16 j) {
    if (j > 1) return;
    if (devocao[j] < DEV_MAX) devocao[j]++;
}''', '''void dev_sobe(u16 j) {
    u16 n = 1;
    if (j > 1) return;
    if (current_stage == 5 && pers[j] == telao_c) n = 2;   /* telao projeta o rosto do jogador */
    while (n--) { if (devocao[j] < DEV_MAX) devocao[j]++; }
}''')
    # 10) encanta: Rebolado do Dave na fase 22 vale o dobro
    src = troca(src, '''    coracao_poe(f->x, f->y - 52);
    publico_sobe(PUB_FA);
}''', '''    coracao_poe(f->x, f->y - 52);
    if (current_stage == 21 && (pers[0] == DAVE || (player2.active && pers[1] == DAVE)))
        publico_sobe(PUB_FA * 2);                        /* Rebolado do Dave */
    else
        publico_sobe(PUB_FA);
}''')
    # 11) provoca: Balada do Martin (fase 08) e megafones (fase 09)
    src = troca(src, '''    dev_sobe(f->n);
    e = enemies;
    for (k = 0; k < MAXE; k++) {
        if (e->active && e->tipo == T_FA && e->state != FS_DANCA) {
            if (dist(e->x, f->x) < 90 && dist(e->y, f->y) < 30) {
                encanta(e);
                dev_sobe(f->n);
            }
        }
        e++;
    }
}''', '''    dev_sobe(f->n);
    {
        u16 raio = 90;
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
}''')
    # 12) ST_GAME: telao (fase 06) e furia (fase 15)
    src = troca(src, '''        } else if (state == ST_GAME) {
            framecnt++;
            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''', '''        } else if (state == ST_GAME) {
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
            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''')
    # 13) camera: rolagem automatica nas fases AUTO + prende os jogadores na tela
    src = troca(src, '''                if (target > camx) camx = target;
                if (camx < 0) camx = 0;
                if (camx > CAM_MAX) camx = CAM_MAX;''', '''                if (target > camx) camx = target;
                if (fase_tipo[current_stage] == TP_AUTO) {   /* rolagem automatica */
                    auto_resto++;
                    if (auto_resto >= 2) { auto_resto = 0; if (auto_cam < CAM_MAX) auto_cam++; }
                    if (auto_cam > camx) camx = auto_cam;
                }
                if (camx < 0) camx = 0;
                if (camx > CAM_MAX) camx = CAM_MAX;
                if (player.x < camx + XMIN) player.x = camx + XMIN;
                if (player2.active && player2.x < camx + XMIN) player2.x = camx + XMIN;''')
    # 14) fim de fase: FIM (fase 24) vai para a sequencia final
    src = troca(src, '''                if (wave >= NUM_WAVES) {
                    /* fase completa: restaura BG texto e mostra clear */
                    state = ST_CLEAR;
                    wave = 0;
                    tela_completa(current_stage);
                }''', '''                if (wave >= NUM_WAVES) {
                    wave = 0;
                    if (fase_tipo[current_stage] == TP_FIM) {
                        /* Ghosts Again: continua no final do jogo */
                        state = ST_FIM;
                        fim_pag = 0;
                        spcFadeModuleVolume(20, 0);
                        tela_fim_pag(0);
                    } else {
                        /* fase completa: restaura BG texto e mostra clear */
                        state = ST_CLEAR;
                        tela_completa(current_stage);
                    }
                }''')
    # 15) ST_CLEAR: despedida do Alan depois da fase 16
    src = troca(src, '''                } else if (current_stage == 1) {
                    state = ST_DESPEDIDA;      /* fim da fase 01: Vince sai da banda */
                    tela_despedida();
                } else {
                    state = ST_FORMATION;
                    spcStop();
                }''', '''                } else if (current_stage == 1) {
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
                }''')
    # 16) ST_DESPEDIDA com Alan + estado ST_FIM
    src = troca(src, '''        else if (state == ST_DESPEDIDA) {
            if (despedida_passo() || ((pad0 | pad1) & KEY_START)) {
                state = ST_FORMATION;
                spcStop();
            }
        }''', '''        else if (state == ST_DESPEDIDA) {
            u16 saiu_ja;
            saiu_ja = desp_alan ? despedida_passo_alan() : despedida_passo();
            if (saiu_ja || ((pad0 | pad1) & KEY_START)) {
                state = ST_FORMATION;
                spcStop();
            }
        }
        else if (state == ST_FIM) {
            fim_t++;
            if (fim_t > 45 && ((pad0 | pad1) & KEY_START)) {
                if (fim_pag + 1 < FIM_PAGS) {
                    fim_pag++;
                    tela_fim_pag(fim_pag);
                } else {
                    state = ST_TITLE;
                    tela_titulo(menu_sel, start_stage, TX("STAGES 01 TO 24 COMPLETE", "FASES 01 A 24 COMPLETAS"));
                    spcStop();
                    spcLoad(MOD_13_ENJOY_THE_SILENCE);
                    spcPlay(0);
                    spcSetModuleVolume(200);
                }
            }
        }''')
    # 17) tinta vermelha do Dave na fase 15 (calcula fora do vblank; so envia a paleta no vblank)
    src = troca(src, '''            bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);   /* fundo a 1/4 da velocidade */
            hud_pisca();
        }''', '''            bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);   /* fundo a 1/4 da velocidade */
            hud_pisca();
            if (current_stage == 14) dmaCopyCGram(pal_tmp, 128 + PAL_JOGADOR * 16, 32);
        }''')
    src = troca(src, '''        if (state == ST_GAME) hud_texto();
        spcProcess();
        WaitForVBlank();''', '''        if (state == ST_GAME) hud_texto();
        if (state == ST_GAME && current_stage == 14) {   /* Dave fica vermelho conforme apanha */
            u16 niv = CORACOES - (player.hp > CORACOES ? CORACOES : player.hp);
            if (furia_t[0] && (framecnt & 4)) niv = 5;
            pal_tinta_jogador(niv);
        }
        spcProcess();
        WaitForVBlank();
        envia_quadros();''')
    src = troca(src, '''        }
        envia_quadros();

        if (state == ST_FORMATION && formation_drawn) formacao_desenha();''', '''        }

        if (state == ST_FORMATION && formation_drawn) formacao_desenha();''')
    # 18) funcoes novas antes de tela_fim
    src = troca(src, 'void tela_fim(void) {', NOVAS_FUNCOES + 'void tela_fim(void) {')
    return src


def main():
    args = sys.argv[1:]
    build = args[args.index('--build') + 1] if '--build' in args else None
    if not build:
        build = os.environ.get('DM_BUILD')
    if not build and os.path.exists('/tmp/dm-build-path'):
        build = open('/tmp/dm-build-path').read().strip()
    if not build:
        raise SystemExit('defina --build, DM_BUILD ou /tmp/dm-build-path')
    mp = os.path.join(build, 'game', 'main.c')
    src = open(mp, encoding='utf-8').read()
    novo = patch(src)
    open(mp, 'w', encoding='utf-8').write(novo)
    os.makedirs(ENG, exist_ok=True)
    open(os.path.join(ENG, 'main.c'), 'w', encoding='utf-8').write(novo)
    print('mecanicas aplicadas em', mp)


if __name__ == '__main__':
    main()
