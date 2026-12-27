#!/usr/bin/env python3
"""gen_sysfont_metrics.py — le MISURE dei font di sistema di PebbleOS per i test su PC (S22, catena T).

test/test_ui_time.c disegna l'ora di Galleria su PC e deve sapere quanto sono larghi i testi e dove cade il loro inchiostro.
Questo strumento legge i font dalla flash QEMU dell'SDK installato e scrive apps/galleria/test/shim/sysfont_metrics.h: per ogni
carattere l'avanzamento e il RETTANGOLO d'inchiostro, per ogni font l'altezza di riga. Solo misure: nessun pixel dei font
entra nel repo, e lo strumento non li scrive da nessuna parte.

Font: Gothic 14, 18 e 24 Bold, LECO 42 e LECO 60. Li riconosce dall'hash git del file nel sorgente del firmware (gli stessi nei
tag v4.44.3 e v4.48.3): se un SDK nuovo li cambia, lo strumento si ferma e lo dice. Caratteri: ASCII stampabile e U+00C0..U+00FF
(le lettere accentate delle date: src/c/datefmt.c). LECO ha solo quelli che il font contiene.

Uso:
  python3 tools/gen_sysfont_metrics.py              # riscrive sysfont_metrics.h (se e' gia' giusto non lo tocca)
  python3 tools/gen_sysfont_metrics.py --check      # 0 se e' aggiornato, 1 se no; senza l'SDK avvisa ed esce con 0
  python3 tools/gen_sysfont_metrics.py --selftest   # senza SDK: PBF finti, e la tabella del repo contro le misure prese in
                                                    # emulatore con una sonda (test/shim/sysfont_probe.txt)
  --sdk DIR   cartella dell'SDK (di serie ~/.local/share/pebble-sdk/SDKs/4.44)      --out FILE   un altro file

Solo libreria standard (Python 3.8+).
"""

import argparse
import bz2
import hashlib
import os
import re
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SHIM = os.path.normpath(os.path.join(HERE, '..', 'apps', 'galleria', 'test', 'shim'))
DEFAULT_OUT = os.path.join(SHIM, 'sysfont_metrics.h')
PROBE = os.path.join(SHIM, 'sysfont_probe.txt')
DEFAULT_SDK = os.path.expanduser('~/.local/share/pebble-sdk/SDKs/4.44')
PLATFORMS = ('gabbro', 'emery', 'flint')

# (sigla, nome nel firmware, byte, hash git del .pbf)
FONTS = (
    ('G14', 'GOTHIC_14_BOLD', 7429, '7c821f8f49298766de5bca021256f98e1ac1c815'),
    ('G18', 'GOTHIC_18_BOLD', 8453, 'ce77299f357cc44b3cd6c47e960fbb465f998f7c'),
    ('G24', 'GOTHIC_24_BOLD', 9981, 'c96d3802b9eacc42d1e915161aad164468c3fb7f'),
    ('L42', 'LECO_42_NUMBERS', 8732, 'a998ec27019302854b2d8e3192e28d24244e3f6f'),
    ('L60', 'LECO_60_BOLD_NUMBERS_AM_PM', 15855, '4fed1b28ae6c2383239abb8775919c4be63b652c'),
)
CHARS = tuple(range(0x20, 0x7F)) + tuple(range(0xC0, 0x100))

HEADER = """\
/* sysfont_metrics.h — GENERATO da tools/gen_sysfont_metrics.py: NON modificare a mano (make -C test pagecheck lo verifica).
 * Misure dei font di sistema di PebbleOS (4.44.3, uguali nella 4.48.3) usati da ui_time.c: nessun pixel, solo numeri.
 * Una voce = un carattere: codice Unicode, avanzamento (la larghezza di un testo e' la loro somma, senza crenatura) e rettangolo
 * d'inchiostro rispetto al punto di scrittura: left, top (dalla prima riga del box), larghezza, altezza (0x0 = niente).
 * Lo include solo shim/ui_gfx_fake.c. */
#ifndef GALLERIA_TEST_SYSFONT_METRICS_H
#define GALLERIA_TEST_SYSFONT_METRICS_H

#include <stdint.h>

typedef struct { uint8_t cp; int8_t adv, l, t; uint8_t w, h; } SysGlyph;
"""


class FontError(Exception):
    pass


def git_hash(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def parse_pbf(b):
    """(altezza di riga, {codice: (avanzamento, left, top, larghezza, altezza)}) di un font .pbf, versioni 2 e 3."""
    ver, max_h, count, _wild, buckets, cp_bytes = struct.unpack_from('<BBHHBB', b, 0)
    if ver not in (2, 3) or cp_bytes not in (2, 4):
        raise FontError('formato .pbf non previsto: versione %d, codici da %d byte' % (ver, cp_bytes))
    head, feat = (b[8], b[9]) if ver == 3 else (8, 0)
    off_bytes = 2 if feat & 1 else 4
    table = head + 4 * buckets
    glyphs = table + (cp_bytes + off_bytes) * count
    out = {}
    for i in range(count):
        p = table + (cp_bytes + off_bytes) * i
        cp = int.from_bytes(b[p:p + cp_bytes], 'little')
        g = glyphs + int.from_bytes(b[p + cp_bytes:p + cp_bytes + off_bytes], 'little')
        w, h, left, top, adv = struct.unpack_from('<BBbbb', b, g)
        if feat & 2 and w:                     # compresso: al posto dell'altezza c'e' il numero di tratti da 4 bit
            px = sum(((b[g + 5 + k // 2] >> (4 * (k % 2))) & 7) + 1 for k in range(h))
            if px % w:
                raise FontError('glifo U+%04X: %d pixel non sono righe da %d' % (cp, px, w))
            h = px // w
        out[cp] = (adv, left, top, w, h) if w and h else (adv, 0, 0, 0, 0)
    return max_h, out


def find_fonts(flash):
    """{sigla: byte del .pbf} dalla flash di un emulatore. Il pacco delle risorse e' una tabella di voci (id, offset,
    lunghezza, crc) con id 1, 2, 3...; i dati cominciano dopo le voci riservate, il cui numero dipende dal firmware."""
    for m in re.finditer(rb'\x01\0\0\0.{12}\x02\0\0\0.{12}\x03\0\0\0', flash, re.S):
        start, entries = m.start(), []
        while True:
            e = struct.unpack_from('<IIII', flash, start + 16 * len(entries))
            if e[0] != len(entries) + 1:
                break
            entries.append(e)
        for slots in range(256, 4097, 256):
            base, found = start + 16 * slots, {}
            for tag, _name, size, want in FONTS:
                for e in entries:
                    if e[2] == size and git_hash(flash[base + e[1]:base + e[1] + size]) == want:
                        found[tag] = flash[base + e[1]:base + e[1] + size]
                        break
                else:
                    break
            if len(found) == len(FONTS):
                return found
    raise FontError('font non trovati nella flash: il firmware dell\'SDK li ha cambiati? (hash attesi in FONTS)')


def flash_path(sdk, platform):
    return os.path.join(sdk, 'sdk-core', 'pebble', platform, 'qemu', 'qemu_spi_flash.bin.bz2')


def read_fonts(sdk):
    """Le misure dei cinque font, uguali sulle tre piattaforme (l'hash lo garantisce)."""
    data = None
    for platform in PLATFORMS:
        with open(flash_path(sdk, platform), 'rb') as fh:
            data = find_fonts(bz2.decompress(fh.read()))
    return {tag: parse_pbf(data[tag]) for tag, _n, _s, _h in FONTS}


def render(fonts):
    rows = [HEADER]
    for tag, name, _size, _hash in FONTS:
        max_h, glyphs = fonts[tag]
        have = [cp for cp in CHARS if cp in glyphs]
        rows.append('#define SYSFONT_%s_H %d   /* altezza di riga di %s */' % (tag, max_h, name))
        rows.append('static const SysGlyph SYSFONT_%s[] = {' % tag)
        cells = ['{%d,%d,%d,%d,%d,%d},' % ((cp,) + glyphs[cp]) for cp in have]
        rows += ['  ' + ' '.join(cells[i:i + 6]) for i in range(0, len(cells), 6)]
        rows.append('};')
        rows.append('')
    rows.append('#endif /* GALLERIA_TEST_SYSFONT_METRICS_H */')
    return ('\n'.join(rows) + '\n').encode('utf-8')


def parse_header(text):
    """Il contrario di render: serve a confrontare il FILE DEL REPO con la sonda, senza SDK."""
    fonts = {}
    for tag, _n, _s, _h in FONTS:
        h = re.search(r'#define SYSFONT_%s_H (\d+)' % tag, text)
        body = re.search(r'SYSFONT_%s\[\] = \{(.*?)\n\};' % tag, text, re.S)
        if not h or not body:
            raise FontError('manca il font %s' % tag)
        cells = re.findall(r'\{(\d+),(-?\d+),(-?\d+),(-?\d+),(\d+),(\d+)\}', body.group(1))
        fonts[tag] = (int(h.group(1)), {int(c[0]): tuple(int(v) for v in c[1:]) for c in cells})
    return fonts


def text_width(font, s):
    return sum(font[1][ord(c)][0] for c in s)


def text_ink(font, s):
    """(prima colonna, ultima, prima riga, ultima) dell'inchiostro di un testo scritto nel punto (0, 0)."""
    x, box = 0, []
    for c in s:
        adv, left, top, w, h = font[1][ord(c)]
        if w and h:
            box.append((x + left, x + left + w - 1, top, top + h - 1))
        x += adv
    return (min(b[0] for b in box), max(b[1] for b in box), min(b[2] for b in box), max(b[3] for b in box))


def probe_problems(fonts, lines):
    """Confronta la tabella con le righe della sonda. Ritorna (numero di confronti, elenco delle differenze)."""
    n, bad = 0, []

    def same(what, have, want):
        nonlocal n
        n += 1
        if have != want:
            bad.append('%s: tabella %s, sonda %s' % (what, have, want))

    for line in lines:
        m = re.match(r'c (\w+) (\d+):(.*)', line)
        if m:
            f = fonts[m.group(1).upper()]
            for k, pair in enumerate(m.group(3).split()):
                cp = int(m.group(2)) + k
                have = f[1].get(cp, (None,))[0]
                same('%s U+%04X' % (m.group(1), cp), '%s/%s' % (have, have), pair)
            continue
        m = re.match(r'x (\w+) (\S+) \|(.)\|', line)
        if m:
            have = fonts[m.group(1).upper()][1].get(ord(m.group(3)), (None,))[0]
            same('%s %s' % (m.group(1), m.group(3)), '%s/%s' % (have, have), m.group(2))
            continue
        m = re.match(r'([si]) (\w+) (\d+)x(\d+) (?:x=(-?\d+)\.\.(-?\d+) y=(-?\d+)\.\.(-?\d+) )?\|(.*)\|', line)
        if m:
            f = fonts[m.group(2).upper()]
            same('%s |%s| misura' % (m.group(2), m.group(9)), (text_width(f, m.group(9)), f[0]),
                 (int(m.group(3)), int(m.group(4))))
            if m.group(1) == 'i':
                same('%s |%s| inchiostro' % (m.group(2), m.group(9)), text_ink(f, m.group(9)),
                     tuple(int(v) for v in m.group(5, 6, 7, 8)))
            continue
        if line.strip() and not line.startswith('#'):
            bad.append('riga della sonda non capita: %s' % line)
    return n, bad


def write(path, data):
    if os.path.isfile(path):
        with open(path, 'rb') as fh:
            if fh.read() == data:
                print('gen_sysfont_metrics: %s gia\' aggiornato, non toccato' % path)
                return 0
    with open(path, 'wb') as fh:
        fh.write(data)
    print('gen_sysfont_metrics: scritto %s (%d byte)' % (path, len(data)))
    return 0


def check(path, data):
    try:
        with open(path, 'rb') as fh:
            have = fh.read()
    except OSError as e:
        print('gen_sysfont_metrics: %s: %s' % (path, e.strerror))
        return 1
    if have != data:
        a, b = have.split(b'\n'), data.split(b'\n')
        n = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        print('gen_sysfont_metrics: %s NON e\' aggiornato, prima differenza alla riga %d' % (path, n + 1))
        print('  rigenerare con: python3 tools/gen_sysfont_metrics.py')
        return 1
    print('gen_sysfont_metrics: %s aggiornato (%d font)' % (os.path.basename(path), len(FONTS)))
    return 0


def fake_pbf(version, features, glyphs, max_h=20):
    """Un .pbf finto: glyphs = {codice: (w, h, left, top, adv)}, tutti pieni. Per l'autotest."""
    off_fmt = '<HH' if features & 1 else '<HI'
    table = data = b''
    for cp in sorted(glyphs):
        w, h, left, top, adv = glyphs[cp]
        table += struct.pack(off_fmt, cp, len(data))
        if features & 2 and w:
            runs, px = [], w * h
            while px:
                runs.append(8 | (min(px, 8) - 1))
                px -= min(px, 8)
            n = len(runs)
            runs += [0] * (n % 2)
            bits = bytes(runs[i] | runs[i + 1] << 4 for i in range(0, len(runs), 2))
            data += struct.pack('<BBbbb', w, n, left, top, adv) + bits
        else:
            data += struct.pack('<BBbbb', w, h, left, top, adv) + b'\xff' * ((w * h + 7) // 8)
    head = struct.pack('<BBHHBB', version, max_h, len(glyphs), 0, 1, 2)
    if version == 3:
        head += struct.pack('<BB', 10, features)
    return head + b'\0' * 4 + table + data


def selftest():
    done = []

    def expect(what, ok):
        done.append(bool(ok))
        if not ok:
            print('gen_sysfont_metrics: FALLITO %s' % what)

    glyphs = {32: (0, 0, 0, 0, 4), 65: (7, 9, 1, 5, 8), 0xE1: (5, 11, -2, 3, 6)}
    want = {32: (4, 0, 0, 0, 0), 65: (8, 1, 5, 7, 9), 0xE1: (6, -2, 3, 5, 11)}
    for ver, feat in ((2, 0), (3, 0), (3, 1), (3, 2), (3, 3)):
        expect('.pbf finto, versione %d, opzioni %d' % (ver, feat), parse_pbf(fake_pbf(ver, feat, glyphs)) == (20, want))
    try:
        parse_pbf(bytes([9]) + fake_pbf(2, 0, glyphs)[1:])
        expect('versione sconosciuta rifiutata', False)
    except FontError:
        expect('versione sconosciuta rifiutata', True)
    try:
        find_fonts(b'\0' * 4096)
        expect('flash senza font rifiutata', False)
    except FontError:
        expect('flash senza font rifiutata', True)
    fake = {tag: (10 + i, want) for i, (tag, _n, _s, _h) in enumerate(FONTS)}
    expect('render e parse_header sono uno il contrario dell\'altro', parse_header(render(fake).decode('utf-8')) == fake)
    with tempfile.TemporaryDirectory(prefix='gen_sysfont_') as d:
        p = os.path.join(d, 'x.h')
        out, sys.stdout = sys.stdout, open(os.devnull, 'w')
        try:
            res = (check(p, b'a\n'), write(p, b'a\n'), check(p, b'a\n'), check(p, b'b\n'))
        finally:
            sys.stdout.close()
            sys.stdout = out
        expect('--check: assente, giusto, vecchio', res == (1, 0, 0, 1))

    # La controprova: la tabella del repo contro cio' che il firmware ha misurato e disegnato in emulatore.
    with open(DEFAULT_OUT, encoding='utf-8') as fh:
        fonts = parse_header(fh.read())
    with open(PROBE, encoding='utf-8') as fh:
        lines = fh.read().splitlines()
    n, bad = probe_problems(fonts, lines)
    for b in bad[:10]:
        print('gen_sysfont_metrics: SONDA %s' % b)
    expect('la sonda ha abbastanza misure (%d)' % n, n >= 500)
    expect('tabella uguale alla sonda', not bad)
    shifted = dict(fonts)
    g = dict(fonts['G18'][1])
    g[ord('8')] = (g[ord('8')][0] + 1,) + g[ord('8')][1:]
    shifted['G18'] = (fonts['G18'][0], g)
    expect('un avanzamento sbagliato di 1 px si vede', probe_problems(shifted, lines)[1])
    g = dict(fonts['L60'][1])
    g[ord('4')] = g[ord('4')][:2] + (g[ord('4')][2] - 1,) + g[ord('4')][3:]
    shifted = dict(fonts, L60=(fonts['L60'][0], g))
    expect('un inchiostro spostato di 1 riga si vede', probe_problems(shifted, lines)[1])

    failed = done.count(False)
    print('gen_sysfont_metrics: selftest %d ok, %d falliti (%d misure della sonda)' % (len(done) - failed, failed, n))
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description='Misure dei font di sistema di PebbleOS per i test su PC.')
    ap.add_argument('--sdk', default=DEFAULT_SDK, metavar='DIR', help='cartella dell\'SDK')
    ap.add_argument('--out', default=DEFAULT_OUT, metavar='FILE', help='file da scrivere o da controllare')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='confronta senza scrivere')
    mode.add_argument('--selftest', action='store_true', help='autotest, senza SDK')
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    missing = [p for p in PLATFORMS if not os.path.isfile(flash_path(args.sdk, p))]
    if missing:
        print('gen_sysfont_metrics: %s assente%s' % (flash_path(args.sdk, missing[0]),
                                                     ', --check saltato (misure dei font non verificate)' if args.check else ''))
        return 0 if args.check else 1
    try:
        data = render(read_fonts(args.sdk))
    except FontError as e:
        print('gen_sysfont_metrics: %s' % e)
        return 1
    return check(args.out, data) if args.check else write(args.out, data)


if __name__ == '__main__':
    sys.exit(main())
