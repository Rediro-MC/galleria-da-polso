#!/usr/bin/env python3
"""flows_parse.py — legge i log di `pebble install --emulator … --logs` dei passi di gate_flows.sh.

  flows_parse.py json LOG                 tutti i fatti estratti, in JSON (copia accanto al log)
  flows_parse.py kv LOG CHIAVE...         `chiave=valore` su una riga (valori senza spazi: pensati per un diff)
  flows_parse.py times LOG                tempi per F8 (ms del PKJS e dell'orologio, durata della sync)

Righe riconosciute (pebble-tool 5.x):
  [HH:MM:SS] pkjs> ./src/pkjs/index.js:99:0 [sync] …   (pypkjs 2.x: prefisso file:riga)
  [HH:MM:SS] pkjs> [sync] …                             (pypkjs 3.x: senza prefisso)
  [HH:MM:SS] sync.c:381> sync: end …                    (orologio)
Il rumore `[PHONESIM] [WARNING] Exception decoding QemuInboundPacket.footer` e' contato a parte.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True          # importato dal repo: niente __pycache__ in tools/gate
from compare import BAD                 # noqa: E402  (stesso elenco di parole d'errore del confronto)

RE_TS = re.compile(r'^\[(\d\d):(\d\d):(\d\d)\] (.*)$')
RE_PKJS = re.compile(r'^pkjs> (?:(\./src/pkjs/[\w./-]+:\d+:\d+) )?(.*)$')
RE_WATCH = re.compile(r'^([\w.]+):(\d+)> (.*)$')


def compact(s, n=None):
    s = re.sub(r'\s+', '_', s.strip())
    return s[:n] if n else s


def lst(v):
    return ','.join(str(x) for x in v) if v else '-'


class Log:
    def __init__(self, path):
        with open(path, encoding='utf-8', errors='replace') as fh:
            self.lines = fh.read().splitlines()
        self.pkjs, self.watch, self.other = [], [], []
        base, last = 0, None
        for raw in self.lines:
            m = RE_TS.match(raw)
            if not m:
                self.other.append(raw)
                continue
            secs = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            if last is not None and secs + base < last - 43200:     # mezzanotte
                base += 86400
            secs += base
            last = secs
            rest = m.group(4)
            p = RE_PKJS.match(rest)
            if p:
                self.pkjs.append((secs, p.group(2), p.group(1)))
                continue
            w = RE_WATCH.match(rest)
            if w:
                self.watch.append((secs, w.group(1), int(w.group(2)), w.group(3)))
                continue
            self.other.append(raw)


def facts(path):
    lg = Log(path)
    d = {}
    noise = [x for x in lg.pkjs if x[1].startswith('[PHONESIM]')]
    pk = [x for x in lg.pkjs if not x[1].startswith('[PHONESIM]')]
    msgs = [m for (_, m, _) in pk]
    wmsgs = [m for (_, _, _, m) in lg.watch]
    d['install'] = 'ok' if any('App install succeeded' in l for l in lg.lines) else 'no'
    d['pkjs_n'] = len(pk)
    d['phonesim_noise'] = len(noise)
    pref = [p for (_, _, p) in pk if p]
    d['prefix'] = ('yes' if pref else 'no') if pk else 'na'
    d['prefix_sample'] = pref[0] if pref else '-'
    for lab in ('album', 'dev', 'sync', 'config'):
        d['n_' + lab] = sum(1 for m in msgs if m.startswith('[' + lab + ']'))

    def first(prefix, rx=None):
        for m in msgs:
            if m.startswith(prefix):
                if rx is None:
                    return m[len(prefix):]
                mm = re.search(rx, m)
                if mm:
                    return mm.group(1)
        return None

    def every(prefix):
        return [m[len(prefix):] for m in msgs if m.startswith(prefix)]

    r = first('[album] pronto (')
    d['ready'] = compact(r.split('): ', 1)[1]) if r and '): ' in r else '-'
    d['ready_src'] = compact(r.split('): ', 1)[0]) if r and '): ' in r else '-'
    u = first('[dev] dev server non raggiungibile (')
    d['devunreach'] = compact(u.rsplit('): ', 1)[0], 70) if u else '-'
    d['payload'] = '|'.join(compact(x) for x in every('[album] payload ')) or '-'
    d['piano'] = '|'.join(compact(x) for x in every('[album] piano: ')) or '-'
    alb = [m for m in msgs if re.match(r'^\[album\] \d+ foto ', m)]
    d['album_last'] = compact(alb[-1][len('[album] '):]) if alb else '-'
    crcs = [re.search(r'settings crc (0x[0-9a-f]+)', m) for m in msgs if m.startswith('[album] ')]
    crcs = [c.group(1) for c in crcs if c]
    d['crc_last'] = crcs[-1] if crcs else '-'
    hel = every('[sync] HELLO ')
    d['n_hello'] = len(hel)
    d['hello1'] = compact(re.sub(r'open=\d+ms ?', '', hel[0])) if hel else '-'
    d['open_ms'] = lst([re.search(r'open=(\d+)ms', h).group(1) for h in hel if re.search(r'open=(\d+)ms', h)])
    fines = every('[sync] fine: ')
    d['n_fine'] = len(fines)
    d['fine'] = compact(fines[-1]) if fines else '-'
    d['fines'] = '|'.join(compact(f) for f in fines) or '-'
    ok, okms, ld, fail = [], [], [], []
    for m in msgs:
        mm = re.match(r'^\[sync\] foto slot (\d+) OK: (\d+) B in (\d+) messaggi, (\d+) ms', m)
        if mm:
            ok.append('%s:%s:%s' % (mm.group(1), mm.group(2), mm.group(3)))
            okms.append('%s:%s' % (mm.group(1), mm.group(4)))
        mm = re.match(r'^\[sync\] foto slot (\d+) caricata: (\d+) B in (\d+) ms', m)
        if mm:
            ld.append('%s:%s' % (mm.group(1), mm.group(3)))
        mm = re.match(r'^\[sync\] foto slot (\d+) FALLITA \(([^)]*)\)', m)
        if mm:
            fail.append('%s:%s' % (mm.group(1), compact(mm.group(2))))
    d['ok'] = lst(ok)
    d['ok_slots'] = lst(sorted(set(x.split(':')[0] for x in ok), key=int))
    d['ok_ms'] = lst(okms)
    d['load_ms'] = lst(ld)
    d['failed'] = lst(fail)
    d['n_begin'] = sum(1 for m in msgs if m.startswith('[sync] PHOTO_BEGIN slot'))
    d['settings_sent'] = lst([re.search(r'\((\d+) B\)', m).group(1) for m in msgs
                              if m.startswith('[sync] SETTINGS (') and re.search(r'\((\d+) B\)', m)])
    d['settings_res'] = lst(every('[sync] SETTINGS -> '))
    d['order_res'] = lst(every('[sync] ALBUM_ORDER -> '))
    # due orologi sullo stesso telefono (S23, passi D di gate_round.sh). altri / estranei valgono per l'ULTIMO HELLO del log:
    # slot dell'album con una foto per un altro orologio, e slot dell'orologio che il telefono non conosce
    d['del_sent'] = lst(every('[sync] ALBUM_DELETE slot '))
    d['del_res'] = lst([x for f in fines for x in re.findall(r'"(\d+:\w+)"', (re.search(r'"deletes":\[([^\]]*)\]', f) or [''] * 2)[1])])
    altri = estranei = '-'
    for m in msgs:
        if m.startswith('[sync] HELLO '):
            altri = estranei = '-'
        mm = re.match(r'^\[album\] slot ([\d,]+): foto per un altro orologio', m)
        altri = mm.group(1) if mm else altri
        mm = re.match(r'^\[album\] piano: .*, estranei \[([\d,]+)\]', m)
        estranei = mm.group(1) if mm else estranei
    d['altri'], d['estranei'] = altri, estranei
    # aspetto dell'ora per foto (AF): esito di ALBUM_LOOKS e ultimo riepilogo con "looks" ('-' = messaggio mai partito)
    d['looks_res'] = lst(every('[sync] ALBUM_LOOKS -> '))
    lk = [re.search(r'"looks":"([^"]*)"', f) for f in fines]
    d['looks_fine'] = next((m.group(1) for m in reversed(lk) if m), '-')
    # scenari di guasto (F3)
    sc = first('[dev] scenario di guasto "', r'"([^"]+)"')
    d['scen'] = sc or '-'
    d['hook_dup'] = sum(1 for m in msgs if m.startswith('[sync] hook dup'))
    st = [re.search(r'offset (\d+)', m).group(1) for m in msgs if m.startswith('[sync] hook stop')]
    d['hook_stop'] = lst(st)
    d['hook_skip'] = sum(1 for m in msgs if m.startswith('[sync] hook skip'))
    ca = [re.search(r'slot (\d+)', m).group(1) for m in msgs if m.startswith('[dev] scenario crc:')]
    d['crc_alt'] = lst(ca)
    d['crc_err'] = sum(1 for m in msgs if m.startswith('[sync] CRC_ERR'))
    d['seq_err'] = sum(1 for m in msgs if m.startswith('[sync] SEQ_ERR'))
    d['retry'] = lst([re.search(r'nuovo tentativo fra (\d+) s', m).group(1) + 's' for m in msgs
                      if re.search(r'nuovo tentativo fra (\d+) s', m)])
    d['watchdog'] = sum(1 for m in msgs if m.startswith('[sync] nessun evento per'))
    d['abandon'] = sum(1 for m in msgs if 'sync abbandonata' in m)
    # config page (F6)
    d['cfg_open'] = first('[config] apro ', r'\(stato: (\d+) car\.\)') or '-'
    lg_ = first('[config] lang auto=')
    d['cfg_lang'] = compact(lg_) if lg_ is not None else '-'
    mk = first('[config] masks ')
    d['cfg_masks'] = compact(mk) if mk is not None else '-'
    d['cfg_closed'] = first('[config] pagina chiusa: ', r'risposta di (\d+) car\.') or '-'
    d['cfg_nochange'] = sum(1 for m in msgs if m.startswith('[config] pagina chiusa senza modifiche'))
    d['dev_save'] = first('[dev] salvataggio seq ', r'seq (\d+)') or '-'
    # avvisi ed errori
    d['warn_pkjs'] = sum(1 for m in msgs if re.search(r'\bWARN', m))
    d['warn_pkjs_txt'] = compact(next((m for m in msgs if re.search(r'\bWARN', m)), '-'), 80)
    bad = re.compile(r'Error running|JS failed|internal error|Traceback|Exception|TypeError|ReferenceError|'
                     r'SyntaxError|non valido|ERRORE|onDone: |plan ha lanciato')
    errs = [m for m in msgs if bad.search(m)]
    d['err_pkjs'] = len(errs)
    d['err_pkjs_txt'] = compact(errs[0], 80) if errs else '-'
    other_bad = [l for l in lg.other if re.search(r'Traceback|Error|error:|Exception', l)]
    d['err_tool'] = len(other_bad)
    d['err_tool_txt'] = compact(other_bad[0], 80) if other_bad else '-'
    # orologio
    ends = []
    endms = []
    for m in wmsgs:
        mm = re.match(r'^sync: end s=(\d+) c=(\d+) n=(\d+) commit (-?\d+) photo (-?\d+) ch max (-?\d+) avg (-?\d+) heap (\d+)', m)
        if mm:
            ends.append('%s:%s:%s' % mm.group(1, 2, 3))
            endms.append('%s:%s:%s' % (mm.group(1), mm.group(5), mm.group(4)))
    d['w_end'] = lst(ends)
    d['w_end_ms'] = lst(endms)
    ctl = [re.match(r'^sync: msg=(\d+) f=\w+ -> act=(-?\d+) out=(\d+) code=(\d+)', m) for m in wmsgs]
    ctl = [c for c in ctl if c]
    d['w_msg'] = lst(['%s:%s' % (c.group(1), c.group(4)) for c in ctl])
    d['w_msg10'] = lst([c.group(4) for c in ctl if c.group(1) == '10'])
    d['w_msg13'] = lst([c.group(4) for c in ctl if c.group(1) == '13'])
    per = [re.match(r'^photo: slot (\d+) persist crc (\w+)', m) for m in wmsgs]
    d['w_persist'] = lst(['%s:%s' % p.group(1, 2) for p in per if p])
    st_ = [p.group(2) for p in per if p]      # senza lo slot: quale foto si carica dipende dall'ora del PC
    d['w_crc'] = ('MISMATCH' if any(x != 'ok' for x in st_) else 'ok') if st_ else 'none'
    # la riga `quota=`: prima possono uscire `record schema 3 (looks)` o, dalla 1.2.0, `manifest invalid … ignored`
    sto = next((m for m in wmsgs if m.startswith('storage: quota=')), None) \
        or next((m for m in wmsgs if m.startswith('storage: ')), None)
    if sto:
        mm = re.search(r'manifest=(\S+) valid=(\d+)', sto)
        d['w_storage'] = ('manifest=%s,valid=%s' % mm.group(1, 2)) if mm else compact(sto)
    else:
        d['w_storage'] = '-'
    # schema del RECORD letto all'avvio, non quello della chiave 0 (che resta 2): 3 = almeno un aspetto per foto nel
    # file, 2 = nessuno, - = nessun record valido (file nuovo, o record schema 3 letto dalla 1.2.0)
    if any(m.startswith('storage: record schema 3') for m in wmsgs):
        d['w_schema'] = '3'
    else:
        d['w_schema'] = '2' if sto and 'manifest=persist' in sto else '-'
    # chiave 0 del file, cioe' `schema=` della riga `quota=`: se la 1.2.0 trovasse un valore che non conosce AZZEREREBBE il
    # file invece di ignorare il solo record, e w_schema e w_storage sarebbero gli stessi (F11.4)
    mm = re.search(r'\bschema=(\d+)', sto or '')
    d['w_key0'] = mm.group(1) if mm else '-'
    # look: e luma(: dipendono dalla foto a video, cioe' dall'ora del PC se l'emulatore parte a freddo: nel SUMMARY solo a
    # emulatore caldo (F9-F11). look = colore deciso a freddo dopo un cambio di aspetto dal vivo, style = sola palette
    lo = [m for m in wmsgs if m.startswith('look: ')]
    d['w_look_n'] = len(lo)
    for why in ('look', 'style', 'band'):
        d['w_luma_' + why] = sum(1 for m in wmsgs if m.startswith('luma(%s): ' % why))
    d['w_look'] = compact(lo[-1][len('look: '):]) if lo else '-'
    se = next((m for m in wmsgs if m.startswith('settings: ')), None)
    d['w_settings'] = compact(se[len('settings: '):]) if se else '-'
    ui = [m for m in wmsgs if m.startswith('ui_time: cs=')]
    if ui:
        parts = []
        for k in ('lay', 'font', 'sty', 'mode', 'band'):
            mm = re.search(r'\b%s=(\d+)' % k, ui[-1])
            parts.append('%s=%s' % (k, mm.group(1) if mm else '?'))
        d['w_ui'] = ','.join(parts)
    else:
        d['w_ui'] = '-'
    lu = [m for m in wmsgs if m.startswith('luma(')]
    if lu:
        mm = re.match(r'^luma\((\w+)\).*fg=(\w+) halo=(\d)', lu[-1])
        d['w_luma'] = ('%s:fg=%s,halo=%s' % mm.group(1, 2, 3)) if mm else compact(lu[-1], 60)
    else:
        d['w_luma'] = '-'
    d['w_idle'] = sum(1 for m in wmsgs if 'idle -> IDLE' in m)
    # `30 s idle -> IDLE` e' contato in w_idle: nello scenario interrupt di F3 e' cio' che si vuole vedere
    wbad = [m for m in wmsgs if BAD.search(m) and 'idle -> IDLE' not in m]
    d['w_err'] = len(wbad)
    d['w_err_txt'] = compact(wbad[0], 80) if wbad else '-'
    w_fw = next((m for m in wmsgs if m.startswith('watch: fw ')), None)
    d['w_fw'] = compact(w_fw[len('watch: '):]) if w_fw else '-'
    # tempi (F8)
    t_sync = next((s for (s, m, _) in pk if m.startswith('[sync] ')), None)
    t_fine = [s for (s, m, _) in pk if m.startswith('[sync] fine: ')]
    t_end = [s for (s, _, _, m) in lg.watch if m.startswith('sync: end ')]
    d['dur_s'] = (t_fine[-1] - t_sync) if (t_sync is not None and t_fine) else '-'
    d['dur_end_s'] = (t_end[-1] - t_sync) if (t_sync is not None and t_end) else '-'
    tf = path + '.times'
    marks = {}
    if os.path.exists(tf):
        with open(tf) as fh:
            for line in fh:
                p = line.split()
                if len(p) == 2 and (p[0] not in marks or p[0] == 'done'):   # done: l'ultima (= condizione del passo)
                    marks[p[0]] = int(p[1])
    d['poll_ms'] = (marks['done'] - marks['first_ready']) if ('done' in marks and 'first_ready' in marks) else '-'
    d['boot_ms'] = (marks['install_ok'] - marks['start']) if ('install_ok' in marks and 'start' in marks) else '-'
    return d


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('json', 'kv', 'times'):
        print(__doc__)
        return 2
    cmd, path = sys.argv[1], sys.argv[2]
    if not os.path.exists(path):
        if cmd == 'kv':
            print(' '.join('%s=nolog' % k for k in sys.argv[3:]))
        return 1
    d = facts(path)
    if cmd == 'json':
        print(json.dumps(d, indent=1, ensure_ascii=True))
    elif cmd == 'kv':
        print(' '.join('%s=%s' % (k, d.get(k, '?')) for k in sys.argv[3:]))
    else:
        keys = ('load_ms', 'ok_ms', 'ok', 'w_end_ms', 'open_ms', 'dur_s', 'dur_end_s', 'poll_ms', 'boot_ms')
        print(' '.join('%s=%s' % (k, d.get(k, '?')) for k in keys))
    return 0


if __name__ == '__main__':
    sys.exit(main())
