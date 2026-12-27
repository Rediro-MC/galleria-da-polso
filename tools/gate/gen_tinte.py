#!/usr/bin/env python3
"""gen_tinte.py CARTELLA | --selftest — 12 foto a TINTA UNITA per i passi T di gate_round.sh (S22).

La riga `ink:` della build di prova chiama inchiostro ogni pixel diverso dalla foto che sta sotto: il conto e' esatto solo se
la foto e' di un colore solo e l'ora non lo usa. Percio': colori esatti della tavolozza Pebble (canali 0, 85, 170, 255: nessun
retino), tutti diversi (due foto uguali avrebbero lo stesso photo_id sul telefono finto), mai uno dei quattro colori del testo
e dei suoi contorni: bianco, nero, giallo pastello, blu Oxford. Meta' scure (ora bianca) e meta' chiare (ora nera).

Scrive tinta_00.png ... tinta_11.png, 260x260. Un file che c'e' gia' non si tocca. Solo libreria standard; l'autotest passa le
foto anche da photo_prep.py, se Pillow c'e'.
"""
import os
import struct
import subprocess
import sys
import tempfile
import zlib

sys.dont_write_bytecode = True
LATO = 260
TINTE = ((0, 0, 255), (255, 170, 0), (170, 0, 0), (0, 170, 255), (85, 0, 170), (170, 255, 0),
         (0, 85, 85), (255, 85, 170), (85, 85, 0), (170, 170, 255), (0, 85, 0), (170, 170, 170))
VIETATE = ((255, 255, 255), (0, 0, 0), (255, 255, 170), (0, 0, 85))


def png(rgb):
    def pezzo(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + pezzo(b'IHDR', struct.pack('>IIBBBBB', LATO, LATO, 8, 2, 0, 0, 0))
            + pezzo(b'IDAT', zlib.compress((b'\0' + bytes(rgb) * LATO) * LATO, 9)) + pezzo(b'IEND', b''))


def scrivi(cartella):
    os.makedirs(cartella, exist_ok=True)
    out = []
    for i, c in enumerate(TINTE):
        p = os.path.join(cartella, 'tinta_%02d.png' % i)
        if not os.path.exists(p):
            with open(p, 'wb') as f:
                f.write(png(c))
        out.append(p)
    return out


def selftest():
    prove = [('dodici tinte diverse', len(TINTE) == 12 == len(set(TINTE))),
             ('colori esatti della tavolozza', all(v in (0, 85, 170, 255) for c in TINTE for v in c)),
             ('nessun colore del testo', not set(TINTE) & set(VIETATE))]
    with tempfile.TemporaryDirectory() as d:
        ff = scrivi(d)
        prima = os.stat(ff[0]).st_mtime_ns
        prove.append(('un file che c\'e\' non si riscrive', scrivi(d) == ff and os.stat(ff[0]).st_mtime_ns == prima))
        try:
            import PIL                          # noqa: F401
        except ImportError:
            print('gen_tinte --selftest: Pillow non c\'e\': conversione in raw6r NON provata')
        else:
            tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photo_prep.py')
            r = subprocess.run([sys.executable, '-B', tool, '--formats', 'raw6r', '--emit-idx', '--out', d] + ff, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            ok = r.returncode == 0
            for f, c in zip(ff, TINTE):
                try:
                    with open(f[:-4] + '.ridx', 'rb') as h:
                        ok &= set(h.read()) == {c[0] // 85 << 4 | c[1] // 85 << 2 | c[2] // 85}
                except OSError:
                    ok = False
            prove.append(('dopo photo_prep.py un colore solo, quello giusto', ok))
    ko = [n for n, v in prove if not v]
    for n in ko:
        print('KO   ' + n)
    print('gen_tinte --selftest: %d prove, %d fallite' % (len(prove), len(ko)))
    return 1 if ko else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        sys.exit(selftest())
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print('\n'.join(scrivi(sys.argv[1])))
