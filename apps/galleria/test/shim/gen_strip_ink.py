#!/usr/bin/env python3
"""gen_strip_ink.py — i pixel delle strip delle cifre per test/test_ui_time.c (S22, catena T).

Legge i PNG di resources/digits (nostri: rasterizzati da font OFL) e scrive un header C con l'indice di ogni pixel: 0 vuoto,
1 riempimento, 2 anello, 3 ombra, quattro pixel per byte, il primo nei bit alti. L'header si genera a ogni compilazione nella
cartella di uscita dei test e non si versiona: cosi' il test guarda sempre l'inchiostro dei PNG di oggi.

Uso:   python3 shim/gen_strip_ink.py --digits ../resources/digits --out build/strip_ink.h
       python3 shim/gen_strip_ink.py --selftest
Serve Pillow (come tools/photo_prep.py)."""

import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("gen_strip_ink: manca Pillow, senza il quale test_ui_time non si puo' compilare "
             "(python3 -m pip install pillow; su Ubuntu il pacchetto python3-pil)")

FONTS = ('anton', 'bebas', 'barlow', 'francois', 'staatliches')      # l'ordine di gal_font_strip (settings.h, D22)
INDEX = {(255, 255, 255, 255): 1, (0, 0, 0, 255): 2, (255, 0, 0, 255): 3}


def pack(img):
    """(larghezza, altezza, byte): 4 pixel per byte, ogni riga comincia su un byte."""
    img = img.convert('RGBA')
    w, h = img.size
    raw = img.tobytes()
    out = bytearray()
    for y in range(h):
        for x in range(0, w, 4):
            b = 0
            for k in range(4):
                v = 0
                if x + k < w:
                    px = tuple(raw[4 * (y * w + x + k):4 * (y * w + x + k) + 4])
                    if px[3]:
                        if px not in INDEX:
                            raise ValueError('colore non previsto %s in (%d, %d)' % (px, x + k, y))
                        v = INDEX[px]
                b = b << 2 | v
            out.append(b)
    return w, h, bytes(out)


def render(digits):
    lines = ['/* GENERATO da test/shim/gen_strip_ink.py a ogni compilazione: non versionare. */',
             'typedef struct { int16_t w, h; const uint8_t *px; } StripInk;']
    for tag in ('color', 'bw'):
        lines.append('#if defined(PBL_COLOR)' if tag == 'color' else '#else')
        table = []
        for font in FONTS:
            for size in 'ab':
                w, h, px = pack(Image.open(os.path.join(digits, '%s_%s~%s.png' % (font, size, tag))))
                name = 'STRIP_%s_%s' % (font.upper(), size.upper())
                lines.append('static const uint8_t %s[] = {%s};' % (name, ','.join(map(str, px))))
                table.append('  { %d, %d, %s },' % (w, h, name))
        lines += ['static const StripInk STRIP_INK[] = {'] + table + ['};']
    return '\n'.join(lines + ['#endif', ''])


def selftest():
    img = Image.new('RGBA', (6, 2), (0, 0, 0, 0))
    img.putpixel((0, 0), (255, 255, 255, 255))
    img.putpixel((3, 0), (0, 0, 0, 255))
    img.putpixel((5, 1), (255, 0, 0, 255))
    ok = pack(img) == (6, 2, bytes([0b01000010, 0, 0, 0b00110000]))
    img.putpixel((1, 1), (1, 2, 3, 255))
    try:
        pack(img)
        ok = False
    except ValueError:
        pass
    print('gen_strip_ink: selftest %s' % ('ok' if ok else 'FALLITO'))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description='Pixel delle strip delle cifre per test_ui_time.c.')
    ap.add_argument('--digits', metavar='DIR')
    ap.add_argument('--out', metavar='FILE')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.digits or not args.out:
        ap.error('servono --digits e --out')
    text = render(args.digits)
    with open(args.out, 'w', encoding='ascii') as fh:
        fh.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
