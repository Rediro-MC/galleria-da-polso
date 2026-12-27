#!/usr/bin/env node
/* test_index_retry.js — test end-to-end della politica di ripresa automatica di index.js
 * (revisione post code-review 29/08, F9 + F5) con album.js, sync.js, Pebble finto e orologio
 * finto veri: non stubba nulla del PKJS. Ogni caso ricarica index.js (require.cache) su un Pebble
 * finto nuovo, con l'album già in localStorage (1 foto nello slot 0, ordine [0]); i guasti si
 * iniettano avvolgendo watch.handle (STATUS con un codice scelto al posto della risposta vera).
 * I timer ≥ 30 s (RETRY_MS di index.js) sono compressi (/1000, /100 nel caso f) e tracciati: fra
 * un caso e l'altro vengono tutti cancellati, così un retry pendente di un caso non inquina il
 * successivo.
 *
 * Casi (index.js: retryClass / scheduleRetry / cancelRetry / onReadyFailed):
 *   a  STORAGE_ERR persistente al PHOTO_END → classe 'photo': 1 sync + 3 retry (30/60/120 s),
 *      poi "rinuncio fino al prossimo HELLO", nessun altro JS_READY; il prossimo HELLO spontaneo
 *      (ready) riparte con il contatore azzerato "(1)"
 *   b  BAD_FORMAT al PHOTO_BEGIN → 'permanent': 1 sync, "errore permanente", nessun retry
 *   c  orologio scollegato (NACK su tutto): onReadyFailed → retry senza tetto (6 tentativi, backoff
 *      saturo a 600 s), poi la riconnessione fa riuscire il retry pendente
 *   c2 'send failed' a metà foto → summary.error → classe 'link' via onDone ("sync con errori
 *      (send failed)"), poi JS_READY non consegnato, poi ripresa alla riconnessione
 *   d  guasto che sparisce al 2° tentativo → sync OK, slot VALID, contatore azzerato: il guasto
 *      successivo ricomincia da "30 s (1)"
 *   e  ALBUM_ORDER → STORAGE_ERR con 0 foto → 'photo' (retry con tetto), non successo
 *   f  esito 'none' (sync riuscita da un HELLO spontaneo) cancella il retry pendente
 *   g  HELLO con MAX_CHUNK 0 → error NOT_SUPPORTED → 'permanent'
 *   h  'link' poi 'photo': photoRetries separato
 *   i  SETTINGS/ALBUM_DELETE → STORAGE_ERR: etichette settings:/delete:
 *   j  dev, S23 (D244/D269): l'hook hooks.open_ms non c'e' piu' — uno stato di un dev server vecchio che lo porta non
 *      falsifica l'HELLO.OPEN_MS e non da' righe di log
 *   k  HELLO.OPEN_MS dall'orologio allo snapshot e al log: 7 ms, 0, assente (orologio vecchio) → null
 *   l  fuori dall'emulatore (platform android) uno stato dev non ha alcun effetto: il token dev è rifiutato
 *   m  S10 (D33/D35) + S11 (D39): lingua automatica nello stato della config page (orologio,
 *      ripiego navigator, ripiego 'en') e dizionari `i18n` a SEI lingue (modulo assente, malformato
 *      o con una lingua MANCANTE → null); es/pt sono lingue vere, la sconosciuta di prova e' ru
 *   n  S10: in dev l'hook `lang` forza la lingua automatica, uno stato senza l'hook la ridà
 *      all'orologio e un valore ignoto viene rifiutato
 *   o  S12 (D45): `masks` nello stato della config page — solo la piattaforma collegata, solo i
 *      glifi dell'ora campione «12:34» (in taglia B senza ':'), metriche copiate, `preview_time`;
 *      modulo assente / malformato / senza la piattaforma → `masks: null` e la pagina si apre lo stesso
 *   p  S12 (D44): sul telefono l'URL è `data:text/html;charset=utf-8;base64,<pagina>#<hash>` —
 *      corpo = config_page.js byte a byte, hash ancora base64url, log invariato
 *   q  S18 (D177): orologio scollegato → platform 'unknown' e fmt dallo snapshot dell'ultimo HELLO
 *   r  S18 (D174): telefono nuovo + orologio con impostazioni sue → la pagina le mostra, Salva
 *      invariato non manda SETTINGS, un campo toccato ne manda uno solo con gli altri dell'orologio
 *   s  S18: pagina aperta prima dell'HELLO, cfgShown valido per una sola chiusura, orologio 1.0.0
 *   t  S18 (D178): Duo con stile/colore che la pagina normalizza → nessun SETTINGS fantasma
 *   u  S18: foto aggiunta senza aver mai visto un HELLO → slot 11, la foto 0 dell'orologio resta
 *   u2 S18: come u, ma l'HELLO arriva a pagina aperta (prima del Salva); il flag vale una chiusura
 *   v  S18: PKJS riavviato a pagina aperta su un Duo → ripiego sulle correnti COME LE MOSTRA la pagina
 *   w  S18: seconda apertura con lo stato non costruibile → shown/noWatch della prima non restano
 *   x  S18, dev: token della pagina → fusione a tre vie e slot alti anche nel ramo /save.json
 *   y1-y8  S18 (D180): PKJS ricreato a pagina aperta, chiave galleria.v1.cfg — impostazioni (y1), slot
 *      alti (y2), vita della chiave (y3), chiave rovinata (y4), storage che lancia o assente (y5),
 *      webviewclosed prima del 'ready' (y6), nessun accesso in HELLO e sync (y7), ramo dev (y8)
 *   z1-z6  AF (D205-D209): aspetto dell'ora per foto — solo l'aspetto cambiato (z1), foto nuova o sostituita e
 *      pagina riaperta senza un nuovo HELLO (z2), esiti falliti di MSG 13 (z3), orologio 1.2.0 (z4), foto
 *      estranea e slot alti (z5), stato del dev server (z6)
 *   aa1-aa5  S21 (D231), S23 (D263/D267): Pebble Round 2 — pagina con fmt 3 e maschere emery (aa1), foto raw6 di un altro
 *      orologio: mai mandata e senza ritentativi (aa2), raw6r dalla pagina all'orologio con gli aspetti (aa3), slot riusato
 *      da un altro orologio (aa4), dev server con tre formati per foto (aa5)
 *   ab1-ab7  S23 (D263/D267): stato di index.js riletto dalla pagina vera, formato per formato (ab1), snapshot di un altro
 *      orologio → pagina senza snapshot e slot alti (ab2), `fmt` in galleria.v1.cfg anche riletto dal disco (ab3), copia senza
 *      `fmt` o con uno ignoto (ab4), giro intero con due orologi (ab5), SPIA sulla lunghezza dell'URL (ab6: URL_MAX qui sotto),
 *      copia non scrivibile, passa un altro orologio e torna il primo (ab7)
 *
 * I casi j-l, x, y8, z6 e aa5 girano con platform 'pypkjs' e devserver.js stubbato via require.cache (nessun server:
 * lo stato dev arriva da devStub.state / devStub.saveState), come in test_devstorage.js.
 *
 * Esecuzione: cd test && NODE_PATH=shim node test_index_retry.js (oppure make -C test jstest). */
var FakeWatch = require('fakewatch');
var FakePebble = require('fake_pebble');
var keys = require('message_keys');
var b64 = require('../src/pkjs/b64');
var crc = require('../src/pkjs/crc');
var fixture = require('./fixture_photo');
var Album = require('../src/pkjs/album');
var Module = require('module');
var INDEX = require.resolve('../src/pkjs/index');
var DEVSERVER = require.resolve('../src/pkjs/devserver');

/* devserver.js stubbato PRIMA di caricare index.js: `require('./devserver')` risolve allo stesso
 * path, quindi in modalità dev (casi j-l) lo stato arriva da devStub.state (/state.json) e
 * devStub.saveState (/save.json) senza nessun server. Nei casi android index.js non lo usa. */
var devStub = {
  base: 'http://localhost:8765',
  state: null,                           /* risposta di /state.json, altrimenti 'no server' */
  saveState: null,                       /* risposta di /save.json, altrimenti 'no server' */
  fetchState: function (cb) { if (devStub.state) { cb(null, devStub.state); } else { cb('no server'); } },
  fetchSave: function (cb) { if (devStub.saveState) { cb(null, devStub.saveState); } else { cb('no server'); } },
  fetchPhotoB64: function (slot, fmt, cb) { cb('no server'); }
};
(function stubDevserver() {
  var m = new Module(DEVSERVER, null);
  m.filename = DEVSERVER; m.loaded = true;
  m.exports = devStub;
  require.cache[DEVSERVER] = m;
})();

/* `navigator` del runtime: node 22 ne ha uno proprio (language 'en-US') e la proprieta' NON si
 * sovrascrive con un assegnamento. Nei test di S10 serve poterlo togliere (PKJS su iOS: non esiste)
 * o sostituire (WebView Android). */
var NAV_DESC = Object.getOwnPropertyDescriptor(global, 'navigator');
function setNavigator(lang) {
  if (lang === null) { delete global.navigator; return; }
  Object.defineProperty(global, 'navigator', { value: { language: lang }, configurable: true, writable: true });
}
function restoreNavigator() {
  delete global.navigator;
  if (NAV_DESC) { Object.defineProperty(global, 'navigator', NAV_DESC); }
}

/* S10/D35: `require('./i18n')` di index.js dirottato sugli stub di shim/ — i test non dipendono da
 * src/pkjs/i18n.js, che genera tools/build_i18n.py da i18n/messages.json. i18nTarget = null simula
 * il modulo ASSENTE (require che lancia MODULE_NOT_FOUND). */
var I18N_OK = require.resolve('i18n_stub');
var I18N_BAD = require.resolve('i18n_stub_bad');
var I18N_MISS = require.resolve('i18n_stub_missing');   /* S11/D39: modulo senza `pt` */
var i18nTarget = I18N_OK;
(function hijackI18n() {
  var orig = Module._resolveFilename;
  Module._resolveFilename = function (request, parent) {
    var e, fromIndex = parent && /src[\/\\]pkjs[\/\\]index\.js$/.test(parent.filename || '');
    if (request === './i18n' && fromIndex) {
      if (i18nTarget === null) { e = new Error("Cannot find module './i18n'"); e.code = 'MODULE_NOT_FOUND'; throw e; }
      return i18nTarget;
    }
    if (request === './digit_masks' && fromIndex && !masksReal) {      /* S12/D45: vedi setMasks() */
      if (!masksPresent) { e = new Error("Cannot find module './digit_masks'"); e.code = 'MODULE_NOT_FOUND'; throw e; }
      return MASKS_FAKE;
    }
    return orig.apply(this, arguments);
  };
})();

/* S23/D271: lunghezza massima dell'URL della pagina ad album vuoto con l'orologio gia' visto (caso ab6), in caratteri.
 * E' una spia, non un limite tecnico: se scatta, la pagina o lo stato sono cresciuti e l'URL sul telefono pure (che cosa si e'
 * aperto davvero: src/pkjs/CLAUDE.md). Valori fissati dall'orchestratore a pagina finita (27/12/2026): misura di quel
 * giorno, 212.275 / 188.608 / 212.276, arrotondata in su al migliaio, piu' 2.000. Chi li alza scrive qui la misura nuova. */
var URL_MAX = { emery: 215000, flint: 191000, gabbro: 215000 };

var pass = 0, fail = 0;
var origLog = console.log;
function check(c, what) { if (c) { pass++; } else { fail++; origLog('FAIL ' + what); } }
/* uguaglianza stretta con il valore ottenuto nel messaggio (S12) */
function eq(got, exp, what) {
  if (got === exp) { pass++; return; }
  fail++;
  origLog('FAIL ' + what + ': ' + JSON.stringify(got) + ' invece di ' + JSON.stringify(exp));
}

/* ---- timer: tracciati tutti; quelli ≥ 30 s compressi di `divisor` ---- */
var realSetTimeout = global.setTimeout, realClearTimeout = global.clearTimeout;
var live = {}, tid = 0, divisor = 1000;
var longTimers = [];                 /* {id, ms} dei timer ≥ 30 s creati, nell'ordine */
global.setTimeout = function (fn, ms) {
  var id = ++tid, real = ms;
  if (ms >= 30000) { longTimers.push({ id: id, ms: ms }); real = ms / divisor; }
  live[id] = { ms: ms, h: realSetTimeout(function () { delete live[id]; fn(); }, real) };
  return id;
};
global.clearTimeout = function (id) { if (live[id]) { realClearTimeout(live[id].h); delete live[id]; } };
function liveLong() { return Object.keys(live).filter(function (k) { return live[k].ms >= 30000; }).length; }
function sweepTimers() { Object.keys(live).forEach(function (k) { realClearTimeout(live[k].h); delete live[k]; }); }
function longSince(en) { return longTimers.slice(en.longStart).map(function (t) { return t.ms; }).join(','); }

/* ---- log del PKJS: catturati (FAIL e riepilogo via origLog) ---- */
var logs = [];
console.log = function (m) { logs.push(String(m)); };
function findLog(en, needle, from) {
  var i;
  for (i = (from === undefined) ? en.logStart : from; i < logs.length; i++) {
    if (typeof needle === 'string' ? logs[i] === needle : needle.test(logs[i])) { return i; }
  }
  return -1;
}
function hasLog(en, needle, from) { return findLog(en, needle, from) >= 0; }
function countLog(en, re, from) {
  var n = 0, i;
  for (i = (from === undefined) ? en.logStart : from; i < logs.length; i++) { if (re.test(logs[i])) { n++; } }
  return n;
}
function count(en, msg) { return en.watch.received.filter(function (x) { return x === msg; }).length; }
var RETRY = /: nuovo tentativo fra /;      /* il log di scheduleRetry (non "nessun nuovo tentativo automatico") */
var FINE = /^\[sync\] fine:/;

function waitFor(pred, cb, timeoutMs) {
  var t0 = Date.now();
  (function poll() {
    if (pred()) { return cb(null); }
    if (Date.now() - t0 > (timeoutMs || 8000)) { return cb('timeout'); }
    realSetTimeout(poll, 10);
  })();
}

/* ---- album di partenza: 1 foto (slot 0), ordine [0], impostazioni mai impostate ---- */
var raw6 = b64.decode(fixture.raw6.b64), crcA = crc.crc32(raw6);
function memStorage() {
  var mem = {};
  return {
    getItem: function (k) { return Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null; },
    setItem: function (k, v) { mem[k] = String(v); },
    removeItem: function (k) { delete mem[k]; }
  };
}
function seededStorage() {
  var st = memStorage(), r;
  r = new Album(st, function () {}).applyPayload({ v: 1, photos: [
    { slot: 0, photo_id: 0x1111, fmt: 1, len: 34200, crc: crcA, data: fixture.raw6.b64, name: 'a' }
  ], order: [0] }, {});
  if (!r.ok || r.added.join() !== '0') { throw new Error('album di partenza non valido: ' + r.errors.join('; ')); }
  return st;
}

var sync = require('../src/pkjs/sync');          /* UN SOLO require: index.js riusa lo stesso modulo */
sync.configure({ statusTimeoutMs: 200, watchdogMs: 2000, backoffMs: [10, 10, 10], helloTimeoutMs: 200 });

/* Ambiente nuovo: timer del caso precedente cancellati, motore azzerato, Pebble/orologio finti nuovi,
 * album in localStorage, index.js ricaricato (stato di modulo: retryCount/retryTimer/album azzerati),
 * opts.setup(en) prima del 'ready'. en.fault(msg, dict, replies) → risposte sostitutive | undefined. */
function env(opts) {
  opts = opts || {};
  var en = { fault: null, faults: 0 }, origHandle;
  sweepTimers();
  sync._reset();
  divisor = opts.divisor || 1000;
  en.watch = new FakeWatch({ format: 1, maxChunk: 4096, albumEnabled: opts.albumEnabled !== false,
                             openMs: opts.openMs || 0, log: function () {} });
  en.pebble = new FakePebble(en.watch, { platform: opts.platform || 'android' });
  if (opts.watchInfo !== undefined) { en.pebble.watchInfo = opts.watchInfo; }   /* S10: lingua dell'orologio */
  devStub.state = opts.devState || null;         /* /state.json del caso (solo con platform 'pypkjs') */
  devStub.saveState = null;
  global.Pebble = en.pebble;
  global.localStorage = seededStorage();
  origHandle = en.watch.handle;
  en.watch.handle = function (d) {
    var msg = d[keys.MSG] | 0, out = origHandle.call(en.watch, d), alt;
    alt = en.fault ? en.fault(msg, d, out) : undefined;
    return (alt === undefined) ? out : alt;
  };
  en.logStart = logs.length;
  en.longStart = longTimers.length;
  if (opts.setup) { opts.setup(en); }
  /* node tiene una cache request->file per (parent, './i18n'): finche' il modulo risolto resta in
   * require.cache, Module._load NON richiama _resolveFilename e il dirottamento non cambierebbe piu'
   * bersaglio. Cancellare gli stub invalida anche quella cache. */
  delete require.cache[I18N_OK];
  delete require.cache[I18N_BAD];
  delete require.cache[I18N_MISS];
  delete require.cache[INDEX];
  require(INDEX);
  en.pebble.fire('ready');
  return en;
}

/* STORAGE_ERR al PHOTO_END (persistente, o per i primi `times` PHOTO_END): l'orologio non registra la foto. */
function storageErrAtEnd(en, times) {
  return function (msg, d) {
    var slot;
    if (msg !== 7 || (times !== undefined && en.faults >= times)) { return undefined; }
    slot = d[keys.SLOT];
    en.faults++;
    en.watch.pending = null;
    en.watch.slots[slot] = { state: 0, crc: 0, photoId: 0, generation: 0 };
    en.watch.buffers[slot] = null;
    en.watch.order = en.watch.order.filter(function (k) { return k !== slot; });
    return [en.watch._status(7, slot, 0)];
  };
}

/* openMs dello snapshot dell'ultimo HELLO (galleria.v1.watch). */
function snapOpenMs() {
  var raw = null, w = null;
  try { raw = global.localStorage.getItem(Album.WKEY); } catch (e) { raw = null; }
  try { w = raw ? JSON.parse(raw) : null; } catch (e2) { w = null; }
  return w ? w.openMs : undefined;
}

/* Stato che la config page riceve nell'HASH dell'URL (b64url dei byte UTF-8 del JSON): è quello che
 * la pagina legge davvero, quindi ciò che conta per lang_auto e i dizionari (S10). */
function pageUrl(en) {
  en.pebble.fire('showConfiguration');
  return en.pebble.opened[en.pebble.opened.length - 1] || '';
}

function pageState(en) {
  var url = pageUrl(en), hash = url.slice(url.indexOf('#') + 1);
  try { return JSON.parse(Buffer.from(b64.decode(hash)).toString('utf8')); } catch (e) { return null; }
}

/* Save della pagina di prova in dev: /save.json risponde `state`, index.js lo applica e risincronizza.
 * cb(l) riceve l'indice dei log da cui guardare (prima del Save). */
function devSave(en, state, cb) {
  var l = logs.length;
  devStub.saveState = state;
  en.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, dev: true, seq: state.seq }) });
  waitFor(function () { return findLog(en, FINE, l) >= 0; }, function (err) {
    check(!err, 'devSave seq ' + state.seq + ': sync conclusa');
    cb(l);
  });
}

var cases = [];

cases.push(['a STORAGE_ERR persistente al PHOTO_END: 1 sync + 3 retry, poi rinuncia', function (next) {
  var en = env();
  en.fault = storageErrAtEnd(en);
  waitFor(function () { return hasLog(en, /rinuncio fino al prossimo HELLO/); }, function (err) {
    var n, l;
    check(!err, 'a: log di rinuncia');
    check(count(en, 3) === 4, 'a: 4 SYNC_REQUEST (1 sync + 3 retry), got ' + count(en, 3));
    check(count(en, 1) === 4, 'a: 4 JS_READY, got ' + count(en, 1));
    check(en.faults === 4, 'a: 4 PHOTO_END falliti, got ' + en.faults);
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":1,"settings":null,"order":"OK","deletes":[],"photoCodes":["0:STORAGE_ERR"]}'), 'a: summary con photoCodes');
    check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 30 s (1)'), 'a: retry 1 (30 s)');
    check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 60 s (2)'), 'a: retry 2 (60 s)');
    check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 120 s (3)'), 'a: retry 3 (120 s)');
    check(hasLog(en, '[sync] 1 esiti falliti dopo 3 tentativi (0:STORAGE_ERR): rinuncio fino al prossimo HELLO'), 'a: log esatto di rinuncia');
    check(countLog(en, RETRY) === 3, 'a: esattamente 3 retry, got ' + countLog(en, RETRY));
    check(longSince(en) === '30000,60000,120000', 'a: timer lunghi 30/60/120 s, got ' + longSince(en));
    check(liveLong() === 0, 'a: nessun timer lungo vivo dopo la rinuncia');
    check(en.watch.slots[0].state === 0, 'a: slot 0 mai registrato');
    n = count(en, 1); l = logs.length;
    realSetTimeout(function () {
      check(count(en, 1) === n, 'a: nessun JS_READY dopo la rinuncia (700 ms)');
      check(!sync.isRunning(), 'a: motore fermo');
      /* HELLO spontaneo (riconnessione → ready): si riprova, e il contatore riparte da (1) */
      en.pebble.fire('ready');
      waitFor(function () { return hasLog(en, RETRY, l); }, function (err2) {
        check(!err2, 'a: dopo il ready si riprova');
        check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 30 s (1)', l), 'a: contatore azzerato dalla rinuncia → (1)');
        check(count(en, 1) === n + 1, 'a: un JS_READY dal ready');
        next();
      });
    }, 700);
  });
}]);

cases.push(['b BAD_FORMAT al PHOTO_BEGIN: errore permanente, nessun retry', function (next) {
  var en = env();
  en.fault = function (msg, d) {
    if (msg !== 5) { return undefined; }
    en.faults++;
    en.watch.pending = null;
    return [en.watch._status(3, d[keys.SLOT], 0)];
  };
  waitFor(function () { return hasLog(en, /errore permanente/); }, function (err) {
    var n = count(en, 1);
    check(!err, 'b: log di errore permanente');
    check(hasLog(en, '[sync] errore permanente (0:BAD_FORMAT): nessun nuovo tentativo automatico'), 'b: log esatto');
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":1,"settings":null,"order":"OK","deletes":[],"photoCodes":["0:BAD_FORMAT"]}'), 'b: summary con photoCodes');
    check(count(en, 3) === 1, 'b: 1 SYNC_REQUEST');
    check(count(en, 6) === 0, 'b: nessun PHOTO_DATA');
    check(en.faults === 1, 'b: un solo PHOTO_BEGIN');
    check(!hasLog(en, RETRY), 'b: nessun retry');
    check(longSince(en) === '', 'b: nessun timer lungo creato');
    realSetTimeout(function () {
      check(count(en, 1) === n && n === 1, 'b: un solo JS_READY anche dopo 500 ms, got ' + count(en, 1));
      check(liveLong() === 0, 'b: nessun timer lungo vivo');
      next();
    }, 500);
  });
}]);

cases.push(['c orologio scollegato (NACK): retry senza tetto, poi ripresa alla riconnessione', function (next) {
  var en = env({ setup: function (e) { e.pebble.nackNext = 1000; } });
  waitFor(function () { return hasLog(en, /nuovo tentativo fra 600 s \(6\)/); }, function (err) {
    var l = logs.length;
    check(!err, 'c: 6 retry consecutivi (oltre RETRY_PHOTO_MAX)');
    check(hasLog(en, '[sync] JS_READY non consegnato'), 'c: log di readyFailed');
    check(hasLog(en, '[sync] JS_READY non consegnato: nuovo tentativo fra 30 s (1)'), 'c: retry 1');
    check(hasLog(en, '[sync] JS_READY non consegnato: nuovo tentativo fra 300 s (4)'), 'c: retry 4 (300 s)');
    check(hasLog(en, '[sync] JS_READY non consegnato: nuovo tentativo fra 600 s (5)'), 'c: retry 5 (600 s)');
    check(longSince(en) === '30000,60000,120000,300000,600000,600000', 'c: backoff 30/60/120/300/600/600, got ' + longSince(en));
    check(en.watch.received.length === 0, 'c: l\'orologio non ha ricevuto nulla');
    check(en.pebble.outbox.length === 24, 'c: 6 tentativi × 4 invii (1 + 3 backoff), got ' + en.pebble.outbox.length);
    check(!hasLog(en, /rinuncio|errore permanente/), 'c: mai rinuncia né errore permanente (classe link)');
    check(liveLong() === 1, 'c: il 6° retry è pendente');
    /* riconnessione: il retry pendente (600 s → 600 ms) riesce */
    en.pebble.nackNext = 0;
    waitFor(function () { return hasLog(en, FINE, l); }, function (err2) {
      check(!err2, 'c: sync conclusa dopo la riconnessione');
      check(en.watch.slots[0].state === 1 && en.watch.slots[0].crc === crcA, 'c: foto arrivata al retry');
      check(countLog(en, RETRY) === 6, 'c: nessun retry dopo il successo');
      check(liveLong() === 0, 'c: nessun timer lungo vivo (cancelRetry)');
      next();
    });
  });
}]);

cases.push(['c2 send failed a metà foto: classe link via onDone, poi ripresa', function (next) {
  var en = env(), fired = false;
  en.fault = function (msg) {
    /* dal primo PHOTO_DATA in poi il telefono è "scollegato" (una volta sola) */
    if (msg === 5 && !fired) { fired = true; en.pebble.nackNext = 1000; }
    return undefined;
  };
  waitFor(function () { return hasLog(en, /nuovo tentativo fra 60 s \(2\)/); }, function (err) {
    var l = logs.length;
    check(!err, 'c2: due retry');
    check(hasLog(en, '[sync] sync abbandonata: send failed'), 'c2: sync abbandonata');
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":1,"settings":null,"order":"OK","deletes":[],"photoCodes":[],"error":"send failed"}'), 'c2: summary con error (photoCodes vuoto: abortSync non aggiunge voci)');
    check(hasLog(en, '[sync] sync con errori (send failed): nuovo tentativo fra 30 s (1)'), 'c2: classe link → retry 1');
    check(hasLog(en, '[sync] JS_READY non consegnato: nuovo tentativo fra 60 s (2)'), 'c2: JS_READY non consegnato → retry 2 (contatore continua)');
    check(count(en, 6) === 0, 'c2: nessun PHOTO_DATA arrivato');
    en.pebble.nackNext = 0;
    waitFor(function () { return hasLog(en, FINE, l); }, function (err2) {
      check(!err2, 'c2: sync conclusa dopo la riconnessione');
      check(en.watch.slots[0].state === 1 && en.watch.slots[0].crc === crcA, 'c2: foto arrivata');
      check(countLog(en, RETRY) === 2, 'c2: nessun altro retry');
      check(liveLong() === 0, 'c2: nessun timer lungo vivo');
      next();
    });
  });
}]);

cases.push(['d guasto che sparisce al 2° tentativo: sync OK, contatore azzerato', function (next) {
  var en = env();
  en.fault = storageErrAtEnd(en, 1);                 /* solo il primo PHOTO_END fallisce */
  waitFor(function () { return countLog(en, FINE) >= 2; }, function (err) {
    var l = logs.length, n = count(en, 1);
    check(!err, 'd: seconda sync conclusa');
    check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 30 s (1)'), 'd: retry 1');
    check(en.watch.slots[0].state === 1 && en.watch.slots[0].crc === crcA, 'd: slot 0 VALID al 2° tentativo');
    check(hasLog(en, '[sync] fine: {"photosOk":1,"photosFailed":0,"settings":null,"order":"OK","deletes":[],"photoCodes":[]}'), 'd: summary della sync riuscita');
    check(countLog(en, RETRY) === 1, 'd: un solo retry');
    check(!hasLog(en, /rinuncio/), 'd: nessuna rinuncia');
    check(liveLong() === 0, 'd: nessun timer lungo vivo (cancelRetry)');
    /* nuovo guasto persistente dopo un wipe: il contatore riparte da (1), non da (2) */
    en.fault = storageErrAtEnd(en);
    en.watch.wipe();
    en.pebble.fire('ready');
    waitFor(function () { return hasLog(en, RETRY, l); }, function (err2) {
      check(!err2, 'd: nuovo guasto → retry');
      check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 30 s (1)', l), 'd: il guasto successivo ricomincia da 30 s (1)');
      check(count(en, 1) === n + 1, 'd: un JS_READY dal ready');
      next();
    });
  });
}]);

cases.push(['e ALBUM_ORDER → STORAGE_ERR con 0 foto: classe photo (con tetto), non successo', function (next) {
  var en = env({ setup: function (e) { e.watch._commit(0, 1, 34200, crcA, 0x1111); } });   /* foto già sull'orologio */
  en.fault = function (msg) {
    if (msg !== 11) { return undefined; }
    en.faults++;
    return [en.watch._status(7)];
  };
  waitFor(function () { return hasLog(en, /rinuncio fino al prossimo HELLO/); }, function (err) {
    check(!err, 'e: rinuncia dopo 3 retry');
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":0,"settings":null,"order":"STORAGE_ERR","deletes":[],"photoCodes":[]}'), 'e: summary con order STORAGE_ERR');
    check(hasLog(en, '[sync] sync con errori (order:STORAGE_ERR): nuovo tentativo fra 30 s (1)'), 'e: retry 1 con etichetta order:');
    check(hasLog(en, '[sync] 1 esiti falliti dopo 3 tentativi (order:STORAGE_ERR): rinuncio fino al prossimo HELLO'), 'e: log di rinuncia');
    check(count(en, 11) === 4 && en.faults === 4, 'e: 4 ALBUM_ORDER, got ' + count(en, 11));
    check(count(en, 3) === 0 && count(en, 5) === 0, 'e: nessuna SYNC_REQUEST/PHOTO_BEGIN (foto già sull\'orologio)');
    check(longSince(en) === '30000,60000,120000', 'e: timer lunghi 30/60/120 s, got ' + longSince(en));
    check(liveLong() === 0, 'e: nessun timer lungo vivo');
    check(en.watch.order.join(',') === '0', 'e: ordine dell\'orologio invariato');
    next();
  });
}]);

cases.push(['f esito none da un HELLO spontaneo: il retry pendente viene cancellato', function (next) {
  var en = env({ divisor: 100 });                    /* 30 s → 300 ms: la sync dal ready finisce prima */
  var pendingId;
  en.fault = storageErrAtEnd(en, 1);
  waitFor(function () { return hasLog(en, RETRY); }, function (err) {
    var l = logs.length;
    check(!err, 'f: primo guasto → retry pendente');
    check(liveLong() === 1, 'f: un timer lungo vivo');
    pendingId = longTimers.length ? longTimers[longTimers.length - 1].id : -1;
    en.pebble.fire('ready');                         /* riconnessione: sync riuscita prima che il retry scatti */
    waitFor(function () { return hasLog(en, FINE, l); }, function (err2) {
      var n = count(en, 1);
      check(!err2, 'f: sync dal ready conclusa');
      check(en.watch.slots[0].state === 1, 'f: slot 0 VALID');
      check(!live[pendingId], 'f: il timer del retry è stato cancellato (cancelRetry)');
      check(liveLong() === 0, 'f: nessun timer lungo vivo');
      check(n === 2, 'f: 2 JS_READY (sync fallita + ready), got ' + n);
      realSetTimeout(function () {
        check(count(en, 1) === 2, 'f: nessun JS_READY dal retry cancellato (500 ms > 300 ms)');
        check(countLog(en, RETRY) === 1, 'f: un solo retry programmato');
        next();
      }, 500);
    });
  });
}]);

cases.push(['g MAX_CHUNK 0: error NOT_SUPPORTED → permanente', function (next) {
  var en = env({ albumEnabled: false });
  waitFor(function () { return hasLog(en, /errore permanente/); }, function (err) {
    check(!err, 'g: log di errore permanente');
    check(hasLog(en, '[sync] errore permanente (NOT_SUPPORTED): nessun nuovo tentativo automatico'), 'g: log esatto (summary.error)');
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":1,"settings":null,"order":"NOT_SUPPORTED","deletes":[],"photoCodes":["0:NOT_SUPPORTED"],"error":"NOT_SUPPORTED"}'), 'g: summary');
    check(count(en, 3) === 0, 'g: nessuna SYNC_REQUEST');
    check(!hasLog(en, RETRY) && longSince(en) === '', 'g: nessun retry');
    next();
  });
}]);

cases.push(['h link poi foto: photoRetries separato → la foto ha comunque i suoi 3 tentativi', function (next) {
  /* Revisione 29/08: prima retryCount era condiviso e dopo 2 retry di collegamento una foto fallita
   * trovava gia' quasi esaurito il tetto. Ora la classe 'link' azzera photoRetries. */
  var en = env({ setup: function (e) { e.pebble.nackNext = 1000; } });
  waitFor(function () { return hasLog(en, /JS_READY non consegnato: nuovo tentativo fra 60 s \(2\)/); }, function (err) {
    check(!err, 'h: due retry di collegamento');
    en.pebble.nackNext = 0;                             /* riconnessione: il retry pendente riesce... */
    en.fault = storageErrAtEnd(en);                     /* ...ma l'orologio non registra la foto */
    waitFor(function () { return hasLog(en, /rinuncio fino al prossimo HELLO/); }, function (err2) {
      var n = countLog(en, /sync con errori \(0:STORAGE_ERR\)/);
      check(!err2, 'h: rinuncia');
      check(n === 3, 'h: 3 retry di classe photo nonostante i 2 di link, got ' + n);
      check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 120 s (3)'), 'h: il gradino del backoff prosegue da quello del link (120 s = 3°)');
      check(hasLog(en, '[sync] sync con errori (0:STORAGE_ERR): nuovo tentativo fra 600 s (5)'), 'h: 3° retry photo al gradino 5 (600 s)');
      check(hasLog(en, '[sync] 1 esiti falliti dopo 3 tentativi (0:STORAGE_ERR): rinuncio fino al prossimo HELLO'), 'h: rinuncia dopo 3 tentativi di classe photo');
      check(liveLong() === 0, 'h: nessun timer lungo vivo');
      next();
    });
  });
}]);

cases.push(['i SETTINGS e ALBUM_DELETE → STORAGE_ERR: etichette settings:/delete:, classe photo con tetto', function (next) {
  var s0;
  var en = env({ setup: function (e) {
    e.watch._commit(0, 1, 34200, crcA, 0x1111);        /* foto gia' sull'orologio... */
    s0 = e.watch.settings.slice();
    var a = new Album(global.localStorage, function () {});
    var r = a.applyPayload({ v: 1, deleted: [0], settings: { font: 1 } }, {});   /* ...eliminata sul telefono + impostazioni */
    if (!r.ok) { throw new Error('setup i: ' + r.errors.join('; ')); }
  } });
  en.fault = function (msg) {
    /* persist fallita = nulla applicato: l'orologio finto ha gia' applicato, quindi si annulla */
    if (msg === 10) { en.faults++; en.watch.settings = s0.slice(); return [en.watch._status(7)]; }                    /* SETTINGS → STORAGE_ERR */
    if (msg === 12) { en.faults++; en.watch._commit(0, 1, 34200, crcA, 0x1111); return [en.watch._status(7, 0)]; }   /* ALBUM_DELETE slot 0 → STORAGE_ERR */
    return undefined;
  };
  waitFor(function () { return hasLog(en, /rinuncio fino al prossimo HELLO/); }, function (err) {
    check(!err, 'i: rinuncia dopo 3 retry');
    check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":0,"settings":"STORAGE_ERR","order":"OK","deletes":["0:STORAGE_ERR"],"photoCodes":[]}'), 'i: summary con settings/deletes STORAGE_ERR');
    check(hasLog(en, '[sync] sync con errori (settings:STORAGE_ERR,delete:0:STORAGE_ERR): nuovo tentativo fra 30 s (1)'), 'i: retry 1 con le etichette settings:/delete:');
    check(hasLog(en, '[sync] 2 esiti falliti dopo 3 tentativi (settings:STORAGE_ERR,delete:0:STORAGE_ERR): rinuncio fino al prossimo HELLO'), 'i: log di rinuncia');
    check(count(en, 10) === 4 && count(en, 12) === 4, 'i: 4 SETTINGS e 4 ALBUM_DELETE, got ' + count(en, 10) + '/' + count(en, 12));
    check(count(en, 5) === 0, 'i: nessun PHOTO_BEGIN');
    check(en.watch.slots[0].state === 1, 'i: slot 0 ancora VALID sull\'orologio (eliminazione fallita)');
    check(liveLong() === 0, 'i: nessun timer lungo vivo');
    next();
  });
}]);

cases.push(['j dev, S23: hooks.open_ms di un dev server vecchio -> ignorato, l\'HELLO resta quello dell\'orologio', function (next) {
  /* L'hook serviva a far comparire l'avviso di avvio lento, tolto con D244: OPEN_MS resta nel protocollo, nel log e nello
   * snapshot, sempre con il valore vero. */
  var en = env({ platform: 'pypkjs', openMs: 7,
                 devState: { v: 1, seq: 1, hooks: { scenario: 'photo', open_ms: 2150 } } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    check(!err, 'j: prima sync conclusa');
    check(hasLog(en, /^\[sync\] HELLO proto=1 .* open=7ms /), 'j: log dell\'HELLO');
    check(snapOpenMs() === 7, 'j: snapshot col valore vero, got ' + snapOpenMs());
    check(en.watch.slots[0].state === 1, 'j: la sync gira normalmente');
    devSave(en, { v: 1, seq: 2, hooks: { scenario: 'photo', open_ms: 'x' } }, function () {
      check(snapOpenMs() === 7, 'j: anche da /save.json, got ' + snapOpenMs());
      check(!hasLog(en, /open_ms|OPEN_MS/), 'j: nessuna riga di log sull\'hook');
      next();
    });
  });
}]);

cases.push(['k HELLO.OPEN_MS dall\'orologio allo snapshot: 7, 0, assente', function (next) {
  var want = [[7, false, 7, /^\[sync\] HELLO proto=1 .* open=7ms /], [0, false, 0, /^\[sync\] HELLO proto=1 .* open=0ms /],
              [7, true, null, /^\[sync\] HELLO proto=1 /]];
  (function one(i) {
    var en, t = want[i];
    if (!t) { return next(); }
    en = env({ openMs: t[0], setup: function (e) { e.watch.noOpenMs = t[1]; } });
    waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
      check(!err, 'k: sync conclusa');
      check(hasLog(en, t[3]), 'k: log dell\'HELLO, caso ' + i);
      check(snapOpenMs() === t[2], 'k: snapshot ' + t[2] + ', got ' + snapOpenMs());
      check((pageState(en) || { watch: {} }).watch.openMs === t[2], 'k: nello stato della pagina, caso ' + i);   /* ci arriva, ma nessuno lo guarda */
      one(i + 1);
    });
  })(0);
}]);

cases.push(['l fuori dall\'emulatore uno stato dev non ha effetto (token dev rifiutato)', function (next) {
  /* platform 'android': DEV è false, /state.json non viene nemmeno letto e il token dev del
   * webviewclosed è rifiutato. */
  var en = env({ openMs: 7, devState: { v: 1, seq: 1, hooks: { scenario: 'photo', lang: 'de' } } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var l = logs.length, st;
    check(!err, 'l: prima sync conclusa');
    check(!hasLog(en, /^\[dev\]/), 'l: nessuna riga [dev] sul telefono');
    devStub.saveState = { v: 1, seq: 2, hooks: { scenario: 'photo', lang: 'de' }, deleted: [0] };
    en.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, dev: true, seq: 2 }) });
    realSetTimeout(function () {
      check(hasLog(en, '[config] token dev fuori dall\'emulatore: ignorato', l), 'l: token dev rifiutato');
      check(!hasLog(en, /^\[dev\]/), 'l: nessuna riga [dev] nemmeno dopo');
      st = pageState(en) || {};
      check(st.lang_auto === 'it' && !!st.photos[0], 'l: lingua dell\'orologio e album intatti (got ' + st.lang_auto + ')');
      next();
    }, 300);
  });
}]);

/* ---- S10: lingua automatica (D33) e dizionari (D35) ---- */

/* Un ambiente "telefono" con la lingua dell'orologio scelta dal caso: `lang` è il locale di
 * getActiveWatchInfo() (null = campo assente, false = getActiveWatchInfo() che non torna nulla). */
/* S12/D45: `require('./digit_masks')` di index.js dirottato su un modulo finto che vive SOLO in
 * require.cache (nessun file su disco: `src/pkjs/digit_masks.js` lo genera
 * `tools/gen_digits.py --masks-js` e i test non ne dipendono). setMasks(null) simula il modulo
 * ASSENTE. Un solo percorso finto, con le exports mutate da setMasks: cosi' la cache
 * request->file di node (che salta _resolveFilename finche' il file risolto resta in
 * require.cache) non consegna mai il modulo del caso precedente. */
var MASKS_FAKE = require('path').resolve(__dirname, 'shim', 'digit_masks_fake.js');
var masksPresent = false;
var masksReal = false;             /* S23, caso ab6: il digit_masks.js del progetto */

function setMasks(exp) {
  var m;
  delete require.cache[MASKS_FAKE];
  masksPresent = (exp !== null);
  if (!masksPresent) { return; }
  m = new Module(MASKS_FAKE, null);
  m.filename = MASKS_FAKE; m.loaded = true; m.exports = exp;
  require.cache[MASKS_FAKE] = m;
}

/* Bit finti ma della forma vera (D45): righe da ceil(w/8) byte, strip_h righe, base64url. */
function fakeBits(ch, w, h) {
  var bytes = [], n = ((w + 7) >> 3) * h, i;
  for (i = 0; i < n; i++) { bytes.push((ch.charCodeAt(0) + i * 37) & 255); }
  return b64.encode(bytes);
}

/* Modulo finto con la forma di D45: due font per piattaforma, taglie a/b, tutti gli 11 glifi
 * (nella taglia B il ':' ha w 0, come nelle strip vere generate con --no-colon-b). */
function masksFixture() {
  var out = { v: 1 }, plats = [['emery', 12, 16, 2, 2, 40, 64], ['flint', 8, 10, 1, 0, 28, 48]];
  var fonts = ['anton', 'bebas'], GL = '0123456789:';
  var p, f, sz, i, size, w, dst;
  for (p = 0; p < plats.length; p++) {
    dst = {};
    for (f = 0; f < fonts.length; f++) {
      dst[fonts[f]] = {};
      for (sz = 0; sz < 2; sz++) {
        size = { strip_h: plats[p][1 + sz], digit_h: plats[p][1 + sz] - 3, ring: plats[p][3],
                 shadow: plats[p][4], cell_w: plats[p][5 + sz], glyphs: {} };
        for (i = 0; i < GL.length; i++) {
          w = (GL.charAt(i) === ':') ? (sz === 1 ? 0 : (plats[p][0] === 'emery' ? 6 : 5))
                                     : (8 + i) - (plats[p][0] === 'emery' ? 0 : 3);
          size.glyphs[GL.charAt(i)] = { w: w, bits: w ? fakeBits(GL.charAt(i), w, size.strip_h) : '' };
        }
        dst[fonts[f]][sz === 0 ? 'a' : 'b'] = size;
      }
    }
    out[plats[p][0]] = dst;
  }
  return out;
}

var WATCH_EMERY = { platform: 'emery', model: 'qemu', language: 'it_IT',
                    firmware: { major: 4, minor: 33, patch: 2, suffix: '' } };
var WATCH_FLINT = { platform: 'flint', model: 'qemu', language: 'it_IT',
                    firmware: { major: 4, minor: 33, patch: 2, suffix: '' } };
var WATCH_GABBRO = { platform: 'gabbro', model: 'qemu', language: 'it_IT', firmware: { major: 4, minor: 44, patch: 3, suffix: '' } };

setMasks(masksFixture());       /* modulo presente per default: i casi o/p lo cambiano */

function langEnv(loc) {
  var info = { platform: 'emery', model: 'qemu', firmware: { major: 4, minor: 33, patch: 2, suffix: '' } };
  if (loc !== null) { info.language = loc; }
  return env({ watchInfo: (loc === false) ? null : info });
}

cases.push(['m lingua automatica dall\'orologio, ripieghi e dizionari nello stato della config page', function (next) {
  var en, st, i, want = [['it_IT', 'it'], ['de_DE', 'de'], ['fr_FR', 'fr'], ['en_GB', 'en'],
                         ['de-CH', 'de'], ['IT_it', 'it'],
                         /* S11/D39: es e pt sono lingue della pagina, non piu' ripieghi su 'en' */
                         ['es_ES', 'es'], ['es-419', 'es'], ['pt_PT', 'pt'], ['pt-BR', 'pt']];
  setNavigator(null);                    /* PKJS su iOS: `navigator` non esiste (ripiego 3 = 'en') */
  for (i = 0; i < want.length; i++) {
    en = langEnv(want[i][0]);
    st = pageState(en);
    check(!!st && st.lang_auto === want[i][1], 'm: watch ' + want[i][0] + ' -> lang_auto ' + want[i][1] + ' (got ' + (st && st.lang_auto) + ')');
    check(hasLog(en, '[config] lang auto=' + want[i][1] + ' (watch ' + want[i][0] + ')'), 'm: log ASCII per ' + want[i][0]);
  }
  /* lingua fuori dalle sei, campo assente, getActiveWatchInfo() muta: niente navigator in node → 'en' */
  en = langEnv('ru_RU');
  st = pageState(en);
  check(!!st && st.lang_auto === 'en', 'm: watch ru_RU (lingua non tradotta) -> en, got ' + (st && st.lang_auto));
  check(hasLog(en, '[config] lang auto=en (default, watch ru_RU)'), 'm: log del ripiego con il locale dell\'orologio');
  en = langEnv(null);
  check(pageState(en).lang_auto === 'en', 'm: watchInfo senza `language` -> en');
  check(hasLog(en, '[config] lang auto=en (default, watch assente)'), 'm: log del ripiego senza lingua');
  en = langEnv(false);
  check(pageState(en).lang_auto === 'en', 'm: getActiveWatchInfo() nullo (orologio scollegato) -> en');
  /* ripiego 2 (D33): navigator.language, quando il runtime ce l'ha (WebView Android, pypkjs) */
  setNavigator('fr-CA');
  en = langEnv(null);
  check(pageState(en).lang_auto === 'fr', 'm: ripiego navigator.language -> fr');
  check(hasLog(en, '[config] lang auto=fr (navigator fr-CA)'), 'm: log del ripiego navigator');
  setNavigator('ja-JP');
  en = langEnv(null);
  check(pageState(en).lang_auto === 'en', 'm: navigator con una lingua non tradotta -> en');
  check(hasLog(en, '[config] lang auto=en (default, watch assente)'), 'm: log del ripiego finale');
  setNavigator('de-DE');
  en = langEnv('it_IT');
  check(pageState(en).lang_auto === 'it', 'm: l\'orologio vince su navigator (D33)');
  setNavigator(null);
  /* dizionari: tutte e sei le lingue, senza `keys` (la pagina lavora per indice) */
  en = langEnv('it_IT');
  st = pageState(en);
  check(!!st && !!st.i18n, 'm: i18n presente nello stato');
  check(!!st && st.i18n && JSON.stringify(Object.keys(st.i18n)) === '["en","it","de","fr","es","pt"]',
        'm: i18n con le sei lingue nell\'ordine di LANG_ORDER, senza `keys` (got ' + (st && st.i18n && Object.keys(st.i18n).join(',')) + ')');
  check(!!st && st.i18n.it[0] === 'Salva' && st.i18n.de[1] === 'Foto hinzuf\u00fcgen' && st.i18n.fr[2] === 'Photos : {0}' &&
        st.i18n.es[1] === 'A\u00f1adir foto' && st.i18n.pt[0] === 'Salvar',
        'm: i dizionari arrivano interi (accenti compresi, es/pt compresi)');
  check(st.i18n.en.length === 3 && st.i18n.it.length === 3 && st.i18n.de.length === 3 && st.i18n.fr.length === 3 &&
        st.i18n.es.length === 3 && st.i18n.pt.length === 3,
        'm: array paralleli della stessa lunghezza');
  check(st.settings && st.settings.lang === 0, 'm: settings.lang (byte 13) nello stato, 0 = automatica');
  check(!hasLog(en, /Salva|hinzuf|adir foto/), 'm: nessun testo dei dizionari nei log (F-S8-2)');
  /* modulo assente: la pagina resta in inglese minimo invece di non aprirsi */
  i18nTarget = null;
  en = langEnv('it_IT');
  st = pageState(en);
  check(!!st && st.i18n === null, 'm: i18n.js assente -> i18n null nello stato');
  check(hasLog(en, /^\[config\] i18n\.js mancante \(.*\): eseguire tools\/build_i18n\.py$/), 'm: log del modulo mancante');
  check(!!st && st.lang_auto === 'it', 'm: senza dizionari lang_auto resta calcolata');
  check(countLog(en, /i18n\.js mancante/) === 1, 'm: il require pigro non si ripete a ogni apertura');
  pageState(en);
  check(countLog(en, /i18n\.js mancante/) === 1, 'm: seconda apertura della pagina, nessun secondo log');
  /* modulo malformato (una lingua che non è un array) */
  i18nTarget = I18N_BAD;
  en = langEnv('it_IT');
  st = pageState(en);
  check(!!st && st.i18n === null, 'm: i18n.js malformato -> i18n null');
  check(hasLog(en, '[config] i18n.js malformato (it): pagina senza dizionari'), 'm: log del modulo malformato');
  /* S11/D39: una lingua che MANCA del tutto (i18n.js generato prima di es/pt, LANG_ORDER a sei):
   * stesso trattamento del malformato — niente dizionario parziale alla pagina */
  i18nTarget = I18N_MISS;
  en = langEnv('it_IT');
  st = pageState(en);
  check(!!st && st.i18n === null, 'm: i18n.js senza pt -> i18n null (S11/D39)');
  check(hasLog(en, '[config] i18n.js malformato (pt): pagina senza dizionari'), 'm: log della lingua mancante');
  check(!!st && st.lang_auto === 'it', 'm: senza dizionari lang_auto resta calcolata (lingua mancante)');
  i18nTarget = I18N_OK;
  restoreNavigator();
  next();
}]);

cases.push(['n dev: hooks.lang forza la lingua automatica, uno stato senza hook la ridà all\'orologio', function (next) {
  /* In emulatore la lingua dell'orologio è en_US e non si cambia: `--lang de` del dev server è
   * l'unico modo di vedere la config page "in automatico" in tedesco (D33). */
  var en = env({ platform: 'pypkjs',
                 devState: { v: 1, seq: 1, hooks: { scenario: 'photo', lang: 'de' } } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var st;
    check(!err, 'n: prima sync conclusa');
    check(hasLog(en, '[dev] hook lang: lingua automatica forzata a de'), 'n: hook letto da /state.json');
    st = pageState(en);
    check(!!st && st.lang_auto === 'de', 'n: lang_auto = de nonostante l\'orologio it_IT, got ' + (st && st.lang_auto));
    check(hasLog(en, '[config] lang auto=de (hook dev)'), 'n: log dell\'hook');
    check(!!st && st.dev === true, 'n: stato dev (pagina servita dal dev server)');
    /* dev server riavviato senza --lang: hooks senza `lang` → si torna alla lingua dell'orologio */
    devSave(en, { v: 1, seq: 2, hooks: { scenario: 'photo' } }, function (l) {
      var st2;
      check(hasLog(en, '[dev] hook lang rimosso: lingua automatica dall\'orologio', l), 'n: hook azzerato');
      st2 = pageState(en);
      check(!!st2 && st2.lang_auto === 'it', 'n: lang_auto torna quella dell\'orologio (it_IT), got ' + (st2 && st2.lang_auto));
      /* valore ignoto: rifiutato e azzerato, mai spedito alla pagina */
      devSave(en, { v: 1, seq: 3, hooks: { scenario: 'photo', lang: 'italiano' } }, function (l2) {
        var st3;
        check(hasLog(en, '[dev] hook lang non valido (italiano): ignorato', l2), 'n: hook ignoto rifiutato');
        st3 = pageState(en);
        check(!!st3 && st3.lang_auto === 'it', 'n: lang_auto resta quella dell\'orologio dopo un hook ignoto');
        next();
      });
    });
  });
}]);

cases.push(['o S12/D45: maschere delle cifre nello stato (piattaforma e glifi filtrati)', function (next) {
  var en, st, m, a, b, l, fx;

  /* --- emery: solo la piattaforma collegata, solo i glifi di "12:34" --- */
  setMasks(masksFixture());
  en = env({ watchInfo: WATCH_EMERY });
  st = pageState(en);
  check(!!st, 'o: stato della pagina leggibile');
  st = st || {};
  eq(st.preview_time, '12:34', 'o: preview_time');
  m = st.masks;
  check(!!m && m.v === 1, 'o: masks.v = 1');
  m = m || {};
  check(!!m.emery && !m.flint, 'o: solo la piattaforma collegata (emery)');
  eq(Object.keys(m.emery || {}).sort().join(','), 'anton,bebas', 'o: tutti i font restano');
  a = (m.emery && m.emery.anton && m.emery.anton.a) || {};
  b = (m.emery && m.emery.anton && m.emery.anton.b) || {};
  eq(Object.keys(a.glyphs || {}).sort().join(''), '0123456789:', 'o: taglia A = 10 digit (6 con il solo w) + il ":"');
  eq(Object.keys(b.glyphs || {}).sort().join(''), '0123456789', 'o: taglia B senza ":" (la strip non ce l\'ha)');
  check(!!(a.glyphs || {})['0'] && (a.glyphs || {})['0'].w === 8 && typeof (a.glyphs || {})['0'].bits === 'undefined' &&
        typeof (a.glyphs || {})['9'].bits === 'undefined', 'o: i glifi fuori da "12:34" portano solo w (griglia D25), niente bit');
  eq(a.strip_h, 12, 'o: metriche copiate (strip_h)');
  eq(a.ring, 2, 'o: metriche copiate (ring)');
  eq(a.shadow, 2, 'o: metriche copiate (shadow)');
  eq(a.cell_w, 40, 'o: metriche copiate (cell_w)');
  eq(a.digit_h, 9, 'o: metriche copiate (digit_h)');
  eq(a.glyphs['1'].w, 9, 'o: larghezza del glifo');
  eq(a.glyphs['1'].bits, fakeBits('1', 9, 12), 'o: bit del glifo invariati');
  /* 9 glifi per font (5 in A con il ':', 4 in B) x 2 font + 6 larghezze per taglia x 2 x 2 */
  check(hasLog(en, /^\[config\] masks emery: 2 font, 18 glifi \+ 24 larghezze, \d+ car\. di bit$/), 'o: log ASCII con i conteggi');
  /* seconda apertura: il modulo e' gia' in cache, lo stato non cambia */
  st = pageState(en);
  eq(Object.keys(((st || {}).masks || {}).emery || {}).sort().join(','), 'anton,bebas',
     'o: seconda apertura identica');

  /* --- revisione S12 (R-K): un font senza nemmeno una taglia valida resta fuori dall'hash --- */
  fx = masksFixture();
  fx.emery.rotto = { a: null, b: 7 };            /* c'e', ma nessuna taglia utilizzabile */
  fx.emery.vuoto = {};                           /* nemmeno una chiave */
  setMasks(fx);
  en = env({ watchInfo: WATCH_EMERY });
  st = pageState(en) || {};
  eq(Object.keys((st.masks || {}).emery || {}).sort().join(','), 'anton,bebas',
     'o: font senza taglie valide non entra nell\'hash (niente sottoalbero vuoto)');
  check(hasLog(en, /^\[config\] masks emery: 2 font, 18 glifi \+ 24 larghezze, \d+ car\. di bit$/),
        'o: il log conta 2 font, non 4');

  /* --- flint: cambia la piattaforma, non i glifi --- */
  setMasks(masksFixture());
  en = env({ watchInfo: WATCH_FLINT });
  st = pageState(en) || {};
  m = st.masks || {};
  check(!!m.flint && !m.emery, 'o: orologio flint -> solo le maschere flint');
  eq(Object.keys((m.flint.anton || {}).a.glyphs || {}).sort().join(''), '0123456789:', 'o: flint taglia A');
  eq((m.flint.anton.a.glyphs[':'] || {}).w, 5, 'o: flint, larghezza del ":"');
  eq(m.flint.anton.a.ring, 1, 'o: flint ring 1');
  eq(m.flint.anton.a.shadow, 0, 'o: flint senza ombra');

  /* --- modulo assente (build senza --masks-js): masks null, la pagina si apre lo stesso --- */
  setMasks(null);
  en = env({ watchInfo: WATCH_EMERY });
  l = logs.length;
  st = pageState(en) || {};
  eq(st.masks, null, 'o: modulo assente -> masks null');
  eq(st.preview_time, '12:34', 'o: preview_time c\'e\' comunque');
  check(hasLog(en, /^\[config\] digit_masks\.js mancante \(.*\): anteprima senza cifre$/),
        'o: log del modulo mancante');
  check(countLog(en, /digit_masks\.js mancante/, l) === 1, 'o: il require pigro non si ripete');
  pageState(en);
  check(countLog(en, /digit_masks\.js mancante/, l) === 1, 'o: niente secondo log alla riapertura');

  /* --- modulo malformato (versione diversa) --- */
  setMasks({ v: 2, emery: {} });
  en = env({ watchInfo: WATCH_EMERY });
  st = pageState(en) || {};
  eq(st.masks, null, 'o: modulo con v != 1 -> masks null');
  check(hasLog(en, '[config] digit_masks.js malformato: anteprima senza cifre'), 'o: log del malformato');

  /* --- modulo senza la piattaforma collegata (generato solo per emery) --- */
  setMasks({ v: 1, emery: masksFixture().emery });
  en = env({ watchInfo: WATCH_FLINT });
  st = pageState(en) || {};
  eq(st.masks, null, 'o: piattaforma assente -> masks null');
  check(hasLog(en, '[config] digit_masks.js senza la piattaforma flint: anteprima senza cifre'),
        'o: log della piattaforma assente');

  setMasks(masksFixture());
  next();
}]);

cases.push(['p S12/D44: sul telefono la pagina viaggia in base64 (data:...;base64,)', function (next) {
  var PFX = 'data:text/html;charset=utf-8;base64,';
  var page = require('../src/pkjs/config_page');
  var en, url, hash, body, st, i;
  setMasks(masksFixture());
  en = env({ watchInfo: WATCH_EMERY });
  url = pageUrl(en);
  check(url.slice(0, PFX.length) === PFX, 'p: prefisso data: con ;base64,');
  i = url.indexOf('#');
  check(i > PFX.length, 'p: c\'e\' l\'hash dopo il corpo');
  check(i === url.lastIndexOf('#'), 'p: un solo # (il base64 standard non ne ha)');
  body = url.slice(PFX.length, i);
  hash = url.slice(i + 1);
  check(/^[A-Za-z0-9+/]+={0,2}$/.test(body), 'p: corpo in base64 standard con padding');
  eq(Buffer.from(body, 'base64').toString('utf8'), page, 'p: il corpo e\' esattamente config_page.js');
  check(/^[A-Za-z0-9_-]+$/.test(hash), 'p: hash ancora base64url senza padding');
  try { st = JSON.parse(Buffer.from(b64.decode(hash)).toString('utf8')); } catch (e) { st = null; }
  check(!!st && st.v === 1, 'p: lo stato nell\'hash resta leggibile');
  check(hasLog(en, new RegExp('^\\[config\\] apro la pagina \\(URL ' + url.length +
                              ' car\\., stato ' + hash.length + '\\)$')),
        'p: log invariato con le lunghezze vere');
  /* piu' corto del percent-encoding di prima (D44): e' tutto il senso del cambio */
  check(url.length < PFX.length + encodeURIComponent(page).length + 1 + hash.length,
        'p: URL piu\' corto della forma percent-encoded');
  origLog('  p: URL ' + url.length + ' car. (pagina ' + body.length + ' + hash ' + hash.length +
          '), percent sarebbe ' + (encodeURIComponent(page).length + PFX.length + 1 + hash.length));
  next();
}]);

/* ---- S18: Duo scollegato, specchio delle impostazioni e slot 0, end-to-end (ramo telefono) ---- */

cases.push(['q S18/D177: formato della pagina con l\'orologio scollegato = snapshot dell\'ultimo HELLO', function (next) {
  /* index.js configState(): getActiveWatchInfo() nullo -> platform 'unknown' e fmt = watch.format.
   * Le regole B/N della pagina (fmt === 2) poggiano su questo ripiego. */
  function snapEnv(format, info) {
    return env({ watchInfo: info, setup: function () {
      var slots = [], k;
      for (k = 0; k < 12; k++) { slots.push({ state: 0, crc: 0 }); }
      if (format !== null) {
        global.localStorage.setItem(Album.WKEY, JSON.stringify({ at: 1, format: format, maxChunk: 3072, settingsCrc: 0x7EE7,
                                                                 openMs: 0, slots: slots, foreign: [] }));
      }
    } });
  }
  function row(format, info, plat, fmt, what) {
    var st = pageState(snapEnv(format, info)) || {};
    eq(st.platform, plat, 'q: ' + what + ', platform');
    eq(st.fmt, fmt, 'q: ' + what + ', fmt');
  }
  row(2, null, 'unknown', 2, 'scollegato, snapshot 2');
  row(1, null, 'unknown', 1, 'scollegato, snapshot 1');
  row(null, null, 'unknown', 1, 'scollegato, nessuno snapshot');
  row(3, null, 'unknown', 3, 'scollegato, snapshot 3 (Round 2, S23/D263)');
  row(99, null, 'unknown', 1, 'scollegato, snapshot con un formato ignoto');
  row(2, WATCH_EMERY, 'emery', 1, 'PT2 collegato, snapshot 2 (vince il collegato)');
  row(1, WATCH_FLINT, 'flint', 2, 'Duo collegato, snapshot 1 (vince il collegato)');
  row(1, WATCH_GABBRO, 'gabbro', 3, 'Round 2 collegato, snapshot 1 (vince il collegato)');
  row(3, WATCH_EMERY, 'emery', 1, 'PT2 collegato, snapshot 3 (vince il collegato)');
  row(null, WATCH_GABBRO, 'gabbro', 3, 'Round 2 collegato, nessuno snapshot');
  row(3, { platform: 'basalt', language: 'it_IT' }, 'basalt', 1, 'altra piattaforma nota');
  /* getActiveWatchInfo che lancia: come scollegato */
  var en = snapEnv(2, null), st;
  en.pebble.getActiveWatchInfo = function () { throw new Error('no watch'); };
  st = pageState(en) || {};
  eq(st.platform + ' ' + st.fmt, 'unknown 2', 'q: getActiveWatchInfo che lancia, snapshot 2');
  next();
}]);

/* Save della pagina VERA (ramo telefono): payload {v:1, settings, order, deleted, photos} percent-encoded
 * come lo manda pebblejs://close#. cb(dizionari spediti da qui in poi). */
var MSG_SETTINGS = 10;
function pageSave(en, payload, cb) {
  var l = logs.length, n0 = en.pebble.outbox.length;
  en.pebble.fire('webviewclosed', { response: encodeURIComponent(JSON.stringify(payload)) });
  waitFor(function () { return findLog(en, FINE, l) >= 0; }, function (err) {
    check(!err, 'pageSave: sync conclusa');
    cb(en.pebble.outbox.slice(n0), l);
  });
}
function settingsMsgs(out) { return out.filter(function (d) { return (d[keys.MSG] | 0) === MSG_SETTINGS; }); }
function savedAlbum() { return new Album(global.localStorage, function () {}).data; }
function copy(o) { return JSON.parse(JSON.stringify(o)); }
/* telefono vuoto + orologio con impostazioni sue (i byte di GalSettings passati in `patch`) */
function phoneEnv(patch, opts) {
  opts = opts || {};
  return env({ watchInfo: opts.watchInfo, setup: function (en) {
    var k;
    global.localStorage = memStorage();
    if (opts.format) { en.watch.format = opts.format; en.watch.maxChunk = 3072; }
    for (k in patch) { if (Object.prototype.hasOwnProperty.call(patch, k)) { en.watch.settings[+k] = patch[k]; } }
    if (opts.setup) { opts.setup(en); }
  } });
}

cases.push(['r S18/D174: telefono nuovo, orologio con font 5 e 180 min -> pagina giusta, Salva invariato muto, poi un campo', function (next) {
  var en = phoneEnv({ 2: 5, 7: 180, 8: 0 });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var st = pageState(en) || { settings: {} }, before = JSON.stringify(en.watch.settings), sent;
    check(!err, 'r: prima sync conclusa');
    eq(count(en, MSG_SETTINGS), 0, 'r: nessun SETTINGS al primo collegamento');
    eq(st.settings.font, 5, 'r: la pagina riceve il font dell\'orologio');
    eq(st.settings.interval_min, 180, 'r: la pagina riceve l\'intervallo dell\'orologio');
    eq(st.settingsSet, true, 'r: settingsSet vero per la pagina (mirrored): nessuna nota');
    eq(savedAlbum().settingsSet, false, 'r: ma l\'album resta specchio');
    pageSave(en, { v: 1, settings: copy(st.settings), order: [], deleted: [], photos: [] }, function (out) {
      eq(settingsMsgs(out).length, 0, 'r: Salva invariato -> nessun SETTINGS');
      eq(JSON.stringify(en.watch.settings), before, 'r: Salva invariato -> orologio intatto');
      eq(savedAlbum().settingsSet, false, 'r: Salva invariato -> album ancora specchio');
      sent = copy((pageState(en) || { settings: {} }).settings);
      sent.clock_mode = 2;
      pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out2) {
        var m = settingsMsgs(out2), b = m.length ? m[0][keys.SETTINGS] : [];
        eq(m.length, 1, 'r: un campo toccato -> un solo SETTINGS');
        eq(b.slice(0, 18).join(','), '1,0,5,2,0,0,0,180,0,0,1,15,0,0,0,0,0,0', 'r: SETTINGS = orologio + clock_mode 2');
        eq(en.watch.settings.join(','), '1,0,5,2,0,0,0,180,0,0,1,15,0,0,0,0,0,0', 'r: l\'orologio le applica');
        eq(savedAlbum().settingsSet, true, 'r: ora il telefono e\' l\'autorita\'');
        check(logs.slice(en.logStart).every(function (x) { return /^[\x20-\x7E]*$/.test(x); }), 'r: log solo ASCII');
        next();
      });
    });
  });
}]);

cases.push(['s S18: pagina aperta prima dell\'HELLO, orologio 1.0.0, PKJS riavviato a pagina aperta', function (next) {
  /* 1) la pagina si apre a orologio scollegato (default), poi l'HELLO arriva, poi Salva con un campo */
  var en = phoneEnv({ 2: 5, 7: 180, 8: 0 }, { setup: function (e) { e.pebble.nackNext = 1000; } }), st = pageState(en) || { settings: {} };
  eq(st.settings.font, 0, 's: pagina aperta prima dell\'HELLO = default');
  eq(st.settingsSet, false, 's: nessuno snapshot -> settingsSet falso');
  en.pebble.nackNext = 0;
  sync._reset();
  en.pebble.fire('ready');
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var sent = copy(st.settings);
    check(!err, 's: sync conclusa a pagina aperta');
    eq(savedAlbum().settings.font, 5, 's: allineato mentre la pagina era aperta');
    sent.order = 1;
    pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out) {
      var m = settingsMsgs(out), en2, crcNote;
      eq(m.length, 1, 's: un solo SETTINGS');
      eq(m.length ? m[0][keys.SETTINGS].slice(0, 18).join(',') : '', '1,0,5,0,0,0,0,180,0,1,1,15,0,0,0,0,0,0', 's: cambia solo `order`');
      /* cfgShown vale per UNA chiusura: un secondo webviewclosed senza apertura ripiega sulle correnti */
      sent = copy(savedAlbum().settings); sent.font = 0;      /* 0 = il valore dello `shown` vecchio: se restasse in vita, non conterebbe */
      pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out1) {
        eq(settingsMsgs(out1).length, 1, 's: seconda chiusura senza apertura: confronto con le correnti -> un SETTINGS');
        eq(savedAlbum().settings.font + ',' + savedAlbum().settings.interval_min, '0,180', 's: seconda chiusura: cambia solo il font');
        /* 2) orologio 1.0.0 (nessuna tupla SETTINGS) con impostazioni sue */
        en2 = phoneEnv({ 2: 5 }, { setup: function (e) { e.watch.noHelloSettings = true; } });
        waitFor(function () { return countLog(en2, FINE) >= 1; }, function (err2) {
          check(!err2, 's: orologio 1.0.0, sync conclusa');
          crcNote = pageState(en2) || { settings: {} };
          eq(crcNote.settings.font, 0, 's: orologio 1.0.0 -> la pagina mostra i default, come prima');
          eq(crcNote.settingsSet, false, 's: orologio 1.0.0 -> settingsSet falso, la nota compare');
          eq(count(en2, MSG_SETTINGS), 0, 's: orologio 1.0.0 -> nessun SETTINGS spontaneo');
          next();
        });
      });
    });
  });
}]);

cases.push(['t S18/D178: Duo con stile 2 e colore 3 -> la pagina normalizza, il Salva senza tocchi resta muto', function (next) {
  var en = phoneEnv({ 5: 3, 12: 2 }, { format: 2, watchInfo: WATCH_FLINT });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var st = pageState(en) || { settings: {} }, sent;
    check(!err, 't: prima sync conclusa');
    eq(st.fmt, 2, 't: fmt 2');
    eq(st.settings.digit_style, 2, 't: alla pagina arriva il valore dell\'orologio, non quello normalizzato');
    sent = copy(st.settings); sent.digit_style = 1; sent.text_color = 1;       /* applyUnavailable della pagina */
    pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out) {
      eq(settingsMsgs(out).length, 0, 't: nessun SETTINGS fantasma');
      eq(savedAlbum().settingsSet, false, 't: album ancora specchio');
      pageState(en);
      sent.interval_min = 60;
      pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out2) {
        var m = settingsMsgs(out2);
        eq(m.length, 1, 't: intervallo toccato -> un SETTINGS');
        eq(m.length ? m[0][keys.SETTINGS].slice(0, 18).join(',') : '', '1,0,0,0,0,3,0,60,0,0,1,15,2,0,0,0,0,0',
           't: intervallo nuovo, stile 2 e colore 3 dell\'orologio');
        next();
      });
    });
  });
}]);

cases.push(['u S18: foto aggiunta senza aver mai visto un HELLO -> slot 11, la foto 0 dell\'orologio resta', function (next) {
  var en = phoneEnv({}, { setup: function (e) {
    e.pebble.nackNext = 1000;
    e.watch.slots[0] = { state: 1, crc: 0x1234, photoId: 9, generation: 1 };
    e.watch.order = [0];
  } });
  pageState(en);
  en.pebble.nackNext = 0;
  sync._reset();
  var l = logs.length;
  en.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, settings: Album.defaultSettings(), order: [0], deleted: [],
    photos: [{ slot: 0, photo_id: 0x77, fmt: 1, len: 34200, crc: crcA, data: fixture.raw6.b64, name: 'n' }] }) });
  check(hasLog(en, '[album] nessun HELLO ancora: foto nuove negli slot alti (0->11)', l), 'u: log del rimappaggio');
  en.pebble.fire('ready');
  waitFor(function () { return findLog(en, FINE, l) >= 0; }, function (err) {
    check(!err, 'u: sync conclusa');
    eq(en.watch.slots[0].state + ':' + en.watch.slots[0].crc, '1:' + 0x1234, 'u: foto 0 dell\'orologio intatta');
    eq(en.watch.slots[11].crc, crcA, 'u: foto nuova nello slot 11');
    eq(en.watch.order.join(','), '11,0', 'u: ordine sull\'orologio');
    next();
  });
}]);

/* Orologio con impostazioni sue e una foto nello slot `slot`; la pagina si apre PRIMA dell'HELLO, che
 * arriva e viene elaborato a pagina aperta. cb(stato ricevuto dalla pagina). */
function openBeforeHello(en, what, cb) {
  var st = pageState(en) || { settings: {} };
  eq(st.watch, null, what + ': pagina partita senza snapshot');
  en.pebble.nackNext = 0;
  sync._reset();
  en.pebble.fire('ready');
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    check(!err, what + ': HELLO elaborato a pagina aperta');
    check(savedAlbum().watch !== null, what + ': ora lo snapshot c\'e\'');
    cb(st);
  });
}
function newPhoto(slot, id) { return { slot: slot, photo_id: id, fmt: 1, len: 34200, crc: crcA, data: fixture.raw6.b64, name: 'n' }; }

cases.push(['u2 S18: pagina aperta prima dell\'HELLO, Salva dopo -> la foto 0 dell\'orologio resta', function (next) {
  var en = phoneEnv({}, { setup: function (e) {
    e.pebble.nackNext = 1000;
    e.watch.slots[0] = { state: 1, crc: 0x1234, photoId: 9, generation: 1 };
    e.watch.order = [0];
  } });
  openBeforeHello(en, 'u2', function (st) {
    pageSave(en, { v: 1, settings: copy(st.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function () {
      eq(en.watch.slots[0].state + ':' + en.watch.slots[0].crc, '1:' + 0x1234, 'u2: foto 0 dell\'orologio intatta');
      eq(en.watch.slots[11].crc, crcA, 'u2: foto nuova nello slot 11');
      eq(en.watch.order.join(','), '11,0', 'u2: ordine sull\'orologio');
      /* noWatch vale per UNA chiusura: senza una nuova apertura non resta in vita */
      pageSave(en, { v: 1, settings: copy(st.settings), order: [1, 11], deleted: [], photos: [newPhoto(1, 0x78)] }, function () {
        eq(en.watch.slots[1].state + ',' + en.watch.slots[10].state, '1,0', 'u2: seconda chiusura senza apertura: slot del payload');
        /* la pagina riaperta ha lo snapshot: sceglie lei uno slot libero e il PKJS non lo sposta */
        check(!!(pageState(en) || {}).watch, 'u2: pagina riaperta con lo snapshot');
        pageSave(en, { v: 1, settings: copy(st.settings), order: [2, 1, 11], deleted: [], photos: [newPhoto(2, 0x79)] }, function () {
          eq(en.watch.slots[2].state + ',' + en.watch.slots[10].state, '1,0', 'u2: pagina con lo snapshot: slot scelto dalla pagina');
          next();
        });
      });
    });
  });
}]);

/* Il sistema ricrea il runtime del PKJS a pagina aperta: stesso localStorage e stesso orologio, variabili di
 * modulo perse. restart() non manda il 'ready'; reload() lo manda e aspetta la fine della sync. */
var CFG = 'galleria.v1.cfg';
function restart(en) {
  var old = en.pebble;
  sweepTimers();
  sync._reset();
  en.pebble = new FakePebble(en.watch, { platform: old.platform, watchInfo: old.watchInfo });
  global.Pebble = en.pebble;
  delete require.cache[INDEX];
  require(INDEX);
}
function reload(en, cb) {
  var l;
  restart(en);
  l = logs.length;
  en.pebble.fire('ready');
  waitFor(function () { return findLog(en, FINE, l) >= 0; }, cb);
}

cases.push(['v S18: PKJS riavviato a pagina aperta su un Duo -> nessun SETTINGS fantasma', function (next) {
  var en = phoneEnv({ 5: 3, 12: 2 }, { format: 2, watchInfo: WATCH_FLINT });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var sent = copy((pageState(en) || { settings: {} }).settings);
    check(!err, 'v: prima sync conclusa');
    sent.digit_style = 1; sent.text_color = 1;
    /* D180: senza la copia su disco (qui tolta a mano) vale il ripiego sulle correnti */
    global.localStorage.removeItem(CFG);
    reload(en, function (err2) {
      check(!err2, 'v: sync del runtime nuovo conclusa');
      pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out) {
        eq(settingsMsgs(out).length, 0, 'v: nessun SETTINGS');
        eq(savedAlbum().settingsSet, false, 'v: album ancora specchio');
        eq(en.watch.settings[12] + ',' + en.watch.settings[5], '2,3', 'v: stile e colore dell\'orologio intatti');
        sent.interval_min = 60;
        pageSave(en, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out2) {
          var m = settingsMsgs(out2);
          eq(m.length ? m[0][keys.SETTINGS].slice(0, 18).join(',') : '', '1,0,0,0,0,3,0,60,0,0,1,15,2,0,0,0,0,0', 'v: un campo toccato -> solo quello');
          next();
        });
      });
    });
  });
}]);

cases.push(['w S18: seconda apertura senza stato -> niente resta della prima', function (next) {
  var en = phoneEnv({ 2: 5 }, { setup: function (e) { e.pebble.nackNext = 1000; } });
  openBeforeHello(en, 'w', function (st) {
    var orig = Album.prototype.state, l = logs.length;
    Album.prototype.state = function () { throw new Error('stato rotto (test)'); };
    en.pebble.fire('showConfiguration');
    Album.prototype.state = orig;
    check(hasLog(en, /^\[config\] stato non serializzabile/, l), 'w: seconda apertura senza stato');
    eq(global.localStorage.getItem(CFG), null, 'w: via anche la copia su disco della prima (D180)');
    /* font 0 = valore mostrato dalla PRIMA pagina: con il suo `shown` non conterebbe come toccato */
    pageSave(en, { v: 1, settings: copy(st.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x79)] }, function (out) {
      eq(settingsMsgs(out).length, 1, 'w: confronto con le correnti (font 5 -> 0): un SETTINGS');
      eq(en.watch.settings[2], 0, 'w: font applicato');
      eq(en.watch.slots[0].state + ',' + en.watch.slots[11].state, '1,0', 'w: noWatch della prima apertura non resta');
      next();
    });
  });
}]);

/* Ambiente dev (pypkjs) senza /state.json: album vuoto, orologio irraggiungibile finche' il caso non lo sblocca. */
function devEnv(patch, setup) {
  return env({ platform: 'pypkjs', setup: function (en) {
    var k;
    global.localStorage = memStorage();
    en.pebble.nackNext = 1000;
    for (k in patch) { if (Object.prototype.hasOwnProperty.call(patch, k)) { en.watch.settings[+k] = patch[k]; } }
    if (setup) { setup(en); }
  } });
}

cases.push(['x S18: ramo dev, token della pagina -> fusione a tre vie e slot alti', function (next) {
  var en = devEnv({ 2: 5, 7: 180, 8: 0 });
  openBeforeHello(en, 'x', function (st) {
    var n0 = en.pebble.outbox.length, sent = copy(st.settings);
    sent.order = 1;
    devSave(en, { v: 1, seq: 1, settings: sent, order: [], deleted: [], photos: [] }, function () {
      var m = settingsMsgs(en.pebble.outbox.slice(n0)), en2, l;
      eq(m.length, 1, 'x: un solo SETTINGS');
      eq(m.length ? m[0][keys.SETTINGS].slice(0, 18).join(',') : '', '1,0,5,0,0,0,0,180,0,1,1,15,0,0,0,0,0,0', 'x: cambia solo `order`');
      /* foto nello slot 0: prima senza alcun HELLO, poi (en3) con l'HELLO a pagina aperta */
      function occupied(e) { e.watch.slots[0] = { state: 1, crc: 0x1234, photoId: 9, generation: 1 }; e.watch.order = [0]; }
      function slotsAre(e, what) {
        eq(e.watch.slots[0].crc, 0x1234, what + ': foto 0 dell\'orologio intatta');
        eq(e.watch.slots[11].crc, crcA, what + ': foto nuova nello slot 11');
      }
      en2 = devEnv({}, occupied);
      pageState(en2);
      en2.pebble.nackNext = 0;
      sync._reset();
      l = logs.length;
      devStub.saveState = { v: 1, seq: 2, settings: Album.defaultSettings(), order: [0], deleted: [], photos: [newPhoto(0, 0x7A)] };
      en2.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, dev: true, seq: 2 }) });
      en2.pebble.fire('ready');
      waitFor(function () { return findLog(en2, FINE, l) >= 0; }, function (err) {
        var en3;
        check(!err, 'x: sync conclusa');
        slotsAre(en2, 'x, nessun HELLO');
        en3 = devEnv({}, occupied);
        openBeforeHello(en3, 'x', function () {
          devSave(en3, { v: 1, seq: 3, settings: Album.defaultSettings(), order: [0], deleted: [], photos: [newPhoto(0, 0x7B)] }, function () {
            slotsAre(en3, 'x, HELLO a pagina aperta');
            next();
          });
        });
      });
    });
  });
}]);

/* ---- S18/D180: PKJS ricreato a pagina aperta, copia di shown/noWatch in galleria.v1.cfg ---- */

/* localStorage con contatori per 'operazione chiave' e guasti a scelta: st.bad[op](chiave) -> true lancia. */
function countedStorage() {
  var m = memStorage(), st = { n: {}, bad: {} };
  function wrap(op) {
    st[op] = function (k, v) {
      st.n[op + ' ' + k] = (st.n[op + ' ' + k] || 0) + 1;
      if (st.bad[op] && st.bad[op](k)) { throw new Error('storage gi\u00e0 pieno (test)'); }
      return m[op](k, v);
    };
  }
  wrap('getItem'); wrap('setItem'); wrap('removeItem');
  st.cfg = function () { return ['getItem', 'setItem', 'removeItem'].map(function (op) { return st.n[op + ' ' + CFG] || 0; }).join(','); };
  return st;
}
function isCfg(k) { return k === CFG; }
var OWN = { 2: 5, 7: 180, 8: 0 };                     /* orologio con font 5 e 180 min */
function blob(m) { return m.length ? m[0][keys.SETTINGS].slice(0, 18).join(',') : ''; }
/* orologio irraggiungibile finche' il caso non lo sblocca; `photo0` = ha gia' una foto nello slot 0 */
function lateEnv(patch, photo0, storage) {
  return phoneEnv(patch, { setup: function (e) {
    if (storage) { global.localStorage = storage; }
    e.pebble.nackNext = 1000;
    if (photo0) { e.watch.slots[0] = { state: 1, crc: 0x1234, photoId: 9, generation: 1 }; e.watch.order = [0]; }
  } });
}
/* pagina aperta coi default, HELLO a pagina aperta, PKJS ricreato. cb(en, stato della pagina) */
function openHelloReload(en, what, cb) {
  openBeforeHello(en, what, function (st) {
    eq(st.settings.font, 0, what + ': la pagina mostra i default');
    eq(savedAlbum().settings.font, en.watch.settings[2], what + ': specchio allineato a pagina aperta');
    reload(en, function (err) { check(!err, what + ': sync del runtime nuovo conclusa'); cb(st); });
  });
}

cases.push(['y1 D180: aperta prima dell\'HELLO, PKJS ricreato -> Salva muto; un campo toccato -> solo quello', function (next) {
  var en = lateEnv(OWN), before = JSON.stringify(en.watch.settings);
  openHelloReload(en, 'y1', function (st) {
    pageSave(en, { v: 1, settings: copy(st.settings), order: [], deleted: [], photos: [] }, function (out) {
      var en2;
      eq(settingsMsgs(out).length, 0, 'y1: Salva senza tocchi -> nessun SETTINGS');
      eq(savedAlbum().settingsSet, false, 'y1: album ancora specchio');
      eq(savedAlbum().settings.font, 5, 'y1: impostazioni dell\'album invariate');
      eq(JSON.stringify(en.watch.settings), before, 'y1: orologio invariato');
      en2 = lateEnv(OWN);
      openHelloReload(en2, 'y1b', function (st2) {
        var sent = copy(st2.settings);
        sent.clock_mode = 2;
        pageSave(en2, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out2) {
          var m = settingsMsgs(out2);
          eq(m.length, 1, 'y1: un campo toccato -> un solo SETTINGS');
          eq(blob(m), '1,0,5,2,0,0,0,180,0,0,1,15,0,0,0,0,0,0', 'y1: clock_mode 2, il resto dell\'orologio');
          next();
        });
      });
    });
  });
}]);

cases.push(['y2 D180: aperta senza snapshot, HELLO, PKJS ricreato, foto nuova -> slot 11, slot 0 intatto', function (next) {
  var en = lateEnv({}, true);
  openHelloReload(en, 'y2', function (st) {
    pageSave(en, { v: 1, settings: copy(st.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function () {
      eq(en.watch.slots[0].state + ':' + en.watch.slots[0].crc, '1:' + 0x1234, 'y2: foto 0 dell\'orologio intatta');
      eq(en.watch.slots[11].crc, crcA, 'y2: foto nuova nello slot 11');
      eq(en.watch.order.join(','), '11,0', 'y2: ordine sull\'orologio');
      /* controprova: aperta CON lo snapshot, noWatch falso sopravvive al riavvio e lo slot resta quello scelto */
      check(!!(pageState(en) || {}).watch, 'y2: riaperta con lo snapshot');
      eq(JSON.parse(global.localStorage.getItem(CFG)).noWatch, false, 'y2: noWatch falso nella chiave');
      reload(en, function () {
        pageSave(en, { v: 1, settings: copy(st.settings), order: [1, 11, 0], deleted: [], photos: [newPhoto(1, 0x78)] }, function () {
          eq(en.watch.slots[1].state + ',' + en.watch.slots[10].state, '1,0', 'y2: con lo snapshot lo slot e\' quello della pagina');
          next();
        });
      });
    });
  });
}]);

cases.push(['y3 D180: la chiave vive da showConfiguration a webviewclosed, qualunque sia la risposta', function (next) {
  var en = lateEnv(OWN), k, o, i, st,
      bad = [undefined, { response: '' }, { response: '{rotto' }, { response: '%E0%A4%A' }, { response: 'null' },
             { response: '{"v":2}' }, { response: '{"v":1,"dev":true,"seq":1}' }];
  st = pageState(en) || { settings: {} };
  k = global.localStorage.getItem(CFG);
  try { o = JSON.parse(k); } catch (e) { o = null; }
  eq(o && Object.keys(o).sort().join(','), 'fmt,noWatch,shown', 'y3: forma della chiave');
  eq(o && o.fmt, 1, 'y3: formato della pagina (S23)');
  eq(o && JSON.stringify(o.shown), JSON.stringify(Album.pageShownSettings(st.settings, st.fmt)), 'y3: shown = i 12 campi mostrati');
  eq(o && o.noWatch, true, 'y3: noWatch vero');
  for (i = 0; i < bad.length; i++) {
    global.localStorage.setItem(CFG, k);
    en.pebble.fire('webviewclosed', bad[i]);
    eq(global.localStorage.getItem(CFG), null, 'y3: chiave tolta, risposta ' + JSON.stringify(bad[i]));
  }
  openHelloReload(en, 'y3', function (st2) {
    check(global.localStorage.getItem(CFG) !== null, 'y3: HELLO, sync e riavvio non la toccano');
    en.pebble.fire('webviewclosed', { response: '' });
    eq(global.localStorage.getItem(CFG), null, 'y3: tolta anche dal runtime nuovo con risposta vuota');
    /* seconda chiusura senza apertura: ripiego sulle correnti (font 5), quindi i default contano come tocchi */
    pageSave(en, { v: 1, settings: copy(st2.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function (out) {
      eq(settingsMsgs(out).length, 1, 'y3: seconda chiusura: confronto con le correnti -> un SETTINGS');
      eq(en.watch.slots[0].state + ',' + en.watch.slots[11].state, '1,0', 'y3: seconda chiusura: noWatch falso');
      next();
    });
  });
}]);

cases.push(['y4 D180: chiave rovinata -> ignorata con un log, ripiego sulle correnti; shown fuori scala normalizzato', function (next) {
  var ok = Album.defaultSettings(), en, bad = [
    '{"shown":', '', 'null', '7', '"x"', '[]', '{}',
    JSON.stringify({ noWatch: true }), JSON.stringify({ shown: null, noWatch: true }),
    JSON.stringify({ shown: 'font', noWatch: true }), JSON.stringify({ shown: 3, noWatch: true }),
    JSON.stringify({ shown: [], noWatch: true }),
    JSON.stringify({ shown: ok }), JSON.stringify({ shown: ok, noWatch: 'true' }),
    JSON.stringify({ shown: ok, noWatch: 1 }), JSON.stringify({ shown: ok, noWatch: null })];
  (function one(i) {
    if (i >= bad.length) { return good(); }
    en = phoneEnv(OWN);
    waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
      global.localStorage.setItem(CFG, bad[i]);
      /* con i default come `shown` il font 0 non conterebbe; con noWatch vero la foto andrebbe nello slot 11 */
      pageSave(en, { v: 1, settings: copy(ok), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function (out, l) {
        eq(settingsMsgs(out).length, 1, 'y4: ' + bad[i] + ': ripiego sulle correnti');
        eq(en.watch.slots[0].state + ',' + en.watch.slots[11].state, '1,0', 'y4: ' + bad[i] + ': noWatch falso');
        eq(countLog(en, /^\[config\] galleria\.v1\.cfg non valida: ignorata$/, l), 1, 'y4: ' + bad[i] + ': una riga di log');
        eq(global.localStorage.getItem(CFG), null, 'y4: ' + bad[i] + ': chiave tolta');
        one(i + 1);
      });
    });
  })(0);
  function good() {
    en = phoneEnv(OWN);
    waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
      global.localStorage.setItem(CFG, JSON.stringify({ shown: { font: '5', interval_min: 180, layout: 99, altro: 1 }, noWatch: false }));
      pageSave(en, { v: 1, settings: copy(savedAlbum().settings), order: [], deleted: [], photos: [] }, function (out, l) {
        eq(settingsMsgs(out).length, 0, 'y4: shown normalizzato: nessun SETTINGS');
        eq(savedAlbum().settingsSet, false, 'y4: shown normalizzato: nessun campo conta come toccato');
        check(!hasLog(en, /non valida/, l), 'y4: shown normalizzato: chiave accettata');
        next();
      });
    });
  }
}]);

cases.push(['y5 D180: storage che lancia o assente -> la pagina si apre, il Salva si applica, basta la memoria', function (next) {
  var st = countedStorage(), en = lateEnv(OWN, true, st), l = logs.length;
  st.setItem(CFG, JSON.stringify({ shown: Album.normalizeSettings({ font: 2 }), noWatch: false }));   /* apertura precedente mai chiusa */
  st.bad.setItem = isCfg;
  openBeforeHello(en, 'y5', function (page) {
    eq(en.pebble.opened.length, 1, 'y5: setItem che lancia: pagina aperta');
    check(hasLog(en, /^\[config\] galleria\.v1\.cfg non scritta \([\x20-\x7E]*\): solo in memoria$/, l), 'y5: log ASCII della scrittura fallita');
    eq(st.getItem(CFG), null, 'y5: la copia dell\'apertura precedente non resta');
    st.bad.setItem = null;
    st.setItem(CFG, JSON.stringify({ shown: Album.normalizeSettings({ font: 2 }), noWatch: false }));    /* la memoria vince sulla chiave */
    pageSave(en, { v: 1, settings: copy(page.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function (out) {
      eq(settingsMsgs(out).length, 0, 'y5: con la memoria il Salva senza tocchi resta muto');
      eq(en.watch.slots[0].crc + ',' + en.watch.slots[11].crc, 0x1234 + ',' + crcA, 'y5: noWatch dalla memoria');
      removeFails();
    });
  });
  function removeFails() {
    var st2 = countedStorage(), en2 = lateEnv(OWN, false, st2), l2 = logs.length;
    st2.bad.removeItem = isCfg;
    openBeforeHello(en2, 'y5b', function (page) {
      var sent = copy(page.settings);
      eq(en2.pebble.opened.length, 1, 'y5: removeItem che lancia: pagina aperta');
      sent.order = 1;
      pageSave(en2, { v: 1, settings: sent, order: [], deleted: [], photos: [] }, function (out, l3) {
        eq(blob(settingsMsgs(out)), '1,0,5,0,0,0,0,180,0,1,1,15,0,0,0,0,0,0', 'y5: removeItem che lancia: Salva applicato');
        check(hasLog(en2, /^\[config\] galleria\.v1\.cfg non tolta \([\x20-\x7E]*\)$/, l3), 'y5: log ASCII della rimozione fallita');
        check(logs.slice(l2).every(function (x) { return /^[\x20-\x7E]*$/.test(x); }), 'y5: log solo ASCII');
        getFails();
      });
    });
  }
  function getFails() {
    var st3 = countedStorage(), en3 = phoneEnv(OWN, { setup: function () { global.localStorage = st3; } });
    waitFor(function () { return countLog(en3, FINE) >= 1; }, function () {
      st3.bad.getItem = isCfg;
      pageSave(en3, { v: 1, settings: Album.defaultSettings(), order: [], deleted: [], photos: [] }, function (out, l4) {
        eq(settingsMsgs(out).length, 1, 'y5: getItem che lancia: ripiego sulle correnti');
        check(hasLog(en3, /^\[config\] galleria\.v1\.cfg non letta \([\x20-\x7E]*\)$/, l4), 'y5: log ASCII della lettura fallita');
        noStorage();
      });
    });
  }
  function noStorage() {
    var en4 = lateEnv(OWN), st4;
    global.localStorage = undefined;
    restart(en4);
    st4 = pageState(en4) || { settings: {} };
    eq(st4.settings.font, 0, 'y5: senza localStorage la pagina si apre');
    en4.pebble.fire('ready');
    waitFor(function () { return countLog(en4, FINE) >= 1; }, function (err) {
      check(!err, 'y5: senza localStorage, sync conclusa');
      pageSave(en4, { v: 1, settings: copy(st4.settings), order: [], deleted: [], photos: [] }, function (out) {
        eq(settingsMsgs(out).length, 0, 'y5: senza localStorage il Salva senza tocchi resta muto');
        global.localStorage = memStorage();
        next();
      });
    });
  }
}]);

cases.push(['y6 D180: webviewclosed in un runtime ricreato, prima del ready', function (next) {
  /* a) con la chiave: nessun HELLO mai visto, foto nello slot 0 e un campo toccato */
  var en = lateEnv(OWN, true), st = pageState(en) || { settings: {} }, sent = copy(st.settings), l, n0;
  sent.order = 1;
  restart(en);
  l = logs.length;
  en.pebble.fire('webviewclosed', { response: encodeURIComponent(JSON.stringify({ v: 1, settings: sent, order: [0], deleted: [], photos: [newPhoto(0, 0x77)] })) });
  eq(en.pebble.outbox.length, 0, 'y6: nessun invio prima del ready');
  eq(savedAlbum().settingsSet, true, 'y6: Salva scritto prima del ready');
  check(!!savedAlbum().photos[11] && !savedAlbum().photos[0], 'y6: foto nello slot 11');
  eq(global.localStorage.getItem(CFG), null, 'y6: chiave tolta');
  en.pebble.fire('ready');
  waitFor(function () { return findLog(en, FINE, l) >= 0; }, function (err) {
    var en2;
    check(!err, 'y6: il ready fa partire la sync');
    eq(en.watch.slots[0].crc + ',' + en.watch.slots[11].crc, 0x1234 + ',' + crcA, 'y6: foto 0 intatta, nuova nello slot 11');
    /* b) HELLO gia' visto dal runtime precedente: conta la chiave, non le correnti */
    en2 = lateEnv(OWN);
    openBeforeHello(en2, 'y6b', function (page) {
      restart(en2);
      l = logs.length; n0 = en2.pebble.outbox.length;
      en2.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, settings: copy(page.settings), order: [], deleted: [], photos: [] }) });
      en2.pebble.fire('ready');
      waitFor(function () { return findLog(en2, FINE, l) >= 0; }, function (err2) {
        check(!err2, 'y6: b, sync conclusa');
        eq(settingsMsgs(en2.pebble.outbox.slice(n0)).length, 0, 'y6: b, Salva senza tocchi muto');
        eq(en2.watch.settings[2], 5, 'y6: b, orologio invariato');
        /* c) senza chiave: ripiego sulle correnti, nessuna eccezione */
        restart(en2);
        l = logs.length;
        sent = copy(savedAlbum().settings); sent.order = 1;
        en2.pebble.fire('webviewclosed', { response: JSON.stringify({ v: 1, settings: sent, order: [], deleted: [], photos: [] }) });
        en2.pebble.fire('ready');
        waitFor(function () { return findLog(en2, FINE, l) >= 0; }, function (err3) {
          check(!err3, 'y6: c, sync conclusa');
          eq(blob(settingsMsgs(en2.pebble.outbox)), '1,0,5,0,0,0,0,180,0,1,1,15,0,0,0,0,0,0', 'y6: c, solo il campo toccato');
          next();
        });
      });
    });
  });
}]);

cases.push(['y7 D180: nessun accesso alla chiave durante HELLO e sync', function (next) {
  var st = countedStorage(), en = phoneEnv(OWN, { setup: function () { global.localStorage = st; } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var page, c1;
    check(!err, 'y7: prima sync conclusa');
    eq(st.cfg(), '0,0,0', 'y7: avvio, HELLO e sync: get/set/del della chiave');
    page = pageState(en) || { settings: {} };
    c1 = st.cfg();
    eq(st.n['setItem ' + CFG], 1, 'y7: una sola scrittura per apertura');
    en.pebble.fire('ready');
    waitFor(function () { return countLog(en, FINE) >= 2; }, function (err2) {
      check(!err2, 'y7: HELLO a pagina aperta');
      eq(st.cfg(), c1, 'y7: HELLO a pagina aperta: nessun accesso');
      pageSave(en, { v: 1, settings: copy(page.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function () {
        eq(en.watch.slots[0].crc, crcA, 'y7: foto sincronizzata');
        eq(st.n['setItem ' + CFG], 1, 'y7: chiusura e sync con una foto: nessuna scrittura');
        eq(st.n['getItem ' + CFG] || 0, 0, 'y7: con la memoria la chiave non si legge');
        eq(st.getItem(CFG), null, 'y7: chiave tolta');
        next();
      });
    });
  });
}]);

cases.push(['y8 D180: ramo dev con il PKJS ricreato -> fusione e slot alti dalla chiave', function (next) {
  var en = devEnv(OWN, function (e) { e.watch.slots[0] = { state: 1, crc: 0x1234, photoId: 9, generation: 1 }; e.watch.order = [0]; });
  openHelloReload(en, 'y8', function (st) {
    var n0 = en.pebble.outbox.length, sent = copy(st.settings), vero = Album.prototype.applyPayload, visto;
    /* S23: anche dal token dev il formato della pagina arriva ad album.applyPayload */
    Album.prototype.applyPayload = function (p, o) { visto = o && o.fmt; return vero.call(this, p, o); };
    sent.order = 1;
    devSave(en, { v: 1, seq: 1, settings: sent, order: [0], deleted: [], photos: [newPhoto(0, 0x77)] }, function () {
      var m = settingsMsgs(en.pebble.outbox.slice(n0));
      Album.prototype.applyPayload = vero;
      eq(visto, 1, 'y8: il formato della pagina arriva all\'album');
      eq(m.length, 1, 'y8: un solo SETTINGS');
      eq(blob(m), '1,0,5,0,0,0,0,180,0,1,1,15,0,0,0,0,0,0', 'y8: cambia solo `order`');
      eq(en.watch.slots[0].crc + ',' + en.watch.slots[11].crc, 0x1234 + ',' + crcA, 'y8: foto 0 intatta, nuova nello slot 11');
      eq(global.localStorage.getItem(CFG), null, 'y8: chiave tolta');
      next();
    });
  });
}]);

/* ---- AF (D205-D209): aspetto dell'ora per foto, dalla pagina all'orologio ---- */
var MSG_LOOKS = 13, FINE_LOOKS = '[sync] fine: {"photosOk":0,"photosFailed":0,"settings":null,"order":null,"deletes":[],"photoCodes":[],"looks":"OK"}';
function msgs(out, m) { return out.filter(function (d) { return (d[keys.MSG] | 0) === m; }); }
/* foto dello slot 0 gia' sull'orologio (crcA, id 0x1111 come seededStorage) con la parola `word` */
function lookEnv(word, opts) {
  opts = opts || {};
  return env({ platform: opts.platform, devState: opts.devState, setup: function (en) {
    en.watch._commit(0, 1, 34200, crcA, 0x1111, word);
    if (opts.setup) { opts.setup(en); }
  } });
}
function lookPayload(looks, over) {
  var p = { v: 1, order: [0], deleted: [], photos: [] }, k;
  if (looks) { p.looks = looks; }
  for (k in (over || {})) { p[k] = over[k]; }
  return p;
}
function mine(look) { return [{ slot: 0, photo_id: 0x1111, look: look }]; }

cases.push(['z1 AF: aspetto cambiato dalla pagina -> un solo MSG 13, poi silenzio; tolto; specchio mai reso esplicito', function (next) {
  var en = lookEnv(0x76);
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    var st = pageState(en) || {};
    check(!err, 'z1: prima sync conclusa');
    eq(count(en, MSG_LOOKS), 0, 'z1: telefono che non ha deciso: nessun MSG 13');
    eq(JSON.stringify(st.photos && st.photos[0].look), '[1,4,2,-1]', 'z1: la pagina vede l\'aspetto dell\'orologio');
    check(!!st.watch && !('looks' in st.watch) && !!st.watch.slots, 'z1: lo snapshot per la pagina non porta looks');
    check(!('look' in savedAlbum().photos[0]), 'z1: aprire la pagina non rende esplicito lo specchio');
    pageSave(en, lookPayload(null, { settings: copy(st.settings) }), function (out) {
      eq(msgs(out, MSG_LOOKS).length, 0, 'z1: Salva senza toccare gli aspetti: nessun MSG 13');
      check(!('look' in savedAlbum().photos[0]), 'z1: e ancora nessuna decisione');
      pageSave(en, lookPayload(mine([1, 4, 2, 3])), function (out2, l) {
        eq(out2.map(function (d) { return d[keys.MSG]; }).join(), '1,13', 'z1: solo JS_READY e MSG 13');
        check(hasLog(en, FINE_LOOKS, l), 'z1: riepilogo'); check(hasLog(en, '[sync] ALBUM_LOOKS -> OK', l), 'z1: riga dell\'esito');
        eq(en.watch.slots[0].look, 0x476, 'z1: parola sull\'orologio');
        eq(JSON.stringify(pageState(en).photos[0].look), '[1,4,2,3]', 'z1: pagina riaperta senza un nuovo HELLO');
        en.pebble.fire('webviewclosed', { response: '' });
        pageSave(en, lookPayload(mine([-1, -1, -1, -1])), function (out3) {
          eq(msgs(out3, MSG_LOOKS).length + ',' + en.watch.slots[0].look, '1,0', 'z1: tolto');
          pageSave(en, lookPayload(null), function (out4) {
            eq(out4.length, 1, 'z1: poi solo il JS_READY');
            check(logs.slice(en.logStart).every(function (x) { return /^[\x20-\x7E]*$/.test(x); }), 'z1: log solo ASCII');
            next();
          });
        });
      });
    });
  });
}]);

cases.push(['z2 AF: foto sostituita -> parola nel BEGIN, nessun MSG 13; pagina riaperta senza un nuovo HELLO', function (next) {
  /* T1: A (0x76) tolta e sostituita da B nello stesso slot: nella pagina B non deve prendere l'aspetto di A */
  var raw = raw6.slice(), crcB, B;
  raw[9] ^= 1; crcB = crc.crc32(raw);
  B = { slot: 0, photo_id: 0x2222, fmt: 1, len: 34200, crc: crcB, data: b64.encode(raw), name: 'b' };
  var en = lookEnv(0x76);
  waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
    pageSave(en, lookPayload(null, { deleted: [0], photos: [B] }), function (out) {
      var b = msgs(out, 5)[0] || {};
      eq(msgs(out, MSG_LOOKS).length, 0, 'z2: nessun MSG 13'); eq(b[keys.LOOKS], undefined, 'z2: senza aspetto la tupla si omette');
      eq(en.watch.slots[0].crc + ',' + en.watch.slots[0].look, crcB + ',0', 'z2: la foto nuova non eredita');
      eq(JSON.stringify(pageState(en).photos[0].look), '[-1,-1,-1,-1]', 'z2: nella pagina B e\' "come le altre"');
      en.pebble.fire('webviewclosed', { response: '' });
      var C = newPhoto(1, 0x3333);
      pageSave(en, lookPayload([{ slot: 1, photo_id: 0x3333, look: [1, 2, 3, -1] }], { order: [0, 1], photos: [C] }), function (out2) {
        b = msgs(out2, 5)[0] || {};
        eq(JSON.stringify(b[keys.LOOKS]), '[142,0]', 'z2: foto nuova con aspetto: 0x008E nel BEGIN');
        eq(msgs(out2, MSG_LOOKS).length, 0, 'z2: il resto e\' uguale: nessun MSG 13');
        eq(en.watch.slots[1].look, 0x8E, 'z2: parola scritta con la foto');
        eq(JSON.stringify(pageState(en).photos[1].look), '[1,2,3,-1]', 'z2: pagina riaperta');
        en.pebble.fire('webviewclosed', { response: '' });
        /* orologio azzerato: foto e aspetti tornano insieme, senza MSG 13 */
        en.watch.wipe();
        var n0 = en.pebble.outbox.length, l = logs.length;
        en.pebble.fire('ready');
        waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
          eq(en.watch.slots[0].look + ',' + en.watch.slots[1].look, '0,' + 0x8E, 'z2: dopo il wipe gli aspetti tornano con le foto');
          eq(msgs(en.pebble.outbox.slice(n0), MSG_LOOKS).length, 0, 'z2: dopo il wipe nessun MSG 13');
          next();
        });
      });
    });
  });
}]);

cases.push(['z3 AF: MSG 13 fallito -> STORAGE_ERR ritentato (tetto 3), NOT_SUPPORTED e BAD_FORMAT mai', function (next) {
  function failing(code, name, retries, cb) {
    var en = lookEnv(0);
    waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
      en.fault = function (msg) { if (msg !== MSG_LOOKS) { return undefined; } en.watch.slots[0].look = 0; return [en.watch._status(code)]; };
      var l = logs.length, end = retries ? /rinuncio fino al prossimo HELLO/ : /errore permanente/;
      en.pebble.fire('webviewclosed', { response: JSON.stringify(lookPayload(mine([1, -1, -1, -1]))) });
      waitFor(function () { return hasLog(en, end, l); }, function (err) {
        check(!err, 'z3 ' + name + ': esito finale');
        eq(countLog(en, RETRY, l), retries, 'z3 ' + name + ': retry');
        eq(count(en, MSG_LOOKS), retries + 1, 'z3 ' + name + ': MSG 13 spediti');
        check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":0,"settings":null,"order":null,"deletes":[],"photoCodes":[],"looks":"' + name + '"}', l), 'z3 ' + name + ': riepilogo');
        check(hasLog(en, new RegExp('looks:' + name), l), 'z3 ' + name + ': etichetta nel log');
        eq(liveLong(), 0, 'z3 ' + name + ': nessun timer lungo vivo');
        cb();
      });
    });
  }
  failing(7, 'STORAGE_ERR', 3, function () { failing(6, 'NOT_SUPPORTED', 0, function () { failing(3, 'BAD_FORMAT', 0, next); }); });
}]);

cases.push(['z4 AF: orologio 1.2.0 -> nessun MSG 13 e nessuna tupla; aggiornato, la scelta arriva da sola', function (next) {
  var en = lookEnv(0, { setup: function (e) { e.watch.noLooks = true; } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
    var looks = mine([1, 4, 2, -1]).concat([{ slot: 1, photo_id: 0x3333, look: [1, 2, 3, -1] }]);
    pageSave(en, lookPayload(looks, { order: [0, 1], photos: [newPhoto(1, 0x3333)] }), function (out, l) {
      eq(msgs(out, MSG_LOOKS).length, 0, 'z4: nessun MSG 13');
      eq(out.filter(function (d) { return d[keys.LOOKS] !== undefined; }).length, 0, 'z4: nessuna tupla LOOKS');
      check(hasLog(en, '[sync] fine: {"photosOk":1,"photosFailed":0,"settings":null,"order":"OK","deletes":[],"photoCodes":[]}', l), 'z4: riepilogo di sempre');
      eq(JSON.stringify(savedAlbum().photos[0].look), '[1,4,2,-1]', 'z4: la scelta resta sul telefono');
      en.watch.noLooks = false;                     /* orologio aggiornato: le foto ci sono gia' */
      l = logs.length;
      en.pebble.fire('ready');
      waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
        check(hasLog(en, FINE_LOOKS, l), 'z4: aggiornato: solo MSG 13');
        eq(en.watch.slots[0].look + ',' + en.watch.slots[1].look, 0x76 + ',' + 0x8E, 'z4: aspetti sull\'orologio');
        next();
      });
    });
  });
}]);

cases.push(['z5 AF: foto estranea con un aspetto: mai toccata; Salva a orologio lontano; slot alti', function (next) {
  var en = lookEnv(0, { setup: function (e) { e.watch._commit(7, 1, 34200, 0x999, 77, 0x59B); } });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function () {
    pageSave(en, lookPayload(mine([0, -1, -1, -1])), function (out) {
      var d = msgs(out, MSG_LOOKS)[0] || {}, en2;
      eq((d[keys.LOOKS] || []).slice(14, 16).join(), '155,5', 'z5: la parola della foto estranea e\' rispecchiata');
      eq(en.watch.slots[7].look + ',' + en.watch.slots[0].look, 0x59B + ',1', 'z5: orologio');
      /* pagina aperta prima di qualunque HELLO: foto con aspetto nello slot alto, quella dell'orologio resta */
      en2 = phoneEnv({}, { setup: function (e) { e.pebble.nackNext = 1000; e.watch._commit(0, 1, 34200, 0x1234, 9, 0x76); } });
      openBeforeHello(en2, 'z5', function (st) {
        pageSave(en2, { v: 1, settings: copy(st.settings), order: [0], deleted: [], photos: [newPhoto(0, 0x77)],
                        looks: [{ slot: 0, photo_id: 0x77, look: [1, 2, 3, -1] }] }, function (out2) {
          eq(en2.watch.slots[0].look + ',' + en2.watch.slots[11].look, 0x76 + ',' + 0x8E, 'z5: aspetto nello slot 11, foto 0 intatta');
          eq(msgs(out2, MSG_LOOKS).length, 0, 'z5: nessun MSG 13');
          next();
        });
      });
    });
  });
}]);

cases.push(['z6 AF, dev: looks nello stato del dev server (ready) e in /save.json', function (next) {
  function state(look, over) {
    var s = { v: 1, full: true, seq: 1, order: [0], deleted: [], photos: [{ slot: 0, photo_id: 0x1111, fmt: 1, len: 34200, crc: crcA, url: '/photo/0.raw6' }] }, k;
    if (look) { s.looks = mine(look); }
    for (k in (over || {})) { s[k] = over[k]; }
    return s;
  }
  var en = lookEnv(0, { platform: 'pypkjs', devState: state([1, 2, 3, -1]) });
  waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) {
    check(!err, 'z6: sync conclusa');
    /* l'ordine dell'album di partenza non e' mai stato mandato: 13, poi 11; nessuna foto */
    check(hasLog(en, FINE_LOOKS.replace('"order":null', '"order":"OK"')), 'z6: --looks al ready');
    eq(en.watch.received.join(), '1,13,11', 'z6: MSG 13 prima dell\'ordine, nessuna foto'); eq(en.watch.slots[0].look, 0x8E, 'z6: parola 0x008E');
    devSave(en, state(null, { seq: 2 }), function () {
      eq(count(en, MSG_LOOKS), 1, 'z6: stato senza looks: l\'aspetto resta');
      devSave(en, state([-1, -1, -1, -1], { seq: 3 }), function () {
        eq(count(en, MSG_LOOKS) + ',' + en.watch.slots[0].look, '2,0', 'z6: tutto -1: tolto');
        next();
      });
    });
  });
}]);

/* ---- S21/D231, S23/D263: Pebble Round 2 (gabbro, formato 3) con index.js intero ---- */

var crcR = fixture.raw6r.crc >>> 0;
function roundPhoto(slot, id, over) {
  var p = { slot: slot, photo_id: id, fmt: 3, len: 40680, crc: fixture.raw6r.crc, data: fixture.raw6r.b64, name: 'tonda' }, k;
  for (k in (over || {})) { p[k] = over[k]; }
  return p;
}
/* telefono vuoto (o con lo storage dato) + Round 2 con un aspetto diverso dalle impostazioni di serie */
function roundEnv(opts) {
  opts = opts || {};
  return phoneEnv(opts.patch || {}, { watchInfo: (opts.watchInfo === undefined) ? WATCH_GABBRO : opts.watchInfo, format: 3, setup: function (en) {
    en.watch.maxChunk = 4096;
    if (opts.storage) { global.localStorage = opts.storage; }
    if (opts.setup) { opts.setup(en); }
  } });
}
function firstSync(en, what, cb) { waitFor(function () { return countLog(en, FINE) >= 1; }, function (err) { check(!err, what + ': prima sync conclusa'); cb(); }); }

cases.push(['aa1 S21, S23: Round 2 collegato -> pagina con fmt 3 e maschere emery; impostazioni e specchio come sempre', function (next) {
  var en;
  setMasks(masksFixture());
  en = roundEnv({ patch: { 2: 5, 12: 3, 5: 4 } });                    /* font 5, stile 3, colore 4: il Duo li normalizzerebbe, qui no */
  firstSync(en, 'aa1', function () {
    var st = pageState(en) || {}, l;
    eq(st.platform + ' ' + st.fmt, 'gabbro 3', 'aa1: piattaforma e formato per la pagina');
    eq(Object.keys(st.masks || {}).join(), 'v,emery', 'aa1: maschere emery');
    eq([st.settings.font, st.settings.digit_style, st.settings.text_color, st.settingsSet].join(), '5,3,4,true', 'aa1: impostazioni del Round 2 mostrate (specchio)');
    eq(st.watch && st.watch.format, 3, 'aa1: lo snapshot dice 3');
    check(hasLog(en, /^\[config\] masks emery: 2 font, /), 'aa1: log delle maschere');
    pageSave(en, { v: 1, settings: copy(st.settings), order: [], deleted: [], photos: [] }, function (out) {
      eq(settingsMsgs(out).length, 0, 'aa1: Salva senza tocchi: nessun SETTINGS');
      l = logs.length;
      pageSave(en, { v: 1, settings: (function () { var s = copy(st.settings); s.layout = 2; return s; })(), order: [], deleted: [], photos: [] }, function (out2) {
        eq(settingsMsgs(out2).length + ',' + en.watch.settings.slice(0, 3).join(), '1,1,2,5', 'aa1: un campo toccato: arriva al Round 2');
        check(!hasLog(en, /ERRORE|fallit|sconosciuto/, l), 'aa1: nessun errore');
        /* scollegato: vale il formato dello snapshot */
        en.pebble.watchInfo = null;
        st = pageState(en) || {};
        eq(st.platform + ' ' + st.fmt + ' ' + (st.watch && st.watch.format), 'unknown 3 3', 'aa1: scollegato');
        eq(Object.keys(st.masks || {}).join(), 'v,emery', 'aa1: scollegato, maschere emery');
        en.pebble.fire('webviewclosed', { response: '' });
        next();
      });
    });
  });
}]);

cases.push(['aa2 S21, S23: foto raw6 (di un Time 2) nell\'album con un Round 2 collegato -> mai mandata, nessun messaggio ne\' ritentativo; poi il Time 2 la riceve', function (next) {
  var en = roundEnv(), long0;
  firstSync(en, 'aa2', function () {
    var l = logs.length, r0 = en.watch.received.length;
    long0 = longTimers.length;
    pageSave(en, { v: 1, order: [0], deleted: [], photos: [newPhoto(0, 0x2101)], looks: [{ slot: 0, photo_id: 0x2101, look: [1, 4, 2, -1] }] }, function (out) {
      eq(out.map(function (d) { return d[keys.MSG]; }).join(), '1', 'aa2: solo JS_READY: nessuna foto e nessun ordine, che per il Round 2 non e\' cambiato');
      eq(savedAlbum().photos[0].fmts[1].crc, crcA, 'aa2: la foto e\' nell\'album del telefono');
      eq(global.localStorage.getItem('galleria.v1.p0.1'), fixture.raw6.b64, 'aa2: con il suo payload');
      check(hasLog(en, '[album] slot 0: foto per un altro orologio (non formato 3)', l), 'aa2: riga di log');
      check(hasLog(en, '[sync] fine: {"photosOk":0,"photosFailed":0,"settings":null,"order":null,"deletes":[],"photoCodes":[]}', l), 'aa2: la sync finisce senza errori');
      /* un secondo HELLO e un'attesa: silenzio, nessun timer lungo */
      l = logs.length;
      en.pebble.fire('ready');
      waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
        realSetTimeout(function () {
          eq(en.watch.received.slice(r0).join(), '1,1', 'aa2: al secondo HELLO niente');
          eq([longTimers.length - long0, countLog(en, RETRY), liveLong()].join(), '0,0,0', 'aa2: nessun ritentativo');
          check(en.watch.slots.every(function (s) { return s.state === 0; }), 'aa2: il Round 2 resta senza foto');
          /* lo stesso telefono con un Time 2: la foto parte, con il suo aspetto */
          en.watch = en.pebble.watch = new FakeWatch({ format: 1, log: function () {} });
          en.pebble.watchInfo = WATCH_EMERY;
          l = logs.length;
          en.pebble.fire('ready');
          waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
            eq([en.watch.slots[0].state, en.watch.slots[0].crc >>> 0, en.watch.slots[0].look].join(), [1, crcA, 0x76].join(), 'aa2: il Time 2 la riceve');
            next();
          });
        }, 120);
      });
    });
  });
}]);

cases.push(['aa3 S21: raw6r da webviewclosed all\'orologio: foto con aspetto, aspetto cambiato, sostituita, eliminata', function (next) {
  var en = roundEnv(), raw = b64.decode(fixture.raw6r.b64), B;
  raw[40679] ^= 1;
  B = roundPhoto(0, 0x2202, { crc: crc.crc32(raw), data: b64.encode(raw) });
  firstSync(en, 'aa3', function () {
    pageSave(en, { v: 1, order: [0], deleted: [], photos: [roundPhoto(0, 0x2201)], looks: [{ slot: 0, photo_id: 0x2201, look: [1, 2, 3, -1] }] }, function (out, l) {
      var b = msgs(out, 5)[0] || {};
      eq(JSON.stringify([b[keys.FORMAT], b[keys.LENGTH], b[keys.LOOKS]]), '[3,40680,[142,0]]', 'aa3: PHOTO_BEGIN');
      eq(msgs(out, 6).map(function (d) { return d[keys.DATA].length; }).join(), '4096,4096,4096,4096,4096,4096,4096,4096,4096,3816', 'aa3: 10 PHOTO_DATA');
      eq([en.watch.slots[0].crc >>> 0, crc.crc32(en.watch.buffers[0]), en.watch.slots[0].look].join(), [crcR, crcR, 0x8E].join(), 'aa3: foto e aspetto sull\'orologio');
      check(hasLog(en, '[sync] fine: {"photosOk":1,"photosFailed":0,"settings":null,"order":"OK","deletes":[],"photoCodes":[]}', l), 'aa3: riepilogo');
      check(hasLog(en, /^\[album\] payload delta: ok, cambiato true, nuove \[0\]/, l), 'aa3: payload applicato');
      pageSave(en, { v: 1, looks: [{ slot: 0, photo_id: 0x2201, look: [2, -1, -1, -1] }] }, function (out2) {
        eq(out2.map(function (d) { return d[keys.MSG]; }).join() + ' ' + en.watch.slots[0].look, '1,13 3', 'aa3: aspetto cambiato: solo MSG 13');
        var url = pageUrl(en), dec = require('../src/pkjs/config/page_core').decodeState(url.slice(url.indexOf('#')));
        eq(JSON.stringify([dec.photos[0].id, dec.photos[0].fmts, dec.photos[0].look, dec.order, dec.fmt]), '[8705,{"3":{"len":40680,"crc":' + crcR + '}},[2,-1,-1,-1],[0],3]',
           'aa3: la pagina la riconosce: formato 3, al suo posto, con il suo aspetto');
        en.pebble.fire('webviewclosed', { response: '' });
        pageSave(en, { v: 1, order: [0], deleted: [0], photos: [B] }, function (out3) {
          eq([msgs(out3, 5).length, msgs(out3, 12).length, en.watch.slots[0].crc >>> 0, en.watch.slots[0].look].join(), [1, 0, B.crc, 0].join(), 'aa3: sostituita, senza l\'aspetto di prima');
          pageSave(en, { v: 1, order: [], deleted: [0], photos: [] }, function (out4) {
            eq([msgs(out4, 12).length, en.watch.slots[0].state, savedAlbum().photos[0], global.localStorage.getItem('galleria.v1.p0.3')].join(), '1,0,,', 'aa3: eliminata dall\'orologio e dal telefono');
            check(logs.slice(en.logStart).every(function (x) { return /^[\x20-\x7E]*$/.test(x); }), 'aa3: log solo ASCII');
            next();
          });
        });
      });
    });
  });
}]);

cases.push(['aa4 S23/D267: foto raw6r tolta e raw6 messa nello stesso slot -> il Round 2 perde la vecchia, il Time 2 riceve la nuova', function (next) {
  /* Fino al blocco 4 il Round 2 la teneva (limite dichiarato nella specifica S21 §9). */
  var en = roundEnv(), gabbro;
  firstSync(en, 'aa4', function () {
    pageSave(en, { v: 1, order: [0], deleted: [], photos: [roundPhoto(0, 0x2301)] }, function () {
      pageSave(en, { v: 1, order: [0], deleted: [0], photos: [newPhoto(0, 0x2302)] }, function (out, l) {
        eq([msgs(out, 5).length, msgs(out, 12).length, en.watch.slots[0].state].join(), [0, 1, 0].join(), 'aa4: una eliminazione, nessuna foto');
        check(hasLog(en, '[album] slot 0: foto per un altro orologio (non formato 3)', l), 'aa4: riga di log');
        eq([global.localStorage.getItem('galleria.v1.p0.3'), savedAlbum().photos[0].id].join(), [null, 0x2302].join(), 'aa4: sul telefono c\'e\' solo la nuova');
        gabbro = en.watch;
        en.watch = en.pebble.watch = new FakeWatch({ format: 1, log: function () {} });
        en.pebble.watchInfo = WATCH_EMERY;
        reload(en, function () {
          eq([en.watch.slots[0].crc >>> 0, count(en, 12), gabbro.slots[0].state].join(), [crcA, 0, 0].join(), 'aa4: il Time 2 riceve la sua');
          next();
        });
      });
    });
  });
}]);

cases.push(['aa5 S21, dev: stato del dev server con tre formati per foto -> ogni orologio scarica e riceve solo il suo', function (next) {
  var FX = { 1: fixture.raw6, 2: fixture.raw1, 3: fixture.raw6r }, asked = [], orig = devStub.fetchPhotoB64, state = { v: 1, full: true, seq: 1, order: [], deleted: [], photos: [] }, k, st;
  for (k = 0; k < 12; k++) {
    state.order.push(k);
    [1, 2, 3].forEach(function (f) { state.photos.push({ slot: k, photo_id: 0x2400 + k, fmt: f, len: FX[f].len, crc: FX[f].crc, url: '/photo/x' }); });
  }
  devStub.fetchPhotoB64 = function (slot, f, cb) { asked.push(slot + '.' + f); cb(null, FX[f].b64); };
  function visit(info, format, chunk, storage, cb) {
    var en = env({ platform: 'pypkjs', devState: state, watchInfo: info, setup: function (e) { global.localStorage = storage; e.watch.format = format; e.watch.maxChunk = chunk; } });
    asked = [];
    firstSync(en, 'aa5, formato ' + format, function () {
      check(hasLog(en, /^\[album\] payload completo: ok, .*eliminate \[\]$/), 'aa5: 36 voci accettate senza errori');
      check(hasLog(en, /^\[album\] 12 foto \[0:61R 1:61R .*11:61R\]/), 'aa5: riepilogo 0:61R');
      eq(asked.join(), state.order.map(function (s) { return s + '.' + format; }).join(), 'aa5: scaricati solo i 12 payload del formato ' + format);
      check(en.watch.slots.every(function (s) { return s.state === 1 && (s.crc >>> 0) === (FX[format].crc >>> 0) && s.length === FX[format].len; }), 'aa5: 12 foto giuste sull\'orologio');
      check(hasLog(en, '[sync] fine: {"photosOk":12,"photosFailed":0,"settings":null,"order":"OK","deletes":[],"photoCodes":[]}'), 'aa5: riepilogo della sync');
      cb();
    });
  }
  st = memStorage();
  visit(WATCH_GABBRO, 3, 4096, st, function () {
    visit(WATCH_EMERY, 1, 4096, st, function () {                    /* stesso telefono: i raw6r gia' scaricati restano */
      var a = new Album(st, function () {});
      check(a.data.photos.every(function (p) { return p.fmts[1].stored && p.fmts[3].stored && !p.fmts[2].stored; }), 'aa5: sul telefono raw6 e raw6r, il raw1 mai chiesto');
      devStub.fetchPhotoB64 = orig;
      next();
    });
  });
}]);

/* ---- S23 (D243, D263, D267): piu' orologi sullo stesso telefono, index.js intero e la pagina vera (page_core.js) ---- */

var core = require('../src/pkjs/config/page_core');
/* La pagina come la legge la WebView: stato dall'hash dell'URL, poi le tessere. */
function openPage(en) {
  var url = pageUrl(en), s = core.decodeState(url.slice(url.indexOf('#')));
  return { state: s, tiles: core.buildTiles(s) };
}
function show(tiles) { return tiles.map(function (t) { return t.slot + ' ' + (t.kind === 'foreign' ? 'estranea' : t.name + (t.hasFmt ? '' : ' (altro)')); }).sort().join(' | '); }
/* Si collega un altro orologio: l'app Pebble crea un PKJS nuovo, il localStorage e' lo stesso. */
function plug(en, watch, info, cb) {
  en.watch = en.pebble.watch = watch;
  en.pebble.watchInfo = info;
  reload(en, function (err) { check(!err, 'collegato ' + info.platform + ': sync conclusa'); cb(); });
}
function alienIn(watch, slot, crc32) { watch._commit(slot, watch.format, 1, crc32, 9, 0); return watch; }
function due() { return JSON.parse(global.localStorage.getItem(Album.KEY)).due; }

cases.push(['ab1 S23/D263: lo stato di index.js riletto dalla pagina vera -> piattaforma, formato e foto giusti', function (next) {
  /* Senza questo caso un index.js e un page_core.js cambiati in momenti diversi tornano al formato 1 in silenzio. */
  var W = [[1, 4096, WATCH_EMERY, newPhoto(3, 0x3101), 'emery'], [2, 3072, WATCH_FLINT, { slot: 3, photo_id: 0x3102, fmt: 2, len: 3024, crc: fixture.raw1.crc, data: fixture.raw1.b64, name: 'n' }, 'flint'],
           [3, 4096, WATCH_GABBRO, roundPhoto(3, 0x3103), 'gabbro']];
  setMasks(masksFixture());
  (function one(i) {
    var t = W[i], en;
    if (!t) { return next(); }
    en = roundEnv({ watchInfo: t[2], setup: function (e) { e.watch.format = t[0]; e.watch.maxChunk = t[1]; } });
    firstSync(en, 'ab1 ' + t[4], function () {
      pageSave(en, { v: 1, order: [3], deleted: [], photos: [t[3]] }, function () {
        var p = openPage(en), s = p.state;
        eq([s.ok, s.platform, s.fmt].join(), [true, t[4], t[0]].join(), 'ab1 ' + t[4] + ': piattaforma e formato');
        eq(JSON.stringify(s.photos[3].fmts), JSON.stringify((function () { var o = {}; o[t[0]] = { len: t[3].len, crc: t[3].crc >>> 0 }; return o; })()), 'ab1 ' + t[4] + ': formato della foto');
        eq(p.tiles.map(function (x) { return [x.slot, x.hasFmt, x.pending].join(' '); }).join(), '3 true false', 'ab1 ' + t[4] + ': tessera di questo orologio, gia\' arrivata');
        eq(!!s.watch && s.watch.slots[3].state, 1, 'ab1 ' + t[4] + ': con lo snapshot');
        check(!!s.masks && !!s.masks[t[0] === 2 ? 'flint' : 'emery'], 'ab1 ' + t[4] + ': maschere');
        /* scollegato: stesso formato, dall'ultimo HELLO */
        en.pebble.watchInfo = null;
        s = openPage(en).state;
        eq([s.fmt, !!s.watch].join(), [t[0], true].join(), 'ab1 ' + t[4] + ': scollegato, stesso formato e stesso snapshot');
        one(i + 1);
      });
    });
  })(0);
}]);

cases.push(['ab2 S23/D263: ultimo HELLO di un altro orologio -> pagina senza snapshot, foto nuova negli slot alti', function (next) {
  var t2 = alienIn(new FakeWatch({ format: 1, log: function () {} }), 7, 0x7777), en = phoneEnv({}, { setup: function (e) { e.watch = e.pebble.watch = t2; } }), r2, l;
  firstSync(en, 'ab2', function () {
    var p = openPage(en);
    eq(show(p.tiles), '7 estranea', 'ab2: con il Time 2 la sua estranea si vede');
    en.pebble.fire('webviewclosed', { response: '' });
    /* si collega un Round 2 con una foto sua nello slot 0; la pagina si apre prima del suo HELLO */
    r2 = alienIn(new FakeWatch({ format: 3, log: function () {} }), 0, 0x1234);
    en.watch = en.pebble.watch = r2; en.pebble.watchInfo = WATCH_GABBRO;
    restart(en);
    p = openPage(en);
    eq([p.state.platform, p.state.fmt, p.state.watch, p.tiles.length].join(), ['gabbro', 3, null, 0].join(), 'ab2: con il Round 2: niente snapshot, nessuna estranea di un altro');
    eq(JSON.stringify([JSON.parse(global.localStorage.getItem(CFG)).noWatch, JSON.parse(global.localStorage.getItem(CFG)).fmt]), '[true,3]', 'ab2: ricordato nella chiave');
    l = logs.length;
    en.pebble.fire('ready');                                              /* l'HELLO arriva a pagina aperta */
    waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
      pageSave(en, { v: 1, settings: copy(p.state.settings), order: [0], deleted: [], photos: [roundPhoto(0, 0x3201)] }, function (out, l2) {
        check(hasLog(en, '[album] pagina aperta prima dell\'HELLO: foto nuove negli slot alti (0->11)', l2), 'ab2: log degli slot alti');
        eq([r2.slots[0].crc, r2.slots[11].crc >>> 0].join(), [0x1234, crcR].join(), 'ab2: la foto che il Round 2 aveva resta');
        p = openPage(en);
        eq(show(p.tiles), '0 estranea | 11 tonda', 'ab2: riaperta: le foto del Round 2');
        eq(t2.slots[7].crc, 0x7777, 'ab2: il Time 2 non c\'entra');
        next();
      });
    });
  });
}]);

/* Pagina aperta con un Time 2 che ha una estranea nello slot 5; poi si collega un Round 2 che ha una foto sua nello slot 5, e solo
 * allora la pagina torna con «togli la 5». `edit` cambia la copia su disco; riavvio = PKJS ricreato a pagina aperta. */
function swapAtPageOpen(what, riavvio, edit, cb) {
  var t2 = alienIn(new FakeWatch({ format: 1, log: function () {} }), 5, 0x5555), r2 = alienIn(new FakeWatch({ format: 3, log: function () {} }), 5, 0x6666);
  var en = phoneEnv({}, { setup: function (e) { e.watch = e.pebble.watch = t2; } });
  firstSync(en, what, function () {
    var p = openPage(en), l;
    eq(show(p.tiles), '5 estranea', what + ': la pagina con il Time 2');
    if (edit) { edit(); }
    en.watch = en.pebble.watch = r2; en.pebble.watchInfo = WATCH_GABBRO;
    if (riavvio) { restart(en); } else { sync._reset(); }
    l = logs.length;
    en.pebble.fire('ready');
    waitFor(function () { return findLog(en, FINE, l) >= 0; }, function () {
      pageSave(en, { v: 1, settings: copy(p.state.settings), order: [5], deleted: [5], photos: [] }, function () { cb(en, t2, r2); });
    });
  });
}

cases.push(['ab3 S23: `fmt` della pagina, in memoria e riletto dal disco dopo un PKJS ricreato -> si toglie dall\'orologio giusto', function (next) {
  (function one(i) {
    var what = 'ab3, ' + (i ? 'PKJS ricreato' : 'stesso PKJS');
    if (i > 1) { return next(); }
    swapAtPageOpen(what, i === 1, null, function (en, t2, r2) {
      eq(r2.slots[5].crc, 0x6666, what + ': il Round 2 tiene la sua foto');
      eq(JSON.stringify(due()), '{"1":{"del":[[5,0]]}}', what + ': segnata per il Time 2');
      plug(en, t2, WATCH_EMERY, function () {
        eq(t2.slots[5].state + ',' + r2.slots[5].state, '0,1', what + ': tolta dal Time 2 quando torna');
        eq(due(), undefined, what + ': niente piu\' da dire');
        one(i + 1);
      });
    });
  })(0);
}]);

cases.push(['ab4 S23: copia su disco senza `fmt` (1.3.0) o con un formato ignoto -> il resto vale, l\'orologio e\' quello dell\'ultimo HELLO', function (next) {
  var bad = [undefined, 99, '1', null];
  (function one(i) {
    var what = 'ab4, fmt ' + JSON.stringify(bad[i]), l = logs.length;
    if (i >= bad.length) { return next(); }
    swapAtPageOpen(what, true, function () {
      var o = JSON.parse(global.localStorage.getItem(CFG));
      o.fmt = bad[i];
      global.localStorage.setItem(CFG, JSON.stringify(o));
    }, function (en, t2, r2) {
      check(!hasLog(en, /galleria\.v1\.cfg non valida/, l), what + ': la copia vale lo stesso');
      eq(r2.slots[5].state + ',' + t2.slots[5].state, '0,1', what + ': vale l\'ultimo orologio visto, come nella 1.3.0');
      one(i + 1);
    });
  })(0);
}]);

cases.push(['ab7 S23: galleria.v1.cfg non scrivibile, passa un altro orologio, torna quello della pagina e il Salva arriva prima del ready', function (next) {
  /* Il formato della pagina non lo sa piu' nessuno: il ripiego prende l'orologio collegato, che qui e' quello giusto, e non quello dell'ultimo
   * HELLO. Il giro piu' corto (collegato un altro orologio, Salva prima del suo HELLO) resta sbagliato: i due casi non si distinguono. */
  var t2 = alienIn(new FakeWatch({ format: 1, log: function () {} }), 5, 0x5555), r2 = alienIn(new FakeWatch({ format: 3, log: function () {} }), 5, 0x6666);
  var st = countedStorage(), en;
  st.bad.setItem = isCfg;
  en = phoneEnv({}, { setup: function (e) { global.localStorage = st; e.watch = e.pebble.watch = t2; } });
  firstSync(en, 'ab7', function () {
    var p = openPage(en);
    eq(show(p.tiles), '5 estranea', 'ab7: la pagina con il Time 2');
    check(hasLog(en, /^\[config\] galleria\.v1\.cfg non scritta /), 'ab7: la copia non si scrive');
    plug(en, r2, WATCH_GABBRO, function () {
      var l;
      en.watch = en.pebble.watch = t2; en.pebble.watchInfo = WATCH_EMERY;
      restart(en);
      eq(st.getItem(CFG), null, 'ab7: nessuna copia');
      l = logs.length;
      en.pebble.fire('webviewclosed', { response: encodeURIComponent(JSON.stringify({ v: 1, settings: copy(p.state.settings), order: [], deleted: [5], photos: [] })) });
      eq(Object.keys(due() || {}).join(), '1', 'ab7: segnata per l\'orologio collegato');
      en.pebble.fire('ready');
      waitFor(function () { return findLog(en, FINE, l) >= 0; }, function (err) {
        check(!err, 'ab7: sync conclusa');
        eq(t2.slots[5].state, 0, 'ab7: tolta dal Time 2');
        plug(en, r2, WATCH_GABBRO, function () {
          eq([r2.slots[5].state, r2.slots[5].crc].join(), [1, 0x6666].join(), 'ab7: il Round 2 tiene la sua foto');
          eq(due(), undefined, 'ab7: niente piu\' da dire');
          next();
        });
      });
    });
  });
}]);

cases.push(['ab5 S23/D243: un telefono, Time 2 e Round 2, con le pagine vere -> ognuno ha le sue foto e solo quelle', function (next) {
  var t2 = new FakeWatch({ format: 1, log: function () {} }), r2 = new FakeWatch({ format: 3, log: function () {} }), en = phoneEnv({}, { setup: function (e) { e.watch = e.pebble.watch = t2; } });
  var bytes = b64.decode(fixture.raw6.b64), PH = [0, 1, 2].map(function (n) {
    var b = bytes.slice(); b[50] = (b[50] + n) & 255;
    return { slot: n, photo_id: 0x3500 + n, fmt: 1, len: 34200, crc: crc.crc32(b), data: b64.encode(b), name: 'T' + n };
  });
  function has(w) { return w.validSlots().map(function (k) { return k + ':' + (w.slots[k].crc >>> 0); }).join(' '); }
  firstSync(en, 'ab5', function () {
    pageSave(en, { v: 1, order: [0, 1, 2], deleted: [], photos: PH }, function () {
      eq(t2.validSlots().join(), '0,1,2', 'ab5: tre foto sul Time 2');
      plug(en, r2, WATCH_GABBRO, function () {
        var p = openPage(en), l0 = logs.length;
        eq(show(p.tiles), '0 T0 (altro) | 1 T1 (altro) | 2 T2 (altro)', 'ab5: la pagina con il Round 2');
        eq(r2.received.join(), '1', 'ab5: al Round 2 nessun messaggio oltre al JS_READY');
        /* con il Round 2 si toglie T1 e nello stesso Salva si mette una foto tonda nel suo slot */
        pageSave(en, { v: 1, settings: copy(p.state.settings), order: [1, 0, 2], deleted: [1], photos: [roundPhoto(1, 0x3510)] }, function () {
          eq(has(r2), '1:' + crcR, 'ab5: il Round 2 ha la sua');
          eq(JSON.stringify(due()), '{"1":{"del":[[1,' + PH[1].crc + ']],"ord":true}}', 'ab5: al Time 2 resta da dire una cosa');
          plug(en, t2, WATCH_EMERY, function () {
            eq(has(t2), '0:' + PH[0].crc + ' 2:' + PH[2].crc, 'ab5: il Time 2 perde T1 e solo quella');
            eq(t2.received.filter(function (m) { return m === 12; }).length, 1, 'ab5: una eliminazione sola');
            eq(due(), undefined, 'ab5: detto tutto');
            p = openPage(en);
            eq(show(p.tiles), '0 T0 | 1 tonda (altro) | 2 T2', 'ab5: la pagina con il Time 2');
            /* e al contrario: con il Time 2 si toglie quella del Round 2 */
            pageSave(en, { v: 1, settings: copy(p.state.settings), order: [0, 2], deleted: [1], photos: [] }, function (out) {
              eq(out.map(function (d) { return d[keys.MSG]; }).join(), '1', 'ab5: al Time 2 non si dice niente');
              plug(en, r2, WATCH_GABBRO, function () {
                eq(has(r2) + '|' + has(t2), '|0:' + PH[0].crc + ' 2:' + PH[2].crc, 'ab5: tolta dal Round 2');
                check(logs.slice(l0).every(function (x) { return /^[\x20-\x7E]*$/.test(x); }), 'ab5: log solo ASCII');
                next();
              });
            });
          });
        });
      });
    });
  });
}]);

cases.push(['ab6 S23/D271: spia sulla lunghezza dell\'URL, album vuoto e orologio gia\' visto, moduli veri', function (next) {
  var W = [['emery', 1, 4096, WATCH_EMERY], ['flint', 2, 3072, WATCH_FLINT], ['gabbro', 3, 4096, WATCH_GABBRO]], misure = [];
  i18nTarget = require.resolve('../src/pkjs/i18n'); masksReal = true;
  delete require.cache[MASKS_FAKE];
  (function one(i) {
    var t = W[i], en;
    if (!t) {
      delete require.cache[i18nTarget]; delete require.cache[require.resolve('../src/pkjs/digit_masks')];
      i18nTarget = I18N_OK; masksReal = false; setMasks(masksFixture());
      origLog('  ab6: URL ad album vuoto, ' + misure.join(', ') + ' car.');
      return next();
    }
    en = roundEnv({ watchInfo: t[3], setup: function (e) { e.watch.format = t[1]; e.watch.maxChunk = t[2]; } });
    firstSync(en, 'ab6 ' + t[0], function () {
      var url = pageUrl(en), st = core.decodeState(url.slice(url.indexOf('#')));
      check(!!st.watch && !!st.masks && !!st.i18n && st.i18n.it.length > 100, 'ab6 ' + t[0] + ': stato intero (snapshot, maschere e dizionari veri)');
      check(url.length <= URL_MAX[t[0]], 'ab6 ' + t[0] + ': URL di ' + url.length + ' caratteri, limite ' + URL_MAX[t[0]]);
      check(url.length > 150000, 'ab6 ' + t[0] + ': la misura e\' quella vera (' + url.length + ')');
      misure.push(t[0] + ' ' + url.length);
      en.pebble.fire('webviewclosed', { response: '' });
      one(i + 1);
    });
  })(0);
}]);

(function run(i) {
  if (i >= cases.length) {
    sweepTimers();
    origLog('test_index_retry: ' + pass + ' ok, ' + fail + ' falliti');
    if (fail) { origLog(logs.slice(-60).join('\n')); }
    process.exit(fail ? 1 : 0);
  }
  cases[i][1](function () { run(i + 1); });
})(0);
