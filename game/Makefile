#----------------------------------------------------------------------------
# Depeche Mode — The Game (motor final PVSnesLib)
# M5 — ROM unico de 2-4 MB com as 24 fases, abertura, titulo, Sound Test.
# Reaproveita o soundbank de 24 modulos compilado no soundtest.
#----------------------------------------------------------------------------

# PVSnesLib 4.6: respeita PVSNESLIB_HOME do ambiente/linha de comando;
# sem override, usa a instalacao local do SDK.
PVSNESLIB_HOME ?= $(HOME)/pvsneslib-sdk-4.6
export PVSNESLIB_HOME

ROMNAME     := dmgame
ROMTITLE    := DEPECHE MODE THE GAME
HIROM       := 0
FASTROM     := 1
# soundbank + graficos das 24 fases: cartucho de 4 MB (128 bancos de 32 KB)
ROMSIZE     := 0C
ROMBANKS    := 128

SOUNDBANK   := audio/soundbank
AUDIOFILES  := $(sort $(wildcard audio/*.it))

SRC         := gfx

include ${PVSNESLIB_HOME}/devkitsnes/snes_rules

# O soundbank (audio/soundbank.* e sbNN.bin) foi extraido byte a byte da ROM do
# soundtest e e FONTE: o smconv nao o refaz igual. audio/keep.it e so um marcador
# vazio para o SDK incluir o banco no link. Esta regra impede que ele seja regerado
# quando as datas dos arquivos mudam (por exemplo, num clone do git).
$(SOUNDBANK).asm : $(AUDIOFILES)
	@touch $@

# main.c includes audio/soundbank.h, so generate the soundbank first
main.ps: $(SOUNDBANK).asm

.PHONY: all clean buildActual

all: cleanLogs buildWithSummary

buildActual: $(ROMNAME).sfc
	python3 ../soundtest/recursos/driver8.py $(ROMNAME).sfc
	python3 ../tools/rom4mb.py $(ROMNAME).sfc

# sem cleanAudio (apagaria o soundbank, que e fonte) nem cleanGfx
clean: cleanBuildRes cleanRom cleanLogs

# os .asm de graficos usam .incbin: remonta quando os desenhos gerados mudam
gfx/bg_gfx.obj: $(wildcard gfx/fase*.pic gfx/fase*.pal gfx/fase*.map gfx/fase*.far)
gfx/lutadores_gfx.obj: $(wildcard gfx/luta_*.bin gfx/pal_*.bin gfx/*_til.bin gfx/*_pal.bin)
# o SDK nao acompanha os .h: o texto precisa recompilar quando as fontes mudam
gfx/kit/texto.ps: gfx/kit/texto.h gfx/kit/texto_dados.h
main.ps: gfx/kit/texto.h
