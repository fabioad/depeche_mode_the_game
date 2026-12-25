/* musica.c - controles de musica do soundtest (ver musica.h) */
#include <snes.h>
#include "musica.h"

#define R8(a) (*(vuint8 *)(a))

u16 musEstado, musAtual, musAcabou;
u16 musConta, musCorta, musPos;

/* o driver deixa notas soando se parar de repente: por isso o volume desce antes.
   (a biblioteca le estes parametros trocados: velocidade primeiro, depois o volume) */
void musFade(u16 volume)
{
    spcFadeModuleVolume(40, volume);
}

void musInicia(u8 *banco)
{
    spcBoot();
    spcSetBank(banco);
    spcAllocateSoundRegion(0);
    musEstado = MUS_PARADA;
    musCorta = 0;
    musAcabou = 0;
}

void musToca(u16 modulo, u16 espera)
{
    if (musEstado != MUS_PARADA)
        musFade(0);
    musAtual = modulo;
    musEstado = MUS_ESPERA;
    musConta = espera;
    musCorta = 0;
    musAcabou = 0;
}

void musPara(void)
{
    if (musEstado == MUS_PARADA)
        return;
    musFade(0);
    musCorta = 14;
    musEstado = MUS_PARADA;
}

void musPausa(void)
{
    if (musEstado == MUS_TOCANDO)
    {
        musFade(0);
        musCorta = 14;
        musEstado = MUS_PAUSADA;
    }
    else if (musEstado == MUS_PAUSADA)
    {
        if (musCorta == 0)
            spcResumeMusic();
        musCorta = 0;
        musFade(MUS_VOLUME);
        musEstado = MUS_TOCANDO;
    }
}

void musQuadro(void)
{
    u16 p;
    if (musCorta)
    {
        musCorta--;
        if (musCorta == 0)
        {
            if (musEstado == MUS_PAUSADA)
                spcPauseMusic();
            else
                spcStop();
        }
    }
    if (musEstado == MUS_ESPERA)
    {
        if (musConta)
            musConta--;
        else
        {
            spcLoad(musAtual);
            spcSetModuleVolume(MUS_VOLUME);
            spcPlay(0);
            musConta = 0;
            musEstado = MUS_COMECA;
        }
    }
    else if (musEstado == MUS_COMECA)
    {
        musConta++;
        if (musConta > 3 && (R8(0x2142) & 0x20))
        {
            musPos = 0;
            musEstado = MUS_TOCANDO;
        }
    }
    else if (musEstado == MUS_TOCANDO)
    {
        p = R8(0x2143);
        if (p < musPos)
            musAcabou = 1;
        musPos = p;
    }
    spcProcess();
}
