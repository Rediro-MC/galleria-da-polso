#!/usr/bin/env python3
"""estrai_save.py — le foto dell'ultimo Salva della config page VERA, in file (S23, passi P e D di gate_round.sh).

  estrai_save.py SAVE.json OUTDIR [--n N] [--slot K,K,...] [--fmt F] [--thumb]
        SAVE.json = la risposta di GET /save.json del dev server, presa dopo il Salva e PRIMA di fermarlo. Scrive in OUTDIR
        slot<K>.raw6, .raw1 o .raw6r (il formato lo dice la voce): sono i byte che la pagina ha prodotto, cioe' gli attesi per
        `round_parse.py sync|log --album`. Di ogni foto controlla lunghezza, CRC-32 e photo_id. Un file vecchio dello stesso slot
        in un altro formato si toglie, perche' nessuno lo scambi per quello di adesso.
        --n = quante foto ci devono essere (senza: almeno una; con --n 0 un Salva senza foto nuove va bene), --slot = proprio in
        quegli slot, --fmt = tutte di quel formato, --thumb = ognuna con la sua miniatura JPEG.
        In fondo una riga `save: n= deleted= order= looks=`: il resto del Salva, da leggere.
  estrai_save.py --selftest

Una riga `ok …` o `KO …` per criterio; uscita 0 = tutto ok, 1 = almeno un KO (e allora le foto sbagliate non si scrivono),
2 = argomenti sbagliati. Solo libreria standard.
"""
import base64
import json
import os
import sys
import tempfile
import zlib

EXT = {1: ('raw6', 34200), 2: ('raw1', 3024), 3: ('raw6r', 40680)}
MAX_SLOTS = 12


def foto(p):
    """(slot, fmt, byte) di una voce di `photos`; ValueError con il motivo se non torna"""
    if not isinstance(p, dict):
        raise ValueError('voce non leggibile')
    slot, fmt = p.get('slot'), p.get('fmt')
    if type(slot) is not int or not 0 <= slot < MAX_SLOTS:
        raise ValueError('slot %r fuori posto' % (slot,))
    if type(fmt) is not int or fmt not in EXT:
        raise ValueError('slot %d: formato %r sconosciuto' % (slot, fmt))
    d = p.get('data')
    if not isinstance(d, str):
        raise ValueError('slot %d: niente dati (e\' uno stato del dev server, non un Salva della pagina?)' % slot)
    try:
        raw = base64.b64decode(d + '=' * (-len(d) % 4), altchars=b'-_', validate=True)
    except ValueError:                          # binascii.Error compreso
        raise ValueError('slot %d: base64url non leggibile' % slot)
    if len(raw) != EXT[fmt][1] or p.get('len') != len(raw):
        raise ValueError('slot %d: %d byte (len dice %r), il formato %d ne vuole %d' % (slot, len(raw), p.get('len'), fmt, EXT[fmt][1]))
    crc = zlib.crc32(raw) & 0xffffffff
    if p.get('crc') != crc:
        raise ValueError('slot %d: CRC %08x, la pagina ha scritto %r' % (slot, crc, p.get('crc')))
    if p.get('photo_id') != ((crc & 0x7fffffff) or 1):
        raise ValueError('slot %d: photo_id %r, dal CRC viene %d' % (slot, p.get('photo_id'), (crc & 0x7fffffff) or 1))
    return slot, fmt, raw


def corto(v):
    return json.dumps(v, separators=(',', ':'), ensure_ascii=True) if v is not None else '-'


def estrai(d, out, n=None, slots=None, fmt=None, thumb=False):
    """(righe, quanti KO); d = il JSON gia' letto"""
    righe, ko = [], 0

    def c(cond, what, det=''):
        nonlocal ko
        ko += not cond
        righe.append(('ok  ' if cond else 'KO  ') + what + ('' if cond or det == '' else ': %s' % (det,)))
        return cond

    if not c(isinstance(d, dict) and d.get('v') == 1 and not d.get('full') and isinstance(d.get('photos'), list), 'e\' un Salva della pagina',
             'e\' lo stato completo del dev server: nessun Salva arrivato' if isinstance(d, dict) and d.get('full') else 'forma non riconosciuta'):
        return righe, ko
    visti = []
    for p in d['photos']:
        try:
            slot, f, raw = foto(p)
        except ValueError as exc:
            c(False, 'foto', exc)
            continue
        if not c(slot not in visti, 'slot %d: una foto sola' % slot):
            continue
        visti.append(slot)
        if fmt is not None:
            c(f == fmt, 'slot %d: formato %d' % (slot, fmt), f)
        mini = p.get('thumb')
        if thumb:
            c(isinstance(mini, str) and mini.startswith('data:image/jpeg;base64,'), 'slot %d: miniatura JPEG' % slot, str(mini)[:40])
        os.makedirs(out, exist_ok=True)
        for ext, _ in EXT.values():
            v = os.path.join(out, 'slot%d.%s' % (slot, ext))
            if os.path.exists(v):
                os.unlink(v)
        with open(os.path.join(out, 'slot%d.%s' % (slot, EXT[f][0])), 'wb') as fh:
            fh.write(raw)
        righe.append('    slot=%d fmt=%d len=%d crc=%08x id=%d thumb=%d nome=%s'
                     % (slot, f, len(raw), p['crc'], p['photo_id'], len(mini or ''), corto(p.get('name'))))
    if n is None:
        c(bool(visti), 'almeno una foto nella risposta della pagina')
    else:
        c(len(d['photos']) == n, '%d foto nella risposta della pagina' % n, len(d['photos']))
    if slots is not None:
        c(sorted(visti) == sorted(slots), 'negli slot %s' % ','.join(map(str, sorted(slots))), ','.join(map(str, sorted(visti))) or 'nessuno')
    righe.append('    save: n=%d deleted=%s order=%s looks=%s' % (len(d['photos']), corto(d.get('deleted')), corto(d.get('order')), corto(d.get('looks'))))
    return righe, ko


def selftest():
    ko = tot = 0

    def t(cond, what):
        nonlocal ko, tot
        tot += 1
        if not cond:
            ko += 1
            print('KO   ' + what)

    def voce(slot, fmt, seme=1, **cambia):
        raw = bytes((i * 7 + seme) & 255 for i in range(EXT[fmt][1]))
        crc = zlib.crc32(raw)
        p = {'slot': slot, 'photo_id': (crc & 0x7fffffff) or 1, 'fmt': fmt, 'len': len(raw), 'crc': crc, 'name': 'c\u00ec o.png',
             'data': base64.urlsafe_b64encode(raw).decode().rstrip('='), 'thumb': 'data:image/jpeg;base64,AAAA'}
        p.update(cambia)
        return p, raw

    def save(*voci, **altro):
        d = {'v': 1, 'settings': {}, 'order': [0], 'deleted': [], 'photos': [v[0] for v in voci]}
        d.update(altro)
        return d
    with tempfile.TemporaryDirectory(prefix='estrai_save_') as tmp:
        a, b, r = voce(0, 1), voce(3, 2), voce(5, 3)
        righe, k = estrai(save(a, b, r), tmp, n=3, slots=[5, 0, 3], thumb=True)
        t(k == 0, 'tre formati: %s' % [x for x in righe if x.startswith('KO')])
        for (p, raw), nome in ((a, 'slot0.raw6'), (b, 'slot3.raw1'), (r, 'slot5.raw6r')):
            with open(os.path.join(tmp, nome), 'rb') as f:
                t(f.read() == raw, nome + ' uguale ai byte della pagina')
        t(all(all(ord(ch) < 128 for ch in x) for x in righe) and 'crc=%08x' % r[0]['crc'] in '\n'.join(righe), 'righe ASCII con il CRC')
        estrai(save(voce(0, 3)), tmp)
        t(sorted(os.listdir(tmp)) == ['slot0.raw6r', 'slot3.raw1', 'slot5.raw6r'], 'il file dello stesso slot in un altro formato se ne va')
        t([EXT[k][1] for k in (1, 2, 3)] == [34200, 3024, 40680], 'lunghezze dei tre formati')
        for d, opz, cosa in (
                (save(a), {'n': 2}, 'una foto in meno'), (save(a, b), {'n': 1}, 'una foto in piu\''), (save(), {}, 'nessuna foto'),
                (save(a), {'slots': [1]}, 'slot diverso'), (save(a), {'fmt': 3}, 'formato diverso'),
                (save(a, voce(0, 1, 2)), {'n': 2}, 'due foto nello stesso slot'),
                (save(voce(0, 1, thumb=None)), {'thumb': True}, 'senza miniatura'),
                (save(voce(0, 1, thumb='data:image/png;base64,AAAA')), {'thumb': True}, 'miniatura non JPEG'),
                (save(voce(0, 1, crc=1)), {}, 'CRC sbagliato'), (save(voce(0, 1, photo_id=9)), {}, 'photo_id sbagliato'),
                (save((dict(a[0], fmt=2),)), {}, 'formato e lunghezza che non tornano'), (save(voce(0, 1, len=5)), {}, 'len sbagliata'),
                (save((dict(a[0], fmt=4),)), {}, 'formato ignoto'), (save(voce(12, 1)), {}, 'slot ignoto'), (save(voce(True, 1)), {}, 'slot booleano'),
                (save(voce(0, 1, data=a[0]['data'][:-9] + '+/+/+/+/+')), {}, 'alfabeto del base64 normale'),
                (save(voce(0, 1, data='!' + a[0]['data'])), {}, 'un carattere in piu\' che base64 ignorerebbe'),
                (save(voce(0, 1, data=None)), {}, 'senza dati'), (save((7, b'')), {}, 'voce che non e\' un oggetto'),
                (save(a, full=True), {}, 'stato completo del dev server'), (save(a, v=2), {}, 'versione ignota'), ([], {}, 'non e\' un oggetto')):
            t(estrai(d, tmp, **opz)[1] > 0, 'deve dare KO: ' + cosa)
        sub = os.path.join(tmp, 'x')
        t(estrai(save(voce(0, 1, crc=1)), sub)[1] > 0 and not os.path.exists(sub), 'una foto sbagliata non si scrive')
        righe, k = estrai(save(deleted=[1], looks=[{'slot': 0}]), tmp, n=0)
        t(k == 0 and righe[-1] == '    save: n=0 deleted=[1] order=[0] looks=[{"slot":0}]', 'un Salva senza foto, con --n 0: ' + righe[-1])
        f = os.path.join(tmp, 's.json')
        with open(f, 'w', encoding='utf-8') as fh:
            json.dump(save(a), fh)
        fuori, sys.stdout = sys.stdout, open(os.devnull, 'w')
        try:
            esiti = [main(x) for x in ([f, tmp, '--n', '1', '--slot', '0', '--fmt', '1', '--thumb'], [f, tmp, '--n', '2'], [f], [f, tmp, '--boh'],
                                       [f, tmp, '--n'], [f, tmp, '--slot', 'x'], [f + 'no', tmp], [__file__, tmp])]
        finally:
            sys.stdout.close()
            sys.stdout = fuori
        t(esiti == [0, 1, 2, 2, 2, 2, 1, 1], 'codici di uscita %s' % esiti)
    print('estrai_save --selftest: %d ok, %d falliti' % (tot - ko, ko))
    return 1 if ko else 0


def main(argv):
    if argv == ['--selftest']:
        return selftest()
    pos, opz, k = [], {}, 0
    try:
        while k < len(argv):
            a = argv[k]
            k += 1
            if a == '--thumb':
                opz['thumb'] = True
            elif a in ('--n', '--fmt', '--slot'):
                v = [int(x) for x in argv[k].split(',')]
                k += 1
                if a != '--slot' and len(v) != 1:
                    raise ValueError
                opz['slots' if a == '--slot' else a[2:]] = v if a == '--slot' else v[0]
            elif a.startswith('--'):
                raise ValueError
            else:
                pos.append(a)
        src, out = pos
    except (IndexError, ValueError):
        print(__doc__)
        return 2
    try:
        with open(src, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError) as exc:
        print('KO  %s non leggibile come JSON: %s' % (src, str(exc)[:120]))
        return 1
    righe, ko = estrai(d, out, **opz)
    print('\n'.join(righe))
    return 1 if ko else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
