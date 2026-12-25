#!/usr/bin/env python3
"""gera_sfx.py - monta o banco de efeitos do jogo (golpes, gritos, itens, menus...) para o SNES.

Uso: python3 tools/gera_sfx.py        (na raiz do projeto; precisa de numpy e scipy)
Le   sfx/wav/oki_NN.wav (tools/oki_wav.py) e sfx/vozes/golpe_NOME.wav (tools/voz_golpe.py)
Gera game/audio/sfx0.bin (banco no formato do snesmod, em BRR) e game/audio/sfx.h (tabelas)

Os efeitos sao carregados depois da musica, no que sobra da memoria de som. Como cada
musica ocupa um tamanho, ha cinco conjuntos (NIVEIS), do completo ao minimo; cada musica
usa o maior que couber com duas vozes (nunca ha mais de dois integrantes na mesma fase).
Para trocar um som, mude o numero em SONS.
"""
import os
import wave

import numpy as np
from scipy.signal import resample_poly

BANDA = ('dave', 'martin', 'fletch', 'alan', 'vince')           # ordem do enum em main.c
TIPOS = ('menu', 'ar', 'pula', 'soco1', 'soco2', 'inimigo', 'queda', 'pega', 'autog',
         'forte', 'especial')                                   # prioridade crescente
#          fonte (numero do oki ou nome em SINTESE), taxa
#          (multiplo de 4000 Hz: o driver so toca nesses passos)
SONS = {'soco1': (1, 8000), 'soco2': (2, 8000), 'inimigo': (18, 8000),
        'queda': (14, 4000), 'forte': (7, 8000), 'menu': ('menu', 8000), 'ar': ('ar', 8000),
        'pula': ('pula', 8000), 'pega': ('pega', 8000), 'autog': ('autog', 8000),
        'especial': ('especial', 8000), 'palma': ('palma', 8000), 'nota': ('nota', 4000)}
VOLUME = {'soco1': 13, 'soco2': 9, 'inimigo': 12, 'queda': 12, 'forte': 15,     # 0 a 15
          'menu': 7, 'ar': 6, 'pula': 7, 'pega': 10, 'autog': 11, 'especial': 13}
VOLUME_VOZ = 14
# fora dos conjuntos: carregados so na homenagem do final (game/final.h)
SOLTOS = {'palma': .09, 'nota': .85}
# por conjunto: duracao maxima de cada som e da voz, em segundos; som ausente usa outro da
# lista, no tom dado (1 = 4 kHz): mais agudo e curto ou mais grave e longo que o original
NIVEIS = (
    ({'soco1': .21, 'soco2': .22, 'inimigo': .18, 'queda': .34, 'forte': .34, 'menu': .05,
      'ar': .13, 'pula': .16, 'pega': .26, 'autog': .36, 'especial': .40}, .72, {}),
    ({'soco1': .21, 'soco2': .22, 'inimigo': .18, 'queda': .34, 'forte': .34, 'menu': .05,
      'ar': .13, 'pega': .26, 'especial': .38}, .72, {'pula': ('ar', 3), 'autog': ('pega', 3)}),
    ({'soco1': .21, 'soco2': .22, 'inimigo': .18, 'queda': .34, 'forte': .34, 'menu': .05,
      'ar': .10, 'pega': .18}, .60, {'pula': ('ar', 3), 'autog': ('pega', 3), 'especial': ('ar', 1)}),
    ({'soco1': .13, 'soco2': .14, 'queda': .26, 'forte': .18, 'menu': .03, 'ar': .07,
      'pega': .12}, .40, {'inimigo': ('soco2', 2), 'pula': ('ar', 3), 'autog': ('pega', 3),
                          'especial': ('ar', 1)}),
    ({'soco1': .088, 'menu': .06}, .20,
     {'soco2': ('soco1', 2), 'inimigo': ('soco1', 2), 'forte': ('soco1', 2), 'ar': ('soco1', 4),
      'pula': ('soco1', 5), 'pega': ('menu', 3), 'autog': ('menu', 4), 'especial': ('soco1', 1)}),
)
TOPO = 0xFE00          # o driver limpa a pagina FE00 e usa o fim da memoria


def le(arq):
    with wave.open(arq) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768, w.getframerate()


def sintetiza(nome, sr=32000):
    """sons proprios do jogo, no jeito de sintetizador"""
    def varre(f0, f1, n):                             # fase de uma nota que muda de altura
        return np.cumsum(f0 * (f1 / f0) ** np.linspace(0, 1, n)) * 2 * np.pi / sr

    def vento(f0, f1, n, larg=.35):                   # ruido em volta de uma altura que muda
        r = np.random.RandomState(7).randn(2, n)
        k = np.hanning(int(sr / (larg * (f0 + f1) / 2)) | 1)
        a, b = (np.convolve(v, k / k.sum(), 'same') for v in r)
        f = varre(f0, f1, n)
        x = a * np.cos(f) + b * np.sin(f)
        return x / np.abs(x).max()

    def notas(alturas, passo, dur):                   # notas em sequencia; a ultima fica
        x = np.zeros(int(dur * sr))
        for i, f in enumerate(alturas):
            o = int(i * passo * sr)
            t = np.arange(len(x) - o) / sr
            v = sum(np.sin(2 * np.pi * f * h * t) * g for h, g in ((1, 1), (2, .35), (3, .18)))
            if i + 1 < len(alturas):
                v = v * np.clip((passo - t) / .008, 0, 1)
            x[o:] += v * np.exp(-t * (9 if i + 1 == len(alturas) else 5))
        return x

    if nome == 'menu':
        t = np.arange(int(.06 * sr)) / sr
        return np.sin(2 * np.pi * 1175 * t) * np.exp(-t * 45), sr
    if nome == 'ar':
        n = int(.13 * sr)
        return vento(2300, 900, n) * np.hanning(n) ** .7, sr
    if nome == 'pula':
        n = int(.16 * sr)
        e = np.linspace(1, 0, n) ** .8
        return (vento(700, 2400, n) * .6 + np.sin(varre(210, 620, n)) * .7) * e, sr
    if nome == 'pega':
        return notas((659.3, 987.8), .065, .30), sr
    if nome == 'autog':
        return notas((587.3, 740, 880, 1174.7), .06, .40), sr
    if nome == 'palma':                               # duas maos: dois estalos quase juntos
        n = int(.1 * sr); t = np.arange(n) / sr
        r = np.random.RandomState(3).randn(n)
        e = np.exp(-t * 60) + .7 * np.where(t > .011, np.exp(-(t - .011) * 55), 0)
        return np.convolve(r, (.3, .5, .3), 'same') * e, sr
    if nome == 'nota':                                # o teclado do Fletch: um acorde que se apaga
        t = np.arange(int(.9 * sr)) / sr
        x = sum(np.sin(2 * np.pi * f * k * t) * a for f, a in ((220, 1), (329.6, .7), (440, .5), (554.4, .35)) for k in (1, 1.004))
        return x * np.minimum(t / .03, 1) * np.exp(-t * 2.2), sr
    n = int(.42 * sr)                                 # especial: onda que sobe girando
    f = varre(95, 520, n)
    serra = sum(np.sin(f * h) / h for h in range(1, 7))
    gira = .62 + .38 * np.cos(np.arange(n) / sr * 2 * np.pi * 15)
    return (serra * .6 + vento(500, 2600, n) * .7) * gira * np.linspace(1, .5, n), sr


def prepara(fonte, taxa, dur, saida):
    x, sr = sintetiza(fonte) if fonte in SONS else le(fonte)
    x = x - np.median(x)
    env = np.convolve(np.abs(x), np.ones(sr // 200) / (sr // 200), 'same')
    x = x[max(0, int(np.argmax(env > .2 * env.max())) - sr // 250):]      # tira o silencio inicial
    x = resample_poly(np.pad(x, sr // 20), taxa, sr)[taxa // 20:]
    n = min(len(x), int(dur * taxa)) // 16 * 16
    x = x[:n].copy()
    x = np.convolve(x, (-.45, 1.9, -.45), 'same')     # o chip corta uns 10 dB dos agudos: compensa
    f = int(n * saida)
    x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    x[:8] *= np.linspace(0, 1, 8)
    x /= np.abs(x).max()
    x = np.tanh(1.6 * x) / np.tanh(1.6)                                   # mais corpo
    return x / np.abs(x).max() * .88


def preve(f, a, b):
    if f == 0:
        return 0
    if f == 1:
        return a + (-a >> 4)
    if f == 2:
        return 2 * a + (-3 * a >> 5) - b + (b >> 4)
    return 2 * a + (-13 * a >> 6) - b + (3 * b >> 4)


def brr(x):
    """codifica em BRR, sem repeticao; devolve os bytes e a relacao sinal/ruido em dB"""
    alvo = [int(v) for v in np.round(x * 16383)]
    sai, a0, b0, ruido = bytearray(), 0, 0, 0
    for i in range(0, len(alvo), 16):
        bl, melhor = alvo[i:i + 16], None
        for f in range(4 if i else 1):
            for s in range(1, 13):
                a, b, erro, nib = a0, b0, 0, []
                for v in bl:
                    p = preve(f, a, b)
                    n = max(-8, min(7, round((v - p) / (1 << s >> 1))))
                    r = p + (n << s >> 1)
                    if not -16384 <= r <= 16383:
                        erro = 1 << 60
                        break
                    erro += (r - v) ** 2
                    if melhor and erro >= melhor[0]:
                        break
                    nib.append(n & 15)
                    a, b = r, a
                if len(nib) == 16 and (melhor is None or erro < melhor[0]):
                    melhor = (erro, s << 4 | f << 2, nib, a, b)
        erro, cab, nib, a0, b0 = melhor
        ruido += erro
        sai.append(cab | (i + 16 >= len(alvo)))                            # 1 = fim, sem laco
        sai += bytes(nib[k] << 4 | nib[k + 1] for k in range(0, 16, 2))
    return bytes(sai), 10 * np.log10(sum(v * v for v in alvo) / max(1, ruido))


def livre():
    """memoria de som livre em cada musica (soundbank do snesmod)"""
    r = b''.join(open(f'game/audio/sb{i:02d}.bin', 'rb').read() for i in range(12))
    u = lambda o: r[o] | r[o + 1] << 8
    end = lambda t, i: r[t + 3 * i + 2] * 0x8000 + u(t + 3 * i) - 0x8000
    par = lambda n: n + 1 & ~1
    sai = []
    for i in range(u(2)):
        o = end(4, i)
        fontes = [u(o + 4 + 2 * k) for k in range(u(o + 2))]
        sai.append(TOPO - (0x1A00 + 2 * u(o) + sum(par(u(end(0x184, k))) for k in fontes)))
    return sai


def main():
    fontes, feito, tam, mapa, tom, dur, base, qtd, lista_f, voz, dvoz = ([] if i != 1 else {} for i in range(11))
    par = lambda n: n + 1 & ~1

    def fonte(nome, arq, taxa, d, saida):             # o mesmo som em dois conjuntos entra uma vez
        if (nome, d) not in feito:
            dados, sr = brr(prepara(arq, taxa, d, saida))
            feito[nome, d] = len(fontes)
            fontes.append(dados)
            print(f'{nome:9s} {len(dados) // 9 * 16 / taxa:.2f}s {len(dados):5d} bytes  sinal/ruido {sr:.0f} dB')
        return feito[nome, d]

    for nv, (sons, dv, troca) in enumerate(NIVEIS):
        nomes = list(sons)
        base.append(len(lista_f))
        for s in nomes:
            f, taxa = SONS[s]
            lista_f.append(fonte(s, f if f in SONS else f'sfx/wav/oki_{f:02d}.wav', taxa, sons[s], .35))
        for t in TIPOS:
            s, k = (t, SONS[t][1] // 4000) if t in sons else troca.get(t, (None, 0))
            mapa.append(nomes.index(s) if s else 255)
            tom.append(k)
            dur.append(int(sons[s] * 60 * SONS[s][1] / 4000 / k) + 1 if s else 0)
        qtd.append(len(nomes))
        voz.append(len(lista_f))
        dvoz.append(int(dv * 60) + 1)
        for b in BANDA:
            lista_f.append(fonte('voz ' + b, f'sfx/vozes/golpe_{b}.wav', 8000, dv, .4))
        tam.append(sum(par(len(fontes[i])) for i in lista_f[base[-1]:voz[-1]])
                   + 2 * max(par(len(fontes[i])) for i in lista_f[voz[-1]:]))
    soltos = {s: fonte(s, SONS[s][0], SONS[s][1], d, .5) for s, d in SOLTOS.items()}
    nivel = []
    for m, l in enumerate(livre()):
        n = next((k for k, t in enumerate(tam) if t <= l), None)
        assert n is not None, f'musica {m + 1}: so {l} bytes livres, o menor conjunto usa {tam[-1]}'
        nivel.append(n)
        print(f'musica {m + 1:2d}: livre {l:5d}, conjunto {n} usa {tam[n]}')
    # banco: contagens, tabela de musicas vazia (0x180) e tabela de fontes (3 bytes cada)
    banco = bytearray(0x184 + 3 * len(fontes))
    banco[0] = len(fontes)
    for i, d in enumerate(fontes):
        if len(banco) & 1:
            banco.append(0)
        o = len(banco)
        banco[0x184 + 3 * i:0x187 + 3 * i] = bytes((o & 255, (o >> 8 & 127) | 128, o >> 15))
        banco += len(d).to_bytes(2, 'little') + b'\0\0' + d
    assert len(banco) <= 0x10000
    for k in (0, 1):
        with open(f'game/audio/sfx{k}.bin', 'wb') as f:
            f.write(bytes(banco[k << 15:(k + 1) << 15]).ljust(2, b'\0'))
    lista = lambda n, t, v: f'const {t} {n}[{len(v)}] = {{ {", ".join(map(str, v))} }};\n'
    with open('game/audio/sfx.h', 'w') as f:
        f.write('/* gerado por tools/gera_sfx.py: nao editar */\n#ifndef SFX_H\n#define SFX_H\n\n')
        for i, t in enumerate(TIPOS):
            f.write(f'#define SX_{t.upper():8s} {i}\n')
        f.write(f'#define SX_TIPOS    {len(TIPOS)}\n#define SX_NADA     255\n')
        for s, i in soltos.items():
            f.write(f'#define SX_{s.upper():8s} {i}      /* numero da fonte: spcLoadEffect */\n')
        f.write(f'#define SX_VOZ_VOL  {VOLUME_VOZ << 4 | 8}\n\n')
        f.write('/* conjunto usado por cada musica */\n' + lista('sx_nivel', 'u8', nivel))
        f.write('/* fontes de cada conjunto, na ordem de carregar; as cinco vozes no fim */\n')
        f.write(lista('sx_fonte', 'u8', lista_f))
        f.write('/* por conjunto: comeco em sx_fonte, quantos golpes, primeira voz e duracao dela (quadros) */\n')
        f.write(lista('sx_base', 'u8', base) + lista('sx_qtd', 'u8', qtd) + lista('sx_voz', 'u8', voz) + lista('sx_vdur', 'u8', dvoz))
        f.write('/* por conjunto e tipo: posicao carregada, tom (1 = 4 kHz) e duracao (quadros) */\n')
        f.write(lista('sx_mapa', 'u8', mapa) + lista('sx_tom', 'u8', tom) + lista('sx_dur', 'u8', dur))
        f.write('/* por tipo: volume (4 bits altos) e centro */\n' + lista('sx_vol', 'u8', [VOLUME[t] << 4 | 8 for t in TIPOS]))
        f.write('\n#endif\n')
    print(f'banco: {len(banco)} bytes, {len(fontes)} sons')


if __name__ == '__main__':
    main()
