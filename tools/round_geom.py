#!/usr/bin/env python3
"""round_geom.py — geometria dello schermo rotondo 260x260 (Pebble Round 2, `gabbro`) e del formato foto 3, «raw6r».

FONTE UNICA della maschera del cerchio (docs/design/galleria-s21-round2.md §3, D226 e D227): da qui
tools/gen_round_table.py genera apps/galleria/src/c/round_table.h, e lo importano gli strumenti Python che
leggono o scrivono foto raw6r. E' il gemello di apps/galleria/src/c/round_geom.h.

La tabella e' PERMANENTE: le foto salvate sull'orologio e sul telefono la danno per buona. E' scritta per esteso,
non calcolata, perche' e' un dato letto dal firmware (PebbleOS 4.44.3, 260 righe su 260); la formula che la
riproduce serve solo da controprova.

  riga y       si vedono le colonne  min_x(y) .. max_x(y) = 259 - min_x(y);  la riga y e' uguale alla riga 259 - y
  raw6r        si memorizzano le colonne  x0(y) .. 259 - x0(y),  x0 = min_x arrotondato in giu' a un multiplo di 4:
               groups(y) gruppi da 4 pixel, 3 byte per gruppo come nel raw6; righe di seguito, senza intestazioni

Fuori dallo schermo (y < 0 o y > 259) le funzioni alzano ValueError: in Python un indice negativo leggerebbe in
silenzio un'altra riga. Solo row_offset accetta anche y = 260 (= BYTES, la fine della foto).

Uso:  python3 tools/round_geom.py --selftest      (solo libreria standard, Python 3.8+)
"""

import math
import sys
import zlib

SIDE = 260              # lato dello schermo in pixel
HALF = 130              # righe della tabella (meta' superiore)
BYTES = 40680           # byte di una foto raw6r
VISIBLE = 53560         # pixel visibili
STORED = 54240          # pixel memorizzati (680 sono fuori dal cerchio)
MAX_GROUPS = 65         # gruppi della riga piu' larga
CHECKSUM = 0xE9BCC000   # somma = somma * 31 + min_x * 1000 + max_x sulle 260 righe, modulo 2**32
K_SUM = 1670            # somma di min_x // 4 sulle 260 righe
TABLE_CRC32 = 0xF11852AB    # CRC-32 dei 130 valori, un byte l'uno

# Prima colonna visibile delle righe 0..129.
MIN_X = (
    113, 107, 102, 98, 94, 90, 87, 85, 82, 80,
    77, 75, 73, 71, 69, 67, 65, 64, 62, 60,
    59, 57, 56, 54, 53, 52, 50, 49, 48, 46,
    45, 44, 43, 42, 41, 40, 39, 38, 37, 36,
    35, 34, 33, 32, 31, 30, 29, 29, 28, 27,
    26, 26, 25, 24, 23, 23, 22, 21, 21, 20,
    19, 19, 18, 18, 17, 16, 16, 15, 15, 14,
    14, 13, 13, 12, 12, 11, 11, 10, 10, 10,
    9, 9, 8, 8, 8, 7, 7, 6, 6, 6,
    5, 5, 5, 5, 4, 4, 4, 4, 3, 3,
    3, 3, 2, 2, 2, 2, 2, 1, 1, 1,
    1, 1, 1, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
)


def min_x(y):
    """Prima colonna visibile della riga y (0..259)."""
    if not 0 <= y < SIDE:
        raise ValueError('riga %r fuori dallo schermo (0..%d)' % (y, SIDE - 1))
    return MIN_X[y if y < HALF else SIDE - 1 - y]


def max_x(y):
    """Ultima colonna visibile della riga y, compresa."""
    return SIDE - 1 - min_x(y)


def rows_inset(y0, y1):
    """Rientro comune alle righe [y0, y1): il piu' grande min_x fra loro. E' il gemello di round_rows_inset in
    round_geom.c, che pero' ritaglia le righe allo schermo: qui, come ovunque in questo file, fuori e' un errore."""
    if y0 >= y1:
        raise ValueError('nessuna riga fra %r e %r' % (y0, y1))
    return max(min_x(y) for y in range(y0, y1))


def x0(y):
    """Prima colonna memorizzata della riga y: min_x arrotondato in giu' a un multiplo di 4."""
    return min_x(y) & ~3


def stored_range(y):
    """Le colonne memorizzate della riga y come `range`: da x0(y) a 259 - x0(y) comprese."""
    a = x0(y)
    return range(a, SIDE - a)


def groups(y):
    """Gruppi da 4 pixel memorizzati per la riga y (9..65)."""
    return (SIDE - 2 * x0(y)) // 4


def row_bytes(y):
    """Byte della riga y dentro la foto raw6r (27..195)."""
    return 3 * groups(y)


def row_offset(y):
    """Byte che precedono la riga y dentro la foto; y = 260 da' la lunghezza della foto."""
    if not 0 <= y <= SIDE:
        raise ValueError('riga %r fuori dallo schermo (0..%d)' % (y, SIDE))
    return _OFFSETS[y]


def _offsets():
    out = [0]
    for y in range(SIDE):
        out.append(out[-1] + row_bytes(y))
    return tuple(out)


_OFFSETS = _offsets()


def formula_min_x(y):
    """Controprova: 130 - ceil(sqrt(16900 - (129 - q)^2)), q = min(y, 259 - y). Solo interi."""
    q = min(y, SIDE - 1 - y)
    n = 16900 - (129 - q) ** 2
    return 130 - (math.isqrt(n - 1) + 1)


def table_problems(table=MIN_X):
    """Tutti i controlli di §3 su una tabella di 130 valori. Lista di problemi in chiaro; vuota = tabella giusta.

    Rifa' i conti da `table`, senza passare dalle funzioni del modulo: vale anche per una copia (C, JS, log)."""
    table = list(table)
    if len(table) != HALF:
        return ['%d valori invece di %d' % (len(table), HALF)]
    if any(not isinstance(v, int) or not 0 <= v <= 113 for v in table):
        return ['un valore non e\' un intero fra 0 e 113']
    out = []

    def expect(what, got, want, fmt='%d'):
        if got != want:
            out.append(('%s: ' + fmt + ' invece di ' + fmt) % (what, got, want))

    expect('riga 0', table[0], 113)
    expect('riga 129', table[-1], 0)
    for y in range(1, HALF):
        if table[y] > table[y - 1]:
            out.append('riga %d: %d dopo %d, i valori devono essere non crescenti' % (y, table[y], table[y - 1]))
    rows = table + table[::-1]
    checksum = 0
    for v in rows:
        checksum = (checksum * 31 + v * 1000 + (SIDE - 1 - v)) & 0xFFFFFFFF
    stored = sum(SIDE - 2 * (v // 4 * 4) for v in rows)
    expect('pixel visibili', sum(SIDE - 2 * v for v in rows), VISIBLE)
    expect('pixel memorizzati', stored, STORED)
    expect('byte della foto', stored // 4 * 3, BYTES)
    expect('somma dei min_x // 4', sum(v // 4 for v in rows), K_SUM)
    expect('somma di controllo', checksum, CHECKSUM, '%08x')
    expect('CRC-32 della tabella', zlib.crc32(bytes(table)) & 0xFFFFFFFF, TABLE_CRC32, '%08x')
    for y, v in enumerate(rows):
        if v != formula_min_x(y):
            out.append('riga %d: %d, la formula da\' %d' % (y, v, formula_min_x(y)))
    return out


def selftest(verbose=True):
    """Autotest: 0 se tutto torna, 1 altrimenti."""
    done = []

    def check(what, ok):
        done.append(bool(ok))
        if not ok:
            print('round_geom: FALLITO %s' % what)

    problems = table_problems()
    check('tabella: ' + '; '.join(problems[:3]), not problems)
    check('costanti', SIDE == 2 * HALF and STORED == BYTES // 3 * 4 and MAX_GROUPS == SIDE // 4)

    # Le funzioni contro un conto fatto pixel per pixel.
    ys = range(SIDE)
    check('min_x: simmetria verticale', all(min_x(y) == min_x(SIDE - 1 - y) for y in ys))
    check('max_x: simmetria orizzontale', all(min_x(y) + max_x(y) == SIDE - 1 for y in ys))
    check('min_x: la riga e\' quella della tabella', [min_x(y) for y in range(HALF)] == list(MIN_X))
    check('riga 0', (min_x(0), max_x(0), x0(0), groups(0), row_bytes(0)) == (113, 146, 112, 9, 27))
    check('righe 113..146 intere, 112 e 147 no', [y for y in ys if min_x(y) == 0] == list(range(113, 147)))
    check('visibili', sum(max_x(y) - min_x(y) + 1 for y in ys) == VISIBLE)
    check('x0: multiplo di 4, al piu\' 3 pixel in piu\' per lato',
          all(x0(y) % 4 == 0 and 0 <= min_x(y) - x0(y) <= 3 for y in ys))
    check('stored_range: contiene i visibili, 4 pixel per gruppo',
          all(min_x(y) in stored_range(y) and max_x(y) in stored_range(y)
              and stored_range(y)[0] == x0(y) and stored_range(y)[-1] == SIDE - 1 - x0(y)
              and len(stored_range(y)) == 4 * groups(y) for y in ys))
    check('memorizzati', sum(len(stored_range(y)) for y in ys) == STORED)
    check('groups: fra 9 e %d' % MAX_GROUPS, (min(map(groups, ys)), max(map(groups, ys))) == (9, MAX_GROUPS))
    check('row_offset: inizio e fine', (row_offset(0), row_offset(1), row_offset(SIDE)) == (0, 27, BYTES))
    check('row_offset: passo', all(row_offset(y + 1) - row_offset(y) == row_bytes(y) for y in ys))

    # min_x scende e poi risale: il massimo sta a un estremo, come lo prende il C (round_rows_inset) senza scorrere le righe.
    check('rows_inset: agli estremi, su tutti gli intervalli',
          all(rows_inset(a, b) == max(min_x(a), min_x(b - 1)) for a in ys for b in range(a + 1, SIDE + 1)))
    check('rows_inset: tutto lo schermo, il centro', (rows_inset(0, SIDE), rows_inset(113, 147)) == (113, 0))

    # Fuori dallo schermo: errore, mai un'altra riga.
    for fn, bad in ((min_x, (-1, SIDE)), (max_x, (-1, SIDE)), (x0, (-1, SIDE)), (groups, (-1, SIDE)),
                    (row_bytes, (-1, SIDE)), (stored_range, (-1, SIDE)), (row_offset, (-1, SIDE + 1))):
        for y in bad:
            try:
                fn(y)
                ok = False
            except ValueError:
                ok = True
            check('%s(%d) deve alzare ValueError' % (fn.__name__, y), ok)
    for a, b in ((-1, 5), (250, SIDE + 1), (9, 9)):
        try:
            rows_inset(a, b)
            ok = False
        except ValueError:
            ok = True
        check('rows_inset(%d, %d) deve alzare ValueError' % (a, b), ok)

    # I controlli devono suonare: ogni valore spostato di uno, due righe scambiate, un valore in piu' o in meno.
    missed = []
    for i in range(HALF):
        for d in (-1, 1):
            t = list(MIN_X)
            t[i] += d
            if not table_problems(t):
                missed.append((i, d))
    check('valore sbagliato non visto: %r' % missed[:3], not missed)
    t = list(MIN_X)
    t[10], t[11] = t[11], t[10]
    check('righe scambiate non viste', table_problems(t))
    check('tabella corta o lunga non vista', table_problems(MIN_X[:-1]) and table_problems(MIN_X + (0,)))

    failed = done.count(False)
    if verbose or failed:
        print('round_geom: selftest %d ok, %d falliti (%d pixel visibili, %d byte, somma %08x)'
              % (len(done) - failed, failed, VISIBLE, BYTES, CHECKSUM))
    return 1 if failed else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        sys.exit(selftest())
    print('uso: python3 tools/round_geom.py --selftest', file=sys.stderr)
    sys.exit(2)
