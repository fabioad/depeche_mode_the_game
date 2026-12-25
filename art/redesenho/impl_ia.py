#!/usr/bin/env python3
"""impl_ia.py - comportamentos proprios para os inimigos tematicos:

  - fase 23 (Cover Me): executivo = DRONE DE PROPAGANDA - flutua (z alto),
    persegue o alvo e projeta "teloes" (flash que tonteia o jogador)
  - fase 15 (Walking in My Shoes): paparazzo = MASCARADO-PASSARO - vem em
    revoada, paira sobre o alvo e da rasantes (voadora); usa o quadro de pulo
    enquanto paira

Uso: python3 impl_ia.py [--build DIR]
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(AQUI, 'engine')

IA = '''    if (current_stage == 22 && tp == T_EXECUTIVO) {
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
'''


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:80]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-IA' in src:
        print('IA tematica ja aplicada')
        return src
    # 1) ramos proprios no inicio de ia()
    src = troca(src, '''    if (e->espera) e->espera--;
    st = e->state;
    tp = e->tipo;
''', '''    if (e->espera) e->espera--;
    st = e->state;
    tp = e->tipo;
''' + IA)
    # 2) FS_TIRO: drone usa o flash (projecao) quando nao tem tiro proprio
    src = troca(src, '''        if (f->t == 10) {
            if (tp_tiro[f->tipo] == TI_FLASH) flash(f);
            else tiro_novo(tp_tiro[f->tipo], f->hflip ? f->x - 16 : f->x + 16, f->y, f->hflip);
        } else if (f->t > 26) muda(f, FS_IDLE, FR_IDLE);''', '''        if (f->t == 10) {
            if (tp_tiro[f->tipo] == TI_FLASH) flash(f);
            else if (tp_tiro[f->tipo]) tiro_novo(tp_tiro[f->tipo], f->hflip ? f->x - 16 : f->x + 16, f->y, f->hflip);
            else if (current_stage == 22 && f->tipo == T_EXECUTIVO) flash(f);   /* drone projeta tela */
        } else if (f->t > 26) muda(f, FS_IDLE, FR_IDLE);''')
    # 3) quadro de "voando" para drone e passaro
    src = troca(src, '''    if (f->state == FS_KDOWN) q |= FR_CAIDO;
    else q |= f->frame;''', '''    if (f->state == FS_KDOWN) q |= FR_CAIDO;
    else q |= f->frame;
    if (f->inimigo && f->state != FS_KDOWN) {
        if (current_stage == 22 && f->tipo == T_EXECUTIVO) q = (q & 0xFFF0) | FR_PULO;                          /* drone */
        if (current_stage == 14 && f->tipo == T_PAPARAZZO && f->state != FS_JUMP) q = (q & 0xFFF0) | FR_PULO;  /* passaro */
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
    print('IA tematica aplicada em', mp)


if __name__ == '__main__':
    main()
