# Redesenho SNES — heróis, inimigos/chefes e cenários

Pasta isolada de trabalho: nada aqui altera `build_fiel/` do repositório.

> **O código do jogo é `game/main.c`** (desde 24/12/2026). Edite e compile lá.
> `engine/main.c` e `engine/bg_gfx.asm` são só a foto do dia da migração, e os
> `impl_*.py` são histórico: já estão aplicados. Não rode de novo: eles
> regravam `main.c`.

> **Os cenários das 24 fases saem de `fases_ff.py`** (desde 25/12/2026).
> `stages.py` e `esc_vertical.py` são os geradores antigos: não os rode por cima.

## Cenários (peças do Final Fight recoloridas)

```
python3 art/redesenho/fases_ff.py 7 13     # fases 07 e 13 -> grava em game/gfx (sem número: todas)
make -C game
```

- `fases_ff.py` — ferramentas: recorta peças de `sfx/ffight_gfx/fases` (extraídas por
  `tools/ffight_gfx.py`; não vão para o GitHub), reduz a 3/4, recolore (`hsv`, `tinge`),
  desenha letreiros, solo, palcos com escada e buraco nas coordenadas de `fases24.py`.
- `fases_ff_dados.py` — a receita de cada fase: peças, cores, fundo e nomes.
  `s.nome(peça, coluna, linha, 'NOME', 'COMPLEMENTO')` põe um letreiro; a linha mínima
  é 64, para não ficar atrás do contador PUBLIC. As cores da placa saem da parede em
  volta (`neon=` só mistura um pouco de outra cor) e a letra é a do placar (Fira Sans
  Condensed Bold). `PANOS` + `pn(n)` = abertura da fase, recortada das panorâmicas
  próprias de `fontes/` (peça `'a'`; `volta=1` repete no meio da fase); `faixa()` escreve
  num letreiro que já existe no desenho.
- As plataformas são pintadas com as cores do solo da própria fase (`fecha`).
- `snes_bg.py` — conversor: 7 paletas de 15 cores e até 832 tiles, juntando os
  tiles mais parecidos quando sobram; os que têm letra são os últimos a serem trocados.
- O BG1 tem céu e janelas transparentes; o BG2 (512 px) rola atrás a 1/4 da velocidade.

Arte gerada por IA (Nano Banana via OpenRouter, `google/gemini-3.1-flash-image`)
a partir de `fontes/`, convertida para o formato do motor (PVSnesLib).

## Conteúdo

- `gerar.py` — chama o OpenRouter para gerar uma imagem nova:
  `python3 gerar.py saida.jpg prompt.txt [--aspecto 4:1] [--tamanho 2K] [refs...]`
  (precisa de `OPENROUTER_API_KEY` no ambiente).
- `montar.py` — heróis: recorta as folhas, limpa fundo, quantiza na paleta
  compartilhada de 16 cores (`BASE_JOG`) e grava `out/luta_*.bin` +
  `out/luta_jog_pal.bin` (16 quadros 32×64 por herói; Dave com folhas próprias
  `dave-soco.jpg` / `dave-show.jpg`). `python3 montar.py --gravar`.
  Martin e Alan saem de `folha_4x4`, que recorta a figura inteira em vez da grade
  (poses que passavam da linha perdiam os pés).
- Escala: cada personagem tem uma só, tirada da pose em pé (57 pontos). O caído, o
  agachado e as poses encolhidas no ar saem menores que o quadro, na proporção certa
  (`montar.alto_na_escala`), em vez de ampliados até enchê-lo.
- `inimigos.py` — inimigos e chefes (14 tipos + a Mão de Bronze):
  - prompts em `fontes/inim_<nome>.txt`; folhas 4×4 (2K, verde chroma) em
    `fontes/inim_<nome>.png`; a mão em `fontes/inim_mao.png` (2 quadros 64×64).
  - `python3 inimigos.py --prompts` grava os prompts; `--gerar [nomes]` chama o
    OpenRouter; `--montar` processa e gera `out/previa_inimigos.png` e
    `out/previa_mao.png`; `--gravar` grava `out/luta_*.bin`, `out/pal_*.bin`,
    `out/mao_til.bin` e copia para a cópia de build (`DM_BUILD` ou
    `/tmp/dm-build-path`).
  - paletas compartilhadas como no motor: `luta_ini_pal` (fan, security,
    paparazzo); `pal_gangue`/`pal_gangue2` (gangue e rixa; troca o acento
    vermelho↔azul); `pal_mestre`/`pal_mestre2` (os dois Pintores; troca
    vermelho↔azul de boina/botas/pintas). Demais tipos têm paleta própria de
    15 cores derivada da folha (+ acentos forçados quando necessário).
  - a Mão de Bronze (`mao_til.bin`, 4096 B) são 2 quadros 64×64 (punho no ar /
    mão aberta no chão) na `pal_mao.bin`.
- `cenas_novas.py` — prompts (4:1, 2K = 4128×1024) dos cenários das fases
  06 a 24 conforme o roteiro (11.2); `python3 cenas_novas.py --gerar [fases]`
  grava `fontes/faseXX-pan.jpg` e `.txt`.
- `fases24.py` — dados das 24 fases compartilhados entre `stages.py` e o motor:
  `PLAT`/`BUR` (mesmas coordenadas de `plat_x0/x1` e `bur_x0/x1` do `main.c`),
  modelos de ondas/itens e, para as fases 06–24, título, lugar, frase, ano,
  inimigos comuns, chefe(s), ajudantes e nomes do chefe (EN/PT).
- `impl_fases.py` — implementa as fases 06–24 na cópia de build:
  copia `out/fase06..24.{pic,pal,map,far}`, gera `gfx/bg_gfx.asm` com os 24
  cenários (bancos fixos: tiles/paletas 32–36 e 56–74; mapas/far 96–100 e
  104–122) e patcheia `game/main.c` (`NSTAGES 24`, externs/ponteiros dos 24
  cenários, `stages[24]`, `nome_fase()` com dois dígitos, `fase_tipos`,
  `fase_ondas`, `fase_chefe`, `fase_ajuda`, `chefe_nome(_pt)`, `plat_x0/x1`,
  `bur_x0/x1`, `ob_fase[24*10]` e o texto final "STAGES 01 TO 24 COMPLETE").
  Guarda cópias em `engine/main.c` e `engine/bg_gfx.asm`.
  As 24 fases usam o elenco de `elenco[24]` e as músicas `tracks[24]`; os
  chefes reaproveitam os sprites existentes com os nomes do roteiro.
- `impl_mecanicas.py` — aplica (depois de `impl_fases.py`) as mecânicas
  especiais no `main.c` da build:
  - `fase_tipo[24]`: PD (2 palcos + buraco), PL (palcos sem buraco: 05, 07, 18,
    23), BU/RUSH (plano único, sem palcos nem buraco: 14, 16, 22), AUTO
    (rolagem automática: 11, 19, 21), RUSH (chefe direto: 16), FIM (final: 24);
  - fase 06: o telão troca o rosto projetado a cada 20 s e dobra a Devoção de
    quem é o integrante projetado;
  - fase 08: Balada do Martin (raio dobrado, enche a Devoção do parceiro);
  - fase 09: megafones amplificam provocações;
  - fase 15: Dave fica vermelho conforme apanha e, todo vermelho, entra em
    fúria por 10 s (força dobrada, defesa pela metade);
  - despedida do Alan ao fim da fase 16 (entrega o sampler e sai);
  - fase 19: asas do Martin planam (queda lenta);
  - fase 22: Rebolado do Dave encanta o dobro de fãs;
  - fase 23: baixa gravidade (pulos longos e lentos);
  - fase 24: sequência final de 4 telas após Grabb Legacy (o Tempo, memória de
    Fletch, créditos) antes de voltar ao título.
- `impl_mecanicas2.py` — segunda leva (depois de `impl_mecanicas.py`):
  - fase 13 (ESC): fase curta — 2 ondas e vai direto ao chefe "Avalanche de
    Ruído";
  - fase 14 (Halo): placas H, A, L e O flutuando pelo cenário (500 de Público
    cada, +3000 pelas quatro);
  - fase 17 (It's No Good): "o Abismo" — corredor escuro (brilho 4) sem ondas
    entre x=1120 e x=1760, o corredor volta a iluminar ao sair;
  - fase 18 (Home): 3 arandelas (x 520, 1500, 2080) acendem com a Balada
    (provocar perto delas, +1000 de Público cada); cada arandela apagada deixa
    um reflexo do Inquilino Pálido no chefe;
  - fase 19 (Dream On): bônus "Afinação" — minijogo de ritmo de 8 tempos
    (~127 BPM), cada acerto vale 400 de Público (+2000 se 8/8);
  - fase 20 (Precious): escolta da caixinha de música — inimigos que encostam
    nela tiram resistência; se sobreviver até o fim, +3000 de Público;
  - fase 22 (Soothe My Soul): duelo de dança contra o Crítico — minijogo de
    ritmo (~93 BPM); precisa acertar 4 de 8 para vencer (senão, START tenta
    de novo).
- `impl_mecanicas3.py` — terceira leva:
  - fase 06: bônus "Desmanche" — carro velho em x=760; 6 golpes em 30 s dão
    +2000 de Público e derrubam a placa (rosa);
  - fase 09: provocação faz a tela tremer (shake no scroll do BG);
  - fase 13 (ESC): base da escada de ondas (a rolagem vertical real vem
    depois, em `impl_esc.py`);
  - fase 14: lençóis no varal (x 700, 1600, 2300; arrancar cega inimigos por
    perto, +300), bloco de encapuzados (saem juntos do mesmo lado; derrubar um
    deixa os outros tontos) e bônus por encantar 4+ fãs (+3000);
  - fase 16 (RUSH): Martin obrigatório, Dave sem voz (sem provocação) e sem
    golpe de arma;
  - fase 18: o Inquilino Pálido (careca de branco) ronda a fase toda, não conta
    como inimigo da onda, tem 250 de vida e foge das arandelas acesas;
  - fase 23: bots de comentários (gráfico) se duplicam ao cair (50%, se houver
    vaga);
  - fase 24: a partida jogável contra o Tempo — 8 compassos de ritmo antes das
    telas do final (não há derrota: "O sol nasce! O Tempo vai embora.").
- `extras.py` — sprites próprios das mecânicas, desenhados na paleta
  `extra_pal` (15 cores + transparente): carro velho 32×16 (8 tiles), lençol
  pendurado 16×32 (8 tiles) e caixinha de música 16×16 (4 tiles). Gera
  `out/extra2_til.bin` (20 tiles = 640 B) e `out/previa_extras.png`.
- `esc_vertical.py` — cenário VERTICAL próprio da fase 13 (Enjoy the Silence):
  `fontes/fase13-vertical.jpg` (1:4, 2K) → 256×1024 (32×128 tiles), mesmo
  orçamento (≤832 tiles, 7 subpaletas + paleta 1 vazia; 814 tiles, 0 sem
  paleta / 0 cores trocadas), mapa em linhas (128×32, 8 KB) e BG2 zerado.
  Gera `out/fase13.{pic,pal,map,far}` e `out/previa_fase13.png`. (Não rode
  `stages.py 13` depois: ele regeraria a fase 13 no formato horizontal antigo.)
- `impl_extra.py`, `impl_ia.py`, `impl_esc.py` — quarta leva (depois de
  `impl_mecanicas3.py`; resolvem as três limitações anteriores):
  - `impl_extra.py`: instala `extra2_til.bin` em `gfx/lutadores_gfx.asm` e
    copia para a VRAM 0x1A60 (tiles 422–441, dentro do alcance de 512 tiles da
    OAM; recarregado no `game_init`), usando `PAL_EXTRA`. O carro do Desmanche
    (fase 06), os lençóis do Halo (fase 14) e a caixinha (fase 20) passam a
    usar esses sprites próprios em vez de tiles reaproveitados.
  - `impl_ia.py`: drones de propaganda (fase 23, `T_EXECUTIVO`) flutuam em z
    440–524, perseguem o alvo, param a ~30 px e projetam telões (FS_TIRO →
    flash); ao levar queda pousam, levantam e voltam a flutuar. Mascarados-
    pássaro (fase 15, `T_PAPARAZZO`) pairam em revoada (z 360–458), usam o
    quadro de voo e dão rasantes quando o alvo chega perto.
  - `impl_esc.py`: fase 13 com rolagem VERTICAL real — BG1 em mapa
    SC_32x64 (256×512 px) com anel de 64 linhas e streaming de 1 linha por
    quadro por DMA logo no início do vblank; câmera `camy` (0..800, sobe até
    4 px/quadro quando o jogador segura CIMA), inimigos, tiros, itens,
    faíscas e corações desenhados com `-camy`, física/limites relativos a
    `camy`, ondas disparadas pela altura (`esc_gat`: 650, 420) e chefe no cume
    (camy ≤ 8).
- `corrige_pulo.py` + `impl_pulo.py` — correções de pulo, plataforma e título:
  - `corrige_pulo.py` refaz as folhas dos heróis a partir dos originais
    (`fontes/*-orig.*`) e das poses novas (`fontes/fix_*.png`): Dave frames 9
    (voadora) e 10 (descida), Martin e Alan frame 10 (descida), agora completos
    (pés/mãos não cortados); depois rode `montar.py --gravar` e copie
    `out/luta_*.bin` para `gfx/` da build.
  - `impl_plataforma.py` (leva 6): o piso elevado só vale na faixa de trás
    (`y <= Y_PLATO = 183`); na frente (y 184..190) o personagem anda na rua em
    frente à parede da plataforma, sem ficar elevado/flutuando. Sair do palco
    pela frente (andando para baixo) inicia uma queda real com `FR_DESCIDA`
    desde a altura do palco até o chão (sem knockdown); subir contra a parede
    da plataforma estando na rua é bloqueado. Pular para/de plataformas e
    escadas continua funcionando (física usa `chao_em_xy`).
  - `impl_pulo.py`: na tela título (e final) o subtítulo vira
    **THE TRIBUTE GAME**; ao descer de um pulo (`FS_JUMP` com `vz < 0`) o
    lutador usa o quadro `FR_DESCIDA` ("quadro de queda do pulo"); a física
    do pulo acompanha `chao_em(x)` mantendo a altura do mundo (`z + chao_f`),
    então pular para/de plataformas/escadas cai de verdade até o chão (sem
    teleportar ao pousar nem cair deitado/“voando”).
- `stages.py` — cenários das 24 fases:
  1. compõe o panorama 3072×224 a partir das fontes em `fontes/`;
  2. corta cada trecho na linha natural do chão e reescala para 144 px
     (fases 01–05: `trechos()`; fases 06–24: `FS_NOVAS` = 0,74);
  3. quantiza a imagem em 7 grupos de ≤15 cores (subpaletas) e garante que
     cada tile 8×8 use um único grupo;
  4. VQ de tiles (k-means, ~810 centros) até caber em 832 tiles únicos,
     descontando os tiles do chão procedural e do BG2;
  5. desenha o chão limpo e alinhado à grade (y 144..223; estilos `calcada`,
     `madeira`, `xadrez`, `terra`, `lajota`, `grama`, `pista`, `carpete` em
     `CHAO_NOVAS`, cores por fase) e um BG2 512×224;
  5b. nas fases 01–05 desenha o **plano duplo** (`_plataformas`): os 2 palcos
     elevados, as escadas de 4 degraus nas pontas e o buraco, nas mesmas
     coordenadas de `main.c` (`plat_x0/x1`, `bur_x0/x1`, `ESCADA=32`),
     alinhados à grade de 8 px como o antigo `plano_duplo` de `cenarios.py`.
     As plataformas usam uma subpaleta própria de 7 cores (`PLAT_PAL`, vira a
     7ª paleta; o cenário usa 6 grupos) e são aplicadas por cima do cenário +
     chão (y 104..176), então os personagens têm onde pisar ao subir. O tipo de
     cada fase (`fases24.TIPO`) decide a arte: PL = palcos sem buraco; BU/RUSH =
     plano único sem palcos; PD/AUTO/FIM = palcos + buraco;
  6. chama `build_fiel/art/cenario_base.py::converte` (lido, não modificado)
     e grava `out/faseXX.{pic,pal,map,far}` + prévias.
  `python3 stages.py [fases...] [--gravar]` (o `--gravar` copia para a build
  apenas as fases 01–05; as outras, copie de `out/` à mão).
- `fontes/` — folhas geradas/aprovadas (heróis, inimigos, cenários) e prompts.
- `out/` — binários prontos para o motor, prévias e ROM de teste:
  - `luta_{dave,martin,fletch,alan,vince}.bin` (16 KB), `luta_aceno.bin` (2 KB),
    `luta_jog_pal.bin` (32 B);
  - inimigos: `luta_{fan,security,paparazzo,pirata,pintor,reporter,executivo,gangue,marinheiro,grafico,grabb,mestre,rixa,manchete}.bin`,
    `pal_*.bin`, `luta_ini_pal.bin`, `mao_til.bin`;
  - cenários: `fase{01..24}.{pic,pal,map,far}` (todos no motor);
  - prévias: `previa_herois.png`, `previa_inimigos.png`, `previa_mao.png`,
    `previa_cenarios.png` (01–05), `previa_cenarios_06-14.png`,
    `previa_cenarios_15-24.png`, `previa_faseXX.png` (+ `_bg2`);
  - capturas reais do emulador: `ingame_faseXX.png`, `ingame_inimigos_faseXX.png`,
    `ingame_chefe_faseXX_*.png`, `ingame_dave_*.png`, `ingame_formacao.png`;
  - `dmgame_teste.sfc` — ROM de teste (4 MB) com as 24 fases, heróis,
    inimigos/chefes, cenários novos (incluindo o vertical da fase 13) e todas
    as mecânicas. Saídas novas de captura: `ingame_desmanche_carro.png`,
    `ingame_lencos_fase14.png`, `ingame_fase15_passaros.png`,
    `ingame_fase23_drones.png`, `ingame_precious_caixinha.png`,
    `ingame_esc_fase13*.png` e `previa_extras.png`.

## Orçamento de tiles

Cada fase reserva no máximo 832 tiles únicos para BG1+BG2 (depois vêm os tiles
do texto do placar). Todas as 24 fases passam com 774–823 tiles (01–05 com as
plataformas: 802–814), 0 blocos sem paleta e 0 cores trocadas; a paleta 1
permanece vazia (cores do HUD/BG3).

## Compilar a ROM

```
cd game && make          # SDK em ~/pvsneslib-sdk-4.6; outro lugar: make PVSNESLIB_HOME=...
```

Para mudar a arte, rode o gerador a partir da raiz do projeto e compile de novo:

```
export DM_BUILD="$PWD"                                   # raiz do projeto (contém game/)
python3 art/redesenho/inimigos.py --gravar               # inimigos/chefes -> game/gfx
python3 art/redesenho/stages.py 7                        # cenário da fase 07 -> só em out/
cp art/redesenho/out/fase07.{pic,pal,map,far} game/gfx/
python3 art/redesenho/montar.py --gravar                 # heróis -> só em out/
cp art/redesenho/out/luta_{dave,martin,fletch,alan,vince,aceno,jog_pal}.bin game/gfx/
```

A fase 13 é exceção: usa `esc_vertical.py`, não `stages.py`; copie do mesmo jeito.

`game/audio/soundbank.*` é fonte (extraído da ROM do soundtest) e não pode ser regerado; os
`sbNN.bin` saem dele por `tools/harmonia.py`. Por isso o `make clean` não os apaga.
Abertura e músicas: `docs/abertura_e_musicas.md`.

### Histórico: ordem em que os patches foram aplicados

`impl_fases` → `impl_mecanicas` → `impl_mecanicas2` → `impl_mecanicas3` →
`impl_extra` → `impl_ia` → `impl_esc` → `corrige_pulo` → `impl_pulo` →
`impl_plataforma`.

Validação no Mesen (scripts Lua, entrada pelo título, código secreto
←←→→←→←→BA para liberar a escolha de fase, que vai da fase 01 à 24): as 24
fases carregam (as 19 novas com `bgloaded=2` e `stage` correto), as 01–05
rolam até o fim (camx 2625) e completam, o HUD fica legível; os sprites novos
de heróis, inimigos comuns e chefes aparecem em jogo com as paletas certas;
o chefe da fase 06 ("THE PROJECTIONIST") entra com barra de vida e ajudantes;
as mecânicas especiais foram testadas em jogo: rolagem automática (fase 11),
chefe direto (fase 16, "THE TOUR ITSELF"), tinta vermelha do Dave (fase 15),
despedida do Alan e formação da fase 17, as 4 telas finais da fase 24, a fase
13 curta (2 ondas + chefe), as placas H-A-L-O (fase 14), o corredor escuro
(fase 17), as 3 arandelas da fase 18, o bônus Afinação (fase 19) e o duelo de
dança com tentativa extra (fase 22). Na quarta leva foram verificados em jogo:
a fase 13 vertical (camy de 800 até 8, ondas a 650 e 420, chefe no cume e tela
"STAGE 13 Enjoy the Silence Complete!"), o carro novo do Desmanche, o lençol
novo do Halo, a caixinha de música, o drone da fase 23 (flutua, atira/telão,
cai e levanta) e o mascarado-pássaro da fase 15 (paparazzo pairando em
revoada); a fase 01 foi revalidada como regressão (inimigos e luta normais).


## Ajustes de pulo / plataforma / título (leva 5)

- Tela título: "DEPECHE MODE / THE TRIBUTE GAME" (título interno da ROM:
  `DEPECHE MODE TRIBUTE`).
- Pulo: subindo usa `FR_PULO`; descendo (`vz < 0`) passa a usar `FR_DESCIDA`
  (quadro de queda do pulo). O ataque aéreo continua com `FR_VOADORA` e o
  pisão com `FR_DESCIDA`.
- Física na plataforma: durante o pulo o piso `chao_f` acompanha `chao_em(x)`;
  a altura no mundo (`z + chao_f`) fica contínua, então pular de/para as
  escadas/plataformas sobe/desce de forma natural e o pouso no chão é normal
  (sem knockdown nem sprite deitado flutuando).
- Arte dos heróis: quadros de voadora/descida refeitos sem corte (Dave, Martin
  e Alan), com as poses novas em `fontes/fix_*.png`; capturas em
  `out/ingame_titulo.png`, `out/ingame_pulo_descida.png` e
  `out/ingame_pulo_voadora.png`.

### Leva 6 — plataforma com profundidade

- `impl_plataforma.py`: `chao_em_xy(x, y)` limita o palco/escadas a `y <= 183`
  (fundo do palco); na frente (184..190) o lutador fica na rua ao nível do
  chão. Sair da plataforma pela frente dispara queda com `FR_DESCIDA` até o
  chão e pouso normal; tentar subir contra a parede da plataforma é bloqueado.
- Verificado no Mesen (fase 01): andar na frente da plataforma em y=190 fica
  com `chao=0`; descer do palco em x=441 dispara `z=254→0` com frame 10 e
  pousa em `FR_AGACHA`; pular da plataforma para a rua continua caindo com
  frame 10 e pousa normalmente.

### Pulo da rua para a plataforma (25/12/2026)

- Com CIMA apertado antes ou durante o pulo, o jogador que está na rua em frente ao
  palco (y > 183) vai para o fundo assim que os pés passam do tampo e pousa em cima
  (`sobe[]`, em `pula`, `fighter_input` e `fisica`). Sem CIMA, pousa na rua. Inimigos não usam.
- A sombra do pulo fica no chão que está debaixo do lutador (rua ou tampo do palco).
