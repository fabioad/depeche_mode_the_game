/* demo.h - demonstracao: 20 segundos parado no titulo e o jogo joga sozinho. Incluido por main.c.
   Sorteia uma das 3 primeiras fases e dois integrantes dela, os dois guiados pela CPU. Dura 20
   segundos e volta ao logo da abertura; qualquer botao volta ao titulo.
   A variavel demo fica em main.c, porque o placar tambem a usa. */
#ifndef DEMO_H
#define DEMO_H

#define DEMO_SEG 20          /* segundos de luta na tela */
#define DEMO_FASES 3
#define SV_DEMO 32           /* bateria: sorteio, depois das duas copias do progresso */

u16 demo_ini = 0;            /* relogio (vblanks) de quando a fase apareceu */
u16 demo_fase = 255;         /* a ultima sorteada: a seguinte e sempre outra */
u16 demo_sem = 0;            /* fica na bateria: ao ligar, a demonstracao nao se repete */
u16 demo_pad = 0;            /* botoes do integrante da vez: apertados agora e seguros */
u16 demo_held = 0;
u16 demo_ant[2] = { 0, 0 };
u16 demo_preso[2] = { 0, 0 };   /* vezes seguidas andando sem sair do lugar */
s16 demo_x[2] = { 0, 0 };
Fighter *demo_alvo[2] = { 0, 0 };   /* quem cada um persegue */
u16 demo_perto[2] = { 0, 0 };       /* quantos inimigos em volta */

/* numero de 0 a n-1; rnd() anda um bit por vez, por isso varios passos */
u16 demo_sorte(u16 n) {
    u16 i;
    for (i = 0; i < 11; i++) rnd();
    return (semente >> 3) % n;
}

/* um integrante da fase, diferente do outro */
u16 demo_quem(u16 outro) {
    u16 c;
    c = demo_sorte(NBANDA);
    while (1) {
        if (c != outro) { if (elenco[demo_fase] & (1 << c)) return c; }
        c++;
        if (c >= NBANDA) c = 0;
    }
}

/* sorteia e entra direto na luta, sem a tela de formacao */
void demo_comeca(void) {
    u16 n;
    consoleLoadSramWithOffset((u8 *)&demo_sem, 2, SV_DEMO);
    semente = demo_sem ^ snes_vblank_count;
    if (semente == 0) semente = 0x1D35;
    n = demo_sorte(DEMO_FASES);
    if (n == demo_fase) {
        n += 1 + demo_sorte(DEMO_FASES - 1);
        if (n >= DEMO_FASES) n -= DEMO_FASES;
    }
    demo_fase = n;
    pers[0] = demo_quem(NINGUEM);
    pers[1] = demo_quem(pers[0]);
    demo_sorte(2);
    demo_sem = semente;
    consoleCopySramWithOffset((u8 *)&demo_sem, 2, SV_DEMO);

    demo = 1;
    demo_ant[0] = 0;
    demo_ant[1] = 0;
    demo_alvo[0] = 0;
    demo_alvo[1] = 0;
    demo_preso[0] = 0;
    demo_preso[1] = 0;
    vidas[0] = VIDAS;
    vidas[1] = VIDAS;
    p2_entrou = 1;
    reserva[0] = NINGUEM;
    reserva[1] = NINGUEM;
    publico = 0;
    current_stage = demo_fase;
    tela_limpa(TM_JOGO);             /* fica apagada ate o cenario carregar */
    spcStop();
    spcLoad(tracks[stages[current_stage].music]);
    som_golpes(tracks[stages[current_stage].music]);
    spcPlay(0);
    spcSetModuleVolume(MUSICA_VOL);
    som_vozes();
    game_init();
    semente = demo_sem;
}

void demo_acaba(void) {
    demo = 0;
    p2_entrou = 0;
    vidas[1] = 0;
    publico = 0;
}

/* 0 = segue; 1 = apertaram um botao; 2 = acabou o tempo */
u16 demo_passo(u16 pad) {
    u16 b;
    if (pad) { demo_acaba(); return 1; }
    if (bgloaded != 2) return 0;         /* ainda carregando */
    if (demo == 1) { demo = 2; demo_ini = snes_vblank_count; }
    if ((u16)(snes_vblank_count - demo_ini) < snes_fps * DEMO_SEG) return 0;
    spcFadeModuleVolume(20, 0);          /* a imagem e a musica somem juntas */
    for (b = 30; b > 0; b--) {
        setBrightness((b - 1) >> 1);
        spcProcess();
        WaitForVBlank();
    }
    spcStop();
    spcProcess();
    demo_acaba();
    return 2;
}

/* o inimigo mais perto; o jogador 2 deixa para o 1 o que ele ja persegue */
void demo_mira(Fighter *f, u16 j) {
    Fighter *e, *a, *o;
    u16 k, d, menor, perto;
    s16 x;
    a = 0;
    menor = 0xFFFF;
    perto = 0;
    x = f->x;
    o = demo_alvo[0];
    e = enemies;
    for (k = MAXE; k; k--) {
        if (e->active) {
            if (e->hp > 0) {
                d = dist(e->x, x);
                if (d < 48) perto++;
                if (j) { if (e == o) d += 80; }
                if (d < menor) { menor = d; a = e; }
            }
        }
        e++;
    }
    demo_alvo[j] = a;
    demo_perto[j] = perto;
}

/* decide os botoes de um integrante: demo_pad e demo_held. Cada um pensa um quadro em
   cada 4 e escolhe o alvo a cada 16, nunca os dois no mesmo quadro, para nao pesar */
void demo_joga(Fighter *f) {
    Fighter *a;
    u16 j, k, h, st, t, adx, ady, lado;
    j = f->n;
    t = framecnt + (j << 1);
    if (t & 3) {
        demo_held = demo_ant[j];
        demo_pad = 0;
        if ((t & 15) == 1) demo_mira(f, j);
        return;
    }
    st = f->state;
    h = 0;
    if (j) t += 20;                          /* os dois nunca fazem tudo ao mesmo tempo */
    a = demo_alvo[j];
    if (a) { if (a->active == 0) a = 0; }

    if (st == FS_PRESO) {                    /* escapa apertando botoes */
        if (t & 4) h = KEY_Y;
    } else if (st == FS_AGARRA) {            /* duas joelhadas e arremessa */
        if ((t & 15) < 3) {
            h = KEY_Y;
            if (f->mash > 1) h |= (f->x - camx > 128) ? KEY_LEFT : KEY_RIGHT;
        }
    } else if (st == FS_JUMP) {              /* voadora, se houver em quem */
        if (f->t > 12 && a) { if (dist(a->x, f->x) < 64) h = KEY_Y; }
    } else if (st == FS_PUNCH) {             /* segue a sequencia */
        if ((t & 7) < 3) h = KEY_Y;
    } else if (st <= FS_WALK) {
        if (a) {
            adx = dist(a->x, f->x);
            ady = dist(a->y, f->y);
            lado = (a->x < f->x) ? KEY_LEFT : KEY_RIGHT;
            if (adx < 36 && ady < 8) {
                h = lado;
                if (demo_perto[j] > 1 && (rnd() & 15) == 0) h = KEY_A | KEY_B;      /* cercado: especial */
                else if ((rnd() & 7) == 0) h = KEY_X;                      /* golpe proprio */
                else if ((t & 7) < 3) h |= KEY_Y;
            } else {
                if (adx > 28) h = lado;
                if (ady > 3) h |= (a->y < f->y) ? KEY_UP : KEY_DOWN;
                if (adx > 56 && adx < 84 && ady < 16) { if ((rnd() & 7) == 0) h |= KEY_B; }
            }
        } else {                             /* ninguem por perto: segue pela fase */
            h = KEY_RIGHT;
            k = j ? 192 : 172;
            if (f->y > k + 3) h |= KEY_UP;
            else if (f->y + 3 < k) h |= KEY_DOWN;
        }
        /* andando e no mesmo lugar: degrau ou obstaculo, pula */
        if (f->x == demo_x[j] && (h & (KEY_LEFT | KEY_RIGHT)) && (h & KEY_Y) == 0) demo_preso[j]++;
        else demo_preso[j] = 0;
        if (demo_preso[j] > 6) { demo_preso[j] = 0; h |= KEY_B; }
    }
    demo_x[j] = f->x;
    demo_held = h;
    demo_pad = h & (demo_ant[j] ^ 0xFFFF);
    demo_ant[j] = h;
}

#endif
