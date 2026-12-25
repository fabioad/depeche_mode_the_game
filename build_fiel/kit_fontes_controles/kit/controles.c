/* controles.c - leitura do controle 1 como no soundtest (ver controles.h) */
#include <snes.h>
#include "controles.h"

#define SETAS (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT)

u16 ctlSegura, ctlAperta, ctlRepete, ctlParado, ctlTempo;

void ctlLe(void)
{
    ctlSegura = padsCurrent(0);
    ctlAperta = padsDown(0);
    ctlRepete = ctlAperta;
    if (ctlSegura & SETAS)
    {
        ctlTempo++;
        if (ctlTempo > CTL_ESPERA)
        {
            ctlTempo = CTL_ESPERA + 1 - CTL_REPETE;
            ctlRepete |= ctlSegura & SETAS;
        }
    }
    else
        ctlTempo = 0;
    if (ctlSegura)
        ctlParado = 0;
    else if (ctlParado < 65000)
        ctlParado++;
}

u16 ctlMenu(u16 *escolha, u16 total, u16 pulo)
{
    u16 s, antes;
    s = *escolha;
    antes = s;
    if (ctlRepete & KEY_DOWN)
    {
        s++;
        if (s >= total)
            s = 0;
    }
    else if (ctlRepete & KEY_UP)
    {
        if (s == 0)
            s = total;
        s--;
    }
    else if (pulo && (ctlRepete & (KEY_RIGHT | KEY_R)))
    {
        s += pulo;
        if (s >= total)
            s = total - 1;
    }
    else if (pulo && (ctlRepete & (KEY_LEFT | KEY_L)))
    {
        if (s < pulo)
            s = pulo;
        s -= pulo;
    }
    *escolha = s;
    return s != antes;
}
