#!/usr/bin/env python3
"""gen_flow_photos.py OUTDIR [--serie N] — foto sintetiche DETERMINISTICHE (1200x900 PNG) per il gate.

Senza opzioni: le quattro foto di gate_flows.sh. Con --serie N (1-99), INVECE di quelle: serie_00.png … serie_<N-1>.png per
gate_round.sh (S21), disegnate a turno dalle stesse quattro funzioni con i semi 1101, 1102, …: tutte diverse.

Seme fisso, solo Pillow (python3 di sistema), nessuna rete. Le foto vengono scritte UNA volta:
se un file esiste gia' non viene toccato (cosi' due corse usano gli stessi byte).
  flow_0_notte.png  : scura (gradiente blu notte + cerchi chiari)  -> testo bianco atteso
  flow_1_sabbia.png : chiara (gradiente sabbia/cielo + rettangoli) -> testo nero atteso
  flow_2_strisce.png: media e colorata (diagonale + strisce + triangoli)
  flow_3_fasce.png  : fasce orizzontali e cerchi; solo per F10, dove prende il posto della terza
"""
import os
import random
import sys

from PIL import Image, ImageDraw

W, H = 1200, 900


def lerp(a, b, t):
    return int(round(a + (b - a) * t))


def vgrad(top, bottom):
    """Gradiente verticale RGB (riga per riga: veloce e deterministico)."""
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(lerp(top[i], bottom[i], t) for i in range(3)))
    return img


def photo0(rng):
    img = vgrad((8, 14, 48), (30, 52, 110))
    d = ImageDraw.Draw(img)
    for _ in range(60):                      # "stelle"
        x, y, r = rng.randrange(W), rng.randrange(H // 2), rng.randrange(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255))
    for _ in range(6):                       # "lune"
        x, y, r = rng.randrange(100, W - 100), rng.randrange(80, H - 80), rng.randrange(40, 120)
        c = rng.randrange(150, 230)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, min(255, c + 20)))
    d.rectangle([0, H - 180, W, H], fill=(10, 20, 30))   # orizzonte scuro
    return img


def photo1(rng):
    img = vgrad((190, 220, 245), (240, 215, 160))
    d = ImageDraw.Draw(img)
    for _ in range(14):
        x0, y0 = rng.randrange(0, W - 200), rng.randrange(0, H - 150)
        w, h = rng.randrange(80, 300), rng.randrange(60, 220)
        col = (rng.randrange(200, 255), rng.randrange(170, 240), rng.randrange(110, 200))
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=col, outline=(150, 120, 80), width=4)
    return img


def photo2(rng):
    img = Image.new('RGB', (W, H))
    px = img.load()
    for y in range(H):
        for x in range(0, W, 4):             # diagonale a blocchi di 4 px (resta deterministica)
            t = (x + y) / (W + H - 2)
            c = (lerp(200, 30, t), lerp(60, 160, t), lerp(40, 200, t))
            for k in range(4):
                px[x + k, y] = c
    d = ImageDraw.Draw(img)
    for i in range(0, W, 120):               # strisce verticali
        d.rectangle([i, 0, i + 30, H], fill=(250, 250, 250) if (i // 120) % 2 else (20, 20, 20))
    for _ in range(10):
        x, y, s = rng.randrange(W), rng.randrange(H), rng.randrange(60, 200)
        col = (rng.randrange(256), rng.randrange(256), rng.randrange(256))
        d.polygon([(x, y - s), (x - s, y + s), (x + s, y + s)], fill=col)
    return img


def photo3(rng):
    img = vgrad((30, 90, 60), (170, 200, 90))
    d = ImageDraw.Draw(img)
    for i in range(0, H, 150):
        d.rectangle([0, i, W, i + 40], fill=(rng.randrange(256), rng.randrange(256), rng.randrange(256)))
    for _ in range(12):
        x, y, r = rng.randrange(W), rng.randrange(H), rng.randrange(40, 130)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(rng.randrange(256), rng.randrange(256), rng.randrange(256)))
    return img


def main():
    args = sys.argv[1:]
    gens = [('flow_0_notte.png', photo0, 1001), ('flow_1_sabbia.png', photo1, 1002),
            ('flow_2_strisce.png', photo2, 1003), ('flow_3_fasce.png', photo3, 1004)]
    if '--serie' in args:
        k = args.index('--serie')
        n = args[k + 1] if len(args) > k + 1 else ''
        if not n.isdigit() or not 1 <= int(n) <= 99:
            sys.exit('gen_flow_photos.py: --serie vuole un numero da 1 a 99')
        del args[k:k + 2]
        gens = [('serie_%02d.png' % i, (photo0, photo1, photo2, photo3)[i % 4], 1101 + i) for i in range(int(n))]
    out = args[0] if args else '.'
    os.makedirs(out, exist_ok=True)
    for name, fn, seed in gens:
        path = os.path.join(out, name)
        if os.path.exists(path):
            print('esiste gia\' (non rigenerata):', path)
            continue
        fn(random.Random(seed)).save(path, 'PNG', optimize=False)
        print('scritta:', path, os.path.getsize(path), 'B')


if __name__ == '__main__':
    main()
