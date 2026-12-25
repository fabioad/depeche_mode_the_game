#!/usr/bin/env python3
"""impl_pulo.py - ajustes de pulo/plataforma e titulo:

  - titulo: "THE GAME" -> "THE TRIBUTE GAME" (tela de titulo e tela final)
  - pulo: ao descer (vz < 0), o lutador em FS_JUMP usa o quadro FR_DESCIDA
    ("quadro de queda do pulo") em vez de FR_PULO
  - fisica: durante o pulo o piso (chao_f) acompanha chao_em(x), mantendo a
    altura do mundo (z + chao_f); assim sai da plataforma e cai ate o chao de
    verdade (sem cair deitado/voando nem teleportar ao pousar).

Uso: python3 impl_pulo.py [--build DIR]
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
    if 'MECANICAS-PULO' in src:
        print('pulo/titulo ja aplicados')
        return src
    src = troca(src, '#define FR_AGACHA 15\n', '#define FR_AGACHA 15\n/* MECANICAS-PULO */\n')
    # 1) titulo e tela final
    src = troca(src, '        linha(13, FONTE_ROTULO, COR_CINZA, "THE GAME");',
                '        linha(13, FONTE_ROTULO, COR_CINZA, "THE TRIBUTE GAME");')
    src = troca(src, '        linha(6, FONTE_ROTULO, COR_BRANCO, "THE GAME");',
                '        linha(6, FONTE_ROTULO, COR_BRANCO, "THE TRIBUTE GAME");')
    # 2) quadro de queda ao descer
    src = troca(src, '''    } else if (st == FS_JUMP || st == FS_JCHUTE || st == FS_JBAIXO) {
        if (f->bateu == 0) {''', '''    } else if (st == FS_JUMP || st == FS_JCHUTE || st == FS_JBAIXO) {
        if (st == FS_JUMP && f->vz < 0 && f->frame == FR_PULO) f->frame = FR_DESCIDA;
        if (f->bateu == 0) {''')
    # 3) fisica: piso acompanha chao_em(x) no ar (altura do mundo continua)
    src = troca(src, '''    if (f->voa) {
        d = f->resto + f->voa;
        f->resto = d & 7;
        d >>= 3;
        if (f->vdir) f->x -= d; else f->x += d;
        prende(f);
    }
    if (f->z > 0) return 0;
    f->z = 0;
    f->vz = 0;
    f->voa = 0;
    return 1;
}''', '''    if (f->voa) {
        d = f->resto + f->voa;
        f->resto = d & 7;
        d >>= 3;
        if (f->vdir) f->x -= d; else f->x += d;
        prende(f);
    }
    {
        s16 nf = chao_em(f->x);
        if (nf != chao_f[f->n]) {
            s16 h = f->z + chao_f[f->n];   /* altura no mundo */
            f->z = h - nf;
            if (f->z < 0) f->z = 0;
            chao_f[f->n] = nf;
        }
    }
    if (f->z > 0) return 0;
    f->z = 0;
    f->vz = 0;
    f->voa = 0;
    return 1;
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
    game = os.path.join(build, 'game')
    mp = os.path.join(game, 'main.c')
    # Makefile: titulo interno da ROM (21 caracteres cabem no cabecalho SNES)
    mkp = os.path.join(game, 'Makefile')
    mk = open(mkp, encoding='utf-8').read()
    mk = mk.replace('ROMTITLE    := DEPECHE MODE THE GAME', 'ROMTITLE    := DEPECHE MODE TRIBUTE')
    open(mkp, 'w', encoding='utf-8').write(mk)
    src = open(mp, encoding='utf-8').read()
    novo = patch(src)
    open(mp, 'w', encoding='utf-8').write(novo)
    os.makedirs(ENG, exist_ok=True)
    open(os.path.join(ENG, 'main.c'), 'w', encoding='utf-8').write(novo)
    print('pulo/titulo aplicados em', mp)


if __name__ == '__main__':
    main()
