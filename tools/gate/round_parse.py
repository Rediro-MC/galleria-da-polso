#!/usr/bin/env python3
"""round_parse.py — criteri del gate del Pebble Round 2 (gate_round.sh, S21): l'oracolo dei pixel sta QUI, fuori dal C.

  round_parse.py attesi FOTO.raw6r... [--fascia Y+H]...
        le righe `rnd:` che la build di prova (GALLERIA_DEBUG_ROUND=1) deve scrivere per ogni foto; senza --fascia le
        fasce delle tre disposizioni e quelle con la Quick View.
  round_parse.py log LOG [--demo FOTO...] [--album FOTO...] [--vuole tab=1,res=2,F=2,B=2,luma=2]
                     [--fasce Y+H,...] [--guasto] [--fw X.Y.Z]
        ogni riga `rnd:` del log dell'orologio contro gli attesi. --demo = le foto demo (src=r, slot 255); --album = le
        foto dell'orologio IN ORDINE DI SLOT (src=p: la foto K-esima dev'essere nello slot K). --vuole = quante ne
        servono: tab esatte, res/F/B foto DIVERSE (caricate / viste intere / viste nella fascia). Senza --vuole basta
        una riga di ogni tipo. Dopo ogni foto caricata ci vuole il suo disegno intero (`fb F`). --fasce = le fasce che
        si devono vedere (`fb B`), ognuna almeno una volta e nessun'altra. --guasto = build con GALLERIA_DEBUG_ROUND=2: ogni controllo che comprende un punto
        alterato apposta DEVE dire bad diverso da 0, nel punto giusto. --fw = firmware atteso nella riga `watch: fw`.
        Anche ogni riga `luma(...)` (colore dell'ora) contro il conto fatto dal file, con le impostazioni di serie: pixel
        guardati, percentuali, media, bianco o nero (isteresi compresa), alone. --vuole luma=N = N foto diverse giudicate; con
        --fasce, anche in ognuna di quelle fasce.
  round_parse.py sync LOG N [--slot K,K,...] [--album FOTO...]
        N foto raw6r arrivate intere: 40.680 B in 10 messaggi, nessun errore da nessuna delle due parti. --slot = proprio
        in quegli slot; --album (in ordine di slot) = il telefono ha mandato proprio quei file.
  round_parse.py album LOG N [--scosse M]
        dopo un riavvio: record letto dal persist con N foto, nessuna ritrasmessa, CRC giusti. --scosse M = M cambi da
        emu-tap: tutte le N foto viste e `heap shake` costante dal terzo cambio (vuole GALLERIA_DEBUG_HEAP=1).
  round_parse.py compatta LOG [--vuole]
        compattazione del file persist: non lascia righe di log, si riconosce dal tempo delle conferme (`chunk off=… ack
        N ms`, orologio del PC). C'e' se in una foto la piu' lenta supera la mediana di almeno 150 ms e ne e' almeno 2,5
        volte. Con --vuole, se non c'e' e' un KO. Durante il RIEMPIMENTO dell'album salti uguali sono crescite del file.
  round_parse.py scatto FOTO.raw6r SCATTO.png Y0 Y1
        nelle righe Y0..Y1 dello scatto (260x260, con o senza --no-correction) si vede proprio quella foto: a ogni colore
        della foto corrisponde un solo colore dello scatto, e viceversa. Righe senza ora e senza riquadri.
  round_parse.py --selftest

Le soglie di heap di gabbro stanno con le altre: looks_parse.py soglie CORSA gabbro (tabella SOGLIE).
Una riga `ok …` o `KO …` per criterio, `    …` per i numeri; uscita 0 = tutto ok, 1 = almeno un KO, 2 = argomenti sbagliati.
Solo libreria standard e tools/round_geom.py (la maschera del cerchio e il formato raw6r).
"""
import contextlib
import io
import os
import re
import statistics
import struct
import sys
import tempfile
import zlib

sys.dont_write_bytecode = True          # importato dal repo: niente __pycache__ in tools/ ne' in tools/gate
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from flows_parse import facts                               # noqa: E402
from looks_parse import BAD, Esito, events, watch_lines     # noqa: E402  (stesse letture e stesse parole d'errore)
try:
    import round_geom as RG                                 # noqa: E402
    from photo_prep import LUM_SUN                          # noqa: E402  (calcolata li' dai colori del pannello, non copiata dal C)
except ImportError:
    RG = LUM_SUN = None

LATO = 260
BYTES, VISIBILI, SOMMA = 40680, 53560, 0xe9bcc000
MESSAGGI = 10               # 40.680 B in blocchi da 4.096
CHUNK = 159                 # chiavi persist da 256 B
# compattazione: la conferma piu' lenta contro la mediana della foto. Nei log di emulatore di emery che ci sono (nov.-dic. 2026)
# le pause sono almeno 160 ms sopra e 2,7 volte; le altre foto al piu' 112 ms sopra (con mediana 405) oppure 2,1 volte
SALTO, SALTO_MS = 2.5, 150
RIGA_TAB = 'rnd: tab fmt=5 vis=%d sum=%08x len=%d at=-1 bad=0' % (VISIBILI, SOMMA, BYTES)
# le fasce di ui_time.c su gabbro (geometria del Time 2 fino al blocco 3): solo per `attesi`; `log` legge quelle del log
FASCE = ((0, 106, 'Ora in alto'), (118, 142, 'Ora grande'), (154, 106, 'Ora in basso'), (0, 81, 'Ora grande, Quick View'),
         (55, 106, 'Ora in basso, Quick View'))
# GALLERIA_DEBUG_ROUND=2 (ui_photo_rnd.c, prv_draw_rows): questi pixel escono con il colore ^ GUASTO
GUASTI, GUASTO = ((130, 60), (130, 200)), 0x15

RE_RES = re.compile(r'^rnd: res slot=(\d+) src=(\w) len=(\d+) crc=([0-9a-f]{8}) bad=(\d+)$')
RE_FB = re.compile(r'^rnd: fb ([FB]) y=(\d+)\+(\d+) vis=(\d+) crc=([0-9a-f]{8}) alfa=(\d+) at=(-?\d+),(-?\d+) bad=(\d+)$')
RE_LUMA = re.compile(r'^luma\((\w+)\): m=(\d+) b=(\d+)\+(\d+) h=(\d+) ph=(\d) w=(\d) ')
# la regola di luma.h, riscritta: ostile al bianco sopra 77, al nero sotto 25; a parita' decide la media; per cambiare
# colore sulla stessa foto servono 10 punti; alone dal 15 %
L_BIANCO, L_NERO, L_MEZZO, L_ISTERESI, L_ALONE = 77, 25, 46, 10, 15
RE_ACK = re.compile(r'\[sync\] chunk off=(\d+) n=\d+ ack (\d+) ms')


class Foto(object):
    """un file raw6r: CRC del file e, per un intervallo di righe, quello che `rnd: fb` deve dire"""

    def __init__(self, dati, nome='?', geom=None):
        g = geom or RG
        if len(dati) != BYTES:
            raise ValueError('%s: %d byte, una foto raw6r ne ha %d' % (nome, len(dati), BYTES))
        self.nome = nome
        self.crc = zlib.crc32(dati) & 0xffffffff
        self.righe = []                 # indici a 6 bit dei soli pixel visibili, riga per riga
        self.min_x = []
        for y in range(LATO):
            off, n, a, x0 = g.row_offset(y), g.row_bytes(y), g.min_x(y), g.x0(y)
            r = bytearray()
            for k in range(off, off + n, 3):
                b0, b1, b2 = dati[k], dati[k + 1], dati[k + 2]
                r += bytes((b0 >> 2, (b0 & 3) << 4 | b1 >> 4, (b1 & 15) << 2 | b2 >> 6, b2 & 63))
            self.righe.append(bytes(r[a - x0:len(r) - (a - x0)]))
            self.min_x.append(a)

    def fb(self, y0, h, guasto=False):
        """(vis, crc, at, bad) di `rnd: fb` per le righe [y0, y0 + h)"""
        vis, crc, bad = 0, 0, []
        for y in range(y0, y0 + h):
            r = self.righe[y]
            for gx, gy in GUASTI if guasto else ():
                if gy == y:
                    r = bytearray(r)
                    r[gx - self.min_x[y]] ^= GUASTO
                    bad.append((gx, gy))
            vis += len(r)
            crc = zlib.crc32(bytes(r), crc)
        return vis, crc & 0xffffffff, bad[0] if bad else (-1, -1), len(bad)

    def riga_fb(self, y0, h, guasto=False):
        vis, crc, at, bad = self.fb(y0, h, guasto)
        return 'rnd: fb %s y=%d+%d vis=%d crc=%08x alfa=0 at=%d,%d bad=%d' % ('F' if h == LATO else 'B', y0, h, vis, crc, at[0], at[1], bad)

    def luma(self, y0, h, prima=None, lum=None):
        """(bianco, 'w=… halo=…') della riga luma( per le righe [y0, y0 + h): una riga su due, colonne pari, solo i pixel
        visibili. prima = colore dell'ora prima di questa decisione (None = a freddo, foto nuova)"""
        lum = lum or LUM_SUN
        v = [lum[i] for y in range(y0, min(LATO, y0 + h), 2) for i in self.righe[y][self.min_x[y] & 1::2]]
        ostili_b, ostili_n = 100 * sum(a > L_BIANCO for a in v) // len(v), 100 * sum(a < L_NERO for a in v) // len(v)
        media = sum(v) // len(v)
        w = ostili_b < ostili_n if ostili_b != ostili_n else media < L_MEZZO
        if prima is not None and w != prima and abs(ostili_b - ostili_n) < L_ISTERESI:
            w = prima
        bad = ostili_b if w else ostili_n
        return w, 'w=%d bad=%d(%d/%d) mean=%d fg=%s halo=%d' % (w, bad, ostili_b, ostili_n, media, 'ff' if w else 'c0', bad >= L_ALONE)


def leggi_foto(path, geom=None):
    with open(path, 'rb') as f:
        return Foto(f.read(), os.path.basename(path), geom)


def errori(e, msgs):
    """errori e avvisi dell'orologio fuori dalle righe rnd:, che si giudicano una per una"""
    bad = [m for m in msgs if BAD.search(m) and not m.startswith('rnd: ')]
    e.c(not bad, 'nessun altro errore, avviso o App fault', ' | '.join(bad[:5]))


def log(text, demo=(), album=(), vuole=None, guasto=False, fw=None, fasce=None):
    e = Esito()
    msgs = watch_lines(text)
    n = sum(1 for m in msgs if m.startswith('heap main: '))
    e.c(n == 1, 'un solo avvio nel log', '%d righe `heap main`' % n)
    if fw:
        w = next((m for m in msgs if m.startswith('watch: fw ')), 'riga assente')
        e.c(w.startswith('watch: fw %s ' % fw.lstrip('v')), 'firmware %s' % fw, w)
    viste = {'tab': 0, 'res': set(), 'F': set(), 'B': set(), 'luma': set()}
    cur, suona, muti = None, 0, 0               # cur = la foto residente secondo l'ultima riga rnd: res
    viste_y, attesa, nude = set(), None, []     # fasce giuste viste; foto caricata che aspetta il disegno intero; mai disegnate
    luma_y, bianco = set(), None                # fasce con una riga luma( giusta; colore dell'ora in quel momento
    for m in msgs:
        a = RE_LUMA.match(m)
        if m.startswith('luma('):
            if not a or cur is None:
                e.c(False, m, 'riga luma( non riconosciuta' if not a else 'nessuna foto riconosciuta prima di questa riga')
                continue
            yb, hb, h = (int(a.group(k)) for k in (3, 4, 5))
            # «Ora grande»: il colore si decide su tutto lo schermo, altrimenti sulla fascia; a freddo tranne che a un cambio
            # della sola fascia (Quick View) o dello stile
            bianco, coda = cur.luma(0 if h == LATO else yb, h, bianco if a.group(1) in ('band', 'style') else None)
            want = 'luma(%s): m=%s b=%d+%d h=%d ph=1 %s' % (a.group(1), a.group(2), yb, hb, h, coda)
            e.c(m == want, m, 'atteso ' + want)
            if m == want:
                viste['luma'].add(cur.crc)
                luma_y.add((yb, hb))
            continue
        if not m.startswith('rnd: '):
            continue
        if m.startswith('rnd: tab '):
            viste['tab'] += 1
            e.c(m == RIGA_TAB, m, 'atteso ' + RIGA_TAB)
            continue
        a = RE_RES.match(m)
        if a:
            nude += [attesa] if attesa else []
            slot, crc = int(a.group(1)), int(a.group(4), 16)
            if a.group(2) == 'r':
                cur = next((f for f in demo if f.crc == crc), None) if slot == 255 else None
                want = 'slot=255, len=%d, bad=0 e crc fra %s' % (BYTES, ', '.join('%08x (%s)' % (f.crc, f.nome) for f in demo) or '(nessuna --demo)')
            else:
                f = album[slot] if slot < len(album) else None
                cur = f if f and f.crc == crc else None
                want = 'crc=%08x (%s), len=%d, bad=0' % (f.crc, f.nome, BYTES) if f else 'nessuna foto attesa in quello slot (--album)'
            buona = cur is not None and int(a.group(3)) == BYTES and a.group(5) == '0'
            e.c(buona, m + (' = %s' % cur.nome if buona else ''), want)
            attesa = m if buona else None
            if buona:
                viste['res'].add(crc)
            continue
        a = RE_FB.match(m)
        if not a:
            e.c(False, m, 'riga rnd: non riconosciuta')
            continue
        y0, h = int(a.group(2)), int(a.group(3))
        if a.group(1) == 'F':
            attesa = None
        if (y0, h) != (0, LATO) if a.group(1) == 'F' else not (h > 0 and y0 + h <= LATO):
            e.c(False, m, 'righe sbagliate')
            continue
        if cur is None:
            e.c(False, m, 'nessuna foto riconosciuta prima di questo disegno')
            continue
        # la lettera F/B dipende da chi ha disegnato, non dalle righe: si confronta il resto
        want = 'rnd: fb %s %s' % (a.group(1), cur.riga_fb(y0, h, guasto).split(' ', 3)[3])
        e.c(m == want, m, 'atteso ' + want)
        if m == want:
            viste[a.group(1)].add(cur.crc)
            if a.group(1) == 'B':
                viste_y.add((y0, h))
        if guasto and cur.fb(y0, h, True)[3]:
            suona, muti = suona + (a.group(9) != '0'), muti + (a.group(9) == '0')
    if guasto:
        e.c(suona > 0 and muti == 0, 'guasto voluto: l\'allarme suona (%d controlli su %d)' % (suona, suona + muti), 'ALLARME MUTO')
    conti = dict((k, v if k == 'tab' else len(v)) for k, v in viste.items())
    for k, nome in (('tab', 'confronto della tabella con la maschera del firmware'), ('res', 'foto diverse caricate'),
                    ('F', 'foto diverse controllate intere'), ('B', 'foto diverse controllate nella fascia'), ('luma', 'foto diverse con il colore dell\'ora ricalcolato')):
        q = (vuole or {}).get(k, 0 if vuole or k == 'luma' else 1)
        if k == 'tab' and q:
            e.c(conti[k] == q, '%s: %d (ne serve %d)' % (nome, conti[k], q))
        elif q:
            e.c(conti[k] >= q, '%s: %d (ne servono almeno %d)' % (nome, conti[k], q))
    nude += [attesa] if attesa else []
    e.c(not nude, 'ogni foto caricata e\' stata disegnata per intero', ' | '.join(nude))
    if fasce is not None:
        e.c(viste_y == set(fasce), 'fasce viste: %s' % ' '.join('%d+%d' % x for x in sorted(viste_y)),
            'attese ' + ' '.join('%d+%d' % x for x in sorted(set(fasce))))
        if (vuole or {}).get('luma'):
            e.c(luma_y == set(fasce), 'fasce con il colore ricalcolato: %s' % ' '.join('%d+%d' % x for x in sorted(luma_y)),
                'attese ' + ' '.join('%d+%d' % x for x in sorted(set(fasce))))
    errori(e, msgs)
    return e


def sync(path, n, slots=None, album=()):
    e = Esito()
    d = facts(path)
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    e.c(d['install'] == 'ok', 'installazione confermata')
    e.c(d['n_begin'] == n, '%d foto mandate' % n, d['n_begin'])
    ok = [] if d['ok'] == '-' else [tuple(map(int, x.split(':'))) for x in d['ok'].split(',')]
    e.c(len(ok) == n and len(set(x[0] for x in ok)) == n and all(x[1:] == (BYTES, MESSAGGI) for x in ok),
        '%d foto arrivate, %d B in %d messaggi ciascuna' % (n, BYTES, MESSAGGI), d['ok'])
    if slots is not None:
        e.c(sorted(x[0] for x in ok) == sorted(slots), 'negli slot %s' % ','.join(map(str, sorted(slots))), d['ok_slots'])
    fine = [tuple(map(int, x.split(':'))) for x in d['w_end'].split(',')] if d['w_end'] != '-' else []
    e.c(len(fine) == n and all(x[1:] == (0, MESSAGGI) for x in fine), '%d righe `sync: end` con c=0 n=%d' % (n, MESSAGGI), d['w_end'])
    e.c(d['failed'] == '-' and '"photosFailed":0' in d['fine'] and '"error"' not in d['fine'], 'nessuna foto fallita', '%s %s' % (d['failed'], d['fine']))
    e.c(d['w_err'] == 0, 'nessun errore dell\'orologio', d['w_err_txt'])
    e.c(d['err_pkjs'] == 0, 'nessun errore del telefono', d['err_pkjs_txt'])
    if album:
        man = re.findall(r'\[sync\] foto \d+/\d+: slot (\d+) id \S+ fmt (\d+) len (\d+) crc 0x([0-9a-f]+)', text)
        bad = [x for x in man if int(x[0]) >= len(album) or (x[1], x[2]) != ('3', str(BYTES)) or int(x[3], 16) != album[int(x[0])].crc]
        e.c(len(man) == n and not bad, 'il telefono ha mandato proprio quei file (fmt 3, CRC-32 di %d foto)' % n, bad or '%d righe `foto k/n`' % len(man))
    e.righe.append('    ms per foto (telefono): %s; heap dell\'orologio a fine foto: %s'
                   % (d['ok_ms'], ','.join(sorted(set(re.findall(r'sync: end s=.* heap (\d+)', text)))) or '-'))
    return e


def album_letto(path, n, scosse=None):
    e = Esito()
    d = facts(path)
    with open(path, encoding='utf-8', errors='replace') as f:
        msgs = watch_lines(f.read())
    errori(e, msgs)
    e.c(d['w_storage'] == 'manifest=persist,valid=%d' % n, 'record letto dal file con %d foto' % n, d['w_storage'])
    e.c(d['n_begin'] == 0, 'nessuna foto ritrasmessa', d['n_begin'])
    letti = [re.match(r'photo: slot (\d+) persist crc (\w+) (\d+) ch ', m) for m in msgs]
    letti = [a.groups() for a in letti if a]
    e.c(bool(letti) and all(x[1:] == ('ok', str(CHUNK)) for x in letti), 'foto lette dal persist: %d, CRC ok, %d chunk' % (len(letti), CHUNK), letti)
    if scosse is None:
        return e
    sh = [x for x in events(msgs) if x['why'] == 'shake']
    e.c(len(sh) == scosse, '%d cambi da scossa' % scosse, len(sh))
    slot = [x['slot'] for x in sh]
    e.c(len(set(slot)) == n, 'viste tutte le %d foto' % n, slot)
    free = [x['free'] for x in sh]
    e.c(len(free) > 2 and None not in free and len(set(free[2:])) == 1, 'heap shake costante dal terzo cambio (free=%s)'
        % '/'.join(sorted(set(map(str, free[2:])))), free)
    return e


def compatta(text, vuole=False):
    e = Esito()
    foto = []                       # [slot, [(off, ms)...]]
    for riga in text.splitlines():
        a = re.search(r'\[sync\] PHOTO_BEGIN slot (\d+)', riga)
        if a:
            foto.append((int(a.group(1)), []))
        a = RE_ACK.search(riga)
        if a and foto:
            foto[-1][1].append((int(a.group(1)), int(a.group(2))))
    foto = [f for f in foto if f[1]]
    e.c(bool(foto), 'conferme dei blocchi nel log: %d foto' % len(foto))
    salti = []
    for i, (slot, ack) in enumerate(foto):
        med = statistics.median(ms for _, ms in ack)
        alti = [off for off, ms in ack if ms >= SALTO * med and ms - med >= SALTO_MS]
        if alti:
            salti.append(i)
        e.righe.append('    foto %d (slot %d): mediana %d ms, massimo %d (x%.1f)%s  %s'
                       % (i + 1, slot, med, max(ms for _, ms in ack), max(ms for _, ms in ack) / float(med or 1),
                          ', SALTO a off=%s' % ','.join(map(str, alti)) if alti else '', ' '.join(str(ms) for _, ms in ack)))
    if salti or vuole:
        e.c(bool(salti), 'pausa del file persist (almeno %d ms oltre la mediana e %.1f volte) alla foto %s; foto intere scritte dopo: %d'
            % (SALTO_MS, SALTO, ','.join(str(i + 1) for i in salti) or '-', len(foto) - 1 - salti[-1] if salti else 0), 'NON VISTA')
    return e


def leggi_png(path):
    """(larghezza, altezza, canali, righe) di un PNG a 8 bit RGB o RGBA non interlacciato, come quelli di `pebble screenshot`"""
    with open(path, 'rb') as f:
        dati = f.read()
    if dati[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('%s non e\' un PNG' % path)
    pos, idat, testa = 8, b'', None
    while pos + 8 <= len(dati):
        n, tipo = struct.unpack('>I4s', dati[pos:pos + 8])
        if tipo == b'IHDR':
            testa = struct.unpack('>IIBBBBB', dati[pos + 8:pos + 8 + n])
        elif tipo == b'IDAT':
            idat += dati[pos + 8:pos + 8 + n]
        pos += 12 + n
    w, h, bit, tipo, _, _, interl = testa
    if bit != 8 or tipo not in (2, 6) or interl:
        raise ValueError('%s: PNG non RGB/RGBA a 8 bit' % path)
    c = 3 if tipo == 2 else 4
    raw, passo, prima, righe = zlib.decompress(idat), w * c, bytearray(w * c), []
    for y in range(h):
        filtro = raw[y * (passo + 1)]
        r = bytearray(raw[y * (passo + 1) + 1:(y + 1) * (passo + 1)])
        for i in range(passo if filtro else 0):
            a, b, d = r[i - c] if i >= c else 0, prima[i], prima[i - c] if i >= c else 0
            if filtro == 4:
                pa, pb, pc = abs(b - d), abs(a - d), abs(a + b - 2 * d)
                a = a if pa <= pb and pa <= pc else b if pb <= pc else d
            r[i] = (r[i] + (a if filtro in (1, 4) else b if filtro == 2 else (a + b) // 2)) & 255
        righe.append(bytes(r))
        prima = r
    return w, h, c, righe


def scatto(foto, png, y0, y1):
    e = Esito()
    w, h, c, righe = png
    e.c((w, h) == (LATO, LATO), 'scatto %dx%d' % (LATO, LATO), '%dx%d' % (w, h))
    if e.ko:
        return e
    avanti, indietro, n, rotti = {}, {}, 0, []
    for y in range(y0, y1 + 1):
        for i, idx in enumerate(foto.righe[y]):
            p = righe[y][(foto.min_x[y] + i) * c:(foto.min_x[y] + i + 1) * c]
            if c == 4 and p[3] == 0:            # il tool ritaglia con una maschera sua, piu' stretta
                continue
            n += 1
            if avanti.setdefault(idx, p[:3]) != p[:3] or indietro.setdefault(p[:3], idx) != idx:
                rotti.append((foto.min_x[y] + i, y))
    e.c(n > 0 and not rotti, 'righe %d-%d: si vede %s (%d pixel, %d colori)' % (y0, y1, foto.nome, n, len(avanti)),
        '%d pixel di un altro colore, il primo a %s' % (len(rotti), rotti[0] if rotti else '-'))
    e.c(len(avanti) > 1, 'piu\' di un colore: la prova vale', len(avanti))
    return e


def attesi(foto, fasce):
    out = [RIGA_TAB]
    for f in foto:
        out += ['%s:' % f.nome, '  rnd: res slot=255 src=r len=%d crc=%08x bad=0' % (BYTES, f.crc), '  ' + f.riga_fb(0, LATO)]
        out += ['  %s%s' % (f.riga_fb(y, h), '   (%s)' % nome if nome else '') for y, h, nome in fasce]
    return out


# ---------------------------------------------------------------- autotest
# Copia della tabella di docs/design/galleria-s21-round2.md §3, usata SOLO qui: controlla quella di tools/round_geom.py e, se
# il modulo manca, tiene in piedi l'autotest (che lo dice). Lo stesso per LUM_T, la luminosita' dei 64 colori.
_COPIA = ('113 107 102 98 94 90 87 85 82 80 77 75 73 71 69 67 65 64 62 60 59 57 56 54 53 52 50 49 48 46 45 44 43 42 41 40 39 38 37 36 '
          '35 34 33 32 31 30 29 29 28 27 26 26 25 24 23 23 22 21 21 20 19 19 18 18 17 16 16 15 15 14 14 13 13 12 12 11 11 10 10 10 '
          '9 9 8 8 8 7 7 6 6 6 5 5 5 5 4 4 4 4 3 3 3 3 2 2 2 2 2 1 1 1 1 1 1' + ' 0' * 17)


LUM_T = (0, 3, 15, 36, 14, 18, 28, 49, 65, 69, 80, 100, 160, 165, 175, 195, 5, 8, 19, 39, 20, 23, 34, 54, 71, 74, 85, 105, 167, 170, 181, 201,
         25, 28, 39, 59, 39, 42, 53, 73, 90, 94, 104, 125, 185, 189, 201, 219, 60, 62, 74, 94, 74, 77, 87, 108, 125, 129, 140, 160, 218, 223, 234, 255)


class _Geom(object):
    T = [int(v) for v in _COPIA.split()]

    @classmethod
    def min_x(cls, y):
        return cls.T[min(y, LATO - 1 - y)]

    @classmethod
    def x0(cls, y):
        return cls.min_x(y) // 4 * 4

    @classmethod
    def row_bytes(cls, y):
        return (LATO - 2 * cls.x0(y)) // 4 * 3

    @classmethod
    def row_offset(cls, y):
        return sum(cls.row_bytes(j) for j in range(y))


def _foto(seme, nome):
    """foto sintetica: indici da un generatore lineare, impacchettati come nella specifica §3. (Foto, byte, indici 260x260)"""
    x, idx = seme, []
    for _ in range(LATO * LATO):
        x = (x * 1103515245 + 12345) & 0x7fffffff
        idx.append(x >> 16 & 63)
    b = bytearray()
    for y in range(LATO):
        for k in range(_Geom.x0(y), LATO - _Geom.x0(y), 4):
            p = idx[y * LATO + k:y * LATO + k + 4]
            b += bytes((p[0] << 2 | p[1] >> 4, (p[1] & 15) << 4 | p[2] >> 2, (p[2] & 3) << 6 | p[3]))
    return Foto(bytes(b), nome, _Geom), bytes(b), idx


def _png(righe, c, filtro=0):
    """PNG minimo; filtro 0 (nessuno) o 2 (riga sopra)"""
    raw, prima = b'', bytes(len(righe[0]))
    for r in righe:
        raw += bytes([filtro]) + (r if not filtro else bytes((p - q) & 255 for p, q in zip(r, prima)))
        prima = r

    def pezzo(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return (b'\x89PNG\r\n\x1a\n' + pezzo(b'IHDR', struct.pack('>IIBBBBB', len(righe[0]) // c, len(righe), 8, 2 if c == 3 else 6, 0, 0, 0))
            + pezzo(b'IDAT', zlib.compress(raw)) + pezzo(b'IEND', b''))


def selftest():
    ko = tot = 0

    def t(cond, what):
        nonlocal ko, tot
        tot += 1
        if not cond:
            ko += 1
            print('KO   ' + what)
    # --- geometria: la copia supera i controlli di §3, e round_geom.py dice lo stesso
    s = 0
    for y in range(LATO):
        s = (s * 31 + _Geom.min_x(y) * 1000 + LATO - 1 - _Geom.min_x(y)) & 0xffffffff
    t(len(_Geom.T) == 130 and s == SOMMA and _Geom.row_offset(LATO) == BYTES and
      sum(LATO - 2 * _Geom.min_x(y) for y in range(LATO)) == VISIBILI, 'copia della tabella di §3')
    if RG is None:
        print('round_parse --selftest: tools/round_geom.py non c\'e\', uso la copia locale della tabella')
    else:
        t(all(getattr(RG, f)(y) == getattr(_Geom, f)(y) for y in range(LATO) for f in ('min_x', 'x0', 'row_bytes', 'row_offset')),
          'round_geom.py uguale alla copia')
    A, dati, idx = _foto(1, 'a.raw6r')
    B, dati_b, idx_b = _foto(2, 'b.raw6r')
    # --- attesi: contro un conto fatto senza impacchettare
    vis = b''.join(bytes(idx[y * LATO + _Geom.min_x(y):(y + 1) * LATO - _Geom.min_x(y)]) for y in range(LATO))
    t(A.fb(0, LATO) == (VISIBILI, zlib.crc32(vis) & 0xffffffff, (-1, -1), 0), 'fb F contro gli indici non impacchettati')
    t(A.fb(118, 142)[0] == 29900 and A.fb(0, 81)[0] == 14298 and A.fb(55, 106)[0] == 26454, 'pixel visibili delle fasce viste in emulatore')
    t(A.fb(0, 106, True)[2:] == ((130, 60), 1) and A.fb(0, LATO, True)[2:] == ((130, 60), 2) and A.fb(154, 106, True)[2:] == ((130, 200), 1)
      and A.fb(61, 100, True) == A.fb(61, 100), 'guasto voluto: conto e punto')
    t(A.fb(0, LATO, True)[1] != A.fb(0, LATO)[1], 'guasto voluto: il CRC cambia')
    try:
        Foto(dati[:-1], 'corta', _Geom)
        t(False, 'file corto accettato')
    except ValueError:
        t(True, '')
    t(sum('rnd: fb B' in r for r in attesi([A, B], FASCE)) == 10 and attesi([A], ())[2].endswith('crc=%08x bad=0' % A.crc), 'attesi')

    # --- log: due demo, riga per riga
    def riga(m, f='ui_photo_rnd.c:315'):
        return '[11:10:05] %s> %s\n' % (f, m)

    def res(f, slot=255, src='r'):
        return riga('rnd: res slot=%d src=%s len=40680 crc=%08x bad=0' % (slot, src, f.crc))
    testa = riga('heap main: used=24 free=99980', 'main.c:16') + riga('watch: fw 4.48.3 model=12', 'main.c:91')
    base = (testa + res(A) + riga(RIGA_TAB) + riga(A.riga_fb(0, LATO)) + riga('heap after first render: used=1 free=2', 'ui_time.c:948')
            + riga(A.riga_fb(0, 106)) + res(B) + riga(B.riga_fb(0, LATO)) + riga(B.riga_fb(0, 106)) + riga(B.riga_fb(55, 106)))
    V = {'tab': 1, 'res': 2, 'F': 2, 'B': 2}
    t(log(base, [A, B], vuole=V).ko == 0, 'log buono')
    t(log(base, [A, B], vuole=V, fw='v4.48.3').ko == 0 and log(base, [A, B], vuole=V, fw='4.44.3').ko == 1, 'log: firmware')
    t(log(base, [A, B]).ko == 0, 'log buono, senza --vuole')
    for da, a, n, nome in (
            ('at=-1 bad=0', 'at=12 bad=2', 1, 'tabella diversa in due righe'),
            ('fmt=5', 'fmt=1', 1, 'framebuffer di un altro formato'),
            ('sum=e9bcc000', 'sum=e9bcc001', 1, 'somma della maschera'),
            ('crc=%08x alfa' % A.fb(0, LATO)[1], 'crc=00000000 alfa', 2, 'pixel diversi con bad=0 (il C d\'accordo con se\' stesso)'),
            ('alfa=0', 'alfa=3', 2, 'pixel non opachi'),
            ('vis=53560 crc', 'vis=53096 crc', 2, 'pixel visibili'),
            ('y=55+106', 'y=200+106', 1, 'fascia fuori dallo schermo'),
            ('fb F y=0+260', 'fb F y=0+259', 2, 'disegno intero non intero'),
            ('fb F y=0+260', 'fb F y=0+300', 2, 'disegno intero oltre lo schermo'),
            ('slot=255', 'slot=3', 6, 'demo in uno slot dell\'album'),
            ('crc=%08x bad' % B.crc, 'crc=%08x bad' % (B.crc ^ 1), 7, 'foto sconosciuta: e niente dopo e\' controllabile')):
        t(log(base.replace(da, a, 1), [A, B], vuole=V).ko == n, 'log guasto: %s (%d)' % (nome, log(base.replace(da, a, 1), [A, B], vuole=V).ko))
    t(log(base, [A], vuole=V).ko > 0, 'log: foto non data fra gli attesi')
    t(log(base.replace(res(B), ''), [A, B], vuole=V).ko > 0, 'log: disegnata una foto diversa da quella caricata')
    t(log(base + riga('rnd: fb F y=0+260 framebuffer NULL bad=1'), [A, B], vuole=V).ko == 1, 'log: framebuffer NULL')
    t(log(base + riga('photo: round alloc failed (photo=1 strip=0 free=9)'), [A, B], vuole=V).ko == 1, 'log: un errore dell\'app')
    t(log(base + '[1:1:1] main.c:1> App fault! {x}\n', [A, B], vuole=V).ko == 1, 'log: App fault')
    t(log(base + testa, [A, B], vuole=V).ko == 1, 'log: riavvio')
    t(log(testa, [A, B], vuole=V).ko == 4 and log(testa, [A, B]).ko == 4 and log('', [A, B]).ko == 5, 'log: nessuna riga rnd:')
    t(log(base.replace(riga(B.riga_fb(0, 106)), '').replace(riga(B.riga_fb(55, 106)), ''), [A, B], vuole=V).ko == 1, 'log: una fascia mai controllata')
    t(log(base.replace(riga(RIGA_TAB), riga(RIGA_TAB) * 2), [A, B], vuole=V).ko == 1, 'log: tabella due volte')
    # album: slot e CRC devono andare insieme
    alb = testa + res(B, 1, 'p') + riga(RIGA_TAB) + riga(B.riga_fb(0, LATO)) + res(A, 0, 'p') + riga(A.riga_fb(0, LATO)) + riga(A.riga_fb(0, 106))
    t(log(alb, album=[A, B], vuole={'tab': 1, 'res': 2, 'F': 2, 'B': 1}).ko == 0, 'album buono')
    r = log(testa + res(B, 1, 'p') + res(A, 0, 'p') + riga(A.riga_fb(0, LATO)), album=[A, A], vuole={'res': 1})
    t(r.ko == 1 and r.righe[1].startswith('KO  rnd: res slot=1 '), 'album: CRC di un\'altra foto')
    t(log(alb, album=[B, A], vuole={'tab': 1}).ko > 0 and log(alb, album=[A], vuole={'tab': 1}).ko > 0, 'album: foto nello slot sbagliato')
    # ogni foto caricata va disegnata intera, anche se la stessa foto e' gia' stata vista intera prima
    r = log(base + res(A) + riga(A.riga_fb(0, 106)) + res(B) + riga(B.riga_fb(0, LATO)), [A, B], vuole=V)
    t(r.ko == 1 and any('KO  ogni foto caricata' in x and '%08x' % A.crc in x for x in r.righe), 'log: foto ricaricata e mai disegnata intera')
    t(log(base + res(A), [A, B], vuole=V).ko == 1, 'log: ultima foto caricata e mai disegnata')
    # fasce: tutte quelle attese, nessun'altra, e solo se il contenuto e' giusto
    f3 = [(0, 106), (55, 106)]
    t(log(base, [A, B], vuole=V, fasce=f3).ko == 0, 'fasce: quelle attese')
    t(log(base, [A, B], vuole=V, fasce=f3[:1]).ko == 1, 'fasce: una in piu\'')
    t(log(base, [A, B], vuole=V, fasce=f3 + [(0, 81)]).ko == 1, 'fasce: una mai vista')
    t(log(base.replace(riga(B.riga_fb(55, 106)), riga(A.riga_fb(55, 106))), [A, B], fasce=f3).ko == 2,
      'fasce: una vista ma sbagliata non conta')
    # --- colore dell'ora: conto rifatto qui dagli indici non impacchettati, poi i casi limite della regola su foto a due colori
    def conto(ix, y0, h):
        v = [ix[y * LATO + x] for y in range(y0, y0 + h, 2) for x in range(0, LATO, 2) if _Geom.min_x(y) <= x < LATO - _Geom.min_x(y)]
        return len(v), 100 * sum(LUM_T[i] > 77 for i in v) // len(v), 100 * sum(LUM_T[i] < 25 for i in v) // len(v), sum(LUM_T[i] for i in v) // len(v)
    t(LUM_SUN is None or tuple(LUM_SUN) == LUM_T, 'luminosita\' dei 64 colori uguale alla copia')
    for f, ix in ((A, idx), (B, idx_b)):
        for y0, h in ((0, 106), (0, LATO), (154, 106), (55, 106), (0, 81)):
            n, b, k, media = conto(ix, y0, h)
            t(' bad=%d(%d/%d) mean=%d ' % (max(b, k) if b == k else min(b, k), b, k, media) in f.luma(y0, h, None, LUM_T)[1], 'luma: conto %d+%d' % (y0, h))

    def due(pct, c1, c2, resto=0x15):
        """foto finta: nelle righe 114-145, visibili per intero, c1 in circa pct pixel guardati su 100 e c2 negli altri;
        nelle colonne dispari, che non contano, `resto`"""
        f = Foto(dati, 'due', _Geom)
        k = 0
        for y in range(114, 146, 2):
            q = bytearray([resto]) * LATO
            for x in range(0, LATO, 2):
                q[x] = c1 if k % 100 < pct else c2
                k += 1
            f.righe[y] = bytes(q)
        return f
    # luminosita': 0x3f 255 (ostile al bianco), 0x00 0 (ostile al nero), 0x24 39 e 0x26 53 (a nessuno dei due)
    for pct, c1, c2, prima, coda, nome in (
            (14, 0x3f, 0x00, None, 'w=1 bad=14(14/85) mean=36 fg=ff halo=0', '14 %: niente alone'),
            (15, 0x3f, 0x00, None, 'w=1 bad=15(15/84) mean=38 fg=ff halo=1', '15 %: alone'),
            (30, 0x3f, 0x24, None, 'w=0 bad=0(30/0) mean=104 fg=c0 halo=0', 'ora nera'),
            (45, 0x26, 0x24, None, 'w=1 bad=0(0/0) mean=45 fg=ff halo=0', 'parita\': decide la media, bianco'),
            (55, 0x26, 0x24, None, 'w=0 bad=0(0/0) mean=46 fg=c0 halo=0', 'parita\': decide la media, nero'),
            (9, 0x3f, 0x24, True, 'w=1 bad=9(9/0) mean=58 fg=ff halo=0', 'isteresi: 9 punti non bastano'),
            (11, 0x3f, 0x24, True, 'w=0 bad=0(11/0) mean=62 fg=c0 halo=0', 'isteresi: 11 punti bastano')):
        got = due(pct, c1, c2).luma(114, 32, prima, LUM_T)[1]
        t(got == coda, 'luma: %s (%s)' % (nome, got))

    def lu(f, y0, h, why='photo', prima=None, tutto=False):
        return riga('luma(%s): m=1 b=%d+%d h=%d ph=1 %s' % (why, y0, h, LATO if tutto else h, f.luma(0 if tutto else y0, LATO if tutto else h, prima, LUM_T)[1]), 'ui_time.c:991')
    if LUM_SUN is not None:
        VL = dict(V, luma=2)
        cl = (testa + res(A) + lu(A, 0, 106) + riga(RIGA_TAB) + riga(A.riga_fb(0, LATO)) + riga(A.riga_fb(0, 106)) + res(B) + lu(B, 0, 106)
              + riga(B.riga_fb(0, LATO)) + riga(B.riga_fb(0, 106)) + lu(B, 55, 106, 'band', B.luma(0, 106, None, LUM_T)[0]) + riga(B.riga_fb(55, 106)))
        t(log(cl, [A, B], vuole=VL, fasce=f3).ko == 0, 'luma: log buono')
        t(log(base, [A, B], vuole=VL).ko == 1 and log(base, [A, B], vuole=VL, fasce=f3).ko == 2, 'luma: nessuna riga')
        t(log(cl.replace(lu(B, 0, 106), ''), [A, B], vuole=dict(V, luma=1), fasce=f3).ko == 0, 'luma: una foto sola basta se ne serve una')
        t(log(cl.replace(lu(B, 55, 106, 'band', B.luma(0, 106, None, LUM_T)[0]), ''), [A, B], vuole=VL, fasce=f3).ko == 1, 'luma: una fascia senza colore')
        t(log(testa + res(A) + lu(A, 118, 142, tutto=True) + riga(RIGA_TAB) + riga(A.riga_fb(0, LATO)) + riga(A.riga_fb(118, 142)), [A]).ko == 0, 'luma: «Ora grande» su tutto lo schermo')
        for da, a in ((' ph=1 ', ' ph=0 '), ('w=1', 'w=0') if ' w=1 ' in lu(A, 0, 106) else ('w=0', 'w=1'), ('mean=', 'mean=1'), ('halo=1', 'halo=0'), ('fg=', 'fg=a'), ('bad=', 'bad=1')):
            x = lu(A, 0, 106).replace(da, a, 1)
            t(x != lu(A, 0, 106) and log(cl.replace(lu(A, 0, 106), x), [A, B], vuole=V).ko == 1, 'luma guasta: %s' % a)
        t(log(cl.replace(lu(A, 0, 106), lu(B, 0, 106)), [A, B], vuole=V).ko == 1, 'luma: quella di un\'altra foto')
        t(log(cl.replace('luma(photo): m=1', 'luma(photo): boh', 1), [A, B], vuole=V).ko == 1, 'luma: riga non riconosciuta')
        # isteresi: nera la fascia di prima (ora bianca), la seconda al 9 %: a freddo l'ora sarebbe nera, a un cambio di fascia resta bianca
        C = due(9, 0x3f, 0x24)
        C.righe[0:32] = [bytes(len(q)) for q in C.righe[0:32]]
        for why, ko_c in (('band', 0), ('style', 0), ('photo', 1), ('look', 1)):
            t(log(testa + res(C) + lu(C, 0, 32) + lu(C, 114, 32, why, True), [C], vuole={'luma': 1}).ko == 1 + ko_c, 'luma: isteresi con luma(%s)' % why)
        t(log(cl + lu(B, 0, 81), [A, B], vuole=VL, fasce=f3).ko == 1, 'luma: una fascia in piu\'')
        t(log(testa + lu(A, 0, 106) + cl[len(testa):], [A, B], vuole=V).ko == 1, 'luma: prima di ogni foto')
    # --- guasto voluto (GALLERIA_DEBUG_ROUND=2): l'allarme deve suonare, e il giudice normale deve dirlo
    g = testa + res(A) + riga(RIGA_TAB) + riga(A.riga_fb(0, LATO, True)) + riga(A.riga_fb(118, 142, True))
    t(log(g, [A], guasto=True).ko == 0, 'guasto voluto: visto')
    t(log(g, [A]).ko == 4, 'guasto voluto: per il giudice normale e\' un KO (%d)' % log(g, [A]).ko)
    muto = testa + res(A) + riga(RIGA_TAB) + riga(A.riga_fb(0, LATO)) + riga(A.riga_fb(0, 106))
    r = log(muto, [A], guasto=True)
    t(r.ko > 0 and any('ALLARME MUTO' in x for x in r.righe), 'guasto voluto: allarme muto')
    r = log(g.replace('at=130,200 bad=1', 'at=130,200 bad=0'), [A], guasto=True)
    t(r.ko > 0 and any('1 controlli su 2): ALLARME MUTO' in x for x in r.righe), 'guasto voluto: un controllo muto su due')
    t(any('ALLARME MUTO' in x for x in log(testa + res(A) + riga(RIGA_TAB) + riga(A.riga_fb(61, 100)), [A], guasto=True).righe),
      'guasto voluto: nessun controllo sui punti alterati')

    # --- sync, album riletto, compattazione
    with tempfile.TemporaryDirectory() as d:
        def scrivi(txt):
            p = os.path.join(d, 'x.log')
            with open(p, 'w', encoding='utf-8') as f:
                f.write(txt)
            return p

        def pk(m):
            return '[11:10:05] pkjs> [sync] %s\n' % m

        def giro(slots, lento=None, ms=600, base=95):
            x = 'App install succeeded.\n' + testa
            for j, k in enumerate(slots):
                f = (A, B)[k % 2]
                x += pk('foto %d/%d: slot %d id 0x1 fmt 3 len 40680 crc 0x%08x' % (j + 1, len(slots), k, f.crc))
                x += pk('PHOTO_BEGIN slot %d offset 0' % k)
                for i in range(10):
                    x += pk('chunk off=%d n=%d ack %d ms' % (i * 4096, 3816 if i == 9 else 4096, ms if (j, i) == lento else 20 if i == 9 else base + i))
                x += riga('sync: end s=%d c=0 n=10 commit 2 photo 900 ch max 40 avg 20 heap 43000' % k, 'sync.c:389')
                x += pk('foto slot %d OK: 40680 B in 10 messaggi, 1000 ms' % k)
            return x + pk('fine: {"photosOk":%d,"photosFailed":0,"settings":null,"order":"OK","deletes":[],"photoCodes":[]}' % len(slots))
        buono = giro([0, 1, 2, 3])
        alb4 = [A, B, A, B]
        t(sync(scrivi(buono), 4, [0, 1, 2, 3], alb4).ko == 0, 'sync buona')
        t(sync(scrivi(buono), 12).ko == 3, 'sync: foto in meno')
        t(sync(scrivi(buono.replace('App install succeeded.', '')), 4).ko == 1, 'sync: installazione non confermata')
        t(sync(scrivi(buono), 4, [4, 5, 6, 7]).ko == 1, 'sync: slot sbagliati')
        t(sync(scrivi(buono), 4, None, [A, A, A, A]).ko == 1, 'sync: file sbagliati')
        t(sync(scrivi(buono.replace('fmt 3', 'fmt 1', 1)), 4, None, alb4).ko == 1, 'sync: formato sbagliato')
        t(sync(scrivi(buono.replace('c=0 n=10', 'c=3 n=10', 1)), 4).ko == 1, 'sync: esito dell\'orologio')
        t(sync(scrivi(buono.replace('40680 B in 10', '40680 B in 11', 1)), 4).ko == 1, 'sync: un messaggio in piu\'')
        t(sync(scrivi(buono + pk('payload non valido: fmt 3')), 4).ko == 1, 'sync: errore del telefono')
        t(sync(scrivi(buono + riga('storage: write slot 1 chunk 2 -> -3')), 4).ko == 1, 'sync: errore dell\'orologio')
        t(sync(scrivi(buono.replace('"photosFailed":0', '"photosFailed":1')), 4).ko == 1, 'sync: riepilogo con una foto fallita')
        t(compatta(buono).ko == 0 and compatta(buono, True).ko == 1, 'compattazione: non vista, voluta o no')
        c = compatta(giro([0, 1, 2, 3], (2, 7)), True)
        t(c.ko == 0 and 'alla foto 3; foto intere scritte dopo: 1' in c.righe[-1] and 'SALTO a off=28672' in c.righe[3], 'compattazione alla terza foto')
        for ms, b, n in ((249, 95, 1), (250, 95, 0), (1000, 400, 1), (1020, 400, 0)):      # mediane 99,5 e 404,5: ai due lati di SALTO_MS e di SALTO
            t(compatta(giro([0, 1], (1, 3), ms, b), True).ko == n, 'compattazione: %d ms con blocchi da circa %d' % (ms, b))
        t(compatta('', True).ko == 2 and compatta(testa).ko == 1, 'compattazione: nessuna conferma')

        def riletto(slots, free=lambda i: 42000, crc='ok 159', valid=12):
            x = 'App install succeeded.\n' + testa + riga('storage: quota=1048576 album=1 schema=2 manifest=persist valid=%d' % valid, 'storage.c:352')
            x += riga('photo: slot 5 persist crc ok 159 ch 9 ms heap 1/2')
            for i, k in enumerate(slots):
                x += riga('photo: slot %d persist crc %s ch 9 ms heap 1/2' % (k, crc)) + riga('luma(photo): m=1')
                x += riga('rot(shake): t=1 int=30 ord=0 shk=1 slot=%d demo=255 valid=12 bad=0' % k) + riga('heap shake: used=1 free=%d' % free(i))
            return x
        giro12 = [(6 + i) % 12 for i in range(12)]
        t(album_letto(scrivi(riletto(giro12)), 12, 12).ko == 0, 'album riletto')
        t(album_letto(scrivi(riletto([])), 12).ko == 0 and album_letto(scrivi(riletto([])), 12, 12).ko == 3, 'album riletto, senza scosse')
        t(album_letto(scrivi(riletto(giro12, lambda i: 44000 if i < 2 else 42000)), 12, 12).ko == 0, 'album: i primi due cambi possono differire')
        t(album_letto(scrivi(riletto(giro12, lambda i: 42000 - 8 * i)), 12, 12).ko == 1, 'album: heap che cala')
        t(album_letto(scrivi(riletto(giro12[:11] + [6])), 12, 12).ko == 1, 'album: una foto mai vista')
        t(album_letto(scrivi(riletto(giro12, crc='ok 158')), 12, 12).ko == 1, 'album: chunk')
        t(album_letto(scrivi(riletto(giro12, crc='MISMATCH 159')), 12, 12).ko == 2, 'album: CRC sbagliato')
        t(album_letto(scrivi(riletto([], valid=11)), 12).ko == 1, 'album: una foto in meno nel record')
        t(album_letto(scrivi(riletto([]) + pk('PHOTO_BEGIN slot 0 offset 0')), 12).ko == 1, 'album: foto ritrasmessa')

        # --- scatto: colori corretti = una funzione qualunque, uno a uno; angoli trasparenti
        def immagine(filtro=0, col=lambda i: (i * 4, 255 - i, i), tocca=None, c=4):
            rr = []
            for y in range(LATO):
                r = b''
                for x in range(LATO):
                    dentro = _Geom.min_x(y) + 1 <= x < LATO - 1 - _Geom.min_x(y)
                    p = b'\0\0\0' if c == 4 and not dentro else bytes(col(idx[y * LATO + x])) if (x, y) != tocca else b'\1\2\3'
                    r += p + (bytes([255 if dentro else 0]) if c == 4 else b'')
                rr.append(r)
            p = os.path.join(d, 'x.png')
            with open(p, 'wb') as f:
                f.write(_png(rr, c, filtro))
            return leggi_png(p)
        t(scatto(A, immagine(), 220, 259).ko == 0 and scatto(A, immagine(2, c=3), 220, 259).ko == 0, 'scatto buono')
        t(scatto(B, immagine(), 220, 259).ko == 1, 'scatto: un\'altra foto')
        t(scatto(A, immagine(tocca=(130, 230)), 220, 259).ko == 1 and scatto(A, immagine(tocca=(130, 210)), 220, 259).ko == 0, 'scatto: un pixel')
        t(scatto(A, immagine(), 0, 20).ko == 0, 'scatto: gli angoli trasparenti (neri) non contano')
        t(scatto(A, immagine(col=lambda i: (0, 0, 0)), 220, 259).ko == 1, 'scatto: tutto nero')
        t(scatto(Foto(bytes(BYTES), 'nera', _Geom), immagine(col=lambda i: (0, 0, 0)), 220, 259).ko == 1, 'scatto: con un colore solo la prova non vale')
        t(scatto(A, (200, 228, 3, []), 0, 1).ko == 1, 'scatto: dimensioni')

        # --- riga di comando: gate_round.sh guarda solo il codice d'uscita, quindi ogni opzione deve poterlo cambiare
        def file(nome, txt):
            p = os.path.join(d, nome)
            with open(p, 'wb') as f:
                f.write(txt if isinstance(txt, bytes) else txt.encode('utf-8'))
            return p
        fa, fb, b_ = file('a.raw6r', dati), file('b.raw6r', dati_b), file('buono.log', base)
        g_, s_, r_ = file('guasto.log', g), file('sync.log', buono), file('album.log', riletto(giro12))
        q, png = ['--vuole', 'tab=1,res=2,F=2,B=2'], os.path.join(d, 'x.png')
        immagine()
        prove = [(0, ['compatta', s_]), (1, ['compatta', s_, '--vuole']), (1, ['compatta', os.path.join(d, 'non_c_e')]),
                 (0, ['album', r_, '12']), (0, ['album', r_, '12', '--scosse', '12']), (1, ['album', r_, '12', '--scosse', '11']), (1, ['album', r_, '11']),
                 (2, []), (2, ['boh']), (2, ['album', r_]), (2, ['compatta', s_, '--boh'])]
        if RG is not None:                      # senza il modulo questi comandi escono con 2
            prove += [(0, ['log', b_, '--demo', fa, fb] + q), (1, ['log', b_, '--demo', fa] + q), (1, ['log', b_, '--demo', fa, fb, '--vuole', 'res=3']), (1, ['log', b_, '--demo', fa, fb, '--vuole', 'luma=1']),
                      (0, ['log', b_, '--demo', fa, fb, '--fw', '4.48.3']), (1, ['log', b_, '--demo', fa, fb, '--fw', '4.44.3']),
                      (0, ['log', b_, '--demo', fa, fb, '--fasce', '0+106,55+106']), (1, ['log', b_, '--demo', fa, fb, '--fasce', '0+106']),
                      (1, ['log', g_, '--demo', fa]), (0, ['log', g_, '--demo', fa, '--guasto']), (1, ['log', b_, '--demo', fa, fb, '--guasto']),
                      (2, ['log', b_]), (2, ['log', b_, '--demo', fa, '--vuole', 'boh=1']), (2, ['log', b_, '--demo', fa, '--fasce', '106']),
                      (0, ['log', file('alb.log', alb), '--album', fa, fb]), (1, ['log', file('alb.log', alb), '--album', fb, fa]),
                      (0, ['sync', s_, '4', '--slot', '0,1,2,3', '--album', fa, fb, fa, fb]), (1, ['sync', s_, '4', '--slot', '0,1,2,4']),
                      (1, ['sync', s_, '4', '--album', fa, fa, fa, fa]), (1, ['sync', s_, '3']),
                      (0, ['scatto', fa, png, '220', '259']), (1, ['scatto', fb, png, '220', '259']), (2, ['scatto', fa, png, '259', '220']),
                      (0, ['attesi', fa]), (2, ['attesi', fa, '--fascia', '200+100'])]
        for want, args in prove:
            with contextlib.redirect_stdout(io.StringIO()):
                got = main(args)
            t(got == want, 'riga di comando: uscita %s, attesa %d: %s' % (got, want, ' '.join(map(os.path.basename, args))))
    print('round_parse --selftest: %d prove, %d fallite' % (tot, ko))
    return 1 if ko else 0


def main(argv):
    if argv == ['--selftest']:
        return selftest()

    def rd(p):
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read()

    def opzioni(args, **tipi):
        """(posizionali, {opzione: valori}); tipi: 0 = nessun valore, 1 = uno, '+' = uno o piu', '*' = opzione ripetibile"""
        pos, out, k = [], {}, 0
        while k < len(args):
            a = args[k]
            k += 1
            if not a.startswith('--'):
                pos.append(a)
                continue
            q = tipi[a[2:]]                 # KeyError = opzione sconosciuta
            v = []
            while k < len(args) and not args[k].startswith('--') and (q == '+' or len(v) < (0 if q == 0 else 1)):
                v.append(args[k])
                k += 1
            if q != 0 and not v:
                raise ValueError
            out[a[2:]] = True if q == 0 else out.get(a[2:], []) + v if q in ('+', '*') else v[0]
        return pos, out
    try:
        cmd = argv[0]
        if cmd not in ('compatta', 'album') and RG is None:
            print('KO  manca tools/round_geom.py: senza la maschera del cerchio non c\'e\' oracolo')
            return 2
        if cmd == 'attesi':
            pos, o = opzioni(argv[1:], fascia='*')
            fasce = [(int(f.split('+')[0]), int(f.split('+')[1]), '') for f in o.get('fascia', [])] or FASCE
            if not pos or any(y < 0 or h < 1 or y + h > LATO for y, h, _ in fasce):
                raise ValueError
            print('\n'.join(attesi([leggi_foto(p) for p in pos], fasce)))
            return 0
        if cmd == 'log':
            pos, o = opzioni(argv[1:], demo='+', album='+', vuole=1, guasto=0, fw=1, fasce=1)
            vuole = dict((k, int(v)) for k, v in (x.split('=') for x in o['vuole'].split(','))) if 'vuole' in o else None
            if len(pos) != 1 or set(vuole or ()) - {'tab', 'res', 'F', 'B', 'luma'} or not (o.get('demo') or o.get('album')):
                raise ValueError
            fasce = [tuple(int(v) for v in x.split('+')) for x in o['fasce'].split(',')] if 'fasce' in o else None
            if any(len(x) != 2 for x in fasce or ()):
                raise ValueError
            e = log(rd(pos[0]), [leggi_foto(p) for p in o.get('demo', [])], [leggi_foto(p) for p in o.get('album', [])], vuole,
                    'guasto' in o, o.get('fw'), fasce)
        elif cmd == 'sync':
            pos, o = opzioni(argv[1:], slot=1, album='+')
            e = sync(pos[0], int(pos[1]), [int(k) for k in o['slot'].split(',')] if 'slot' in o else None,
                     [leggi_foto(p) for p in o.get('album', [])])
        elif cmd == 'album':
            pos, o = opzioni(argv[1:], scosse=1)
            e = album_letto(pos[0], int(pos[1]), int(o['scosse']) if 'scosse' in o else None)
        elif cmd == 'compatta':
            pos, o = opzioni(argv[1:], vuole=0)
            e = compatta(rd(pos[0]), 'vuole' in o)
        elif cmd == 'scatto':
            pos, o = opzioni(argv[1:])
            y0, y1 = int(pos[2]), int(pos[3])
            if len(pos) != 4 or not 0 <= y0 <= y1 < LATO:
                raise ValueError
            e = scatto(leggi_foto(pos[0]), leggi_png(pos[1]), y0, y1)
        else:
            raise IndexError
    except OSError as exc:
        print('KO  file non leggibile: %s' % exc)
        return 1
    except (IndexError, KeyError, ValueError) as exc:
        print(__doc__ if not str(exc) or isinstance(exc, (IndexError, KeyError)) else 'round_parse.py: %s' % exc)
        return 2
    print('\n'.join(e.righe))
    return 1 if e.ko else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
