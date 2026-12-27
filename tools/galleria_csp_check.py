#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""galleria_csp_check.py - la config page di Galleria sotto la CSP dell'app Pebble (S20, spec 2.6).

A CHE SERVE
-----------
Con il manifest 2 l'app Pebble per Android applica alla pagina di configurazione una
Content-Security-Policy ricavata dai domini dichiarati (per Galleria: nessuno). Prima di ogni
script della pagina esegue anche `realm_guard.js` (toglie Worker e WebRTC, limita WebSocket): quello
c'e' gia' oggi per tutte le app, manifest 1 compreso, quindi la corsa «senza» e' la pagina nuda, non
la situazione della 1.1.0. Questo strumento apre la pagina VERA in Firefox headless due volte per
piattaforma (emery, flint e gabbro), una senza e una con CSP + realm_guard, in ciascuna carica la stessa
foto sintetica, la salva, e pretende che le due corse siano uguali:
  * stesso ritorno della pagina (l'URL `pebblejs://close#...`), e dentro c'e' davvero UNA foto nel
    formato giusto, non uniforme, con il CRC-32 dei suoi dati e la miniatura JPEG;
  * stessi screenshot a pagina intera, byte per byte, in tre momenti (avvio, editor, foto messa);
  * nessun errore JavaScript e nessuna violazione della CSP, salvo la richiesta di CONTROLLO che
    lo strumento fa di proposito a un server locale: senza CSP deve arrivare, con la CSP deve
    essere bloccata. Se non lo e', la CSP non era attiva e la prova non varrebbe niente.

COME FUNZIONA
-------------
Tutto in una cartella di lavoro fuori dal repo: copia di `src/pkjs`, pagina rigenerata dai
sorgenti (`build_config_page.py --out` verso la copia: il config_page.js del repo non si tocca),
poi node carica l'index.js vero con un finto runtime del telefono e ne prende l'URL `data:`. CSP e
realm_guard vengono inseriti nell'HTML di quell'URL. Niente pebble, niente emulatore.

LIMITI: Firefox non e' la WebView di Android, e la CSP sta nell'HTML invece di essere inserita
dall'app a inizio documento (dove uno script crea un secondo <head>); gli altri script dell'app
(window.Pebble, localStorage) non ci sono, ma la pagina non li usa; l'album e' vuoto, quindi gli URL
lunghi (12 foto) e le miniature gia' presenti non sono provati; la chiusura `pebblejs://close` viene
letta, non eseguita; la foto passa da createImageBitmap, quindi il ripiego della pagina con un URL
`blob:` non e' provato (percio' `--without blob:` esce 0). La prova
che chiude la questione resta quella sul telefono (docs/design/galleria-s20-prova-android.md).
iPhone non e' coperto (li' l'app usa un content blocker, non la CSP).

realm_guard.js NON sta nel repo: e' GPL-3.0 (coredevices/mobileapp), il repo e' MIT. Qui ci sono
indirizzo e SHA-256; il file si scarica una volta con --fetch-guard, o si indica con --realm-guard.

Uso:
  galleria_csp_check.py --fetch-guard            # prima volta: scarica realm_guard.js se manca
  galleria_csp_check.py                          # emery, flint e gabbro
  galleria_csp_check.py --platform emery --keep  # una sola piattaforma, tiene i file di lavoro
  galleria_csp_check.py --without "'unsafe-inline'"   # controprova: CSP piu' stretta, DEVE uscire 1
  galleria_csp_check.py --without data:          # idem, DEVE uscire 1

Uscita: 0 tutto coincide; 1 qualcosa e' diverso o la pagina non funziona; 2 manca un prerequisito
(Firefox, geckodriver, node, realm_guard.js con l'hash atteso) o le opzioni sono sbagliate; 143
fermato da SIGTERM (`timeout`, kill), dopo aver chiuso Firefox e tolto i file di lavoro.
"""

import argparse
import base64
import hashlib
import http.server
import json
import os
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import galleria_browser as gb  # noqa: E402

APP_DIR = os.path.join(os.path.dirname(HERE), 'apps', 'galleria')

# ---------------------------------------------------------------- dall'app mobile ----
# Fonte: https://github.com/coredevices/mobileapp, tag 2.2.0.5 (commit d35158ce del
# 15/12/2026, versione del Play Store al 24/12/2026; i due file sono uguali anche nel commit e806799a
# del 22/12; CSP e guard sono gli stessi nei tag 2.0.0, 2.1.0, 2.1.2 e 2.2.0). DA RIALLINEARE se
# l'app cambia: rileggere i due file nel tag nuovo, poi aggiornare MOBILEAPP_TAG, CSP e GUARD_SHA256.
#   CSP:         pebble/src/androidMain/kotlin/coredevices/pebble/ui/WatchappSettingsScreen.android.kt,
#                configPageNetwork(), con la lista dei domini concessi vuota (`allowed` = 'none').
#   realm_guard: libpebble3/src/androidMain/assets/realm_guard.js, chiamato da configNetworkJs()
#                nello stesso file .kt; `allowed` vero = mayLoad(url), qui sempre falso.
MOBILEAPP_TAG = '2.2.0.5'
CSP = ("default-src 'none' 'unsafe-inline' 'unsafe-eval' data: blob:; connect-src 'none'; "
       "frame-src 'none'; worker-src 'none'; object-src 'none'; form-action 'none' pebblejs:")
GUARD_PATH = 'libpebble3/src/androidMain/assets/realm_guard.js'
GUARD_URL = 'https://raw.githubusercontent.com/coredevices/mobileapp/%s/%s' % (MOBILEAPP_TAG, GUARD_PATH)
GUARD_SHA256 = 'f0bdd67836117c9305b64131664d0ed0bbb3fbc7aa1920de6353082f010a8f66'
GUARD_CALL = '\n__pebbleGuardRealms(globalThis, function () { return false; }, false);\n'
GUARD_FILE = '~/galleria-gate/csp/realm_guard_%s.js' % MOBILEAPP_TAG

# fmt e byte della foto (raw6 / raw1 / raw6r)
FORMATS = {'emery': (1, 34200), 'flint': (2, 3024), 'gabbro': (3, 40680)}
WAIT = 20.0
STOP = threading.Event()                                # alzato da SIGTERM

# Finto runtime del telefono: cattura l'URL che index.js passa a Pebble.openURL.
MKURL_JS = r"""
var path = require('path'), fs = require('fs'), Module = require('module');
var root = process.argv[2], plat = process.argv[3], out = process.argv[4];
var H = {}, store = {}, url = null;
Object.defineProperty(global, 'localStorage', { configurable: true, value: {
  getItem: function (k) { return k in store ? store[k] : null; },
  setItem: function (k, v) { store[k] = String(v); },
  removeItem: function (k) { delete store[k]; } } });
global.XMLHttpRequest = function () { console.error('XHR in modalita telefono'); process.exit(3); };
global.Pebble = {
  platform: 'pebble',
  addEventListener: function (n, f) { (H[n] = H[n] || []).push(f); },
  removeEventListener: function () {},
  getActiveWatchInfo: function () {
    return { platform: plat, language: 'it_IT', model: 'x', firmware: { major: 4, minor: 48, patch: 3, suffix: '' } };
  },
  sendAppMessage: function (d, ok) { setTimeout(function () { if (ok) { ok({}); } }, 1); return 1; },
  openURL: function (u) { url = u; }
};
var names = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).pebble.messageKeys, keys = {};
names.forEach(function (k, i) { keys[k] = 10000 + i; });
var mk = path.join(root, 'message_keys.js');
fs.writeFileSync(mk, 'module.exports = ' + JSON.stringify(keys) + ';');
var resolve = Module._resolveFilename;
Module._resolveFilename = function (r) { return r === 'message_keys' ? mk : resolve.apply(this, arguments); };
require(path.join(root, 'src/pkjs/index.js'));
(H.ready || []).forEach(function (f) { f({}); });
setTimeout(function () {
  (H.showConfiguration || []).forEach(function (f) { f({}); });
  if (!url) { console.error('openURL mai chiamato'); process.exit(4); }
  fs.writeFileSync(out, url);
  process.exit(0);
}, 200);
"""

# Prima di tutto il resto, in tutte e due le corse: violazioni ed errori della pagina.
WATCH_JS = ("window.__v=[];window.__err=[];"
            "document.addEventListener('securitypolicyviolation',function(e){"
            "__v.push(e.effectiveDirective+' '+e.blockedURI)});"
            "window.addEventListener('error',function(e){"
            "__err.push(String(e.message||('risorsa '+(e.target&&e.target.tagName))))},true);"
            "window.addEventListener('unhandledrejection',function(e){__err.push('promise '+e.reason)});")

CONTROL_JS = ("var done=arguments[1];fetch(arguments[0],{mode:'no-cors'})"
              ".then(function(){done('passata')},function(){done('bloccata')});")


class Missing(Exception):
    """Prerequisito assente: uscita 2."""


class Failed(Exception):
    """La prova non passa: uscita 1."""


# ------------------------------------------------------------------ preparazione ----

def load_guard(path, fetch):
    path = os.path.abspath(os.path.expanduser(path))
    if not os.path.isfile(path):
        if not fetch:
            raise Missing('realm_guard.js non trovato in %s: lanciare una volta con --fetch-guard '
                          '(scarica %s) o indicarlo con --realm-guard' % (path, GUARD_URL))
        try:
            with urllib.request.urlopen(GUARD_URL, timeout=30) as resp:
                raw = resp.read()
        except OSError as exc:
            raise Missing('download di %s fallito: %s' % (GUARD_URL, exc))
        if hashlib.sha256(raw).hexdigest() == GUARD_SHA256:     # mai salvare un file sbagliato
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as fh:
                fh.write(raw)
    else:
        with open(path, 'rb') as fh:
            raw = fh.read()
    got = hashlib.sha256(raw).hexdigest()
    if got != GUARD_SHA256:
        raise Missing('realm_guard.js (%s) non e\' quello del tag %s: SHA-256 %s, atteso %s. Se l\'app '
                      'e\' cambiata riallineare le costanti in testa allo strumento'
                      % (path, MOBILEAPP_TAG, got, GUARD_SHA256))
    return raw.decode('utf-8')


def tighten(csp, tokens):
    """Toglie i token dalla CSP; un token che non c'e' e' un errore (controprova finta)."""
    parts = [d.split() for d in csp.split(';')]
    for tok in tokens:
        if not any(tok in d[1:] for d in parts):
            raise Missing('--without %s: la CSP non contiene questo token' % tok)
        parts = [[d[0]] + [t for t in d[1:] if t != tok] for d in parts]
    return '; '.join(' '.join(d if len(d) > 1 else d + ["'none'"]) for d in parts)


def synthetic_png(path, w=900, h=1100):
    """Foto deterministica (sfumature + righe): solo stdlib, stessi pixel a ogni corsa."""
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            rows += bytes((x * 255 // w, y * 255 // h, ((x // 60 + y // 60) % 2) * 160 + 40))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    with open(path, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
                 chunk(b'IDAT', zlib.compress(bytes(rows), 6)) + chunk(b'IEND', b''))


def run_cmd(cmd, what):
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Failed('%s: %s' % (what, exc))
    if res.returncode != 0:
        raise Failed('%s: uscita %d\n%s' % (what, res.returncode,
                                            res.stdout.decode('utf-8', 'replace')[-1500:]))


def build_urls(work, platforms, node):
    """URL data: veri, dai sorgenti di oggi, uno per piattaforma."""
    root = os.path.join(work, 'app')
    pkjs = os.path.join(root, 'src', 'pkjs')
    shutil.copytree(os.path.join(APP_DIR, 'src', 'pkjs'), pkjs,
                    ignore=shutil.ignore_patterns('config', 'config_page.js', '*.md'))
    shutil.copy2(os.path.join(APP_DIR, 'package.json'), root)
    run_cmd([sys.executable, os.path.join(HERE, 'build_config_page.py'),
             '--out', os.path.join(pkjs, 'config_page.js')], 'build_config_page.py')
    script = os.path.join(work, 'mkurl.js')
    with open(script, 'w', encoding='utf-8') as fh:
        fh.write(MKURL_JS)
    urls = {}
    for plat in platforms:
        out = os.path.join(work, 'url_%s.txt' % plat)
        run_cmd([node, script, root, plat, out], 'URL della pagina (%s)' % plat)
        with open(out, encoding='utf-8') as fh:
            urls[plat] = fh.read()
    return urls


def instrument(url, csp, guard):
    """Inserisce in testa all'HTML il registratore e, se csp non e' None, realm_guard e CSP.

    La CSP viene DOPO i due script: nell'app gli script iniettati non le sono soggetti, e una CSP
    senza 'unsafe-inline' deve fermare la pagina, non il registratore."""
    prefix, rest = url.split(';base64,', 1)
    body, state = rest.split('#', 1)
    page = base64.b64decode(body).decode('utf-8')
    if page.count('<head>') != 1:
        raise Failed('la pagina non ha un solo <head>: iniezione impossibile')
    extra = '<script>' + WATCH_JS + '</script>'
    if csp is not None:
        extra += '<script>' + guard + GUARD_CALL + '</script>'
        extra += '<meta http-equiv="Content-Security-Policy" content="%s">' % csp
    page = page.replace('<head>', '<head>' + extra)
    return prefix + ';base64,' + base64.b64encode(page.encode('utf-8')).decode('ascii') + '#' + state


class ControlServer(object):
    """Server locale della richiesta di controllo; conta le richieste per percorso."""

    def __init__(self):
        hits = self.hits = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                hits.append(self.path)
                self.send_response(200)
                self.send_header('Content-Length', '2')
                self.end_headers()
                self.wfile.write(b'ok')

            def log_message(self, *_args):
                pass

        self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)   # porta libera
        self.base = 'http://127.0.0.1:%d' % self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


# ------------------------------------------------------------------------- corsa ----

def drive(br, url, photo, shots, control):
    """Una corsa intera; ritorna quello che si confronta."""
    res = {'shots': {}}

    def shot(name):
        path = '%s_%s.png' % (shots, name)
        br.screenshot(path, full=True)
        with open(path, 'rb') as fh:
            res['shots'][name] = hashlib.sha256(fh.read()).hexdigest()

    br.open(url)
    br.wait_for("js:return !!(window.GalPage && GalPage.state);", timeout=WAIT)
    br.exec('window.__nav = null; GalPage.setNavigate(function (u) { window.__nav = u; }); return true;')
    res['mode'] = br.exec('return GalPage.mode();')
    res['worker'] = br.exec('return typeof Worker;')
    res['control'] = br.exec_async(CONTROL_JS, [control], timeout=WAIT)
    shot('1_avvio')
    br.set_file('#file', photo)
    br.wait_for('js:return !!(GalPage.editorOpen && GalPage.editor.last);', timeout=WAIT)
    shot('2_editor')
    br.click('#save')                               # editor aperto: «Usa questa foto»
    br.wait_for('js:return !GalPage.editorOpen && GalPage.added.length === 1;', timeout=WAIT)
    # le miniature delle tessere devono essere decodificate prima dello scatto
    br.wait_for('js:return [].every.call(document.images, function (i) { return i.complete; });', timeout=WAIT)
    res['images'] = br.exec('return [].filter.call(document.images, function (i) '
                            '{ return i.naturalWidth > 0; }).length;')
    shot('3_foto')
    br.click('#save')                               # «Salva»
    br.wait_for('js:return !!window.__nav;', timeout=WAIT)
    res['nav'] = br.exec('return window.__nav;')
    res['violations'] = br.exec('return window.__v;')
    res['errors'] = br.exec('return window.__err;')
    return res


def check_payload(nav, plat):
    """Il ritorno contiene davvero una foto: due corse ugualmente rotte non sono un verde."""
    head = 'pebblejs://close#'
    if not nav.startswith(head):
        return 'ritorno inatteso: %r' % nav[:60]
    try:
        photos = json.loads(urllib.parse.unquote(nav[len(head):])).get('photos') or []
    except (ValueError, AttributeError) as exc:
        return 'ritorno non leggibile (%s)' % exc
    want = FORMATS[plat]
    if len(photos) != 1 or (photos[0].get('fmt'), photos[0].get('len')) != want:
        return 'nel ritorno non c\'e\' una sola foto fmt %d da %d byte' % want
    raw = base64.urlsafe_b64decode(photos[0]['data'] + '==')
    if len(raw) != want[1]:
        return 'i dati della foto non sono %d byte' % want[1]
    if len(set(raw)) < 2:
        return 'la foto e\' tutta di un colore: decodifica fallita'
    if zlib.crc32(raw) != photos[0].get('crc'):     # pipeline.js:crc32 = CRC-32 zlib dei byte grezzi
        return 'il CRC della foto non corrisponde ai dati'
    # se makeThumb fallisce la pagina aggiunge la foto lo stesso, senza `thumb` e senza errori
    if not str(photos[0].get('thumb') or '').startswith('data:image/jpeg'):
        return 'manca la miniatura della foto'
    return None


def compare(plat, free, app, control, hits):
    """Lista dei problemi (vuota = coincide tutto)."""
    bad = []
    for name, r in (('senza CSP', free), ('con CSP', app)):
        if r['mode'] != 'phone':
            bad.append('%s: la pagina non e\' in modalita\' telefono (%s)' % (name, r['mode']))
        if r['errors']:
            bad.append('%s: errori nella pagina: %s' % (name, '; '.join(r['errors'][:5])))
        why = check_payload(r['nav'], plat)
        if why:
            bad.append('%s: %s' % (name, why))
    if free['violations']:
        bad.append('senza CSP: violazioni inattese: %s' % free['violations'])
    mine = [v for v in app['violations'] if v.startswith('connect-src ' + control)]
    other = [v for v in app['violations'] if v not in mine]
    if other:
        bad.append('con CSP: %d violazioni della pagina: %s' % (len(other), '; '.join(sorted(set(other))[:5])))
    # controlli della prova stessa
    if free['control'] != 'passata' or hits[0] != 1:
        bad.append('controllo: senza CSP la richiesta doveva arrivare (%s, %d arrivi)' % (free['control'], hits[0]))
    if app['control'] != 'bloccata' or hits[1] != 0 or len(mine) != 1:
        bad.append('controllo: la CSP non era attiva (%s, %d arrivi, %d violazioni)'
                   % (app['control'], hits[1], len(mine)))
    if free['worker'] != 'function' or app['worker'] != 'undefined':
        bad.append('controllo: realm_guard non era attivo (Worker: %s / %s)' % (free['worker'], app['worker']))
    # confronto
    if free['nav'] != app['nav']:
        bad.append('ritorno diverso: %d e %d caratteri' % (len(free['nav']), len(app['nav'])))
    if free['images'] != app['images']:
        bad.append('immagini caricate: %d senza CSP, %d con' % (free['images'], app['images']))
    for name in sorted(free['shots']):
        if free['shots'][name] != app['shots'][name]:
            bad.append('screenshot %s diverso' % name)
    return bad


def check_platform(plat, url, csp, guard, photo, work, server):
    runs = []
    hits = []
    for tag, policy in (('senza', None), ('con', csp)):
        check_stop()
        control = '%s/controllo-%s-%s' % (server.base, plat, tag)
        page = instrument(url, policy, guard)
        with gb.Browser() as br:                    # sessione nuova: nessuno stato in comune
            try:
                runs.append(drive(br, page, photo, os.path.join(work, '%s_%s' % (plat, tag)), control))
            except gb.BrowserError as exc:
                seen = ''
                try:
                    got = [v for v in br.exec('return window.__v;') or [] if server.base not in v]
                    seen = '; violazioni (%d): %s' % (len(got), ', '.join(sorted(set(got))[:5]) or '-')
                except gb.BrowserError:
                    pass
                return ['%s CSP: la pagina non arriva in fondo: %s%s' % (tag, exc, seen)]
        hits.append(server.hits.count('/controllo-%s-%s' % (plat, tag)))
    bad = compare(plat, runs[0], runs[1], server.base, hits)
    nav = runs[0]['nav']
    print('%s: URL %d caratteri; ritorno %d caratteri, SHA-256 %s; %d immagini, %d screenshot'
          % (plat, len(url), len(nav), hashlib.sha256(nav.encode('utf-8')).hexdigest()[:16],
             runs[0]['images'], len(runs[0]['shots'])))
    return bad


def on_sigterm(_signum, _frame):
    """SIGTERM (`timeout`, kill) = uscita normale: senza, i `finally` non girano e Firefox resta vivo.

    `timeout` ne manda due (al processo e al suo gruppo): il secondo non deve interrompere la pulizia."""
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    STOP.set()
    sys.exit(143)


def check_stop():
    """Browser.close() inghiotte ogni eccezione, anche la nostra: qui ci si ferma lo stesso."""
    if STOP.is_set():
        sys.exit(143)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--platform', choices=sorted(FORMATS), action='append',
                    help='solo questa piattaforma (ripetibile; default: tutte e tre)')
    ap.add_argument('--realm-guard', metavar='FILE', default=GUARD_FILE,
                    help='realm_guard.js del tag ' + MOBILEAPP_TAG + ' (default: %(default)s)')
    ap.add_argument('--fetch-guard', action='store_true', help='se il file manca lo scarica da GitHub')
    ap.add_argument('--without', metavar='TOKEN', action='append', default=[],
                    help='toglie TOKEN dalla CSP (ripetibile): controprova. Con data: o '
                         '\'unsafe-inline\' l\'uscita attesa e\' 1; con blob: resta 0 (ripiego non provato)')
    ap.add_argument('--workdir', metavar='DIR', help='dove creare la cartella di lavoro (default: quella temporanea)')
    ap.add_argument('--keep', action='store_true', help='tiene la cartella di lavoro (URL, foto, screenshot)')
    args = ap.parse_args(argv)

    signal.signal(signal.SIGTERM, on_sigterm)
    start = time.time()
    work = server = None
    try:
        for exe in ('firefox', 'geckodriver', 'node'):
            if not shutil.which(exe):
                raise Missing('%s non trovato nel PATH' % exe)
        csp = tighten(CSP, args.without)
        guard = load_guard(args.realm_guard, args.fetch_guard)
        parent = os.path.abspath(os.path.expanduser(args.workdir)) if args.workdir else None
        if parent:
            os.makedirs(parent, exist_ok=True)
        work = tempfile.mkdtemp(prefix='galleria_csp_', dir=parent)
        platforms = sorted(set(args.platform or FORMATS))
        urls = build_urls(work, platforms, shutil.which('node'))
        photo = os.path.join(work, 'foto.png')
        synthetic_png(photo)
        server = ControlServer()
        if args.without:
            print('CSP piu\' stretta (controprova): %s' % csp)
        bad = 0
        for plat in platforms:
            for line in check_platform(plat, urls[plat], csp, guard, photo, work, server):
                bad += 1
                print('%s: NO - %s' % (plat, line))
            check_stop()
        print('galleria_csp_check: %s (CSP dell\'app %s, %.0f s)'
              % ('%d problemi' % bad if bad else 'OK, con e senza CSP coincide tutto',
                 MOBILEAPP_TAG, time.time() - start))
        return 1 if bad else 0
    except Missing as exc:
        sys.stderr.write('galleria_csp_check: %s\n' % exc)
        return 2
    except (Failed, gb.BrowserError, OSError) as exc:
        sys.stderr.write('galleria_csp_check: %s\n' % exc)
        return 1
    finally:
        if server:
            server.close()
        if work:
            if args.keep:
                print('file di lavoro: %s' % work)
            else:
                shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
