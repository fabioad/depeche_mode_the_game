#!/usr/bin/env python3
"""impl_mecanicas3.py - terceira leva de mecanicas do roteiro (depois de
impl_fases.py, impl_mecanicas.py e impl_mecanicas2.py):

  - fase 06: bonus "Desmanche" - carro velho em x=760; 6 golpes em 30 s dao
    +2000 de Publico e derrubam a placa (rosa)
  - fase 09: provocacao faz a tela tremer (shake no scroll do BG)
  - fase 13 (ESC): arena fixa no cume (sem rolagem), ondas em sequencia + chefe
  - fase 14 (Halo): lencos no varal (arrancar cega quem esta perto) e bonus
    por encantar 4+ fas
  - fase 14: bloco de encapuzados (saem juntos do mesmo lado; derrubar um
    deixa os outros tontos)
  - fase 16 (RUSH): Martin obrigatorio, Dave sem voz (sem provocacao) e sem
    golpe de arma
  - fase 18 (Home): o Inquilino Palido ronda a fase (nao conta como inimigo da
    onda, foge das arandelas acesas, nao morre facil)
  - fase 23 (Cover Me): bots de comentarios (grafico) se duplicam ao cair
  - fase 24: a partida jogavel contra O Tempo (8 compassos de ritmo, sem
    derrota) antes das telas do final

Uso: python3 impl_mecanicas3.py [--build DIR]
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(AQUI, 'engine')

GLOBAIS = '''char rit_buf[8];
/* ---- mecanicas parte 3 (MECANICAS-D) ---- */
u8 circo_fas = 0;
u8 lenco[3] = { 0, 0, 0 };
const s16 lenco_x[3] = { 700, 1600, 2300 };
u16 carro_hp = 0;
u16 carro_t = 0;
u8 carro_on = 0;
u8 shake_t = 0;
'''


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:80]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-D' in src:
        print('mecanicas parte 3 ja aplicadas')
        return src
    # 0) RIT_TEMPO + globais + prototipo de entra()
    src = troca(src, 'enum { RIT_NENHUM, RIT_AFINACAO, RIT_DANCA };',
                'enum { RIT_NENHUM, RIT_AFINACAO, RIT_DANCA, RIT_TEMPO };')
    src = troca(src, 'char rit_buf[8];\n', GLOBAIS)
    src = troca(src, 'u16 especial(Fighter *f);\n\n/* aplica um golpe em f; devolve 1 se pegou */',
                'u16 especial(Fighter *f);\nFighter *entra(u16 tipo, u16 pal, u16 esq);\n\n/* aplica um golpe em f; devolve 1 se pegou */')
    # 1) game_init: zera estado novo + Inquilino Palido na fase 18
    src = troca(src, '    abismo_on = 0;\n    hud_campos();',
                '''    abismo_on = 0;
    circo_fas = 0; lenco[0] = 0; lenco[1] = 0; lenco[2] = 0;
    carro_hp = 6; carro_t = 0; carro_on = 0;
    shake_t = 0;
    hud_campos();''')
    src = troca(src, '''        if (joga(0) && joga(1)) { reserva[0] = NINGUEM; reserva[1] = NINGUEM; }
        pausa = 0;
    }
}''', '''        if (joga(0) && joga(1)) { reserva[0] = NINGUEM; reserva[1] = NINGUEM; }
        pausa = 0;
    }
    if (current_stage == 17) {           /* Home: o Inquilino Palido ronda a fase toda */
        Fighter *e0 = entra(T_SEGURANCA, PAL_INIMIGO, 0);
        if (e0) { e0->hp = 250; e0->espera = 80; e0->x = 300; }
    }
}''')
    # 2) onda_passo: inquilino nao conta como inimigo da onda; bloco do circo
    src = troca(src, '''        if (e->active) {
            vivos++;
            if (e->chefe) soma += e->hp;
        }''', '''        if (e->active) {
            if (!(current_stage == 17 && e->tipo == T_SEGURANCA)) vivos++;
            if (e->chefe) soma += e->hp;
        }''')
    src = troca(src, '''            on_i++;
            on_t = 40;
        }
        on_n--;
        on_lado ^= 1;
        entra(fase_tipos[current_stage * 3 + k - 1], PAL_INIMIGO + k - 1, on_lado);''',
                '''            on_i++;
            on_t = (current_stage == 14) ? 8 : 40;
        }
        on_n--;
        if (current_stage != 14) on_lado ^= 1;      /* circo: o bloco vem junto do mesmo lado */
        entra(fase_tipos[current_stage * 3 + k - 1], PAL_INIMIGO + k - 1, on_lado);''')
    # 3) fm_livre: fase 16 exige Martin
    src = troca(src, '    if (current_stage == 7 && c != MARTIN && !fm_escolhido(MARTIN)) return 0;',
                '''    if (current_stage == 7 && c != MARTIN && !fm_escolhido(MARTIN)) return 0;
    if (current_stage == 15 && c != MARTIN && !fm_escolhido(MARTIN)) return 0;   /* RUSH: Martin obrigatorio */''')
    # 4) provoca: Dave sem voz (16), tremor de tela (09)
    src = troca(src, '''    if (f->inimigo) return;
    if (prov_t[f->n]) return;
    prov_t[f->n] = 45;''', '''    if (f->inimigo) return;
    if (current_stage == 15 && pers[f->n] == DAVE) return;   /* RUSH/Montreal: Dave sem voz */
    if (prov_t[f->n]) return;
    prov_t[f->n] = 45;
    if (current_stage == 8) shake_t = 16;                    /* megafones: a tela treme */''')
    # 5) comeca_soco: Dave sem golpe de arma na fase 16
    src = troca(src, '''    if (f->arma) {
        f->golpe = G_ARMA;''', '''    if (f->arma && !(current_stage == 15 && f->inimigo == 0 && pers[f->n] == DAVE)) {
        f->golpe = G_ARMA;''')
    # 6) fighter_hit: bots que se duplicam (23); bloco que se desfaz (14)
    src = troca(src, '''    cai = tipo & DERRUBA;
    if (f->hp == 0) cai = 1;''', '''    cai = tipo & DERRUBA;
    if (f->hp == 0) cai = 1;
    if (f->hp == 0 && f->inimigo && current_stage == 22 && f->tipo == T_GRAFICO && (rnd() & 1)) {
        Fighter *ec = entra(T_GRAFICO, f->pal, 0);      /* bot de comentarios se duplica */
        if (ec) { ec->hp = 3; ec->x = f->x + 18; ec->chefe = 0; }
    }''')
    src = troca(src, '''    if (cai) {
        derruba(f, dir, 16, 20);
        return 1;
    }''', '''    if (cai) {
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
    }''')
    # 7) encanta: conta fas encantados no circo
    src = troca(src, '''    coracao_poe(f->x, f->y - 52);
    if (current_stage == 21 && (pers[0] == DAVE || (player2.active && pers[1] == DAVE)))''',
                '''    coracao_poe(f->x, f->y - 52);
    if (current_stage == 13) circo_fas++;
    if (current_stage == 21 && (pers[0] == DAVE || (player2.active && pers[1] == DAVE)))''')
    # 8) ST_GAME: shake, lencos (14), Inquilino Palido (18), Desmanche (06)
    src = troca(src, '''            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''',
                '''            if (shake_t) shake_t--;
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
            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''')
    # 9) camera: ESC arena fixa
    src = troca(src, '''                if (target > camx) camx = target;
                if (fase_tipo[current_stage] == TP_AUTO) {   /* rolagem automatica */''',
                '''                if (fase_tipo[current_stage] == TP_ESC) camx = 0;   /* ESC: arena fixa no cume */
                else if (target > camx) camx = target;
                if (fase_tipo[current_stage] == TP_AUTO) {   /* rolagem automatica */''')
    src = troca(src, '''                if (fase_tipo[current_stage] == TP_ESC && wave == 2) {
                    /* Enjoy the Silence: fase curta e intensa; sobe direto ao chefe */
                    wave = 8;
                    gatilho = camx + 216;   /* chefe logo apos a segunda onda */
                }''', '''                if (fase_tipo[current_stage] == TP_ESC) {
                    /* Enjoy the Silence: arena fixa; ondas em sequencia e depois o chefe */
                    if (wave == 2) wave = 8;
                    gatilho = camx + 216;
                }''')
    # 10) fim de fase: bonus do circo; fase 24 vai para a partida contra o Tempo
    src = troca(src, '''                        if (current_stage == 19 && caixa_hp > 0) publico_sobe(3000);   /* caixinha salva */
                        tela_completa(current_stage);''', '''                        if (current_stage == 19 && caixa_hp > 0) publico_sobe(3000);   /* caixinha salva */
                        if (current_stage == 13 && circo_fas >= 4) publico_sobe(3000);  /* encantou os fas */
                        tela_completa(current_stage);''')
    src = troca(src, '''                    if (fase_tipo[current_stage] == TP_FIM) {
                        /* Ghosts Again: continua no final do jogo */
                        state = ST_FIM;
                        fim_pag = 0;
                        spcFadeModuleVolume(20, 0);
                        tela_fim_pag(0);
                    } else {''', '''                    if (fase_tipo[current_stage] == TP_FIM) {
                        /* Ghosts Again: a partida contra o Tempo antes do final */
                        state = ST_RITMO;
                        rit_comeca(RIT_TEMPO);
                    } else {''')
    # 11) ST_RITMO: RIT_TEMPO leva ao ST_FIM
    src = troca(src, '''        else if (state == ST_RITMO) {
            if (rit_passo(pad0 | pad1)) {
                current_stage++;
                state = ST_FORMATION;
                spcStop();
            }
        }''', '''        else if (state == ST_RITMO) {
            if (rit_passo(pad0 | pad1)) {
                if (rit_tipo == RIT_TEMPO) {
                    state = ST_FIM;
                    fim_pag = 0;
                    spcFadeModuleVolume(20, 0);
                    tela_fim_pag(0);
                } else {
                    current_stage++;
                    state = ST_FORMATION;
                    spcStop();
                }
            }
        }''')
    # 12) ritmo: textos do RIT_TEMPO
    src = troca(src, '''        linha(7, FONTE_FINO, COR_BRANCO, TX("Press the right button on each beat", "Aperte o botão certo em cada compasso"));
    } else {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("DANCE DUEL", "DUELO DE DANÇA"));''',
                '''        linha(7, FONTE_FINO, COR_BRANCO, TX("Press the right button on each beat", "Aperte o botão certo em cada compasso"));
    } else if (rit_tipo == RIT_TEMPO) {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("THE GAME AGAINST TIME", "A PARTIDA CONTRA O TEMPO"));
        linha(5, FONTE_TITULO, COR_BRANCO, TX("Play until dawn", "Jogue até o amanhecer"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Keep the rhythm, move by move", "Siga o ritmo, jogada a jogada"));
    } else {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("DANCE DUEL", "DUELO DE DANÇA"));''')
    src = troca(src, '''        if (rit_tipo == RIT_AFINACAO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("Bonus audience added!", "Bônus de público somado!"));
        else if (rit_ok >= 4)''', '''        if (rit_tipo == RIT_AFINACAO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("Bonus audience added!", "Bônus de público somado!"));
        else if (rit_tipo == RIT_TEMPO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("The sun rises! Time leaves.", "O sol nasce! O Tempo vai embora."));
        else if (rit_ok >= 4)''')
    # 13) vblank: tremor de tela no scroll
    src = troca(src, '''            bgSetScroll(0, cam_tela & 511, 0);
            bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);   /* fundo a 1/4 da velocidade */
            hud_pisca();''', '''            bgSetScroll(0, (cam_tela + ((shake_t & 1) ? 3 : 0)) & 511, (shake_t & 2) ? 2 : 0);
            bgSetScroll(1, ((cam_tela >> 2) + ((shake_t & 1) ? 1 : 0)) & 511, CEN_BG2_Y + ((shake_t & 2) ? 1 : 0));   /* fundo a 1/4 da velocidade */
            hud_pisca();''')
    # 14) game_draw: lencos do circo e carro do Desmanche
    src = troca(src, '''    if (current_stage == 19 && caixa_hp > 0) {   /* Precious: a caixinha de musica */
        spr16(176, 150, TILE_ITEM + 12, 0x30);
    }
}''', '''    if (current_stage == 19 && caixa_hp > 0) {   /* Precious: a caixinha de musica */
        spr16(176, 150, TILE_ITEM + 12, 0x30);
    }
    if (current_stage == 13) {             /* Halo: lencos no varal */
        u16 lk;
        for (lk = 0; lk < 3; lk++) if (!lenco[lk]) {
            s16 sx = lenco_x[lk] - camx;
            if (sx > -16 && sx < SCREEN_W + 8) {
                spr16(sx - 8, 124, TILE_ITEM, 0x30);
                spr16(sx - 8, 140, TILE_ITEM, 0x30);
            }
        }
    }
    if (current_stage == 5 && carro_hp > 0 && carro_on) {   /* Desmanche: carro velho */
        s16 sx = 760 - camx;
        if (sx > -32 && sx < SCREEN_W + 8) {
            palavra(sx - 10, 146, "CAR");
            spr(sx, 160, TILE_PEDESTAL, 0x30, 0);
            spr(sx + 8, 160, TILE_PEDESTAL + 1, 0x30, 0);
        }
    }
}''')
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
    print('mecanicas parte 3 aplicadas em', mp)


if __name__ == '__main__':
    main()
