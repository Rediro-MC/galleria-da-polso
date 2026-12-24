#!/usr/bin/env python3
"""compare.py RIFERIMENTO NUOVA [CARTELLA_USCITA]  — confronta due corse di gate_core.sh.

RIFERIMENTO e NUOVA sono cartelle qualunque (percorso) oppure etichette sotto GATE_ROOT (di serie ~/galleria-gate/gate):
un argomento senza "/" e' prima di tutto un'etichetta. Nel rapporto A e B sono i nomi delle due cartelle.
Scrive in CARTELLA_USCITA (di serie $GATE_ROOT/cmp_<A>_<B>) REPORT.md e, per ogni screenshot diverso, diff_<nome>.png
(A | B | differenze in rosso). Esce con 0 anche se ci sono differenze: leggere il rapporto; 2 = argomenti sbagliati.
  - build: .text/.data/.bss, statico (+256: costante del 4.33.1, tenuta per i riferimenti), bin, pbpack (sha), pbw, manifest/appinfo, byte dell'header che cambiano
  - screenshot: pixel diversi, riquadro delle differenze, delta massimo per canale
  - heap libero dopo il primo render, log per log
  - log: righe chiave (luma, ui_time, heap, photo, init, sync, ERROR/WARN) normalizzate, diff unificato
Solo lettura sulle due cartelle. Dipendenze: Pillow.
"""
import difflib
import json
import os
import re
import sys

from PIL import Image, ImageChops

G = os.path.abspath(os.path.expanduser(os.environ.get('GATE_ROOT') or '~/galleria-gate/gate'))


def resolve(arg):
    """etichetta sotto GATE_ROOT o percorso -> cartella assoluta"""
    lab = os.path.join(G, arg)
    p = lab if '/' not in arg and os.path.isdir(lab) else os.path.abspath(os.path.expanduser(arg))
    if not all(os.path.isdir(os.path.join(p, s)) for s in ('build', 'shots', 'logs')):
        print('compare.py: %s non e\' una corsa di gate_core.sh (mancano build/, shots/ o logs/)' % p, file=sys.stderr)
        sys.exit(2)
    return p


def platforms(*dirs):
    """piattaforme presenti nei size_<piatt>.txt delle due cartelle (emery e flint per prime)"""
    found = set()
    for d in dirs:
        if os.path.isdir(d):
            found |= set(m.group(1) for m in (re.match(r'^size_(\w+)\.txt$', n) for n in os.listdir(d)) if m)
    return [p for p in ('emery', 'flint') if p in found] + sorted(found - {'emery', 'flint'})


def rd(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return None


def size_table(path):
    """arm-none-eabi-size -A -> {sezione: byte}"""
    out = {}
    txt = rd(path) or ''
    for line in txt.splitlines():
        p = line.split()
        if len(p) >= 2 and p[0].startswith('.') and p[1].isdigit():
            out[p[0]] = int(p[1])
    return out


def summary(path):
    txt = rd(path) or ''
    d = {}
    m = re.search(r'bin (\d+) B sha256 (\w+)', txt)
    if m:
        d['bin'], d['bin_sha'] = int(m.group(1)), m.group(2)
    m = re.search(r'pbpack (\d+) B sha256 (\w+)', txt)
    if m:
        d['pbpack'], d['pbpack_sha'] = int(m.group(1)), m.group(2)
    m = re.search(r'statico\(text\+data\+bss\)=(\d+)', txt)
    if m:
        d['statico'] = int(m.group(1))
    return d


def hexbytes(path):
    """xxd -> bytes"""
    txt = rd(path)
    if txt is None:
        return None
    b = bytearray()
    for line in txt.splitlines():
        m = re.match(r'^[0-9a-f]+: ((?:[0-9a-f]{2,4} ?)+)', line)
        if m:
            b += bytes.fromhex(m.group(1).replace(' ', ''))
    return bytes(b)


def flat(obj, prefix=''):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flat(v, prefix + k + '.'))
    elif isinstance(obj, list):
        out[prefix[:-1]] = json.dumps(obj, sort_keys=True)
    else:
        out[prefix[:-1]] = obj
    return out


def json_diff(pa, pb, skip=()):
    ta, tb = rd(pa), rd(pb)
    if ta is None or tb is None:
        return ['(manca: %s %s)' % ('A' if ta is None else '', 'B' if tb is None else '')]
    try:
        a, b = flat(json.loads(ta)), flat(json.loads(tb))
    except ValueError as e:
        return ['(JSON non valido: %s)' % e]
    lines = []
    for k in sorted(set(a) | set(b)):
        if any(s in k for s in skip):
            continue
        if a.get(k, '<assente>') != b.get(k, '<assente>'):
            lines.append('`%s`: %s -> %s' % (k, str(a.get(k, '<assente>'))[:110], str(b.get(k, '<assente>'))[:110]))
    return lines


KEY = re.compile(r'luma\(|ui_time:|heap|photo:|init:|deinit:|settings|ERROR|WARN|rot\(|batt:|sync:|digits|draw:|tick:|PROBE|malloc|GBitmap|blocks alive|App fault')


def keylines(path, loose=False):
    txt = rd(path)
    if txt is None:
        return None
    out = []
    for line in txt.splitlines():
        if '[PHONESIM]' in line or not KEY.search(line):    # PHONESIM: rumore di pypkjs a ogni screenshot
            continue
        line = re.sub(r'^\[[0-9:]+\] ', '', line)
        if loose:   # togli i numeri che cambiano per natura (ms, heap)
            line = re.sub(r'\b\d+ ms\b', 'N ms', line)
            line = re.sub(r'(used|free|heap|u/f)=?\s?\d+(/\d+)?', r'\1=N', line)
            line = re.sub(r'=\d+ms', '=Nms', line)
        out.append(line[:200])
    return out


def mem_usage(path):
    """blocco MEMORY USAGE senza i passi di waf («[82/87] Compiling …»), che portano il percorso della copia"""
    txt = rd(path)
    return None if txt is None else '\n'.join(l.rstrip() for l in txt.splitlines() if not re.match(r'^\[\d+/\d+\]', l))


def recompiled(txt):
    """False se waf non ha eseguito nessun passo («[n/m] …»): un log cosi' non puo' contenere avvisi"""
    return bool(re.search(r'^\[\d+/\d+\]', txt, re.M))


def build_warnings(txt):
    """avvisi ed errori di un log di build, senza il percorso della copia (work/<etichetta>/apps/ cambia a ogni corsa)"""
    txt = re.sub(r"[^\s'\"`]*/work/[^/\s]+/apps/", '', txt)
    return sorted(set(l.strip()[:400] for l in txt.splitlines() if re.search(r'warning|error|deprecat', l, re.I)
                      and 'new SDK' not in l and 'pebble-tool is available' not in l))


def first_heap(path):
    """heap libero dopo il primo render (il primo del log), o None"""
    m = re.search(r'heap after first render: used=\d+ free=(\d+)', rd(path) or '')
    return int(m.group(1)) if m else None


# scatti dei passi default e variants (stati dinamici compresi): i 72 che fanno fede
GATE_SHOT = re.compile(r'^(default|v|d1|b_anton|l2_anton)_')


def img_diff(pa, pb, outpng):
    a, b = Image.open(pa).convert('RGB'), Image.open(pb).convert('RGB')
    if a.size != b.size:
        return {'size': '%s vs %s' % (a.size, b.size)}
    d = ImageChops.difference(a, b)
    bbox = d.getbbox()
    if bbox is None:
        return {'n': 0}
    px = d.load()
    w, h = a.size
    n, mx = 0, 0
    rows = set()
    mask = Image.new('RGB', a.size, (255, 255, 255))
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p != (0, 0, 0):
                n += 1
                mx = max(mx, max(p))
                rows.add(y)
                mp[x, y] = (255, 0, 0)
    sheet = Image.new('RGB', (w * 3 + 8, h), (128, 128, 128))
    sheet.paste(a, (0, 0)); sheet.paste(b, (w + 4, 0)); sheet.paste(mask, (2 * w + 8, 0))
    sheet.save(outpng)
    rr = sorted(rows)
    return {'n': n, 'pct': 100.0 * n / (w * h), 'bbox': bbox, 'max': mx, 'rows': '%d..%d (%d righe)' % (rr[0], rr[-1], len(rr))}


def main():
    if len(sys.argv) not in (3, 4):
        print(__doc__); sys.exit(2)
    da, db = resolve(sys.argv[1]), resolve(sys.argv[2])
    A, B = os.path.basename(da), os.path.basename(db)
    if A == B:      # due cartelle con lo stesso nome: si distinguono con quella che le contiene
        A, B = (os.path.basename(os.path.dirname(d)) + '-' + os.path.basename(d) for d in (da, db))
    out = os.path.abspath(os.path.expanduser(sys.argv[3])) if len(sys.argv) == 4 else os.path.join(G, 'cmp_%s_%s' % (A, B))
    os.makedirs(out, exist_ok=True)
    R = ['# Confronto del gate: %s -> %s' % (A, B), '']
    ea, eb = rd(os.path.join(da, 'env.txt')) or '', rd(os.path.join(db, 'env.txt')) or ''
    for lab, e in ((A, ea), (B, eb)):
        v = re.search(r'Pebble Tool v[^\n]+', e)
        q = re.search(r'QEMU emulator version[^\n]+', e)
        g = re.search(r'arm-none-eabi-gcc[^\n]+', e)
        pk = re.search(r'^pypkjs \d[^\n]*', e, re.M)
        R.append('- **%s**: %s; %s; %s; %s' % (lab, v.group(0) if v else '?', q.group(0) if q else '?', g.group(0) if g else '?', pk.group(0) if pk else '?'))
    R.append('')

    # ---------------- build
    R += ['## Build', '', '| app/tag | piatt. | grandezza | %s | %s | delta |' % (A, B), '|---|---|---|---:|---:|---:|']
    tags = sorted(set(n for n in os.listdir(os.path.join(da, 'build')) if os.path.isdir(os.path.join(da, 'build', n))))
    notes = []
    for t in tags:
        plats = platforms(os.path.join(da, 'build', t), os.path.join(db, 'build', t))
        for p in plats:
            sa, sb = size_table(os.path.join(da, 'build', t, 'size_%s.txt' % p)), size_table(os.path.join(db, 'build', t, 'size_%s.txt' % p))
            ma, mb = summary(os.path.join(da, 'build', t, 'summary_%s.txt' % p)), summary(os.path.join(db, 'build', t, 'summary_%s.txt' % p))
            if not sa and not sb:
                continue
            for sec in ('.text', '.data', '.bss'):
                va, vb = sa.get(sec), sb.get(sec)
                R.append('| %s | %s | %s | %s | %s | %s |' % (t, p, sec, va, vb, (vb - va) if None not in (va, vb) else '?'))
            for k, lab in (('statico', 'statico'), ('bin', 'pebble-app.bin'), ('pbpack', 'risorse pbpack')):
                va, vb = ma.get(k), mb.get(k)
                extra = ''
                if k == 'statico' and None not in (va, vb):
                    extra = ' (+256: %d -> %d)' % (va + 256, vb + 256)
                if k in ('bin', 'pbpack'):
                    extra = ' sha %s' % ('UGUALE' if ma.get(k + '_sha') == mb.get(k + '_sha') and ma.get(k + '_sha') else 'diverso')
                R.append('| %s | %s | %s | %s | %s | %s%s |' % (t, p, lab, va, vb, (vb - va) if None not in (va, vb) else '?', extra))
            other = sorted((set(sa) | set(sb)) - {'.text', '.data', '.bss'})
            ch = ['%s %s->%s' % (s, sa.get(s), sb.get(s)) for s in other if sa.get(s) != sb.get(s)]
            if ch:
                notes.append('- %s/%s altre sezioni: %s' % (t, p, '; '.join(ch)))
            ha, hb = hexbytes(os.path.join(da, 'build', t, 'header_%s.hex' % p)), hexbytes(os.path.join(db, 'build', t, 'header_%s.hex' % p))
            if ha and hb:
                diffs = [i for i in range(min(len(ha), len(hb))) if ha[i] != hb[i]]
                notes.append('- %s/%s header (primi %d B): %d byte diversi%s' % (t, p, min(len(ha), len(hb)), len(diffs),
                             (': ' + ', '.join('0x%02x %02x->%02x' % (i, ha[i], hb[i]) for i in diffs[:48])) if diffs else ''))
        for name in ['manifest.json', 'appinfo.json'] + [p + '/manifest.json' for p in plats]:
            pa, pb = os.path.join(da, 'build', t, 'pbw', name), os.path.join(db, 'build', t, 'pbw', name)
            if os.path.exists(pa) or os.path.exists(pb):
                dl = json_diff(pa, pb, skip=('timestamp', 'generatedAt'))
                if dl:
                    notes.append('- %s `%s`: ' % (t, name) + ' ; '.join(dl[:20]))
        la, lb = rd(os.path.join(da, 'build', t, 'pbw_listing.txt')), rd(os.path.join(db, 'build', t, 'pbw_listing.txt'))
        if la and lb:
            fa = sorted(l.split()[-1] for l in la.splitlines() if re.match(r'^\s*\d+\s+\d{4}-', l))
            fb = sorted(l.split()[-1] for l in lb.splitlines() if re.match(r'^\s*\d+\s+\d{4}-', l))
            if fa != fb:
                notes.append('- %s file nel .pbw: solo in %s: %s; solo in %s: %s' % (t, A, sorted(set(fa) - set(fb)), B, sorted(set(fb) - set(fa))))
        ua, ub = mem_usage(os.path.join(da, 'build', t, 'memory_usage.txt')), mem_usage(os.path.join(db, 'build', t, 'memory_usage.txt'))
        if ua != ub:
            notes.append('- %s blocco MEMORY USAGE diverso:\n```\n%s\n--- %s\n%s\n```' % (t, (ua or '(assente)').strip(), B, (ub or '(assente)').strip()))
    R += [''] + notes + ['']
    # warning nelle build
    R += ['### Avvisi nei log di build', '']
    for n in sorted(os.listdir(os.path.join(da, 'build'))):
        if not n.endswith('.log'):
            continue
        ta, tb = rd(os.path.join(da, 'build', n)) or '', rd(os.path.join(db, 'build', n))
        if tb is None:
            R.append('- %s: manca in %s' % (n, B)); continue
        wa, wb = build_warnings(ta), build_warnings(tb)
        if recompiled(ta) != recompiled(tb):
            # succede a galleria_clean.log: dopo il passo builds, default lo riscrive con una build che non ricompila
            R.append('- %s: non confrontabile, in %s la build non ha ricompilato (avvisi in %s: %s; in %s: %s)' % (n, B if recompiled(ta) else A, A, wa[:6], B, wb[:6]))
        elif wa != wb:
            R.append('- **%s**: solo %s: %s | solo %s: %s' % (n, A, [w for w in wa if w not in wb][:6], B, [w for w in wb if w not in wa][:6]))
    R.append('')

    # ---------------- screenshot
    R += ['## Screenshot', '', '| file | esito | pixel diversi | % | riquadro (x0,y0,x1,y1) | righe | delta max |', '|---|---|---:|---:|---|---|---:|']
    sa = sorted(n for n in os.listdir(os.path.join(da, 'shots')) if n.endswith('.png'))
    sb = set(n for n in os.listdir(os.path.join(db, 'shots')) if n.endswith('.png')) if os.path.isdir(os.path.join(db, 'shots')) else set()
    same = diff = 0
    equal = set()
    for n in sa:
        if n not in sb:
            R.append('| %s | MANCA in %s | | | | | |' % (n, B)); continue
        r = img_diff(os.path.join(da, 'shots', n), os.path.join(db, 'shots', n), os.path.join(out, 'diff_' + n))
        if 'size' in r:
            R.append('| %s | DIMENSIONI %s | | | | | |' % (n, r['size'])); diff += 1
        elif r['n'] == 0:
            R.append('| %s | identico | 0 | 0 | | | |' % n); same += 1; equal.add(n)
        else:
            R.append('| %s | DIVERSO | %d | %.2f | %s | %s | %d |' % (n, r['n'], r['pct'], r['bbox'], r['rows'], r['max'])); diff += 1
    for n in sorted(sb - set(sa)):
        R.append('| %s | solo in %s | | | | | |' % (n, B))
    miss, extra = len(set(sa) - sb), len(sb - set(sa))
    R += ['', 'Identici: **%d**, diversi: **%d**, mancanti: **%d**, su %d; in piu\' in %s: %d.' % (same, diff, miss, len(sa), B, extra)]
    fixed = [n for n in sa if GATE_SHOT.match(n)]
    R += ['Del gate (`default` + `variants`, a ora fissa): identici **%d su %d**.' % (len(equal & set(fixed)), len(fixed)), '']

    # ---------------- heap (nei diff dei log, qui sotto, i suoi numeri sono coperti da N)
    R += ['## Heap libero dopo il primo render', '']
    nh = nd = 0
    for n in sorted(os.listdir(os.path.join(da, 'logs'))):
        ha, hb = first_heap(os.path.join(da, 'logs', n)), first_heap(os.path.join(db, 'logs', n))
        if ha is None:
            continue
        if hb is None:
            R.append('- `%s`: riga assente in %s' % (n, B)); continue
        nh += 1
        if ha != hb:
            nd += 1; R.append('- `%s`: %d -> %d B (%+d)' % (n, ha, hb, hb - ha))
    R += ['- log confrontati: %d, con heap diverso: **%d**' % (nh, nd), '']

    # ---------------- log
    R += ['## Log (righe chiave)', '']
    for n in sorted(os.listdir(os.path.join(da, 'logs'))):
        if not n.endswith('.log') or n.startswith('make_test') or n.endswith('.first'):
            continue
        ka, kb = keylines(os.path.join(da, 'logs', n), True), keylines(os.path.join(db, 'logs', n), True)
        if kb is None:
            R.append('- `%s`: manca in %s' % (n, B)); continue
        if ka == kb:
            R.append('- `%s`: uguali a meno dei numeri (%d righe chiave)' % (n, len(ka)))
        else:
            ra, rb = keylines(os.path.join(da, 'logs', n)), keylines(os.path.join(db, 'logs', n))
            ud = list(difflib.unified_diff(ka, kb, A, B, lineterm='', n=0))
            R.append('- `%s`: **DIVERSO** (%d -> %d righe chiave)' % (n, len(ra), len(rb)))
            R.append('```diff'); R += ud[:60]; R.append('```')
            if len(ud) > 60:
                R.append('  (altre %d righe di differenza non mostrate)' % (len(ud) - 60))
    R.append('')
    ta, tb = rd(os.path.join(da, 'logs', 'make_test.log')) or '', rd(os.path.join(db, 'logs', 'make_test.log')) or ''
    R += ['## Test host', '', '- %s: %d righe, ultime: `%s`' % (A, len(ta.splitlines()), ' / '.join(ta.strip().splitlines()[-2:])[:200]),
          '- %s: %d righe, ultime: `%s`' % (B, len(tb.splitlines()), ' / '.join(tb.strip().splitlines()[-2:])[:200]), '']
    with open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(R) + '\n')
    print('\n'.join(R))
    print('\n-> %s' % os.path.join(out, 'REPORT.md'))


if __name__ == '__main__':
    main()
