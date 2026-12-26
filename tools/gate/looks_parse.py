#!/usr/bin/env python3
"""looks_parse.py — criteri sul log del passo `looks` di gate_core.sh (AF: aspetto dell'ora foto per foto).

  looks_parse.py coppia LOG LOOK0 LOOK1 RIF0 RIF1 [--pulita]
        un avvio con le due foto demo negli slot 0 e 1 e gli aspetti LOOK0/LOOK1 (parole di look.h, 0x…). RIF0 e RIF1 sono
        i log delle varianti con le stesse impostazioni GENERALI (v_<variante>_<piatt>.log): la decisione di colore
        `luma(photo)` di ogni slot dev'essere la loro, a ogni passaggio. --pulita = build senza hook sullo stesso
        persist: gli aspetti arrivano dal file (`storage: record schema 3`), e nessuna riga `looks:`.
  looks_parse.py scosse LOG N [--da RIGA]
        N cambi di foto da emu-tap, contati dalla riga RIGA (1 = la prima): slot alternati, una sola luma( per cambio
        (di qualunque tipo: D211) e sempre la stessa per slot, una riga look: per cambio con la parola della foto,
        `heap shake` senza deriva dal terzo cambio. Vuole GALLERIA_DEBUG_HEAP=1.
  looks_parse.py heap CORSA PIATTAFORMA...
        numeri dai log lk_p*_<piatt>.log di una cartella di gate_core.sh: `heap shake` per disposizione e disposizione
        precedente, corretto con lo statico (build con gli hook meno lk_pulita).
  looks_parse.py quickview LOG CICLI
        CICLI aperture e chiusure della Quick View in tutto il log: a ogni chiusura `heap qv` dev'essere uguale all'ultimo
        `heap shake` della STESSA foto prima dell'apertura (la strip in piu' e' stata liberata), e cosi' le scosse dopo e
        quelle a Quick View aperta su una foto che non e' «Ora grande» (li' la strip in piu' non serve).
  looks_parse.py soglie CORSA [--vuole statico,primo,misti] PIATTAFORMA...
        soglie di D220 (tabella SOGLIE), una riga di esito per soglia. Una misura che manca e' un KO se e' fra le --vuole
        (gate_core.sh passa quelle dei passi eseguiti), altrimenti una riga `--`.
  looks_parse.py --selftest

Una riga `ok …` o `KO …` per criterio; uscita 0 = tutto ok, 1 = almeno un KO, 2 = argomenti sbagliati.
"""
import glob
import os
import re
import sys
import tempfile

sys.dont_write_bytecode = True          # importato dal repo: niente __pycache__ in tools/gate
from compare import BAD, first_heap, forma, layout_of, new_warnings    # noqa: E402  (stesse parole d'errore e stesse letture del confronto)

RE_LINE = re.compile(r'^\[[0-9:]+\] [\w.]+:\d+> (.*)$')


def watch_lines(text, start=1):
    """messaggi dell'orologio (le righe `pkjs>` non hanno file.c:riga)"""
    out = []
    for raw in text.splitlines()[start - 1:]:
        m = RE_LINE.match(raw)
        if m:
            out.append(m.group(1))
    return out


def events(msgs):
    """una voce per foto letta dal persist: {slot, luma: [...], look: [(slot, raw)], why, free, lay, qv}. In luma c'e'
    OGNI decisione di colore dopo quella foto, tranne la luma(band) di un cambio di Quick View, che si riconosce
    dalla riga `heap qv` subito dopo (una per cambio). lay e font = effettivi, qv = Quick View aperta."""
    ev = []
    lay, font, qv, last = None, None, False, ''
    for m in msgs:
        prec, last = last, m
        a = re.match(r'(?:look: slot=|ui_time: cs=).* lay=(\d+) font=(\d+)', m)
        if a:
            lay, font = int(a.group(1)), int(a.group(2))
            if ev:
                ev[-1]['lay'], ev[-1]['font'] = lay, font
        if m.startswith('heap qv: '):
            qv = not qv
            if ev and ev[-1]['luma'] and prec.startswith('luma(band): '):
                ev[-1]['luma'].pop()
            continue
        a = re.match(r'photo: slot (\d+) persist crc (\w+)', m)
        if a:
            ev.append({'slot': int(a.group(1)), 'crc': a.group(2), 'luma': [], 'look': [], 'why': None, 'free': None,
                       'lay': lay, 'font': font, 'qv': qv})
            continue
        if not ev:
            continue
        cur = ev[-1]
        if m.startswith('luma('):
            cur['luma'].append(m)
        a = re.match(r'look: slot=(\d+) raw=([0-9a-f]{4}) ', m)
        if a:
            cur['look'].append((int(a.group(1)), int(a.group(2), 16)))
        a = re.match(r'rot\((\w+)\): .* slot=(\d+) ', m)
        if a and cur['why'] is None:
            cur['why'], cur['rot_slot'] = a.group(1), int(a.group(2))
        a = re.match(r'heap shake: used=\d+ free=(\d+)', m)
        if a:
            cur['free'] = int(a.group(1))
    return ev


class Esito(object):
    def __init__(self):
        self.ko = 0
        self.righe = []

    def c(self, cond, testo, dett=''):
        if not cond:
            self.ko += 1
        self.righe.append(('ok  ' if cond else 'KO  ') + testo + ((': ' + str(dett)) if dett != '' and not cond else ''))


def no_errors(e, msgs):
    bad = [m for m in msgs if BAD.search(m)]
    e.c(not bad, 'nessun errore, avviso o App fault', ' | '.join(bad[:5]))


def coppia(text, words, refs, pulita=False):
    e = Esito()
    msgs = watch_lines(text)
    no_errors(e, msgs)
    n = sum(1 for m in msgs if m.startswith('heap main: '))
    e.c(n == 1, 'un solo avvio nel log', '%d righe `heap main`' % n)
    dbg = [m for m in msgs if m.startswith('looks: debug -> ')]
    if pulita:
        e.c(not dbg, 'build pulita: nessuna riga `looks:`', dbg[:1])
        e.c(any(m.startswith('storage: record schema 3 (looks)') for m in msgs), 'aspetti nel file (`storage: record schema 3`)')
        sto = next((m for m in msgs if m.startswith('storage: quota=')), '')
        e.c('schema=2 manifest=persist valid=2' in sto, 'chiave 0 = 2 e due foto lette dal persist', sto or 'riga assente')
    else:
        want = 'slot0=%04x slot1=%04x' % words
        e.c(len(dbg) == 1 and dbg[0].startswith('looks: debug -> 0 ') and dbg[0].endswith(want), 'hook applicato (%s)' % want, dbg)
    ref = [next((m for m in watch_lines(t) if m.startswith('luma(photo): ')), None) for t in refs]
    e.c(None not in ref, 'riga luma(photo) nei due log di riferimento', ref)
    ev = events(msgs)
    e.c(set(x['slot'] for x in ev) == {0, 1}, 'viste tutte e due le foto', [x['slot'] for x in ev])
    for s in (0, 1):
        mine = [x for x in ev if x['slot'] == s]
        got = [l for x in mine for l in x['luma']]
        e.c(bool(got) and all(l == ref[s] for l in got), 'slot %d: colore uguale al riferimento, %d volte su %d (%s)'
            % (s, sum(l == ref[s] for l in got), len(got), ref[s]), sorted(set(got)))
    e.c(all(len(x['luma']) == 1 for x in ev), 'una sola decisione di colore per foto', [len(x['luma']) for x in ev])
    chg = ev[1:]        # la foto dell'avvio non ha riga look: (D216)
    e.c(not ev or not ev[0]['look'], 'nessuna riga look: all\'avvio', ev[0]['look'] if ev else '')
    e.c(all(x['look'] == [(x['slot'], words[x['slot']])] for x in chg), 'una riga look: per cambio, con la parola della foto (%d)' % len(chg),
        [(x['slot'], ['%d:%04x' % l for l in x['look']]) for x in chg])
    for s in (0, 1):
        f = [x['free'] for x in ev if x['slot'] == s and x['free'] is not None]
        if f:
            e.righe.append('    heap shake slot %d: free=%s' % (s, ','.join(map(str, f))))
    return e


def scosse(text, n, start=1):
    e = Esito()
    msgs = watch_lines(text, start)
    no_errors(e, msgs)
    ev = events(msgs)
    sh = [x for x in ev if x['why'] == 'shake']
    e.c(len(sh) == n and len(ev) == n, '%d cambi, tutti da scossa' % n, ['%s:%s' % (x['why'], x['slot']) for x in ev])
    seq = [x['slot'] for x in sh]
    e.c(set(seq) == {0, 1} and all(a != b for a, b in zip(seq, seq[1:])), 'slot alternati', seq)
    e.c(all(len(x['luma']) == 1 for x in sh), 'una sola decisione di colore per cambio', [len(x['luma']) for x in sh])
    e.c(all(x['crc'] == 'ok' for x in sh), 'foto lette con CRC ok')
    raws = [set(l for x in sh if x['slot'] == s for l in x['look']) for s in (0, 1)]
    e.c(all(len(x['look']) == 1 and x['look'][0][0] == x['slot'] for x in sh) and all(len(r) == 1 for r in raws),
        'una riga look: per cambio, con parola costante per slot', [(x['slot'], ['%d:%04x' % l for l in x['look']]) for x in sh])
    for s in (0, 1):
        lum = set(l for x in sh if x['slot'] == s for l in x['luma'])
        e.c(len(lum) == 1, 'slot %d: stesso colore a ogni ritorno' % s, sorted(lum))
        free = [x['free'] for i, x in enumerate(sh) if i >= 2 and x['slot'] == s]
        e.c(bool(free) and None not in free and len(set(free)) == 1,
            'slot %d: heap shake costante dal terzo cambio (free=%s)' % (s, '/'.join(str(v) for v in sorted(set(map(str, free))))), free)
    return e


def quickview(text, cicli):
    """la strip A caricata per la Quick View su «Ora grande» va liberata alla chiusura, anche se intanto la foto e' cambiata.
    Perche' la prova valga la chiusura deve avvenire su una foto «Ora grande»: per questo le scosse sono dispari."""
    e = Esito()
    msgs = watch_lines(text)
    slot = lay = None
    aperta, attesi, prima, dopo, altre = False, {}, {}, [], []      # prima = ultimo heap shake per foto a Quick View chiusa
    chiuse, n = [], 0
    for m in msgs:
        a = re.match(r'photo: slot (\d+) persist', m)
        if a:
            slot = int(a.group(1))
        a = re.match(r'(?:look: slot=|ui_time: cs=).* lay=(\d+) ', m)
        if a:
            lay = int(a.group(1))
        a = re.match(r'heap (qv|shake): used=\d+ free=(\d+)', m)
        if not a:
            continue
        free = int(a.group(2))
        if a.group(1) == 'qv':
            aperta = not aperta
            if aperta:
                n += 1
                attesi = dict(prima)
            else:
                chiuse.append((n, slot, lay, free, attesi.get(slot)))
        elif aperta:
            if lay != 1 and slot in attesi:
                altre.append((slot, free, attesi[slot]))
        else:
            if slot in attesi:
                dopo.append((slot, free, attesi[slot]))
            prima[slot] = free
    e.c(n == cicli and len(chiuse) == cicli, 'Quick View aperta e chiusa %d volte' % cicli, '%d aperture, %d chiusure' % (n, len(chiuse)))
    e.c(any(c[2] == 1 for c in chiuse), 'almeno una chiusura su una foto «Ora grande»', [(c[1], c[2]) for c in chiuse])
    for k, s, l, free, want in chiuse:
        e.c(free == want, 'chiusura %d sulla foto %s: heap qv %d = heap shake di prima dell\'apertura' % (k, s, free), want)
    e.c(all(f == w for _, f, w in dopo), 'scosse dopo la chiusura: heap shake come prima dell\'apertura (%d)' % len(dopo),
        ['foto %s: %s, prima %s' % x for x in dopo if x[1] != x[2]])
    e.c(all(f == w for _, f, w in altre), 'scosse a Quick View aperta, foto non «Ora grande»: heap shake come prima dell\'apertura (%d)' % len(altre),
        ['foto %s: %s, prima %s' % x for x in altre if x[1] != x[2]])
    return e


LAY = {0: 'Ora in alto', 1: 'Ora grande', 2: 'Ora in basso'}


def leggi(run, *p):
    try:
        with open(os.path.join(run, *p), encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def statico(run, tag, plat):
    a = re.search(r'statico\(text\+data\+bss\)=(\d+)', leggi(run, 'build', 'galleria_' + tag, 'summary_%s.txt' % plat))
    return int(a.group(1)) if a else None


def logs_lk(run, plat):
    return sorted(glob.glob(os.path.join(run, 'logs', 'lk_p[0-9]*_%s.log' % plat)))


# D220, decise il 25/12/2026 sulle misure della corsa af1a (SDK 4.44, emulatore con fw 4.44.3): sostituiscono D200
SOGLIE = {
    'emery': {'statico': 40000, 'primo_a': 38500, 'primo_b': 33500, 'misti': 31500, 'misti_qv': 24000},
    'flint': {'statico': 45000, 'primo_a': 22000, 'primo_b': 21000, 'misti': 19000, 'misti_qv': 16000},
    # D235 (S21, 26/12/2026), docs/design/galleria-s21-round2.md §8.3: sulla prima misura a mano in emulatore (fw 4.44.3), 42.996,
    # 37.412, 35.452 e 27.872 B; riconfermate dalla corsa s21r di gate_round.sh (26/12/2026). Si cambiano SOLO qui
    'gabbro': {'statico': 40000, 'primo_a': 41500, 'primo_b': 36500, 'misti': 34500, 'misti_qv': 27000},
}
FRANCOIS = 4        # font peggiore di «Ora grande»: senza una sua misura la soglia non e' provata


def soglie(run, plats, vuole=()):
    e = Esito()

    def riga(plat, passo, testo, lim, mis, serve=True):
        """mis = [(byte, da dove)]; serve = c'e' la misura del caso peggiore"""
        tetto = passo == 'statico'
        testo = '%s %s %s %d B' % (plat, testo, '<=' if tetto else '>=', lim)
        if mis:
            v, da = max(mis) if tetto else min(mis)
            e.c(v <= lim if tetto else v >= lim, 'soglia %s: %d B (%s, %d misure)' % (testo, v, da, len(mis)), 'NON RISPETTATA')
        if not mis or not serve:
            t = 'soglia %s: %s' % (testo, 'manca Francois One, il caso peggiore' if mis else 'nessuna misura')
            if passo in vuole:
                e.c(False, t)
            else:
                e.righe.append('--  ' + t)
    for plat in plats:
        s = SOGLIE.get(plat)
        if not s:
            e.c(False, 'soglie di D220 per %s' % plat, 'non decise')
            continue
        st = []
        for tag in ('clean', 'lk_pulita'):
            a = re.search(r'^%s APP MEMORY USAGE$.*?Total footprint in RAM:\s+(\d+) bytes' % plat.upper(),
                          leggi(run, 'build', 'galleria_' + tag, 'memory_usage.txt'), re.M | re.S)
            if a:
                st.append((int(a.group(1)), 'galleria_' + tag))
        riga(plat, 'statico', 'footprint statico della build pulita', s['statico'], st)
        alti, grandi = [], []
        for path in sorted(glob.glob(os.path.join(run, 'logs', '*_%s.log' % plat))):
            name = os.path.basename(path)[:-len('_%s.log' % plat)]
            # solo build senza strumenti di misura: seed, m e lk_p* hanno uno statico piu' grande
            free = first_heap(path) if name.startswith('v_') or name in ('default', 'lk_pulita') else None
            a = re.match(r'lay=(\d+) font=(\d+)', layout_of(path))
            if free is not None and a:
                (grandi if a.group(1) == '1' else alti).append((free, name, int(a.group(2))))
        riga(plat, 'primo', 'primo render, «Ora in alto» e «Ora in basso»', s['primo_a'], [x[:2] for x in alti])
        riga(plat, 'primo', 'primo render, «Ora grande»', s['primo_b'], [x[:2] for x in grandi], any(x[2] == FRANCOIS for x in grandi))
        base = statico(run, 'lk_pulita', plat)
        mis = {False: [], True: []}
        for path in logs_lk(run, plat):
            tag = os.path.basename(path)[:-len('_%s.log' % plat)]
            hook = statico(run, tag, plat)
            if None in (base, hook):
                continue
            ev = events(watch_lines(leggi(run, 'logs', os.path.basename(path))))
            for a, b in zip(ev, ev[1:]):
                if b['free'] is not None and b['lay'] == 1 and a['lay'] != 1:
                    mis[b['qv']].append((b['free'] + hook - base, '%s, font %s' % (tag, b['font']), b['font']))
        for qv, chiave, testo in ((False, 'misti', '«Ora grande» dopo una foto con un\'altra disposizione'),
                                  (True, 'misti_qv', '«Ora grande» dopo un\'altra disposizione, Quick View aperta')):
            riga(plat, 'misti', testo, s[chiave], [x[:2] for x in mis[qv]], any(x[2] == FRANCOIS for x in mis[qv]))
    return e


def heap(run, plats):
    """D217: heap libero dopo ogni cambio di foto, riportato alla build pulita. Uno statico piu' grande di N byte toglie
    N byte di heap, quindi pulita = heap shake + (statico della build con gli hook - statico di lk_pulita)."""
    e = Esito()

    def primo(text):
        a = re.search(r'heap after first render: used=\d+ free=(\d+)', text)
        return int(a.group(1)) if a else None
    for plat in plats:
        base = statico(run, 'lk_pulita', plat)
        e.c(base is not None, '%s: statico di lk_pulita' % plat, 'manca')
        logs = logs_lk(run, plat)
        e.c(bool(logs), '%s: log lk_p*' % plat, 'nessuno')
        for path in logs:
            tag = os.path.basename(path)[:-len('_%s.log' % plat)]
            st = statico(run, tag, plat)
            e.c(st is not None, '%s %s: statico' % (plat, tag), 'manca')
            if None in (st, base):
                continue
            text = leggi(run, 'logs', os.path.basename(path))
            ev = events(watch_lines(text))
            per = {}
            for a, b in zip(ev, ev[1:]):
                if b['free'] is not None:
                    per.setdefault((b['lay'], a['lay'], b['qv']), []).append(b['free'] + st - base)
            e.c(bool(per), '%s %s: righe `heap shake`' % (plat, tag), 'nessuna')
            for (lay, prev, qv), v in sorted(per.items(), key=str):
                e.righe.append('    heap %s %s: «%s» dopo «%s»%s: ultimo %d B, minimo %d B (build pulita, statico %+d; %d misure)'
                               % (plat, tag, LAY.get(lay, lay), LAY.get(prev, prev), ', Quick View aperta' if qv else '',
                                  v[-1], min(v), st - base, len(v)))
            # p1 e pulita partono dalla stessa foto con lo stesso aspetto: la correzione deve dare lo stesso primo render
            a, b = primo(text), primo(leggi(run, 'logs', 'lk_pulita_%s.log' % plat))
            if tag == 'lk_p1' and None not in (a, b):
                e.righe.append('    heap %s lk_p1: primo render corretto %d B, misurato su lk_pulita %d B (scarto %+d: 0 = correzione esatta)'
                               % (plat, a + st - base, b, a + st - base - b))
    return e


# ---------------------------------------------------------------- autotest

def _log(slots, words=(0x13, 0x76), free=(41000, 34000), luma=('m=0 fg=ff', 'm=2 fg=c0'), head=True, why='shake'):
    t = []
    if head:
        t += ['[10:00:00] main.c:16> heap main: used=24 free=99000',
              '[10:00:00] storage.c:350> storage: quota=1048576 album=1 schema=2 manifest=persist valid=2',
              '[10:00:00] model.c:256> looks: debug -> 0 changed=1 slot0=%04x slot1=%04x' % words,
              '[10:00:00] pkjs> [dev] dev server non raggiungibile (HTTP 0)',
              '[10:00:00] ui_photo.c:178> photo: slot 0 persist crc ok 134 ch 3 ms heap 1/2',
              '[10:00:00] model.c:129> rot(init): t=1 int=30 ord=0 shk=0 slot=0 demo=255 valid=2 bad=0',
              '[10:00:00] ui_time.c:990> luma(photo): ' + luma[0]]
    for s in slots:
        t += ['[10:00:01] ui_photo.c:178> photo: slot %d persist crc ok 134 ch 3 ms heap 1/2' % s,
              '[10:00:01] ui_time.c:203> look: slot=%d raw=%04x lay=0 font=0 sty=0 col=0' % (s, words[s]),
              '[10:00:01] ui_time.c:990> luma(photo): ' + luma[s],
              '[10:00:01] model.c:129> rot(%s): t=1 int=30 ord=0 shk=1 slot=%d demo=255 valid=2 bad=0' % (why, s),
              '[10:00:01] model.c:306> heap shake: used=1 free=%d' % free[s]]
    return '\n'.join(t) + '\n'


def selftest():
    ko = tot = 0

    def t(cond, what):
        nonlocal ko, tot
        tot += 1
        if not cond:
            ko += 1
            print('KO   ' + what)
    w = (0x13, 0x76)
    refs = ['[1:1:1] ui_time.c:9> luma(photo): m=0 fg=ff\n', '[1:1:1] ui_time.c:9> luma(photo): m=2 fg=c0\n']
    good = _log([1, 0])
    n = 8
    many = _log([1, 0] * (n // 2), head=False)
    t(coppia(good, w, refs).ko == 0, 'coppia buona')
    t(coppia(good, (0x13, 0x77), refs).ko > 0, 'coppia: parola diversa')
    t(coppia(good.replace('luma(photo): m=2 fg=c0', 'luma(photo): m=1 fg=c0'), w, refs).ko > 0, 'coppia: fascia sbagliata')
    t(coppia(_log([1, 0, 1]).replace('m=2 fg=c0', 'm=2 fg=ff', 1), w, refs).ko > 0, 'coppia: colore tiepido a un solo passaggio')
    t(coppia(_log([0]), w, refs).ko > 0, 'coppia: foto 1 mai vista')
    t(coppia(good + '[1:1:1] ui_digits.c:9> digits: strip 1 size=1 alloc failed (free=2)\n', w, refs).ko == 1, 'coppia: strip fallita')
    t(coppia(good + '[1:1:1] main.c:9> heap main: used=1 free=2\n', w, refs).ko == 1, 'coppia: riavvio')
    pul = '\n'.join(l for l in good.splitlines() if 'looks: debug' not in l)
    t(coppia(pul, w, refs, True).ko == 1, 'pulita: record schema 3 assente')
    t(coppia('[1:1:1] storage.c:342> storage: record schema 3 (looks)\n' + pul, w, refs, True).ko == 0, 'pulita buona')
    t(coppia(good, w, refs, True).ko == 2, 'pulita: hook presente e record assente')
    t(scosse(many, n).ko == 0, 'scosse buone')
    t(scosse(good + many, n, len(good.splitlines()) + 1).ko == 0, 'scosse: --da')
    t(scosse(many, n + 1).ko > 0, 'scosse: una in meno')
    t(scosse(_log([1, 0, 1, 1, 0, 1, 0, 1], head=False), n).ko > 0, 'scosse: slot ripetuto')
    lines = many.splitlines()
    lines[-1] = lines[-1].replace('free=41000', 'free=40992')
    t(scosse('\n'.join(lines), n).ko == 1, 'scosse: deriva di 8 B')
    lines = many.splitlines()
    lines[4] = lines[4].replace('free=34000', 'free=36052')
    t(scosse('\n'.join(lines), n).ko == 0, 'scosse: il primo cambio puo\' avere un heap diverso (cache Health)')
    t(scosse(many.replace('rot(shake)', 'rot(tick)', 1), n).ko > 0, 'scosse: un cambio dal tick')
    t(scosse(many.replace('m=2 fg=c0', 'm=2 fg=ff', 1), n).ko == 1, 'scosse: colore diverso a un ritorno')
    # D211: un solo ridisegno per cambio, e la riga look: c'e' sempre
    band = '[10:00:01] ui_time.c:1189> luma(band): m=3 fg=c0\n'
    qv = band + '[10:00:01] ui_time.c:1210> heap qv: used=1 free=30000\n'
    one = many.splitlines(True)
    t(scosse(''.join(one[:3] + [band] + one[3:]), n).ko > 0, 'scosse: una luma(band) in piu\'')
    t(scosse(''.join(one[:3] + [band.replace('band', 'style')] + one[3:]), n).ko > 0, 'scosse: una luma(style) in piu\'')
    t(scosse(''.join(one[:1] + one[2:]), n).ko == 1, 'scosse: una riga look: mancante')
    t(scosse(many.replace('raw=0076', 'raw=0077', 1), n).ko == 1, 'scosse: parola diversa a un ritorno')
    t(coppia(_log([1]) + qv + qv + _log([0], head=False), w, refs).ko == 0, 'coppia: Quick View aperta e chiusa')
    t(coppia(_log([1]) + band + _log([0], head=False), w, refs).ko > 0, 'coppia: luma(band) senza Quick View')
    t(coppia(_log([1]) + band + qv + _log([0], head=False), w, refs).ko > 0, 'coppia: luma(band) doppia nella Quick View')
    # heap: statico 300 B piu' grande con gli hook; prima e dopo la Quick View
    with tempfile.TemporaryDirectory() as d:
        def wr(txt, *p):
            os.makedirs(os.path.join(d, *p[:-1]), exist_ok=True)
            with open(os.path.join(d, *p), 'w', encoding='utf-8') as f:
                f.write(txt)
        wr('x -> statico(text+data+bss)=30300  +256=1\n', 'build', 'galleria_lk_p1', 'summary_emery.txt')
        lk = _log([1, 0]).replace('raw=0076 lay=0', 'raw=0076 lay=1').replace('raw=0013 lay=0', 'raw=0013 lay=2')
        lk = '[1:1:1] ui_time.c:9> ui_time: cs=1 lay=2 font=3 sty=0\n' + lk
        wr(lk + qv + _log([1], free=(41000, 28000), head=False).replace('lay=0', 'lay=1'), 'logs', 'lk_p1_emery.log')
        t(heap(d, ['emery']).ko > 0, 'heap: lk_pulita assente')
        wr('x -> statico(text+data+bss)=30000  +256=1\n', 'build', 'galleria_lk_pulita', 'summary_emery.txt')
        r = heap(d, ['emery'])
        txt = '\n'.join(r.righe)
        t(r.ko == 0 and '«Ora grande» dopo «Ora in basso»: ultimo 34300 B, minimo 34300 B' in txt, 'heap: correzione dello statico')
        t('«Ora in basso» dopo «Ora grande»: ultimo 41300 B' in txt, 'heap: ritorno al layout A')
        t('Quick View aperta: ultimo 28300 B' in txt, 'heap: Quick View a parte')
        # soglie: gli stessi due log, con Francois One in «Ora grande»; poi la build pulita e le varianti
        lk = (lk + qv + _log([1], free=(41000, 28000), head=False).replace('lay=0', 'lay=1') + qv).replace('font=0', 'font=4')

        def corsa(misto=34000, aperta=28000, grande=34164, alto=39684, tot=31512, font=4):
            wr(lk.replace('free=34000', 'free=%d' % misto).replace('free=28000', 'free=%d' % aperta), 'logs', 'lk_p1_emery.log')
            wr('EMERY APP MEMORY USAGE\nTotal footprint in RAM:         %d bytes / 128.0KB\n' % tot, 'build', 'galleria_clean', 'memory_usage.txt')
            for name, l, f, v in (('v_b', 1, font, grande), ('v_l2', 2, 5, alto), ('seed', 0, 0, 1)):
                wr('[1:1:1] ui_time.c:9> ui_time: cs=2 bt=1 lay=%d font=%d sty=0\n[1:1:1] ui_time.c:9> heap after first render: '
                   'used=1 free=%d\n' % (l, f, v), 'logs', name + '_emery.log')
            return soglie(d, ['emery'], ('statico', 'primo', 'misti'))
        r = corsa()
        t(r.ko == 0 and len(r.righe) == 5 and 'NON' not in '\n'.join(r.righe), 'soglie rispettate (seed non conta)')
        for k, v in (('misto', 31199), ('aperta', 23699), ('grande', 33499), ('alto', 38499), ('tot', 40001)):
            t(corsa(**{k: v}).ko == 1, 'soglie: %s = %d' % (k, v))
            t(corsa(**{k: v + (-1 if k == 'tot' else 1)}).ko == 0, 'soglie: %s sul limite' % k)
        t(corsa(font=0).ko == 1, 'soglie: Francois One mai misurato')
        t(soglie(d, ['flint'], ('statico',)).ko == 1 and soglie(d, ['flint']).ko == 0, 'soglie: misure assenti, volute o no')
        t(soglie(d, ['basalt']).ko == 1, 'soglie: piattaforma senza soglie')
        t(soglie(d, ['gabbro']).ko == 0 and len(soglie(d, ['gabbro']).righe) == 5, 'soglie: gabbro ha le sue')
    # Quick View: 30000 aperta; la chiusura torna all'heap della foto a video
    qa = '[10:00:01] ui_time.c:1210> heap qv: used=1 free=%d\n'
    b = _log([1, 0]).replace('raw=0076 lay=0', 'raw=0076 lay=1')

    def giro(chiusa, slots=(1, 0, 1), dopo=(41000, 34000), aperta=(41000, 28000)):
        x = b + qa % 41000 + _log(list(slots), free=aperta, head=False).replace('raw=0076 lay=0', 'raw=0076 lay=1')
        return x + qa % chiusa + _log([0, 1], free=dopo, head=False).replace('raw=0076 lay=0', 'raw=0076 lay=1')
    t(quickview(giro(34000), 1).ko == 0, 'quickview buona')
    t(quickview(giro(28000), 1).ko == 1, 'quickview: strip non liberata')
    t(quickview(giro(28000, dopo=(35000, 28000)), 1).ko == 2, 'quickview: e nemmeno dopo')
    t(quickview(giro(41000, slots=(1, 0)), 1).ko == 1, 'quickview: chiusa su una foto non «Ora grande»')
    r = quickview(giro(34000, aperta=(35000, 28000)), 1)
    t(r.ko == 1 and r.righe[-1].startswith('KO  scosse a Quick View aperta'), 'quickview: strip tenuta su una foto non «Ora grande»')
    t('(1)' in quickview(giro(34000), 1).righe[-1], 'quickview: la foto «Ora grande» a Quick View aperta non conta')
    t(quickview(giro(34000), 2).ko == 1, 'quickview: un ciclo in meno')
    t(quickview(b, 1).ko == 2, 'quickview: mai aperta')
    # compare.py: un avviso nuovo si conta in qualunque build, comune o no; quelli noti mai, nemmeno in un'altra app
    with tempfile.TemporaryDirectory() as d:
        ld = "/x/ld: warning: `/r/work/%s/apps/%s/build/emery/pebble-app.elf' has a LOAD segment with RWX permissions\n"
        un = '../src/c/main.c:9:7: warning: unused variable \'x\' [-Wunused-variable]\n'

        def nuovi(**extra):
            for c, nomi in (('A', ('clean', 'v')), ('B', ('clean', 'v', 'lk_p1'))):
                os.makedirs(os.path.join(d, c, 'build'), exist_ok=True)
                for n in nomi:
                    with open(os.path.join(d, c, 'build', 'galleria_%s.log' % n), 'w', encoding='utf-8') as f:
                        f.write(ld % (c, 'heapprobe' if (c, n) == ('A', 'v') else 'galleria') + (extra.get(n, '') if c == 'B' else ''))
            return [(n, comune, len(new)) for n, comune, _, new in new_warnings(os.path.join(d, 'A'), os.path.join(d, 'B')) if new]
        t(nuovi() == [], 'avvisi: solo quelli noti')
        t(nuovi(clean=un) == [('galleria_clean.log', True, 1)], 'avvisi: nuovo in una build comune')
        t(nuovi(lk_p1=un) == [('galleria_lk_p1.log', False, 1)], 'avvisi: nuovo in una build che il riferimento non ha')
        t(len(nuovi(clean=un, v=un, lk_p1=un)) == 3, 'avvisi: nuovo in tutte le build')
        # S21: una piattaforma in piu' in package.json porta lo stesso avviso RWX in ogni build; ogni altro avviso si vede
        tondo = (ld % ('B', 'galleria')).replace('/build/emery/', '/build/gabbro/')
        t(nuovi(clean=tondo, v=tondo, lk_p1=tondo) == [], 'avvisi: RWX del linker per una piattaforma che il riferimento non ha')
        altro = tondo.replace('has a LOAD segment with RWX permissions', 'missing .note.GNU-stack section')
        t(nuovi(clean=tondo + altro) == [('galleria_clean.log', True, 1)], 'avvisi: un altro avviso del linker su gabbro')
        t(nuovi(clean=tondo + un) == [('galleria_clean.log', True, 1)], 'avvisi: un avviso del compilatore accanto a RWX')
        note = ld % ('A', 'galleria')
        t(forma(note) == forma(tondo.replace('/work/B/', '/work/A/')) and forma(un) == un and forma(altro) != forma(altro.replace('gabbro', 'emery')),
          'avvisi: forma() toglie la piattaforma solo a RWX')
    print('looks_parse --selftest: %d prove, %d fallite' % (tot, ko))
    return 1 if ko else 0


def main(argv):
    if argv == ['--selftest']:
        return selftest()

    def rd(p):
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read()
    try:
        if argv[0] == 'coppia' and len(argv) in (6, 7) and argv[6:] in ([], ['--pulita']):
            e = coppia(rd(argv[1]), (int(argv[2], 16), int(argv[3], 16)), [rd(argv[4]), rd(argv[5])], len(argv) == 7)
        elif argv[0] == 'scosse' and (len(argv) == 3 or (len(argv) == 5 and argv[3] == '--da')):
            e = scosse(rd(argv[1]), int(argv[2]), int(argv[4]) if len(argv) == 5 else 1)
        elif argv[0] == 'quickview' and len(argv) == 3:
            e = quickview(rd(argv[1]), int(argv[2]))
        elif argv[0] == 'heap' and len(argv) >= 3:
            e = heap(argv[1], argv[2:])
        elif argv[0] == 'soglie' and len(argv) >= 3 and (argv[2] != '--vuole' or len(argv) >= 5):
            vuole = argv[3].split(',') if argv[2] == '--vuole' else []
            if set(vuole) - {'statico', 'primo', 'misti'}:
                raise ValueError
            e = soglie(argv[1], argv[4:] if vuole else argv[2:], vuole)
        else:
            raise IndexError
    except (IndexError, ValueError):
        print(__doc__)
        return 2
    except OSError as exc:
        print('KO  file non leggibile: %s' % exc)
        return 1
    print('\n'.join(e.righe))
    return 1 if e.ko else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
