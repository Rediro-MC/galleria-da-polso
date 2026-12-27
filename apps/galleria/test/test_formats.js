#!/usr/bin/env node
/* test_formats.js — S21/D231: l'elenco unico dei formati foto (src/pkjs/formats.js), i suoi gemelli e tutto cio' che
 * l'album promette a chi ha gia' dei dati salvati. Specifica: docs/design/galleria-s21-round2.md §3, §5 e §7.
 *
 *   1  formats.js: id, estensioni, lunghezze, lettere, get()
 *   2  gemelli: src/c/photo_codec.h e .c, src/c/round_geom.h (LETTI dal sorgente C), orologio finto, fixture_photo.js,
 *      pagina. Cambiare un numero da una parte sola deve dare rosso qui
 *   3  devserver.js vero con un XMLHttpRequest finto: URL per formato, formato ignoto = nessuna richiesta
 *   4  ritorno a una versione vecchia (1.3.0 e 1.2.0, copie congelate in fixture_album_130.js e fixture_album_120.js) e poi
 *      di nuovo avanti: che cosa resta, che cosa si perde, impostazioni intatte, nessuna eccezione; lo stesso con due orologi
 *      e cose in sospeso nel campo `due` (S23)
 *   5  DIFFERENZIALE, «a un orologio per volta» (S23/D243, specifica galleria-s23-round2-pagina.md §6.4): operazioni a caso
 *      (seme fisso) di un telefono con il SOLO formato 1, poi con il SOLO formato 2, sull'album di oggi e su quello della
 *      1.3.0. Dopo ognuna: risultato, log, stato, contenuto dello storage e sequenza completa delle chiamate (getItem,
 *      setItem, removeItem, anche su chiavi assenti) devono essere identici, tolto il campo `due` dal JSON dell'album. Con due
 *      orologi di formato diverso il comportamento e' cambiato DI PROPOSITO (D243) e lo provano §7 e test_album.js §15.
 *      Scarti ammessi: NESSUNO. Se un giorno ne serve uno, si scrive qui con il motivo; la fixture non si ritocca
 *   6  INVARIANTI: operazioni a caso con i TRE formati e scritture che falliscono: niente payload orfani, niente metadati
 *      senza payload, rollback esatto al byte, RAM = disco, un payload partito ha sempre il CRC promesso, `due` e la sua vista
 *      sempre d'accordo
 *   7  VITE A CASO di un telefono con TRE orologi (S23/D243), PKJS ricreato a ogni cambio di orologio: dopo ogni sync finita
 *      l'orologio ha ESATTAMENTE le foto messe per lui e non tolte, piu' quelle di altri telefoni, nell'ordine dell'album; e
 *      dopo ogni HELLO `deleted` e `orderDirty` su disco parlano di quell'orologio (li leggerebbe una versione vecchia)
 *
 * Il resto del formato 3: test_album.js §14 e §15 (due orologi), test_sync_engine.js 16*, test_index_retry.js aa*, test_devstorage.js passi
 * 6-7, smoke_s5b.js passo 13.
 *
 * Esecuzione: cd test && NODE_PATH=shim node test_formats.js. Mutation testing: GAL_PKJS=<copia di src/pkjs> sostituisce
 * l'intera cartella sotto test, GAL_SRC_C=<copia di src/c> i sorgenti C letti in §2. */
var fs = require('fs'), path = require('path'), crypto = require('crypto'), Module = require('module');

var PKJS = path.resolve(process.env.GAL_PKJS || path.join(__dirname, '../src/pkjs'));
var SRC_C = path.resolve(process.env.GAL_SRC_C || path.join(__dirname, '../src/c'));
var formats = require(path.join(PKJS, 'formats'));
var Album = require(path.join(PKJS, 'album'));
var b64 = require(path.join(PKJS, 'b64'));
var crc = require(path.join(PKJS, 'crc'));
var FakeWatch = require('fakewatch');
var keys = require('message_keys');
var fixture = require('./fixture_photo');

var g_ok = 0, g_fail = 0;
function show(v) { var s = (v === undefined) ? 'undefined' : JSON.stringify(v); return s.length > 220 ? s.slice(0, 217) + '...' : s; }
function check(c, what) { if (c) { g_ok++; } else { g_fail++; console.log('FAIL ' + what); } }
function eq(got, exp, what) { if (JSON.stringify(got) === JSON.stringify(exp)) { g_ok++; } else { g_fail++; console.log('FAIL ' + what + ': ottenuto ' + show(got) + ', atteso ' + show(exp)); } }
function sec(name) { console.log('-- ' + name); }

/* ============================================================ 1. l'elenco */

sec('1. formats.js');

/* Scritti a mano: sono permanenti (stanno negli album salvati e sull'orologio). Mai ricavarli da formats.js. */
var WANT = [{ id: 1, ext: 'raw6', len: 34200, tag: '6' }, { id: 2, ext: 'raw1', len: 3024, tag: '1' }, { id: 3, ext: 'raw6r', len: 40680, tag: 'R' }];
var LEN = { 1: 34200, 2: 3024, 3: 40680 };

eq(formats.LIST.map(function (f) { return { id: f.id, ext: f.ext, len: f.len, tag: f.tag }; }), WANT, 'LIST: id, estensione, lunghezza, lettera, in ordine di id');
WANT.forEach(function (w, i) { check(formats.get(w.id) === formats.LIST[i], 'get(' + w.id + ') e\' la voce dell\'elenco'); });
[0, 4, 99, -1, 1.5, NaN, '1', '3', null, undefined, true, [3], {}].forEach(function (x) {
  eq(formats.get(x), null, 'get(' + (x === undefined ? 'undefined' : JSON.stringify(x)) + ') = null');
});
['id', 'ext', 'tag'].forEach(function (k) {                       /* un formato aggiunto con una voce copiata male */
  var seen = {}, dup = false;
  formats.LIST.forEach(function (f) { if (seen[f[k]]) { dup = true; } seen[f[k]] = true; });
  check(!dup, 'nessun doppione in ' + k);
});
eq([Album.FMT_RAW6, Album.FMT_RAW1, Album.FMT_RAW6R], [1, 2, 3], 'Album.FMT_*');
eq(Album.FMT_LEN, LEN, 'Album.FMT_LEN');

/* ============================================================ 2. i gemelli */

sec('2. gemelli: sorgente C, orologio finto, fixture, pagina');

function csrc(name) { return fs.readFileSync(path.join(SRC_C, name), 'utf8').replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/\/\/[^\n]*/g, ' '); }
(function () {
  var codecH = csrc('photo_codec.h'), codecC = csrc('photo_codec.c'), geom = csrc('round_geom.h'), m, re, ids = {}, lens = {}, n = 0, name;
  function define(sym) {
    var d = new RegExp('^[ \\t]*#define[ \\t]+' + sym + '[ \\t]+(\\d+)[uU]?[ \\t]*$', 'm'), r = d.exec(codecH) || d.exec(geom);
    return r ? +r[1] : null;
  }
  /* id: l'enum PHOTO_FMT_*, che va in persist */
  m = /enum\s*\{([^}]*\bPHOTO_FMT_NONE\b[^}]*)\}/.exec(codecH);
  check(!!m, 'enum PHOTO_FMT_* trovato in photo_codec.h');
  re = /(PHOTO_FMT_\w+)\s*=\s*(\d+)/g;
  while (m && (name = re.exec(m[1]))) { ids[name[1]] = +name[2]; n++; }
  eq(ids, { PHOTO_FMT_NONE: 0, PHOTO_FMT_RAW6_200x228: 1, PHOTO_FMT_RAW1_144x168: 2, PHOTO_FMT_RAW6_ROUND_260: 3 }, 'photo_codec.h: gli id');
  eq(n - 1, formats.LIST.length, 'tanti formati in C quanti in formats.js');
  /* lunghezze: le costanti, e quale formato usa quale costante */
  eq([define('RAW6_BYTES'), define('RAW1_BYTES'), define('ROUND_BYTES')], [34200, 3024, 40680], 'RAW6_BYTES, RAW1_BYTES (photo_codec.h) e ROUND_BYTES (round_geom.h)');
  m = /uint32_t\s+photo_format_length\(uint8_t format\)\s*\{([\s\S]*?)\n\}/.exec(codecC);
  check(!!m, 'photo_format_length() trovata in photo_codec.c');
  re = /case\s+(PHOTO_FMT_\w+)\s*:\s*return\s+(\w+)\s*;/g;
  while (m && (name = re.exec(m[1]))) { lens[ids[name[1]]] = define(name[2]); }
  eq(lens, LEN, 'photo_format_length(): byte per id');
  formats.LIST.forEach(function (f) { eq(f.len, lens[f.id], 'formats.js = C per il formato ' + f.id + ' (' + f.ext + ')'); });
  /* i conti da cui vengono quelle costanti */
  eq([define('RAW6_W') * define('RAW6_H') * 3 / 4, define('RAW1_W') * define('RAW1_H') / 8, define('ROUND_SIDE')], [34200, 3024, 260], 'dimensioni degli schermi');
})();
(function () {
  /* raw6r dalla formula del cerchio (specifica §2), non dalla tabella: 260 righe, 54.240 pixel memorizzati */
  var y, q, x0, bytes = 0;
  for (y = 0; y < 260; y++) {
    q = Math.min(y, 259 - y);
    x0 = (130 - Math.ceil(Math.sqrt(16900 - (129 - q) * (129 - q)))) & ~3;
    bytes += (260 - 2 * x0) / 4 * 3;
  }
  eq(bytes, formats.get(3).len, 'raw6r: byte dalla geometria del cerchio');
  eq([Math.ceil(bytes / 256), bytes % 256 || 256, Math.ceil(bytes / 4096), bytes % 4096, bytes * 4 / 3], [159, 232, 10, 3816, 54240],
     'raw6r: 159 chunk persist (ultimo 232 B), 10 messaggi (ultimo 3.816 B), 54.240 caratteri base64url');
})();
(function () {
  /* orologio finto: accetta solo il suo formato con la sua lunghezza (la sua FMT_LEN non e' esportata: si prova da fuori) */
  function begin(w, fmt, len) {
    var d = {}, r;
    d[keys.MSG] = 5; d[keys.SLOT] = 0; d[keys.PHOTO_ID] = 7; d[keys.FORMAT] = fmt; d[keys.LENGTH] = len; d[keys.CRC] = 1; d[keys.OFFSET] = 0;
    r = w.handle(d)[0];
    return r ? r[keys.CODE] : -1;
  }
  WANT.forEach(function (own) {
    var w = new FakeWatch({ format: own.id, nameKeys: false }), d = {};
    d[keys.MSG] = 3; d[keys.COUNT] = 1; w.handle(d);
    WANT.forEach(function (f) {
      eq(begin(w, f.id, f.len), f.id === own.id ? 0 : 3, 'orologio finto ' + own.id + ', foto ' + f.id + ': ' + (f.id === own.id ? 'OK' : 'BAD_FORMAT'));
      if (f.id !== own.id) { eq(begin(w, own.id, f.len), 3, 'orologio finto ' + own.id + ', lunghezza di ' + f.id + ': BAD_FORMAT'); }
    });
  });
  /* fixture_photo.js (byte di tools/photo_prep.py): una voce per formato, lunghezza e CRC suoi */
  formats.LIST.forEach(function (f) {
    var x = fixture[f.ext] || {}, bytes = b64.decode(x.b64 || '');
    eq([x.len, bytes.length, crc.crc32(bytes)], [f.len, f.len, x.crc >>> 0], 'fixture_photo.js: ' + f.ext);
  });
  /* la pagina: tutti i formati (S23), con la stessa lunghezza */
  var core = require(path.join(PKJS, 'config/page_core')), known = Object.keys(core.FMT_LEN);
  eq(known, formats.LIST.map(function (f) { return String(f.id); }), 'page_core.js: conosce gli stessi formati');
  known.forEach(function (id) { eq(core.FMT_LEN[id], (formats.get(+id) || {}).len, 'page_core.js FMT_LEN[' + id + '] = formats.js'); });
})();

/* ============================================================ 3. devserver.js */

sec('3. devserver.js: URL per formato');

(function () {
  var dev = require(path.join(PKJS, 'devserver')), sent = [], reply = { status: 200, text: 'AA\nBB  CC\r\n' };
  var realXHR = global.XMLHttpRequest;
  global.XMLHttpRequest = function () {
    this.open = function (method, url, async) { sent.push(method + ' ' + url.replace(dev.base, '') + (async ? '' : ' SINCRONA')); };
    this.send = function () { this.readyState = 4; this.status = reply.status; this.statusText = 'x'; this.responseText = reply.text; this.onreadystatechange(); };
  };
  function ask(slot, fmt) { var out = []; dev.fetchPhotoB64(slot, fmt, function (err, text) { out.push([err || null, text === undefined ? null : text]); }); return out; }
  eq([ask(0, 1), ask(11, 2), ask(5, 3)], [[[null, 'AABBCC']], [[null, 'AABBCC']], [[null, 'AABBCC']]], 'risposta ripulita dagli spazi, una callback per foto');
  eq(sent, ['GET /photo/0.raw6?b64=1', 'GET /photo/11.raw1?b64=1', 'GET /photo/5.raw6r?b64=1'], 'un URL per formato');
  sent = [];
  [99, 0, 4, '3', null, undefined].forEach(function (f) {
    eq(ask(5, f), [['formato ' + f + ' sconosciuto', null]], 'formato ' + f + ': errore, una sola callback');
  });
  eq(sent, [], 'formato ignoto: nessuna richiesta (mai il file di un altro formato)');
  reply = { status: 404, text: 'no' };
  eq(ask(5, 3), [['HTTP 404 x', null]], 'raw6r non servito (dev server senza --formats): errore HTTP');
  /* la stessa strada dall'album: loader del formato 3, payload salvato e riletto; il 404 non toglie la foto */
  sent = [];
  var mem = {}, st = { getItem: function (k) { return mem[k] === undefined ? null : mem[k]; }, setItem: function (k, v) { mem[k] = v; }, removeItem: function (k) { delete mem[k]; } };
  var a = new Album(st), R = fixture.raw6r, slots = [], k, got = [];
  for (k = 0; k < 12; k++) { slots.push({ state: 0, crc: 0 }); }
  function load() { a.plan({ format: 3, maxChunk: 4096, slots: slots }).photos.forEach(function (p) { p.load(function (err, b) { got.push(err || crc.crc32(b)); }); }); }
  function stored() { var p = a.data.photos[5]; return (p && p.fmts[3]) ? p.fmts[3].stored : 'ERR'; }
  a.setLoader(dev.fetchPhotoB64);
  a.applyPayload({ v: 1, photos: [{ slot: 5, photo_id: 9, fmt: 3, len: R.len, crc: R.crc, url: '/photo/5.raw6r' }] }, { full: true, allowUrl: true });
  load();
  eq([got, a.count(), stored()], [['loader: HTTP 404 x'], 1, false], 'album + dev server: 404, la foto resta da scaricare');
  reply = { status: 200, text: R.b64 };
  load();
  eq([got[1], stored(), mem['galleria.v1.p5.3'] === R.b64], [R.crc >>> 0, true, true], 'album + dev server: scaricata, giusta e salvata in p5.3');
  load();
  eq([got[2], sent], [R.crc >>> 0, ['GET /photo/5.raw6r?b64=1', 'GET /photo/5.raw6r?b64=1']], 'la terza volta dallo storage, senza richieste');
  global.XMLHttpRequest = realXHR;
})();

/* ============================================================ attrezzi per §4-§6 */

/* Caso ripetibile (xorshift a seme fisso). */
function lcg(seed) {
  var s = (seed >>> 0) || 1;
  return function () { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

/* Sei payload per formato, byte a caso. */
var POOL = { 1: [], 2: [], 3: [] };
(function () {
  var r = lcg(77), f, i, k, b;
  for (f = 1; f <= 3; f++) {
    for (i = 0; i < 6; i++) {
      b = [];
      for (k = 0; k < LEN[f]; k++) { b.push(Math.floor(r() * 256)); }
      POOL[f].push({ fmt: f, data: b64.encode(b), crc: crc.crc32(b) });
    }
  }
})();
function ent(slot, id, q, over) {
  var e = { slot: slot, photo_id: id, fmt: q.fmt, len: LEN[q.fmt], crc: q.crc, data: q.data }, k;
  for (k in (over || {})) { e[k] = over[k]; }
  return e;
}

/* localStorage finto che registra ogni chiamata (chiave, valore, esito), anche quelle che lanciano e le rimozioni a vuoto.
 * fault: {op, nth?, count?, re?} = quali chiamate lanciano. */
function Store() { this.mem = {}; this.begin(null); }
Store.prototype.begin = function (fault) { this.calls = []; this.fault = fault; this.n = { get: 0, set: 0, del: 0 }; };
Store.prototype._boom = function (op, key) {
  var f = this.fault, i = this.n[op]++;
  return !!f && f.op === op && (f.nth === undefined || (i >= f.nth && i < f.nth + f.count)) && (!f.re || f.re.test(key));
};
Store.prototype.has = function (k) { return Object.prototype.hasOwnProperty.call(this.mem, k); };
Store.prototype.getItem = function (k) {
  var bad = this._boom('get', k), v = this.has(k) ? this.mem[k] : null;
  this.calls.push(['get', k, bad ? 'LANCIA' : v]);
  if (bad) { throw new Error('getItem finto'); }
  return v;
};
Store.prototype.setItem = function (k, v) {
  var bad = this._boom('set', k);
  this.calls.push(['set', k, v, bad]);
  if (bad) { throw new Error('QuotaExceeded finto'); }
  this.mem[k] = String(v);
};
Store.prototype.removeItem = function (k) {
  var bad = this._boom('del', k);
  this.calls.push(['del', k, this.has(k), bad]);
  if (bad) { throw new Error('removeItem finto'); }
  delete this.mem[k];
};
function copyMem(m) { var o = {}, k; for (k in m) { o[k] = m[k]; } return o; }
function sameMem(a, b, ordered) {
  var ka = Object.keys(a), kb = Object.keys(b), i;
  if (!ordered) { ka.sort(); kb.sort(); }
  if (ka.join('|') !== kb.join('|')) { return false; }
  for (i = 0; i < ka.length; i++) { if (a[ka[i]] !== b[ka[i]]) { return false; } }
  return true;
}
function sameCalls(a, b) {
  var i, j;
  if (a.length !== b.length) { return false; }
  for (i = 0; i < a.length; i++) { for (j = 0; j < 4; j++) { if (a[i][j] !== b[i][j]) { return false; } } }
  return true;
}
function showCalls(calls) {
  return calls.map(function (c) { return c[0] + ' ' + c[1].replace('galleria.v1.', '') + (c[0] === 'set' ? '(' + c[2].length + ')' : '') + (c[3] === true || c[2] === 'LANCIA' ? ' LANCIA' : ''); }).join(', ');
}
var P = 'galleria.v1.p';

/* Copia congelata di un album.js pubblicato: si toglie l'intestazione di due righe, si controlla che il resto sia proprio
 * il file di git (id del blob) e lo si esegue come se stesse in src/pkjs, cosi' './b64' e './crc' sono quelli di oggi. */
function frozenAlbum(file, blob) {
  var body = fs.readFileSync(path.join(__dirname, file), 'utf8').split('\n').slice(2).join('\n'), m;
  var id = crypto.createHash('sha1').update('blob ' + Buffer.byteLength(body, 'utf8') + '\u0000' + body, 'utf8').digest('hex');
  eq(id, blob, file + ': e\' il file di git, non ritoccato');
  m = new Module(path.join(PKJS, file), null);
  m.filename = path.join(PKJS, file);
  m._compile(body, m.filename);
  return m.exports;
}
var Album130 = frozenAlbum('fixture_album_130.js', 'a5caa4d7dbceff3d0be3772136d68dd48366ea2d');
var Album120 = frozenAlbum('fixture_album_120.js', '19300966efd77e22361e6587dd6a5b7516d87571');

/* ============================================================ 4. ritorno a una versione vecchia */

sec('4. ritorno alla 1.3.0 e alla 1.2.0, e di nuovo avanti');

var A6 = POOL[1][0], B6 = POOL[1][1], A1 = POOL[2][0], AR = POOL[3][0], BR = POOL[3][1], CR = POOL[3][2], DR = POOL[3][3];
function hello(fmt, valid) {
  var s = [], k;
  for (k = 0; k < 12; k++) { s.push({ state: 0, crc: 0 }); }
  (valid || []).forEach(function (v) { s[v[0]] = { state: 1, crc: v[1] }; });
  return { format: fmt, maxChunk: 4096, slots: s, settingsCrc: 0x7EE7, openMs: 12, looks: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] };
}
function crcs(plan) { return plan.photos.map(function (p) { var got = null; p.load(function (err, b) { got = err || crc.crc32(b); }); return [p.slot, p.format, got]; }); }
function fmtsOf(p) { return p ? Object.keys(p.fmts).join('') : null; }
function payloads(mem) { return Object.keys(mem).filter(function (k) { return k.indexOf(P) === 0; }).map(function (k) { return k.slice(P.length); }).sort(); }

/* L'album di prova: 0 {raw6, raw6r}, 1 {solo raw6r}, 2 {raw6, raw1}, 3 {tutti e tre}; ordine, impostazioni e aspetti propri. */
function newerAlbum(st) {
  var a = new Album(st), r = a.applyPayload({ v: 1, order: [3, 1, 0, 2], settings: { font: 2, lang: 2, interval_min: 360, layout: 2 },
    photos: [ent(0, 10, A6, { name: 'zero' }), ent(0, 10, AR), ent(1, 11, BR, { name: 'uno' }), ent(2, 12, B6), ent(2, 12, A1), ent(3, 13, A6), ent(3, 13, A1), ent(3, 13, CR)],
    looks: [{ slot: 0, photo_id: 10, look: [1, 4, 2, -1] }, { slot: 1, photo_id: 11, look: [0, -1, -1, 3] }] }, {});
  eq([r.ok, r.errors, a.summary().split(' ordine')[0]], [true, [], '4 foto [0:6R 1:R 2:61 3:61R]'], 'album di partenza');
  a.plan(hello(3, [[1, BR.crc]]));                                /* snapshot di un Round 2 in galleria.v1.watch */
  return a;
}

[['1.3.0', Album130], ['1.2.0', Album120]].forEach(function (v) {
  var Old = v[1], w = v[0] + ': ', st = new Store(), a = newerAlbum(st), before = copyMem(st.mem), full = JSON.stringify(a.data.photos), settings = JSON.stringify(a.data.settings);
  var logs = [], o, n, r, all = ['0.1', '0.3', '1.3', '2.1', '2.2', '3.1', '3.2', '3.3'];
  function log(s) { logs.push(s); }
  eq(payloads(st.mem), all, w + 'payload di partenza');

  /* a) la vecchia legge: niente eccezioni, niente scritture; perde di vista la foto solo raw6r e il raw6r delle altre */
  st.begin(null);
  o = new Old(st, log);
  eq([o.count(), fmtsOf(o.data.photos[0]), fmtsOf(o.data.photos[1]), fmtsOf(o.data.photos[2]), fmtsOf(o.data.photos[3])], [3, '1', null, '12', '12'], w + 'foto viste');
  eq([o.data.photos[0].id, o.data.photos[0].name, o.data.photos[3].id], [10, 'zero', 13], w + 'id e nomi');
  eq([JSON.stringify(o.data.settings), o.data.settingsSet], [settings, true], w + 'impostazioni intatte');
  eq([o.data.order, o.data.watch && o.data.watch.format], [[3, 0, 2], 3], w + 'ordine senza la foto persa; lo snapshot di un Round 2 si legge');
  eq([o.state().photos.length, /^3 foto \[0:6 2:61 3:61\]/.test(o.summary()), logs], [12, true, []], w + 'state() e summary(): nessuna eccezione, nessun log');
  if (o.pagePhotos) { eq(o.pagePhotos().filter(Boolean).length, 3, w + 'pagePhotos()'); }
  check(sameMem(st.mem, before, true) && st.calls.every(function (c) { return c[0] === 'get'; }), w + 'la sola lettura non scrive niente');

  /* b) tornando subito alla versione nuova c'e' ancora tutto */
  n = new Album(st, log);
  eq([JSON.stringify(n.data.photos), n.data.order, JSON.stringify(n.data.settings)], [full, [3, 1, 0, 2], settings], w + 'avanti subito: album identico');

  /* c) la vecchia sincronizza un Time 2: manda le sue tre foto e riscrive l'album */
  r = o.plan(hello(1));
  eq(crcs(r), [[0, 1, A6.crc], [2, 1, B6.crc], [3, 1, A6.crc]], w + 'sync di un Time 2: tre foto giuste');
  eq(r.order, [3, 0, 2, 255, 255, 255, 255, 255, 255, 255, 255, 255], w + 'ordine mandato');
  o.onDone({ photosOk: 3, photosFailed: 0, settings: 'OK', order: 'OK', deletes: [], photoCodes: [] });
  eq(payloads(st.mem), all, w + 'i payload raw6r restano nello storage, orfani');
  eq([st.mem[P + '0.3'] === AR.data, st.mem[P + '1.3'] === BR.data, st.mem[P + '3.3'] === CR.data], [true, true, true], w + 'e intatti');

  /* d) di nuovo avanti: tre foto, impostazioni intatte, la foto solo raw6r e' da rimettere; gli orfani non si leggono mai */
  logs = []; st.begin(null);
  n = new Album(st, log);
  eq(n.summary().split(' ordine')[0], '3 foto [0:6 2:61 3:61]', w + 'dopo una scrittura della vecchia: foto rimaste');
  eq([JSON.stringify(n.data.settings), n.data.settingsSet, n.data.order], [settings, true, [3, 0, 2]], w + 'impostazioni e ordine');
  eq((n.data.photos[0] || {}).look || null, v[0] === '1.3.0' ? [1, 4, 2, -1] : null, w + 'aspetto della foto 0 (la 1.2.0 non li conosce)');
  r = n.plan(hello(3));
  eq([r.photos.length, logs.filter(function (l) { return /altro orologio/.test(l); })], [0, ['[album] slot 0,2,3: foto per un altro orologio (non formato 3)']], w + 'un Round 2 non riceve foto');
  eq(crcs(n.plan(hello(1))).length, 3, w + 'un Time 2 le riceve ancora');
  check(!st.calls.some(function (c) { return /\.p\d+\.3$/.test(c[1]); }), w + 'nessuna chiamata sulle chiavi p*.3 orfane');

  /* e) si rimette il raw6r: la foto torna intera, l'orfano e' sovrascritto. Con un raw6 l'orfano resta: e' il prezzo della
   * regola (a) di D231 (la 1.3.0 toglieva solo raw6 e raw1), non viene mai letto ne' mandato */
  r = n.applyPayload({ v: 1, photos: [ent(0, 10, AR)] }, {});
  eq([r.ok, r.updated, fmtsOf(n.data.photos[0]), crcs(n.plan(hello(3)))], [true, [0], '13', [[0, 3, AR.crc]]], w + 'raw6r rimesso sulla stessa foto');
  st.begin(null);
  n.applyPayload({ v: 1, photos: [ent(1, 21, B6)] }, {});
  eq([fmtsOf(n.data.photos[1]), st.mem[P + '1.3'] === BR.data], ['1', true], w + 'slot riusato con un raw6: orfano ancora li\'');
  check(!st.calls.some(function (c) { return c[1] === P + '1.3'; }), w + 'e nessuna chiamata sulla sua chiave');
  n.applyPayload({ v: 1, photos: [ent(1, 22, DR)] }, {});
  eq([fmtsOf(n.data.photos[1]), st.mem[P + '1.3'] === DR.data, st.has(P + '1.1')], ['3', true, false], w + 'slot riusato con un raw6r: orfano sostituito');
  n.applyPayload({ v: 1, deleted: [1, 3] }, {});
  eq([st.has(P + '1.3'), st.has(P + '3.1'), st.has(P + '3.3')], [false, false, true], w + 'eliminate: tolto il raw6r elencato, non l\'orfano');
});

[['1.3.0', Album130], ['1.2.0', Album120]].forEach(function (v) {
  /* Album di chi ha solo un Round 2: per la vecchia e' vuoto, ma impostazioni ed eliminazioni restano, e la prima foto messa
   * con la vecchia non tocca i raw6r. Un salvataggio della vecchia che fallisce non cambia un byte. */
  var st = new Store(), a = new Album(st), o, before, r, w = v[0] + ', solo raw6r: ';
  a.applyPayload({ v: 1, photos: [ent(0, 1, AR), ent(1, 2, BR), ent(4, 5, CR)], settings: { font: 5 } }, {});
  a.applyPayload({ v: 1, deleted: [4] }, {});
  o = new v[1](st);
  eq([o.count(), o.data.order, o.data.settings.font, o.data.settingsSet, o.data.deleted], [0, [], 5, true, [4]], w + 'album vuoto, impostazioni ed eliminazioni intatte');
  before = copyMem(st.mem);
  st.begin({ op: 'set', re: /\.album$/ });
  r = o.applyPayload({ v: 1, photos: [ent(0, 9, A6)] }, {});
  st.begin(null);
  check(!r.ok && sameMem(st.mem, before), w + 'JSON non scritto: storage identico');
  eq(new Album(st).summary().split(' ordine')[0], '2 foto [0:R 1:R]', w + 'e la versione nuova ha ancora le sue foto');
  r = o.applyPayload({ v: 1, photos: [ent(0, 9, A6)] }, {});
  a = new Album(st);
  eq([r.ok, a.summary().split(' ordine')[0], st.mem[P + '0.3'] === AR.data, st.mem[P + '1.3'] === BR.data], [true, '1 foto [0:6]', true, true], w + 'foto messa con la vecchia');
  eq(a.plan(hello(3, [[0, AR.crc], [1, BR.crc]])).photos.length, 0, w + 'il Round 2 tiene le foto che ha');
  /* S23: anche la 0, che l'album copre con una foto raw6 messa per un altro orologio */
  eq([a.data.watch.foreign, a.plan(hello(3, [[0, AR.crc], [1, BR.crc]])).deletes], [[0, 1], []], w + 'le foto del Round 2 sono ora estranee per il telefono: non vengono eliminate');
});

/* ============================================================ un telefono, piu' orologi (S23): attrezzi per §4 e §7 */

var core = require(path.join(PKJS, 'config/page_core')), parseHello = require(path.join(PKJS, 'sync')).parseHello;
var NOME = { 1: 'T2', 2: 'Duo', 3: 'R2' }, PIATT = { 1: 'emery', 2: 'flint', 3: 'gabbro' };
var CODICE = ['OK', 'CRC_ERR', 'NO_SPACE', 'BAD_FORMAT', 'BUSY', 'SEQ_ERR', 'NOT_SUPPORTED', 'STORAGE_ERR'];
var FOTO = {}, DI_CRC = {};
/* Foto numero n nel formato f: byte propri, fatti una volta sola. */
function foto(f, n) {
  var k = f + '.' + n, r, b, i, x;
  if (!FOTO[k]) {
    r = lcg(f * 1000 + n + 1); b = [];
    for (i = 0; i < LEN[f]; i++) { b.push(i < 64 ? Math.floor(r() * 256) : (i * 7 + n) & 255); }
    x = crc.crc32(b);
    FOTO[k] = { fmt: f, len: LEN[f], data: b64.encode(b), crc: x, id: (x & 0x7FFFFFFF) || 1, name: NOME[f] + '-' + n };
    DI_CRC[x] = FOTO[k].name;
  }
  return FOTO[k];
}
function nomeDi(c) { return DI_CRC[c] || '?' + c; }

/* L'album di `Cls` su uno storage, e tre orologi FINTI (fakewatch.js: gli stessi controlli del protocollo dell'orologio). */
function Telefono(Cls) {
  this.st = new Store(); this.logs = [];
  this.w = { 1: new FakeWatch({ format: 1, nameKeys: false }), 2: new FakeWatch({ format: 2, nameKeys: false }), 3: new FakeWatch({ format: 3, nameKeys: false }) };
  this.riavvia(Cls);
}
/* PKJS ricreato, volendo con un altro album.js (aggiornamento, o ritorno a una versione vecchia). */
Telefono.prototype.riavvia = function (Cls) {
  var self = this;
  if (Cls) { this.Cls = Cls; }
  this.nuovo = this.Cls === Album;
  this.a = new this.Cls(this.st, function (l) { self.logs.push(l); });
};
Telefono.prototype.altrui = function (f, slot, n) { var p = foto(f, n); this.w[f]._commit(slot, f, p.len, p.crc, p.id, 0); return p; };
/* HELLO, piano e messaggi nell'ordine di sync.js (13, 10, 11, 12…, 3, 5-6-7, 9), poi gli esiti. `taglio` = dopo quanti messaggi
 * il telefono si scollega; `muore` = allora il PKJS riparte senza esiti. Rende i MSG mandati, senza i blocchi (6). */
Telefono.prototype.sync = function (f, taglio, muore) {
  var self = this, a = this.a, w = this.w[f], hello = parseHello(w._hello()), pl, sent = [], giu = false, sum, i;
  function msg(m, campi) {
    var d = {}, k, r;
    if (taglio !== undefined && sent.length >= taglio) { giu = true; return 'send failed'; }
    d[keys.MSG] = m;
    for (k in (campi || {})) { d[keys[k]] = campi[k]; }
    sent.push(m); r = w.handle(d)[0];
    return CODICE[r ? r[keys.CODE] || 0 : 0];
  }
  function manda(p, n) {
    p.load(function (err, b) {
      var c, o, step = Math.min(w.maxChunk, 4096), begin = { SLOT: p.slot, PHOTO_ID: p.photoId | 0, FORMAT: p.format, LENGTH: p.length, CRC: p.crc | 0, OFFSET: 0, COUNT: n };
      if (err) { sum.photosFailed++; sum.photoCodes.push(p.slot + ':load: ' + err); return; }
      if (p.look && hello.looks) { begin.LOOKS = [p.look & 255, p.look >> 8]; }
      c = msg(5, begin);
      for (o = 0; o < b.length && c === 'OK' && !giu; o += step) { c = msg(6, { SLOT: p.slot, OFFSET: o, DATA: b.slice(o, o + step) }); }
      if (c === 'OK' && !giu) { c = msg(7, { SLOT: p.slot, PHOTO_ID: p.photoId | 0 }); }
      if (c === 'OK') { sum.photosOk++; } else { sum.photosFailed++; sum.photoCodes.push(p.slot + ':' + c); }
      a.onPhotoResult(p, c === 'OK', c);
    });
  }
  pl = this.piano = a.plan(hello);
  sum = { photosOk: 0, photosFailed: 0, settings: null, order: null, deletes: [], photoCodes: [] };
  if (pl.looks) { sum.looks = msg(13, { LOOKS: pl.looks }); }
  if (pl.settings && !giu) { sum.settings = msg(10, { SETTINGS: pl.settings }); }
  if (pl.order && !giu) { sum.order = msg(11, { ORDER: pl.order }); }
  pl.deletes.forEach(function (k) { if (!giu) { sum.deletes.push(k + ':' + msg(12, { SLOT: k })); } });
  if (pl.photos.length && !giu) {
    msg(3, { COUNT: pl.photos.length, OFFSET: 0 });
    for (i = 0; i < pl.photos.length && !giu; i++) { manda(pl.photos[i], i + 1); }
    if (!giu) { msg(9); }
  }
  if (giu) { sum.error = 'send failed'; w.idle(); }
  if (giu && muore) { self.riavvia(); } else { a.onDone(sum); }
  return sent.filter(function (m) { return m !== 6; }).join();
};
Telefono.prototype.crcDi = function (f) { return this.w[f].validSlots().map(function (k) { return this.w[f].slots[k].crc >>> 0; }, this); };
Telefono.prototype.tiene = function (f) { return this.w[f].validSlots().map(function (k) { return k + ':' + nomeDi(this.w[f].slots[k].crc >>> 0); }, this).join(' '); };
/* Che cosa gira sull'orologio: l'ordine senza gli slot vuoti, o tutti in fila se non resta niente (rotation.c). */
Telefono.prototype.gira = function (f) {
  var w = this.w[f], o = w.order.filter(function (k) { return w.slots[k].state === 1; });
  return (o.length ? o : w.validSlots()).map(function (k) { return nomeDi(w.slots[k].crc >>> 0); });
};
/* La pagina aperta con l'orologio f collegato: stato come in configState() di index.js, tessere e slot liberi di page_core.js. */
Telefono.prototype.pagina = function (f) {
  var self = this, st = this.a.state(), w = (st.watch && (!this.nuovo || st.watch.format === f)) ? JSON.parse(JSON.stringify(st.watch)) : null, s, T, P = { added: [], deleted: [] };
  if (w) { delete w.looks; }
  s = core.decodeState('#' + b64.encodeUtf8(JSON.stringify({ v: 1, platform: PIATT[f], fmt: f, cap_kb: 900, settings: st.settings, settingsSet: st.settingsSet,
    photos: this.a.pagePhotos ? this.a.pagePhotos() : st.photos, order: st.order, deleted: st.deleted, watch: w })));
  T = core.buildTiles(s);
  P.tiles = T;
  function mia(t) { return t.kind !== 'foreign' && t.hasFmt; }
  P.nomi = function () { return T.map(function (t) { return t.slot + ' ' + (t.kind === 'foreign' ? 'estranea' : t.name + (t.hasFmt ? '' : ' (altro)')); }).join(' | '); };
  P.libero = function () { return core.freeSlot(T, P.deleted.concat(s.deleted)); };
  P.del = function (slot) {
    var i = 0, t;
    while (T[i].slot !== slot) { i++; }
    t = T.splice(i, 1)[0];
    if (t.kind === 'new') { P.added = P.added.filter(function (e) { return e.slot !== slot; }); } else { P.deleted.push(slot); }
    return t;
  };
  P.add = function (q) {
    var slot = P.libero(), i = 0;
    if (slot < 0) { return -1; }
    while (i < T.length && mia(T[i])) { i++; }
    T.splice(i, 0, { slot: slot, kind: 'new', id: q.id, look: core.normLook(), look0: core.normLook(), name: q.name, hasFmt: true, pending: false });
    P.added.push({ slot: slot, photo_id: q.id, fmt: q.fmt, len: q.len, crc: q.crc, data: q.data, name: q.name });
    return slot;
  };
  P.scambia = function (i, j) { var t = T[i]; if (t && T[j] && mia(t) && mia(T[j])) { T[i] = T[j]; T[j] = t; } };
  P.salva = function () {
    var pl = JSON.parse(JSON.stringify(core.buildPayload({ settings: s.settings, tiles: T, deleted: P.deleted, added: P.added })));
    return self.a.applyPayload(pl, { highSlots: true, noWatch: !w, shown: Album.pageShownSettings(st.settings, f), fmt: f });
  };
  return P;
};

sec('4b. due orologi: ritorno alla 1.3.0 e alla 1.2.0, e di nuovo avanti (campo `due`)');

[['1.3.0', Album130], ['1.2.0', Album120]].forEach(function (v) { [2, 3].forEach(function (B) {
  var Old = v[1], w = v[0] + ', Time 2 + ' + NOME[B] + ': ', m = new Telefono(Old), p, r, d, prima, sopravvive = B === 2;
  function nomi() { return m.a.data.photos.map(function (q, k) { return q ? k + ':' + q.name : ''; }).filter(Boolean).join(' '); }
  /* un album vero della versione vecchia, con una eliminazione non ancora detta all'orologio */
  m.sync(1); p = m.pagina(1); [1, 2, 3].forEach(function (n) { p.add(foto(1, n)); }); p.salva(); m.sync(1);
  p = m.pagina(1); p.del(2); p.salva();
  eq([m.tiene(1), m.a.data.deleted], ['0:T2-1 1:T2-2 2:T2-3', [2]], w + 'partenza');
  /* si aggiorna. Si collega PRIMA l'altro orologio: l'eliminazione non e' sua */
  prima = copyMem(m.st.mem); m.altrui(B, 2, 90);
  m.riavvia(Album);
  check(sameMem(m.st.mem, prima, true), w + 'la nuova legge senza scrivere');
  m.sync(B); eq(m.tiene(B), '2:' + NOME[B] + '-90', w + 'l\'eliminazione lasciata dalla vecchia non tocca l\'altro orologio');
  m.riavvia(); m.sync(1); eq(m.tiene(1), '0:T2-1 1:T2-2', w + 'e arriva al suo, anche con il PKJS ripartito');
  /* due foto con B, che toglie la foto 1 del Time 2 */
  m.riavvia(); m.sync(B); p = m.pagina(B); p.add(foto(B, 1)); p.add(foto(B, 2)); p.del(0); p.salva(); m.sync(B);
  d = JSON.parse(m.st.mem[Album.KEY]);
  eq([d.v, d.deleted, d.orderDirty, d.due], [1, [], false, { 1: { del: [[0, foto(1, 1).crc]], ord: true } }], w + 'il JSON: versione 1, `deleted` parla solo dell\'ultimo orologio');
  /* la vecchia legge: vede tutto cio' che conosce, ignora `due`, non scrive */
  prima = copyMem(m.st.mem); m.riavvia(Old);
  eq(nomi(), '1:T2-2' + (sopravvive ? ' 3:Duo-1 4:Duo-2' : ''), w + 'la vecchia vede le foto che conosce');
  eq([m.a.data.deleted, m.a.data.orderDirty === !sopravvive, sameMem(m.st.mem, prima, true)], [[], true, true], w + 'e non elimina, non scrive');
  /* avanti subito: niente di perso */
  m.riavvia(Album);
  eq([nomi(), m.a.data.due], ['1:T2-2 3:' + NOME[B] + '-1 4:' + NOME[B] + '-2', d.due], w + 'avanti subito: tutto com\'era');
  /* la vecchia SCRIVE (un Salva con il Time 2): `due` sparisce, e con lui solo l'eliminazione in attesa */
  m.riavvia(Old); m.sync(1);
  eq([m.piano.deletes, m.tiene(1)], [[], '0:T2-1 1:T2-2'], w + 'la vecchia non toglie la foto in attesa');
  p = m.pagina(1); p.add(foto(1, 9)); r = p.salva(); m.sync(1);
  check(r.ok && m.crcDi(1).indexOf(foto(1, 9).crc) >= 0 && JSON.parse(m.st.mem[Album.KEY]).due === undefined, w + 'la vecchia scrive: il campo sparisce');
  /* di nuovo avanti: nessuna foto conosciuta dalla vecchia e' persa, ne' sul telefono ne' sugli orologi */
  m.riavvia(Album);
  check(/1:T2-2/.test(nomi()) && /T2-9/.test(nomi()) && (!sopravvive || /3:Duo-1 4:Duo-2/.test(nomi())), w + 'di nuovo avanti: foto del telefono (' + nomi() + ')');
  m.sync(1); m.riavvia(); m.sync(B); m.riavvia(); m.sync(1);
  eq(m.crcDi(1).length, 3, w + 'Time 2: tre foto, compresa quella che era da togliere');
  eq(m.crcDi(B).sort(), [foto(B, 90).crc, foto(B, 1).crc, foto(B, 2).crc].sort(), w + NOME[B] + ': le sue tre');
  /* che ora e' "solo sull'orologio", e la ✕ la toglie da li' e da nessun'altra parte */
  p = m.pagina(1);
  check(p.tiles.some(function (t) { return t.slot === 0 && t.kind === 'foreign'; }), w + 'la foto dimenticata si vede (' + p.nomi() + ')');
  p.del(0); p.salva(); m.riavvia(); m.sync(B); m.riavvia(); m.sync(1);
  eq([m.crcDi(1).indexOf(foto(1, 1).crc), m.crcDi(1).length, m.crcDi(B).length], [-1, 2, 3], w + 'e si toglie');

  /* una foto del Time 2 tolta, orologio scollegato prima della sync; si collega B, che in quello slot ha una foto di un altro
   * telefono; si torna ALLORA alla vecchia: legge solo la vista, che su disco deve essere gia' quella di B */
  m = new Telefono(Album); m.altrui(B, 0, 91); m.sync(1); p = m.pagina(1); p.add(foto(1, 1)); p.add(foto(1, 2)); p.salva(); m.sync(1);
  p = m.pagina(1); p.del(0); p.salva();
  d = JSON.parse(m.st.mem[Album.KEY]); eq([d.deleted, d.orderDirty], [[0], true], w + 'tolta, non ancora detta: la vista e\' del Time 2');
  m.riavvia(); m.sync(B);
  d = JSON.parse(m.st.mem[Album.KEY]); eq([d.deleted, d.orderDirty, d.due], [[], false, { 1: { del: [[0, foto(1, 1).crc]], ord: true } }], w + 'collegato B: la vista su disco e\' la sua');
  prima = copyMem(m.st.mem); m.riavvia(Old); m.sync(B);
  eq([m.piano.deletes, m.tiene(B)], [[], '0:' + NOME[B] + '-91'], w + 'la vecchia non toglie da B la foto di un altro telefono');
  m.st.mem = prima; m.riavvia(Album); m.sync(1);
  eq([m.piano.deletes, m.tiene(1)], [[0], '1:T2-2'], w + 'avanti subito: il Time 2 riceve la sua eliminazione');
}); });

/* ============================================================ 5-6. operazioni a caso */

var IDS = [0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x7F000001, 0x90000001];
var SET = { layout: [0, 1, 2], font: [0, 1, 2, 3, 4, 5], clock_mode: [0, 1, 2], leading_zero: [0, 1, 2], text_color: [0, 1, 2, 3, 4], outline: [0, 1, 2],
            interval_min: [0, 5, 30, 360, 1440], order: [0, 1], shake_next: [0, 1], info_row: [0, 7, 15], digit_style: [0, 1, 2, 3], lang: [0, 2, 6] };

/* Una operazione = un oggetto di soli dati, da eseguire tale e quale su ogni lato. `nf` = formati usati (2 o 3); `solo` = il telefono ha un
 * orologio solo, di quel formato (S23): foto, HELLO e pagina sono tutti suoi. */
function makeOp(R, n, album, nf, solo) {
  function r(k) { return Math.floor(R() * k); }
  function pick(a) { return a[r(a.length)]; }
  function p(x) { return R() < x; }
  function settings(partial) {
    var s = {}, k;
    for (k in SET) { if (!partial || p(0.4)) { s[k] = p(0.03) ? pick([99, -1, '3', null]) : pick(SET[k]); } }
    return s;
  }
  function look() { return p(0.08) ? pick([[0, 0, 0], 'x', [9, 0, 0, 0], null]) : [r(4) - 1, r(7) - 1, r(5) - 1, r(6) - 1]; }
  function slots() { var o = [], i; for (i = r(6); i > 0; i--) { o.push(p(0.04) ? pick([12, -1, 'x', 255]) : r(12)); } return o; }
  function entry() {
    var f = solo || 1 + r(nf), q = pick(POOL[f]), e = { slot: r(p(0.5) ? 4 : 12), photo_id: pick(IDS), fmt: f, len: LEN[f], crc: q.crc };
    var cur = album.data.photos[e.slot], how = R();
    if (cur && p(0.35)) { e.photo_id = cur.id; }                         /* stessa foto: idempotente, altro formato, altro CRC */
    if (how < 0.72) { e.data = q.data; } else if (how < 0.95) { e.url = '/photo/x'; }
    if (p(0.3)) { e.crc = e.crc | 0; }
    if (p(0.4)) { e.name = pick(['mare.jpg', 'citt\u00E0.png', '', 'x' + new Array(80).join('y')]); }
    if (p(0.2)) { e.thumb = pick(['data:image/png;base64,AAAA', new Array(6100).join('t')]); }
    if (p(0.12)) {                                                        /* voce rotta */
      switch (r(10)) {
        case 0: e.fmt = 99; break;
        case 1: e.fmt = '' + f; break;
        case 2: e.fmt = 0; break;
        case 3: e.len = LEN[f % nf + 1]; break;
        case 4: e.crc = (q.crc ^ 1) >>> 0; break;
        case 5: delete e.crc; break;
        case 6: e.data = q.data.slice(0, 100); break;
        case 7: e.data = q.data.slice(0, 40) + '!' + q.data.slice(41); break;
        case 8: e.slot = pick([12, -1, '3', 1.5]); break;
        default: return pick([null, 7, 'x']);
      }
    }
    if (p(0.03)) { e.photo_id = pick([0, undefined]); }
    return e;
  }
  function fault(x) {
    if (!p(x)) { return null; }
    switch (r(8)) {
      case 0: return { op: 'set', nth: r(4), count: 1 };
      case 1: return { op: 'set', nth: r(3), count: 99 };
      case 2: return { op: 'set', re: /\.album$/ };
      case 3: return { op: 'set', re: /\.album$/, nth: 0, count: 99 };
      case 4: return { op: 'set', re: /\.p\d+\.1$/ };
      case 5: return { op: 'set', re: nf === 3 ? /\.p\d+\.3$/ : /\.p\d+\.2$/ };
      case 6: return { op: 'get', nth: r(4), count: 1 + r(3) };
      default: return { op: 'del', nth: r(3), count: 1 + r(3) };
    }
  }
  var w = R(), op = { n: n, fault: null }, k, i, c, st, blob;
  if (w < 0.52) {
    op.kind = 'apply'; op.fault = fault(0.22);
    op.payload = { v: p(0.01) ? 2 : 1 };
    if (p(0.9)) { op.payload.photos = []; for (i = p(0.1) ? r(12 * nf + 1) : r(6); i > 0; i--) { op.payload.photos.push(entry()); }
      if (nf === 3 && p(0.35)) { k = r(12); c = pick(IDS); [1, 2, 3].forEach(function (f) { var q = pick(POOL[f]); op.payload.photos.unshift(ent(k, c, q)); }); } }
    if (p(0.01)) { op.payload.photos = pick(['x', {}]); }
    if (p(0.35)) { op.payload.deleted = slots(); }
    if (p(0.35)) { op.payload.order = slots(); }
    if (p(0.35)) { op.payload.settings = settings(p(0.5)); }
    if (p(0.3)) {
      op.payload.looks = [];
      for (i = r(5); i > 0; i--) { k = r(12); c = album.data.photos[k]; op.payload.looks.push({ slot: k, photo_id: (c && p(0.8)) ? c.id : pick(IDS), look: look() }); }
    }
    op.opts = { full: p(0.18), allowUrl: p(0.5) };
    if (p(0.3)) { op.opts.shown = Album.pageShownSettings(album.data.settings, solo || 1 + r(2)); }
    if (p(0.3)) { op.opts.highSlots = true; op.opts.noWatch = p(0.5); }
    if (solo && n % 10 < 7) { op.opts.fmt = solo; }                        /* S23: index.js lo passa a ogni Salva della pagina, il dev server no */
  } else if (w < 0.68) {
    op.kind = 'plan'; op.fault = fault(0.06);
    st = [];
    op.hello = { format: solo || (p(0.04) ? pick([99, 0]) : 1 + r(nf)), maxChunk: 4096, slots: st };
    for (k = 0; k < 12; k++) {
      c = album.data.photos[k];
      c = c ? (c.fmts[op.hello.format] || c.fmts[1] || c.fmts[2] || c.fmts[3]) : null;
      if (c && p(0.5)) { st.push({ state: 1, crc: c.crc }); } else { st.push(p(0.35) ? { state: 1, crc: r(4294967296) } : { state: 0, crc: 0 }); }
    }
    if (p(0.8)) { op.hello.openMs = r(3000); }
    if (p(0.8)) {
      blob = Album.settingsBytes(Album.normalizeSettings(settings(false), null));
      op.hello.settingsCrc = blob[18] | (blob[19] << 8);
      if (p(0.7)) { op.hello.settings = p(0.1) ? blob.slice(0, 19) : blob; }
    }
    if (p(0.7)) { op.hello.looks = []; for (k = 0; k < 12; k++) { op.hello.looks.push(p(0.4) ? Album.packLook([r(4) - 1, r(7) - 1, r(5) - 1, r(6) - 1]) : 0); } }
  } else if (w < 0.82) {
    op.kind = 'load'; op.fault = fault(0.1); op.idx = r(12); op.mode = pick(['ok', 'ok', 'err', 'altro', 'rotto']); op.res = p(0.8); op.hello = hello(solo || 1 + r(nf));
  } else if (w < 0.87) {
    op.kind = 'done';
    op.summary = p(0.05) ? null : { order: pick(['OK', 'BUSY', undefined]), looks: pick(['OK', 'NOT_SUPPORTED', undefined]), deletes: slots().map(function (s) { return s + ':' + pick(['OK', 'OK', 'STORAGE_ERR']); }) };
    op.fault = fault(0.05);
  } else if (w < 0.96) {
    op.kind = 'reload'; op.fault = fault(0.08);
    op.edit = pick(['', '', '', 'senza_stored', 'payload_sparito', 'payload_rotto', 'json_rotto', 'watch_rotto', 'ordine']);
    op.slot = r(12); op.fmt = solo || 1 + r(nf);
    c = album.data.order.length ? pick(album.data.order) : null;           /* quasi sempre una foto che c'e', nel formato che ha */
    if (c !== null && album.data.photos[c] && p(0.8)) { op.slot = c; op.fmt = +pick(Object.keys(album.data.photos[c].fmts)); }
  } else if (w < 0.985) { op.kind = 'loader'; op.on = p(0.5); }
  else if (w < 0.988) { op.kind = 'reset'; op.fault = fault(0.2); }
  else { op.kind = 'nuovo'; }
  return op;
}

/* Un album con il suo storage e i suoi log. */
function Side(Cls) { this.Cls = Cls; this.fresh(); }
Side.prototype.fresh = function () {
  var self = this;
  this.st = new Store(); this.logs = []; this.lastPlan = null; this.loaderOn = false;
  this.log = function (s) { self.logs.push(s); };
  this.a = new this.Cls(this.st, this.log);
};
/* Il loader del dev server: la risposta la decide l'operazione, non il lato. */
Side.prototype.loader = function () {
  var side = this;
  return function (slot, fmt, cb) {
    var c = side.a.data.photos[slot], q = null, i;
    if (side.mode === 'err') { return cb('HTTP 404'); }
    for (i = 0; c && c.fmts[fmt] && i < POOL[fmt].length; i++) { if (POOL[fmt][i].crc === c.fmts[fmt].crc) { q = POOL[fmt][i]; } }
    if (side.mode === 'altro' || !q) { q = POOL[fmt][slot % 6]; }
    cb(null, side.mode === 'rotto' ? q.data.slice(1) : q.data);
  };
};
/* Lo storage cambiato da fuori fra una vita e l'altra del PKJS. */
function editStorage(mem, op) {
  var K = Album.KEY, d, k, f, key = P + op.slot + '.' + op.fmt;
  if (op.edit === 'json_rotto') { if (mem[K]) { mem[K] = mem[K].slice(0, 90); } return; }   /* tagliato prima di `due`: nel §5 i due lati devono leggere lo stesso testo */
  if (op.edit === 'watch_rotto') { mem[Album.WKEY] = '{"at":1'; return; }
  if (op.edit === 'payload_sparito') { delete mem[key]; return; }
  if (op.edit === 'payload_rotto') { if (mem[key]) { mem[key] = 'AAAA' + mem[key].slice(4); } return; }
  if (!mem[K]) { return; }
  try { d = JSON.parse(mem[K]); } catch (e) { return; }
  if (op.edit === 'ordine') { d.order = [3, 3, 11, 'x']; }
  if (op.edit === 'senza_stored') { for (k = 0; k < 12; k++) { for (f in (d.photos[k] ? d.photos[k].fmts : {})) { delete d.photos[k].fmts[f].stored; } } }
  mem[K] = JSON.stringify(d);
}

/* Orologio e Math.random finti, uguali per i due lati. */
var fakeNow = 0, RealDate = Date, realRandom = Math.random;
function FakeDate() { this.t = fakeNow++; }
FakeDate.prototype.getTime = function () { return this.t; };
FakeDate.now = function () { return fakeNow++; };

/* Esegue l'operazione: side.out = risultato, side.stateStr = stato, side.st.calls = chiamate. */
function run(side, op) {
  var out = '', photo;
  fakeNow = 1700000000000 + op.n * 1000;
  Math.random = lcg(1000 + op.n); global.Date = FakeDate;
  side.logs = []; side.res = null; side.sent = null;
  if (op.kind === 'reload' && op.edit) { editStorage(side.st.mem, op); }
  side.st.begin(op.fault);
  side.mode = op.mode || 'ok';
  try {
    switch (op.kind) {
      case 'apply': side.res = side.a.applyPayload(JSON.parse(JSON.stringify(op.payload)), op.opts); out = JSON.stringify(side.res); break;
      case 'plan': side.lastPlan = side.a.plan(JSON.parse(JSON.stringify(op.hello))); out = JSON.stringify(side.lastPlan); break;
      case 'load':
        if (!side.lastPlan) { side.lastPlan = side.a.plan(JSON.parse(JSON.stringify(op.hello))); }        /* PKJS appena partito: prima il piano */
        if (side.lastPlan.photos.length) {
          photo = side.lastPlan.photos[op.idx % side.lastPlan.photos.length];
          photo.load(function (err, bytes) { if (!err) { side.sent = [photo, bytes.length, crc.crc32(bytes)]; } out = err ? 'ERR ' + err : bytes.length + ' B crc ' + side.sent[2]; });
          side.a.onPhotoResult(photo, op.res, op.res ? 'OK' : 'CRC_ERR');
        }
        break;
      case 'done': side.a.onDone(op.summary); break;
      case 'reload': side.a = new side.Cls(side.st, side.log); side.lastPlan = null;   /* PKJS ripartito: il piano di prima non c'e' piu' */
        if (side.loaderOn) { side.a.setLoader(side.loader()); } break;
      case 'loader': side.loaderOn = op.on; side.a.setLoader(op.on ? side.loader() : null); break;
      case 'reset': side.a.reset(); break;
      case 'nuovo': side.fresh(); break;
    }
    side.st.fault = null;
    out += ' | ' + side.a.summary() + ' | ' + side.a.count() + ' | ' + JSON.stringify(side.a.pagePhotos()) + ' | ' + side.a.settingsCrc();
  } catch (e) { out += ' ECCEZIONE ' + (e && e.stack || e); }
  finally { global.Date = RealDate; Math.random = realRandom; }
  side.out = out;
  side.stateStr = JSON.stringify(side.a.state()) + JSON.stringify(side.a.data, function (k, v) { return k === 'due' ? undefined : v; });   /* S23: `due` ha i suoi controlli */
}

/* S23: `due` e la sua vista dicono la stessa cosa? '' = si'. */
function dueRotto(a) {
  var d = a.data, visti = {}, ord = false, f, bad = '';
  for (f in d.due) {
    d.due[f].del.forEach(function (e) {
      var p = d.photos[e[0]];
      if (!(e[0] >= 0 && e[0] < 12) || typeof e[1] !== 'number') { bad = 'voce ' + JSON.stringify(e); }
      if (p && p.fmts[f] && (e[1] === 0 || e[1] === p.fmts[f].crc)) { bad = 'due[' + f + '] elimina la foto che c\'e\' nello slot ' + e[0]; }
      if (!p && (!d.watch || +f === 0 || +f === d.watch.format)) { visti[e[0]] = true; }
    });
    if (d.due[f].ord && (!d.watch || +f === 0 || +f === d.watch.format)) { ord = true; }
  }
  if (Object.keys(visti).join() !== d.deleted.slice().sort(function (x, y) { return x - y; }).join() || ord !== d.orderDirty) { bad = 'vista [' + d.deleted + '] ' + d.orderDirty + ', due ' + JSON.stringify(d.due); }
  return bad;
}

sec('5. differenziale contro la 1.3.0, un orologio per volta');

/* Il JSON dell'album senza `due`; un testo che non e' JSON resta com'e'. */
function senzaDue(t) {
  var o;
  try { o = JSON.parse(t); } catch (e) { return t; }
  delete o.due;
  return JSON.stringify(o);
}
[1, 2].forEach(function (SOLO) {
  var A = new Side(Album130), B = new Side(Album), R = lcg(20260 + SOLO), N = 2000, i, op, what, calls = 0, delVuote = 0, before, raw, callsB, memB, k;
  var seen = { apply: 0, plan: 0, load: 0, done: 0, reload: 0, loader: 0, reset: 0, nuovo: 0, sostituite: 0, eliminate: 0, annullati: 0, quota: 0, corrotti: 0, migrati: 0, inviate: 0, alti: 0,
               sospese: 0, nascoste: 0, aggiornati: 0, con_fmt: 0 };
  function tally(l) {
    if (/album non salvato/.test(l)) { seen.annullati++; }
    if (/quota/.test(l)) { seen.quota++; }
    if (/payload locale corrotto/.test(l)) { seen.corrotti++; }
    if (/migrazione: campo/.test(l)) { seen.migrati++; }
    if (/negli slot alti/.test(l)) { seen.alti++; }
  }
  for (i = 0; i < N; i++) {
    op = makeOp(R, i, A.a, 2, SOLO);
    before = A.a.data.photos.map(function (p) { return p ? p.id : 0; });
    raw = B.st.mem[Album.KEY] || '';
    if (/"due":/.test(raw)) { seen.sospese++; }
    if (Object.keys(B.a.data.due).some(function (f) { return B.a.data.due[f].del.some(function (e) { return B.a.data.photos[e[0]]; }); })) { seen.nascoste++; }
    /* una rilettura su due e' un AGGIORNAMENTO: la versione di oggi trova l'album scritto dalla 1.3.0 */
    if (op.kind === 'reload' && R() < 0.5) { if (/"due":/.test(raw)) { seen.aggiornati++; } B.st.mem = copyMem(A.st.mem); }
    run(A, op); run(B, op);
    callsB = B.st.calls.map(function (c) { return (c[1] === Album.KEY && typeof c[2] === 'string') ? [c[0], c[1], senzaDue(c[2]), c[3]] : c; });
    memB = {};
    for (k in B.st.mem) { memB[k] = k === Album.KEY ? senzaDue(B.st.mem[k]) : B.st.mem[k]; }
    what = [];
    if (A.out !== B.out) { what.push('risultato'); }
    if (A.logs.join('\n') !== B.logs.join('\n')) { what.push('log'); }
    if (A.stateStr !== B.stateStr) { what.push('stato'); }
    if (!sameCalls(A.st.calls, callsB)) { what.push('chiamate allo storage'); }
    if (!sameMem(A.st.mem, memB, true)) { what.push('storage'); }
    if (/ECCEZIONE/.test(A.out + B.out)) { what.push('eccezione'); }
    if (dueRotto(B.a)) { what.push(dueRotto(B.a)); }
    if (what.length) {
      check(false, 'formato ' + SOLO + ', operazione ' + i + ' (' + op.kind + '): cambiano ' + what.join(', ') + '\n    1.3.0: ' + showCalls(A.st.calls) + '\n    oggi:  ' + showCalls(B.st.calls));
      return;                                                             /* da qui in poi i due lati non sono piu' confrontabili */
    }
    seen[op.kind]++;
    if (op.opts && op.opts.fmt) { seen.con_fmt++; }
    calls += A.st.calls.length;
    A.st.calls.forEach(function (c) { if (c[0] === 'del' && !c[2]) { delVuote++; } });
    A.logs.forEach(tally);
    if (A.sent) { seen.inviate++; }
    if (op.kind === 'apply') { A.a.data.photos.forEach(function (p, k) { if (before[k] && !p) { seen.eliminate++; } else if (before[k] && p.id !== before[k]) { seen.sostituite++; } }); }
  }
  g_ok += N;
  console.log('   formato ' + SOLO + ': ' + N + ' operazioni, ' + calls + ' chiamate allo storage (' + delVuote + ' removeItem su chiavi assenti), 0 differenze; ' + JSON.stringify(seen));
  /* il caso ha toccato davvero tutte le strade */
  Object.keys(seen).forEach(function (k) { check(seen[k] >= 3, 'differenziale: strada "' + k + '" percorsa (' + seen[k] + ')'); });
  check(delVuote > 500, 'differenziale: removeItem su chiavi assenti confrontate');
});

sec('6. invarianti con i tre formati e scritture che falliscono');

(function () {
  var S = new Side(Album), R = lcg(33), N = 1200, i, op, before, bad = 0, rb = 0, rbR = 0, seenR = 0, tre = 0, sent = [0, 0, 0, 0], soloR = 0;
  function ko(what) { bad++; if (bad <= 5) { check(false, 'invarianti, operazione ' + i + ' (' + op.kind + (op.fault ? ', guasto ' + op.fault.op + ' ' + op.fault.re : '') + '): ' + what); } }
  var CRCS = new Map();                                                   /* stringa del payload → CRC dei suoi byte */
  function crcOf(s) { if (!CRCS.has(s)) { CRCS.set(s, crc.crc32(b64.decode(s))); } return CRCS.get(s); }
  /* JSON con le chiavi in ordine: `look` e `thumb` possono nascere in ordine diverso */
  function canon(v) {
    if (Array.isArray(v)) { return '[' + v.map(canon).join() + ']'; }
    if (v && typeof v === 'object') { return '{' + Object.keys(v).sort().map(function (k) { return k + ':' + canon(v[k]); }).join() + '}'; }
    return JSON.stringify(v);
  }
  /* metadati e payload su disco si corrispondono uno a uno */
  function coherent() {
    var d = JSON.parse(S.st.mem[Album.KEY] || 'null'), want = [], have = payloads(S.st.mem), k, f, c;
    if (!d) { return have.length ? 'payload senza album: ' + have.join(' ') : ''; }
    for (k = 0; k < 12; k++) {
      for (f in (d.photos[k] ? d.photos[k].fmts : {})) {
        c = d.photos[k].fmts[f];
        if (c.stored) { want.push(k + '.' + f); if (S.st.mem[P + k + '.' + f] !== undefined && crcOf(S.st.mem[P + k + '.' + f]) !== c.crc) { return 'CRC di ' + k + '.' + f; } }
      }
    }
    want.sort();
    return want.join(' ') === have.join(' ') ? '' : 'elencati [' + want.join(' ') + '], su disco [' + have.join(' ') + ']';
  }
  for (i = 0; i < N; i++) {
    op = makeOp(R, i, S.a, 3);
    if (op.edit) { op.edit = op.edit === 'ordine' || op.edit === 'watch_rotto' ? op.edit : ''; }      /* lo storage lo rovina solo chi scrive */
    if (op.fault) {                                                       /* i guasti da cui l'album promette di uscire intero */
      op.fault = op.kind !== 'apply' ? null : (op.fault.re ? op.fault : { op: 'set', re: /\.p\d+\.3$/ });
      if (op.fault) { delete op.fault.nth; delete op.fault.count; }
    }
    before = copyMem(S.st.mem);
    run(S, op);
    if (/ECCEZIONE/.test(S.out)) { ko(S.out); }
    if (S.res && !S.res.ok && op.payload.v === 1) {
      rb++; if (payloads(before).some(function (k) { return /\.3$/.test(k); }) && Array.isArray(op.payload.photos) && op.payload.photos.some(function (e) { return e && e.fmt === 3 && e.data; })) { rbR++; }
      if (!sameMem(S.st.mem, before)) { ko('annullato, ma lo storage non e\' quello di prima'); }
    }
    if (op.kind === 'apply' && canon(new Album(S.st).data) !== canon(S.a.data) && S.st.has(Album.KEY)) { ko('RAM diversa dal disco'); }
    before = coherent();
    if (before) { ko(before); }
    before = dueRotto(S.a);
    if (before) { ko(before); }
    if (S.sent) {
      sent[S.sent[0].format]++;
      if (S.sent[1] !== LEN[S.sent[0].format] || S.sent[2] !== S.sent[0].crc) { ko('partito un payload diverso da quello promesso'); }
    }
    S.a.data.photos.forEach(function (p) { if (p && p.fmts[3]) { seenR++; if (p.fmts[1] && p.fmts[2]) { tre++; } if (!p.fmts[1] && !p.fmts[2]) { soloR++; } } });
  }
  eq(bad, 0, 'invarianti: operazioni con un problema');
  console.log('   ' + N + ' operazioni; annullate ' + rb + ' (' + rbR + ' con un raw6r da rimettere); payload partiti per formato ' + sent.slice(1).join('/') + '; foto-stato con raw6r ' + seenR + ', con tutti e tre ' + tre + ', solo raw6r ' + soloR);
  check(rbR >= 5 && sent[1] >= 5 && sent[2] >= 5 && sent[3] >= 5 && tre > 50 && soloR > 50, 'invarianti: le strade del formato 3 sono state percorse');
})();

sec('7. vite a caso: un telefono, tre orologi');

/* Una vita: `passi` operazioni di chi usa il telefono con gli orologi di `F`. Il PKJS riparte a ogni cambio di orologio, come fa
 * l'app Pebble, e qualche volta a meta' di una sync. Il test tiene a parte che cosa ogni orologio DEVE avere (`mie`: messe per lui
 * e non tolte; `altrui`: messe da un altro telefono) e lo confronta dopo ogni sync arrivata in fondo.
 * La pagina si apre sempre dopo l'HELLO del suo orologio: prima, con l'album quasi pieno, resta il residuo di S18 «slot alti
 * insufficienti» (galleria-s18-release-110.md §7).
 * Rende null, o {passo, che, storia}: il primo passo dopo il quale qualcosa non torna. */
function vita(Cls, F, seme, passi, conta) {
  var R = lcg(seme * 7919 + 13), m = new Telefono(Cls), mie = { 1: {}, 2: {}, 3: {} }, altrui = { 1: {}, 2: {}, 3: {} }, storia = [], ultimo = 0, nuove = 0, male = null, passo;
  function r(k) { return Math.floor(R() * k); }
  function ko(che) { if (!male) { male = { passo: passo, che: che, storia: storia.slice(-12) }; } }
  function controlla(f) {
    var ha = m.crcDi(f), vuole = Object.keys(mie[f]).map(Number), d = m.a.data, seq, gira;
    vuole.forEach(function (c) { if (ha.indexOf(c) < 0) { ko('foto persa: ' + nomeDi(c) + ' manca su ' + NOME[f]); } });
    Object.keys(altrui[f]).forEach(function (c) { if (ha.indexOf(+c) < 0) { ko('foto di un altro telefono cancellata: ' + nomeDi(c) + ' su ' + NOME[f]); } });
    ha.forEach(function (c) { if (!mie[f][c] && !altrui[f][c]) { ko('foto rimasta: ' + nomeDi(c) + ' su ' + NOME[f]); } });
    if (ha.length !== vuole.length + Object.keys(altrui[f]).length) { ko('foto doppia su ' + NOME[f] + ': ' + m.tiene(f)); }
    seq = d.order.filter(function (k) { return d.photos[k].fmts[f]; }).map(function (k) { return nomeDi(d.photos[k].fmts[f].crc); });
    gira = m.gira(f).filter(function (n) { return seq.indexOf(n) >= 0; });
    if (gira.join() !== seq.join()) { ko('ordine sbagliato su ' + NOME[f] + ': gira ' + gira + ', album ' + seq); }
    conta.controlli++; conta.foto += vuole.length;
  }
  function collega(f, taglio, aperta) {
    var cambio = f !== ultimo, msg, disco;
    if (cambio && ultimo) { m.riavvia(); conta.cambi++; }
    ultimo = f;
    msg = m.sync(f, taglio, R() < 0.5);
    storia.push(passo + '. ' + NOME[f] + (taglio === undefined ? '' : ', cade dopo ' + taglio) + ': messaggi [' + msg + ']');
    if (m.piano.deletes.length && cambio) { conta.rimandate++; }
    if (m.piano.deletes.some(function (k) { return m.a.data.photos[k]; })) { conta.coperte++; }
    if (taglio !== undefined) { conta.cadute++; } else if (!aperta) { controlla(f); }
    if (m.nuovo && dueRotto(m.a)) { ko(dueRotto(m.a)); }
    if (m.nuovo && m.st.has(Album.KEY)) {                                  /* la vista SU DISCO: una versione vecchia la manderebbe a questo orologio */
      disco = JSON.parse(m.st.mem[Album.KEY]);
      if (disco.deleted.join() !== m.a.data.deleted.join() || disco.orderDirty !== m.a.data.orderDirty) { ko('vista su disco [' + disco.deleted + '] ' + disco.orderDirty + ', in RAM [' + m.a.data.deleted + '] ' + m.a.data.orderDirty); }
    }
    return msg;
  }
  passo = 0; F.forEach(function (f) { if (R() < 0.8) { collega(f); } });
  for (passo = 1; passo <= passi && !male; passo++) {
    var f = F[r(F.length)], x = R(), p, c, t, k, i;
    if (x < 0.35) { collega(f, R() < 0.25 ? r(8) : undefined); }
    else if (x < 0.42) { m.riavvia(); storia.push(passo + '. PKJS riavviato'); }
    else if (x < 0.50) {                                                   /* un altro telefono mette una foto in uno slot vuoto dell'orologio */
      collega(f); k = r(12);
      if (m.w[f].slots[k].state === 0 && !(m.a.data.photos[k] && m.a.data.photos[k].fmts[f])) {
        c = m.altrui(f, k, 200 + r(40)); altrui[f][c.crc] = 1; storia.push(passo + '. altro telefono: ' + c.name + ' nello slot ' + k + ' di ' + NOME[f]);
        if (m.crcDi(f).filter(function (q) { return q === c.crc; }).length > 1) { m.w[f].slots[k].state = 0; }   /* c'era gia' */
      }
      collega(f);
    } else {                                                               /* la pagina: da una a quattro mosse, poi Salva */
      collega(f); p = m.pagina(f); storia.push(passo + '. pagina ' + NOME[f] + ': ' + p.nomi());
      for (i = 1 + r(4); i > 0; i--) {
        x = R();
        if (x < 0.45) {
          c = foto(f, r(3) ? 40 + (nuove++) % 60 : r(30));
          if (!mie[f][c.crc]) { k = p.add(c); if (k >= 0) { mie[f][c.crc] = 1; storia.push('   + ' + c.name + ' slot ' + k); } else { conta.piena++; } }
        } else if (x < 0.8 && p.tiles.length) {
          t = p.del(p.tiles[r(p.tiles.length)].slot); storia.push('   - ' + (t.name || 'estranea') + ' slot ' + t.slot);
          if (t.kind === 'foreign') { c = m.a.data.watch.slots[t.slot].crc; delete altrui[f][c]; delete mie[f][c]; conta.estranee++; }
          else { F.forEach(function (g) { Object.keys(mie[g]).forEach(function (q) { if (nomeDi(q) === t.name) { delete mie[g][q]; if (g !== f) { conta.diAltri++; } } }); }); }
        } else if (p.tiles.length > 1) { k = r(p.tiles.length - 1); p.scambia(k, k + 1); }
      }
      if (R() < 0.2) { collega(f, undefined, true); }                      /* un altro HELLO a pagina aperta: `mie` parla gia' di dopo il Salva */
      if (!p.salva().ok) { ko('Salva respinto'); }
      if (R() < 0.8) { collega(f, R() < 0.2 ? r(6) : undefined); }
    }
  }
  passo = 'fine';
  if (!male) { F.forEach(function (g) { collega(g); }); }
  if (!male) { F.forEach(function (g) { if (collega(g) !== '') { ko(NOME[g] + ' non tace: ' + storia[storia.length - 1]); } }); }
  return male;
}

(function () {
  var conta = { controlli: 0, foto: 0, cambi: 0, cadute: 0, rimandate: 0, coperte: 0, diAltri: 0, estranee: 0, piena: 0 }, VITE = 200, PASSI = 40, i, r, male = 0, c2 = {}, c3 = {}, coperte = [], k;
  for (i = 1; i <= VITE; i++) {
    r = vita(Album, [1, 2, 3], i, PASSI, conta);
    if (r) { male++; if (male <= 3) { check(false, 'vita ' + i + ', passo ' + r.passo + ': ' + r.che + '\n      ' + r.storia.join('\n      ')); } }
  }
  eq(male, 0, 'vite a caso con tre orologi: vite finite male');
  /* S23, lente L9-1: tre vite in cui conta lo slot coperto. Senza tiles.hid (buildTiles), o se freeSlot lo ignora, una foto
   * nuova va sopra quella coperta e la perde; le 200 qui sopra non ci arrivano mai. Contatore a parte: le strade sono le loro. */
  [568, 643, 895].forEach(function (seme) {
    r = vita(Album, [1, 2, 3], seme, PASSI, c3);
    if (r) { coperte.push(seme); console.log('  vita ' + seme + ', passo ' + r.passo + ': ' + r.che); }
  });
  eq(coperte.join(), '', 'vite dello slot coperto (semi 568, 643, 895): nessuna finita male');
  console.log('   ' + VITE + ' vite da ' + PASSI + ' passi; ' + JSON.stringify(conta));
  for (k in conta) { check(conta[k] >= 20, 'vite a caso: strada "' + k + '" percorsa (' + conta[k] + ')'); c2[k] = 0; }
  /* controprova: lo stesso esame sull'album della 1.3.0, con Time 2 e Duo, deve trovare il difetto che D243 toglie */
  for (i = 1, male = 0; i <= 10; i++) { if (vita(Album130, [1, 2], i, PASSI, c2)) { male++; } }
  check(male >= 9, 'controprova: la 1.3.0 sbaglia quasi tutte le vite (' + male + ' su 10)');
})();

console.log('test_formats: ' + g_ok + ' ok, ' + g_fail + ' falliti');
process.exit(g_fail ? 1 : 0);
