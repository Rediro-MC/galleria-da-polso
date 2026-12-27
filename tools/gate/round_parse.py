#!/usr/bin/env python3
"""round_parse.py — criteri del gate del Pebble Round 2 (gate_round.sh, S21): l'oracolo dei pixel sta QUI, fuori dal C.

  round_parse.py attesi FOTO.raw6r... [--fascia Y+H]...
        le righe `rnd:` che la build di prova (GALLERIA_DEBUG_ROUND=1) deve scrivere per ogni foto; senza --fascia le
        fasce delle tre disposizioni e quelle con la Quick View.
  round_parse.py log LOG [--demo FOTO...] [--album FOTO...] [--vuole tab=1,res=2,F=2,B=2,luma=2]
                     [--fasce Y+H,...] [--guasto] [--fw X.Y.Z]
        ogni riga `rnd:` del log dell'orologio contro gli attesi. --demo = le foto demo (src=r, slot 255); --album = le
        foto dell'orologio IN ORDINE DI SLOT (src=p: la foto K-esima dev'essere nello slot K), oppure K=FILE, con lo slot
        scritto davanti: gli slot non nominati devono restare vuoti (S23; vale anche per sync). --vuole = quante ne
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

  Ora dentro il cerchio (S22, docs/design/galleria-s22-round2-ora.md §3.8 e §4.3), righe `geo:` e `ink:` delle build di prova:
  round_parse.py ink LOG [--min 6] [--looks JSON] [--vuole K=V,K=V...]... [--sync N] [--guasto]
        ogni disegno: blocco `geo:` completo (`geo: end n=` torna, cifre = ora), `bad=0`, margine dal bordo almeno --min e uguale
        a quello rifatto qui dal punto `at=`, inchiostro dentro la fascia e, con la Quick View, sopra il riquadro. --vuole =
        uno stato che si deve vedere (campi: %s);
        ripetibile. Con --looks (la stessa JSON del dev server) ogni stato e' preteso per OGNI aspetto, colore a parte. --sync N =
        il contatore di sync si e' visto per N foto e poi e' sparito. --guasto = build con GALLERIA_DEBUG_GEOM=2: OGNI
        disegno, in ogni disposizione e con ogni font, DEVE dare bad diverso da 0 o un margine sotto la soglia; --vuole e --looks
        valgono anche qui (dicono in quali stati l'allarme si e' provato).
  round_parse.py geo LOG --host PROGRAMMA [--ctx K=V,K=V...]... [--da RIGA] [--guasto]
        ogni blocco `geo:` uguale a quello del programma host (`make -C apps/galleria/test geo-round`: lo stesso C, compilato su
        PC). Ora, formato, disposizione, font, stile, Quick View, dimensione del testo, batteria e Bluetooth si leggono dal log;
        --ctx dice il resto (steps, date, lang, lz, outline, sync = quante foto; anche batt, charging, bt per forzarli). Con piu'
        --ctx un blocco deve tornare con uno di loro, e ognuno deve servire. --da = giudica dalla riga RIGA del log in poi, piu' il
        blocco in vigore in quel punto (prima, passi e data non sono ancora quelli dati). --guasto = almeno un blocco diverso.
  round_parse.py robust LOG (--n N | --io N) [--to M] [--oltre (--almeno K | --come LOG0)]
        build GALLERIA_DEBUG_CHK=2 con la N-esima creazione (o chiamata di I/O) negata: `FAIL n=N` nel log, nessun NULLCHK, nessun
        App fault, un avvio solo; il primo disegno c'e', tranne quando sono negati finestra o layer. Le righe CHK devono andare
        da 1 in su senza buchi: con una riga persa il log non prova niente. --oltre = la riga FAIL puo' mancare, ma solo se le
        righe CHK dicono che le creazioni sono state meno di N e almeno K, oppure almeno quante nel log LOG0 della corsa senza
        guasti della stessa piattaforma: un log tronco sembrerebbe «oltre l'ultima».
  round_parse.py uguali LOG1 LOG2 [--vuole K=V,...]...
        stesse righe `geo:` e `ink:` per ogni stato visto in tutti e due (due firmware, stessa build).
  round_parse.py stato LOG
        l'ultimo disegno: nome per lo scatto e pixel d'inchiostro, p.es. `l0_f2_s3_2008h_q0 6117`.
  round_parse.py tinta SCATTO.png [--min 6] [--righe Y0-Y1] [--n N]   |   tinta --elenco FILE [--min 6]
        scatto su una foto a TINTA UNITA: sfondo = il colore piu' frequente, tutto il resto e' inchiostro e deve avere margine
        almeno --min (la formula del C). --n = quanti pixel ne ha contati l'orologio. FILE: una riga `SCATTO Y0 Y1 N|-` per scatto.
        Limiti: il tool ritaglia lo scatto sul cerchio ideale, quindi un pixel gia' fuori non si vede; con la Quick View aperta si
        guardano le righe 0-160; non dice QUALE elemento.
  round_parse.py pfs FLASH.bin [--min N]
        filesystem dell'orologio finto (qemu_spi_flash.bin, sola lettura): pagine libere, in uso e perse. In emulatore lo spazio dei
        file cancellati non torna (README.md, «Il filesystem dell'emulatore si riempie»): KO con meno di N pagine libere (di serie %d).
  round_parse.py --selftest

Le soglie di heap di gabbro stanno con le altre: looks_parse.py soglie CORSA gabbro (tabella SOGLIE).
Una riga `ok …` o `KO …` per criterio, `    …` per i numeri; uscita 0 = tutto ok, 1 = almeno un KO, 2 = argomenti sbagliati.
Solo libreria standard e tools/round_geom.py (la maschera del cerchio e il formato raw6r).
"""
import contextlib
import io
import json
import math
import os
import re
import statistics
import struct
import subprocess
import sys
import tempfile
import zlib

sys.dont_write_bytecode = True          # importato dal repo: niente __pycache__ in tools/ ne' in tools/gate
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from flows_parse import facts                               # noqa: E402
from looks_parse import BAD, RE_LINE, Esito, events, watch_lines     # noqa: E402  (stesse letture e stesse parole d'errore)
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
# le fasce di ui_time_rnd.h (S22/D248), con il testo grande in fondo: solo per `attesi`; `log` legge quelle del log
FASCE = ((47, 102, 'Ora in alto; Ora in basso, Quick View'), (133, 127, 'Ora grande'), (108, 102, 'Ora in basso'),
         (47, 77, 'Ora grande, Quick View'), (47, 106, 'Ora in alto, testo grande'), (104, 106, 'Ora in basso, testo grande'))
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


def leggi_album(nomi, geom=None):
    """le foto di --album in ordine di slot; con K=FILE lo slot e' K, e None dove non c'e' nessuna foto"""
    out = []
    for nome in nomi:
        a = re.match(r'(\d+)=(.+)$', nome, re.S)
        k = int(a.group(1)) if a else len(out)
        if k > 11 or k < len(out) and out[k]:
            raise ValueError('--album %s: slot %d ripetuto o fuori da 0-11' % (nome, k))
        out += [None] * (k + 1 - len(out))
        out[k] = leggi_foto(a.group(2) if a else nome, geom)
    return out


def errori(e, msgs, tranne='rnd: '):
    """errori e avvisi dell'orologio fuori dalle righe che si giudicano una per una (rnd: oppure ink:)"""
    bad = [m for m in msgs if BAD.search(m) and not m.startswith(tranne)]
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
        bad = [x for x in man if int(x[0]) >= len(album) or not album[int(x[0])] or (x[1], x[2]) != ('3', str(BYTES)) or int(x[3], 16) != album[int(x[0])].crc]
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


# ---------------------------------------------------------------- l'ora dentro il cerchio (S22): righe geo: e ink:
RE_GEO = re.compile(r'^geo: t=(\d\d?:\d\d)([ap-]) lay=([012]) font=([0-5]) m=([0-3]) bot=([01]) b=(\d+)\+(\d+) ub=(\d+) cs=(\d)$')
RE_CIFRE = re.compile(r'^geo: (r[12]) y=(-?\d+)((?: [0-9:]@-?\d+\+\d+)+)$')
RE_PEZZI = (('lt', re.compile(r'^geo: lt -?\d+,-?\d+ \d+x\d+$')), ('am', re.compile(r'^geo: am -?\d+,-?\d+ \d+x\d+$')),
            ('L', re.compile(r'^geo: L -?\d+,-?\d+ \d+ ([sby])$')), ('c', re.compile(r'^geo: B -?\d+,-?\d+ \d+ c([01])$')),
            ('D', re.compile(r'^geo: D -?\d+,-?\d+ \d+ n=(\d+)$')), ('S', re.compile(r'^geo: S -?\d+,-?\d+ \d+x\d+$')))
RE_END = re.compile(r'^geo: end n=(\d+)$')
RE_INK = re.compile(r'^ink: n=(\d+) x=(-?\d+)\.\.(-?\d+) y=(-?\d+)\.\.(-?\d+) at=(-?\d+),(-?\d+) min=(-?\d+) bad=(\d+)$')
RE_BATT = re.compile(r'^batt: (\d+)% chg=([01]) ')
RE_ASPETTO = re.compile(r'^(?:look: slot=|ui_time: cs=).* sty=(\d)\b')
SOGLIA = 6                  # D252: margine minimo dal bordo, in pixel
# campi di --vuole: per L c D am S il valore '-' (o 0) vuol dire «non c'e'»
CAMPI = ('t', 'lay', 'font', 'sty', 'm', 'bot', 'ub', 'cs', 'L', 'c', 'D', 'am', 'S', 'batt', 'chg', 'bt')
CAMPI_TXT = 't=20:08- 4:08p, lay, font, sty, m, bot, ub=260|161, cs, L=s|b|y|-, c=0|1|-, D am S = 0|1, batt, chg, bt'


def margine(x, y):
    """il piu' grande m per cui (2x - 259)^2 + (2y - 259)^2 <= (260 - 2m)^2; -1 = fuori dal cerchio ideale"""
    d2 = (2 * x - LATO + 1) ** 2 + (2 * y - LATO + 1) ** 2
    s = math.isqrt(d2)
    return max(-1, (LATO - s - (s * s < d2)) // 2)


def disegni(text):
    """(blocchi, disegni, problemi) di un log. blocco = dict con i CAMPI, `righe` = le righe geo: e `riga` = dove comincia;
    disegno = (blocco in vigore o None, stile, riga ink: spezzata o None, testo)"""
    blocchi, ink, rotti = [], [], []
    b, cur, sty, batt, chg, bt = None, None, None, None, None, '1'

    def chiudi(perche):
        nonlocal cur
        cur = None                  # da qui al prossimo blocco intero non si sa in che stato e' l'orologio
        rotti.append('blocco geo: %s, riga %d: %s' % (perche, b['riga'], b['righe'][0]))
    for num, raw in enumerate(text.splitlines(), 1):
        a = RE_LINE.match(raw)
        if not a:
            continue
        m = a.group(1)
        a = RE_ASPETTO.match(m)
        if a:
            sty = a.group(1)
            a = re.search(r' bt=([01]) ', m)
            bt = a.group(1) if a else bt
        a = re.match(r'bt: connected=([01])', m)
        bt = a.group(1) if a else bt
        a = RE_BATT.match(m)
        if a:
            batt, chg = a.groups()
        if m.startswith('ink: '):
            if b:
                chiudi('non finito prima di un disegno')
                b = None
            a = RE_INK.match(m)
            ink.append((cur, sty, tuple(int(v) for v in a.groups()) if a else None, m))
            continue
        if not m.startswith('geo: '):
            continue
        a = RE_GEO.match(m)
        if a:
            if b:
                chiudi('senza `end`')
            b = dict(zip(('lay', 'font', 'm', 'bot', 'by', 'bh', 'ub', 'cs'), a.groups()[2:]))
            b.update(t=a.group(1) + a.group(2), L='-', c='-', D='0', am='0', S='0', lt='0', r1=None, r2=None,
                     sty=sty, batt=batt, chg=chg, bt=bt, riga=num, righe=[m])
            continue
        if not b:
            rotti.append('riga geo: fuori da un blocco: ' + m)
            continue
        b['righe'].append(m)
        a = RE_END.match(m)
        if a:
            ora = b['t'][:-1]
            cifre = {'0': None, '1': ora, '3': ora, '2': ora.split(':')[0]}[b['m']]
            if int(a.group(1)) != len(b['righe']):
                chiudi('con %d righe invece di %s' % (len(b['righe']), a.group(1)))
            elif b['r1'] != cifre or b['r2'] != (ora.split(':')[1] if b['m'] == '2' else None) or (b['lt'] == '1') != (b['m'] == '0'):
                chiudi('con cifre diverse dall\'ora')
            elif (b['am'] == '1') != (b['t'][-1] != '-'):
                chiudi('con AM/PM che non torna con l\'ora')
            else:
                blocchi.append(b)
                cur = b
            b = None
            continue
        a = RE_CIFRE.match(m)
        if a:
            b[a.group(1)] = ''.join(x[0] for x in a.group(3).split())
            continue
        for k, e in RE_PEZZI:
            a = e.match(m)
            if a:
                b[k] = a.group(1) if k in 'Lc' else '1'
                break
        else:
            rotti.append('riga geo: non riconosciuta: ' + m)
    if b:
        chiudi('senza `end` in fondo al log')
    return blocchi, ink, rotti


def leggi_vuole(testi):
    out = []
    for v in testi:
        d = dict(x.split('=') for x in v.split(','))
        if set(d) - set(CAMPI):
            raise ValueError('--vuole %s: campi ammessi %s' % (v, ' '.join(CAMPI)))
        out.append(d)
    return out


def leggi_looks(testo):
    """aspetti diversi (lay, font, sty) di una --looks del dev server; ogni voce dev'essere scelta"""
    out = []
    for v in json.loads(testo).values():
        if len(v) != 4 or min(v[:3]) < 0:
            raise ValueError('--looks: servono disposizione, font e stile espliciti: %s' % v)
        if tuple(v[:3]) not in out:
            out.append(tuple(v[:3]))
    return out


def torna(stato, v):
    return all(str(stato.get(k)) == x for k, x in v.items())


def nome_stato(b, sty):
    return 't=%s lay=%s font=%s sty=%s ub=%s cs=%s' % (b['t'], b['lay'], b['font'], sty, b['ub'], b['cs'])


def ora_ink(text, soglia=SOGLIA, vuole=(), looks=None, guasto=False, nsync=None):
    e = Esito()
    msgs = watch_lines(text)
    n = sum(1 for m in msgs if m.startswith('heap main: '))
    e.c(n == 1, 'un solo avvio nel log', '%d righe `heap main`' % n)
    blocchi, ink, rotti = disegni(text)
    e.c(bool(blocchi) and not rotti, 'blocchi geo: completi: %d' % len(blocchi), ' | '.join(rotti[:5]))
    e.c(bool(ink), 'disegni con la riga ink:: %d' % len(ink))
    buoni, ko, suona, muti = [], [], 0, []
    for b, sty, v, m in ink:
        if not v or not b:
            ko.append('%s: %s' % ('riga non riconosciuta' if not v else 'nessun blocco geo: prima', m))
            continue
        tot, x0, x1, y0, y1, ax, ay, mn, bad = v
        dove = '%s [%s]' % (m, nome_stato(b, sty))
        difetti = []
        if tot == 0 or not (x0 <= ax <= x1 and y0 <= ay <= y1):
            difetti.append('nessun inchiostro, o punto peggiore fuori dal suo riquadro')
        elif margine(ax, ay) != mn:
            difetti.append('margine %d nel punto dato, qui viene %d' % (mn, margine(ax, ay)))
        if guasto:
            if bad or mn < soglia:
                suona += 1
            else:
                muti.append(dove)
        else:
            if bad:
                difetti.append('%d pixel sotto i 2 px' % bad)
            if mn < soglia:
                difetti.append('margine %d sotto %d' % (mn, soglia))
            by, bh, ub = int(b['by']), int(b['bh']), int(b['ub'])
            if b['m'] != '2' and not by <= y0 <= y1 < by + bh:
                difetti.append('righe %d..%d fuori dalla fascia %d+%d' % (y0, y1, by, bh))
            if y1 >= ub:
                difetti.append('sotto l\'area libera (%d)' % ub)
        if difetti:
            ko.append('%s: %s' % ('; '.join(difetti), dove))
        else:
            buoni.append((mn, b, sty, m))
    diversi = sorted(set(ko))
    for x in diversi[:12]:
        e.c(False, x)
    if len(diversi) > 12:
        e.c(False, 'e altri %d difetti diversi' % (len(diversi) - 12))
    e.c(not ko, 'disegni giusti: %d su %d (margine almeno %d, bad=0)' % (len(buoni), len(ink), soglia) if not guasto
        else 'righe ink: leggibili: %d su %d' % (len(buoni), len(ink)))
    if guasto:
        e.c(suona > 0 and not muti, 'guasto voluto: l\'allarme suona (%d disegni su %d)' % (suona, suona + len(muti)), 'ALLARME MUTO ' + ' | '.join(muti[:3]))
    else:
        visti = {}
        for mn, b, sty, m in buoni:
            k = nome_stato(b, sty)
            visti[k] = min(visti.get(k, (999, '')), (mn, m))
        e.righe.append('    %d stati diversi; i margini piu\' stretti:' % len(visti))
        e.righe += ['    min=%d  %s  %s' % (mn, k, m) for k, (mn, m) in sorted(visti.items(), key=lambda x: (x[1][0], x[0]))[:5]]
    chiesti = [dict(v, **({'lay': str(a[0]), 'font': str(a[1]), 'sty': str(a[2])} if a else {})) for v in vuole or ([{}] if looks else []) for a in looks or [None]]
    if chiesti:
        persi = [v for v in chiesti if not any(torna(dict(b, sty=sty), v) for _, b, sty, _ in buoni)]
        e.c(not persi, 'stati chiesti e visti: %d su %d' % (len(chiesti) - len(persi), len(chiesti)),
            'MAI VISTI (con un disegno giusto): ' + ' | '.join(','.join('%s=%s' % x for x in sorted(v.items())) for v in persi[:8]))
    if nsync is not None:
        s = [i for i, b in enumerate(blocchi) if b['L'] == 'y' or b['S'] == '1']
        e.c(len(s) >= nsync, 'contatore di sync: %d blocchi (ne servono almeno %d)' % (len(s), nsync))
        e.c(bool(s) and s[-1] < len(blocchi) - 1, 'finita la sync il contatore sparisce')
    errori(e, msgs, 'ink: ')
    return e


CTX = ('steps', 'date', 'lang', 'lz', 'outline', 'sync', 'batt', 'charging', 'bt')


def leggi_ctx(testi):
    out = []
    for v in testi:
        d = dict(x.split('=') for x in v.split(','))
        if set(d) - set(CTX):
            raise ValueError('--ctx %s: campi ammessi %s' % (v, ' '.join(CTX)))
        out.append(d)
    return out or [{}]


def argomenti(b, ctx):
    """le righe di comando del programma host che possono dare il blocco b nel contesto ctx (piu' d'una solo durante una sync)"""
    hh, mm = b['t'][:-1].split(':')
    h = int(hh)
    if b['t'][-1] != '-':
        h = h % 12 + (12 if b['t'][-1] == 'p' else 0)
    lz = '0' if len(hh) == 1 else '1' if hh[0] == '0' else ctx.get('lz', '1')
    a = ['--time', '%02d:%s' % (h, mm), '--fmt', '24' if b['t'][-1] == '-' else '12', '--lz', lz, '--layout', b['lay'], '--font', b['font'],
         '--style', b['sty'] or '0', '--outline', ctx.get('outline', '1'), '--qv', '1' if int(b['ub']) < LATO else '0', '--cs', b['cs'],
         '--steps', ctx.get('steps', '6532'), '--batt', ctx.get('batt', b['batt'] or '100'), '--charging', ctx.get('charging', b['chg'] or '0'),
         '--bt', ctx.get('bt', b['bt']), '--lang', ctx.get('lang', '0'), '--date', ctx.get('date', '2026-11-21'), '--sync']
    if b['L'] == 'y' or b['S'] == '1':
        n = int(ctx.get('sync', '12'))
        return [a + ['%d/%d' % (k, n)] for k in range(1, n + 1)]
    return [a + ['-']]


def ora_geo(text, host, ctx=None, da=1, guasto=False):
    e = Esito()
    ctx = ctx or [{}]
    blocchi, _, rotti = disegni(text)
    e.c(bool(blocchi) and not rotti, 'blocchi geo: completi: %d' % len(blocchi), ' | '.join(rotti[:5]))
    scelti = [b for i, b in enumerate(blocchi) if b['riga'] >= da or i + 1 == len(blocchi) or blocchi[i + 1]['riga'] >= da]
    fatti = {}

    def chiedi(args):
        k = tuple(args)
        if k not in fatti:
            try:
                r = subprocess.run([host] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=30)
                fatti[k] = [x.strip() for x in r.stdout.splitlines() if x.startswith('geo: ')] if r.returncode == 0 else ['uscita %d: %s' % (r.returncode, r.stdout[:200])]
            except subprocess.TimeoutExpired:
                fatti[k] = ['fermo da 30 s']
        return fatti[k]
    diversi, usati, visti = {}, set(), set()
    for b in scelti:
        k = (tuple(b['righe']), b['sty'], b['batt'], b['chg'], b['bt'])
        if k in visti:
            continue
        visti.add(k)
        ok, primo = False, None
        for i, c in enumerate(ctx):
            for a in argomenti(b, c):
                r = chiedi(a)
                if r == b['righe']:
                    ok = True
                    usati.add(i)
                    break
                primo = primo or (a, r)
        if not ok:
            a, r = primo
            j = next((j for j in range(max(len(r), len(b['righe']))) if r[j:j + 1] != b['righe'][j:j + 1]), 0)
            diversi[k] = 'orologio «%s», programma host «%s» (%s)' % ((b['righe'] + ['niente'])[min(j, len(b['righe']))], (r + ['niente'])[min(j, len(r))], ' '.join(a))
    if guasto:
        e.c(bool(diversi), 'guasto voluto: %d blocchi su %d diversi dal programma host' % (len(diversi), len(visti)), 'ALLARME MUTO')
        return e
    for x in list(diversi.values())[:8]:
        e.c(False, x)
    e.c(bool(visti) and not diversi, 'blocchi geo: uguali a quelli del programma host: %d su %d diversi fra loro' % (len(visti) - len(diversi), len(visti)))
    mai = [','.join('%s=%s' % x for x in sorted(c.items())) for i, c in enumerate(ctx) if i not in usati]
    e.c(not mai, 'contesti usati: %d su %d' % (len(usati), len(ctx)), 'nessun blocco torna con ' + ' | '.join(mai))
    return e

# filesystem del firmware (PFS) nella flash di QEMU, uguale per le tre piattaforme: flash_region_qemu.h e pfs.c di PebbleOS 4.44.3.
# 0xFD: nell'emulatore una pagina eliminata resta cosi' (scrittura che copia invece di azzerare bit) e il firmware la crede in uso
PFS_BASE, PFS_PAGINE = 0xAB0000, 0x1490000 // 4096
PFS_FLAG = {0xFF: 'libera', 0xFE: 'libera', 0xF8: 'libera', 0xF4: 'libera', 0xFA: 'uso', 0xF6: 'uso', 0xFD: 'persa'}
PFS_MIN = 850       # una sync completa di 12 foto su gabbro (al piu' 5 riscritture da 155 pagine), un'installazione (56) e le 16 di riserva del firmware


def contate(msgs, chiave):
    """(quante, buco): l'ultima riga `CHK <chiave>=` e la prima fuori posto (None = 1, 2, 3, ... senza buchi)"""
    v = [int(a.group(1)) for a in (re.match(r'CHK %s=(\d+) ' % chiave, m) for m in msgs) if a]
    return max(v or [0]), next(('dopo la %d viene la %d' % (i, x) for i, x in enumerate(v) if x != i + 1), None)


def robusto(text, chiave, n, fino=None, oltre=False, almeno=0, come=None):
    """oltre: la creazione n puo' non esserci, se ne sono state contate almeno `almeno` e almeno quante nel log `come`"""
    e = Esito()
    msgs = watch_lines(text)
    k = sum(1 for m in msgs if m.startswith('heap main: '))
    e.c(k == 1, 'un solo avvio nel log', '%d righe `heap main`' % k)
    neg, viste, strane = [], [], []
    for m in msgs:
        a = re.match(r'(FAIL|CHK) (n|io)=(\d+) (\w+) [\w.]+:\d+$', m)
        if a:
            if a.group(2) == chiave:
                (neg if a.group(1) == 'FAIL' else viste).append((int(a.group(3)), a.group(4)))
            elif a.group(1) == 'FAIL':
                strane.append(m)
        elif m.startswith(('FAIL', 'CHK')):
            strane.append(m)
    e.c(not strane, 'righe FAIL e CHK riconosciute', ' | '.join(strane[:3]))
    nul = [m for m in text.splitlines() if 'NULLCHK' in m]      # in tutto il testo: anche in una riga dal prefisso rovinato
    e.c(not nul, 'nessun NULLCHK', ' | '.join(nul[:5]))
    e.c('App fault' not in text, 'nessun App fault')
    for q in ('n', 'io'):                       # una riga persa di un tipo o dell'altro: poteva perdersi anche un NULLCHK
        ultima, buco = contate(msgs, q)
        e.c(not buco, 'righe CHK %s: da 1 a %d senza buchi' % (q, ultima), buco)
    ultima = contate(msgs, chiave)[0]
    if come is not None:
        rif, buco = contate(watch_lines(come), chiave)
        e.c(rif > 0 and not buco, 'corsa senza guasti di riferimento: contate %d' % rif, buco or 'nessuna riga CHK')
        almeno = max(almeno, rif)
    if not neg and oltre:
        e.c(0 < ultima < n, 'oltre l\'ultima creazione: contate %d, chiesta la %d' % (ultima, n), 'la riga FAIL doveva esserci')
        e.c(ultima >= almeno, 'le creazioni ci sono tutte: %d su almeno %d' % (ultima, almeno), 'log tronco, o creazioni mai fatte')
    else:
        want = [x for x in viste if x[0] >= n and x[0] <= (fino or n)]
        e.c(bool(neg) and neg == want, 'negate: %s' % (', '.join('%d %s' % x for x in neg[:12]) or 'nessuna'),
            'attese %s%s' % (', '.join('%d %s' % x for x in want[:12]) or 'la %d' % n, '' if viste else ' (nessuna riga CHK: serve GALLERIA_DEBUG_CHK=2)'))
    muta = sorted(set(x[1] for x in neg) & {'window_create', 'layer_create'})
    vista = any(m.startswith('heap after first render: ') for m in msgs)
    if muta:
        e.c(not vista, 'nessun disegno, come deve (negata %s)' % ', '.join(muta), 'c\'e\' `heap after first render`')
    else:
        e.c(vista, 'il primo disegno c\'e\'')
    avvisi = sorted(set(m for m in msgs if BAD.search(m) and not m.startswith(('FAIL', 'NULLCHK'))))
    e.righe.append('    avvisi dell\'app (leciti qui): %s' % (' | '.join(avvisi[:4]) or 'nessuno'))
    return e


def per_stato(text):
    """{stato: (righe geo:, riga ink:)}: l'ultimo disegno di ogni stato"""
    return dict((nome_stato(b, sty), (b['righe'], m, dict(b, sty=sty))) for b, sty, v, m in disegni(text)[1] if b and v)


def uguali(t1, t2, vuole=()):
    e = Esito()
    a, b = per_stato(t1), per_stato(t2)
    tutti = sorted(set(a) & set(b))
    e.c(bool(tutti), 'stati visti in tutti e due i log: %d (%d e %d)' % (len(tutti), len(a), len(b)))
    for k in tutti:
        d = [x for x in zip(a[k][0] + [a[k][1]], b[k][0] + [b[k][1]]) if x[0] != x[1]]
        e.c(not d and len(a[k][0]) == len(b[k][0]), 'uguali: ' + k, ' | '.join('«%s» e «%s»' % x for x in d[:3]) or 'numero di righe')
    for v in vuole:
        e.c(any(torna(a[k][2], v) for k in tutti), 'visto in tutti e due: ' + ','.join('%s=%s' % x for x in sorted(v.items())), 'MAI')
    return e


def stato(text):
    v = [x for x in disegni(text)[1] if x[0] and x[2]]
    if not v:
        raise ValueError('nessun disegno con geo: e ink: nel log')
    b, sty, ink, _ = v[-1]
    return 'l%s_f%s_s%s_%s_q%d %d' % (b['lay'], b['font'], sty, b['t'].replace(':', '').replace('-', 'h'), int(b['ub']) < LATO, ink[0])


def tinta(nome, png, soglia=SOGLIA, y0=0, y1=LATO - 1, n=None):
    e = Esito()
    w, h, c, righe = png
    if (w, h) != (LATO, LATO):
        e.c(False, '%s: scatto %dx%d' % (nome, LATO, LATO), '%dx%d' % (w, h))
        return e
    conta, punti = {}, []
    for y in range(y0, y1 + 1):
        r = righe[y]
        for x in range(LATO):
            if (r[x * c + 3] if c == 4 else margine(x, y) + 1):      # fuori dal ritaglio del tool: non si vede
                p = r[x * c:x * c + 3]
                conta[p] = conta.get(p, 0) + 1
                punti.append((x, y, p))
    fondo = max(conta, key=conta.get) if conta else None
    ink = [(margine(x, y), x, y) for x, y, p in punti if p != fondo]
    e.c(bool(punti) and conta[fondo] * 2 > len(punti), '%s: sfondo a tinta unita' % nome, 'il colore piu\' frequente copre %d pixel su %d: non e\' una tinta unita'
        % (conta.get(fondo, 0), len(punti)))
    peggio = min(ink) if ink else (-1, -1, -1)
    e.c(bool(ink) and peggio[0] >= soglia, '%s: %d pixel d\'inchiostro, margine %d a %d,%d' % ((nome, len(ink)) + peggio), 'ne serve almeno %d' % soglia)
    if n is not None:
        e.c(len(ink) == n, '%s: tanti pixel quanti ne ha contati l\'orologio' % nome, '%d nello scatto, %d nella riga ink:' % (len(ink), n))
    return e


def _righe(s):
    y0, y1 = (int(v) for v in s.split('-'))
    if not 0 <= y0 <= y1 < LATO:
        raise ValueError('--righe %s: da 0-0 a 0-%d' % (s, LATO - 1))
    return y0, y1


def pfs(f, minimo=None):
    """f = la flash aperta in binario. Stati come in pfs.c: libera = cancellata o mai scritta, o eliminata davvero (NOR vera)"""
    minimo = PFS_MIN if minimo is None else minimo
    e = Esito()
    conta = dict.fromkeys(('libera', 'uso', 'persa', 'altro'), 0)
    buone = 0
    for i in range(PFS_PAGINE):
        f.seek(PFS_BASE + i * 4096)
        h = f.read(4)
        if len(h) < 4:
            e.c(False, 'flash intera', 'finisce alla pagina %d di %d' % (i, PFS_PAGINE))
            return e
        buone += h[:2] == b'\x01\x50'               # versione PFS 0x5001
        conta[PFS_FLAG.get(h[3], 'altro')] += 1
    e.c(buone * 2 > PFS_PAGINE, 'filesystem dell\'orologio riconosciuto', '%d pagine su %d con l\'intestazione giusta' % (buone, PFS_PAGINE))
    if e.ko:
        return e
    e.c(conta['libera'] >= minimo, 'filesystem dell\'emulatore: %d pagine libere su %d (in uso %d, perse %d, altro %d)'
        % (conta['libera'], PFS_PAGINE, conta['uso'], conta['persa'], conta['altro']),
        'ne servono almeno %d: fra poco (o gia\' ora) ogni scrittura risponde NO_SPACE; non e\' un difetto dell\'app. Rimedio: pebble kill, poi pebble wipe' % minimo)
    return e


def cmd_pfs(args, opz, rd):
    pos, o = opz(args, min=1)
    if len(pos) != 1:
        raise IndexError
    with open(pos[0], 'rb') as f:
        return pfs(f, int(o['min']) if 'min' in o else None)


def cmd_ink(args, opz, rd):
    pos, o = opz(args, min=1, looks=1, vuole='*', guasto=0, sync=1)
    if len(pos) != 1:
        raise IndexError
    return ora_ink(rd(pos[0]), int(o.get('min', SOGLIA)), leggi_vuole(o.get('vuole', [])), leggi_looks(o['looks']) if 'looks' in o else None,
                   'guasto' in o, int(o['sync']) if 'sync' in o else None)


def cmd_geo(args, opz, rd):
    pos, o = opz(args, host=1, ctx='*', da=1, guasto=0)
    if len(pos) != 1:
        raise IndexError
    return ora_geo(rd(pos[0]), os.path.abspath(o['host']), leggi_ctx(o.get('ctx', [])), int(o.get('da', 1)), 'guasto' in o)


def cmd_robust(args, opz, rd):
    pos, o = opz(args, n=1, io=1, to=1, oltre=0, almeno=1, come=1)
    # --oltre senza un termine di paragone accetterebbe un log tronco; il paragone senza --oltre non servirebbe a niente
    if len(pos) != 1 or ('n' in o) == ('io' in o) or ('oltre' in o) != ('almeno' in o or 'come' in o):
        raise IndexError
    k = 'n' if 'n' in o else 'io'
    return robusto(rd(pos[0]), k, int(o[k]), int(o['to']) if 'to' in o else None, 'oltre' in o, int(o.get('almeno', 0)),
                   rd(o['come']) if 'come' in o else None)


def cmd_uguali(args, opz, rd):
    pos, o = opz(args, vuole='*')
    if len(pos) != 2:
        raise IndexError
    return uguali(rd(pos[0]), rd(pos[1]), leggi_vuole(o.get('vuole', [])))


def cmd_stato(args, opz, rd):
    pos, _ = opz(args)
    print(stato(rd(pos[0])))


def cmd_tinta(args, opz, rd):
    pos, o = opz(args, min=1, righe=1, n=1, elenco=1)
    soglia = int(o.get('min', SOGLIA))
    if 'elenco' not in o:
        if len(pos) != 1:
            raise IndexError
        return tinta(os.path.basename(pos[0]), leggi_png(pos[0]), soglia, *_righe(o.get('righe', '0-%d' % (LATO - 1))), n=int(o['n']) if 'n' in o else None)
    if pos or 'righe' in o or 'n' in o:
        raise IndexError
    e = Esito()
    voci = [x.rsplit(None, 3) for x in rd(o['elenco']).splitlines() if x.strip()]
    e.c(bool(voci), 'scatti nell\'elenco: %d' % len(voci))
    for p, y0, y1, n in voci:
        try:
            r = tinta(os.path.basename(p), leggi_png(p), soglia, *_righe('%s-%s' % (y0, y1)), n=None if n == '-' else int(n))
        except OSError as exc:
            e.c(False, '%s: scatto non leggibile' % os.path.basename(p), exc)
            continue
        e.ko += r.ko
        e.righe += r.righe if r.ko else r.righe[1:2]        # uno scatto buono = una riga sola
    return e


ORA_CMD = {'ink': cmd_ink, 'geo': cmd_geo, 'robust': cmd_robust, 'uguali': cmd_uguali, 'stato': cmd_stato, 'tinta': cmd_tinta, 'pfs': cmd_pfs}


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


# blocchi veri del 26/12/2026 (emulatore, fw 4.44.3): log q2b, r1_alto_xl, r5_alto_btoff
_G_GRANDE = ('geo: t=10:16a lay=1 font=0 m=2 bot=0 b=133+127 ub=260 cs=2', 'geo: r1 y=26 1@62+64 0@134+64', 'geo: r2 y=134 1@62+64 6@134+64',
             'geo: am 202,131 20x16', 'geo: end n=5')
_G_QV = ('geo: t=10:16a lay=1 font=0 m=3 bot=0 b=47+77 ub=161 cs=2', 'geo: r1 y=50 1@38+41 0@79+41 :@120+19 1@139+41 6@180+41', 'geo: am 225,104 20x16', 'geo: end n=4')
_G_XL = ('geo: t=10:18a lay=0 font=0 m=1 bot=0 b=47+106 ub=260 cs=3', 'geo: r1 y=50 1@38+41 0@79+41 :@120+19 1@139+41 8@180+41', 'geo: am 225,104 20x16',
         'geo: L 21,123 46 s', 'geo: B 88,123 49 c0', 'geo: D 157,123 84 n=10', 'geo: end n=7')
_G_BT = ('geo: t=10:20- lay=0 font=0 m=1 bot=0 b=47+102 ub=260 cs=2', 'geo: r1 y=50 1@38+41 0@79+41 :@120+19 2@139+41 0@180+41', 'geo: L 20,125 12 b',
         'geo: B 80,125 40 c0', 'geo: D 168,125 74 n=10', 'geo: end n=6')
# con il guasto voluto (GALLERIA_DEBUG_GEOM=2), log f1, f2 e f4 dello stesso giorno: «Ora grande», font di sistema, «Ora in alto»
_F_GRANDE = ('geo: t=16:47- lay=1 font=0 m=2 bot=0 b=133+127 ub=260 cs=2', 'geo: r1 y=26 1@102+64 6@174+64', 'geo: r2 y=134 4@102+64 7@174+64', 'geo: end n=4',
             'ink: n=10777 x=108..229 y=28..228 at=213,29 min=-1 bad=68')
_F_LECO = ('geo: t=16:47- lay=0 font=3 m=0 bot=0 b=47+102 ub=260 cs=2', 'geo: lt 90,49 162x60', 'geo: L 20,125 10 s', 'geo: B 79,125 40 c0', 'geo: D 168,125 74 n=10',
           'geo: end n=6', 'ink: n=4547 x=21..245 y=67..142 at=244,67 min=-1 bad=18')
_F_ALTO = ('geo: t=4:48p lay=0 font=5 m=1 bot=0 b=47+102 ub=260 cs=2', 'geo: r1 y=50 4@96+44 :@140+16 4@156+44 8@200+44', 'geo: am 248,103 20x16', 'geo: L 20,125 10 s',
           'geo: B 79,125 40 c0', 'geo: D 168,125 74 n=10', 'geo: end n=7', 'ink: n=5007 x=21..258 y=52..142 at=258,108 min=-1 bad=18')
_I_GRANDE = 'ink: n=11021 x=78..218 y=28..229 at=175,29 min=19 bad=0'
_I_QV = 'ink: n=5610 x=48..241 y=52..117 at=241,109 min=16 bad=0'
_I_XL = 'ink: n=6627 x=22..241 y=52..149 at=241,109 min=16 bad=0'
_I_BT = 'ink: n=9410 x=19..239 y=50..144 at=216,57 min=17 bad=0'


def prova_ora(t, d):
    """autotest dei comandi dell'ora; t = la funzione delle prove, d = cartella provvisoria"""
    def righe(*mm):
        return ''.join('[16:15:37] ui_time_rnd.h:236> %s\n' % m for x in mm for m in ((x,) if isinstance(x, str) else x))
    avvio = righe('heap main: used=24 free=97888', 'batt: 100% chg=0 plug=0 up 0 min',
                  'ui_time: cs=2 bt=1 loc=en_US 260x260 unob=260 lay=1 font=0 sty=2 mode=2 band=127')
    base = avvio + righe(_G_GRANDE, _I_GRANDE, 'heap after first render: used=1 free=2', _I_GRANDE, 'heap qv: used=1 free=2', _G_QV, _I_QV)
    # --- margine: contro la definizione, provando ogni m
    ok = True
    for x, y in ((0, 0), (0, 129), (1, 129), (130, 130), (241, 109), (175, 29), (216, 57), (247, 148), (38, 38), (39, 39)):
        q = (2 * x - 259) ** 2 + (2 * y - 259) ** 2
        ok &= margine(x, y) == max([m for m in range(130) if q <= (260 - 2 * m) ** 2] or [-1])
    t(ok and margine(0, 0) == -1 and margine(241, 109) == 16, 'margine')
    # --- ink
    t(ora_ink(base).ko == 0, 'ink: log buono: ' + ' / '.join(x for x in ora_ink(base).righe if x.startswith('KO')))
    t(ora_ink(base, 17).ko == 2 and ora_ink(base, 16).ko == 0, 'ink: soglia')
    V = leggi_vuole(['t=10:16a,ub=260', 't=10:16a,ub=161,L=-,am=1'])
    t(ora_ink(base, vuole=V).ko == 0 and ora_ink(base, vuole=V + [{'t': '10:16-'}]).ko == 1, 'ink: stati chiesti')
    t(ora_ink(base, vuole=V, looks=[(1, 0, 2)]).ko == 0 and ora_ink(base, vuole=V, looks=[(1, 0, 2), (1, 0, 3)]).ko == 1, 'ink: stati per aspetto')
    t(ora_ink(base, looks=[(0, 0, 2)]).ko == 1, 'ink: aspetto mai visto, senza --vuole')
    t(ora_ink(base + righe('look: slot=1 raw=0085 lay=1 font=0 sty=3 col=0', _I_QV), vuole=V[1:], looks=[(1, 0, 2), (1, 0, 3)]).ko == 0, 'ink: lo stile viene dalla riga look:')
    for da, a, n, nome in (
            ('min=19 bad=0', 'min=19 bad=3', 2, 'pixel sotto i 2 px'),
            ('min=19 bad=0', 'bad=0 min=19', 2, '`bad` non in fondo'),
            ('min=19 bad=0', 'min=19 bad=0 boh', 2, 'qualcosa dopo `bad`'),
            ('geo: am 225,104 20x16\n', 'geo: am 225,104 20x16\n[1:1:1] a.h:1> geo: Z 1\n', 1, 'riga geo: in piu\', sconosciuta'),
            ('geo: am 225,104 20x16', 'geo: D 225,104 20 n=9', 1, 'ora con la «a» e niente AM/PM'),
            ('min=19 bad=0', 'min=18 bad=0', 2, 'margine che non torna con il punto'),
            ('ink: n=5610', 'ink: n=0', 2, 'nessun inchiostro'),
            ('at=241,109 min=16', 'at=258,109 min=1', 2, 'punto fuori dal riquadro'),
            ('x=48..241 y=52..117 at=241,109 min=16', 'x=48..258 y=52..117 at=258,109 min=1', 2, 'margine 1'),
            ('y=52..117', 'y=52..124', 2, 'inchiostro sotto la fascia'),
            ('y=52..117', 'y=40..117', 2, 'inchiostro sopra la fascia'),
            ('geo: end n=4', 'geo: end n=5', 1, 'righe del blocco'),
            ('geo: am 225,104 20x16\n', 'geo: am 225,104 20x\n', 1, 'riga geo: non riconosciuta'),
            ('6@180+41', '7@180+41', 1, 'cifre diverse dall\'ora'),
            ('m=3 bot', 'm=9 bot', 1, 'testata non riconosciuta'),
            ('heap qv: used=1 free=2', 'sync: outbox queue full, msg 1 dropped', 1, 'un errore dell\'app')):
        x = base.replace(da, a)
        if 'sconosciuta' in nome:
            x = x.replace('end n=4', 'end n=5')
        t(x != base and ora_ink(x).ko >= n, 'ink guasto: %s (%d)' % (nome, ora_ink(x).ko))
    t(ora_ink(base.replace(righe('geo: end n=4'), '')).ko >= 1 and ora_ink(base.replace(righe('geo: end n=5'), '')).ko >= 1, 'ink: blocco senza `end`')
    r = ora_ink(base.replace(righe('geo: am 225,104 20x16'), ''), vuole=V)
    t(r.ko == 4 and any('nessun blocco geo: prima' in x for x in r.righe), 'ink: riga geo: persa, e il disegno dopo non vale per lo stato di prima')
    t(ora_ink(base + righe(_G_XL[:3])).ko == 1, 'ink: blocco troncato in fondo al log')
    t(ora_ink(avvio + righe(_I_QV)).ko >= 2 and ora_ink(avvio).ko == 2 and ora_ink('').ko == 3, 'ink: niente blocchi, niente disegni')
    t(ora_ink(base + avvio).ko == 1, 'ink: riavvio')
    t(ora_ink(base + '[1:1:1] main.c:1> App fault! {x}\n').ko == 1, 'ink: App fault')
    sotto = avvio + righe(_G_QV, 'ink: n=9 x=130..130 y=52..161 at=130,52 min=52 bad=0').replace('b=47+77', 'b=47+120')
    t(ora_ink(sotto).ko == 2, 'ink: inchiostro sotto il riquadro della Quick View')
    r = ora_ink(base.replace('at=175,29 min=19', 'at=175,20 min=%d' % margine(175, 20)))
    t(margine(175, 20) >= 6 and r.ko == 2 and any('fuori dal suo riquadro' in x for x in r.righe), 'ink: punto peggiore sopra il riquadro')
    # il font di sistema (m=0) ha il box dell'ora `lt`, gli altri no
    leco = [x.replace('end n=6', 'end n=5') for x in _F_LECO if ' lt ' not in x]
    t(any('cifre diverse dall\'ora' in x for x in ora_ink(avvio + righe(leco)).righe), 'ink: font di sistema senza il suo box')
    t(any('cifre diverse dall\'ora' in x for x in ora_ink(base.replace(righe('geo: end n=4'), righe('geo: lt 52,49 157x60', 'geo: end n=5'))).righe), 'ink: box del font di sistema in piu\'')
    # uno stato visto solo in disegni sbagliati non e' visto
    r = ora_ink(base.replace(_I_QV, 'ink: n=5610 x=48..254 y=52..117 at=254,109 min=%d bad=0' % margine(254, 109)), vuole=V)
    t(r.ko == 3 and any('MAI VISTI' in x and 'ub=161' in x and 'ub=260' not in x for x in r.righe), 'ink: stato visto solo in un disegno sbagliato')
    t(leggi_looks('{"0": [1, 0, 2, -1], "1": [0, 3, 0, -1], "2": [1, 0, 2, 3], "3": [2, 0, 2, -1]}') == [(1, 0, 2), (0, 3, 0), (2, 0, 2)], 'aspetti di --looks: tutti, una volta sola')
    # guasto voluto: le cifre 40 px a destra in OGNI disposizione e con ogni font (D254)
    fg = avvio + righe(_F_GRANDE, _F_LECO, _F_ALTO, _G_QV, 'ink: n=5000 x=88..259 y=52..117 at=259,109 min=-1 bad=120')
    r = ora_ink(fg, guasto=True)
    t(r.ko == 0 and any('4 disegni su 4' in x for x in r.righe) and ora_ink(fg).ko == 5, 'ink: guasto voluto visto nelle quattro modalita\'')
    for f, nome in ((_F_GRANDE, 'Ora grande'), (_F_LECO, 'font di sistema'), (_F_ALTO, 'Ora in alto')):
        t(ora_ink(avvio + righe(f), guasto=True).ko == 0, 'ink: guasto voluto, solo ' + nome)
        muto = righe('ink: n=5000 x=100..180 y=%s at=180,%s min=%d bad=0' % (('134..200', '134', margine(180, 134)) if f is _F_GRANDE else ('67..130', '67', margine(180, 67))))
        x = fg.replace(righe(f[-1]), muto)
        r = ora_ink(x, guasto=True)
        t(x != fg and r.ko == 1 and any('3 disegni su 4): ALLARME MUTO' in y for y in r.righe), 'ink: allarme muto in «%s» e basta' % nome)
    t(any('ALLARME MUTO' in x for x in ora_ink(base, guasto=True).righe), 'ink: allarme muto')
    t(ora_ink(avvio + righe(_G_QV), guasto=True).ko >= 1, 'ink: guasto voluto, nessun disegno')
    # suona gia' con uno solo dei due segni: margine sotto la soglia senza pixel sotto i 2 px, o il contrario
    stretto = avvio + righe(_G_QV, 'ink: n=5000 x=88..254 y=52..117 at=254,109 min=%d bad=0' % margine(254, 109))
    t(2 <= margine(254, 109) < 6 and ora_ink(stretto, guasto=True).ko == 0, 'ink: guasto voluto visto dal solo margine')
    t(ora_ink(fg, -1, guasto=True).ko == 0, 'ink: guasto voluto visto dal solo `bad`')
    t(ora_ink(fg, guasto=True, vuole=[{'lay': '1', 'm': '2'}, {'font': '3'}]).ko == 0 and ora_ink(fg, guasto=True, vuole=[{'lay': '2'}]).ko == 1, 'ink: guasto voluto, stati chiesti')
    # contatore di sync
    y = [x.replace(' 46 s', ' %d y' % (40 + k)) for k in (0, 1, 2) for x in _G_XL + (_I_XL,)]
    cs = avvio + righe(y)
    t(ora_ink(cs + righe(_G_XL, _I_XL), nsync=3).ko == 0 and ora_ink(cs + righe(_G_XL, _I_XL), nsync=4).ko == 1 and ora_ink(cs, nsync=3).ko == 1, 'ink: contatore di sync')
    t(ora_ink(base, nsync=1).ko == 2, 'ink: nessun contatore')
    # --- geo: un programma host finto che conosce questi blocchi
    host = os.path.join(d, 'host.py')
    with open(host, 'w', encoding='utf-8') as f:
        f.write('#!%s\nimport sys\nT = %r\na = dict(zip(sys.argv[1::2], sys.argv[2::2]))\nassert len(a) == 16, a\n'
                'k = tuple(a["--" + x] for x in ("time", "fmt", "layout", "qv", "cs", "bt", "steps", "sync", "batt", "charging", "date"))\n'
                'r = T.get(k)\nprint("altro")\n[print(x) for x in r or ["geo: t=boh"]]\nsys.exit(a["--lang"] == "6")\n' % (sys.executable, {
                    ('10:16', '12', '1', '0', '2', '1', '6532', '-', '100', '0', '2026-11-21'): _G_GRANDE,
                    ('10:16', '12', '1', '1', '2', '1', '6532', '-', '100', '0', '2026-11-21'): _G_QV,
                    ('10:16', '12', '1', '0', '2', '1', '5', '-', '100', '0', '2026-11-21'): _G_GRANDE + ('geo: Z 1',),
                    ('10:16', '12', '1', '1', '2', '1', '5', '-', '100', '0', '2026-11-21'): _G_QV + ('geo: Z 1',),
                    ('10:15', '12', '1', '1', '2', '1', '99999', '-', '100', '0', '2026-11-21'): tuple(z.replace('10:16', '10:15').replace('6@', '5@') for z in _G_QV),
                    ('10:18', '12', '0', '0', '3', '1', '6532', '5/5', '100', '0', '2026-11-21'): tuple(z.replace(' 46 s', ' 46 y') for z in _G_XL),
                    ('10:18', '12', '0', '0', '3', '1', '99999', '-', '100', '0', '2026-11-21'): _G_XL,
                    ('10:18', '12', '0', '0', '3', '1', '6532', '2/3', '100', '0', '2026-11-21'): tuple(y[:7]),
                    ('10:20', '24', '0', '0', '2', '0', '6532', '-', '50', '1', '2026-11-21'): _G_BT}))
    os.chmod(host, 0o755)
    t(ora_geo(base, host).ko == 0, 'geo: log buono')
    t(ora_geo(base, host, [{'lang': '6'}]).ko >= 1, 'geo: programma host che esce con un errore')
    due = base + righe(_G_XL, _I_XL)
    t(ora_geo(due, host).ko == 2, 'geo: un blocco con altri passi')
    t(ora_geo(due, host, [{'steps': '6532'}, {'steps': '99999'}]).ko == 0, 'geo: due contesti')
    t(ora_geo(base, host, [{}, {'steps': '99999'}]).ko == 1, 'geo: un contesto che non serve')
    t(ora_geo(due + righe(_G_GRANDE, _I_GRANDE), host, da=len(due.splitlines()) + len(_G_GRANDE) + 2).ko == 0, 'geo: --da salta i blocchi di prima')
    t(ora_geo(due, host, da=len(due.splitlines()) + 1).ko == 3, 'geo: --da tiene il blocco in vigore')
    t(ora_geo(avvio + righe(y[:8]), host, [{'sync': '3'}]).ko == 0 and ora_geo(avvio + righe(y[:8]), host, [{'sync': '1'}]).ko == 3,
      'geo: durante una sync si provano i k/n')
    bt = avvio.replace('bt=1', 'bt=0') + righe('batt: 50% chg=1 plug=1 up 3 min', _G_BT, _I_BT)
    t(ora_geo(bt, host).ko == 0 and ora_geo(bt, host, [{'batt': '100'}]).ko == 3, 'geo: batteria e Bluetooth dal log')
    for da, a in (('0@134+64', '0@135+64'), ('am 202,131', 'am 202,132'), ('b=133+127', 'b=132+128')):
        t(ora_geo(base.replace(da, a), host).ko == 2, 'geo guasto: ' + a)
    t(ora_geo(base.replace('am 202,131', 'am 242,131'), host, guasto=True).ko == 0 and ora_geo(base, host, guasto=True).ko == 1, 'geo: guasto voluto')
    t(ora_geo(base, host, [{'steps': '5'}]).ko == 4, 'geo: il programma host dice una riga in piu\'')
    # --da in mezzo al log: il blocco in vigore in quel punto si giudica, quello prima no
    for da, a, n in (('5@180+41', '5@181+41', 2), ('0@134+64', '0@135+64', 0)):
        x = avvio + righe(_G_GRANDE, _I_GRANDE, _G_QV, _I_QV).replace('10:16', '10:15').replace('6@', '5@').replace(da, a)
        t(da != a and a in x and ora_geo(x + righe(_G_XL, _I_XL), host, [{'steps': '99999'}], da=len(x.splitlines())).ko == n, 'geo: --da in mezzo, guasto a ' + a)
    ultimo = avvio + righe([z.replace(' 46 s', ' 46 y') for z in _G_XL])
    t(ora_geo(ultimo, host, [{'sync': '5'}]).ko == 0 and ora_geo(ultimo, host, [{'sync': '4'}]).ko == 3, 'geo: i k/n si provano fino all\'ultimo')
    t(ora_geo(avvio + righe(_G_XL, _I_XL, [z.replace('D 157', 'D 158') for z in _G_XL], _I_XL), host, [{'steps': '99999'}]).ko == 2, 'geo: due blocchi che differiscono solo in fondo')
    # Bluetooth che cade a watchface accesa: lo dice solo la riga `bt: connected=`
    cade = avvio + righe('batt: 50% chg=1 plug=1 up 3 min', 'bt: connected=0', _G_BT, _I_BT)
    t(ora_geo(cade, host).ko == 0 and ora_geo(cade.replace('connected=0', 'connected=1'), host).ko == 3, 'geo: Bluetooth dalla riga bt: connected')
    t(ora_ink(cade, vuole=[{'bt': '0', 'L': 'b'}]).ko == 0, 'ink: Bluetooth scollegato visto')
    t(ora_geo(avvio, host).ko >= 2, 'geo: nessun blocco')
    for tt, a in (('0:07-', '00:07 24 0'), ('00:07-', '00:07 24 1'), ('12:05a', '00:05 12 1'), ('12:05p', '12:05 12 1'), ('4:08p', '16:08 12 0'), ('20:08-', '20:08 24 1')):
        x = argomenti(dict(t=tt, lay='0', font='0', sty='3', ub='161', cs='2', batt=None, chg=None, bt='1', L='s', S='0'), {})[0]
        t(' '.join((x[1], x[3], x[5])) == a, 'geo: ora %s per il programma host' % tt)
    # --- uguali, stato
    t(uguali(base, base, V).ko == 0 and uguali(base, base.replace('at=241,109', 'at=240,109'), V).ko == 1 and uguali(base, bt).ko == 1, 'uguali')
    t(uguali(base, base.replace('am 202,131', 'am 203,131')).ko == 1 and uguali(base, base, [{'t': '9:09-'}]).ko == 1, 'uguali: geo diverso, stato mai visto')
    t(stato(base) == 'l1_f0_s2_1016a_q1 5610' and stato(bt) == 'l0_f0_s2_1020h_q0 9410', 'stato')
    # --- robustezza
    crea = ('malloc', 'gbitmap_create_blank', 'window_create', 'gbitmap_create_with_resource', 'gbitmap_create_as_sub_bitmap', 'gpath_create', 'layer_create')

    def rob(n, fino=0, primo=True, quante=7):
        x = ['heap main: used=24 free=1', 'CHK io=1 resource_get_handle ui_photo_rnd.c:115']
        for k in range(1, quante + 1):
            x += ['CHK n=%d %s ui_time.c:%d' % (k, crea[(k - 1) % 7], k)] + (['FAIL n=%d %s ui_time.c:%d' % (k, crea[(k - 1) % 7], k)] if n <= k <= (fino or n) else [])
        return righe(x + (['heap after first render: used=1 free=2'] if primo else []))
    t(robusto(rob(4), 'n', 4).ko == 0 and robusto(rob(4), 'n', 5).ko == 1 and robusto(rob(4, primo=False), 'n', 4).ko == 1, 'robust: una creazione negata')
    t(robusto(rob(3, primo=False), 'n', 3).ko == 0 and robusto(rob(7, primo=False), 'n', 7).ko == 0 and robusto(rob(7), 'n', 7).ko == 1, 'robust: finestra e layer negati')
    for z, nome in (('CHK n=5 gbitmap_create_as_sub_bitmap ui_time.c:5', 'la 5'), ('CHK n=1 malloc ui_time.c:1', 'la prima'), ('CHK io=1 resource_get_handle ui_photo_rnd.c:115', 'nessuna: io comincia da 2')):
        x = rob(4).replace(righe(z), '') + (righe('CHK io=2 persist_read_data storage.c:9') if 'io' in nome else '')
        t(x != rob(4) and robusto(x, 'n', 4).ko == 1, 'robust: riga CHK persa (%s)' % nome)
    t(robusto(rob(4) + righe('CHK n=7 layer_create ui_time.c:7'), 'n', 4).ko == 1, 'robust: riga CHK ripetuta')
    # «oltre l'ultima»: vale solo contro la corsa senza guasti, o un minimo dichiarato
    intera, tronca = rob(99, quante=9), rob(99, quante=7)
    t(robusto(intera, 'n', 10, oltre=True, come=intera).ko == 0 and robusto(tronca, 'n', 8, oltre=True, come=intera).ko == 1, 'robust: log tronco preso per «oltre l\'ultima»')
    t(robusto(rob(9, quante=9), 'n', 9, oltre=True, come=intera).ko == 0 and robusto(intera, 'n', 9, oltre=True, come=intera).ko == 1, 'robust: --oltre, ma la creazione c\'era')
    t(robusto(tronca, 'n', 9999, oltre=True, almeno=7).ko == 0 and robusto(tronca, 'n', 9999, oltre=True, almeno=8).ko == 1
      and robusto(rob(99, quante=3), 'n', 9999, oltre=True, almeno=7).ko == 1, 'robust: --almeno')
    t(robusto(tronca, 'n', 8, oltre=True, come=rob(99, quante=0)).ko == 1 and robusto(tronca, 'n', 8, oltre=True, come=tronca.replace('CHK n=2', 'CHKn=2')).ko == 1, 'robust: riferimento senza righe CHK, o bucato')
    t(robusto(rob(99, quante=0), 'n', 9, oltre=True).ko == 1, 'robust: --oltre senza una sola riga CHK')
    t(robusto(rob(9), 'n', 9, oltre=True).ko == 0 and robusto(rob(9), 'n', 9).ko == 1 and robusto(rob(99), 'n', 6, oltre=True).ko == 1, 'robust: oltre l\'ultima creazione')
    t(robusto(rob(1, 9999, False, 3), 'n', 1, 9999).ko == 0 and robusto(rob(1, 2, False, 3), 'n', 1, 9999).ko == 2, 'robust: tutte da 1 in poi')
    t(robusto(rob(99).replace('CHK io=1', 'FAIL io=1'), 'n', 99, oltre=True).ko == 1 and robusto(rob(99) + righe('CHK io=2 persist_read_data storage.c:9', 'FAIL io=2 persist_read_data storage.c:9'), 'io', 2).ko == 0, 'robust: I/O')
    for x, nome in (('NULLCHK layer_mark_dirty ui_time.c:9', 'NULLCHK'), ('FAIL boh', 'riga FAIL non riconosciuta'), ('heap main: used=1 free=1', 'riavvio')):
        t(robusto(rob(4) + righe(x), 'n', 4).ko == 1, 'robust: ' + nome)
    t(robusto(rob(4) + '[12:00:0NULLCHK layer_mark_dirty ui_ti\n', 'n', 4).ko == 1, 'robust: NULLCHK in una riga rovinata')
    t(robusto(rob(4) + 'App fault! {x} PC: 0x1\n', 'n', 4).ko == 1, 'robust: App fault fuori dalle righe dell\'orologio')
    t(robusto(rob(4).replace('CHK n=', 'CHKn='), 'n', 4).ko >= 1 and robusto('', 'n', 1).ko >= 2, 'robust: senza righe CHK, log vuoto')

    # --- scatti su tinta unita: cerchio pieno di blu, un rettangolo bianco
    def scatta(x0, x1, y0, y1, c=4, fondo=lambda x, y: b'\0\x55\xff'):
        rr = [b''.join((b'\0\0\0\0' if margine(x, y) < 0 else (b'\xff\xff\xff' if x0 <= x <= x1 and y0 <= y <= y1 else fondo(x, y)) + b'\xff')[:c] for x in range(LATO)) for y in range(LATO)]
        p = os.path.join(d, 'tinta.png')
        with open(p, 'wb') as f:
            f.write(_png(rr, c))
        return p
    buona = scatta(48, 241, 100, 117)
    png = leggi_png(buona)
    t(tinta('x', png, 6, n=194 * 18).ko == 0 and tinta('x', png, 6, n=9).ko == 1 and tinta('x', png, 6, 0, 90).ko == 1, 'tinta: scatto buono')
    m = min(margine(x, y) for x in (48, 241) for y in (100, 117))
    t(tinta('x', png, m).ko == 0 and tinta('x', png, m + 1).ko == 1, 'tinta: soglia esatta')
    t(tinta('x', leggi_png(scatta(48, 254, 100, 117)), 6).ko == 1 and tinta('x', leggi_png(scatta(48, 241, 100, 117, 3)), 6, n=194 * 18).ko == 0, 'tinta: troppo a destra; PNG senza alfa')
    t(tinta('x', leggi_png(scatta(48, 241, 100, 117, 4, lambda x, y: bytes((x % 256, y % 256, 0)))), 6).righe[0].startswith('KO  x: sfondo a tinta unita'), 'tinta: una foto vera non vale')
    t(tinta('x', (200, 228, 3, []), 6).ko == 1 and tinta('x', leggi_png(scatta(0, -1, 0, 0)), 6).ko == 1, 'tinta: dimensioni, niente inchiostro')
    # un pixel d'inchiostro che lo scatto fa vedere FUORI dal cerchio (alfa piena) e' il difetto peggiore: non si ignora
    w, h, c, rr = leggi_png(scatta(48, 241, 100, 117))
    rr[30] = b'\xff\xff\xff\xff' + rr[30][4:]
    r = tinta('x', (w, h, c, rr), 6)
    t(margine(0, 30) == -1 and r.ko == 1 and any('margine -1 a 0,30' in x for x in r.righe), 'tinta: inchiostro fuori dal cerchio')
    # --- riga di comando
    buona = scatta(48, 241, 100, 117)

    def file(nome, txt):
        p = os.path.join(d, nome)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(txt)
        return p
    b_, g_, r_, dd = file('ora.log', base), file('oraguasta.log', fg), file('rob.log', rob(4)), file('due.log', due)
    el, el2 = file('elenco', '%s 0 160 %d\n%s 0 259 -\n' % (buona, 194 * 18, buona)), file('elenco2', '%s 0 160 9\n' % buona)
    J = '{"0": [1, 0, 2, -1]}'
    for want, args in (
            (0, ['ink', b_]), (1, ['ink', b_, '--min', '17']), (0, ['ink', b_, '--looks', J, '--vuole', 't=10:16a,ub=260', '--vuole', 'ub=161']),
            (1, ['ink', b_, '--looks', '{"0": [1, 4, 2, -1]}', '--vuole', 'ub=161']), (2, ['ink', b_, '--looks', '{"0": [1, -1, 2, -1]}']), (2, ['ink', b_, '--vuole', 'boh=1']),
            (0, ['ink', g_, '--guasto']), (1, ['ink', g_]), (1, ['ink', b_, '--guasto']), (1, ['ink', b_, '--sync', '2']), (2, ['ink']), (1, ['ink', os.path.join(d, 'non_c_e')]),
            (0, ['geo', b_, '--host', host]), (1, ['geo', dd, '--host', host]), (0, ['geo', dd, '--host', host, '--ctx', 'steps=6532', '--ctx', 'steps=99999']),
            (1, ['geo', b_, '--host', host, '--guasto']), (2, ['geo', b_]), (1, ['geo', b_, '--host', host + 'x']), (2, ['geo', b_, '--host', host, '--ctx', 'passi=1']),
            (0, ['geo', dd, '--host', host, '--ctx', 'steps=99999', '--da', str(len(due.splitlines()))]),
            (0, ['robust', r_, '--n', '4']), (1, ['robust', r_, '--n', '5']), (2, ['robust', r_, '--n', '9', '--oltre']), (2, ['robust', r_, '--n', '4', '--almeno', '7']),
            (0, ['robust', file('rob9.log', rob(9)), '--n', '9', '--oltre', '--almeno', '7']), (1, ['robust', file('rob9.log', rob(9)), '--n', '9', '--oltre', '--almeno', '8']),
            (0, ['robust', file('rob9.log', rob(9)), '--n', '9', '--oltre', '--come', r_]), (1, ['robust', file('rob9.log', rob(9)), '--n', '9', '--oltre', '--come', file('rob8.log', rob(99, quante=8))]),
            (1, ['robust', file('rob9.log', rob(9)), '--n', '9', '--oltre', '--come', os.path.join(d, 'non_c_e')]),
            (1, ['robust', r_, '--io', '4']), (2, ['robust', r_]), (1, ['robust', r_, '--n', '4', '--to', '5']),
            (0, ['uguali', b_, b_]), (1, ['uguali', b_, r_]), (2, ['uguali', b_]), (0, ['stato', b_]), (2, ['stato', r_]),
            (0, ['tinta', buona, '--righe', '0-160', '--n', str(194 * 18)]), (1, ['tinta', buona, '--min', '40']), (2, ['tinta', buona, '--righe', '0-260']),
            (0, ['tinta', '--elenco', el]), (1, ['tinta', '--elenco', el2]), (1, ['tinta', '--elenco', file('vuoto', '')]), (1, ['tinta', '--elenco', file('el3', '/non/c_e.png 0 1 -\n')])):
        with contextlib.redirect_stdout(io.StringIO()):
            got = main(args)
        t(got == want, 'riga di comando: uscita %s, attesa %d: %s' % (got, want, ' '.join(map(os.path.basename, args))))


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
    t(sum('rnd: fb B' in r for r in attesi([A, B], FASCE)) == 2 * len(FASCE) and attesi([A], ())[2].endswith('crc=%08x bad=0' % A.crc), 'attesi')

    # le fasce rifatte dai numeri della specifica S22 §3: cima 47, riga info a 125 (alta 22) o 123 (28) piu' 2, specchio alzato di 3
    alta, xl = 125 + 22 + 2 - 47, 123 + 28 + 2 - 47
    t([f[:2] for f in FASCE] == [(47, alta), (LATO - 127, 127), (LATO - 3 - 47 - alta, alta), (47, 124 - 47), (47, xl), (LATO - 3 - 47 - xl, xl)], 'fasce delle disposizioni')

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
        # slot scritto davanti (K=FILE): uno solo occupato, e gli altri devono restare vuoti
        fa, fb = os.path.join(d, 'a.raw6r'), os.path.join(d, 'b.raw6r')
        for nome, b in ((fa, dati), (fb, dati_b)):
            with open(nome, 'wb') as f:
                f.write(b)
        solo3 = leggi_album(['3=' + fb], _Geom)
        t([x and x.crc for x in solo3] == [None] * 3 + [B.crc] and [x.crc for x in leggi_album([fa, fb], _Geom)] == [A.crc, B.crc]
          and [x and x.crc for x in leggi_album([fa, '2=' + fb], _Geom)] == [A.crc, None, B.crc]
          and [x and x.crc for x in leggi_album(['2=' + fb, '0=' + fa], _Geom)] == [A.crc, None, B.crc], 'album: K=FILE, anche in disordine, e i soli file come prima')
        for x in (['12=' + fa], ['1=' + fa, '1=' + fb], ['2=' + fa, fb, '3=' + fb]):
            try:
                leggi_album(x, _Geom)
                t(False, 'album: accettato %s' % x)
            except ValueError:
                t(True, '')
        t(sync(scrivi(giro([3])), 1, [3], solo3).ko == 0 and sync(scrivi(giro([1])), 1, None, solo3).ko == 1, 'sync: slot vuoto fra gli attesi')
        s3 = testa + res(B, 3, 'p') + riga(B.riga_fb(0, LATO))
        t(log(s3, album=solo3, vuole={'res': 1, 'F': 1}).ko == 0 and log(s3.replace('slot=3', 'slot=1'), album=solo3, vuole={'res': 1}).ko > 0,
          'log: foto in uno slot che doveva essere vuoto')
        # due orologi (S23): eliminazioni, foto per un altro orologio, estranee; le ultime due valgono per l'ultimo HELLO
        al = '[11:10:05] pkjs> [album] %s\n'
        due = (pk('HELLO proto=1') + al % 'slot 0,2: foto per un altro orologio (non formato 3)' + al % 'piano: 0 foto, 1 eliminazioni, ordine si\', impostazioni no, estranei [4,7]'
               + pk('ALBUM_DELETE slot 1') + pk('ALBUM_DELETE -> OK') + pk('fine: {"photosOk":0,"photosFailed":0,"settings":null,"order":"OK","deletes":["1:OK"],"photoCodes":[]}'))
        K = ('del_sent', 'del_res', 'altri', 'estranei')
        f = facts(scrivi(due))
        t([f[k] for k in K] == ['1', '1:OK', '0,2', '4,7'], 'flows_parse: due orologi %s' % [f[k] for k in K])
        f = facts(scrivi(due + pk('HELLO proto=1') + al % 'piano: 0 foto, 0 eliminazioni, ordine no, impostazioni no'))
        t([f[k] for k in K] == ['1', '1:OK', '-', '-'], 'flows_parse: secondo HELLO senza altri orologi %s' % [f[k] for k in K])
        f = facts(scrivi(buono))
        t([f[k] for k in K] == ['-'] * 4, 'flows_parse: nessuna traccia di altri orologi %s' % [f[k] for k in K])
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

        # --- pfs: flash sintetica, solo le intestazioni delle pagine
        def flash(**n):
            b = bytearray(b'\xff' * (PFS_BASE + PFS_PAGINE * 4096))
            stati = [v for k, m in n.items() for v in [int(k[1:], 16)] * m]
            for i in range(PFS_PAGINE):
                b[PFS_BASE + i * 4096:PFS_BASE + i * 4096 + 4] = bytes((1, 0x50, 0xff, stati[i] if i < len(stati) else 0xfe))
            return bytes(b)
        piena = flash(xfa=20, xf6=269, xfd=PFS_PAGINE - 289 - 100, xf8=1, xf4=2)        # restano 97 cancellate e 3 eliminate davvero
        t(pfs(io.BytesIO(piena), 100).ko == 0 and pfs(io.BytesIO(piena), 101).ko == 1, 'pfs: soglia; contano libere le eliminate 0xF8 e 0xF4')
        t(any('100 pagine libere su 5264 (in uso 289, perse 4875, altro 0)' in x for x in pfs(io.BytesIO(piena)).righe), 'pfs: conto')
        t('pebble wipe' in pfs(io.BytesIO(piena)).righe[-1] and pfs(io.BytesIO(piena)).ko == 1, 'pfs: il KO dice il rimedio')
        t(pfs(io.BytesIO(flash())).ko == 0, 'pfs: flash appena formattata')
        t(pfs(io.BytesIO(b'\xff' * len(piena))).ko == 1 and pfs(io.BytesIO(piena[:-4096])).ko == 1, 'pfs: flash senza filesystem, o tronca')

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
        fl = file('flash.bin', piena)
        prove = [(0, ['pfs', fl, '--min', '100']), (1, ['pfs', fl]), (1, ['pfs', os.path.join(d, 'non_c_e')]), (2, ['pfs']), (2, ['pfs', fl, '--boh']),
                 (0, ['compatta', s_]), (1, ['compatta', s_, '--vuole']), (1, ['compatta', os.path.join(d, 'non_c_e')]),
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
        prova_ora(t, d)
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
        if cmd in ORA_CMD:
            e = ORA_CMD[cmd](argv[1:], opzioni, rd)
            if e is None:                       # `stato` ha gia' stampato
                return 0
            print('\n'.join(e.righe))
            return 1 if e.ko else 0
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
            e = log(rd(pos[0]), [leggi_foto(p) for p in o.get('demo', [])], leggi_album(o.get('album', [])), vuole,
                    'guasto' in o, o.get('fw'), fasce)
        elif cmd == 'sync':
            pos, o = opzioni(argv[1:], slot=1, album='+')
            e = sync(pos[0], int(pos[1]), [int(k) for k in o['slot'].split(',')] if 'slot' in o else None,
                     leggi_album(o.get('album', [])))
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
        print(__doc__ % (CAMPI_TXT, PFS_MIN) if not str(exc) or isinstance(exc, (IndexError, KeyError)) else 'round_parse.py: %s' % exc)
        return 2
    print('\n'.join(e.righe))
    return 1 if e.ko else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
