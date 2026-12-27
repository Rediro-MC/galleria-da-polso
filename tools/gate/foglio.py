#!/usr/bin/env python3
"""foglio.py USCITA.png COLONNE SCATTO.png... | --selftest — foglio di scatti: una griglia con il nome sotto ognuno.

Serve da INDICE per l'approvazione a occhio (gate_round.sh, passi T7 e RB): fa trovare lo scatto sospetto, che poi si
apre da solo. Scatti a grandezza naturale, su grigio, cosi' si vede il bordo del cerchio. Un file che manca e' un errore, non un
buco nella griglia. Vuole Pillow.
"""
import os
import sys
import tempfile

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
BORDO, TESTO, FONDO = 8, 16, (96, 96, 96)


def componi(uscita, colonne, file):
    im = [Image.open(f).convert('RGBA') for f in file]
    w, h = max(i.width for i in im), max(i.height for i in im)
    nomi = [os.path.splitext(os.path.basename(f))[0] for f in file]
    righe = (len(im) + colonne - 1) // colonne
    foglio = Image.new('RGB', (BORDO + min(colonne, len(im)) * (w + BORDO), BORDO + righe * (h + TESTO + BORDO)), FONDO)
    d = ImageDraw.Draw(foglio)
    for k, (i, nome) in enumerate(zip(im, nomi)):
        x, y = BORDO + k % colonne * (w + BORDO), BORDO + k // colonne * (h + TESTO + BORDO)
        foglio.paste(i, (x, y), i)
        d.text((x, y + h + 2), nome, fill=(255, 255, 255))
    foglio.save(uscita)
    return foglio.size


def selftest():
    prove = []
    with tempfile.TemporaryDirectory() as t:
        ff = []
        for k in range(5):
            i = Image.new('RGBA', (26, 26), (0, 0, 0, 0))
            i.putpixel((13, 13), (10 * k + 5, 0, 200, 255))
            ff.append(os.path.join(t, 's%d.png' % k))
            i.save(ff[-1])
        u = os.path.join(t, 'u.png')
        prove.append(('dimensioni', componi(u, 3, ff) == (8 + 3 * 34, 8 + 2 * 50)))
        g = Image.open(u)
        prove.append(('ogni scatto al suo posto', all(g.getpixel((8 + k % 3 * 34 + 13, 8 + k // 3 * 50 + 13)) == (10 * k + 5, 0, 200) for k in range(5))))
        prove.append(('fuori dal cerchio il grigio', g.getpixel((8, 8)) == FONDO))
        prove.append(('meno scatti che colonne', componi(u, 9, ff[:2]) == (8 + 2 * 34, 8 + 50)))
        prove.append(('scatto mancante = errore', main([u, '3', ff[0], os.path.join(t, 'non_c_e.png')]) == 1))
        prove.append(('argomenti', main([u, '0', ff[0]]) == 2 and main([u, '3']) == 2 and main([u, 'tre', ff[0]]) == 2))
    ko = [n for n, v in prove if not v]
    for n in ko:
        print('KO   ' + n)
    print('foglio --selftest: %d prove, %d fallite' % (len(prove), len(ko)))
    return 1 if ko else 0


def main(a):
    if a == ['--selftest']:
        return selftest()
    if len(a) < 3 or not a[1].isdigit() or a[1] == '0':
        print('uso: foglio.py USCITA.png COLONNE SCATTO.png... | --selftest', file=sys.stderr)
        return 2
    try:
        print('%s: %d scatti, %dx%d' % ((a[0], len(a) - 2) + componi(a[0], int(a[1]), a[2:])))
    except OSError as e:
        print('foglio.py: %s' % e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
