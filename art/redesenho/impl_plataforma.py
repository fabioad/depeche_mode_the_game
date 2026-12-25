#!/usr/bin/env python3
"""impl_plataforma.py - plataforma com profundidade (frente/atras):

  - chao_em_xy(x, y): o piso elevado (palco + escadas) so vale para y <=
    Y_PLATO (183), a faixa de tras do piso; na frente (y 184..190) o
    personagem esta na rua, em frente a parede da plataforma (sem ficar
    elevado/flutuando).
  - sair da plataforma pela frente (andando para baixo, y > Y_PLATO) inicia
    uma QUEDA de verdade a partir da altura do palco usando o quadro
    FR_DESCIDA ate o chao (sem knockdown).
  - subir (y diminuindo) contra a parede da plataforma estando no chao e
    bloqueado (nao teleporta para cima do palco).

Uso: python3 impl_plataforma.py [--build DIR]
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(AQUI, 'engine')


def troca(src, velho, novo, n=1):
    c = src.count(velho)
    if c != n:
        raise SystemExit(f'ancora com {c} ocorrencias (esperado {n}): {velho[:90]!r}')
    return src.replace(velho, novo)


def patch(src):
    if 'MECANICAS-PLAT2' in src:
        print('plataforma 2 ja aplicada')
        return src
    src = troca(src, '#define Z_ALTO   256          /* 32 px */\n',
                '#define Z_ALTO   256          /* 32 px */\n#define Y_PLATO  183          /* MECANICAS-PLAT2: fundo do palco; y maior = rua na frente */\n')
    src = troca(src, 's16 chao_em(s16 x);\n', 's16 chao_em(s16 x);\ns16 chao_em_xy(s16 x, s16 y);\n')
    # nova funcao depois de chao_em
    velho = '''        if (x >= d && x < d + ESCADA) {
            w = d + ESCADA - x;
            return (s16)(w << 3);
        }
    }
    return 0;
}

u16 no_buraco(s16 x, s16 y) {'''
    novo = '''        if (x >= d && x < d + ESCADA) {
            w = d + ESCADA - x;
            return (s16)(w << 3);
        }
    }
    return 0;
}

/* piso chao_em considerando a profundidade: o palco e as escadas so valem na
   faixa de tras (y <= Y_PLATO); na frente o lutador esta na rua */
s16 chao_em_xy(s16 x, s16 y) {
    if (y > Y_PLATO) return 0;
    return chao_em(x);
}

u16 no_buraco(s16 x, s16 y) {'''
    src = troca(src, velho, novo)
    # chamadas dos lutadores passam a usar chao_em_xy
    src = troca(src, '        s16 nf = chao_em(f->x);', '        s16 nf = chao_em_xy(f->x, f->y);')
    src = troca(src, '''    chao_f[f->n] = chao_em(f->x);
    f->inv = 90;''', '''    chao_f[f->n] = chao_em_xy(f->x, f->y);
    f->inv = 90;''')
    src = troca(src, '''void caiu_alto(Fighter *f, s16 drop) {
    chao_f[f->n] = chao_em(f->x);''', '''void caiu_alto(Fighter *f, s16 drop) {
    chao_f[f->n] = chao_em_xy(f->x, f->y);''')
    src = troca(src, '''void chao_assenta(Fighter *f) {
    if (f->state == FS_MAO) return;
    chao_f[f->n] = chao_em(f->x);''', '''void chao_assenta(Fighter *f) {
    if (f->state == FS_MAO) return;
    chao_f[f->n] = chao_em_xy(f->x, f->y);''')
    src = troca(src, '''    velho = chao_f[f->n];
    novo = chao_em(f->x);
    if (velho >= 192 && novo == 0) { caiu_alto(f, velho); return; }''', '''    velho = chao_f[f->n];
    novo = chao_em_xy(f->x, f->y);
    if (velho >= 192 && novo == 0) { caiu_alto(f, velho); return; }''')
    # chao_anda: sair pela frente da plataforma = queda com FR_DESCIDA
    src = troca(src, '''    velho = chao_f[f->n];
    novo = chao_em(f->x);
    if (f->z == 0 && velho >= 192 && novo == 0 && f->state <= FS_WALK) {
        caiu_alto(f, velho);
        return;
    }''', '''    velho = chao_f[f->n];
    novo = chao_em_xy(f->x, f->y);
    if (f->z == 0 && velho >= 192 && novo == 0 && f->state <= FS_WALK) {
        if (f->y > Y_PLATO) {          /* saiu pela frente do palco: cai ate o chao */
            chao_f[f->n] = 0;
            f->z = velho;
            f->vz = 0;
            f->voa = 0;
            f->state = FS_JUMP;
            f->frame = FR_DESCIDA;
            f->t = 0;
            f->bateu = 0;
            return;
        }
        caiu_alto(f, velho);
        return;
    }''')
    # bloqueia subir contra a parede da plataforma (vindo da rua, y > Y_PLATO)
    src = troca(src, '''    anda(f);
    if (held & (KEY_LEFT | KEY_RIGHT)) tenta_agarrar(f, f->hflip);
    chao_anda(f, ox, oy);''', '''    if (f->z == 0 && chao_f[f->n] == 0 && oy > Y_PLATO && f->y <= Y_PLATO && chao_em(f->x) > 0)
        f->y = oy;                     /* parede da plataforma: nao sobe por tras dela */
    anda(f);
    if (held & (KEY_LEFT | KEY_RIGHT)) tenta_agarrar(f, f->hflip);
    chao_anda(f, ox, oy);''')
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
    print('plataforma 2 aplicada em', mp)


if __name__ == '__main__':
    main()
