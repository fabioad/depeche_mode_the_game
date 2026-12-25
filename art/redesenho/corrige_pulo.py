#!/usr/bin/env python3
"""corrige_pulo.py - refaz as folhas dos herois com os quadros de pulo/voadora/
descida completos (sem pe/mao cortado) usando os originais guardados em
fontes/*-orig.* e as poses novas geradas em fontes/fix_*.png.

  - Dave (dave-show 4x2, celulas 256x512): frame 9 (voadora) e frame 10
    (descida) refeitos com fix_dave_voadora.png / fix_dave_descida.png
  - Martin e Alan (folhas 4x4, celulas 512x512): frame 10 (descida) refeito
    com fix_martin_descida2.png (jeans escurecido) / fix_alan_descida2.png

Depois rode `python3 montar.py --gravar` e copie out/luta_*.bin para a build.
"""
import os
import shutil
import numpy as np
from PIL import Image
import montar

AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, 'fontes')


def prepara_pose(caminho, max_w, max_h, escurece=False):
    im = Image.open(caminho).convert('RGB')
    if escurece:
        a = np.asarray(im).astype(float)
        m = (~montar.verde(a.astype(np.int16))) & (a[:, :, 2] > a[:, :, 0] + 18) & (a[:, :, 2] > 70)
        a[m] = a[m] * np.array([0.50, 0.50, 0.58]) + np.array([8, 8, 12])
        im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    a = np.asarray(im).astype(np.int16)
    ys, xs = np.nonzero(~montar.verde(a))
    sub = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w, h = sub.size
    s = min(max_w / w, max_h / h)
    sub = sub.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    a = np.asarray(sub).astype(np.int16)
    a[montar.verde(a)] = [0, 255, 0]
    return Image.fromarray(a.astype(np.uint8))


def coloca_celula(sheet, cw, ch, col, row, pose):
    cel = Image.new('RGB', (cw, ch), (0, 255, 0))
    w, h = pose.size
    cel.paste(pose, ((cw - w) // 2, (ch - h) // 2))
    sheet.paste(cel, (col * cw, row * ch))


def main():
    for orig, bkp in (('dave-show.jpg', 'dave-show-orig.jpg'),
                      ('martin.png', 'martin-orig.png'),
                      ('alan.png', 'alan-orig.png')):
        if not os.path.exists(os.path.join(F, bkp)):
            shutil.copyfile(os.path.join(F, orig), os.path.join(F, bkp))
    # Dave: celulas 256x512; frame 9 = (col 1, row 0), frame 10 = (col 2, row 0)
    sh = Image.open(os.path.join(F, 'dave-show-orig.jpg')).convert('RGB')
    coloca_celula(sh, 256, 512, 1, 0, prepara_pose(os.path.join(F, 'fix_dave_voadora.png'), 236, 470))
    coloca_celula(sh, 256, 512, 2, 0, prepara_pose(os.path.join(F, 'fix_dave_descida.png'), 236, 470))
    sh.save(os.path.join(F, 'dave-show.jpg'), quality=96)
    # Martin e Alan: celulas 512x512; frame 10 = (col 2, row 2)
    for nome in ('martin', 'alan'):
        sh = Image.open(os.path.join(F, f'{nome}-orig.png')).convert('RGB')
        pose = prepara_pose(os.path.join(F, f'fix_{nome}_descida2.png'), 470, 470, escurece=(nome == 'martin'))
        coloca_celula(sh, 512, 512, 2, 2, pose)
        sh.save(os.path.join(F, f'{nome}.png'))
    print('folhas corrigidas')


if __name__ == '__main__':
    main()
