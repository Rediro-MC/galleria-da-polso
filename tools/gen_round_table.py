#!/usr/bin/env python3
"""gen_round_table.py — genera apps/galleria/src/c/round_table.h da tools/round_geom.py (S21, D227).

La tabella delle righe dello schermo rotondo ha una fonte sola, tools/round_geom.py; il C ne ha una copia generata,
che nessuno modifica a mano (docs/design/galleria-s21-round2.md §3 e §6). La tabella e' permanente: le foto raw6r
salvate la danno per buona. Se i controlli di round_geom non passano, qui non si scrive nulla.

Uso:
  python3 tools/gen_round_table.py                  # riscrive round_table.h (se e' gia' giusto non lo tocca)
  python3 tools/gen_round_table.py --check          # 0 se il file e' uguale byte per byte, 1 e la prima riga diversa
  python3 tools/gen_round_table.py --out FILE       # un altro file; vale anche con --check
  python3 tools/gen_round_table.py --selftest       # autotest in una cartella temporanea

Solo libreria standard (Python 3.8+).
"""

import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import round_geom as rg  # noqa: E402

DEFAULT_OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            '..', 'apps', 'galleria', 'src', 'c', 'round_table.h'))
PER_ROW = 10

TEMPLATE = """\
/* round_table.h — GENERATO da tools/gen_round_table.py: NON modificare a mano (make -C test pagecheck lo verifica).
 * Maschera dello schermo rotondo 260x260 del Pebble Round 2 (piattaforma gabbro): prima colonna visibile, min_x,
 * delle righe 0..129. La riga y >= 130 e' uguale alla riga 259 - y e l'ultima colonna visibile e' 259 - min_x.
 * Letta dal firmware riga per riga (PebbleOS 4.44.3, emulatore, 26/12/2026). Da includere SOLO in round_geom.c. */
#ifndef GALLERIA_ROUND_TABLE_H
#define GALLERIA_ROUND_TABLE_H

#define ROUND_TABLE_SIDE     %(side)d      /* lato dello schermo in pixel */
#define ROUND_TABLE_ROWS     %(half)d      /* righe nella tabella (meta' superiore) */
#define ROUND_TABLE_VISIBLE  %(visible)du   /* pixel visibili */
#define ROUND_TABLE_BYTES    %(bytes)du   /* byte di una foto raw6r (formato 3) */
#define ROUND_TABLE_SUM      0x%(sum)08xu   /* somma = somma * 31 + min_x * 1000 + max_x sulle 260 righe */

static const uint8_t ROUND_TABLE_MIN_X[ROUND_TABLE_ROWS] = {
%(rows)s
};

#endif /* GALLERIA_ROUND_TABLE_H */
"""


def render(table=rg.MIN_X):
    """Il contenuto di round_table.h, in byte (UTF-8, fine riga LF)."""
    rows = [' '.join('%3d,' % v for v in table[i:i + PER_ROW]) for i in range(0, len(table), PER_ROW)]
    return (TEMPLATE % {'side': rg.SIDE, 'half': rg.HALF, 'visible': rg.VISIBLE, 'bytes': rg.BYTES,
                        'sum': rg.CHECKSUM, 'rows': '\n'.join('  ' + r for r in rows)}).encode('utf-8')


def first_diff(have, want):
    """(numero di riga, riga trovata, riga attesa) della prima differenza; None se i byte sono uguali."""
    if have == want:
        return None
    a, b = have.split(b'\n'), want.split(b'\n')
    for n in range(max(len(a), len(b))):
        x = a[n] if n < len(a) else None
        y = b[n] if n < len(b) else None
        if x != y:
            return n + 1, x, y
    raise AssertionError('byte diversi ma righe uguali')


def _show(line):
    return '(fine del file)' if line is None else ascii(line.decode('utf-8', 'backslashreplace'))


def check(path):
    try:
        with open(path, 'rb') as fh:
            have = fh.read()
    except OSError as e:
        print('gen_round_table: %s: %s' % (path, e.strerror))
        return 1
    diff = first_diff(have, render())
    if diff:
        print('gen_round_table: %s NON e\' aggiornato, prima differenza alla riga %d' % (path, diff[0]))
        print('  nel file: %s' % _show(diff[1]))
        print('  atteso:   %s' % _show(diff[2]))
        print('  rigenerare con: python3 tools/gen_round_table.py')
        return 1
    print('gen_round_table: %s aggiornato (%d righe, %d byte a foto, somma %08x)'
          % (os.path.basename(path), rg.HALF, rg.BYTES, rg.CHECKSUM))
    return 0


def write(path):
    want = render()
    try:
        if os.path.isfile(path):
            with open(path, 'rb') as fh:
                if fh.read() == want:
                    print('gen_round_table: %s gia\' aggiornato, non toccato' % path)
                    return 0
        with open(path, 'wb') as fh:
            fh.write(want)
    except OSError as e:
        print('gen_round_table: %s: %s' % (path, e.strerror))
        return 1
    print('gen_round_table: scritto %s (%d byte)' % (path, len(want)))
    return 0


def selftest():
    import contextlib
    import io
    import re
    done = []

    def expect(what, ok):
        done.append(bool(ok))
        if not ok:
            print('gen_round_table: FALLITO %s' % what)

    def quiet(fn, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = fn(*args)
        return rc, buf.getvalue()

    expect('round_geom.selftest', rg.selftest(verbose=False) == 0)
    want = render()
    text = want.decode('utf-8')
    body = text[text.index('{') + 1:text.index('}')]
    expect('i 130 valori riletti dal testo generato superano i controlli',
           rg.table_problems([int(v) for v in re.findall(r'\d+', body)]) == [])
    defines = dict(re.findall(r'^#define (ROUND_TABLE_\w+) +(\w+)', text, re.M))
    expect('le macro', {k: int(v.rstrip('u'), 0) for k, v in defines.items()} == {
        'ROUND_TABLE_SIDE': 260, 'ROUND_TABLE_ROWS': 130, 'ROUND_TABLE_VISIBLE': 53560,
        'ROUND_TABLE_BYTES': 40680, 'ROUND_TABLE_SUM': 0xE9BCC000})
    expect('fine riga LF, una sola in fondo', b'\r' not in want and want.endswith(b'*/\n'))

    with tempfile.TemporaryDirectory(prefix='gen_round_table_') as d:
        p = os.path.join(d, 'round_table.h')
        rc, out = quiet(check, p)
        expect('--check su un file che manca', rc == 1 and 'round_table.h' in out)
        expect('scrittura', quiet(write, p)[0] == 0 and open(p, 'rb').read() == want)
        expect('--check verde', quiet(check, p)[0] == 0)
        os.utime(p, (1, 1))
        quiet(write, p)
        expect('un file gia\' giusto non viene riscritto', os.stat(p).st_mtime == 1)
        line = 1 + want[:want.index(b'  77,')].count(b'\n')
        for what, bad, where in (
                ('valore cambiato', want.replace(b'  77,', b'  76,'), line),
                ('CRLF', want.replace(b'\n', b'\r\n'), 1),
                ('senza l\'ultimo a capo', want[:-1], want.count(b'\n') + 1),
                ('riga in piu\'', want + b'\n', want.count(b'\n') + 2),
                ('file vuoto', b'', 1)):
            with open(p, 'wb') as fh:
                fh.write(bad)
            rc, out = quiet(check, p)
            expect('--check rosso: %s' % what, bad != want and rc == 1 and 'alla riga %d\n' % where in out)
        quiet(write, p)
        expect('la rigenerazione ripara', quiet(check, p)[0] == 0)
        expect('cartella che non esiste: errore, non traceback', quiet(write, os.path.join(d, 'no', 'x.h'))[0] == 1)

    failed = done.count(False)
    print('gen_round_table: selftest %d ok, %d falliti' % (len(done) - failed, failed))
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description='Genera round_table.h (maschera del cerchio 260x260) da round_geom.py.')
    ap.add_argument('--out', default=DEFAULT_OUT, metavar='FILE', help='file da scrivere o da controllare')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='confronta byte per byte, senza scrivere')
    mode.add_argument('--selftest', action='store_true', help='autotest in una cartella temporanea')
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    problems = rg.table_problems()
    if problems:
        print('gen_round_table: la tabella di round_geom.py e\' sbagliata, non faccio nulla')
        for p in problems[:5]:
            print('  ' + p)
        return 1
    return check(args.out) if args.check else write(args.out)


if __name__ == '__main__':
    sys.exit(main())
