#!/usr/bin/env python3
"""impl_mecanicas2.py - segunda leva de mecanicas do roteiro (roda depois de
impl_fases.py e impl_mecanicas.py, sobre o main.c da copia de build):

  - fase 13 (ESC): fase curta e intensa, vai direto ao chefe depois de 2 ondas
  - fase 14 (Halo): placas H-A-L-O pelo cenario (500 de Publico cada, +3000
    pelas quatro)
  - fase 17 (It's No Good): "o Abismo" - corredor escuro sem ondas (brilho 4)
  - fase 18 (Home): 3 arandelas acendem com a Balada do Martin; cada uma
    reacendida tira um reflexo do Inquilino Palido no chefe
  - fase 19 (Dream On): bonus "Afinacao" (minijogo de ritmo de 8 tempos)
  - fase 20 (Precious): escolta da caixinha de musica (inimigos perto dela
    tiram resistencia; se sobreviver ate o fim, +3000 de Publico)
  - fase 22 (Soothe My Soul): duelo de danca contra O Critico (minijogo de
    ritmo; precisa acertar 4 de 8 para vencer)

Uso: python3 impl_mecanicas2.py [--build DIR]
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(AQUI, 'engine')

GLOBAIS = '''u16 fim_pag = 0, fim_t = 0;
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
enum { RIT_NENHUM, RIT_AFINACAO, RIT_DANCA };
u8 rit_tipo = 0, rit_idx = 0, rit_ok = 0, rit_feito = 0;
u16 rit_t = 0;
u8 rit_seq[8];
char rit_buf[8];
'''

FUNCOES_RITMO = '''/* ---- minijogo de ritmo: bonus Afinacao (fase 19) e duelo de danca (22) ---- */
void rit_prompt(void) {
    char *nome;
    if (rit_feito) {
        rit_buf[0] = '0' + rit_ok; rit_buf[1] = '/'; rit_buf[2] = '8'; rit_buf[3] = 0;
        linha(12, FONTE_TITULO, COR_DESTAQUE, rit_buf);
        if (rit_tipo == RIT_AFINACAO)
            linha(15, FONTE_FINO, COR_BRANCO, TX("Bonus audience added!", "Bônus de público somado!"));
        else if (rit_ok >= 4)
            linha(15, FONTE_FINO, COR_BRANCO, TX("The Critic applauds!", "O Crítico aplaude!"));
        else
            linha(15, FONTE_FINO, COR_BRANCO, TX("The Critic yawns... START to retry", "O Crítico bocejou... START para tentar de novo"));
    } else {
        if (rit_seq[rit_idx] == 0) nome = TX("LEFT", "ESQ");
        else if (rit_seq[rit_idx] == 1) nome = TX("RIGHT", "DIR");
        else if (rit_seq[rit_idx] == 2) nome = "A";
        else nome = "B";
        linha(12, FONTE_TITULO, COR_DESTAQUE, nome);
        rit_buf[0] = '0' + (rit_idx + 1); rit_buf[1] = '/'; rit_buf[2] = '8'; rit_buf[3] = 0;
        linha(16, FONTE_FINO, COR_BRANCO, rit_buf);
    }
}

void rit_desenha(void) {
    tela_limpa(TM_TEXTO);
    if (rit_tipo == RIT_AFINACAO) {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("BONUS - TUNING", "BÔNUS - AFINAÇÃO"));
        linha(5, FONTE_TITULO, COR_BRANCO, TX("Tune the rhythm", "Afine no ritmo"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Press the right button on each beat", "Aperte o botão certo em cada compasso"));
    } else {
        linha(2, FONTE_ROTULO, COR_DESTAQUE, TX("DANCE DUEL", "DUELO DE DANÇA"));
        linha(5, FONTE_TITULO, COR_BRANCO, TX("Beat the Critic", "Vença o Crítico"));
        linha(7, FONTE_FINO, COR_BRANCO, TX("Follow the rhythm and dance", "Siga o ritmo e dance"));
    }
    linha(25, FONTE_FINO, COR_CINZA, TX(BT_START " Continue", BT_START " Continuar"));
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

'''

DESENHO = '''    desenha_objs();
    desenha_coracoes();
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
        spr16(176, 150, TILE_ITEM + 12, 0x30);
    }
}'''


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:80]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-C' in src:
        print('mecanicas parte 2 ja aplicadas')
        return src
    # 1) enum ST_RITMO + TP_ESC + globais novas
    src = troca(src, 'enum { ST_INTRO, ST_TITLE, ST_GAME, ST_CLEAR, ST_FORMATION, ST_OVER, ST_DESPEDIDA, ST_FIM };',
                'enum { ST_INTRO, ST_TITLE, ST_GAME, ST_CLEAR, ST_FORMATION, ST_OVER, ST_DESPEDIDA, ST_FIM, ST_RITMO };')
    src = troca(src, 'enum { TP_PD, TP_PL, TP_BU, TP_AUTO, TP_RUSH, TP_FIM };',
                'enum { TP_PD, TP_PL, TP_BU, TP_AUTO, TP_RUSH, TP_FIM, TP_ESC };')
    src = troca(src, 'const u8 fase_tipo[24] = { 0,0,0,0,1,0,1,0,0,0,3,0,0,2,0,4,0,1,3,0,3,2,1,5 };',
                'const u8 fase_tipo[24] = { 0,0,0,0,1,0,1,0,0,0,3,0,6,2,0,4,0,1,3,0,3,2,1,5 };')
    src = troca(src, 'u16 fim_pag = 0, fim_t = 0;\n', GLOBAIS)
    # 2) buraco tambem vale para ESC
    src = troca(src, '    if (tp != TP_PD && tp != TP_AUTO && tp != TP_FIM) return 0;',
                '    if (tp != TP_PD && tp != TP_AUTO && tp != TP_FIM && tp != TP_ESC) return 0;')
    # 3) game_init: zera estado das mecanicas novas
    src = troca(src, '    if (fase_tipo[current_stage] == TP_RUSH) wave = 8;   /* fase RUSH: chefe direto */\n',
                '''    if (fase_tipo[current_stage] == TP_RUSH) wave = 8;   /* fase RUSH: chefe direto */
    quartos[0] = 0; quartos[1] = 0; quartos[2] = 0; quartos_acesos = 0;
    halo_letras[0] = 0; halo_letras[1] = 0; halo_letras[2] = 0; halo_letras[3] = 0; halo_todas = 0;
    caixa_hp = 5; caixa_t = 0;
    abismo_on = 0;
''')
    # 4) provoca: fase 18 acende as arandelas com a Balada
    src = troca(src, '''    dev_sobe(f->n);
    {
        u16 raio = 90;''', '''    dev_sobe(f->n);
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
        u16 raio = 90;''')
    # 5) onda_comeca: reflexos do Inquilino Palido (fase 18)
    src = troca(src, '''    chefe_hp = chefe_max;
    chefe_px = 128;
    on_n = fase_ajuda[k + 1];
    on_t = 420;
}''', '''    chefe_hp = chefe_max;
    chefe_px = 128;
    on_n = fase_ajuda[k + 1];
    on_t = 420;
    if (current_stage == 17) {
        /* Home: cada arandela apagada deixa um reflexo do Inquilino Palido */
        u16 nr = 3 - quartos_acesos, r;
        Fighter *e2;
        if (nr > 2) nr = 2;
        for (r = 0; r < nr; r++) {
            e2 = entra(T_MANCHETE, PAL_CHEFE, r & 1);
            if (e2) { e2->hp = 8 + (current_stage << 1); e2->chefe = 0; }
        }
        on_n = 0;
    }
}''')
    # 6) ST_GAME: Abismo (fase 17), Halo (14) e caixinha (20)
    src = troca(src, '''            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''',
                '''            if (current_stage == 16) {          /* It's No Good: o corredor escuro */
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
            if ((pad0 & KEY_START) || (p2_entrou && (pad1 & KEY_START))) pausa = 1;''')
    # 7) camera: Abismo suspende o gatilho de onda
    src = troca(src, '''                /* ao chegar no gatilho, a camera trava e a onda comeca */
                if (camx + 216 >= gatilho) {
                    wave_lock = 1;
                    lock_x = gatilho + 8;
                    onda_comeca();
                }''', '''                /* ao chegar no gatilho, a camera trava e a onda comeca */
                if (camx + 216 >= gatilho &&
                    !(current_stage == 16 && camx >= 1120 && camx < 1760)) {
                    wave_lock = 1;
                    lock_x = gatilho + 8;
                    onda_comeca();
                }''')
    # 8) fim de onda: ESC curta (fase 13) e bonus da caixinha (fase 20)
    src = troca(src, '''                wave_lock = 0;
                wave++;
                gatilho += ONDA_PASSO;
                if (wave >= NUM_WAVES) {''', '''                wave_lock = 0;
                wave++;
                gatilho += ONDA_PASSO;
                if (fase_tipo[current_stage] == TP_ESC && wave == 2) {
                    /* Enjoy the Silence: fase curta e intensa; sobe direto ao chefe */
                    wave = 8;
                    gatilho = camx + 216;   /* chefe logo apos a segunda onda */
                }
                if (wave >= NUM_WAVES) {''')
    src = troca(src, '''                    } else {
                        /* fase completa: restaura BG texto e mostra clear */
                        state = ST_CLEAR;
                        tela_completa(current_stage);
                    }''', '''                    } else {
                        /* fase completa: restaura BG texto e mostra clear */
                        state = ST_CLEAR;
                        if (current_stage == 19 && caixa_hp > 0) publico_sobe(3000);   /* caixinha salva */
                        tela_completa(current_stage);
                    }''')
    # 9) ST_CLEAR: minijogos de ritmo depois das fases 19 e 22
    src = troca(src, '''        else if (state == ST_CLEAR) {
            if ((pad0 | pad1) & KEY_START) {
                current_stage++;
                if (current_stage >= NSTAGES) {''', '''        else if (state == ST_CLEAR) {
            if (((pad0 | pad1) & KEY_START) && (current_stage == 18 || current_stage == 21)) {
                state = ST_RITMO;
                rit_comeca(current_stage == 18 ? RIT_AFINACAO : RIT_DANCA);
            }
            else if ((pad0 | pad1) & KEY_START) {
                current_stage++;
                if (current_stage >= NSTAGES) {''')
    src = troca(src, '        else if (state == ST_FIM) {', '''        else if (state == ST_RITMO) {
            if (rit_passo(pad0 | pad1)) {
                current_stage++;
                state = ST_FORMATION;
                spcStop();
            }
        }
        else if (state == ST_FIM) {''')
    # 10) desenho: letras do Halo e caixinha
    src = troca(src, '''    desenha_objs();
    desenha_coracoes();
}''', DESENHO)
    # 11) funcoes do minijogo antes de encanta (depois de publico_sobe)
    src = troca(src, 'void encanta(Fighter *f) {', FUNCOES_RITMO + 'void encanta(Fighter *f) {')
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
    print('mecanicas parte 2 aplicadas em', mp)


if __name__ == '__main__':
    main()
