# Depeche Mode: The Tribute Game (SNES)

Beat 'em up de fã para Super Nintendo, escrito em C com o
[PVSnesLib](https://github.com/alekmaul/pvsneslib) 4.6: 24 fases, 1 ou 2 jogadores,
textos em inglês e português. Em desenvolvimento.

**Projeto de fã, não oficial e sem fins lucrativos**, sem ligação com a banda nem com
suas gravadoras. Nomes, músicas e marcas pertencem aos seus donos.

## Controles

| Botão | Ação |
|---|---|
| Direcional | Andar |
| A ou Y | Golpe, pegar item |
| B | Pulo |
| X | Golpe próprio do integrante |
| A + B | Especial (gasta Devoção) |
| L ou R | Provocação de palco |
| SELECT | Trocar de integrante (um jogador) |
| START | Pausa |

## O que há aqui

- `game/`: código do jogo e gráficos já convertidos
- `art/`: geradores de personagens e cenários
- `build_fiel/`: módulos usados pelos geradores, kit de fontes e o Sound Test

## O que não há

As músicas, as ROMs e as imagens de referência não são distribuídas. Sem o banco de
músicas (`game/audio/`), os dados do Sound Test (`game/gfx/soundtest/`) e os cenários
das fases (`game/gfx/faseNN.*`), **o jogo não
compila só com o que está neste repositório**.

As fontes Fira Sans Condensed seguem a licença OFL, incluída na pasta delas.
