#!/usr/bin/env python3
"""impl_esc.py - fase 13 (Enjoy the Silence) como ESCALADA VERTICAL de verdade.

  - copia out/fase13.{pic,pal,map,far} (cenario vertical 256x1024, mapa em
    linhas 128x32) para a copia de build
  - patcheia main.c: camera vertical camy, scroll vertical do BG1 (VOFS) num
    mapa SC_32x64 com streaming de linhas no vblank, sprites desenhados com
    -camy, fisica/limites relativos a camy, ondas disparadas por altura
    (camy <= esc_gat): 2 ondas na subida e o chefe no cume.

Uso: python3 impl_esc.py [--build DIR]
"""
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'out')
ENG = os.path.join(AQUI, 'engine')

GLOBAIS = '''u8 shake_t = 0;
/* ---- ESC vertical (MECANICAS-ESC) ---- */
#define ESC_H 1024
s16 camy = 0;
u16 esc_gat = 0;
s16 esc_prox = 0x7FFF;      /* proxima linha do mapa a preparar (decresce) */
u16 esc_linha[32];          /* linha preparada do mapa (32 tiles) */
u16 esc_pronta = 0;
s16 esc_n = 0;
'''

FUNCOES = '''/* ---- ESC vertical: linhas do mapa no BG1 em SC_32x64 (256x512 px) ---- */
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

'''


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:80]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-ESC' in src:
        print('ESC vertical ja aplicado')
        return src
    # globais
    src = troca(src, 'u8 shake_t = 0;\n', GLOBAIS)
    # funcoes antes de stages[]
    src = troca(src, 'const StageDef stages[NSTAGES] = {', FUNCOES + 'const StageDef stages[NSTAGES] = {')
    # chao_em / no_buraco: ESC e plano unico (sem palcos nem buraco)
    src = troca(src, '    if (fase_tipo[current_stage] == TP_BU || fase_tipo[current_stage] == TP_RUSH) return 0;\n    b = current_stage;',
                '    if (fase_tipo[current_stage] == TP_BU || fase_tipo[current_stage] == TP_RUSH || fase_tipo[current_stage] == TP_ESC) return 0;\n    b = current_stage;')
    src = troca(src, '    if (tp != TP_PD && tp != TP_AUTO && tp != TP_FIM && tp != TP_ESC) return 0;',
                '    if (tp != TP_PD && tp != TP_AUTO && tp != TP_FIM) return 0;')
    # prende: sem lock_x no ESC
    src = troca(src, '        if (wave_lock && b > lock_x) b = lock_x;',
                '        if (wave_lock && fase_tipo[current_stage] != TP_ESC && b > lock_x) b = lock_x;')
    # limite de y do jogador relativo a camy
    src = troca(src, '''    if (f->y < FLOOR_TOP) f->y = FLOOR_TOP;
    if (f->y > FLOOR_BOTTOM) f->y = FLOOR_BOTTOM;''', '''    {
        s16 ft = FLOOR_TOP, fb = FLOOR_BOTTOM;
        if (fase_tipo[current_stage] == TP_ESC) { ft += camy; fb += camy; }
        if (f->y < ft) f->y = ft;
        if (f->y > fb) f->y = fb;
    }''')
    # entra(): y dos inimigos na banda visivel (relativo a camy no ESC)
    src = troca(src, '''            y = 154 + (rnd() & 31);
            if (y < Y_BURACO && x >= bur_x0[current_stage] && x < bur_x1[current_stage]) y = 172;''',
                '''            y = 154 + (rnd() & 31);
            if (fase_tipo[current_stage] == TP_ESC) y += camy;
            else if (y < Y_BURACO && x >= bur_x0[current_stage] && x < bur_x1[current_stage]) y = 172;''')
    # objs_passo: sem itens de chao no ESC
    src = troca(src, '''void objs_passo(void) {
    Objeto *o = objs;
    u16 k;
    s16 x, y;
    if (ob_prox < OB_FASE) {''', '''void objs_passo(void) {
    Objeto *o = objs;
    u16 k;
    s16 x, y;
    if (fase_tipo[current_stage] == TP_ESC) return;
    if (ob_prox < OB_FASE) {''')
    # desenha(): offset vertical + sombra + quadros de drone/passaro
    src = troca(src, '''    y = f->y - ((f->z + chao_f[f->n]) >> 3);
    n = f->n;''', '''    y = f->y - ((f->z + chao_f[f->n]) >> 3);
    if (fase_tipo[current_stage] == TP_ESC) y -= camy;
    n = f->n;''')
    src = troca(src, '    if (f->z || chao_f[f->n]) sombra(x, f->y - 5);   /* sombra no chao mostra a altura */',
                '    if (f->z || chao_f[f->n]) sombra(x, y + ((f->z + chao_f[f->n]) >> 3) - 5);   /* sombra no chao mostra a altura */')
    # desenha_tiros / objs / faiscas / coracoes com camy
    src = troca(src, '                y = o->y - 16 - (o->z >> 3);\n                if (o->tipo == TI_MANCHETE) {',
                '                y = o->y - 16 - (o->z >> 3);\n                if (fase_tipo[current_stage] == TP_ESC) y -= camy;\n                if (o->tipo == TI_MANCHETE) {')
    src = troca(src, '''                if (o->tipo == OB_PEDESTAL) {
                    y = o->y - 8;''', '''                if (o->tipo == OB_PEDESTAL) {
                    y = o->y - 8;
                    if (fase_tipo[current_stage] == TP_ESC) y -= camy;''')
    src = troca(src, '''                } else {
                    spr16(x + 8, o->y - 16, TILE_ITEM + ((o->tipo - 1) << 2), 0x30);
                }''', '''                } else {
                    spr16(x + 8, o->y - 16 - ((fase_tipo[current_stage] == TP_ESC) ? camy : 0), TILE_ITEM + ((o->tipo - 1) << 2), 0x30);
                }''')
    src = troca(src, '''            x = fx_x[k] - camx;
            y = fx_y[k];''', '''            x = fx_x[k] - camx;
            y = fx_y[k];
            if (fase_tipo[current_stage] == TP_ESC) y -= camy;''')
    src = troca(src, '            if (x > -8 && x < SCREEN_W) spr(x, cor_y[k], TILE_CORACAO, ATTR_BARRA, 0);',
                '            if (x > -8 && x < SCREEN_W) spr(x, cor_y[k] - ((fase_tipo[current_stage] == TP_ESC) ? camy : 0), TILE_CORACAO, ATTR_BARRA, 0);')
    # game_init: zera camy e posiciona jogador no pe da montanha
    src = troca(src, '''    camx = 0; wave = 0; wave_lock = 0; bgloaded = 0;
    auto_cam = 0; auto_resto = 0;''', '''    camx = 0; wave = 0; wave_lock = 0; bgloaded = 0;
    camy = 0; esc_gat = 0; esc_prox = 0x7FFF; esc_pronta = 0;
    auto_cam = 0; auto_resto = 0;''')
    src = troca(src, '''    fighter_reset(&player2, 40, 185, 0);
    player2.active = (p2_entrou && vidas[1]) ? 1 : 0;''', '''    fighter_reset(&player2, 40, 185, 0);
    player2.active = (p2_entrou && vidas[1]) ? 1 : 0;
    if (fase_tipo[current_stage] == TP_ESC) {
        camy = ESC_H - 224;
        esc_gat = 650;
        player.y = camy + 170;
        player2.y = camy + 185;
    }''')
    # loop: prepara/envia linha do ESC no lugar do anel de colunas
    src = troca(src, '''            objs_passo();
            cen_prepara();''', '''            objs_passo();
            if (fase_tipo[current_stage] == TP_ESC) esc_prepara();
            else cen_prepara();''')
    src = troca(src, '        WaitForVBlank();\n        envia_quadros();\n        if (state == ST_GAME && bgloaded == 2) {',
                '        WaitForVBlank();\n        envia_quadros();\n        if (fase_tipo[current_stage] == TP_ESC && bgloaded == 2 && state == ST_GAME) esc_envia();\n        if (state == ST_GAME && bgloaded == 2) {')
    src = troca(src, '            if (bgloaded == 2) cen_envia();',
                '            if (bgloaded == 2 && fase_tipo[current_stage] != TP_ESC) cen_envia();')
    src = troca(src, '''                /* o anel inteiro (64 colunas) com a tela ainda apagada */
                { u16 i;
                  for (i = 0; i < 64; i++) {
                      cen_le(i);
                      cen_grava(i);
                  }
                  cen_prox = 64;
                  cen_pronta = 0;
                }
                cam_tela = camx;
                bgSetScroll(0, cam_tela & 511, 0);
                bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);''', '''                if (fase_tipo[current_stage] == TP_ESC) {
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
                if (fase_tipo[current_stage] == TP_ESC) {
                    bgSetScroll(0, 0, camy & 511);
                    bgSetScroll(1, 0, (camy >> 2) & 511);
                } else {
                    bgSetScroll(0, cam_tela & 511, 0);
                    bgSetScroll(1, (cam_tela >> 2) & 511, CEN_BG2_Y);
                }''')
    src = troca(src, '                bgSetMapPtr(0, CEN_BG1, SC_64x32);',
                '                bgSetMapPtr(0, CEN_BG1, (fase_tipo[current_stage] == TP_ESC) ? SC_32x64 : SC_64x32);')
    # vblank: scroll vertical do ESC
    src = troca(src, '''            bgSetScroll(0, (cam_tela + ((shake_t & 1) ? 3 : 0)) & 511, (shake_t & 2) ? 2 : 0);
            bgSetScroll(1, ((cam_tela >> 2) + ((shake_t & 1) ? 1 : 0)) & 511, CEN_BG2_Y + ((shake_t & 2) ? 1 : 0));   /* fundo a 1/4 da velocidade */''',
                '''            if (fase_tipo[current_stage] == TP_ESC) {
                bgSetScroll(0, 0, (camy + ((shake_t & 1) ? 3 : 0)) & 511);
                bgSetScroll(1, 0, ((camy >> 2) + ((shake_t & 2) ? 1 : 0)) & 511);
            } else {
                bgSetScroll(0, (cam_tela + ((shake_t & 1) ? 3 : 0)) & 511, (shake_t & 2) ? 2 : 0);
                bgSetScroll(1, ((cam_tela >> 2) + ((shake_t & 1) ? 1 : 0)) & 511, CEN_BG2_Y + ((shake_t & 2) ? 1 : 0));   /* fundo a 1/4 da velocidade */
            }''')
    # camera: ESC so rola na vertical (camy)
    src = troca(src, '''                if (fase_tipo[current_stage] == TP_ESC) camx = 0;   /* ESC: arena fixa no cume */
                else if (target > camx) camx = target;''', '''                if (fase_tipo[current_stage] != TP_ESC && target > camx) camx = target;''')
    src = troca(src, '''                if (camx + 216 >= gatilho &&
                    !(current_stage == 16 && camx >= 1120 && camx < 1760)) {''', '''                if (fase_tipo[current_stage] != TP_ESC &&
                    camx + 216 >= gatilho &&
                    !(current_stage == 16 && camx >= 1120 && camx < 1760)) {''')
    src = troca(src, '''                if (fase_tipo[current_stage] == TP_ESC) {
                    /* Enjoy the Silence: arena fixa; ondas em sequencia e depois o chefe */
                    if (wave == 2) wave = 8;
                    gatilho = camx + 216;
                }''', '''                if (fase_tipo[current_stage] == TP_ESC) {
                    /* ESC: sobe a montanha; depois de 2 ondas vai ao chefe no cume */
                    if (wave == 2) { wave = 8; esc_gat = 8; }
                    else esc_gat -= 230;
                }''')
    # ST_GAME: camera vertical do ESC + disparo das ondas por altura
    src = troca(src, '''            if (shake_t) shake_t--;''', '''            if (fase_tipo[current_stage] == TP_ESC && !wave_lock) {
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
            if (shake_t) shake_t--;''')
    src = troca(src, '''        e->x = camx + 170;\n        e->y = 172;\n        e->z = MAO_ALTO;''', '''        e->x = camx + 170;\n        e->y = 172 + ((fase_tipo[current_stage] == TP_ESC) ? camy : 0);\n        e->z = MAO_ALTO;''')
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
    game = os.path.join(build, 'game')
    for ext in ('pic', 'pal', 'map', 'far'):
        shutil.copyfile(os.path.join(OUT, f'fase13.{ext}'), os.path.join(game, 'gfx', f'fase13.{ext}'))
    mp = os.path.join(game, 'main.c')
    src = open(mp, encoding='utf-8').read()
    novo = patch(src)
    open(mp, 'w', encoding='utf-8').write(novo)
    os.makedirs(ENG, exist_ok=True)
    open(os.path.join(ENG, 'main.c'), 'w', encoding='utf-8').write(novo)
    print('ESC vertical aplicado em', mp)


if __name__ == '__main__':
    main()
