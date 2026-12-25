#!/usr/bin/env python3
"""silencios.py - acha os silencios de cada musica pelas notas e grava silencios.json.

Um trecho e silencio quando nenhuma voz audivel (volume > 2) esta soando por 1,5 s.
Formato: musica -> [[linha inicial, linha final, 1 se for o fim da musica], ...]
"""
import glob
import json
import os

import hum

DUR = {'kick': .3, 'snare': .3, 'hat': .2, 'ohat': .4, 'tom': .4, 'crash': .9}
FOLGA = .35      # segundos depois da ultima voz
MIN = 1.5

res = {}
for path in sorted(glob.glob(os.path.join(hum.ORIG, '*.it'))):
    it = hum.fonte(path)
    it.acerta_andamento()
    row_s = it.speed * min(256, 20480 // it.bpm) * 125e-6
    soa, voz, ult, n = [], {}, 0, len(it.rows)
    for r, linha in enumerate(it.rows):
        for c, (nota, ins, vol, _) in linha.items():
            if nota is None:
                continue
            voz.pop(c, None)
            if nota < 120 and (vol or 64) > 2:
                nome = it.names[ins - 1]
                voz[c] = r + DUR[nome] / row_s if nome in DUR else 1e9
                ult = r
        voz = {c: f for c, f in voz.items() if f > r}
        soa.append(bool(voz))
    fim = min(n - 1, ult + round(3 / row_s))          # mesma conta do gerar.py
    pare = min(n, fim + round(2 / row_s))             # segue ate o volume da ROM sumir
    out, r = [], 0
    while r < fim:
        if soa[r]:
            r += 1
            continue
        a = r
        while r < fim and not soa[r]:
            r += 1
        ini = a + (round(FOLGA / row_s) if a else 0)
        ate, final = (pare, 1) if r >= fim else (r, 0)
        if (ate - ini) * row_s >= MIN:
            out.append([ini, ate, final])
    res[os.path.basename(path)[:2]] = out
with open(os.path.join(hum.AQUI, 'silencios.json'), 'w') as f:
    f.write('{\n' + ',\n'.join(f' "{k}": {json.dumps(v)}' for k, v in res.items()) + '\n}\n')
