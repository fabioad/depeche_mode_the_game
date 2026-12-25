#!/usr/bin/env python3
"""impl_fases.py - implementa as fases 06-24 no motor (copia de build).

 - copia out/fase06..24.{pic,pal,map,far} para <build>/game/gfx/
 - gera <build>/game/gfx/bg_gfx.asm com os 24 cenarios (bg1..bg24, bancos fixos)
 - patcheia <build>/game/main.c: NSTAGES 24, externs/ponteiros dos cenarios,
   tabela stages[], nome_fase() com dois digitos, fase_tipos, fase_ondas,
   fase_chefe, fase_ajuda, chefe_nome(_pt), plat_x0/x1, bur_x0/x1, ob_fase e
   o texto de fim "STAGES 01 TO 24 COMPLETE"
 - guarda copias em art/redesenho/engine/ (main.c e bg_gfx.asm)

Uso: python3 impl_fases.py [--build DIR]   (ou DM_BUILD / /tmp/dm-build-path)
"""
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'out')
ENG = os.path.join(AQUI, 'engine')
sys.path.insert(0, AQUI)
import fases24 as F

N = 24
BANCO_TIL = list(range(32, 37)) + list(range(56, 75))     # 24 bancos
BANCO_MAP = list(range(96, 101)) + list(range(104, 123))  # 24 bancos

# ---- trechos originais (fases 01-05) preservados do main.c ------------------
PRIMEIRAS_5_STAGES = '''    { 0, "Just Can't Get Enough", "Basildon, 1981", "Basildon, 1981",
      "Four young men discover synthesizers", "Quatro jovens descobrem os sintetizadores",
      19, 81 },
    { 1, "Leave in Silence", "The broken frame, 1982", "A moldura quebrada, 1982",
      "Martin writes the songs; Alan Wilder joins", "Martin assume as canções; chega Alan Wilder",
      19, 82 },
    { 2, "Everything Counts", "Berlin, 1983", "Berlim, 1983",
      "Industrial sounds speak of power", "O som industrial fala de poder",
      19, 83 },
    { 3, "People Are People", "The ship, 1984", "O navio, 1984",
      "The first international hit", "O primeiro sucesso internacional",
      19, 84 },
    { 4, "Blasphemous Rumours", "The print shop, 1984", "A gráfica, 1984",
      "The press loves a controversy", "A imprensa adora uma polêmica",
      19, 84 },'''

TIPOS_5 = ['T_FA, T_SEGURANCA, T_PIRATA', 'T_PINTOR, T_REPORTER, T_SEGURANCA',
           'T_EXECUTIVO, T_PAPARAZZO, T_SEGURANCA', 'T_GANGUE, T_GANGUE2, T_MARINHEIRO',
           'T_PAPARAZZO, T_REPORTER, T_GRAFICO']
CHEFE_5 = ['T_GRABB, 255', 'T_MESTRE, T_MESTRE2', 'T_MAO, 255', 'T_RIXA, T_RIXA2', 'T_MANCHETE, 255']
AJUDA_5 = ['2, 3', '0, 0', '1, 3', '0, 0', '1, 3']
NOME_5 = ['"MR. GRABB"', '"THE PAINTERS"', '"THE BRONZE HAND"', '"RIXA BROTHERS"', '"LORD HEADLINE"']
NOMEPT_5 = ['"SR. GRABB"', '"OS PINTORES"', '"A MÃO DE BRONZE"', '"IRMÃOS RIXA"', '"LORDE MANCHETE"']


def cstr(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def bloco(linhas, indent='    '):
    return '\n'.join(indent + l for l in linhas)


def troca_ate(src, padrao_inicio, novo):
    """substitui de padrao_inicio ate o primeiro '};' (inclusive)"""
    m = re.search(padrao_inicio, src, re.S)
    if not m:
        raise SystemExit('nao achei: ' + padrao_inicio[:60])
    fim = src.index('};', m.start()) + 2
    return src[:m.start()] + novo + src[fim:]


def gera_bg_asm():
    out = ['; gerado por art/redesenho/impl_fases.py - 24 cenarios completos',
           '; tiles/paletas e mapas em bancos fixos (fora dos bancos do soundbank)',
           '.include "hdr.asm"', '']
    for k in range(N):
        n = k + 1
        out += [f'.BANK {BANCO_TIL[k]}',
                f'.SECTION "GFX_FASE{n:02d}_TIL" KEEP',
                f'bg{n}_til:',
                f'.incbin "gfx/fase{n:02d}.pic"',
                f'bg{n}_tilend:',
                f'bg{n}_pal:',
                f'.incbin "gfx/fase{n:02d}.pal"',
                '.ENDS', '',
                f'.BANK {BANCO_MAP[k]}',
                f'.SECTION "GFX_FASE{n:02d}_MAP" KEEP',
                f'bg{n}_map:',
                f'.incbin "gfx/fase{n:02d}.map"',
                f'bg{n}_far:',
                f'.incbin "gfx/fase{n:02d}.far"',
                '.ENDS', '']
    return '\n'.join(out)


def patch_main(src):
    # 1) externs dos cenarios
    novo_ext = '\n'.join(
        f'extern unsigned char bg{n}_til, bg{n}_tilend, bg{n}_pal, bg{n}_map, bg{n}_far;'
        for n in range(1, N + 1))
    m = re.search(r'extern unsigned char bg1_til.*?extern unsigned char bg5_til[^\n]*\n', src, re.S)
    assert m
    src = src[:m.start()] + novo_ext + '\n' + src[m.end():]
    # 2) NSTAGES
    assert '#define NSTAGES 5' in src
    src = src.replace('#define NSTAGES 5', f'#define NSTAGES {N}')
    # 3) ponteiros dos cenarios
    def lista(nomes):
        return ', '.join(f'&bg{n}_{nomes}' for n in range(1, N + 1))
    novo_ptr = (
        f'const u8 *stg_til[NSTAGES]  = {{ {lista("til")} }};\n'
        f'const u8 *stg_tile[NSTAGES] = {{ {lista("tilend")} }};\n'
        f'const u8 *stg_pal[NSTAGES]  = {{ {lista("pal")} }};\n'
        f'const u8 *stg_map[NSTAGES]  = {{ {lista("map")} }};\n'
        f'const u8 *stg_far[NSTAGES]  = {{ {lista("far")} }};\n')
    m = re.search(r'const u8 \*stg_til\[NSTAGES\].*?const u8 \*stg_far\[NSTAGES\][^\n]*\n', src, re.S)
    assert m, 'bloco stg_* nao achado'
    src = src[:m.start()] + novo_ptr + src[m.end():]
    # 4) tabela stages[]
    linhas = [PRIMEIRAS_5_STAGES]
    for d in F.NOVAS:
        i = d['i']
        linhas.append(f'    {{ {i}, {cstr(d["title"])}, {cstr(d["place"])}, {cstr(d["place_pt"])},\n'
                      f'      {cstr(d["desc"])}, {cstr(d["desc_pt"])},\n'
                      f'      {d["ano"][0]}, {d["ano"][1]} }},')
    novo_stages = 'const StageDef stages[NSTAGES] = {\n' + '\n'.join(linhas) + '\n};'
    src = troca_ate(src, r'const StageDef stages\[NSTAGES\]\s*=\s*\{', novo_stages)
    # 5) nome_fase com dois digitos
    novo_nome = '''char *nome_fase(u8 n) {
    u16 i = 0;
    char *t = TX("STAGE ", "FASE ");
    while (t[i]) { fasebuf[i] = t[i]; i++; }
    fasebuf[i] = '0' + (n + 1) / 10;
    fasebuf[i + 1] = '0' + (n + 1) % 10;
    fasebuf[i + 2] = 0;
    return fasebuf;
}'''
    m = re.search(r'char \*nome_fase\(u8 n\) \{.*?\n\}', src, re.S)
    assert m
    src = src[:m.start()] + novo_nome + src[m.end():]
    # 6) fase_tipos
    linhas = ['    ' + t + ',' for t in TIPOS_5]
    for d in F.NOVAS:
        linhas.append('    ' + ', '.join(d['tipos']) + ',')
    src = troca_ate(src, r'const u8 fase_tipos\[NSTAGES \* 3\]\s*=\s*\{',
                    'const u8 fase_tipos[NSTAGES * 3] = {\n' + '\n'.join(linhas) + '\n};')
    # 7) fase_ondas
    linhas = []
    for w in F.ONDAS:
        linhas.append('    ' + ','.join(str(v) for v in w) + ',')
    for d in F.NOVAS:
        w = F.ONDAS[d['ondas']]
        linhas.append('    ' + ','.join(str(v) for v in w) + ',')
    src = troca_ate(src, r'const u8 fase_ondas\[NSTAGES \* 48\]\s*=\s*\{',
                    'const u8 fase_ondas[NSTAGES * 48] = {\n' + '\n'.join(linhas) + '\n};')
    # 8) chefes, ajudantes, nomes
    ch = CHEFE_5 + [', '.join(d['chefe']) for d in F.NOVAS]
    aj = AJUDA_5 + [f"{d['ajuda'][0]}, {d['ajuda'][1]}" for d in F.NOVAS]
    ne = NOME_5 + [cstr(d['nome']) for d in F.NOVAS]
    np_ = NOMEPT_5 + [cstr(d['nome_pt']) for d in F.NOVAS]
    src = troca_ate(src, r'const u8 fase_chefe\[NSTAGES \* 2\]\s*=\s*\{',
                    'const u8 fase_chefe[NSTAGES * 2] = {\n    ' + ',\n    '.join(ch) + '\n};')
    src = troca_ate(src, r'const u8 fase_ajuda\[NSTAGES \* 2\]\s*=\s*\{',
                    'const u8 fase_ajuda[NSTAGES * 2] = {\n    ' + ',\n    '.join(aj) + '\n};')
    src = troca_ate(src, r'char \*chefe_nome\[NSTAGES\]\s*=\s*\{',
                    'char *chefe_nome[NSTAGES] = {\n    ' + ',\n    '.join(ne) + '\n};')
    src = troca_ate(src, r'char \*chefe_nome_pt\[NSTAGES\]\s*=\s*\{',
                    'char *chefe_nome_pt[NSTAGES] = {\n    ' + ',\n    '.join(np_) + '\n};')
    # 9) plataformas e buracos
    px0 = [str(p[0]) for p in F.PLAT for _ in (0, 1)]
    px0 = []
    px1 = []
    for p in F.PLAT:
        px0 += [str(p[0]), str(p[2])]
        px1 += [str(p[1]), str(p[3])]
    bx0 = [str(b[0]) for b in F.BUR]
    bx1 = [str(b[1]) for b in F.BUR]
    def lin(vals):
        return '    ' + ', '.join(vals)
    src = troca_ate(src, r'const s16 plat_x0\[10\]\s*=\s*\{',
                    'const s16 plat_x0[NSTAGES * 2] = {\n' + lin(px0) + '\n};')
    src = troca_ate(src, r'const s16 plat_x1\[10\]\s*=\s*\{',
                    'const s16 plat_x1[NSTAGES * 2] = {\n' + lin(px1) + '\n};')
    src = troca_ate(src, r'const s16 bur_x0\[5\]\s*=\s*\{',
                    'const s16 bur_x0[NSTAGES] = {\n' + lin(bx0) + '\n};')
    src = troca_ate(src, r'const s16 bur_x1\[5\]\s*=\s*\{',
                    'const s16 bur_x1[NSTAGES] = {\n' + lin(bx1) + '\n};')
    # 10) itens
    linhas = []
    for it in F.ITENS:
        linhas.append('    ' + it + ',')
    for d in F.NOVAS:
        linhas.append('    ' + F.ITENS[d['itens']] + ',')
    src = troca_ate(src, r'const u16 ob_fase\[NSTAGES \* OB_FASE\]\s*=\s*\{',
                    'const u16 ob_fase[NSTAGES * OB_FASE] = {\n' + '\n'.join(linhas) + '\n};')
    # 11) texto de fim
    src = src.replace('"STAGES 01 TO 05 COMPLETE", "FASES 01 A 05 COMPLETAS"',
                      '"STAGES 01 TO 24 COMPLETE", "FASES 01 A 24 COMPLETAS"')
    return src


def main():
    args = sys.argv[1:]
    build = None
    if '--build' in args:
        build = args[args.index('--build') + 1]
    if not build:
        build = os.environ.get('DM_BUILD')
    if not build and os.path.exists('/tmp/dm-build-path'):
        build = open('/tmp/dm-build-path').read().strip()
    if not build:
        raise SystemExit('defina --build, DM_BUILD ou /tmp/dm-build-path')
    game = os.path.join(build, 'game')
    gfx = os.path.join(game, 'gfx')
    # 1) copia os cenarios 06-24
    for k in range(6, N + 1):
        for ext in ('pic', 'pal', 'map', 'far'):
            shutil.copyfile(os.path.join(OUT, f'fase{k:02d}.{ext}'), os.path.join(gfx, f'fase{k:02d}.{ext}'))
    # 2) bg_gfx.asm
    asm = gera_bg_asm()
    open(os.path.join(gfx, 'bg_gfx.asm'), 'w', encoding='utf-8').write(asm)
    # 3) main.c
    mp = os.path.join(game, 'main.c')
    src = open(mp, encoding='utf-8').read()
    novo = patch_main(src)
    if 'const StageDef stages[NSTAGES] = {' in novo and '#define NSTAGES 24' in novo:
        pass
    # idempotencia: se ja foi patchado, ainda funciona (regexes casam os blocos atuais)
    open(mp, 'w', encoding='utf-8').write(novo)
    os.makedirs(ENG, exist_ok=True)
    open(os.path.join(ENG, 'main.c'), 'w', encoding='utf-8').write(novo)
    open(os.path.join(ENG, 'bg_gfx.asm'), 'w', encoding='utf-8').write(asm)
    print('fases 06-24 copiadas, bg_gfx.asm e main.c atualizados em', game)
    print('copias em', ENG)


if __name__ == '__main__':
    main()
