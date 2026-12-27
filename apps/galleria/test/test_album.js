#!/usr/bin/env node
/* test_album.js — test ADVERSARIALE di src/pkjs/album.js (+ src/pkjs/crc.js), S5b.
 *
 * Specifica: docs/design/galleria.md §5 (protocollo) e §5.1 (album, diff, piano).
 * Esecuzione:  cd apps/galleria/test && NODE_PATH=shim node test_album.js
 *              (oppure `make -C apps/galleria/test jstest`).
 * Nessuna dipendenza esterna (la sola §2 usa gli shim `fakewatch`/`message_keys` per il contratto
 * blob ↔ orologio: da qui il NODE_PATH), nessuna sorgente di non determinismo: i CRC di riferimento sono
 * calcolati con una seconda implementazione (bit a bit) e con zlib.crc32 di node, i buffer
 * "casuali" con un LCG a seme fisso, i photo_id sono sempre espliciti tranne dove è proprio il
 * caso "photo_id assente" a essere sotto test (lì si verifica solo che sia ≠ 0 e coerente).
 *
 * Lo storage finto (memStorage) sa guastarsi: setItem che lancia dopo N scritture o sulle chiavi
 * che matchano un pattern (quota), getItem che ritorna `undefined` invece di `null` (WebView).
 *
 * Revisione post code-review S5b (F6/F8/F10): le sezioni 5 e 6 pinnano la semantica "una modifica è
 * registrata solo se è INTERA su disco" (payload nuovo prima della foto vecchia, rimozioni dopo il JSON,
 * rollback + rilettura se il JSON non si scrive, eliminazioni implicite solo con voci tutte identificabili).
 *
 * I controlli marcati `bug('X', …)` documentano i difetti A–D trovati in S5b: sono stati corretti in
 * album.js, quindi oggi PASSANO (stampano "NOTA: il bug X sembra corretto"); un FAIL (BUG X) e' una
 * regressione reale. L'elenco e' in fondo al file e nel rapporto della sessione.
 *
 * S7 (F12): la sezione 11 pinna il campo `stored` dei metadati — plan()/summary()/state()/applyPayload()
 * non leggono piu' le chiavi dei payload (45,6 KB l'una): lo storage finto conta i getItem PER CHIAVE.
 * S18 (D174/D178): la sezione 12 pinna lo specchio delle impostazioni dell'orologio, la fusione a tre
 * vie, pageShownSettings e gli slot alti; i blob sono costruiti nel test, non con settingsBytes().
 * AF (D205-D209): la sezione 13 pinna l'aspetto dell'ora per foto: tre stati di `look`, chi decide ogni parola
 * della tabella, snapshot dopo gli esiti, pagePhotos().
 * S21 (D231): la sezione 14 pinna il formato 3, raw6r: andata e ritorno, album misto a tre formati, sostituzione,
 * eliminazione, rollback, un formato corrotto e gli altri buoni, aspetti, due orologi. Il resto sta in test_formats.js.
 * S23 (D243/D267): la sezione 15 pinna il campo `due`, cioe' piu' orologi di formato diverso sullo stesso telefono: i casi
 * della ricognizione, il JSON, la vista `deleted`/`orderDirty`, chi e' "il primo che si collega". Le vite a caso e il
 * confronto con la 1.3.0 sono in test_formats.js §5 e §7.
 * Mutation testing: GAL_ALBUM=/percorso/album.js sostituisce il modulo sotto test (la copia mutata va
 * in una cartella con accanto b64.js, crc.js e formats.js, p.es. `cp -r src/pkjs /tmp/mut && sed -i ... /tmp/mut/album.js
 * && GAL_ALBUM=/tmp/mut/album.js NODE_PATH=shim node test/test_album.js`): il test DEVE diventare rosso.
 */

/* GAL_ALBUM (solo mutation testing): modulo album.js da usare al posto di quello del progetto. */
var Album = require(process.env.GAL_ALBUM ? require('path').resolve(process.env.GAL_ALBUM) : '../src/pkjs/album');
var crcm = require('../src/pkjs/crc');
var b64 = require('../src/pkjs/b64');
var fixture = require('./fixture_photo');
var zlib = require('zlib');

/* ---------------------------------------------------------------- contatori */

var g_ok = 0, g_fail = 0;
var g_bugs = {};                     /* id bug noto → n. di asserzioni fallite */

function check(cond, what) {
  if (cond) { g_ok++; } else { g_fail++; console.log('FAIL ' + what); }
}

function eq(got, exp, what) {
  if (got === exp) { g_ok++; }
  else { g_fail++; console.log('FAIL ' + what + ': ottenuto ' + fmt(got) + ', atteso ' + fmt(exp)); }
}

function eqJson(got, exp, what) {
  var a = JSON.stringify(got), b = JSON.stringify(exp);
  if (a === b) { g_ok++; }
  else { g_fail++; console.log('FAIL ' + what + ': ottenuto ' + a + ', atteso ' + b); }
}

/* Asserzione su un bug STORICO (A–D di S5b, oggi corretti): se fallisce conta come fallimento (la
 * suite esce 1) e resta riconoscibile nell'output come regressione. */
function bug(id, cond, what) {
  if (cond) { g_ok++; console.log('NOTA: il bug ' + id + ' sembra corretto (' + what + ')'); }
  else { g_fail++; g_bugs[id] = (g_bugs[id] || 0) + 1; console.log('FAIL (BUG ' + id + ') ' + what); }
}

function fmt(v) {
  if (typeof v === 'string') { return '"' + (v.length > 60 ? v.slice(0, 57) + '...' : v) + '"'; }
  if (v && typeof v === 'object') { return JSON.stringify(v); }
  return String(v);
}

function sec(name) { console.log('-- ' + name); }

/* ------------------------------------------------------- storage finto */

/* opts: failPattern (RegExp: setItem lancia su queste chiavi), failAfter (setItem lancia dalla
 * scrittura numero N in poi), undefinedOnMiss (getItem torna undefined invece di null). */
function memStorage(opts) {
  opts = opts || {};
  var mem = {};
  var st = {
    mem: mem,
    gets: 0, sets: 0, removes: 0, throws: 0,
    writes: {},                       /* chiave → n. scritture riuscite */
    reads: {},                        /* chiave → n. getItem (S7/F12: i payload non si rileggono) */
    failPattern: opts.failPattern || null,
    failAfter: (opts.failAfter === undefined) ? -1 : opts.failAfter,
    undefinedOnMiss: !!opts.undefinedOnMiss,
    getItem: function (k) {
      st.gets++;
      st.reads[k] = (st.reads[k] || 0) + 1;
      if (Object.prototype.hasOwnProperty.call(mem, k)) { return mem[k]; }
      return st.undefinedOnMiss ? undefined : null;
    },
    setItem: function (k, v) {
      if ((st.failPattern && st.failPattern.test(k)) ||
          (st.failAfter >= 0 && st.sets >= st.failAfter)) {
        st.throws++;
        throw new Error('QuotaExceededError (finto) su ' + k);
      }
      st.sets++;
      st.writes[k] = (st.writes[k] || 0) + 1;
      mem[k] = String(v);
    },
    removeItem: function (k) { st.removes++; delete mem[k]; },
    keys: function () { return Object.keys(mem).sort(); },
    has: function (k) { return Object.prototype.hasOwnProperty.call(mem, k); },
    writesOf: function (k) { return st.writes[k] || 0; },
    readsOf: function (k) { return st.reads[k] || 0; },
    /* letture delle sole chiavi dei payload (galleria.v1.p<slot>.<fmt>) */
    payloadReads: function () {
      var n = 0, k;
      for (k in st.reads) {
        if (Object.prototype.hasOwnProperty.call(st.reads, k) && k.indexOf('galleria.v1.p') === 0) { n += st.reads[k]; }
      }
      return n;
    },
    resetReads: function () { st.reads = {}; }
  };
  return st;
}

/* getItem che LANCIA sulle sole chiavi dei payload (localStorage negato/rotto per una lettura
 * grossa): il contatore delle letture conta lo stesso, così si vede quante sonde sono partite. */
function throwOnPayloads(st, on) {
  if (on) {
    if (!st.realGet) { st.realGet = st.getItem; }
    st.getItem = function (k) {
      if (k.indexOf('galleria.v1.p') === 0) {
        st.gets++; st.reads[k] = (st.reads[k] || 0) + 1;
        throw new Error('SecurityError (finto) su ' + k);
      }
      return st.realGet(k);
    };
  } else if (st.realGet) {
    st.getItem = st.realGet; st.realGet = null;
  }
  return st;
}

var LOGS = [];
function log(m) { LOGS.push(String(m)); }
function logsSince(n) { return LOGS.slice(n).join(' | '); }

/* ------------------------------------------------------- dati di prova */

var R6 = fixture.raw6.b64, C6 = fixture.raw6.crc >>> 0, LEN6 = 34200;
var R1 = fixture.raw1.b64, C1 = fixture.raw1.crc >>> 0, LEN1 = 3024;
var PKEY = Album.payloadKey;

/* Un base64url alterato in mezzo: stessi caratteri validi, byte (e quindi CRC) diversi. */
function corruptB64(str) {
  var i = Math.floor(str.length / 2), c = str.charAt(i);
  return str.substring(0, i) + (c === 'A' ? 'B' : 'A') + str.substring(i + 1);
}

/* Un secondo raw6/raw1 valido con CRC diverso (un byte alterato e ricodificato): la "foto B" dei
 * test di sostituzione e ri-ritaglio (revisione post code-review, F6/F8). */
var bytes6b = b64.decode(R6); bytes6b[100] ^= 1;
var R6b = b64.encode(bytes6b), C6b = crcm.crc32(bytes6b) >>> 0;
var bytes1b = b64.decode(R1); bytes1b[10] ^= 1;
var R1b = b64.encode(bytes1b), C1b = crcm.crc32(bytes1b) >>> 0;

/* failPattern che colpisce SOLO il JSON dell'album (i payload e il watch si scrivono). */
var ALBUM_RE = new RegExp('^' + Album.KEY.replace(/\./g, '\\.') + '$');
/* messaggi di applyPayload pinnati dai test (F10, F8) */
var SKIPPED = 'stato completo con voci non identificabili: eliminazioni implicite saltate';
var ROLLED_BACK = 'album non salvato: modifiche annullate';

function hasErr(r, s) { return r.errors.join(';').indexOf(s) >= 0; }

function freshAlbum(opts) {
  var st = memStorage(opts);
  return { st: st, a: new Album(st, log) };
}

/* Un album salvato "a mano" nello storage, per i test di caricamento. */
function storedAlbum(over, opts) {
  var st = memStorage(opts), d = { v: 1, photos: [], order: [], settings: {}, deleted: [],
                                   orderDirty: false, watch: null }, k;
  for (k = 0; k < 12; k++) { d.photos.push(null); }
  for (k in over) { if (Object.prototype.hasOwnProperty.call(over, k)) { d[k] = over[k]; } }
  st.setItem(Album.KEY, JSON.stringify(d));
  return { st: st, load: function () { return new Album(st, log); } };
}

function rec(id, crc6, crc1) {
  var p = { id: id, name: '', fmts: {} };
  if (crc6 !== undefined && crc6 !== null) { p.fmts[1] = { len: LEN6, crc: crc6 }; }
  if (crc1 !== undefined && crc1 !== null) { p.fmts[2] = { len: LEN1, crc: crc1 }; }
  return p;
}

/* hello finto: {valid: [[slot, crc], …]} */
function hello(o) {
  o = o || {};
  var slots = [], i;
  for (i = 0; i < 12; i++) { slots.push({ state: 0, crc: 0 }); }
  (o.valid || []).forEach(function (v) { slots[v[0]] = { state: 1, crc: v[1] >>> 0 }; });
  return { format: (o.format === undefined) ? 1 : o.format,
           maxChunk: (o.maxChunk === undefined) ? 4096 : o.maxChunk,
           settingsCrc: o.settingsCrc, openMs: o.openMs, slots: slots,
           settings: o.settings };          /* S18: blob di 20 byte (whello), undefined = orologio 1.0.0 */
}

/* S23: `orderDirty` e' una vista di `due`, scriverci non spegne niente: l'ordine si spegne con una sync riuscita. */
function ackOrder(a, valid, format) {
  var pl = a.plan(hello({ format: format, valid: valid, settingsCrc: a.settingsCrc() }));
  a.onDone({ order: pl.order ? 'OK' : null, deletes: [] });
}

function planSlots(plan) { return plan.photos.map(function (p) { return p.slot; }); }

/* id e CRC di una foto in RAM senza lanciare su uno slot vuoto (un mutante deve dare FAIL, non un crash) */
function pid(a, k) { var p = a.data.photos[k]; return p ? p.id : null; }
function pcrc(a, k, f) { var p = a.data.photos[k]; return (p && p.fmts[f]) ? p.fmts[f].crc : null; }
/* fmts SENZA il campo `stored` (S7): le asserzioni storiche restano leggibili; il campo ha i suoi
 * controlli in sezione 11 (pstored). */
function pfmts(a, k) {
  var p = a.data.photos[k], out = {}, f;
  if (!p) { return null; }
  for (f = 1; f <= 3; f++) {               /* S21: anche il raw6r, o un formato di troppo non si vedrebbe */
    if (p.fmts[f]) { out[f] = { len: p.fmts[f].len, crc: p.fmts[f].crc }; }
  }
  return out;
}
/* `stored` grezzo del formato (undefined se il formato non c'è, null se non ancora sondato) */
function pstored(a, k, f) {
  var p = a.data.photos[k];
  return (p && p.fmts[f]) ? p.fmts[f].stored : undefined;
}
/* CRC dei byte consegnati da load() della prima foto del piano ('ERR …' se manca o fallisce) */
function loadCrc(plan) {
  var got = 'ERR nessuna foto nel piano';
  if (plan.photos[0]) { plan.photos[0].load(function (err, bytes) { got = err ? ('ERR ' + err) : crcm.crc32(bytes); }); }
  return got;
}

/* ============================================================ 1. crc.js */

sec('1. crc.js');

/* CRC-32 riflesso, bit a bit: implementazione di riferimento indipendente dalla tabella. */
function refCrc32(bytes, prev) {
  var c = (((prev === undefined) ? 0 : prev) >>> 0) ^ 0xFFFFFFFF, i, k;
  for (i = 0; i < bytes.length; i++) {
    c = (c ^ bytes[i]) >>> 0;
    for (k = 0; k < 8; k++) { c = (c >>> 1) ^ (0xEDB88320 & -(c & 1)); }
    c = c >>> 0;
  }
  return (c ^ 0xFFFFFFFF) >>> 0;
}

function refCrc16(bytes) {
  var c = 0xFFFF, i, k;
  for (i = 0; i < bytes.length; i++) {
    c ^= (bytes[i] & 0xFF) << 8;
    for (k = 0; k < 8; k++) { c = (c & 0x8000) ? (((c << 1) ^ 0x1021) & 0xFFFF) : ((c << 1) & 0xFFFF); }
  }
  return c & 0xFFFF;
}

function str2bytes(s) { var o = [], i; for (i = 0; i < s.length; i++) { o.push(s.charCodeAt(i) & 0xFF); } return o; }

var V9 = str2bytes('123456789');
eq(crcm.crc32(V9), 0xCBF43926, 'crc32("123456789")');
eq(crcm.crc16(V9), 0x29B1, 'crc16("123456789") CCITT-FALSE');
eq(crcm.crc32([]), 0, 'crc32 del vuoto');
eq(crcm.crc16([]), 0xFFFF, 'crc16 del vuoto');
eq(crcm.crc32(null), 0, 'crc32(null) = 0 (nessuna eccezione)');
eq(crcm.crc16(undefined), 0xFFFF, 'crc16(undefined) = 0xFFFF');
eq(crcm.crc32([0]), 0xD202EF8D, 'crc32([0])');
eq(crcm.crc32([0, 0, 0, 0]), 0x2144DF1C, 'crc32(4 zeri)');
check(crcm.crc32(V9) >= 0, 'crc32 senza segno');
eq(crcm.crc32(str2bytes('a')) >>> 0, refCrc32(str2bytes('a')), 'crc32("a") = riferimento bit a bit');

/* continuazione: crc32(b, crc32(a)) === crc32(a+b) */
(function () {
  var a = str2bytes('12345'), b = str2bytes('6789');
  eq(crcm.crc32(b, crcm.crc32(a)), 0xCBF43926, 'crc32 continuato su "12345"+"6789"');
  eq(crcm.crc32([], crcm.crc32(a)), crcm.crc32(a), 'crc32 continuato con buffer vuoto');
  eq(crcm.crc16(b, crcm.crc16(a)), crcm.crc16(a.concat(b)), 'crc16 continuato');
})();

/* buffer casuali (LCG a seme fisso) contro zlib.crc32 di node e contro il riferimento. */
(function () {
  var seed = 0x12345678, i, n, buf, j, got, exp, exp2, splits = 0;
  function next() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return (seed >>> 24) & 0xFF; }
  var bad = 0, badSplit = 0;
  for (i = 0; i < 60; i++) {
    n = (i * 7) % 300;
    buf = [];
    for (j = 0; j < n; j++) { buf.push(next()); }
    got = crcm.crc32(buf);
    exp = refCrc32(buf);
    exp2 = zlib.crc32 ? (zlib.crc32(Buffer.from(buf)) >>> 0) : exp;
    if (got !== exp || got !== exp2) { bad++; }
    if (crcm.crc16(buf) !== refCrc16(buf)) { bad++; }
    /* continuazione su un punto di taglio arbitrario */
    if (n > 4) {
      splits++;
      if (crcm.crc32(buf.slice(3), crcm.crc32(buf.slice(0, 3))) !== got) { badSplit++; }
    }
  }
  eq(bad, 0, 'crc32/crc16 su 60 buffer LCG = zlib.crc32 + riferimento bit a bit');
  eq(badSplit, 0, 'crc32 continuato su ' + splits + ' buffer LCG');
})();

/* la fixture: i CRC dichiarati devono essere quelli dei byte decodificati */
eq(crcm.crc32(b64.decode(R6)), C6, 'crc32 della fixture raw6');
eq(crcm.crc32(b64.decode(R1)), C1, 'crc32 della fixture raw1');
eq(b64.decode(R6).length, LEN6, 'lunghezza della fixture raw6');
eq(b64.decode(R1).length, LEN1, 'lunghezza della fixture raw1');
check(crcm.crc32(b64.decode(corruptB64(R6))) !== C6, 'la fixture alterata ha un CRC diverso');

/* ============================================== 2. album vuoto e impostazioni */

sec('2. album vuoto e impostazioni');

(function () {
  var f = freshAlbum(), a = f.a;
  eq(a.count(), 0, 'album vuoto: 0 foto');
  eqJson(a.data.order, [], 'album vuoto: ordine vuoto');
  eqJson(a.data.deleted, [], 'album vuoto: nessuna eliminazione');
  eq(a.data.orderDirty, false, 'album vuoto: orderDirty falso');
  eq(a.data.watch, null, 'album vuoto: nessun watch');
  eq(a.data.photos.length, 12, 'album vuoto: 12 slot');
  eqJson(a.data.settings, { layout: 0, font: 0, clock_mode: 0, leading_zero: 0, text_color: 0,
                            outline: 0, interval_min: 30, order: 0, shake_next: 1, info_row: 15,
                            digit_style: 0, lang: 0 },
         'impostazioni di default (settings.c): i vecchi campi invariati, digit_style 0 (S8), lang 0 (S10)');
  eqJson(Album.defaultSettings(), a.data.settings, 'Album.defaultSettings() = quelle dell\'album vuoto');
  eq(f.st.keys().length, 0, 'costruire un album non scrive nulla');

  var bytes = a.settingsBytes();
  eq(bytes.length, 20, 'GalSettings: 20 byte');
  eqJson(bytes, [1, 0, 0, 0, 0, 0, 0, 30, 0, 0, 1, 15, 0, 0, 0, 0, 0, 0, 0xE7, 0x7E],
         'blob dei default (schema 1, interval 30 LE, shake 1, info_row 15, digit_style 0, lang 0, crc16 0x7EE7)');
  eq(a.settingsCrc(), 0x7EE7, 'settingsCrc dei default = 0x7EE7 (uguale a quello del C)');
  eq(bytes[18] | (bytes[19] << 8), a.settingsCrc(), 'crc16 in coda, little endian');
  eq(crcm.crc16(bytes.slice(0, 18)), a.settingsCrc(), 'settingsCrc = crc16 dei primi 18 byte');
  eq(Album.settingsCrc(Album.defaultSettings()), 0x7EE7, 'Album.settingsCrc esportata');

  /* i campi devono stare al posto giusto: un blob "tutto diverso" */
  var s2 = Album.normalizeSettings({ layout: 1, font: 5, clock_mode: 2, leading_zero: 1, text_color: 4,
                                     outline: 2, interval_min: 1440, order: 1, shake_next: 0, info_row: 3,
                                     digit_style: 2, lang: 4 }, null);
  var b2 = Album.settingsBytes(s2);
  eq(b2.length, 20, 'settingsBytes: 20 byte anche con digit_style e lang');
  eqJson(b2.slice(0, 12), [1, 1, 5, 2, 1, 4, 2, 1440 & 0xFF, 1440 >> 8, 1, 0, 3],
         'ordine dei campi nel blob (font 5, interval_min u16 LE = 1440)');
  eq(b2[12], 2, 'byte 12 = digit_style (S8/D21, ex primo `reserved`)');
  eq(b2[13], 4, 'byte 13 = lang (S10/D31, ex secondo `reserved`)');
  eqJson(b2.slice(14, 18), [0, 0, 0, 0], 'reserved[4] a zero (S10: uno in meno)');
  check(Album.settingsCrc(s2) !== 0x7EE7, 'impostazioni diverse → crc diverso');

  /* digit_style entra nel CRC: due impostazioni che differiscono solo per lo stile devono
   * far ripartire una sync delle impostazioni (design §5.1, HELLO.CRC) */
  var sFill = Album.defaultSettings();
  var s3D = Album.normalizeSettings({ digit_style: 3 }, sFill);
  eq(Album.settingsBytes(s3D)[12], 3, 'digit_style 3 → byte 12 = 3');
  eqJson(Album.settingsBytes(s3D).slice(0, 12), Album.settingsBytes(sFill).slice(0, 12),
         'digit_style non tocca i primi 12 byte');
  check(Album.settingsCrc(s3D) !== Album.settingsCrc(sFill), 'digit_style diverso → CRC diverso');
  var s3Dbis = Album.normalizeSettings({ digit_style: 3 }, sFill);
  eq(Album.settingsCrc(s3Dbis), Album.settingsCrc(s3D), 'stesso digit_style → stesso CRC');

  /* S10/D31: `lang` e' il byte 13 (ex secondo `reserved`). Il default resta 0 = automatica, quindi
   * il CRC dei default NON cambia (0x7EE7, lo stesso del C): un orologio gia' sincronizzato non
   * si becca una sync delle impostazioni solo perche' il PKJS e' stato aggiornato. */
  var i, sL, bL;
  eq(Album.defaultSettings().lang, 0, 'lang di default = 0 (automatica)');
  eq(Album.settingsBytes(Album.defaultSettings())[13], 0, 'default: byte 13 = 0');
  eq(Album.settingsCrc(Album.defaultSettings()), 0x7EE7,
     'S10 non cambia il CRC dei default (0x7EE7): nessuna sync inutile dopo l\'aggiornamento');
  for (i = 0; i <= 6; i++) {                       /* S11/D39: 5 = es, 6 = pt */
    sL = Album.normalizeSettings({ lang: i }, sFill);
    bL = Album.settingsBytes(sL);
    eq(bL.length, 20, 'lang ' + i + ': blob ancora di 20 byte');
    eq(bL[13], i, 'lang ' + i + ' → byte 13 = ' + i);
    eqJson(bL.slice(0, 13), Album.settingsBytes(sFill).slice(0, 13), 'lang ' + i + ': i primi 13 byte non si toccano');
    eqJson(bL.slice(14, 18), [0, 0, 0, 0], 'lang ' + i + ': reserved[4] a zero');
    eq(Album.normalizeSettings(JSON.parse(JSON.stringify(sL)), null).lang, i, 'lang ' + i + ': round trip JSON');
    eq(Album.settingsCrc(Album.normalizeSettings({ lang: i }, sFill)), Album.settingsCrc(sL),
       'lang ' + i + ': stesse impostazioni → stesso CRC');
    if (i > 0) { check(Album.settingsCrc(sL) !== 0x7EE7, 'lang ' + i + ' entra nel CRC (≠ 0x7EE7)'); }
  }
  check(Album.settingsCrc(Album.normalizeSettings({ lang: 2 }, sFill)) !==
        Album.settingsCrc(Album.normalizeSettings({ lang: 3 }, sFill)), 'lang diverso → CRC diverso');
  /* lang e digit_style sono byte vicini: non devono scambiarsi di posto */
  var sMix = Album.normalizeSettings({ digit_style: 1, lang: 3 }, sFill);
  eq(Album.settingsBytes(sMix)[12], 1, 'digit_style 1 + lang 3: byte 12 = 1');
  eq(Album.settingsBytes(sMix)[13], 3, 'digit_style 1 + lang 3: byte 13 = 3');
})();

/* normalizeSettings: intervalli di settings_validate() */
(function () {
  var d = Album.defaultSettings();
  eq(Album.normalizeSettings({ layout: 1 }, null).layout, 1, 'layout 1 (B) valido');
  eq(Album.normalizeSettings({ layout: 2 }, null).layout, 2, 'layout 2 (ora in basso) valido (S14/D136)');
  eq(Album.normalizeSettings({ layout: 3 }, null).layout, 0, 'layout 3 fuori intervallo → 0');
  eq(Album.normalizeSettings({ font: 3 }, null).font, 3, 'font 3 (LECO) valido');
  eq(Album.normalizeSettings({ font: 4 }, null).font, 4, 'font 4 valido (S8/D22)');
  eq(Album.normalizeSettings({ font: 5 }, null).font, 5, 'font 5 valido (S8/D22)');
  eq(Album.normalizeSettings({ font: 6 }, null).font, 0, 'font 6 fuori intervallo → 0');
  eq(Album.normalizeSettings({ digit_style: 0 }, null).digit_style, 0, 'digit_style 0 (pieno) valido');
  eq(Album.normalizeSettings({ digit_style: 3 }, null).digit_style, 3, 'digit_style 3 (pieno 3D) valido');
  eq(Album.normalizeSettings({ digit_style: 4 }, null).digit_style, 0, 'digit_style 4 fuori intervallo → 0');
  eq(Album.normalizeSettings({ digit_style: -1 }, null).digit_style, 0, 'digit_style negativo → 0');
  eq(Album.normalizeSettings({ digit_style: '2' }, null).digit_style, 2, 'digit_style "2" (stringa) accettato');
  eq(Album.normalizeSettings({}, null).digit_style, 0, 'digit_style di default = 0 (pieno)');
  eq(Album.normalizeSettings({ lang: 0 }, null).lang, 0, 'lang 0 (automatica) valido');
  eq(Album.normalizeSettings({ lang: 4 }, null).lang, 4, 'lang 4 (fr) valido');
  eq(Album.normalizeSettings({ lang: 5 }, null).lang, 5, 'lang 5 (es) valido (S11/D39)');
  eq(Album.normalizeSettings({ lang: 6 }, null).lang, 6, 'lang 6 (pt) valido (S11/D39)');
  eq(Album.normalizeSettings({ lang: 7 }, null).lang, 0, 'lang 7 fuori intervallo → 0');
  eq(Album.normalizeSettings({ lang: -1 }, null).lang, 0, 'lang negativo → 0');
  eq(Album.normalizeSettings({ lang: '3' }, null).lang, 3, 'lang "3" (stringa) accettato');
  eq(Album.normalizeSettings({ lang: 1.5 }, null).lang, 0, 'lang non intero → 0');
  eq(Album.normalizeSettings({ lang: true }, null).lang, 0, 'lang booleano → 0');
  eq(Album.normalizeSettings({ lang: null }, null).lang, 0, 'lang null → 0');
  eq(Album.normalizeSettings({}, null).lang, 0, 'lang di default = 0 (automatica)');
  eq(Album.normalizeSettings({ info_row: 16 }, null).info_row, 15, 'info_row 16 → 15');
  eq(Album.normalizeSettings({ info_row: 0 }, null).info_row, 0, 'info_row 0 valido');
  eq(Album.normalizeSettings({ interval_min: 7 }, null).interval_min, 30, 'interval_min 7 non in lista → 30');
  eq(Album.normalizeSettings({ interval_min: 0 }, null).interval_min, 0, 'interval_min 0 (mai) valido');
  eq(Album.normalizeSettings({ interval_min: 1440 }, null).interval_min, 1440, 'interval_min 1440 valido');
  eq(Album.normalizeSettings({ interval_min: 1441 }, null).interval_min, 30, 'interval_min 1441 → 30');
  /* S14/D139: 360 (ogni 6 h) e 720 (ogni 12 h) sono voci nuove della lista; 240 e 600 restano fuori */
  eq(Album.normalizeSettings({ interval_min: 360 }, null).interval_min, 360, 'interval_min 360 (6 h) valido (S14/D139)');
  eq(Album.normalizeSettings({ interval_min: 720 }, null).interval_min, 720, 'interval_min 720 (12 h) valido (S14/D139)');
  eq(Album.normalizeSettings({ interval_min: '360' }, null).interval_min, 360, 'interval_min "360" (stringa) accettato');
  eq(Album.normalizeSettings({ interval_min: 240 }, null).interval_min, 30, 'interval_min 240 non in lista → 30');
  eq(Album.normalizeSettings({ interval_min: 600 }, null).interval_min, 30, 'interval_min 600 non in lista → 30');
  eq(Album.normalizeSettings({ interval_min: '15' }, null).interval_min, 15, 'stringa numerica accettata');
  eq(Album.normalizeSettings({ layout: '1' }, null).layout, 1, 'layout "1" accettato');
  eq(Album.normalizeSettings({ layout: '' }, null).layout, 0, 'stringa vuota → default');
  eq(Album.normalizeSettings({ layout: 'x' }, null).layout, 0, 'stringa non numerica → default');
  eq(Album.normalizeSettings({ layout: 1.5 }, null).layout, 0, 'non intero → default');
  eq(Album.normalizeSettings({ layout: true }, null).layout, 0, 'booleano → default');
  eq(Album.normalizeSettings({ layout: -1 }, null).layout, 0, 'negativo → default');
  eq(Album.normalizeSettings({ layout: null }, null).layout, 0, 'null → default');
  eq(Album.normalizeSettings({}, null).shake_next, 1, 'shake_next di default = 1');
  /* merge con la base */
  var base = Album.normalizeSettings({ layout: 1, font: 2, interval_min: 60 }, null);
  var m = Album.normalizeSettings({ font: 1 }, base);
  eq(m.layout, 1, 'merge: layout dalla base');
  eq(m.font, 1, 'merge: font dal nuovo');
  eq(m.interval_min, 60, 'merge: interval_min dalla base');
  eq(Album.normalizeSettings({ layout: 9 }, base).layout, 0, 'merge: valore non valido → default del campo, non la base');
  eq(Object.keys(m).length, 12, '12 campi');
  eq(Album.SETTINGS_FIELDS.length, 12, 'SETTINGS_FIELDS: 12 campi (S8: + digit_style; S10: + lang)');
  eqJson(Album.SETTINGS_FIELDS[Album.SETTINGS_FIELDS.length - 1], ['lang', 0, 6, 0],
         'SETTINGS_FIELDS: lang in coda (0..6, default 0; S11/D39), come in page_core.js');
  /* un album salvato prima di S8 non ha digit_style: si rilegge con 0, senza sporcare il resto */
  var old8 = storedAlbum({ settings: { layout: 1, font: 2, clock_mode: 0, leading_zero: 0, text_color: 0,
                                       outline: 0, interval_min: 15, order: 0, shake_next: 1, info_row: 15 },
                           settingsSet: true }).load();
  eq(old8.data.settings.digit_style, 0, 'album pre-S8 (senza digit_style): riletto con 0');
  eq(old8.data.settings.layout, 1, 'album pre-S8: gli altri campi restano');
  eq(old8.data.settings.interval_min, 15, 'album pre-S8: interval_min resta');
  eq(old8.settingsBytes()[12], 0, 'album pre-S8: byte 12 = 0 (blob vecchio, nessuna migrazione)');
  /* stessa cosa per S10: un album salvato prima della lingua si rilegge con lang 0 = automatica */
  var old10 = storedAlbum({ settings: { layout: 1, font: 4, clock_mode: 0, leading_zero: 0, text_color: 0,
                                        outline: 0, interval_min: 15, order: 0, shake_next: 1, info_row: 15,
                                        digit_style: 2 },
                            settingsSet: true }).load();
  eq(old10.data.settings.lang, 0, 'album pre-S10 (senza lang): riletto con 0 (automatica)');
  eq(old10.data.settings.digit_style, 2, 'album pre-S10: digit_style resta');
  eq(old10.data.settings.font, 4, 'album pre-S10: font resta');
  eq(old10.settingsBytes()[13], 0, 'album pre-S10: byte 13 = 0 (blob vecchio, nessuna migrazione)');
})();

/* Contratto con l'orologio: ogni blob che album.js accetta come valido deve essere accettato anche
 * dal modello dell'orologio (shim/fakewatch.js, specchio di settings_validate() in src/c/settings.c),
 * e viceversa un blob fuori intervallo deve essere rifiutato da tutti e due. Senza questo controllo
 * la fake watch resta ferma agli intervalli pre-S8 (font <= 3, nessun controllo sul byte 12) e i test
 * del motore di sync non possono esercitare i font 4/5 ne' `digit_style` (revisione S8-stile). */
(function () {
  var FakeWatch = require('fakewatch');
  var mkeys = require('message_keys');

  function sendBlob(blob) {
    var w = new FakeWatch({}), d = {};
    d[mkeys.MSG] = FakeWatch.MSG.SETTINGS; d[mkeys.SETTINGS] = blob;
    var out = w.handle(d);
    /* FakeWatch.get: con GAL_NAMEKEYS=1 (shim/fakewatch.js) i payload verso il PKJS hanno le
     * chiavi-NOME dell'app Core Devices, qui leggo il CODE in tutte e due le forme. */
    return { code: out.length ? FakeWatch.get(out[0], 'CODE') : -1, watch: w };
  }

  var font, style, s, r;
  for (font = 0; font <= 5; font++) {
    for (style = 0; style <= 3; style++) {
      s = Album.normalizeSettings({ font: font, digit_style: style }, null);
      r = sendBlob(Album.settingsBytes(s));
      eq(r.code, FakeWatch.CODE.OK, 'fakewatch accetta font ' + font + ' + digit_style ' + style);
      eq(r.watch.settings[2], font, 'fakewatch: font ' + font + ' memorizzato nel byte 2');
      eq(r.watch.settings[12], style, 'fakewatch: digit_style ' + style + ' memorizzato nel byte 12');
      eq(r.watch.settingsCrc(), Album.settingsCrc(s),
         'CRC dell\'orologio = settingsCrc(album) con font ' + font + ' + digit_style ' + style);
    }
  }
  /* S10/D31: `lang` (byte 13) sta nei `reserved` che settings_validate() non controllava e che la
   * fake watch non controlla (shim invariato per contratto): qui si verifica solo che il blob resti
   * accettabile e che il byte 13 arrivi intero fino all'orologio, CRC compreso. */
  var lang;
  for (lang = 0; lang <= 6; lang++) {              /* S11/D39: 5 = es, 6 = pt */
    s = Album.normalizeSettings({ lang: lang }, null);
    r = sendBlob(Album.settingsBytes(s));
    eq(r.code, FakeWatch.CODE.OK, 'fakewatch accetta lang ' + lang);
    eq(r.watch.settings[13], lang, 'fakewatch: lang ' + lang + ' memorizzato nel byte 13');
    eq(r.watch.settings.length, 18, 'fakewatch: memorizza i 18 byte senza CRC anche con lang ' + lang);
    eq(r.watch.settingsCrc(), Album.settingsCrc(s), 'CRC dell\'orologio = settingsCrc(album) con lang ' + lang);
  }

  /* S14/D136: `layout` (byte 1) arriva a 2 ("ora in basso"); S14/D139: la lista degli intervalli
   * ha 360 e 720. Album e fake watch devono muoversi insieme, altrimenti la pagina manda un blob
   * che l'orologio rifiuta con BAD_FORMAT e l'utente perde le impostazioni senza capire perche'. */
  var layout, interval;
  for (layout = 0; layout <= 2; layout++) {
    s = Album.normalizeSettings({ layout: layout }, null);
    eq(s.layout, layout, 'album accetta layout ' + layout);
    r = sendBlob(Album.settingsBytes(s));
    eq(r.code, FakeWatch.CODE.OK, 'fakewatch accetta layout ' + layout + ' (S14/D136)');
    eq(r.watch.settings[1], layout, 'fakewatch: layout ' + layout + ' memorizzato nel byte 1');
    eq(r.watch.settingsCrc(), Album.settingsCrc(s), 'CRC dell\'orologio = settingsCrc(album) con layout ' + layout);
  }
  for (interval = 0; interval < Album.INTERVALS.length; interval++) {
    s = Album.normalizeSettings({ interval_min: Album.INTERVALS[interval] }, null);
    eq(s.interval_min, Album.INTERVALS[interval], 'album accetta interval_min ' + Album.INTERVALS[interval]);
    r = sendBlob(Album.settingsBytes(s));
    eq(r.code, FakeWatch.CODE.OK, 'fakewatch accetta interval_min ' + Album.INTERVALS[interval] + ' (S14/D139)');
    eq(r.watch.settings[7] | (r.watch.settings[8] << 8), Album.INTERVALS[interval],
       'fakewatch: interval_min ' + Album.INTERVALS[interval] + ' nei byte 7/8 (u16 LE)');
  }
  eqJson(Album.INTERVALS, [0, 5, 15, 30, 60, 180, 360, 720, 1440], 'album: lista degli intervalli (S14/D139)');

  /* blob grezzi fuori intervallo: il C risponde BAD_FORMAT, la fake watch deve fare altrettanto */
  var bad = Album.settingsBytes(Album.defaultSettings()); bad[12] = 4;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta digit_style 4 (blob grezzo)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[13] = 7;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta lang 7 (byte 13, S10/D31 + S11/D39: 6 = pt e\' l\'ultima)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[12] = 255;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta digit_style 255 (blob grezzo)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[2] = 6;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta font 6 (blob grezzo)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[1] = 3;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta layout 3 (S14/D136: 2 e\' l\'ultimo)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[7] = 240 & 0xFF; bad[8] = 240 >> 8;
  eq(sendBlob(bad).code, FakeWatch.CODE.BAD_FORMAT, 'fakewatch rifiuta interval_min 240 (non in lista)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[7] = 360 & 0xFF; bad[8] = 360 >> 8;
  eq(sendBlob(bad).code, FakeWatch.CODE.OK, 'fakewatch accetta interval_min 360 (blob grezzo, S14/D139)');
  bad = Album.settingsBytes(Album.defaultSettings()); bad[7] = 720 & 0xFF; bad[8] = 720 >> 8;
  eq(sendBlob(bad).code, FakeWatch.CODE.OK, 'fakewatch accetta interval_min 720 (blob grezzo, S14/D139)');
})();

/* ================================================== 3. caricamento da storage */

sec('3. caricamento (JSON ostile)');

(function () {
  var st = memStorage(), a, n;
  st.setItem(Album.KEY, '{questo non e json');
  n = LOGS.length;
  a = new Album(st, log);
  eq(a.count(), 0, 'JSON corrotto → album vuoto');
  check(logsSince(n).indexOf('non valido') >= 0, 'JSON corrotto → log ("' + logsSince(n) + '")');
  eqJson(a.state().settings, Album.defaultSettings(), 'JSON corrotto → impostazioni di default');
})();

(function () {
  var st = memStorage(), a;
  st.setItem(Album.KEY, JSON.stringify({ v: 2, photos: [rec(1, C6)] }));
  a = new Album(st, log);
  eq(a.count(), 0, 'v diverso → album vuoto');
})();

(function () {
  var st = memStorage(), a;
  st.setItem(Album.KEY, JSON.stringify({ v: 1, photos: { 0: rec(1, C6) } }));
  a = new Album(st, log);
  eq(a.count(), 0, 'photos non array → album vuoto');
  st.setItem(Album.KEY, JSON.stringify({ v: 1 }));
  eq(new Album(st, log).count(), 0, 'photos assente → album vuoto');
  st.setItem(Album.KEY, 'null');
  eq(new Album(st, log).count(), 0, 'JSON "null" → album vuoto');
  st.setItem(Album.KEY, '[1,2,3]');
  eq(new Album(st, log).count(), 0, 'JSON array → album vuoto');
  st.setItem(Album.KEY, '"stringa"');
  eq(new Album(st, log).count(), 0, 'JSON stringa → album vuoto');
})();

(function () {
  /* record foto malformati: id 0/mancante/non intero, fmts con len sbagliata o vuoti */
  var photos = [], k;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = { id: 0, fmts: { 1: { len: LEN6, crc: C6 } } };
  photos[1] = { fmts: { 1: { len: LEN6, crc: C6 } } };
  photos[2] = { id: 1.5, fmts: { 1: { len: LEN6, crc: C6 } } };
  photos[3] = { id: 3, fmts: { 1: { len: 99, crc: C6 } } };
  photos[4] = { id: 4, fmts: {} };
  photos[5] = { id: 5 };
  photos[6] = 'boh';
  photos[7] = { id: 7, fmts: { 1: { len: LEN6 } } };                       /* crc mancante */
  photos[8] = { id: 8, fmts: { 1: { len: LEN6, crc: C6 }, 2: { len: 7, crc: 1 } } };  /* solo fmt 1 valido */
  photos[9] = { id: 9, name: 12, thumb: 34, fmts: { 2: { len: LEN1, crc: -1 } } };
  var s = storedAlbum({ photos: photos, order: [0, 1, 8, 9] });
  var a = s.load();
  eq(a.count(), 2, 'solo gli slot 8 e 9 sopravvivono');
  eq(a.data.photos[0], null, 'id 0 → scartato');
  eq(a.data.photos[1], null, 'id mancante → scartato');
  eq(a.data.photos[2], null, 'id non intero → scartato');
  eq(a.data.photos[3], null, 'len sbagliata → scartato');
  eq(a.data.photos[4], null, 'fmts vuoto → scartato');
  eq(a.data.photos[5], null, 'fmts assente → scartato');
  eq(a.data.photos[6], null, 'record non oggetto → scartato');
  eq(a.data.photos[7], null, 'crc mancante → scartato');
  eqJson(pfmts(a, 8), { 1: { len: LEN6, crc: C6 } }, 'slot 8: solo il formato valido');
  eq(pcrc(a, 9, 2), 0xFFFFFFFF, 'crc -1 riletto come uint32');
  eq(a.data.photos[9].name, '', 'name non stringa → ""');
  eq(a.data.photos[9].thumb, undefined, 'thumb non stringa → assente');
  eqJson(a.data.order, [8, 9], 'ordine: via gli slot senza foto');
})();

(function () {
  /* order con slot vuoti, duplicati, fuori range: _fixOrder corregge e (da specifica) marca orderDirty */
  var photos = [], k;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = rec(1, C6); photos[3] = rec(2, C6);

  var a = storedAlbum({ photos: photos, order: [5, 0, 3] }).load();
  eqJson(a.data.order, [0, 3], 'order con slot vuoto → filtrato');
  bug('B', a.data.orderDirty === true, 'order con slot vuoto corretto al caricamento → orderDirty');

  a = storedAlbum({ photos: photos, order: [0, 0, 3, 3] }).load();
  eqJson(a.data.order, [0, 3], 'order con duplicati → deduplicato');
  bug('B', a.data.orderDirty === true, 'order con duplicati corretto al caricamento → orderDirty');

  a = storedAlbum({ photos: photos, order: [12, -1, 0, 3, '3', 1.5] }).load();
  eqJson(a.data.order, [0, 3], 'order con valori fuori range → filtrato');
  bug('B', a.data.orderDirty === true, 'order fuori range corretto al caricamento → orderDirty');

  a = storedAlbum({ photos: photos, order: [3] }).load();
  eqJson(a.data.order, [3, 0], 'slot mancante dall\'ordine → accodato');
  eq(a.data.orderDirty, true, 'slot accodato → orderDirty');

  a = storedAlbum({ photos: photos, order: [3, 0] }).load();
  eqJson(a.data.order, [3, 0], 'ordine già coerente → invariato');
  eq(a.data.orderDirty, false, 'ordine già coerente → orderDirty invariato');

  a = storedAlbum({ photos: photos, order: [3, 0], orderDirty: true }).load();
  eq(a.data.orderDirty, true, 'orderDirty salvato viene conservato');

  a = storedAlbum({ photos: photos, order: 'ciao' }).load();
  eqJson(a.data.order, [0, 3], 'order non array → ricostruito');
  a = storedAlbum({ photos: photos }).load();
  eqJson(a.data.order, [0, 3], 'order assente → ricostruito');
})();

(function () {
  /* deleted non validi + deleted che si sovrappone alle foto */
  var photos = [], k;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = rec(1, C6);
  var a = storedAlbum({ photos: photos, order: [0], deleted: [1, '2', 12, -1, 1, 3.5, null, 4] }).load();
  eqJson(a.data.deleted, [1, 4], 'deleted: solo gli slot validi, senza duplicati');

  a = storedAlbum({ photos: photos, order: [0], deleted: [0] }).load();
  bug('C', a.data.deleted.indexOf(0) < 0,
      'uno slot con foto non può restare fra le eliminazioni pendenti dopo il caricamento');
  var p = a.plan(hello({ valid: [[0, C6]], settingsCrc: a.settingsCrc() }));
  bug('C', !(p.order && p.order.indexOf(0) >= 0 && p.deletes.indexOf(0) >= 0),
      'lo stesso slot non può stare sia in ALBUM_ORDER sia fra le ALBUM_DELETE');
})();

(function () {
  var photos = [], k;
  for (k = 0; k < 12; k++) { photos.push(null); }
  eq(storedAlbum({ photos: photos, watch: 42 }).load().data.watch, null, 'watch numero → null');
  eq(storedAlbum({ photos: photos, watch: 'x' }).load().data.watch, null, 'watch stringa → null');
  eq(storedAlbum({ photos: photos, watch: null }).load().data.watch, null, 'watch null → null');
  eq(storedAlbum({ photos: photos, watch: { a: 1 } }).load().data.watch, null, 'watch dentro l\'album ignorato (vive nella chiave galleria.v1.watch, S5b)');
  (function () {
    var f2 = storedAlbum({ photos: photos });
    f2.st.setItem('galleria.v1.watch', JSON.stringify({ at: 1, format: 1, slots: [] }));
    eq(f2.load().data.watch.format, 1, 'watch riletto dalla chiave separata');
    f2.st.setItem('galleria.v1.watch', '{corrotto');
    eq(f2.load().data.watch, null, 'watch corrotto → null');
  })();
  eq(storedAlbum({ photos: photos, settings: 'x' }).load().data.settings.interval_min, 30,
     'settings non oggetto → default');
  eq(storedAlbum({ photos: photos, orderDirty: 'sì' }).load().data.orderDirty, true, 'orderDirty coercizzato');
})();

(function () {
  /* getItem che ritorna undefined invece di null (WebView): niente log, album vuoto */
  var st = memStorage({ undefinedOnMiss: true }), n = LOGS.length, a = new Album(st, log);
  eq(a.count(), 0, 'getItem undefined → album vuoto');
  eq(logsSince(n), '', 'getItem undefined → nessun log di album corrotto');
  eq(a.getPayload(0, 1), null, 'getPayload con getItem undefined → null');
  eq(a.hasPayload(0, 1), false, 'hasPayload con getItem undefined → false');
})();

(function () {
  /* storage che lancia in lettura */
  var st = {
    getItem: function () { throw new Error('SecurityError'); },
    setItem: function () {},
    removeItem: function () {}
  };
  var a = new Album(st, log);
  eq(a.count(), 0, 'getItem che lancia → album vuoto, nessuna eccezione');
  eq(a.getPayload(0, 1), null, 'getPayload con getItem che lancia → null');
  eq(a.hasPayload(3, 2), false, 'hasPayload con getItem che lancia → false');
})();

(function () {
  /* payload vuoto o non stringa in localStorage */
  var f = freshAlbum(), st = f.st;
  st.setItem(PKEY(0, 1), '');
  eq(f.a.getPayload(0, 1), null, 'payload stringa vuota → null');
  eq(f.a.hasPayload(0, 1), false, 'payload stringa vuota → hasPayload false');
})();

/* ================================================ 4. applyPayload — delta */

sec('4. applyPayload (delta)');

function entry(slot, id, fmt, over) {
  var e = { slot: slot, photo_id: id, fmt: fmt,
            len: (fmt === 1) ? LEN6 : LEN1,
            crc: (fmt === 1) ? C6 : C1,
            data: (fmt === 1) ? R6 : R1 };
  for (var k in over) { if (Object.prototype.hasOwnProperty.call(over, k)) { e[k] = over[k]; } }
  return e;
}

/* La stessa voce con la "foto B": payload valido a CRC diverso (sostituzione o ri-ritaglio). */
function entryB(slot, id, fmt, over) {
  var e = entry(slot, id, fmt, { crc: (fmt === 1) ? C6b : C1b, data: (fmt === 1) ? R6b : R1b });
  for (var k in over) { if (Object.prototype.hasOwnProperty.call(over, k)) { e[k] = over[k]; } }
  return e;
}

(function () {
  /* voce valida: foto registrata, payload salvato, added, ordine accodato, orderDirty */
  var f = freshAlbum(), a = f.a, st = f.st;
  var r = a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1, { name: 'foto A' })] }, {});
  eq(r.ok, true, 'esito ok');
  eq(r.changed, true, 'changed');
  eqJson(r.added, [2], 'added = [2]');
  eqJson(r.updated, [], 'updated vuoto');
  eqJson(r.deleted, [], 'deleted vuoto');
  eqJson(r.errors, [], 'nessun errore');
  eq(a.count(), 1, 'una foto');
  eq(pid(a, 2), 0x1234, 'photo_id registrato');
  eq(a.data.photos[2].name, 'foto A', 'name registrato');
  eqJson(pfmts(a, 2), { 1: { len: LEN6, crc: C6 } }, 'fmts registrati');
  eq(st.mem[PKEY(2, 1)], R6, 'payload in galleria.v1.p2.1');
  eq(a.hasPayload(2, 1), true, 'hasPayload');
  eq(a.hasPayload(2, 2), false, 'nessun payload per l\'altro formato');
  eqJson(a.data.order, [2], 'slot accodato all\'ordine');
  eq(a.data.orderDirty, true, 'orderDirty');
  eq(st.writesOf(Album.KEY), 1, 'una sola scrittura del JSON dell\'album per applyPayload');
  eq(st.writesOf(PKEY(2, 1)), 1, 'una sola scrittura del payload');
  /* seconda foto: accodata */
  a.applyPayload({ v: 1, photos: [entry(0, 0x5678, 1)] }, {});
  eqJson(a.data.order, [2, 0], 'seconda foto accodata in fondo');
  eq(a.data.photos[2].name, 'foto A', 'la prima foto non è toccata');

  /* idempotenza: stesso payload due volte */
  var setsBefore = st.sets, r2 = a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1, { name: 'foto A' })] }, {});
  eq(r2.ok, true, 'idempotente: ok');
  eq(r2.changed, false, 'idempotente: changed false');
  eqJson(r2.added, [], 'idempotente: nessun added');
  eqJson(r2.updated, [], 'idempotente: nessun updated');
  eqJson(r2.errors, [], 'idempotente: nessun errore');
  eq(st.writesOf(PKEY(2, 1)), 1, 'idempotente: nessuna riscrittura del payload');
  eq(st.sets - setsBefore, 1, 'idempotente: solo il JSON dell\'album viene riscritto');
  eqJson(a.data.order, [2, 0], 'idempotente: ordine invariato');

  /* stesso id, crc diverso → updated, payload sostituito */
  var bad = corruptB64(R6), badCrc = crcm.crc32(b64.decode(bad));
  var r3 = a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1, { crc: badCrc, data: bad })] }, {});
  eq(r3.changed, true, 'stesso id crc diverso: changed');
  eqJson(r3.updated, [2], 'stesso id crc diverso: updated');
  eqJson(r3.added, [], 'stesso id crc diverso: non added');
  eq(pid(a, 2), 0x1234, 'stesso id conservato');
  eq(a.data.photos[2].crc, undefined, 'il crc sta dentro fmts');
  eq(pcrc(a, 2, 1), badCrc, 'crc aggiornato');
  eq(st.mem[PKEY(2, 1)], bad, 'payload sostituito');
  eqJson(a.data.order, [2, 0], 'aggiornamento: ordine invariato');
})();

(function () {
  /* id diverso nello stesso slot: foto nuova, via il payload dell'ALTRO formato */
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(1, 0xAAAA, 1), entry(1, 0xAAAA, 2)] }, {});
  eq(a.hasPayload(1, 1) && a.hasPayload(1, 2), true, 'due formati presenti');
  eqJson(pfmts(a, 1), { 1: { len: LEN6, crc: C6 }, 2: { len: LEN1, crc: C1 } },
         'due voci (fmt 1 e 2) stesso slot stesso id → entrambi i formati');
  var r = a.applyPayload({ v: 1, photos: [entry(1, 0xBBBB, 1)] }, {});
  eqJson(r.added, [1], 'id diverso → added');
  eq(pid(a, 1), 0xBBBB, 'nuovo id nello slot');
  eqJson(pfmts(a, 1), { 1: { len: LEN6, crc: C6 } }, 'solo il formato ricevuto');
  eq(a.hasPayload(1, 2), false, 'payload dell\'altro formato rimosso');
  eq(st.has(PKEY(1, 2)), false, 'chiave dell\'altro formato sparita dallo storage');
  eq(a.hasPayload(1, 1), true, 'payload del formato ricevuto presente');
})();

(function () {
  /* photo_id 0 o assente: generato ≠ 0 e uguale per le due voci dello stesso slot */
  var f = freshAlbum(), a = f.a;
  var r = a.applyPayload({ v: 1, photos: [entry(4, 0, 1), entry(4, undefined, 2)] }, {});
  eqJson(r.errors, [], 'photo_id assente: nessun errore');
  var id = pid(a, 4);
  check(id !== 0 && id === (id >>> 0) && Math.floor(id) === id, 'photo_id generato ≠ 0 e uint32 (' + id + ')');
  eqJson(pfmts(a, 4), { 1: { len: LEN6, crc: C6 }, 2: { len: LEN1, crc: C1 } },
         'stesso id generato per le due voci → entrambi i formati nello stesso record');
  eq(a.count(), 1, 'una sola foto');
  /* slot diversi → id diversi (nessuna condivisione) */
  var f2 = freshAlbum();
  f2.a.applyPayload({ v: 1, photos: [entry(0, 0, 1), entry(1, 0, 1)] }, {});
  check(pid(f2.a, 0) !== pid(f2.a, 1) ||
        pid(f2.a, 0) !== 0, 'id generati per slot diversi');
})();

(function () {
  /* voci non valide: errors, nessuna modifica, nessun payload scritto */
  var f = freshAlbum(), a = f.a, st = f.st, i, snap, keys, r;
  a.applyPayload({ v: 1, photos: [entry(1, 0x1111, 1)] }, {});
  var casi = [
    ['slot 12', entry(12, 1, 1)],
    ['slot -1', entry(-1, 1, 1)],
    ['slot "3"', entry('3', 1, 1)],
    ['slot 1.5', entry(1.5, 1, 1)],
    ['slot assente', entry(undefined, 1, 1)],
    ['fmt 99', entry(5, 1, 1, { fmt: 99 })],                    /* S21: 3 e' diventato un formato vero (raw6r) */
    ['fmt 0', entry(5, 1, 1, { fmt: 0 })],
    ['fmt "1"', entry(5, 1, 1, { fmt: '1' })],
    ['len sbagliata', entry(5, 1, 1, { len: 34199 })],
    ['len del formato sbagliato', entry(5, 1, 1, { len: LEN1 })],
    ['len stringa', entry(5, 1, 1, { len: '34200' })],
    ['crc mancante', entry(5, 1, 1, { crc: undefined })],
    ['crc stringa', entry(5, 1, 1, { crc: '' + C6 })],
    ['data troppo corta', entry(5, 1, 1, { data: R1 })],
    ['data con crc sbagliato', entry(5, 1, 1, { crc: (C6 ^ 1) >>> 0 })],
    ['data base64 non valida', entry(5, 1, 1, { data: R6.substring(0, 100) + '!!!' })],
    ['voce null', null],
    ['voce numero', 7],
    ['voce stringa', 'x'],
    ['sovrascrittura di uno slot pieno con crc sbagliato', entry(1, 0x2222, 1, { crc: (C6 ^ 0xFF) >>> 0 })]
  ];
  snap = JSON.stringify(a.state());
  keys = st.keys().join(',');
  var setsBefore = st.sets;
  for (i = 0; i < casi.length; i++) {
    r = a.applyPayload({ v: 1, photos: [casi[i][1]] }, {});
    check(r.errors.length === 1, casi[i][0] + ': un errore (' + JSON.stringify(r.errors) + ')');
    eq(r.changed, false, casi[i][0] + ': nessuna modifica');
    eq(r.ok, true, casi[i][0] + ': ok resta true (il JSON si salva)');
  }
  eq(JSON.stringify(a.state()), snap, 'voci non valide: stato invariato');
  eq(st.keys().join(','), keys, 'voci non valide: nessuna chiave nuova nello storage');
  eq(st.sets - setsBefore, casi.length, 'voci non valide: solo il JSON dell\'album viene riscritto');
  /* più voci: quella buona passa, quelle rotte no */
  r = a.applyPayload({ v: 1, photos: [entry(99, 1, 1), entry(6, 0x3333, 1), entry(7, 1, 1, { data: 'zz' })] }, {});
  eq(r.errors.length, 2, 'due voci rotte su tre');
  eqJson(r.added, [6], 'la voce buona passa lo stesso');
})();

(function () {
  /* crc negativo (int32 dal JS) accettato come uint32 */
  var f = freshAlbum(), a = f.a;
  var r = a.applyPayload({ v: 1, photos: [entry(0, 0x9999, 1, { crc: fixture.raw6.crc })] }, {});
  eqJson(r.errors, [], 'crc negativo: nessun errore');
  eq(pcrc(a, 0, 1), C6, 'crc negativo memorizzato come uint32');
  /* anche photo_id negativo */
  r = a.applyPayload({ v: 1, photos: [entry(1, -2, 1)] }, {});
  eq(pid(a, 1), 0xFFFFFFFE, 'photo_id negativo → uint32');
})();

(function () {
  /* data assente: errore senza allowUrl, solo metadati con allowUrl */
  var f = freshAlbum(), a = f.a, st = f.st;
  var e = entry(0, 0x4444, 1); delete e.data; e.url = 'http://localhost:8765/photo/0.raw6';
  var r = a.applyPayload({ v: 1, photos: [e] }, {});
  eq(r.errors.length, 1, 'senza data e senza allowUrl: errore');
  check(r.errors[0].indexOf('senza data') >= 0, 'messaggio "senza data" (' + r.errors[0] + ')');
  eq(a.count(), 0, 'senza data: nessuna foto registrata');
  r = a.applyPayload({ v: 1, photos: [e] }, { allowUrl: true });
  eqJson(r.errors, [], 'con allowUrl: nessun errore');
  eqJson(r.added, [0], 'con allowUrl: foto registrata');
  eq(a.hasPayload(0, 1), false, 'con allowUrl: nessun payload salvato');
  eq(st.has(PKEY(0, 1)), false, 'con allowUrl: nessuna chiave payload');
  eqJson(pfmts(a, 0), { 1: { len: LEN6, crc: C6 } }, 'con allowUrl: metadati completi');
  /* url non stringa → errore anche con allowUrl */
  var e2 = entry(1, 5, 1); delete e2.data; e2.url = 42;
  eq(a.applyPayload({ v: 1, photos: [e2] }, { allowUrl: true }).errors.length, 1, 'url non stringa → errore');
  /* data vuota → come assente */
  var e3 = entry(2, 6, 1, { data: '' });
  eq(a.applyPayload({ v: 1, photos: [e3] }, {}).errors.length, 1, 'data stringa vuota → errore');
})();

(function () {
  /* deleted */
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2), entry(3, 2, 1)] }, {});
  eqJson(a.data.order, [0, 3], 'ordine iniziale');
  var r = a.applyPayload({ v: 1, deleted: [0] }, {});
  eq(r.changed, true, 'delete: changed');
  eqJson(r.deleted, [0], 'delete: res.deleted');
  eq(a.data.photos[0], null, 'delete: slot svuotato');
  eq(st.has(PKEY(0, 1)), false, 'delete: payload fmt 1 rimosso');
  eq(st.has(PKEY(0, 2)), false, 'delete: payload fmt 2 rimosso');
  eqJson(a.data.deleted, [0], 'delete: slot fra le eliminazioni pendenti');
  eqJson(a.data.order, [3], 'delete: slot fuori dall\'ordine');
  eq(a.data.orderDirty, true, 'delete: orderDirty');
  /* delete di uno slot già vuoto: comunque in deleted (foto estranee, S6) */
  var r2 = a.applyPayload({ v: 1, deleted: [9] }, {});
  eqJson(r2.deleted, [], 'delete di slot vuoto: res.deleted vuoto');
  eq(r2.changed, true, 'delete di slot vuoto: changed (la lista è cambiata)');
  eqJson(a.data.deleted, [0, 9], 'delete di slot vuoto: comunque fra le eliminazioni pendenti');
  /* ripetuto: nessun cambiamento */
  eq(a.applyPayload({ v: 1, deleted: [9] }, {}).changed, false, 'delete ripetuto: nessun cambiamento');
  /* valori non validi ignorati */
  a.applyPayload({ v: 1, deleted: [12, -1, '2', 1.5] }, {});
  eqJson(a.data.deleted, [0, 9], 'delete: valori non validi ignorati');
  /* uno slot in deleted che torna a riempirsi in un payload SUCCESSIVO esce da deleted */
  a.applyPayload({ v: 1, photos: [entry(9, 77, 1)] }, {});
  eqJson(a.data.deleted, [0], 'slot riempito da un payload successivo: fuori da deleted');
  eq(pid(a, 9), 77, 'la foto è al suo posto');
})();

(function () {
  /* BUG A: lo stesso payload elimina e riempie lo stesso slot */
  var f = freshAlbum(), a = f.a;
  var r = a.applyPayload({ v: 1, deleted: [8], photos: [entry(8, 0x8888, 1)] }, {});
  bug('A', a.data.photos[8] !== null && a.data.photos[8] !== undefined,
      'slot eliminato e riempito nello stesso payload: la foto nuova deve restare');
  bug('A', a.data.deleted.indexOf(8) < 0,
      'slot riempito dallo stesso payload: non deve restare fra le eliminazioni pendenti');
  /* stesso caso con lo slot già pieno prima */
  var f2 = freshAlbum(), a2 = f2.a;
  a2.applyPayload({ v: 1, photos: [entry(8, 0x1000, 1)] }, {});
  a2.applyPayload({ v: 1, deleted: [8], photos: [entry(8, 0x2000, 1)] }, {});
  bug('A', pid(a2, 8) === 0x2000,
      'sostituzione con delete nello stesso payload: resta la foto nuova');
})();

(function () {
  /* order */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(3, 2, 1), entry(5, 3, 1)] }, {});
  eqJson(a.data.order, [0, 3, 5], 'ordine di arrivo');
  var r = a.applyPayload({ v: 1, order: [5, 0, 3] }, {});
  eqJson(a.data.order, [5, 0, 3], 'order esplicito applicato');
  eq(r.changed, true, 'order nuovo: changed');
  eq(a.data.orderDirty, true, 'order nuovo: orderDirty');
  /* order uguale → orderDirty invariato */
  ackOrder(a, [[0, C6], [3, C6], [5, C6]]);
  eq(a.data.orderDirty, false, 'ordine arrivato all\'orologio: orderDirty spento');
  var r2 = a.applyPayload({ v: 1, order: [5, 0, 3] }, {});
  eq(r2.changed, false, 'order uguale: nessun cambiamento');
  eq(a.data.orderDirty, false, 'order uguale: orderDirty invariato');
  /* slot sconosciuti/duplicati/fuori range → filtrati, i mancanti accodati */
  var r3 = a.applyPayload({ v: 1, order: [7, 3, 3, 12, -1, 'x'] }, {});
  eqJson(a.data.order, [3, 0, 5], 'order filtrato (7 vuoto, duplicati e fuori range via) + mancanti accodati');
  eq(a.data.orderDirty, true, 'order corretto: orderDirty');
  /* order vuoto → tutti gli slot accodati nell'ordine naturale */
  a.applyPayload({ v: 1, order: [] }, {});
  eqJson(a.data.order, [0, 3, 5], 'order vuoto → ordine naturale');
  /* order assente → invariato */
  ackOrder(a, [[0, C6], [3, C6], [5, C6]]);
  var r4 = a.applyPayload({ v: 1 }, {});
  eqJson(a.data.order, [0, 3, 5], 'order assente → invariato');
  eq(a.data.orderDirty, false, 'order assente → orderDirty invariato');
})();

(function () {
  /* settings */
  var f = freshAlbum(), a = f.a;
  var r = a.applyPayload({ v: 1, settings: { layout: 1, font: 2 } }, {});
  eq(r.changed, true, 'settings: changed');
  eq(a.data.settings.layout, 1, 'settings: layout applicato');
  eq(a.data.settings.font, 2, 'settings: font applicato');
  eq(a.data.settings.interval_min, 30, 'settings: campo non citato resta al default');
  /* merge con i correnti */
  a.applyPayload({ v: 1, settings: { interval_min: 60 } }, {});
  eq(a.data.settings.layout, 1, 'settings parziali: merge con i correnti');
  eq(a.data.settings.interval_min, 60, 'settings parziali: campo nuovo');
  /* fuori intervallo → default del campo (non il valore corrente) */
  a.applyPayload({ v: 1, settings: { layout: 9 } }, {});
  eq(a.data.settings.layout, 0, 'settings fuori intervallo → default del campo');
  eq(a.data.settings.interval_min, 60, 'settings fuori intervallo: gli altri campi restano');
  /* interval_min non in lista → 30 */
  a.applyPayload({ v: 1, settings: { interval_min: 45 } }, {});
  eq(a.data.settings.interval_min, 30, 'interval_min 45 non in lista → 30');
  /* S14/D139: dal payload della pagina arrivano anche 360 e 720 */
  a.applyPayload({ v: 1, settings: { interval_min: 360 } }, {});
  eq(a.data.settings.interval_min, 360, 'payload: interval_min 360 (6 h) accettato');
  a.applyPayload({ v: 1, settings: { interval_min: 720 } }, {});
  eq(a.data.settings.interval_min, 720, 'payload: interval_min 720 (12 h) accettato');
  /* S14/D136: layout 2 dal payload */
  a.applyPayload({ v: 1, settings: { layout: 2 } }, {});
  eq(a.data.settings.layout, 2, 'payload: layout 2 (ora in basso) accettato');
  /* ripristino dello stato per i controlli che seguono */
  a.applyPayload({ v: 1, settings: { layout: 0, interval_min: 60 } }, {});
  /* stringhe numeriche */
  a.applyPayload({ v: 1, settings: { font: '3', interval_min: '180' } }, {});
  eq(a.data.settings.font, 3, 'settings: stringa numerica accettata');
  eq(a.data.settings.interval_min, 180, 'settings: interval_min "180"');
  /* uguali → changed false */
  var r2 = a.applyPayload({ v: 1, settings: { font: 3, interval_min: 180 } }, {});
  eq(r2.changed, false, 'settings uguali: changed false');
  /* settings non oggetto → ignorate */
  var before = JSON.stringify(a.data.settings);
  a.applyPayload({ v: 1, settings: 'x' }, {});
  eq(JSON.stringify(a.data.settings), before, 'settings non oggetto: ignorate');
  a.applyPayload({ v: 1, settings: null }, {});
  eq(JSON.stringify(a.data.settings), before, 'settings null: ignorate');
})();

(function () {
  /* payload non valido */
  var f = freshAlbum(), a = f.a, snap;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1)] }, {});
  snap = JSON.stringify(a.state());
  [null, undefined, {}, { v: 2 }, { v: '1' }, [], 'x', 42].forEach(function (p) {
    var r = a.applyPayload(p, {});
    eq(r.ok, false, 'payload ' + fmt(p) + ': ok false');
    eq(r.changed, false, 'payload ' + fmt(p) + ': nessuna modifica');
    eq(r.errors.length, 1, 'payload ' + fmt(p) + ': un errore');
  });
  eq(JSON.stringify(a.state()), snap, 'payload non validi: stato invariato');
  /* photos non array e deleted non array non fanno danni */
  eq(a.applyPayload({ v: 1, photos: 'ciao' }, {}).errors.length, 1, 'photos stringa: UN errore (non uno per carattere, S5b)');
  eq(a.applyPayload({ v: 1, photos: {} }, {}).errors.length, 1, 'photos oggetto: un errore, nessun danno');
  eq(a.applyPayload({ v: 1, deleted: 'x', order: 'y' }, {}).errors.length, 0, 'deleted/order non array: ignorati');
  (function () {
    /* 37 voci: solo le prime 36 vengono lette (una per formato × 12 slot, S21: tre formati) + un errore (album a parte) */
    var f3 = freshAlbum(), a3 = f3.a, many = [], k;
    for (k = 0; k < 37; k++) { many.push(entry(k % 12, 0x9000 + (k % 12), (k < 12) ? 1 : 2)); }
    var rr = a3.applyPayload({ v: 1, photos: many }, {});
    check(rr.errors.length >= 1 && /al piu' 36/.test(rr.errors.join(' ')), 'oltre 36 voci: errore esplicito');
    eq(a3.count(), 12, '12 foto registrate dalle prime 36 voci');
  })();
  (function () {
    /* data con lunghezza sbagliata non viene nemmeno decodificata */
    var f3 = freshAlbum(), a3 = f3.a;
    var rr = a3.applyPayload({ v: 1, photos: [entry(1, 0x9999, 1, { data: R6 + 'AAAAAAAAAAAAAAAA' })] }, {});
    check(rr.errors.length === 1 && /caratteri/.test(rr.errors[0]), 'data troppo lunga: errore di lunghezza prima della decodifica');
    var rr2 = a3.applyPayload({ v: 1, photos: [entry(1, 0x9999, 1, { data: R6.slice(0, 100) })] }, {});
    check(rr2.errors.length === 1 && /caratteri/.test(rr2.errors[0]), 'data troppo corta: errore di lunghezza');
    eq(a3.count(), 0, 'nessuna foto registrata');
  })();
  (function () {
    /* thumb oltre 6.000 caratteri: scartata, la foto resta */
    var f3 = freshAlbum(), a3 = f3.a, big = new Array(6002).join('x');
    var rr = a3.applyPayload({ v: 1, photos: [entry(2, 0x9998, 1, { thumb: big })] }, {});
    eq(rr.errors.length, 0, 'thumb enorme: nessun errore');
    eq(a3.data.photos[2].thumb, undefined, 'thumb enorme scartata');
    a3.applyPayload({ v: 1, photos: [entry(2, 0x9998, 1, { thumb: 'data:image/png;base64,AAAA' })] }, {});
    eq(a3.data.photos[2].thumb, 'data:image/png;base64,AAAA', 'thumb piccola conservata');
  })();
  eq(a.applyPayload({ v: 1, deleted: 5 }, {}).changed, false, 'deleted numero: ignorato');
  eq(a.count(), 1, 'la foto è ancora lì');
})();

/* ================================================= 5. applyPayload — full */

sec('5. applyPayload (full: stato completo)');

(function () {
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2), entry(3, 2, 1), entry(7, 3, 1)] }, {});
  eq(a.count(), 3, 'tre foto prima del payload completo');
  /* stato completo che elenca solo lo slot 3 (idempotente) e ne aggiunge uno nuovo */
  var r = a.applyPayload({ v: 1, photos: [entry(3, 2, 1), entry(5, 4, 1)] }, { full: true });
  eq(a.count(), 2, 'full: restano solo gli slot elencati');
  eq(pid(a, 3), 2, 'full: lo slot elencato e invariato è conservato');
  eq(pid(a, 5), 4, 'full: lo slot nuovo è aggiunto');
  eq(a.data.photos[0], null, 'full: slot 0 non elencato → eliminato');
  eq(a.data.photos[7], null, 'full: slot 7 non elencato → eliminato');
  eq(st.has(PKEY(0, 1)) || st.has(PKEY(0, 2)) || st.has(PKEY(7, 1)), false,
     'full: payload degli slot eliminati rimossi');
  eqJson(r.deleted.slice().sort(), [0, 7], 'full: res.deleted');
  eqJson(a.data.deleted.slice().sort(), [0, 7], 'full: eliminazioni pendenti da confermare all\'orologio');
  eqJson(a.data.order, [3, 5], 'full: ordine ripulito');
  eq(a.data.orderDirty, true, 'full: orderDirty');
  /* payload completo senza foto: album svuotato */
  var r2 = a.applyPayload({ v: 1, photos: [] }, { full: true });
  eq(a.count(), 0, 'full senza foto: album svuotato');
  eqJson(a.data.deleted.slice().sort(), [0, 3, 5, 7], 'full senza foto: tutti in deleted');
  eqJson(a.data.order, [], 'full senza foto: ordine vuoto');
  /* full senza il campo photos: nessuna foto elencata → svuota comunque */
  var f2 = freshAlbum();
  f2.a.applyPayload({ v: 1, photos: [entry(1, 9, 1)] }, {});
  f2.a.applyPayload({ v: 1 }, { full: true });
  eq(f2.a.count(), 0, 'full senza campo photos: album svuotato');
  /* delta: gli slot non elencati NON si toccano */
  var f3 = freshAlbum();
  f3.a.applyPayload({ v: 1, photos: [entry(1, 9, 1), entry(2, 10, 1)] }, {});
  f3.a.applyPayload({ v: 1, photos: [entry(1, 9, 1)] }, {});
  eq(f3.a.count(), 2, 'delta: gli slot non elencati restano');
})();

(function () {
  /* full con una voce rotta: lo slot è comunque "elencato" e la foto locale non viene buttata
   * (la lettura prudente della specifica: un errore di trasferimento non deve cancellare nulla) */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(2, 5, 1)] }, {});
  var r = a.applyPayload({ v: 1, photos: [entry(2, 6, 1, { crc: (C6 ^ 3) >>> 0 })] }, { full: true });
  eq(r.errors.length, 1, 'full con voce rotta: errore');
  eq(a.count(), 1, 'full con voce rotta: la foto locale resta');
  eq(pid(a, 2), 5, 'full con voce rotta: metadati invariati');
  eqJson(a.data.deleted, [], 'full con voce rotta: nessuna eliminazione');
})();

/* ---- F10 (revisione post code-review): in `full` le eliminazioni implicite si fanno solo se OGNI
 * voce era identificabile; una voce rotta con slot valido conta come "elencata" (foto e payload
 * locali conservati, nessuna eliminazione nemmeno esplicita). ---- */

/* album con tre foto (slot 0 in due formati, 3, 7) */
function threePhotos(st) {
  var a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2), entry(3, 2, 1), entry(7, 3, 1)] }, {});
  if (a.count() !== 3) { throw new Error('threePhotos: seed fallito'); }
  return a;
}

(function () {
  /* photos non array ({}, stringa, numero): nessuna eliminazione, due errori, il piano non manda ALBUM_DELETE */
  [{}, 'abc', 5].forEach(function (bad) {
    var st = memStorage(), a = threePhotos(st), what = 'full photos ' + fmt(bad);
    var r = a.applyPayload({ v: 1, photos: bad }, { full: true });
    eq(r.ok, true, what + ': ok (album salvato)');
    eq(r.changed, false, what + ': nessuna modifica');
    eq(a.count(), 3, what + ': nessuna foto eliminata');
    eqJson(r.deleted, [], what + ': res.deleted vuoto');
    eqJson(a.data.deleted, [], what + ': nessuna eliminazione pendente');
    check(hasErr(r, 'photos non e\' un array'), what + ': errore "photos non e\' un array"');
    check(hasErr(r, SKIPPED), what + ': errore "eliminazioni implicite saltate"');
    eq(r.errors.length, 2, what + ': esattamente due errori');
    eqJson(a.data.order, [0, 3, 7], what + ': ordine invariato');
    var p = a.plan(hello({ valid: [[0, C6], [3, C6], [7, C6]], settingsCrc: a.settingsCrc() }));
    eqJson(p.deletes, [], what + ': plan.deletes vuoto');
    eqJson(planSlots(p), [], what + ': nessuna foto da mandare');
  });
})();

(function () {
  /* voce dello slot 3 rotta per ciascun gate (prima e dopo la decodifica): slot elencato → foto 3
   * (id, crc e payload) e slot 0/7 conservati, nessun errore "saltate", nessuna eliminazione */
  var broken = [
    ['fmt 99',          { slot: 3, photo_id: 2, fmt: 99, len: LEN6, crc: C6, data: R6 }, /foto 1: fmt 99 non valido/],
    ['len 34199',       entry(3, 2, 1, { len: 34199 }),                                /slot 3: len 34199 non valida/],
    ['crc mancante',    { slot: 3, photo_id: 2, fmt: 1, len: LEN6, data: R6 },         /slot 3: crc mancante/],
    ['data corta',      entry(3, 2, 1, { data: R6.slice(0, 100) }),                    /slot 3 fmt 1: data di 100 caratteri/],
    ['base64 corrotto', entry(3, 2, 1, { data: corruptB64(R6) }),                      /slot 3 fmt 1: crc 0x/],
    ['senza data',      { slot: 3, photo_id: 2, fmt: 1, len: LEN6, crc: C6 },          /slot 3 fmt 1: senza data/]
  ];
  broken.forEach(function (c) {
    var st = memStorage(), a = threePhotos(st), what = 'full voce rotta (' + c[0] + ')';
    var r = a.applyPayload({ v: 1, photos: [entry(0, 1, 1), c[1], entry(7, 3, 1)] }, { full: true });
    eq(r.ok, true, what + ': ok');
    eq(r.changed, false, what + ': nessuna modifica');
    eq(r.errors.length, 1, what + ': un solo errore');
    check(c[2].test(r.errors[0]), what + ': errore della voce (' + r.errors[0] + ')');
    check(!hasErr(r, 'saltate'), what + ': nessun errore "saltate" (slot identificabile)');
    eq(a.count(), 3, what + ': tre foto');
    eq(pid(a, 3), 2, what + ': foto 3 conservata (id)');
    eq(pcrc(a, 3, 1), C6, what + ': foto 3 conservata (crc)');
    eq(st.mem[PKEY(3, 1)], R6, what + ': payload p3.1 intatto');
    eq(pid(a, 0), 1, what + ': slot 0 conservato');
    eq(pid(a, 7), 3, what + ': slot 7 conservato');
    eqJson(r.deleted, [], what + ': nessuna eliminazione');
    eqJson(a.data.deleted, [], what + ': nessuna eliminazione pendente');
    eqJson(a.data.order, [0, 3, 7], what + ': ordine invariato');
    var p = a.plan(hello({ valid: [[0, C6], [3, C6], [7, C6]], settingsCrc: a.settingsCrc() }));
    eqJson(p.deletes, [], what + ': plan.deletes vuoto (nessun ALBUM_DELETE)');
    eqJson(planSlots(p), [], what + ': nessuna foto da mandare');
  });
})();

(function () {
  /* voce non identificabile (null, numero, slot 12, slot 'x', slot -1): nessuna eliminazione
   * implicita degli slot 0/7 + errore della voce + "saltate" */
  var cases = [
    ['voce null',  null,               /foto 1: voce non valida/],
    ['voce 7',     7,                  /foto 1: voce non valida/],
    ['slot 12',    entry(12, 9, 1),    /foto 1: slot 12 non valido/],
    ['slot "x"',   entry('x', 9, 1),   /foto 1: slot x non valido/],
    ['slot -1',    entry(-1, 9, 1),    /foto 1: slot -1 non valido/]
  ];
  cases.forEach(function (c) {
    var st = memStorage(), a = threePhotos(st), what = 'full voce non identificabile (' + c[0] + ')';
    var r = a.applyPayload({ v: 1, photos: [entry(3, 2, 1), c[1]] }, { full: true });
    eq(r.ok, true, what + ': ok');
    eq(a.count(), 3, what + ': nessuna foto eliminata');
    eq(pid(a, 0), 1, what + ': slot 0 conservato');
    eq(pid(a, 7), 3, what + ': slot 7 conservato');
    eqJson(r.deleted, [], what + ': res.deleted vuoto');
    eqJson(a.data.deleted, [], what + ': nessuna eliminazione pendente');
    check(c[2].test(r.errors.join(';')), what + ': errore della voce (' + r.errors.join(';') + ')');
    check(hasErr(r, SKIPPED), what + ': errore "saltate"');
    eq(r.errors.length, 2, what + ': due errori');
  });
})();

(function () {
  /* 37 voci (una di troppo, solo slot 3 e 5): stato completo non affidabile → gli slot 0/7 non
   * elencati restano; le 36 voci lette si applicano (3 sostituita, 5 nuova) */
  var st = memStorage(), a = threePhotos(st), many = [], i;
  for (i = 0; i < 37; i++) {
    many.push({ slot: (i % 2) ? 5 : 3, photo_id: (i % 2) ? 105 : 103, fmt: 1, len: LEN6, crc: 1, url: 'x' });
  }
  var r = a.applyPayload({ v: 1, photos: many }, { full: true, allowUrl: true });
  eq(r.ok, true, '37 voci full: ok');
  check(hasErr(r, 'photos: 37 voci, al piu\' 36'), '37 voci full: errore "al piu\' 36"');
  check(hasErr(r, SKIPPED), '37 voci full: errore "saltate"');
  eq(r.errors.length, 2, '37 voci full: due errori');
  eq(a.count(), 4, '37 voci full: 0 e 7 conservati, 3 sostituita, 5 nuova');
  eq(pid(a, 0), 1, '37 voci full: slot 0 conservato');
  eq(pid(a, 7), 3, '37 voci full: slot 7 conservato');
  eq(pid(a, 3), 103, '37 voci full: slot 3 sostituito');
  eq(pid(a, 5), 105, '37 voci full: slot 5 nuovo');
  eqJson(r.added.slice().sort(), [3, 5], '37 voci full: added [3,5]');
  eqJson(r.deleted, [], '37 voci full: nessuna eliminazione');
  eqJson(a.data.deleted, [], '37 voci full: nessuna eliminazione pendente');
  eq(st.has(PKEY(3, 1)), false, '37 voci full: payload della vecchia 3 rimosso (voce dev senza data)');
})();

(function () {
  /* 36 voci tutte rotte ma con slot valido: elencato, niente "saltate"; oltre 36 voci rotte: fullUnsafe
   * (MAX_ERRORS=40 non è raggiungibile con 36 voci: al più 37 errori prima delle eliminazioni) */
  var st = memStorage(), a = threePhotos(st), many = [], i;
  for (i = 0; i < 36; i++) { many.push(entry(3, 2, 1, { len: 1 })); }   /* 36 voci rotte con slot valido */
  var r = a.applyPayload({ v: 1, photos: many }, { full: true });
  eq(r.errors.length, 36, 'voci tutte rotte: 36 errori');
  check(!hasErr(r, SKIPPED), 'voci tutte rotte (slot valido): slot elencato, niente "saltate"');
  eq(pid(a, 3), 2, 'voci tutte rotte (slot valido): foto 3 conservata');
  eq(st.mem[PKEY(3, 1)], R6, 'voci tutte rotte (slot valido): payload 3 intatto');
  eqJson(r.deleted.slice().sort(), [0, 7], 'voci tutte rotte (slot valido): stato completo affidabile → 0/7 non elencati eliminati');
  eq(a.count(), 1, 'voci tutte rotte (slot valido): resta la 3');
  var st2 = memStorage(), a2 = threePhotos(st2), many2 = [], j;
  for (j = 0; j < 37; j++) { many2.push({ slot: 3, fmt: 99, len: 1 }); }   /* 37 > MAX_PHOTO_ENTRIES → fullUnsafe */
  var r2 = a2.applyPayload({ v: 1, photos: many2 }, { full: true });
  eq(a2.count(), 3, '37 voci: nessuna eliminazione');
  check(hasErr(r2, SKIPPED), '37 voci: "saltate"');
})();

(function () {
  /* regressione: full valido (anche con quota su una foto nuova) → gli slot non elencati si eliminano */
  var st = memStorage({ failPattern: /\.p5\.1$/ }), a = threePhotos(st);
  var r = a.applyPayload({ v: 1, photos: [entry(3, 2, 1), entry(5, 4, 1)] }, { full: true });
  eq(r.ok, true, 'full valido + quota su slot nuovo: ok');
  check(hasErr(r, 'slot 5 fmt 1: quota, foto non registrata'), 'full valido + quota: errore quota');
  check(!hasErr(r, 'saltate'), 'full valido + quota: nessun "saltate"');
  eqJson(r.deleted.slice().sort(), [0, 7], 'full valido + quota: slot 0/7 non elencati eliminati');
  eq(a.count(), 1, 'full valido + quota: resta solo lo slot 3');
  eq(a.data.photos[5], null, 'full valido + quota: slot 5 non registrato');
  eq(st.has(PKEY(0, 1)) || st.has(PKEY(0, 2)) || st.has(PKEY(7, 1)), false, 'full valido + quota: payload 0/7 rimossi');
  eqJson(a.data.deleted.slice().sort(), [0, 7], 'full valido + quota: eliminazioni pendenti');
  /* {v:1} full senza photos → svuota (comportamento invariato) */
  var st2 = memStorage(), a2 = threePhotos(st2);
  var r2 = a2.applyPayload({ v: 1 }, { full: true });
  eq(a2.count(), 0, '{v:1} full: album svuotato');
  eqJson(r2.deleted.slice().sort(), [0, 3, 7], '{v:1} full: tutti eliminati');
  eqJson(r2.errors, [], '{v:1} full: nessun errore');
})();

(function () {
  /* delta: deleted [3] + voce rotta nello slot 3 → slot "elencato": non si elimina (lato prudente) */
  var st = memStorage(), a = threePhotos(st);
  var r = a.applyPayload({ v: 1, deleted: [3], photos: [{ slot: 3, photo_id: 2, fmt: 99, len: 1, crc: 1 }] }, {});
  eq(r.ok, true, 'delta voce rotta + deleted [3]: ok');
  eq(r.errors.length, 1, 'delta voce rotta + deleted [3]: un errore');
  eq(r.changed, false, 'delta voce rotta + deleted [3]: nessuna modifica');
  eqJson(r.deleted, [], 'delta voce rotta + deleted [3]: res.deleted vuoto');
  eq(pid(a, 3), 2, 'delta voce rotta + deleted [3]: foto 3 conservata');
  eq(st.has(PKEY(3, 1)), true, 'delta voce rotta + deleted [3]: payload conservato');
  eqJson(a.data.deleted, [], 'delta voce rotta + deleted [3]: nessuna eliminazione pendente');
  /* stesso caso in full con 0/7 validi: 3 resta, 0/7 restano */
  var r2 = a.applyPayload({ v: 1, deleted: [3], photos: [entry(0, 1, 1), { slot: 3, photo_id: 2, fmt: 1, len: 1, crc: 1 }, entry(7, 3, 1)] }, { full: true });
  eq(a.count(), 3, 'full voce rotta + deleted [3]: tre foto');
  eqJson(r2.deleted, [], 'full voce rotta + deleted [3]: nessuna eliminazione');
  eqJson(a.data.deleted, [], 'full voce rotta + deleted [3]: deleted vuoto');
  /* deleted [7] senza voce per 7: eliminazione esplicita ancora fatta (regressione) */
  var r3 = a.applyPayload({ v: 1, deleted: [7] }, {});
  eqJson(r3.deleted, [7], 'delta deleted [7]: eliminato');
  eq(a.data.photos[7], null, 'delta deleted [7]: slot vuoto');
  eq(st.has(PKEY(7, 1)), false, 'delta deleted [7]: payload rimosso');
})();

/* ============================================================ 6. quota */

sec('6. quota (setItem che lancia)');

(function () {
  /* il payload non si scrive: foto non registrata, album coerente */
  var st = memStorage({ failPattern: /\.p2\.1$/ }), a = new Album(st, log);
  var r = a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1)] }, {});
  eq(r.errors.length, 1, 'quota payload: un errore');
  check(r.errors[0].indexOf('quota') >= 0, 'quota payload: messaggio "quota" (' + r.errors[0] + ')');
  eq(r.changed, false, 'quota payload: nessun cambiamento registrato');
  eq(a.data.photos[2], null, 'quota payload: la foto nuova non resta a metà');
  eq(a.count(), 0, 'quota payload: album vuoto');
  eqJson(a.data.order, [], 'quota payload: ordine vuoto');
  eq(st.has(PKEY(2, 1)), false, 'quota payload: nessuna chiave scritta');
  eq(r.ok, true, 'quota payload: il JSON dell\'album è salvato lo stesso');
  /* e il JSON salvato è coerente: rileggendolo l'album è vuoto */
  var a2 = new Album(st, log);
  eq(a2.count(), 0, 'quota payload: album riletto vuoto');
  eqJson(a2.data.order, [], 'quota payload: ordine riletto vuoto');
})();

(function () {
  /* quota sul secondo formato: la foto resta con il formato riuscito */
  var st = memStorage({ failPattern: /\.p4\.2$/ }), a = new Album(st, log);
  var r = a.applyPayload({ v: 1, photos: [entry(4, 0x55, 1), entry(4, 0x55, 2)] }, {});
  eq(r.errors.length, 1, 'quota sul fmt 2: un errore');
  eq(a.count(), 1, 'quota sul fmt 2: la foto resta');
  eqJson(pfmts(a, 4), { 1: { len: LEN6, crc: C6 } }, 'quota sul fmt 2: solo il formato riuscito');
  eq(a.hasPayload(4, 1), true, 'quota sul fmt 2: il payload raw6 c\'è');
  eq(a.hasPayload(4, 2), false, 'quota sul fmt 2: il payload raw1 no');
  eqJson(a.data.order, [4], 'quota sul fmt 2: ordine coerente');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos),
     'quota sul fmt 2: album riletto identico');
})();

(function () {
  /* il JSON dell'album non si scrive (F8): la modifica è annullata per intero — RAM = disco, il
   * payload scritto viene tolto (nessun orfano), il riavvio è identico e il piano non manda la foto */
  var st = memStorage({ failPattern: ALBUM_RE });
  var a = new Album(st, log), n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entry(1, 0x77, 1)] }, {});
  eq(r.ok, false, 'quota album: ok false');
  check(hasErr(r, ROLLED_BACK), 'quota album: messaggio "album non salvato: modifiche annullate"');
  eqJson(r.errors, [ROLLED_BACK], 'quota album: è l\'unico errore');
  eq(r.changed, false, 'quota album: changed false (nulla è registrato)');
  eqJson(r.added, [], 'quota album: added vuoto');
  eqJson(r.updated, [], 'quota album: updated vuoto');
  eq(a.count(), 0, 'quota album: RAM = disco (album vuoto)');
  eq(a.data.photos[1], null, 'quota album: la foto non resta in RAM');
  eqJson(a.data.order, [], 'quota album: ordine vuoto');
  eq(st.has(Album.KEY), false, 'quota album: nessun JSON salvato');
  eq(st.has(PKEY(1, 1)), false, 'quota album: il payload scritto è stato tolto (nessun orfano)');
  eqJson(st.keys(), [], 'quota album: storage vuoto');
  var lg = logsSince(n0);
  var i1 = lg.indexOf('[album] salvataggio dell\'album fallito: ');
  var i2 = lg.indexOf('[album] album non salvato: 1 payload annullati, album riletto dal disco');
  var i3 = lg.indexOf('[album] applyPayload: ' + ROLLED_BACK);
  check(i1 >= 0 && i2 > i1 && i3 > i2, 'quota album: log in ordine (fallito → rollback → applyPayload) [' + lg + ']');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'quota album: riavvio identico alla RAM');
  /* plan() non deve lanciare nemmeno se non riesce a salvare l'album; la foto annullata non si manda */
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(planSlots(p).join(','), '', 'quota album: il piano non manda la foto annullata');
  eq(p.order, null, 'quota album: nessun ordine da mandare');
  eq(a.data.watch !== null, true, 'quota album: watch in RAM');
  /* quota liberata: lo stesso payload riapplicato riesce */
  st.failPattern = null;
  var r2 = a.applyPayload({ v: 1, photos: [entry(1, 0x77, 1)] }, {});
  eq(r2.ok && r2.changed, true, 'quota album liberata: ok e changed');
  eqJson(r2.added, [1], 'quota album liberata: added [1]');
  eq(a.count(), 1, 'quota album liberata: una foto');
  eq(st.mem[PKEY(1, 1)], R6, 'quota album liberata: payload scritto');
  eq(st.has(Album.KEY), true, 'quota album liberata: JSON salvato');
})();

(function () {
  /* storage che si riempie a metà strada (failAfter 2): la terza foto non si scrive e nemmeno il JSON
   * → tutto annullato, anche le due foto già scritte (nessun payload orfano p0.1/p1.1) */
  var st = memStorage({ failAfter: 2 }), a = new Album(st, log), n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(1, 2, 1), entry(2, 3, 1)] }, {});
  eq(st.sets, 2, 'due scritture riuscite, poi la quota (payload 3 e JSON dell\'album)');
  eq(r.errors.length, 2, 'quota a metà: due errori (payload + album non salvato)');
  eq(r.errors[0], 'slot 2 fmt 1: quota, foto non registrata', 'quota a metà: errore della terza foto');
  eq(r.errors[1], ROLLED_BACK, 'quota a metà: l\'annullamento è l\'ultimo errore');
  eq(r.ok, false, 'quota a metà: ok false');
  eq(r.changed, false, 'quota a metà: changed false');
  eqJson(r.added, [], 'quota a metà: added vuoto');
  eq(a.count(), 0, 'quota a metà: RAM = disco (nessuna foto)');
  eq(a.data.photos[2], null, 'quota a metà: la terza non è registrata');
  eqJson(a.data.order, [], 'quota a metà: ordine vuoto');
  eqJson(st.keys(), [], 'quota a metà: nessun payload orfano (p0.1/p1.1 tolti)');
  check(logsSince(n0).indexOf('[album] album non salvato: 2 payload annullati') >= 0, 'quota a metà: log del rollback (2 payload)');
  eq(new Album(st, log).count(), 0, 'quota a metà: riavvio vuoto');
  /* nessuna eccezione da nessun metodo pubblico */
  check(a.summary().length > 0, 'quota a metà: summary()');
  a.onDone({ order: 'OK', deletes: ['0:OK'] });
  a.reset();
  eq(a.count(), 0, 'quota a metà: reset()');
})();

(function () {
  /* removeItem che lancia: nessuna eccezione */
  var st = memStorage(), a;
  st.removeItem = function () { throw new Error('boom'); };
  a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1)] }, {});
  a.applyPayload({ v: 1, deleted: [0] }, {});
  eq(a.data.photos[0], null, 'removeItem che lancia: slot svuotato lo stesso');
  a.reset();
  eq(a.count(), 0, 'removeItem che lancia: reset() non lancia');
})();

/* ---- F6 (revisione post code-review): il payload nuovo si scrive PRIMA di toccare la foto vecchia;
 * quota sulla chiave ⇒ la vecchia resta intatta (metadati e ENTRAMBI i payload). ---- */

check(C6b !== C6 && R6b !== R6 && R6b.length === R6.length && C1b !== C1 && R1b !== R1 && R1b.length === R1.length,
      'fixture B: secondo payload valido a CRC diverso per raw6 e raw1');

(function () {
  /* sostituzione (id nuovo) nello slot occupato con quota sulla chiave: X resta intatta */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  eq(a.count(), 1, 'sostituzione con quota: X in 3');
  st.failPattern = /\.p3\.1$/;
  var n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r.ok, true, 'sostituzione con quota: ok (JSON salvato)');
  eq(r.changed, false, 'sostituzione con quota: changed false');
  eqJson(r.added, [], 'sostituzione con quota: added vuoto');
  eqJson(r.updated, [], 'sostituzione con quota: updated vuoto');
  eqJson(r.deleted, [], 'sostituzione con quota: deleted vuoto');
  eqJson(r.errors, ['slot 3 fmt 1: quota, foto non registrata'], 'sostituzione con quota: il solo errore');
  eq(pid(a, 3), 0x1111, 'sostituzione con quota: id di X');
  eqJson(pfmts(a, 3), { 1: { len: LEN6, crc: C6 }, 2: { len: LEN1, crc: C1 } }, 'sostituzione con quota: entrambi i formati di X');
  eq(st.mem[PKEY(3, 1)], R6, 'sostituzione con quota: payload raw6 di X intatto');
  eq(st.mem[PKEY(3, 2)], R1, 'sostituzione con quota: payload raw1 di X intatto');
  eqJson(a.data.order, [3], 'sostituzione con quota: ordine invariato');
  eqJson(a.data.deleted, [], 'sostituzione con quota: deleted invariato');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'sostituzione con quota: riavvio identico');
  st.failPattern = null;
  var p = a.plan(hello({ valid: [[3, C6]], settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [], 'sostituzione con quota: X è già sull\'orologio (0 foto)');
  eqJson(p.deletes, [], 'sostituzione con quota: nessuna eliminazione');
  check(logsSince(n0).indexOf('estranei') < 0, 'sostituzione con quota: nessuno slot estraneo nel log');
  /* stesso caso su flint (fmt 2) */
  var st2 = memStorage(), a2 = new Album(st2, log);
  a2.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  st2.failPattern = /\.p3\.2$/;
  var r2 = a2.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 2)] }, {});
  eqJson(r2.errors, ['slot 3 fmt 2: quota, foto non registrata'], 'sostituzione con quota (fmt 2): errore');
  eq(pid(a2, 3), 0x1111, 'sostituzione con quota (fmt 2): X resta');
  eq(st2.mem[PKEY(3, 2)] === R1 && st2.mem[PKEY(3, 1)] === R6, true, 'sostituzione con quota (fmt 2): payload di X intatti');
})();

(function () {
  /* ri-ritaglio (stesso id, CRC nuovo) con quota: CRC e payload restano quelli vecchi, coerenti fra loro */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(5, 0x1111, 1)] }, {});
  st.failPattern = /\.p5\.1$/;
  var r = a.applyPayload({ v: 1, photos: [entryB(5, 0x1111, 1)] }, {});
  eq(r.ok, true, 'ri-ritaglio con quota: ok');
  eq(r.changed, false, 'ri-ritaglio con quota: changed false');
  eqJson(r.updated, [], 'ri-ritaglio con quota: updated vuoto');
  eqJson(r.errors, ['slot 5 fmt 1: quota, foto non registrata'], 'ri-ritaglio con quota: errore');
  eq(pid(a, 5), 0x1111, 'ri-ritaglio con quota: stesso id');
  eq(pcrc(a, 5, 1), C6, 'ri-ritaglio con quota: CRC vecchio');
  eq(st.mem[PKEY(5, 1)], R6, 'ri-ritaglio con quota: payload vecchio');
  st.failPattern = null;
  /* dopo un wipe dell'orologio il piano rimanda la vecchia e load() la consegna */
  var n0 = LOGS.length, p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [5], 'ri-ritaglio con quota: dopo il wipe si rimanda la vecchia');
  check(logsSince(n0).indexOf('assente') < 0, 'ri-ritaglio con quota: nessun log "payload assente"');
  eq(p.photos[0].crc, C6, 'ri-ritaglio con quota: il piano porta il CRC vecchio');
  var got = loadCrc(p);
  eq(got, C6, 'ri-ritaglio con quota: load() consegna i byte vecchi (CRC coerente)');
  check(logsSince(n0).indexOf('corrotto') < 0, 'ri-ritaglio con quota: nessun _dropCorrupt');
  /* ri-ritaglio riuscito: CRC e payload nuovi, updated [5] */
  var r2 = a.applyPayload({ v: 1, photos: [entryB(5, 0x1111, 1)] }, {});
  eqJson(r2.updated, [5], 'ri-ritaglio riuscito: updated [5]');
  eq(pcrc(a, 5, 1), C6b, 'ri-ritaglio riuscito: CRC nuovo');
  eq(st.mem[PKEY(5, 1)], R6b, 'ri-ritaglio riuscito: payload nuovo');
})();

(function () {
  /* sostituzione riuscita: il payload nuovo nello stesso formato, l'ALTRO formato della vecchia rimosso */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  var r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r.ok && r.changed, true, 'sostituzione riuscita: ok e changed');
  eqJson(r.added, [3], 'sostituzione riuscita: added [3]');
  eqJson(r.errors, [], 'sostituzione riuscita: nessun errore');
  eq(pid(a, 3), 0x2222, 'sostituzione riuscita: id nuovo');
  eqJson(pfmts(a, 3), { 1: { len: LEN6, crc: C6b } }, 'sostituzione riuscita: solo il formato ricevuto');
  eq(st.mem[PKEY(3, 1)], R6b, 'sostituzione riuscita: p3.1 = payload nuovo');
  eq(st.has(PKEY(3, 2)), false, 'sostituzione riuscita: p3.2 (altro formato di X) rimosso');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'sostituzione riuscita: riavvio identico');
  /* Y con due voci (fmt 1 e 2) nello stesso payload: la rimozione dell'altro formato di X non deve
   * cancellare il raw1 di Y scritto dalla seconda voce */
  var st2 = memStorage(), a2 = new Album(st2, log);
  a2.applyPayload({ v: 1, photos: [entry(4, 0x1111, 1), entry(4, 0x1111, 2)] }, {});
  var r2 = a2.applyPayload({ v: 1, photos: [entryB(4, 0x2222, 1), entryB(4, 0x2222, 2)] }, {});
  eqJson(r2.errors, [], 'Y due formati: nessun errore');
  eq(st2.mem[PKEY(4, 1)], R6b, 'Y due formati: p4.1 nuovo');
  eq(st2.mem[PKEY(4, 2)], R1b, 'Y due formati: p4.2 nuovo (non cancellato dalla rimozione pendente)');
  eqJson(pfmts(a2, 4), { 1: { len: LEN6, crc: C6b }, 2: { len: LEN1, crc: C1b } }, 'Y due formati: metadati');
  /* ordine inverso (prima fmt 2 poi fmt 1): stesso esito */
  var st3 = memStorage(), a3 = new Album(st3, log);
  a3.applyPayload({ v: 1, photos: [entry(4, 0x1111, 1), entry(4, 0x1111, 2)] }, {});
  a3.applyPayload({ v: 1, photos: [entryB(4, 0x2222, 2), entryB(4, 0x2222, 1)] }, {});
  eq(st3.mem[PKEY(4, 1)] === R6b && st3.mem[PKEY(4, 2)] === R1b, true, 'Y due formati (fmt 2 prima): entrambi i payload nuovi');
  /* Y con 2 voci e la seconda in quota: Y resta col formato riuscito, l'altro formato di X è via */
  var st4 = memStorage(), a4 = new Album(st4, log);
  a4.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  st4.failPattern = /\.p3\.2$/;
  var r4 = a4.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1), entryB(3, 0x2222, 2)] }, {});
  eqJson(r4.added, [3], 'Y fmt 2 in quota: added [3]');
  eqJson(r4.errors, ['slot 3 fmt 2: quota, foto non registrata'], 'Y fmt 2 in quota: errore');
  eqJson(pfmts(a4, 3), { 1: { len: LEN6, crc: C6b } }, 'Y fmt 2 in quota: solo il formato riuscito');
  eq(st4.mem[PKEY(3, 1)], R6b, 'Y fmt 2 in quota: p3.1 = Y');
  eq(st4.has(PKEY(3, 2)), false, 'Y fmt 2 in quota: p3.2 di X rimosso (non appartiene a Y)');
  /* dev: voce solo metadati (allowUrl, senza data) → entrambi i payload di X via, dopo il JSON */
  var st5 = memStorage(), a5 = new Album(st5, log);
  a5.applyPayload({ v: 1, photos: [entry(6, 0x1111, 1), entry(6, 0x1111, 2)] }, {});
  var r5 = a5.applyPayload({ v: 1, photos: [{ slot: 6, photo_id: 0x2222, fmt: 1, len: LEN6, crc: C6b, url: '/photo/6.raw6' }] }, { allowUrl: true });
  eqJson(r5.errors, [], 'dev solo metadati: nessun errore');
  eq(pid(a5, 6), 0x2222, 'dev solo metadati: id nuovo');
  eq(st5.has(PKEY(6, 1)) || st5.has(PKEY(6, 2)), false, 'dev solo metadati: entrambi i payload di X rimossi');
  /* dev: voce senza data seguita da una con data per la stessa chiave → la rimozione è annullata */
  var st6 = memStorage(), a6 = new Album(st6, log);
  var r6 = a6.applyPayload({ v: 1, photos: [{ slot: 7, photo_id: 0x3333, fmt: 1, len: LEN6, crc: C6, url: 'x' }, entry(7, 0x3333, 1)] }, { allowUrl: true });
  eqJson(r6.errors, [], 'url poi data: nessun errore');
  eq(st6.mem[PKEY(7, 1)], R6, 'url poi data: il payload scritto resta');
  eq(pcrc(a6, 7, 1), C6, 'url poi data: metadati');
})();

(function () {
  /* deleted [3] + foto nuova nello slot 3 nello stesso payload, con quota: X resta e NON viene
   * eliminata (slot elencato → lato prudente, design §5.1) */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1)] }, {});
  st.failPattern = /\.p3\.1$/;
  var r = a.applyPayload({ v: 1, deleted: [3], photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r.ok, true, 'deleted + sostituzione con quota: ok');
  eq(r.changed, false, 'deleted + sostituzione con quota: nessuna modifica');
  eqJson(r.deleted, [], 'deleted + sostituzione con quota: nessuna eliminazione');
  eq(pid(a, 3), 0x1111, 'deleted + sostituzione con quota: X resta');
  eq(st.mem[PKEY(3, 1)], R6, 'deleted + sostituzione con quota: payload di X intatto');
  eqJson(a.data.deleted, [], 'deleted + sostituzione con quota: deleted vuoto');
  eqJson(a.data.order, [3], 'deleted + sostituzione con quota: ordine');
  eq(new Album(st, log).count(), 1, 'deleted + sostituzione con quota: riavvio con X');
})();

/* ---- F8 (revisione post code-review): JSON dell'album non scritto ⇒ rollback dei payload scritti
 * in questa chiamata, nessuna rimozione pendente eseguita, album riletto dal disco (RAM = disco). ---- */

(function () {
  /* 12ª foto con JSON che lancia: le 11 foto restano, nessun orfano p11.1, riavvio identico */
  var st = memStorage(), a = new Album(st, log), k, ph = [];
  for (k = 0; k < 11; k++) { ph.push(entry(k, 100 + k, 1, { name: 'f' + k, thumb: 'data:image/png;base64,AAAA' })); }
  a.applyPayload({ v: 1, photos: ph }, {});
  eq(a.count(), 11, '12ª foto: 11 foto di partenza');
  var before = JSON.stringify(a.state()), keysBefore = st.keys().join(',');
  st.failPattern = ALBUM_RE;
  var n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entry(11, 111, 1)] }, {});
  eq(r.ok, false, '12ª foto con JSON che lancia: ok false');
  eq(r.changed, false, '12ª foto: changed false');
  eqJson(r.added, [], '12ª foto: added vuoto');
  eqJson(r.errors, [ROLLED_BACK], '12ª foto: il solo errore è l\'annullamento');
  var lg = logsSince(n0);
  var i1 = lg.indexOf('[album] salvataggio dell\'album fallito: ');
  var i2 = lg.indexOf('[album] album non salvato: 1 payload annullati, album riletto dal disco');
  var i3 = lg.indexOf('[album] applyPayload: ' + ROLLED_BACK);
  check(i1 >= 0 && i2 > i1 && i3 > i2, '12ª foto: log in ordine (fallito → rollback → applyPayload) [' + lg + ']');
  eq(a.count(), 11, '12ª foto: count 11 (RAM = disco)');
  eq(a.data.photos[11], null, '12ª foto: slot 11 vuoto in RAM');
  eq(st.has(PKEY(11, 1)), false, '12ª foto: nessun orfano p11.1');
  eq(st.keys().join(','), keysBefore, '12ª foto: chiavi dello storage invariate');
  eq(JSON.stringify(a.state()), before, '12ª foto: stato in RAM identico a prima (foto, ordine, nomi, thumb)');
  eq(a.data.order.length, 11, '12ª foto: ordine di 11');
  eq(JSON.stringify(new Album(st, log).state()), JSON.stringify(a.state()), '12ª foto: riavvio identico alla RAM');
  var valid = [], j;
  for (j = 0; j < 12; j++) { valid.push([j, C6]); }
  var p = a.plan(hello({ valid: valid, settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [], '12ª foto: plan 0 foto');
  eqJson(a.data.watch.foreign, [11], '12ª foto: watch.foreign [11] (solo l\'orologio la tiene)');
  st.failPattern = null;
})();

(function () {
  /* sostituzione + JSON che lancia: RAM slot 3 = A (id/crc), p3.1 ripristinato ai byte di A, nessun
   * "corrotto" a un load() successivo; quota liberata → lo stesso payload riapplicato riesce */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  st.failPattern = ALBUM_RE;
  var n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r.ok, false, 'sostituzione + JSON che lancia: ok false');
  eq(r.changed, false, 'sostituzione + JSON che lancia: changed false');
  eqJson(r.added, [], 'sostituzione + JSON che lancia: added vuoto');
  eq(a.count(), 1, 'sostituzione + JSON che lancia: una foto');
  eq(pid(a, 3), 0x1111, 'sostituzione + JSON che lancia: RAM slot 3 = A (id)');
  eq(pcrc(a, 3, 1), C6, 'sostituzione + JSON che lancia: RAM slot 3 = A (crc)');
  eq(pcrc(a, 3, 2), C1, 'sostituzione + JSON che lancia: RAM slot 3 = A (fmt 2)');
  eq(st.mem[PKEY(3, 1)], R6, 'sostituzione + JSON che lancia: p3.1 ripristinato ai byte di A');
  eq(st.mem[PKEY(3, 2)], R1, 'sostituzione + JSON che lancia: p3.2 intatto (rimozione pendente non eseguita)');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'sostituzione + JSON che lancia: riavvio identico');
  /* dopo un wipe: il piano rimanda A e load() la consegna senza _dropCorrupt */
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [3], 'sostituzione + JSON che lancia: plan dopo wipe → A');
  var got = loadCrc(p);
  eq(got, C6, 'sostituzione + JSON che lancia: load() consegna A');
  check(logsSince(n0).indexOf('corrotto') < 0, 'sostituzione + JSON che lancia: nessun log "corrotto"');
  /* quota liberata: lo stesso payload riapplicato riesce */
  st.failPattern = null;
  var r2 = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r2.ok && r2.changed, true, 'quota liberata: ok e changed');
  eqJson(r2.added, [3], 'quota liberata: added [3]');
  eqJson(r2.errors, [], 'quota liberata: nessun errore');
  eq(a.count(), 1, 'quota liberata: count 1');
  eq(pid(a, 3), 0x2222, 'quota liberata: id di B');
  eq(st.mem[PKEY(3, 1)], R6b, 'quota liberata: p3.1 = payload di B');
  eq(st.has(PKEY(3, 2)), false, 'quota liberata: altro formato di A rimosso');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'quota liberata: riavvio identico');
})();

(function () {
  /* primo Save su storage vuoto con JSON che lancia: entrambe le foto annullate, nessuna chiave */
  var st = memStorage({ failPattern: ALBUM_RE }), a = new Album(st, log), n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2), entry(1, 2, 1)], order: [1, 0], settings: { font: 2 } }, {});
  eq(r.ok, false, 'primo Save fallito: ok false');
  eq(r.changed, false, 'primo Save fallito: changed false');
  eq(a.count(), 0, 'primo Save fallito: album vuoto (disco assente)');
  eqJson(a.data.order, [], 'primo Save fallito: ordine vuoto');
  eq(a.data.settings.font, 0, 'primo Save fallito: impostazioni ai default');
  eq(a.data.settingsSet, false, 'primo Save fallito: settingsSet false');
  eqJson(st.keys(), [], 'primo Save fallito: nessuna chiave (3 payload tolti)');
  check(logsSince(n0).indexOf('[album] album non salvato: 3 payload annullati') >= 0, 'primo Save fallito: log "3 payload annullati"');
  var p = a.plan(hello({ settingsCrc: 0 }));
  eq(p.settings, null, 'primo Save fallito: nessuna impostazione da mandare (mai impostate)');
})();

(function () {
  /* solo impostazioni/ordine con JSON che lancia: RAM torna a ciò che è su disco, "0 payload annullati" */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(1, 2, 1)], settings: { font: 1 } }, {});
  eqJson(a.data.order, [0, 1], 'impostazioni + JSON che lancia: ordine di partenza');
  st.failPattern = ALBUM_RE;
  var n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, settings: { font: 2 }, order: [1, 0] }, {});
  eq(r.ok, false, 'impostazioni + JSON che lancia: ok false');
  eq(r.changed, false, 'impostazioni + JSON che lancia: changed false');
  eq(a.data.settings.font, 1, 'impostazioni + JSON che lancia: font come su disco');
  eqJson(a.data.order, [0, 1], 'impostazioni + JSON che lancia: ordine come su disco');
  check(logsSince(n0).indexOf('[album] album non salvato: 0 payload annullati') >= 0, 'impostazioni + JSON che lancia: log "0 payload annullati"');
  eq(st.has(PKEY(0, 1)) && st.has(PKEY(1, 1)), true, 'impostazioni + JSON che lancia: payload intatti');
  st.failPattern = null;
})();

(function () {
  /* full + eliminazioni implicite + JSON che lancia: i payload degli slot "eliminati" sono ANCORA lì,
   * le foto tornano in RAM, deleted come su disco; riapplicato a quota liberata → eliminazioni fatte */
  var st = memStorage(), a = threePhotos(st);
  st.failPattern = ALBUM_RE;
  var r = a.applyPayload({ v: 1, photos: [entry(3, 2, 1)] }, { full: true });
  eq(r.ok, false, 'eliminazioni + JSON che lancia: ok false');
  eq(r.changed, false, 'eliminazioni + JSON che lancia: changed false');
  eqJson(r.deleted, [], 'eliminazioni + JSON che lancia: res.deleted vuoto');
  eq(a.count(), 3, 'eliminazioni + JSON che lancia: le tre foto in RAM');
  eq(pid(a, 0), 1, 'eliminazioni + JSON che lancia: foto 0 ripristinata');
  eq(pid(a, 7), 3, 'eliminazioni + JSON che lancia: foto 7 ripristinata');
  eqJson(a.data.deleted, [], 'eliminazioni + JSON che lancia: deleted come su disco');
  eq(st.has(PKEY(0, 1)) && st.has(PKEY(0, 2)) && st.has(PKEY(7, 1)), true, 'eliminazioni + JSON che lancia: payload degli slot eliminati ANCORA presenti');
  eqJson(a.data.order, [0, 3, 7], 'eliminazioni + JSON che lancia: ordine come su disco');
  /* eliminazione esplicita (delta) con JSON che lancia: idem */
  var r1 = a.applyPayload({ v: 1, deleted: [7] }, {});
  eq(r1.ok, false, 'deleted [7] + JSON che lancia: ok false');
  eqJson(r1.deleted, [], 'deleted [7] + JSON che lancia: res.deleted vuoto');
  eq(pid(a, 7), 3, 'deleted [7] + JSON che lancia: foto 7 ripristinata');
  eq(st.has(PKEY(7, 1)), true, 'deleted [7] + JSON che lancia: payload ancora presente');
  eqJson(a.data.deleted, [], 'deleted [7] + JSON che lancia: deleted vuoto');
  var p = a.plan(hello({ valid: [[0, C6], [3, C6], [7, C6]], settingsCrc: a.settingsCrc() }));
  eqJson(p.deletes, [], 'deleted [7] + JSON che lancia: nessun ALBUM_DELETE');
  /* quota liberata: riapplicato → eliminazioni fatte, payload rimossi */
  st.failPattern = null;
  var r2 = a.applyPayload({ v: 1, photos: [entry(3, 2, 1)] }, { full: true });
  eq(r2.ok, true, 'riapplicato: ok');
  eqJson(r2.deleted.slice().sort(), [0, 7], 'riapplicato: eliminazioni fatte');
  eq(st.has(PKEY(0, 1)) || st.has(PKEY(0, 2)) || st.has(PKEY(7, 1)), false, 'riapplicato: payload rimossi');
  eqJson(a.data.deleted.slice().sort(), [0, 7], 'riapplicato: eliminazioni pendenti');
  eq(a.count(), 1, 'riapplicato: resta lo slot 3');
})();

(function () {
  /* ramo idempotente "payload mancante" (S7/F12: `stored` false, voce dev "solo metadati") + JSON che
   * lancia: il payload riscritto viene tolto (prev null); quota liberata → riscritto */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [{ slot: 2, photo_id: 5, fmt: 1, len: LEN6, crc: C6, url: '/photo/2.raw6' }] }, { allowUrl: true });
  eq(pstored(a, 2, 1), false, 'voce solo metadati: stored false');
  eq(st.has(PKEY(2, 1)), false, 'voce solo metadati: nessun payload');
  st.failPattern = ALBUM_RE;
  var r = a.applyPayload({ v: 1, photos: [entry(2, 5, 1)] }, {});
  eq(r.ok, false, 'payload mancante + JSON che lancia: ok false');
  eqJson(r.updated, [], 'payload mancante + JSON che lancia: updated vuoto');
  eq(st.has(PKEY(2, 1)), false, 'payload mancante + JSON che lancia: payload riscritto tolto (prev null)');
  eq(pid(a, 2), 5, 'payload mancante + JSON che lancia: metadati invariati');
  eq(pstored(a, 2, 1), false, 'payload mancante + JSON che lancia: stored torna false (RAM = disco)');
  st.failPattern = null;
  var r2 = a.applyPayload({ v: 1, photos: [entry(2, 5, 1)] }, {});
  eqJson(r2.updated, [2], 'payload mancante, quota liberata: updated [2]');
  eq(st.mem[PKEY(2, 1)], R6, 'payload mancante, quota liberata: payload riscritto');
  eq(pstored(a, 2, 1), true, 'payload mancante, quota liberata: stored true');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'payload mancante: riavvio identico');
})();

(function () {
  /* due scritture sulla stessa chiave nella stessa chiamata + JSON che lancia: la chiave torna al
   * valore ORIGINALE (rollback in ordine inverso) */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1)] }, {});
  st.failPattern = ALBUM_RE;
  var r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1), entry(3, 0x3333, 1)] }, {});
  eq(r.ok, false, 'doppia scrittura + JSON che lancia: ok false');
  eq(st.mem[PKEY(3, 1)], R6, 'doppia scrittura + JSON che lancia: p3.1 = byte originali di A');
  eq(pid(a, 3), 0x1111, 'doppia scrittura + JSON che lancia: RAM = A');
  eq(pcrc(a, 3, 1), C6, 'doppia scrittura + JSON che lancia: CRC di A');
  st.failPattern = null;
})();

(function () {
  /* storage pieno anche per il ripristino (failAfter): il payload sovrascritto viene RIMOSSO — mai
   * byte con CRC diverso dai metadati; il piano poi salta lo slot ("assente") senza _dropCorrupt */
  var st = memStorage(), a = new Album(st, log);
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1)] }, {});
  eq(st.sets, 2, 'ripristino in quota: due scritture di partenza');
  st.failAfter = 3;                                    /* p3.1 = B riesce (3ª), il JSON e il ripristino no */
  var n0 = LOGS.length;
  var r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1)] }, {});
  eq(r.ok, false, 'ripristino in quota: ok false');
  eq(pid(a, 3), 0x1111, 'ripristino in quota: RAM = A');
  eq(pcrc(a, 3, 1), C6, 'ripristino in quota: CRC di A');
  eq(st.has(PKEY(3, 1)), false, 'ripristino in quota: p3.1 rimosso (niente byte di B con il CRC di A)');
  check(logsSince(n0).indexOf('scrittura del payload slot 3 fmt 1 fallita') >= 0, 'ripristino in quota: log della scrittura fallita');
  /* S7/F12: i metadati su disco dicono `stored` (il payload c'era prima del rollback), quindi il piano
   * la mette e il buco si scopre in load(): errore, metadati del formato rimossi, NESSUN ciclo di retry
   * (il piano successivo non la contiene). Prima di F12 il piano rileggeva il payload e la saltava. */
  st.resetReads();
  var n1 = LOGS.length, p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(pstored(a, 3, 1), true, 'ripristino in quota: i metadati su disco dicono stored');
  eqJson(planSlots(p), [3], 'ripristino in quota: il piano la contiene (decide sui metadati, non rilegge)');
  eq(st.payloadReads(), 0, 'ripristino in quota: il piano non ha letto nessuna chiave di payload');
  st.failAfter = -1;                                   /* quota liberata: il _dropCorrupt può salvare */
  var got1 = loadCrc(p);
  eq(got1, 'ERR payload assente', 'ripristino in quota: load() dà "payload assente"');
  check(logsSince(n1).indexOf('payload locale corrotto (payload assente)') >= 0, 'ripristino in quota: log del _dropCorrupt');
  eq(a.data.photos[3], null, 'ripristino in quota: i metadati del formato (e la foto) sono rimossi');
  eqJson(a.data.order, [], 'ripristino in quota: ordine ripulito');
  var p2 = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p2), [], 'ripristino in quota: il piano successivo NON la ripropone (nessun retry infinito)');
  eq(new Album(st, log).count(), 0, 'ripristino in quota: la rimozione è su disco');
})();

/* ============================================================ 7. plan(hello) */

sec('7. plan(hello)');

(function () {
  /* album vuoto + orologio vuoto → niente da fare */
  var f = freshAlbum(), a = f.a;
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(p.photos, [], 'vuoto+vuoto: nessuna foto');
  eqJson(p.deletes, [], 'vuoto+vuoto: nessuna eliminazione');
  eq(p.order, null, 'vuoto+vuoto: nessun ordine');
  eq(p.settings, null, 'vuoto+vuoto: nessuna impostazione (stesso CRC)');
  check(a.data.watch !== null, 'vuoto+vuoto: watch salvato');
})();

(function () {
  /* foto locale + slot vuoto sull'orologio → da inviare */
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(2, 0xABCD, 1, { name: 'sole' })] }, {});
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(p.photos.length, 1, 'slot vuoto: foto da inviare');
  var ph = p.photos[0];
  eq(ph.slot, 2, 'piano: slot');
  eq(ph.photoId, 0xABCD, 'piano: photoId');
  eq(ph.format, 1, 'piano: format');
  eq(ph.length, LEN6, 'piano: length');
  eq(ph.crc, C6, 'piano: crc');
  eq(ph.name, 'sole', 'piano: name');
  eq(typeof ph.load, 'function', 'piano: load(cb) presente');
  eq(ph.bytes, undefined, 'piano: i byte NON sono decodificati finché non si chiama load');
  var got = null;
  ph.load(function (e, b) { got = { e: e, n: b ? b.length : -1, crc: b ? crcm.crc32(b) : 0 }; });
  eq(got && got.e, null, 'load: nessun errore');
  eq(got && got.n, LEN6, 'load: byte decodificati');
  eq(got && got.crc, C6, 'load: CRC dei byte');
  /* due chiamate a load danno lo stesso risultato (nessuno stato consumato) */
  var got2 = null;
  ph.load(function (e, b) { got2 = b ? b.length : -1; });
  eq(got2, LEN6, 'load due volte: stesso risultato');

  /* slot VALID con lo stesso crc → non inviata */
  var p2 = a.plan(hello({ valid: [[2, C6]], settingsCrc: a.settingsCrc() }));
  eq(p2.photos.length, 0, 'stesso CRC sull\'orologio: non inviata');
  /* crc diverso → inviata */
  var p3 = a.plan(hello({ valid: [[2, (C6 ^ 0x1234) >>> 0]], settingsCrc: a.settingsCrc() }));
  eq(p3.photos.length, 1, 'CRC diverso: inviata');
  /* crc "firmato" (int32) dall'orologio: confronto come uint32 */
  var p4 = a.plan(hello({ valid: [[2, C6 | 0]], settingsCrc: a.settingsCrc() }));
  eq(p4.photos.length, 0, 'CRC negativo (int32) confrontato come uint32');
  /* slot VALID ma con state 2 (valore strano) */
  var h = hello({ settingsCrc: a.settingsCrc() });
  h.slots[2] = { state: 2, crc: C6 };
  eq(a.plan(h).photos.length, 0, 'state != 0 vale VALID');
})();

(function () {
  /* formato che l'album non ha (orologio flint, album solo raw6) */
  var f = freshAlbum(), a = f.a, n;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1)] }, {});
  n = LOGS.length;
  var p = a.plan(hello({ format: 2, settingsCrc: a.settingsCrc() }));
  eq(p.photos.length, 0, 'formato mancante: nessuna foto');
  check(logsSince(n).split(' | ').indexOf('[album] slot 0: foto per un altro orologio (non formato 2)') >= 0, 'formato mancante: log esplicativo');
  eq(p.order, null, 'formato mancante: per questo orologio l\'ordine non è cambiato (S23/D243)');
  a.applyPayload({ v: 1, settings: { font: 2 } }, {});
  eq(a.plan(hello({ format: 2, settingsCrc: 0x7EE7 })).settings !== null, true, 'formato mancante: il resto del piano c\'è');
  check(a.plan(hello({ settingsCrc: a.settingsCrc() })).order !== null, 'formato mancante: l\'ordine aspetta l\'orologio della foto');
  /* formato sconosciuto */
  n = LOGS.length;
  var p2 = a.plan(hello({ format: 7, settingsCrc: a.settingsCrc() }));
  eq(p2.photos.length, 0, 'formato sconosciuto: nessuna foto');
  check(logsSince(n).indexOf('sconosciuto') >= 0, 'formato sconosciuto: log');
  var hNoFmt = hello({ settingsCrc: a.settingsCrc() });
  delete hNoFmt.format;
  eq(a.plan(hNoFmt).photos.length, 0, 'formato assente: nessuna foto');
  /* album con entrambi i formati: flint prende raw1 */
  var f2 = freshAlbum(), a2 = f2.a;
  a2.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2)] }, {});
  var p3 = a2.plan(hello({ format: 2, settingsCrc: a2.settingsCrc() }));
  eq(p3.photos.length, 1, 'flint: una foto');
  eq(p3.photos[0].format, 2, 'flint: formato raw1');
  eq(p3.photos[0].length, LEN1, 'flint: lunghezza raw1');
  eq(p3.photos[0].crc, C1, 'flint: crc raw1');
  var b = null;
  p3.photos[0].load(function (e, x) { b = x; });
  eq(b && b.length, LEN1, 'flint: load dà 3.024 byte');
})();

(function () {
  /* payload mai scritto (voce dev "solo metadati", `stored` false): saltata senza loader, inviata con
   * loader. S7/F12: il piano lo sa dai metadati, senza rileggere la chiave del payload. */
  var f = freshAlbum(), a = f.a, st = f.st, n;
  a.applyPayload({ v: 1, photos: [{ slot: 6, photo_id: 0x99, fmt: 1, len: LEN6, crc: C6, url: '/photo/6.raw6' }] }, { allowUrl: true });
  eq(pstored(a, 6, 1), false, 'voce solo metadati: stored false');
  n = LOGS.length;
  st.resetReads();
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(p.photos.length, 0, 'payload assente e nessun loader: saltata');
  eq(st.payloadReads(), 0, 'payload assente: il piano non legge le chiavi dei payload');
  check(logsSince(n).indexOf('nessun loader') >= 0, 'payload assente: log');

  var calls = [];
  a.setLoader(function (slot, fmt, cb) { calls.push([slot, fmt]); cb(null, R6); });
  var p2 = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(p2.photos.length, 1, 'con loader: inviata');
  eq(calls.length, 0, 'con loader: il loader non viene chiamato dal piano');
  var got = null;
  p2.photos[0].load(function (e, b) { got = { e: e, n: b ? b.length : -1 }; });
  eqJson(calls, [[6, 1]], 'load: loader chiamato con slot e formato');
  eq(got && got.e, null, 'load con loader: nessun errore');
  eq(got && got.n, LEN6, 'load con loader: byte');
  eq(st.mem[PKEY(6, 1)], R6, 'load con loader: b64 salvato in localStorage');
  /* da qui in poi il payload è locale: il loader non serve più */
  calls.length = 0;
  a.plan(hello({ settingsCrc: a.settingsCrc() })).photos[0].load(function () {});
  eqJson(calls, [], 'load: payload ormai locale, loader non chiamato');

  /* loader che ritorna una stringa corrotta: errore, nessun salvataggio */
  st.removeItem(PKEY(6, 1));
  a.setLoader(function (slot, fmt, cb) { cb(null, corruptB64(R6)); });
  var e1 = 'nessuno';
  a.plan(hello({ settingsCrc: a.settingsCrc() })).photos[0].load(function (e, b) { e1 = e; });
  check(typeof e1 === 'string' && e1.indexOf('loader') >= 0, 'loader corrotto: cb(err) (' + e1 + ')');
  eq(st.has(PKEY(6, 1)), false, 'loader corrotto: nessun salvataggio');
  /* loader che sbaglia lunghezza */
  a.setLoader(function (slot, fmt, cb) { cb(null, R1); });
  e1 = 'nessuno';
  a.plan(hello({ settingsCrc: a.settingsCrc() })).photos[0].load(function (e) { e1 = e; });
  check(typeof e1 === 'string' && e1.indexOf('lunghezza') >= 0, 'loader con lunghezza sbagliata: cb(err)');
  eq(st.has(PKEY(6, 1)), false, 'loader con lunghezza sbagliata: nessun salvataggio');
  /* loader che fallisce */
  a.setLoader(function (slot, fmt, cb) { cb('rete'); });
  e1 = 'nessuno';
  a.plan(hello({ settingsCrc: a.settingsCrc() })).photos[0].load(function (e) { e1 = e; });
  check(typeof e1 === 'string' && e1.indexOf('rete') >= 0, 'loader in errore: cb(err) (' + e1 + ')');
  /* loader che non ritorna una stringa */
  a.setLoader(function (slot, fmt, cb) { cb(null, 42); });
  e1 = 'nessuno';
  a.plan(hello({ settingsCrc: a.settingsCrc() })).photos[0].load(function (e) { e1 = e; });
  check(typeof e1 === 'string', 'loader senza stringa: cb(err)');
})();

(function () {
  /* payload locale corrotto: load dà errore e il payload viene rimosso */
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(1, 0x33, 1)] }, {});
  st.mem[PKEY(1, 1)] = corruptB64(R6);
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(p.photos.length, 1, 'payload corrotto: la foto è nel piano (il CRC si scopre in load)');
  var err = null;
  p.photos[0].load(function (e) { err = e; });
  check(typeof err === 'string' && err.indexOf('corrotto') >= 0, 'payload locale corrotto: cb(err) (' + err + ')');
  eq(st.has(PKEY(1, 1)), false, 'payload locale corrotto: rimosso dallo storage');
  /* al piano successivo la foto viene saltata (nessun payload, nessun loader) */
  eq(a.plan(hello({ settingsCrc: a.settingsCrc() })).photos.length, 0, 'dopo la rimozione: foto saltata');
  /* payload di lunghezza sbagliata */
  var f2 = freshAlbum(), a2 = f2.a;
  a2.applyPayload({ v: 1, photos: [entry(1, 0x33, 1)] }, {});
  f2.st.mem[PKEY(1, 1)] = R6.substring(0, 1000);
  err = null;
  f2.a.plan(hello({ settingsCrc: a2.settingsCrc() })).photos[0].load(function (e) { err = e; });
  check(typeof err === 'string', 'payload troppo corto: cb(err)');
  eq(f2.st.has(PKEY(1, 1)), false, 'payload troppo corto: rimosso');
})();

(function () {
  /* eliminazioni: solo per gli slot ancora VALID */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(3, 2, 1), entry(5, 3, 1)] }, {});
  a.applyPayload({ v: 1, deleted: [0, 3, 9] }, {});
  eqJson(a.data.deleted, [0, 3, 9], 'tre eliminazioni pendenti');
  var p = a.plan(hello({ valid: [[0, C6], [5, C6]], settingsCrc: a.settingsCrc() }));
  eqJson(p.deletes, [0], 'deletes: solo lo slot VALID sull\'orologio');
  eqJson(a.data.deleted, [0], 'gli slot già vuoti sull\'orologio escono da deleted');
  eq(JSON.stringify(new Album(f.st, log).data.deleted), '[0]', 'la lista ripulita è salvata');
  /* slot 5: foto locale ancora presente e già sull'orologio con lo stesso crc */
  eq(p.photos.length, 0, 'nessuna foto da inviare');
  check(p.order !== null, 'con eliminazioni: ordine presente');
  check(p.order.indexOf(0) < 0, 'lo slot eliminato non sta nell\'ordine');
})();

(function () {
  /* ordine: presente se orderDirty o foto o eliminazioni, assente altrimenti */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(3, 2, 1)] }, {});
  eq(a.data.orderDirty, true, 'orderDirty dopo l\'aggiunta');
  var p = a.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a.settingsCrc() }));
  check(p.order !== null, 'orderDirty → ordine presente');
  eq(p.photos.length + p.deletes.length, 0, 'ordine presente anche senza foto/eliminazioni');
  a.onDone({ order: 'OK' });
  eq(a.data.orderDirty, false, 'onDone azzera orderDirty');
  var p2 = a.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a.settingsCrc() }));
  eq(p2.order, null, 'niente da fare → nessun ordine');
  /* una foto da inviare lo fa tornare */
  var p3 = a.plan(hello({ valid: [[0, C6]], settingsCrc: a.settingsCrc() }));
  check(p3.order !== null, 'con foto da inviare → ordine presente');
  /* solo eliminazioni */
  a.applyPayload({ v: 1, deleted: [3] }, {});
  ackOrder(a, [[0, C6], [3, C6]]);
  eqJson([a.data.orderDirty, a.data.deleted], [false, [3]], 'ordine arrivato, eliminazione ancora da fare');
  var p4 = a.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a.settingsCrc() }));
  eqJson(p4.deletes, [3], 'una eliminazione');
  check(p4.order !== null, 'con eliminazioni → ordine presente');
})();

(function () {
  /* forma dell'ordine: 12 byte, ordine locale + estranei, 0xFF in coda, senza duplicati */
  var f = freshAlbum(), a = f.a, i;
  a.applyPayload({ v: 1, photos: [entry(4, 1, 1), entry(1, 2, 1)], order: [4, 1] }, {});
  var p = a.plan(hello({ valid: [[7, 111], [9, 222]], settingsCrc: a.settingsCrc() }));
  eq(p.order.length, 12, 'ordine: 12 byte');
  eqJson(p.order, [4, 1, 7, 9, 255, 255, 255, 255, 255, 255, 255, 255],
         'ordine locale + slot VALID estranei accodati + 0xFF di riempimento');
  eqJson(a.data.watch.foreign, [7, 9], 'estranei annotati nel watch');
  /* estranei già in deleted: non vanno nell'ordine */
  a.applyPayload({ v: 1, deleted: [7] }, {});
  var p2 = a.plan(hello({ valid: [[7, 111], [9, 222]], settingsCrc: a.settingsCrc() }));
  eqJson(p2.order, [4, 1, 9, 255, 255, 255, 255, 255, 255, 255, 255, 255],
         'lo slot estraneo in eliminazione non entra nell\'ordine');
  eqJson(p2.deletes, [7], 'lo slot estraneo in eliminazione viene eliminato');
  eqJson(a.data.watch.foreign, [9], 'estranei: solo quelli non in eliminazione');
  /* nessun duplicato, nessun valore fuori range, mai più di 12 */
  var seen = {}, dup = 0, bad = 0;
  for (i = 0; i < p2.order.length; i++) {
    if (p2.order[i] !== 255) {
      if (seen[p2.order[i]]) { dup++; }
      seen[p2.order[i]] = true;
      if (p2.order[i] < 0 || p2.order[i] > 11) { bad++; }
    }
  }
  eq(dup, 0, 'ordine senza duplicati');
  eq(bad, 0, 'ordine: solo slot 0..11 e 0xFF');
  /* album pieno + estranei impossibili: 12 voci senza 0xFF */
  var f2 = freshAlbum(), a2 = f2.a, list = [];
  for (i = 0; i < 12; i++) { list.push(entry(i, 100 + i, 1)); }
  a2.applyPayload({ v: 1, photos: list }, {});
  var p3 = a2.plan(hello({ settingsCrc: a2.settingsCrc() }));
  eq(p3.order.length, 12, 'album pieno: 12 byte');
  eq(p3.order.indexOf(255), -1, 'album pieno: nessun 0xFF');
  eqJson(p3.order, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 'album pieno: tutti gli slot');
  /* 11 foto + 2 estranei: si accoda solo il primo che ci sta */
  var f3 = freshAlbum(), a3 = f3.a;
  list = [];
  for (i = 0; i < 11; i++) { list.push(entry(i, 200 + i, 1)); }
  a3.applyPayload({ v: 1, photos: list }, {});
  var p4 = a3.plan(hello({ valid: [[11, 5]], settingsCrc: a3.settingsCrc() }));
  eq(p4.order.length, 12, '11 foto + 1 estraneo: 12 byte');
  eq(p4.order[11], 11, '11 foto + 1 estraneo: l\'estraneo in coda');
})();

(function () {
  /* invariante: nell'ordine non ci sono slot senza foto locale che non siano estranei VALID */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(2, 1, 1), entry(8, 2, 1)] }, {});
  a.applyPayload({ v: 1, deleted: [8] }, {});
  var p = a.plan(hello({ valid: [[8, C6], [5, 9]], settingsCrc: a.settingsCrc() }));
  var i, k, bad = 0;
  for (i = 0; i < p.order.length; i++) {
    k = p.order[i];
    if (k === 255) { continue; }
    if (!a.data.photos[k] && a.data.watch.foreign.indexOf(k) < 0) { bad++; }
    if (p.deletes.indexOf(k) >= 0) { bad++; }
  }
  eq(bad, 0, 'ordine: solo slot con foto locale o estranei, mai slot da eliminare');
})();

(function () {
  /* impostazioni: solo se l'utente le ha mai espresse (settingsSet) E il CRC dell'orologio manca o è
   * diverso — un telefono nuovo non sovrascrive con i default quelle dell'orologio (S5b, design §5.1) */
  var f = freshAlbum(), a = f.a;
  eq(a.data.settingsSet, false, 'album nuovo: settingsSet false');
  eq(a.plan(hello({ settingsCrc: 0 })).settings, null, 'mai impostate → niente SETTINGS anche con CRC diverso');
  eq(a.plan(hello({ settingsCrc: undefined })).settings, null, 'mai impostate → niente SETTINGS anche senza CRC');
  /* S18/D174: contratto nuovo — un Salva che non tocca nessun campo (qui `{}`, cioè le correnti)
   * NON rende il telefono autorevole (prima di S18 il pin era «settingsSet true anche con {}», che è
   * proprio il difetto D156: un telefono nuovo rimandava i default all'orologio). Serve almeno un
   * campo diverso da quelli mostrati; il campo toccato qui è poi riportato al default con un secondo
   * Salva, che tocca di nuovo un campo (rispetto alle correnti): settingsSet resta vero, impostazioni
   * di nuovo ai default, così il resto del blocco vale come prima. */
  var r0 = a.applyPayload({ v: 1, settings: {} }, {});
  eq(a.data.settingsSet, false, 'S18: payload con settings {} (nessun campo toccato) → settingsSet resta falso');
  eq(r0.changed, false, 'S18: settings {} → nessuna modifica');
  a.applyPayload({ v: 1, settings: Album.defaultSettings() }, {});
  eq(a.data.settingsSet, false, 'S18: settings = default mostrati → settingsSet resta falso');
  a.applyPayload({ v: 1, settings: { font: 3 } }, {});
  eq(a.data.settingsSet, true, 'S18: un campo toccato → settingsSet');
  a.applyPayload({ v: 1, settings: { font: 0 } }, {});
  eq(a.data.settingsSet, true, 'payload con settings toccate (poi tornate ai default) → settingsSet resta');
  eq(a.settingsCrc(), 0x7EE7, 'impostazioni di nuovo ai default');
  eq(new Album(f.st, function () {}).data.settingsSet, true, 'settingsSet sopravvive al riavvio');
  eq(a.plan(hello({ settingsCrc: a.settingsCrc() })).settings, null, 'stesso CRC → niente SETTINGS');
  check(a.plan(hello({ settingsCrc: undefined })).settings !== null, 'CRC assente → SETTINGS');
  check(a.plan(hello({ settingsCrc: null })).settings !== null, 'CRC null → SETTINGS');
  check(a.plan(hello({ settingsCrc: 0 })).settings !== null, 'CRC 0 (≠ 0x7EE7) → SETTINGS');
  check(a.plan(hello({ settingsCrc: (a.settingsCrc() ^ 1) })).settings !== null, 'CRC diverso → SETTINGS');
  eqJson(a.plan(hello({ settingsCrc: 0 })).settings, a.settingsBytes(), 'SETTINGS = blob da 20 byte');
  eq(a.plan(hello({ settingsCrc: 0 })).settings.length, 20, 'SETTINGS: 20 byte');
  /* CRC "sporco" nei bit alti (int32 dall'orologio) */
  eq(a.plan(hello({ settingsCrc: 0x7EE7 | 0x10000 })).settings, null, 'solo i 16 bit bassi contano');
  /* cambiando le impostazioni cambia il CRC */
  a.applyPayload({ v: 1, settings: { layout: 1 } }, {});
  check(a.settingsCrc() !== 0x7EE7, 'CRC cambiato dopo le nuove impostazioni');
  check(a.plan(hello({ settingsCrc: 0x7EE7 })).settings !== null, 'CRC vecchio → SETTINGS');
  eq(a.plan(hello({ settingsCrc: a.settingsCrc() })).settings, null, 'CRC nuovo → niente SETTINGS');
})();

(function () {
  /* watch: snapshot dell'HELLO */
  var f = freshAlbum(), a = f.a;
  var t0 = new Date().getTime();
  a.plan(hello({ valid: [[3, 0x11223344]], maxChunk: 3072, format: 2, settingsCrc: 0x1234 }));
  var w = a.data.watch;
  check(w && w.at >= t0, 'watch.at aggiornato');
  eq(w.format, 2, 'watch.format');
  eq(w.maxChunk, 3072, 'watch.maxChunk');
  eq(w.settingsCrc, 0x1234, 'watch.settingsCrc');
  eq(w.slots.length, 12, 'watch.slots: 12 voci');
  eqJson(w.slots[3], { state: 1, crc: 0x11223344 }, 'watch.slots[3]');
  eqJson(w.slots[0], { state: 0, crc: 0 }, 'watch.slots[0]');
  eqJson(w.foreign, [3], 'watch.foreign');
  eq(JSON.stringify(new Album(f.st, log).data.watch), JSON.stringify(w), 'watch salvato in localStorage (chiave separata)');
  check(typeof f.st.getItem('galleria.v1.watch') === 'string', 'chiave galleria.v1.watch presente');
  (function () {
    var rawAlbum = f.st.getItem('galleria.v1.album');   /* può mancare: plan() non riscrive l'album */
    check(rawAlbum === null || JSON.parse(rawAlbum).watch === undefined, 'watch NON dentro il JSON dell\'album (S5b: non riscritto a ogni HELLO)');
  })();
  /* settingsCrc assente → null nello snapshot */
  a.plan(hello({}));
  eq(a.data.watch.settingsCrc, null, 'watch.settingsCrc = null se l\'HELLO non lo porta');
})();

(function () {
  /* v1.9 (perf 04/09): watch.openMs = apertura del file persist, per l'avviso della config page */
  var f = freshAlbum(), a = f.a;
  eq(a.plan(hello({ openMs: 0 })) && a.data.watch.openMs, 0, 'watch.openMs = 0 (file sano)');
  a.plan(hello({ openMs: 2150 }));
  eq(a.data.watch.openMs, 2150, 'watch.openMs dal HELLO');
  eq(a.state().watch.openMs, 2150, 'state(): openMs esposto alla config page');
  check(a.state().watch.at > 0, 'state(): `at` dello snapshot esposto');
  a.plan(hello({}));
  eq(a.data.watch.openMs, null, 'watch.openMs = null se l\'HELLO non lo porta (orologio vecchio)');
  eq(a.state().watch.openMs, null, 'state(): openMs null se non noto');
  a.plan(hello({ openMs: 0x12345 }));
  eq(a.data.watch.openMs, 0x2345, 'watch.openMs mascherato a 16 bit');
  a.plan(hello({ openMs: 'x' }));
  eq(a.data.watch.openMs, null, 'watch.openMs non numerico → null');
  a.plan(hello({ openMs: 900 }));
  eq(JSON.parse(f.st.getItem('galleria.v1.watch')).openMs, 900, 'openMs salvato nella chiave watch');
  /* snapshot scritto prima della v1.9: resta valido, openMs null (nessun avviso) */
  f.st.setItem('galleria.v1.watch', JSON.stringify({ at: 1, format: 1, maxChunk: 4096, settingsCrc: 1, slots: [], foreign: [] }));
  var a2 = new Album(f.st, log);
  check(a2.data.watch !== null, 'snapshot pre-v1.9 ancora valido');
  eq(a2.data.watch.openMs, null, 'snapshot pre-v1.9: openMs null');
  eq(a2.state().watch.openMs, null, 'state() di un album pre-v1.9: openMs null');
})();

(function () {
  /* HELLO malformati: nessuna eccezione */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1)] }, {});
  var p = a.plan({ format: 1 });
  eq(p.photos.length, 1, 'HELLO senza slots: la foto va inviata (orologio vuoto)');
  eq(a.data.watch.slots.length, 12, 'HELLO senza slots: watch riempito di slot vuoti');
  p = a.plan({ format: 1, slots: [] });
  eq(p.photos.length, 1, 'HELLO con slots vuoto');
  p = a.plan({ format: 1, slots: [{ state: 1, crc: C6 }] });
  eq(p.photos.length, 0, 'HELLO con un solo slot: quello conta');
  p = a.plan({ format: 1, slots: [null, undefined, 3] });
  eq(p.photos.length, 1, 'HELLO con slot non oggetti');
  p = a.plan({ format: 1, slots: [{ state: 1 }] });
  eq(p.photos.length, 1, 'slot VALID senza crc → crc 0 ≠ il nostro → da inviare');
  eq(a.plan({ format: 1, maxChunk: undefined, slots: [] }).photos.length, 1, 'maxChunk assente');
  eq(a.data.watch.maxChunk, 0, 'watch.maxChunk = 0 se assente');
})();

(function () {
  /* caso limite: impostazioni il cui crc16 vale 0 — "CRC 0" è un valore legittimo, non
   * "campo assente": con settingsCrc null il blob va mandato lo stesso, con settingsCrc 0 no. */
  var f = freshAlbum(), a = f.a;
  var zero = { layout: 0, font: 0, clock_mode: 1, leading_zero: 0, text_color: 1, outline: 1,
               interval_min: 5, order: 0, shake_next: 1, info_row: 8 };
  a.applyPayload({ v: 1, settings: zero }, {});
  eq(a.settingsCrc(), 0, 'impostazioni con crc16 = 0 (caso limite costruito apposta)');
  check(a.plan(hello({ settingsCrc: null })).settings !== null,
        'settingsCrc null con crc locale 0 → SETTINGS inviate (null ≠ 0)');
  check(a.plan(hello({ settingsCrc: undefined })).settings !== null,
        'settingsCrc assente con crc locale 0 → SETTINGS inviate');
  eq(a.plan(hello({ settingsCrc: 0 })).settings, null,
     'settingsCrc 0 con crc locale 0 → niente SETTINGS');
  eq(a.plan(hello({ settingsCrc: 1 })).settings !== null, true,
     'settingsCrc 1 con crc locale 0 → SETTINGS inviate');
})();

/* ============================================================ 8. onDone */

sec('8. onDone(summary)');

(function () {
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(3, 2, 1)] }, {});
  a.applyPayload({ v: 1, deleted: [0, 3] }, {});
  eq(a.data.orderDirty, true, 'orderDirty prima di onDone');
  eqJson(a.data.deleted, [0, 3], 'due eliminazioni pendenti');
  a.onDone({ order: 'OK' });
  eq(a.data.orderDirty, true, 'order OK senza un piano che lo abbia mandato: orderDirty resta (S5b, orderGen)');
  (function () {
    /* riordino DOPO il piano (Save durante la sync): l'OK dell'ALBUM_ORDER vecchio non azzera orderDirty */
    var f2 = freshAlbum(), a2 = f2.a;
    a2.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(3, 2, 1)], order: [0, 3] }, {});
    var p1 = a2.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a2.settingsCrc() }));
    check(p1.order !== null, 'piano con ALBUM_ORDER (orderDirty)');
    a2.applyPayload({ v: 1, order: [3, 0] }, {});
    a2.onDone({ order: 'OK' });
    eq(a2.data.orderDirty, true, 'order OK di un piano superato da un riordino: orderDirty resta');
    var p2 = a2.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a2.settingsCrc() }));
    eqJson(p2.order.slice(0, 2), [3, 0], 'il piano nuovo manda l\'ordine nuovo');
    a2.onDone({ order: 'OK' });
    eq(a2.data.orderDirty, false, 'order OK del piano corrente → orderDirty falso');
  })();
  a.plan(hello({ valid: [[0, C6], [3, C6]], settingsCrc: a.settingsCrc() }));
  a.onDone({ order: 'OK' });
  eq(a.data.orderDirty, false, 'order OK del piano corrente → orderDirty falso');
  eqJson(a.data.deleted, [0, 3], 'order OK: le eliminazioni restano');
  a.onDone({ deletes: ['3:OK'] });
  eqJson(a.data.deleted, [0], 'delete 3 OK → fuori da deleted');
  a.onDone({ deletes: ['0:BAD_FORMAT'] });
  eqJson(a.data.deleted, [0], 'delete 0 fallito → resta');
  a.onDone({ deletes: ['0:OK', '9:OK', 'x:OK', '0:OK'] });
  eqJson(a.data.deleted, [], 'delete 0 OK → fuori; valori strani ignorati');
  /* stato salvato */
  eq(JSON.stringify(new Album(f.st, log).data.deleted), '[]', 'onDone salva l\'album');
  /* summary null/strani: niente */
  a.applyPayload({ v: 1, photos: [entry(7, 9, 1)] }, {});
  a.onDone(null); a.onDone(undefined); a.onDone({}); a.onDone({ order: 'BAD' }); a.onDone({ deletes: null });
  eq(a.data.orderDirty, true, 'summary null/vuoto: orderDirty invariato');
  a.plan(hello({ settingsCrc: a.settingsCrc() }));
  a.onDone({ order: 'OK', deletes: [] });
  eq(a.data.orderDirty, false, 'order OK con deletes vuoto (piano corrente)');
  /* order OK quando orderDirty è già falso: nessuna scrittura inutile */
  var setsBefore = f.st.sets;
  a.onDone({ order: 'OK' });
  eq(f.st.sets - setsBefore, 0, 'onDone senza cambiamenti non riscrive il JSON');
  /* onPhotoResult non lancia; S6: un esito OK aggiorna SOLO lo snapshot dell'HELLO (watch.slots[k]
   * → VALID con il CRC inviato, una scrittura della chiave watch), un esito fallito non tocca nulla */
  var snap = JSON.stringify(a.state());
  var w0 = JSON.stringify(a.data.watch.slots[0]);
  var wsets = f.st.sets;
  a.onPhotoResult({ slot: 0, crc: 0xDEADBEEF }, true, 0);
  eq(JSON.stringify(a.data.watch.slots[0]), JSON.stringify({ state: 1, crc: 0xDEADBEEF }), 'S6: esito OK → slot VALID nello snapshot');
  eq(f.st.sets - wsets, 1, 'S6: esito OK → una scrittura (snapshot)');
  var s2 = JSON.parse(JSON.stringify(a.state()));
  s2.watch.slots[0] = JSON.parse(w0);
  eq(JSON.stringify(s2), snap, 'S6: esito OK tocca solo watch.slots[0]');
  wsets = f.st.sets;
  var snapOk = JSON.stringify(a.state());
  a.onPhotoResult({ slot: 3 }, false, 1);
  a.onPhotoResult({ slot: 12 }, true, 0);
  a.onPhotoResult(null, true, 0);
  eq(JSON.stringify(a.state()), snapOk, 'esito fallito / slot non valido / photo null: stato invariato');
  eq(f.st.sets - wsets, 0, 'esito fallito: nessuna scrittura');
  /* S6: ALBUM_DELETE k OK → slot k vuoto nello snapshot (anche se non era in deleted) e via da foreign */
  a.data.watch.foreign = [0, 5];
  wsets = f.st.sets;
  a.onDone({ deletes: ['0:OK', '5:STORAGE_ERR'] });
  eq(JSON.stringify(a.data.watch.slots[0]), JSON.stringify({ state: 0, crc: 0 }), 'S6: delete OK → slot vuoto nello snapshot');
  eq(a.data.watch.foreign.join(','), '5', 'S6: delete OK → via da foreign; delete fallita resta');
  eq(f.st.sets - wsets, 1, 'S6: delete OK → una scrittura (snapshot, album invariato)');
  /* snapshot assente (nessun HELLO): nessun errore, nessuna scrittura */
  a.data.watch = undefined;
  wsets = f.st.sets;
  a.onPhotoResult({ slot: 0, crc: 1 }, true, 0);
  a.onDone({ deletes: ['0:OK'] });
  eq(f.st.sets - wsets, 0, 'S6: senza snapshot nessuna scrittura');
})();

/* ================================================= 9. riavvio (round trip) */

sec('9. riavvio del PKJS');

(function () {
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 0x111, 1), entry(0, 0x111, 2), entry(5, 0x222, 1, { name: 'x' })],
                   order: [5, 0], settings: { layout: 1, font: 2, interval_min: 15 } }, {});
  a.applyPayload({ v: 1, deleted: [7] }, {});
  a.plan(hello({ valid: [[9, 3]], settingsCrc: 0 }));
  var before = JSON.stringify(a.state());
  var a2 = new Album(f.st, log);
  eq(JSON.stringify(a2.state()), before, 'riavvio: stesso stato (round trip JSON)');
  eq(a2.count(), 2, 'riavvio: due foto');
  eqJson(a2.data.order, [5, 0], 'riavvio: ordine');
  eq(a2.data.settings.layout, 1, 'riavvio: impostazioni');
  eq(a2.settingsCrc(), a.settingsCrc(), 'riavvio: stesso CRC delle impostazioni');
  eq(a2.hasPayload(0, 2), true, 'riavvio: payload ancora al loro posto');
  eq(a2.summary(), a.summary(), 'riavvio: stesso summary');
  /* e il piano è identico */
  var h = hello({ valid: [[0, C6]], settingsCrc: a.settingsCrc() });
  eqJson(planSlots(a2.plan(h)), planSlots(a.plan(h)), 'riavvio: stesso piano');
})();

/* ============================================== 10. API varie */

sec('10. state/count/summary/reset');

(function () {
  var f = freshAlbum(), a = f.a;
  check(typeof a.summary() === 'string' && a.summary().length > 0, 'summary() su album vuoto');
  eq(a.count(), 0, 'count() su album vuoto');
  check(a.state().v === 1, 'state().v');
  a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(0, 1, 2), entry(3, 2, 1)] }, {});
  eq(a.count(), 2, 'count()');
  check(a.summary().indexOf('2 foto') === 0, 'summary(): conteggio (' + a.summary() + ')');
  check(a.summary().indexOf('0:61') >= 0, 'summary(): due formati per lo slot 0');
  eqJson(a.state().order, [0, 3], 'state().order');
  check(a.state().order !== a.data.order, 'state().order è una copia');
  check(a.state().deleted !== a.data.deleted, 'state().deleted è una copia');
  /* summary NON rilegge i payload (45 KB l'uno): niente marcatore "?" (revisione S5b) */
  f.st.removeItem(PKEY(3, 1));
  check(a.summary().indexOf('3:6') >= 0 && a.summary().indexOf('?') < 0, 'summary(): nessuna rilettura dei payload (' + a.summary() + ')');
  eq(a.hasPayload(3, 1), false, 'hasPayload dice il vero');
  /* reset */
  a.plan(hello({}));
  a.applyPayload({ v: 1, deleted: [9] }, {});
  check(f.st.keys().length >= 3, 'prima del reset ci sono chiavi');
  a.reset();
  eqJson(f.st.keys(), [], 'reset(): tutte le chiavi galleria.v1.* rimosse');
  eq(a.count(), 0, 'reset(): album vuoto');
  eqJson(a.data.order, [], 'reset(): ordine vuoto');
  eqJson(a.data.deleted, [], 'reset(): eliminazioni azzerate');
  eq(a.data.watch, null, 'reset(): watch azzerato');
  eq(a.data.orderDirty, false, 'reset(): orderDirty falso');
  eqJson(a.data.settings, Album.defaultSettings(), 'reset(): impostazioni di default');
  /* dopo il reset l'album funziona ancora */
  a.applyPayload({ v: 1, photos: [entry(1, 5, 1)] }, {});
  eq(a.count(), 1, 'dopo il reset si può riempire di nuovo');
  eq(new Album(f.st, log).count(), 1, 'dopo il reset il salvataggio funziona');
})();

(function () {
  /* costanti esportate */
  eq(Album.MAX_SLOTS, 12, 'MAX_SLOTS');
  eq(Album.FMT_RAW6, 1, 'FMT_RAW6');
  eq(Album.FMT_RAW1, 2, 'FMT_RAW1');
  eq(Album.FMT_LEN[1], 34200, 'FMT_LEN raw6');
  eq(Album.FMT_LEN[2], 3024, 'FMT_LEN raw1');
  eq(Album.KEY, 'galleria.v1.album', 'chiave dell\'album');
  eq(Album.payloadKey(3, 2), 'galleria.v1.p3.2', 'chiave del payload');
})();

/* ================================= 11. campo `stored` dei metadati (S7, F12) */

sec('11. campo stored (F12): il piano non rilegge i payload');

/* 11.1 — plan()/summary()/state()/count() su un album pieno: nessun getItem sulle chiavi dei payload
 * (45,6 KB l'una su emery: erano 12 letture per HELLO). */
(function () {
  var f = freshAlbum(), a = f.a, st = f.st, list = [], k, nStored = 0;
  for (k = 0; k < 12; k++) { list.push(entry(k, 100 + k, 1)); }
  a.applyPayload({ v: 1, photos: list }, {});
  eq(a.count(), 12, '12 foto: album pieno');
  for (k = 0; k < 12; k++) { if (pstored(a, k, 1) === true) { nStored++; } }
  eq(nStored, 12, '12 foto: stored true su tutti i formati scritti');
  st.resetReads();
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eq(p.photos.length, 12, 'plan con 12 foto: tutte da inviare');
  eq(st.payloadReads(), 0, 'plan con 12 foto: 0 letture delle chiavi p<slot>.<fmt>');
  eq(st.readsOf(PKEY(0, 1)) + st.readsOf(PKEY(11, 1)), 0, 'plan: nessuna lettura nemmeno del primo/ultimo payload');
  st.resetReads();
  a.summary(); a.state(); a.count();
  eq(st.payloadReads(), 0, 'summary()/state()/count(): 0 letture dei payload');
  /* orologio aggiornato: piano vuoto, sempre senza letture */
  var valid = [];
  for (k = 0; k < 12; k++) { valid.push([k, C6]); }
  st.resetReads();
  var p2 = a.plan(hello({ valid: valid, settingsCrc: a.settingsCrc() }));
  eq(p2.photos.length, 0, 'plan: niente da inviare');
  eq(st.payloadReads(), 0, 'plan (niente da fare): 0 letture dei payload');
  /* le foto del piano leggono il payload SOLO quando il motore chiama load() */
  st.resetReads();
  var got = loadCrc(p);
  eq(got, C6, 'load(): consegna i byte');
  eq(st.readsOf(PKEY(0, 1)), 1, 'load(): una sola lettura, e solo della sua chiave');
  eq(st.payloadReads(), 1, 'load(): nessun altro payload letto');
})();

/* 11.2 — applyPayload: idempotente = 0 letture; foto nuova = 0 letture (il `prev` del rollback si
 * rilegge solo se i metadati dicono che un payload c'è). */
(function () {
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1), entry(2, 0x1234, 2)] }, {});
  st.resetReads();
  var r = a.applyPayload({ v: 1, photos: [entry(2, 0x1234, 1), entry(2, 0x1234, 2)] }, {});
  eq(r.changed, false, 'applyPayload idempotente: nessun cambiamento');
  eq(st.payloadReads(), 0, 'applyPayload idempotente: 0 letture dei payload (decide su stored)');
  eqJson(r.updated, [], 'applyPayload idempotente: updated vuoto');
  /* foto nuova in uno slot vuoto: niente da salvare per il rollback, niente da rileggere */
  st.resetReads();
  a.applyPayload({ v: 1, photos: [entry(5, 0x9999, 1)] }, {});
  eq(st.payloadReads(), 0, 'foto nuova in slot vuoto: 0 letture dei payload');
  eq(pstored(a, 5, 1), true, 'foto nuova: stored true');
  /* sostituzione: si rilegge SOLO la chiave che si sta per sovrascrivere (rollback F6/F8) */
  st.resetReads();
  a.applyPayload({ v: 1, photos: [entryB(5, 0xAAAA, 1)] }, {});
  eq(st.readsOf(PKEY(5, 1)), 1, 'sostituzione: una lettura della chiave sovrascritta (prev del rollback)');
  eq(st.payloadReads(), 1, 'sostituzione: nessun altro payload letto');
  /* voce dev "solo metadati": stored false e nessuna lettura */
  st.resetReads();
  a.applyPayload({ v: 1, photos: [{ slot: 8, photo_id: 0x77, fmt: 1, len: LEN6, crc: C6, url: '/photo/8.raw6' }] }, { allowUrl: true });
  eq(pstored(a, 8, 1), false, 'voce dev senza data: stored false');
  eq(st.payloadReads(), 0, 'voce dev senza data: 0 letture dei payload');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'stored: riavvio identico alla RAM');
})();

/* 11.3 — load() con il payload sparito e `stored` true: via i metadati di QUEL formato, errore, e il
 * piano successivo non la contiene (nessun ciclo di retry). */
(function () {
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [entry(1, 0x55, 1), entry(1, 0x55, 2), entry(4, 0x66, 1)] }, {});
  st.removeItem(PKEY(1, 1));                       /* il sistema ha ripulito il localStorage */
  var n0 = LOGS.length;
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [1, 4], 'payload sparito: il piano la contiene ancora (i metadati dicono stored)');
  var err = 'nessuno';
  p.photos[0].load(function (e) { err = e; });
  eq(err, 'payload assente', 'payload sparito: load() → "payload assente"');
  check(logsSince(n0).indexOf('payload locale corrotto (payload assente)') >= 0, 'payload sparito: log del _dropCorrupt');
  eq(pstored(a, 1, 1), undefined, 'payload sparito: metadati del formato 1 rimossi');
  eq(pstored(a, 1, 2), true, 'payload sparito: l\'ALTRO formato resta (stored true)');
  eq(pid(a, 1), 0x55, 'payload sparito: la foto resta (ha ancora il formato 2)');
  var p2 = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p2), [4], 'payload sparito: il piano successivo NON la ripropone');
  eq(new Album(st, log).data.photos[1].fmts[1], undefined, 'payload sparito: la rimozione è su disco');
  /* unico formato: sparisce la foto e l'ordine si ripulisce */
  st.removeItem(PKEY(4, 1));
  var p3 = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p3), [4], 'unico formato: nel piano');
  p3.photos[0].load(function (e) { err = e; });
  eq(err, 'payload assente', 'unico formato: load() → errore');
  eq(a.data.photos[4], null, 'unico formato: la foto sparisce');
  eq(a.data.order.indexOf(4), -1, 'unico formato: via anche dall\'ordine');
  eqJson(planSlots(a.plan(hello({ settingsCrc: a.settingsCrc() }))), [], 'unico formato: piano vuoto');
})();

/* 11.4 — migrazione degli album scritti prima di S7 (senza il campo): una sonda per formato, UNA
 * volta sola, poi il JSON viene riscritto (`v` resta 1). */
(function () {
  var photos = [], k, s0, a, st;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = rec(0x11, C6, C1);                   /* due formati, payload presenti */
  photos[3] = rec(0x22, C6);                       /* payload mai scritto (o perso) */
  s0 = storedAlbum({ photos: photos, order: [0, 3] });
  st = s0.st;
  st.setItem(PKEY(0, 1), R6); st.setItem(PKEY(0, 2), R1);
  check(st.mem[Album.KEY].indexOf('stored') < 0, 'migrazione: il JSON di partenza non ha il campo stored');
  st.resetReads();
  var w0 = st.writesOf(Album.KEY), n0 = LOGS.length;
  a = s0.load();
  eq(pstored(a, 0, 1), true, 'migrazione: payload presente → stored true (fmt 1)');
  eq(pstored(a, 0, 2), true, 'migrazione: payload presente → stored true (fmt 2)');
  eq(pstored(a, 3, 1), false, 'migrazione: payload assente → stored false');
  eq(st.payloadReads(), 3, 'migrazione: esattamente una sonda per formato (3 letture)');
  eq(st.readsOf(PKEY(0, 1)), 1, 'migrazione: una sola lettura di p0.1');
  eq(st.writesOf(Album.KEY) - w0, 1, 'migrazione: il JSON viene riscritto una volta');
  check(logsSince(n0).indexOf('migrazione: campo stored sondato per 3 formati') >= 0, 'migrazione: log');
  check(st.mem[Album.KEY].indexOf('"stored":true') >= 0 && st.mem[Album.KEY].indexOf('"stored":false') >= 0,
        'migrazione: il JSON riscritto porta il campo');
  eq(JSON.parse(st.mem[Album.KEY]).v, 1, 'migrazione: v resta 1');
  /* seconda lettura: nessuna sonda, nessuna riscrittura */
  st.resetReads();
  var w1 = st.writesOf(Album.KEY), a2 = s0.load();
  eq(st.payloadReads(), 0, 'migrazione: al secondo caricamento nessuna sonda');
  eq(st.writesOf(Album.KEY) - w1, 0, 'migrazione: al secondo caricamento nessuna riscrittura');
  eq(pstored(a2, 0, 1), true, 'migrazione: stored riletto dal JSON');
  eq(pstored(a2, 3, 1), false, 'migrazione: stored false riletto dal JSON');
  /* e il piano si comporta come deve: la foto senza payload viene saltata, l'altra no */
  st.resetReads();
  var n1 = LOGS.length, p = a2.plan(hello({ settingsCrc: a2.settingsCrc() }));
  eqJson(planSlots(p), [0], 'migrazione: il piano manda solo la foto con il payload');
  check(logsSince(n1).indexOf('nessun loader') >= 0, 'migrazione: log "nessun loader" per la foto senza payload');
  eq(st.payloadReads(), 0, 'migrazione: il piano non legge i payload');
  /* stored non booleano nel JSON = campo assente (da sondare) */
  photos[0] = { id: 0x11, fmts: { 1: { len: LEN6, crc: C6, stored: 'sì' } } };
  photos[3] = null;
  var s1 = storedAlbum({ photos: photos, order: [0] });
  s1.st.setItem(PKEY(0, 1), R6);
  eq(s1.load().data.photos[0].fmts[1].stored, true, 'migrazione: stored non booleano → risondato');
  var s2 = storedAlbum({ photos: photos, order: [0] });
  eq(s2.load().data.photos[0].fmts[1].stored, false, 'migrazione: stored non booleano senza payload → false');
  /* migrazione con storage che lancia in lettura: nessuna eccezione e — revisione S7 — il campo
   * resta NON DECISO (null). Prima ci finiva `false` per sempre: la foto non sarebbe mai più stata
   * pianificata. Il resto del caso sta in 11.7. */
  (function () {
    var s3 = storedAlbum({ photos: photos, order: [0] });
    throwOnPayloads(s3.st, true);
    eq(s3.load().data.photos[0].fmts[1].stored, null, 'migrazione: getItem che lancia → stored non deciso (null)');
  })();
})();

/* 11.5 — loader dev: il payload scaricato viene registrato (`stored` true) e salvato; un payload
 * corrotto rimette `stored` a false senza buttare i metadati (la foto si può riscaricare). */
(function () {
  var f = freshAlbum(), a = f.a, st = f.st;
  a.applyPayload({ v: 1, photos: [{ slot: 6, photo_id: 0x99, fmt: 1, len: LEN6, crc: C6, url: '/photo/6.raw6' }] }, { allowUrl: true });
  eq(pstored(a, 6, 1), false, 'dev: voce solo metadati, stored false');
  a.setLoader(function (slot, fmt, cb) { cb(null, R6); });
  var p = a.plan(hello({ settingsCrc: a.settingsCrc() })), got = null;
  eqJson(planSlots(p), [6], 'dev: con il loader la foto è nel piano');
  p.photos[0].load(function (e, b) { got = e ? ('ERR ' + e) : b.length; });
  eq(got, LEN6, 'dev: load() consegna i byte scaricati');
  eq(pstored(a, 6, 1), true, 'dev: dopo il download stored diventa true');
  eq(new Album(st, log).data.photos[6].fmts[1].stored, true, 'dev: stored true anche su disco (JSON salvato)');
  /* senza loader (telefono) la foto ora è pianificabile da sola */
  var a2 = new Album(st, log);
  st.resetReads();
  eqJson(planSlots(a2.plan(hello({ settingsCrc: a2.settingsCrc() }))), [6], 'dev→telefono: pianificata senza loader');
  eq(st.payloadReads(), 0, 'dev→telefono: sempre senza letture dei payload');
  /* payload locale corrotto CON loader: metadati conservati, stored false */
  st.mem[PKEY(6, 1)] = corruptB64(R6);
  a.data.photos[6].fmts[1].stored = true;
  var p2 = a.plan(hello({ settingsCrc: a.settingsCrc() })), err = 'nessuno';
  a.setLoader(function (slot, fmt, cb) { cb('rete'); });
  p2.photos[0].load(function (e) { err = e; });
  check(typeof err === 'string' && err.indexOf('corrotto') >= 0, 'dev: payload corrotto → errore (' + err + ')');
  eq(pid(a, 6), 0x99, 'dev: con il loader i metadati restano');
  eq(pstored(a, 6, 1), false, 'dev: payload corrotto → stored torna false (invariante stored ⇒ payload su disco)');
  eq(new Album(st, log).data.photos[6].fmts[1].stored, false, 'dev: stored false salvato su disco');
})();

/* 11.6 — REGRESSIONE (revisione S7): due voci per lo STESSO slot (una per formato) di una foto
 * NUOVA + JSON che non si scrive. I byte da rimettere nel rollback vanno decisi sui metadati con
 * cui lo slot è ENTRATO nella chiamata: alla seconda voce `d.photos[slot]` è già il record nuovo
 * (fmts vuoto per l'altro formato) mentre sul disco c'è ancora il payload della foto VECCHIA (la
 * rimozione è solo PENDENTE, si esegue dopo _save()). Decidendolo su quel record `prev` veniva null
 * e il rollback RIMUOVEVA il payload della vecchia: metadati riletti con `stored` true e nessun
 * byte = foto zombie (pianificata a ogni HELLO, buttata da load()). */
(function () {
  var st = memStorage(), a = new Album(st, log), n0, before, keysBefore, r, p, n1;
  a.applyPayload({ v: 1, photos: [entry(3, 0x1111, 1), entry(3, 0x1111, 2)] }, {});
  eq(st.mem[PKEY(3, 1)] === R6 && st.mem[PKEY(3, 2)] === R1, true, 'zombie: A di partenza con due payload');
  before = JSON.stringify(a.state().photos);
  keysBefore = st.keys().join(',');
  st.failPattern = ALBUM_RE;                 /* il JSON non si scrive: SOLO da questa applyPayload in poi */
  n0 = LOGS.length;
  r = a.applyPayload({ v: 1, photos: [entryB(3, 0x2222, 1), entryB(3, 0x2222, 2)] }, {});
  eq(r.ok, false, 'zombie: ok false');
  eq(r.changed, false, 'zombie: changed false');
  eqJson(r.added, [], 'zombie: added vuoto');
  eqJson(r.errors, [ROLLED_BACK], 'zombie: il solo errore è l\'annullamento');
  check(logsSince(n0).indexOf('[album] album non salvato: 2 payload annullati') >= 0, 'zombie: log "2 payload annullati"');
  eq(st.mem[PKEY(3, 1)], R6, 'zombie: p3.1 riportato ai byte di A');
  eq(st.mem[PKEY(3, 2)], R1, 'zombie: p3.2 riportato ai byte di A (NON rimosso)');
  eq(st.keys().join(','), keysBefore, 'zombie: chiavi dello storage invariate');
  eq(pid(a, 3), 0x1111, 'zombie: RAM = A');
  eq(JSON.stringify(a.state().photos), before, 'zombie: RAM = disco (A con due formati)');
  eq(pstored(a, 3, 1), true, 'zombie: stored true sul fmt 1');
  eq(pstored(a, 3, 2), true, 'zombie: stored true sul fmt 2');
  eq(JSON.stringify(new Album(st, log).state().photos), before, 'zombie: riavvio identico alla RAM');
  /* metadati riletti coerenti coi byte: entrambi i formati si consegnano senza _dropCorrupt */
  st.failPattern = null;
  n1 = LOGS.length;
  p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [3], 'zombie: il piano manda A (fmt 1)');
  eq(loadCrc(p), C6, 'zombie: load() consegna i byte di A');
  var p2 = a.plan(hello({ format: 2, settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p2), [3], 'zombie: il piano manda A anche in raw1');
  eq(loadCrc(p2), C1, 'zombie: load() consegna i byte raw1 di A (il payload c\'è ancora)');
  check(logsSince(n1).indexOf('corrotto') < 0 && logsSince(n1).indexOf('assente') < 0, 'zombie: nessun _dropCorrupt, nessun "payload assente"');
  eq(pstored(a, 3, 2), true, 'zombie: il fmt 2 è ancora inviabile (nessuno zombie)');
})();

(function () {
  /* stesso caso con le voci in ordine inverso (fmt 2 prima) e con la vecchia che aveva un solo
   * formato: il payload dell'altro formato non esiste, `prev` deve restare null senza letture */
  var st = memStorage(), a = new Album(st, log), r;
  a.applyPayload({ v: 1, photos: [entry(5, 0x1111, 1), entry(5, 0x1111, 2)] }, {});
  st.failPattern = ALBUM_RE;
  r = a.applyPayload({ v: 1, photos: [entryB(5, 0x2222, 2), entryB(5, 0x2222, 1)] }, {});
  eq(r.ok, false, 'zombie (ordine inverso): ok false');
  eq(st.mem[PKEY(5, 1)] === R6 && st.mem[PKEY(5, 2)] === R1, true, 'zombie (ordine inverso): entrambi i payload di A ripristinati');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'zombie (ordine inverso): riavvio identico');
  /* vecchia con il solo fmt 1: la chiave p6.2 non è mai esistita, il rollback la rimuove */
  var st2 = memStorage(), a2 = new Album(st2, log);
  a2.applyPayload({ v: 1, photos: [entry(6, 0x1111, 1)] }, {});
  st2.failPattern = ALBUM_RE;
  st2.resetReads();
  var r2 = a2.applyPayload({ v: 1, photos: [entryB(6, 0x2222, 1), entryB(6, 0x2222, 2)] }, {});
  eq(r2.ok, false, 'zombie (un solo formato prima): ok false');
  eq(st2.mem[PKEY(6, 1)], R6, 'zombie (un solo formato prima): p6.1 = byte di A');
  eq(st2.has(PKEY(6, 2)), false, 'zombie (un solo formato prima): p6.2 rimosso (non esisteva)');
  eq(st2.readsOf(PKEY(6, 2)), 0, 'zombie (un solo formato prima): nessuna lettura di una chiave che i metadati dicono assente');
  eq(st2.readsOf(PKEY(6, 1)), 1, 'zombie (un solo formato prima): una sola lettura del payload sovrascritto');
  eq(JSON.stringify(new Album(st2, log).state().photos), JSON.stringify(a2.state().photos), 'zombie (un solo formato prima): riavvio identico');
})();

(function () {
  /* variante dev della stessa trappola: prima voce "solo metadati" (url) della foto NUOVA, seconda
   * voce con i dati per l'ALTRO formato. La prima voce sostituisce il record senza scrivere niente
   * (nessuna prevOf): se i metadati originali non sono già stati fotografati, la seconda voce li
   * legge dal record nuovo e il rollback butta il payload della vecchia. */
  var st = memStorage(), a = new Album(st, log), r;
  a.applyPayload({ v: 1, photos: [entry(7, 0x1111, 1), entry(7, 0x1111, 2)] }, {});
  st.failPattern = ALBUM_RE;
  r = a.applyPayload({ v: 1, photos: [{ slot: 7, photo_id: 0x2222, fmt: 1, len: LEN6, crc: C6b, url: '/photo/7.raw6' },
                                      entryB(7, 0x2222, 2)] }, { allowUrl: true });
  eq(r.ok, false, 'zombie (url + data): ok false');
  eq(st.mem[PKEY(7, 1)], R6, 'zombie (url + data): p7.1 di A intatto (rimozione pendente non eseguita)');
  eq(st.mem[PKEY(7, 2)], R1, 'zombie (url + data): p7.2 riportato ai byte di A');
  eq(pid(a, 7), 0x1111, 'zombie (url + data): RAM = A');
  eq(pstored(a, 7, 2), true, 'zombie (url + data): stored true e payload sul disco');
  eq(JSON.stringify(new Album(st, log).state().photos), JSON.stringify(a.state().photos), 'zombie (url + data): riavvio identico');
})();

(function () {
  /* due scritture sulla STESSA chiave in una chiamata: i byte originali si leggono UNA volta sola
   * (45,6 KB l'una; il rollback in ordine inverso finisce comunque sull'originale) */
  var st = memStorage(), a = new Album(st, log), r;
  a.applyPayload({ v: 1, photos: [entry(9, 0x1111, 1)] }, {});
  st.failPattern = ALBUM_RE;
  st.resetReads();
  r = a.applyPayload({ v: 1, photos: [entryB(9, 0x2222, 1), entry(9, 0x3333, 1)] }, {});
  eq(r.ok, false, 'doppia scrittura: ok false');
  eq(st.readsOf(PKEY(9, 1)), 1, 'doppia scrittura: una sola lettura dei byte originali');
  eq(st.mem[PKEY(9, 1)], R6, 'doppia scrittura: la chiave torna ai byte originali');
})();

/* 11.7 — sonda `stored` a TRE esiti (revisione S7): true / false / null quando getItem lancia. Un
 * errore di lettura transitorio non deve diventare un `false` permanente (foto mai più inviata):
 * il campo resta da sondare, la migrazione non è fatta e plan() ci riprova una volta sola. */
(function () {
  var photos = [], k, s0, st, a, w0, n0, p;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = rec(0x11, C6);                        /* album pre-S7: nessun campo stored */
  s0 = storedAlbum({ photos: photos, order: [0] });
  st = s0.st;
  st.setItem(PKEY(0, 1), R6);                       /* il payload C'È: un `false` sarebbe una bugia */
  throwOnPayloads(st, true);
  st.resetReads();
  w0 = st.writesOf(Album.KEY); n0 = LOGS.length;
  a = s0.load();
  eq(pstored(a, 0, 1), null, 'sonda che lancia: stored non deciso');
  eq(st.readsOf(PKEY(0, 1)), 1, 'sonda che lancia: una sola sonda al caricamento');
  eq(st.writesOf(Album.KEY) - w0, 0, 'sonda che lancia: il JSON non viene riscritto (migrazione non fatta)');
  check(logsSince(n0).indexOf('sonda del payload slot 0 fmt 1 fallita') >= 0, 'sonda che lancia: log della sonda fallita');
  check(logsSince(n0).indexOf('1 formati non sondabili') >= 0, 'sonda che lancia: log della migrazione rimandata');
  check(st.mem[Album.KEY].indexOf('stored') < 0, 'sonda che lancia: il JSON su disco resta senza il campo');
  /* plan(): riprova la sonda; se lancia ancora la foto salta SOLO per questo piano */
  st.resetReads(); n0 = LOGS.length;
  p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [], 'sonda che lancia: piano senza la foto');
  eq(st.readsOf(PKEY(0, 1)), 1, 'sonda che lancia: una sola sonda anche nel piano');
  check(logsSince(n0).indexOf('stato del payload fmt 1 illeggibile') >= 0, 'sonda che lancia: log "illeggibile"');
  eq(pstored(a, 0, 1), null, 'sonda che lancia: il campo resta da sondare (nessun false permanente)');
  /* lettura tornata a posto: il piano risonda, decide true e salva */
  throwOnPayloads(st, false);
  st.resetReads(); w0 = st.writesOf(Album.KEY);
  p = a.plan(hello({ settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [0], 'sonda ok nel piano: la foto torna pianificata');
  eq(pstored(a, 0, 1), true, 'sonda ok nel piano: stored true');
  eq(st.readsOf(PKEY(0, 1)), 1, 'sonda ok nel piano: una sola lettura');
  eq(st.writesOf(Album.KEY) - w0, 1, 'sonda ok nel piano: l\'esito viene salvato');
  eq(loadCrc(p), C6, 'sonda ok nel piano: load() consegna i byte');
  /* e da lì in poi nessuna lettura: i metadati bastano */
  st.resetReads();
  eqJson(planSlots(a.plan(hello({ settingsCrc: a.settingsCrc() }))), [0], 'sonda decisa: ancora pianificata');
  eq(st.payloadReads(), 0, 'sonda decisa: piano senza letture dei payload');
  eq(new Album(st, log).data.photos[0].fmts[1].stored, true, 'sonda decisa: stored true anche su disco');
})();

(function () {
  /* sonda che lancia al primo caricamento e funziona al secondo: stored true (payload presente) e
   * false (payload assente), JSON riscritto una volta sola */
  var photos = [], k, s0, st, a2;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[0] = rec(0x11, C6);
  photos[3] = rec(0x22, C6);
  s0 = storedAlbum({ photos: photos, order: [0, 3] });
  st = s0.st;
  st.setItem(PKEY(0, 1), R6);                       /* lo slot 3 non ha payload */
  throwOnPayloads(st, true);
  eq(s0.load().data.photos[0].fmts[1].stored, null, 'sonda 2 tentativi: primo caricamento non deciso (slot 0)');
  eq(s0.load().data.photos[3].fmts[1].stored, null, 'sonda 2 tentativi: primo caricamento non deciso (slot 3)');
  throwOnPayloads(st, false);
  st.resetReads();
  var w0 = st.writesOf(Album.KEY);
  a2 = s0.load();
  eq(pstored(a2, 0, 1), true, 'sonda 2 tentativi: al secondo caricamento stored true');
  eq(pstored(a2, 3, 1), false, 'sonda 2 tentativi: payload davvero assente → false');
  eq(st.payloadReads(), 2, 'sonda 2 tentativi: due sonde (una per formato)');
  eq(st.writesOf(Album.KEY) - w0, 1, 'sonda 2 tentativi: JSON riscritto una volta');
  st.resetReads();
  var a3 = s0.load();
  eq(st.payloadReads(), 0, 'sonda 2 tentativi: al terzo caricamento nessuna sonda');
  eq(pstored(a3, 0, 1), true, 'sonda 2 tentativi: stored riletto dal JSON');
})();

(function () {
  /* `stored` non deciso (sonda fallita) + rollback: i byte sul disco ci sono davvero, quindi vanno
   * RIMESSI. Trattare "non deciso" come "assente" farebbe perdere il payload a ogni Save che non
   * riesce a scrivere il JSON. */
  var photos = [], k, s0, st, a, r;
  for (k = 0; k < 12; k++) { photos.push(null); }
  photos[2] = rec(0x33, C6);                        /* album pre-S7, payload presente */
  s0 = storedAlbum({ photos: photos, order: [2] });
  st = s0.st;
  st.setItem(PKEY(2, 1), R6);
  throwOnPayloads(st, true);
  a = s0.load();
  eq(pstored(a, 2, 1), null, 'stored non deciso + rollback: campo non deciso di partenza');
  throwOnPayloads(st, false);
  st.failPattern = ALBUM_RE;
  r = a.applyPayload({ v: 1, photos: [entry(2, 0x33, 1)] }, {});   /* stessi metadati: ramo "payload mancante" */
  eq(r.ok, false, 'stored non deciso + rollback: ok false');
  eq(st.mem[PKEY(2, 1)], R6, 'stored non deciso + rollback: il payload sul disco resta (byte originali rimessi)');
  eq(pstored(a, 2, 1), true, 'stored non deciso + rollback: la rilettura risonda e trova il payload');
  st.failPattern = null;
  eq(new Album(st, log).data.photos[2].fmts[1].stored, true, 'stored non deciso + rollback: riavvio con stored true');
})();

/* ============================================================ 12. S18: specchio, fusione, slot alti */

sec('12. S18/D174+D178: specchio, fusione a tre vie, pageShownSettings, slot alti');

/* Blob di 20 byte come lo scrive l'orologio (sync_proto.c prv_hello), costruito QUI e col CRC di
 * riferimento bit a bit: non passa da settingsBytes, che e' sotto test. */
var W_DEF = { layout: 0, font: 0, clock_mode: 0, leading_zero: 0, text_color: 0, outline: 0, interval_min: 30,
              order: 0, shake_next: 1, info_row: 15, digit_style: 0, lang: 0 };
function wset(over) {
  var o = {}, k;
  for (k in W_DEF) { if (Object.prototype.hasOwnProperty.call(W_DEF, k)) { o[k] = W_DEF[k]; } }
  for (k in (over || {})) { if (Object.prototype.hasOwnProperty.call(over, k)) { o[k] = over[k]; } }
  return o;
}
function wblob(over, patch) {
  var s = wset(over), b, c, k;
  b = [1, s.layout, s.font, s.clock_mode, s.leading_zero, s.text_color, s.outline, s.interval_min & 255,
       s.interval_min >> 8, s.order, s.shake_next, s.info_row, s.digit_style, s.lang, 0, 0, 0, 0];
  for (k in (patch || {})) { if (Object.prototype.hasOwnProperty.call(patch, k)) { b[+k] = patch[k]; } }
  c = refCrc16(b);
  return b.concat([c & 255, c >> 8]);
}
function bcrc(b) { return b[18] | (b[19] << 8); }
/* HELLO di un orologio 1.1.0 con quelle impostazioni */
function whello(over, o) {
  var b = wblob(over), k, h = {};
  for (k in (o || {})) { if (Object.prototype.hasOwnProperty.call(o, k)) { h[k] = o[k]; } }
  h.settings = b; h.settingsCrc = bcrc(b);
  return hello(h);
}
function asciiLogs(n) { return LOGS.slice(n).every(function (l) { return /^[\x20-\x7E]*$/.test(l); }); }
function setsEq(got, over, what) {
  var exp = wset(over), k, bad = [];
  for (k in exp) { if (Object.prototype.hasOwnProperty.call(exp, k) && got[k] !== exp[k]) { bad.push(k + '=' + got[k] + ' (atteso ' + exp[k] + ')'); } }
  check(Object.keys(got).length === 12 && !bad.length, what + ': ' + bad.join(', '));
}

(function () {
  /* decodeSettings: ogni campo al suo offset (valori tutti diversi), intervallo LE su due byte */
  var d = Album.decodeSettings([1, 21, 22, 23, 24, 25, 26, 0xA0, 0x05, 29, 30, 31, 32, 33, 0, 0, 0, 0, 0, 0]);
  eqJson(d, { layout: 21, font: 22, clock_mode: 23, leading_zero: 24, text_color: 25, outline: 26, interval_min: 1440,
              order: 29, shake_next: 30, info_row: 31, digit_style: 32, lang: 33 }, 'decodeSettings: offset di GalSettings');
  eq(Album.decodeSettings(null), null, 'decodeSettings(null)');
  eq(Album.decodeSettings([1, 2, 3]), null, 'decodeSettings di un array corto');
  /* il riferimento di questo file e settingsBytes concordano sui default e su un blob pieno */
  eq(bcrc(wblob()), 0x7EE7, 'blob di riferimento: CRC dei default');
  var full = { layout: 2, font: 5, clock_mode: 2, leading_zero: 1, text_color: 4, outline: 2, interval_min: 720,
               order: 1, shake_next: 0, info_row: 9, digit_style: 3, lang: 6 };
  eqJson(Album.settingsBytes(wset(full)), wblob(full), 'settingsBytes = blob di riferimento');
  setsEq(Album.decodeSettings(wblob(full)), full, 'decodeSettings inversa di settingsBytes');
})();

(function () {
  /* specchio: orologio font 5 / 180 min, telefono mai salvato */
  var f = freshAlbum(), a = f.a, n = LOGS.length, p, w0, h;
  p = a.plan(whello({ font: 5, interval_min: 180 }));
  eq(p.settings, null, 'specchio: nessun SETTINGS nel piano');
  setsEq(a.state().settings, { font: 5, interval_min: 180 }, 'specchio: lo stato per la pagina ha i valori dell\'orologio');
  eq(a.data.settingsSet, false, 'specchio: settingsSet resta falso');
  check(/allineate/.test(logsSince(n)) && asciiLogs(n), 'specchio: riga di log ASCII');
  setsEq(new Album(f.st, log).data.settings, { font: 5, interval_min: 180 }, 'specchio: sopravvive al riavvio del PKJS');
  eq(new Album(f.st, log).data.settingsSet, false, 'specchio: settingsSet falso anche su disco');
  /* HELLO identico: l'album NON si riscrive (solo lo snapshot, come sempre) */
  w0 = f.st.writesOf(Album.KEY); h = f.st.writesOf(Album.WKEY);
  eq(a.plan(whello({ font: 5, interval_min: 180 })).settings, null, 'HELLO identico: nessun SETTINGS');
  eq(f.st.writesOf(Album.KEY) - w0, 0, 'HELLO identico: nessuna scrittura dell\'album');
  eq(f.st.writesOf(Album.WKEY) - h, 1, 'HELLO identico: una scrittura dello snapshot');
  /* secondo HELLO con valori diversi (altro telefono o altro orologio): si riallinea ancora */
  eq(a.plan(whello({ font: 2, layout: 2, interval_min: 720 })).settings, null, 'secondo allineamento: nessun SETTINGS');
  setsEq(a.data.settings, { font: 2, layout: 2, interval_min: 720 }, 'secondo allineamento: valori nuovi');
  eq(a.data.settingsSet, false, 'secondo allineamento: settingsSet falso');
  eq(f.st.writesOf(Album.KEY) - w0, 1, 'secondo allineamento: una sola scrittura dell\'album');
  /* e anche il ritorno ai default si segue */
  a.plan(whello());
  setsEq(a.data.settings, {}, 'orologio tornato ai default: lo specchio lo segue');
  /* album nuovo + orologio ai default: niente da scrivere */
  var f2 = freshAlbum();
  f2.a.plan(whello());
  eq(f2.st.writesOf(Album.KEY), 0, 'telefono e orologio ai default: album mai scritto');
  /* F12: nessuna lettura dei payload delle foto dentro plan, nemmeno quando lo specchio salva */
  var f3 = freshAlbum();
  f3.a.applyPayload({ v: 1, photos: [entry(0, 1, 1), entry(1, 2, 1)] }, {});
  f3.st.resetReads();
  p = f3.a.plan(whello({ font: 4 }));
  eq(p.photos.length, 2, 'F12: due foto nel piano');
  eq(f3.st.payloadReads(), 0, 'F12: lo specchio non legge i payload');
})();

(function () {
  /* rifiuti: impostazioni intatte, nessun SETTINGS, nessuna scrittura dell'album, log ASCII corto */
  function refused(what, h, noLog) {
    var f = freshAlbum(), n = LOGS.length, p = f.a.plan(h), l;
    eq(p.settings, null, what + ': nessun SETTINGS');
    setsEq(f.a.data.settings, {}, what + ': nessun allineamento');
    eq(f.a.data.settingsSet, false, what + ': settingsSet falso');
    eq(f.st.writesOf(Album.KEY), 0, what + ': album non scritto');
    l = LOGS.slice(n).filter(function (x) { return /impostazioni dell'orologio rifiutate/.test(x); });
    eq(l.length, noLog ? 0 : 1, what + ': righe di rifiuto nel log');
    check(asciiLogs(n) && (noLog || l[0].length <= 100), what + ': log ASCII e corto');
  }
  var good = wblob({ font: 5, interval_min: 180 }), b, other = wblob({ font: 2 });
  function h(blob, c) { return hello({ settings: blob, settingsCrc: c }); }
  b = good.slice(); b[2] = 4;                                       /* un byte alterato, CRC in coda = HELLO.CRC */
  refused('CRC che non torna', h(b, bcrc(good)));
  /* due HELLO in coda sull'orologio: tupla CRC del primo, blob (buffer statico) del secondo */
  refused('HELLO incoerente (CRC di un altro)', h(good, bcrc(other)));
  b = good.slice(0, 18).concat([other[18], other[19]]);
  refused('byte 18-19 di un altro blob', h(b, bcrc(good)));
  refused('byte 18-19 di un altro blob, HELLO.CRC uguale a loro', h(b, bcrc(other)));
  b = good.slice(0, 18).concat([good[19], good[18]]);
  refused('CRC del blob in big endian', h(b, bcrc(good)));
  refused('blob di 19 byte', h(good.slice(0, 19), bcrc(good)));
  refused('blob di 21 byte', h(good.concat([0]), bcrc(good)));
  refused('blob vuoto', h([], bcrc(good)));
  refused('HELLO senza CRC', h(good, null));
  refused('byte non numerici', h(good.map(function (x) { return String(x); }), bcrc(good)));
  refused('blob assente (orologio 1.0.0)', h(null, bcrc(good)), true);
  refused('blob undefined', h(undefined, bcrc(good)), true);
  /* CRC giusto ma contenuto non ricodificabile: un valore per volta */
  [['schema 2', { 0: 2 }], ['layout 3', { 1: 3 }], ['font 6', { 2: 6 }], ['clock_mode 3', { 3: 3 }], ['leading_zero 3', { 4: 3 }],
   ['text_color 5', { 5: 5 }], ['outline 3', { 6: 3 }], ['intervallo 1 (hook di debug)', { 7: 1 }],
   ['intervallo 1441', { 7: 0xA1, 8: 5 }], ['order 2', { 9: 2 }], ['shake_next 2', { 10: 2 }], ['info_row 16', { 11: 16 }],
   ['digit_style 4', { 12: 4 }], ['lang 7', { 13: 7 }], ['reserved[0]', { 14: 1 }], ['reserved[3]', { 17: 255 }]
  ].forEach(function (c) {
    var x = wblob({ font: 5 }, c[1]);
    refused(c[0], h(x, bcrc(x)));
  });
  /* CRC-16 uguale ma byte diversi: due reserved scelti in modo che il CRC coincida con quello del blob
   * NORMALIZZATO (il solo confronto dei CRC lo accetterebbe). Il CRC e' lineare: basta cercare una
   * differenza di 3 byte (14..16) che lo lasci invariato. */
  (function () {
    var base = wblob({ font: 5 }), target = bcrc(base), i, j, k, x, found = null, c14, v;
    for (i = 1; i < 256 && !found; i++) {
      c14 = refCrc16(base.slice(0, 14).concat([i]));
      for (j = 0; j < 256 && !found; j++) {
        v = refCrcStep(c14, j);
        for (k = 0; k < 256; k++) {
          if (refCrcStep(refCrcStep(v, k), 0) === target) { found = [i, j, k]; break; }
        }
      }
    }
    check(!!found, 'collisione CRC-16 costruita');
    if (!found) { return; }
    x = base.slice(0, 14).concat(found, [0], base.slice(18));
    eq(refCrc16(x.slice(0, 18)), target, 'collisione: stesso CRC-16 del blob pulito');
    refused('collisione di CRC con reserved non nulli', h(x, target));
  })();
  /* dopo un rifiuto un HELLO buono riallinea; dopo un allineamento un rifiuto non tocca niente */
  var f = freshAlbum();
  f.a.plan(h(good, bcrc(other)));
  f.a.plan(h(good, bcrc(good)));
  setsEq(f.a.data.settings, { font: 5, interval_min: 180 }, 'rifiuto, poi HELLO buono: allineato');
  f.a.plan(h(null, bcrc(other)));
  setsEq(f.a.data.settings, { font: 5, interval_min: 180 }, 'poi un orologio 1.0.0: restano le ultime note');
  eq(f.a.data.settingsSet, false, 'e settingsSet resta falso');
})();
function refCrcStep(c, byte) {
  var k;
  c ^= byte << 8;
  for (k = 0; k < 8; k++) { c = (c & 0x8000) ? (((c << 1) ^ 0x1021) & 0xFFFF) : ((c << 1) & 0xFFFF); }
  return c;
}

(function () {
  /* settingsSet vero: il telefono resta l'autorità */
  var f = freshAlbum(), a = f.a, p, w0;
  a.applyPayload({ v: 1, settings: { font: 2 } }, {});
  eq(a.data.settingsSet, true, 'autorità: settingsSet');
  w0 = f.st.writesOf(Album.KEY);
  p = a.plan(whello({ font: 5, interval_min: 180 }));
  setsEq(a.data.settings, { font: 2 }, 'autorità: nessun allineamento');
  eqJson(p.settings, wblob({ font: 2 }), 'autorità: SETTINGS con i valori del telefono');
  eq(f.st.writesOf(Album.KEY) - w0, 0, 'autorità: album non riscritto dal piano');
  eq(a.plan(whello({ font: 2 })).settings, null, 'autorità: CRC uguale → niente SETTINGS');
  /* Salva invariato di un telefono autorevole: nessun effetto */
  var r = a.applyPayload({ v: 1, settings: wset({ font: 2 }) }, { shown: wset({ font: 2 }) });
  eq(r.changed, false, 'autorità, Salva invariato: changed falso');
  setsEq(a.data.settings, { font: 2 }, 'autorità, Salva invariato: impostazioni uguali');
  eq(a.data.settingsSet, true, 'autorità, Salva invariato: settingsSet resta vero');
})();

(function () {
  /* fusione a tre vie su un telefono specchio */
  function mirror(over) { var f = freshAlbum(); f.a.plan(whello(over)); return f; }
  var W = { font: 5, interval_min: 180, text_color: 2, lang: 3 }, f = mirror(W), a = f.a, r, p, t;
  r = a.applyPayload({ v: 1, settings: wset(W), order: [], deleted: [], photos: [] }, { shown: wset(W), highSlots: true });
  eq(r.ok, true, 'Salva senza toccare nulla: ok');
  eq(r.changed, false, 'Salva senza toccare nulla: changed falso');
  eq(a.data.settingsSet, false, 'Salva senza toccare nulla: resta specchio');
  eq(a.plan(whello(W)).settings, null, 'Salva senza toccare nulla: nessun SETTINGS');
  eq(a.plan(whello({ font: 1 })).settings, null, 'Salva senza toccare nulla: nessun SETTINGS nemmeno se l\'orologio cambia');
  setsEq(a.data.settings, { font: 1 }, 'e lo specchio continua a seguire');
  /* UNA impostazione toccata, per ognuno dei 12 campi */
  [['layout', 2], ['font', 1], ['clock_mode', 2], ['leading_zero', 1], ['text_color', 4], ['outline', 2], ['interval_min', 5],
   ['order', 1], ['shake_next', 0], ['info_row', 0], ['digit_style', 3], ['lang', 0]].forEach(function (c) {
    var g = mirror(W), sent = wset(W), exp = {}, k, q;
    sent[c[0]] = c[1];
    for (k in W) { if (Object.prototype.hasOwnProperty.call(W, k)) { exp[k] = W[k]; } }
    exp[c[0]] = c[1];
    r = g.a.applyPayload({ v: 1, settings: sent }, { shown: wset(W) });
    eq(r.changed, true, c[0] + ' toccato: changed');
    eq(g.a.data.settingsSet, true, c[0] + ' toccato: il telefono diventa l\'autorità');
    q = g.a.plan(whello(W));
    eqJson(q.settings, wblob(exp), c[0] + ' toccato: SETTINGS con quel campo e gli altri dell\'orologio');
    eq(g.a.plan(whello(exp)).settings, null, c[0] + ' toccato: applicato → niente altro SETTINGS');
    eq(new Album(g.st, log).data.settingsSet, true, c[0] + ' toccato: settingsSet su disco');
  });
  /* pagina aperta PRIMA dell'allineamento (shown = default), HELLO arrivato prima del Salva */
  f = mirror(W); a = f.a;
  t = wset(); t.clock_mode = 2;
  a.applyPayload({ v: 1, settings: t }, { shown: wset() });
  setsEq(a.data.settings, { font: 5, interval_min: 180, text_color: 2, lang: 3, clock_mode: 2 }, 'gara pagina/HELLO: cambia solo il campo toccato');
  f = mirror(W); a = f.a;
  r = a.applyPayload({ v: 1, settings: wset() }, { shown: wset() });
  eq(r.changed, false, 'gara pagina/HELLO senza tocchi: nessun effetto');
  setsEq(a.data.settings, W, 'gara pagina/HELLO senza tocchi: impostazioni dell\'orologio intatte');
  /* il campo toccato vale gia' cosi' sull'orologio: scelta espressa, nessun SETTINGS da mandare */
  f = mirror(W); a = f.a;
  r = a.applyPayload({ v: 1, settings: wset({ font: 5 }) }, { shown: wset() });
  eq(r.changed, true, 'campo toccato uguale a quello dell\'orologio: changed (cambia settingsSet)');
  eq(a.data.settingsSet, true, 'campo toccato uguale a quello dell\'orologio: scelta espressa');
  eq(a.plan(whello(W)).settings, null, 'campo toccato uguale a quello dell\'orologio: CRC uguale, niente SETTINGS');
  /* shown assente (PKJS riavviato a pagina aperta): ripiego sulle correnti */
  f = mirror(W); a = f.a;
  eq(a.applyPayload({ v: 1, settings: wset(W) }, {}).changed, false, 'senza shown, valori correnti: nessun effetto');
  eq(a.data.settingsSet, false, 'senza shown, valori correnti: resta specchio');
  t = wset(W); t.order = 1;
  a.applyPayload({ v: 1, settings: t }, {});
  p = a.plan(whello(W));
  t = { font: 5, interval_min: 180, text_color: 2, lang: 3, order: 1 };
  eqJson(p.settings, wblob(t), 'senza shown, un campo diverso: solo quello cambia');
  /* payload senza settings, con settings parziali, null, non oggetto; shown non oggetto */
  f = mirror(W); a = f.a;
  [{ v: 1 }, { v: 1, settings: null }, { v: 1, settings: 'x' }, { v: 1, settings: {} }].forEach(function (pl) {
    eq(a.applyPayload(pl, { shown: wset() }).changed, false, 'payload ' + JSON.stringify(pl) + ': nessun effetto');
    eq(a.data.settingsSet, false, 'payload ' + JSON.stringify(pl) + ': resta specchio');
  });
  setsEq(a.data.settings, W, 'payload senza impostazioni: valori intatti');
  a.applyPayload({ v: 1, settings: { font: 1 } }, { shown: wset() });
  setsEq(a.data.settings, { font: 1, interval_min: 180, text_color: 2, lang: 3 }, 'settings parziali: i campi assenti non sono toccati');
  f = mirror(W);
  eq(f.a.applyPayload({ v: 1, settings: wset(W) }, { shown: 'rotto' }).changed, false, 'shown non oggetto: ripiego sulle correnti');
  /* chi chiama non si vede modificare gli oggetti passati */
  f = mirror(W);
  var sh = wset(), inc = wset({ font: 1 }), s1 = JSON.stringify(sh), s2 = JSON.stringify(inc);
  f.a.applyPayload({ v: 1, settings: inc }, { shown: sh });
  check(JSON.stringify(sh) === s1 && JSON.stringify(inc) === s2, 'shown e payload.settings non modificati');
  /* JSON non scritto: anche la fusione torna indietro */
  f = mirror(W); f.st.failPattern = ALBUM_RE;
  r = f.a.applyPayload({ v: 1, settings: wset({ font: 1 }) }, { shown: wset() });
  eq(r.ok, false, 'fusione con JSON non scritto: ok falso');
  eq(f.a.data.settingsSet, false, 'fusione con JSON non scritto: settingsSet annullato');
  setsEq(f.a.data.settings, W, 'fusione con JSON non scritto: valori di prima');
})();

(function () {
  /* D178: tabella di pageShownSettings [ingresso, fmt, atteso] (solo i campi diversi dai default) */
  var T = [
    [{}, 1, {}], [{}, 2, {}],
    [{ layout: 1, font: 3 }, 1, { layout: 1, font: 0 }],
    [{ layout: 1, font: 3, digit_style: 1 }, 1, { layout: 1, font: 0, digit_style: 1 }],   /* ordine: font gia' sceso a 0, lo stile resta */
    [{ layout: 1, font: 3, digit_style: 2 }, 2, { layout: 1, font: 0, digit_style: 1 }],
    [{ layout: 0, font: 3, digit_style: 2 }, 1, { font: 3 }],
    [{ layout: 0, font: 3, digit_style: 2 }, 2, { font: 3 }],                               /* 0, non 1 */
    [{ layout: 2, font: 3, digit_style: 3 }, 1, { layout: 2, font: 3 }],
    [{ layout: 1, font: 5, digit_style: 2 }, 1, { layout: 1, font: 5, digit_style: 2 }],
    [{ digit_style: 1 }, 2, { digit_style: 1 }],
    [{ digit_style: 2 }, 1, { digit_style: 2 }], [{ digit_style: 2 }, 2, { digit_style: 1 }],
    [{ digit_style: 3 }, 1, { digit_style: 3 }], [{ digit_style: 3 }, 2, {}],
    [{ text_color: 1 }, 2, { text_color: 1 }], [{ text_color: 2 }, 2, { text_color: 2 }],
    [{ text_color: 3 }, 1, { text_color: 3 }], [{ text_color: 3 }, 2, { text_color: 1 }],
    [{ text_color: 4 }, 1, { text_color: 4 }], [{ text_color: 4 }, 2, { text_color: 2 }],
    [{ font: 3, digit_style: 2, text_color: 4, interval_min: 720, lang: 6, info_row: 0, shake_next: 0 }, 2,
     { font: 3, text_color: 2, interval_min: 720, lang: 6, info_row: 0, shake_next: 0 }],
    [{ interval_min: 7, font: 9 }, 1, {}]                                                  /* normalizzata */
  ];
  T.forEach(function (t) {
    var inp = wset(t[0]), s0 = JSON.stringify(inp), out = Album.pageShownSettings(inp, t[1]);
    setsEq(out, t[2], 'pageShownSettings(' + JSON.stringify(t[0]) + ', ' + t[1] + ')');
    check(out !== inp && JSON.stringify(inp) === s0, 'pageShownSettings: argomento intatto, copia nuova');
    eqJson(Album.pageShownSettings(out, t[1]), out, 'pageShownSettings idempotente');
  });
  setsEq(Album.pageShownSettings(null, 1), {}, 'pageShownSettings(null) = default');

  /* fusione su un Duo specchio con stile 2 e colore 4 nelle impostazioni dell'orologio */
  var W = { digit_style: 2, text_color: 4, font: 1 }, f = freshAlbum(), a = f.a, shown, sent, r;
  a.plan(whello(W, { format: 2 }));
  shown = Album.pageShownSettings(a.state().settings, 2);
  sent = wset({ digit_style: 1, text_color: 2, font: 1 });          /* cio' che la pagina rimanda senza tocchi */
  r = a.applyPayload({ v: 1, settings: sent }, { shown: shown });
  eq(r.changed, false, 'D178: Salva senza tocchi su un Duo: nessun effetto');
  eq(a.data.settingsSet, false, 'D178: resta specchio');
  eq(a.plan(whello(W, { format: 2 })).settings, null, 'D178: nessun SETTINGS fantasma');
  sent.interval_min = 60;
  a.applyPayload({ v: 1, settings: sent }, { shown: shown });
  eqJson(a.plan(whello(W, { format: 2 })).settings, wblob({ digit_style: 2, text_color: 4, font: 1, interval_min: 60 }),
         'D178: un altro campo toccato → SETTINGS con quel campo, stile 2 e colore 4 dell\'orologio');
  /* lo stile toccato davvero passa */
  f = freshAlbum(); f.a.plan(whello(W, { format: 2 }));
  f.a.applyPayload({ v: 1, settings: wset({ digit_style: 0, text_color: 2, font: 1 }) }, { shown: shown });
  setsEq(f.a.data.settings, { digit_style: 0, text_color: 4, font: 1 }, 'D178: stile scelto davvero (0) → applicato');
})();

(function () {
  /* slot 0: foto aggiunte senza che il telefono abbia mai visto un HELLO */
  var O = { highSlots: true }, f, a, r, pl, s0, n;
  function slotsOf(x) { var o = [], k; for (k = 0; k < 12; k++) { if (x.data.photos[k]) { o.push(k); } } return o; }
  f = freshAlbum(); a = f.a;
  eq(a.data.watch, null, 'album nuovo: watch null');
  eq(storedAlbum({ photos: [rec(5, C6)], order: [0] }).load().data.watch, null, 'album salvato senza snapshot (1.0.0, mai un HELLO): watch null');
  pl = { v: 1, settings: wset(), order: [0], deleted: [], photos: [entry(0, 0x21, 1)] };
  s0 = JSON.stringify(pl); n = LOGS.length;
  r = a.applyPayload(pl, O);
  eqJson(slotsOf(a), [11], 'una foto: slot 11');
  eqJson(r.added, [11], 'una foto: added [11]');
  eqJson(a.data.order, [11], 'una foto: ordine [11]');
  eq(JSON.stringify(pl), s0, 'il payload del chiamante non cambia');
  check(f.st.has(PKEY(11, 1)) && !f.st.has(PKEY(0, 1)), 'payload scritto solo sotto lo slot 11');
  check(asciiLogs(n) && /slot alti/.test(logsSince(n)), 'riga di log ASCII');
  /* seconda pagina, ancora nessun HELLO: la pagina ripropone lo slot 0, la foto vecchia resta */
  a.applyPayload({ v: 1, order: [0, 11], deleted: [], photos: [entry(0, 0x22, 1)] }, O);
  eqJson(slotsOf(a), [10, 11], 'seconda foto: slot 10');
  eqJson(a.data.order, [10, 11], 'seconda foto: ordine rimappato, nuova davanti');
  eq(pid(a, 11), 0x21, 'la prima foto non si muove');
  /* al primo HELLO un orologio con foto in 0 e 1 non perde niente */
  var p = a.plan(hello({ valid: [[0, 111], [1, 222]], settingsCrc: a.settingsCrc() }));
  eqJson(planSlots(p), [10, 11], 'primo HELLO: si mandano solo 10 e 11');
  eqJson(a.data.watch.foreign, [0, 1], 'primo HELLO: 0 e 1 restano foto dell\'orologio');
  eqJson(p.deletes, [], 'primo HELLO: nessuna eliminazione');
  /* piu' foto insieme, ordine dell'utente diverso da quello di arrivo, due formati della stessa foto */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, order: [2, 0, 1], photos: [entry(0, 1, 1), entry(1, 2, 1), entry(1, 2, 2), entry(2, 3, 1)] }, O);
  eqJson(slotsOf(a), [9, 10, 11], 'tre foto: 9, 10, 11');
  eqJson(a.data.order.map(function (k) { return pid(a, k); }), [3, 1, 2], 'tre foto: ordine dell\'utente conservato');
  var two = a.data.photos.filter(function (x) { return x && x.id === 2; })[0];
  check(!!two && !!two.fmts[1] && !!two.fmts[2], 'due formati della stessa foto: stesso slot nuovo');
  /* slot alti gia' usati in locale o fra le eliminazioni pendenti: saltati */
  f = storedAlbum({ photos: [null, null, null, null, null, null, null, null, null, null, null, rec(7, C6)], order: [11], deleted: [10] });
  a = f.load();
  a.applyPayload({ v: 1, order: [11, 0, 1], deleted: [9], photos: [entry(0, 31, 1), entry(1, 32, 1)] }, O);
  eqJson(slotsOf(a), [7, 8, 11], 'candidati: esclusi foto locali, eliminazioni pendenti e del payload');
  eqJson(a.data.order, [11, 8, 7], 'candidati: ordine coerente');
  eq(pid(a, 11), 7, 'candidati: la foto locale resta');
  check(a.data.deleted.indexOf(10) >= 0 && a.data.deleted.indexOf(9) >= 0, 'candidati: eliminazioni conservate');
  /* candidati insufficienti: payload com'e', nessuna foto persa */
  var ph = [], i;
  for (i = 0; i < 12; i++) { ph.push(i < 11 ? rec(100 + i, C6) : null); }
  f = storedAlbum({ photos: ph, order: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], deleted: [11] });
  a = f.load(); n = LOGS.length;
  a.applyPayload({ v: 1, order: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], photos: [entry(11, 55, 1)] }, O);
  eq(pid(a, 11), 55, 'candidati insufficienti: la foto va dove l\'ha messa la pagina');
  eq(slotsOf(a).length, 12, 'candidati insufficienti: nessuna foto persa');
  check(/insufficienti/.test(logsSince(n)) && asciiLogs(n), 'candidati insufficienti: log ASCII');
  /* la pagina elimina la foto dello slot 0 e lo riusa: la nuova va in alto, la vecchia sparisce */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 61, 1)] }, {});
  a.applyPayload({ v: 1, order: [0], deleted: [0], photos: [entry(0, 62, 1)] }, O);
  eqJson(slotsOf(a), [11], 'slot eliminato e riusato: resta solo la nuova, in 11');
  eq(pid(a, 11), 62, 'slot eliminato e riusato: è la nuova');
  check(!f.st.has(PKEY(0, 1)), 'slot eliminato e riusato: payload vecchio rimosso');
  /* id diverso su uno slot NON eliminato = sostituzione: non si sposta (la vecchia resterebbe nell'album) */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 61, 1)] }, {});
  a.applyPayload({ v: 1, order: [0], deleted: [], photos: [entry(0, 63, 1)] }, O);
  eqJson(slotsOf(a), [0], 'sostituzione: nessun doppione');
  eq(pid(a, 0), 63, 'sostituzione: foto nuova');
  /* stessa foto (stesso id): resta dov'è mentre l'aggiunta sale */
  a.applyPayload({ v: 1, order: [1, 0], photos: [entry(0, 63, 1), entry(1, 64, 1)] }, O);
  eqJson(a.data.order, [11, 0], 'foto già nota ferma, aggiunta in 11');
  /* JSON non scritto: nessun payload orfano negli slot alti */
  f = freshAlbum({ failPattern: ALBUM_RE });
  eq(f.a.applyPayload(pl, O).ok, false, 'slot alti + JSON non scritto: ok falso');
  eqJson(f.st.keys(), [], 'slot alti + JSON non scritto: niente orfani');
  /* nessun rimappaggio: snapshot presente, payload completo, opts assente */
  f = freshAlbum(); f.a.plan(hello({ settingsCrc: 0x7EE7 }));
  f.a.applyPayload(pl, O);
  eqJson(slotsOf(f.a), [0], 'snapshot presente: slot della pagina');
  f = freshAlbum(); f.a.plan(hello({})); a = new Album(f.st, log); a.applyPayload(pl, O);
  eqJson(slotsOf(a), [0], 'snapshot riletto da disco: slot della pagina');
  f = freshAlbum(); f.a.applyPayload(pl, { highSlots: true, full: true });
  eqJson(slotsOf(f.a), [0], 'payload completo: slot del payload');
  f = freshAlbum(); f.a.applyPayload(pl, {});
  eqJson(slotsOf(f.a), [0], 'senza opts.highSlots: slot del payload');
  /* pagina aperta SENZA snapshot, HELLO arrivato prima del Salva (opts.noWatch): slot alti lo stesso,
   * saltando quelli che l'orologio ha gia' occupato */
  var N = { highSlots: true, noWatch: true };
  f = freshAlbum(); a = f.a; a.plan(hello({ valid: [[0, 111], [11, 222], [9, 333]], settingsCrc: 0x7EE7 })); n = LOGS.length;
  a.applyPayload({ v: 1, order: [1, 0], deleted: [], photos: [entry(0, 71, 1), entry(1, 72, 1)] }, N);
  eqJson(slotsOf(a), [8, 10], 'noWatch: liberi anche sull\'orologio');
  eqJson(a.data.order.map(function (k) { return pid(a, k); }), [72, 71], 'noWatch: ordine dell\'utente');
  check(/pagina aperta prima dell'HELLO: foto nuove negli slot alti/.test(logsSince(n)) && asciiLogs(n), 'noWatch: log ASCII');
  p = a.plan(hello({ valid: [[0, 111], [11, 222], [9, 333]], settingsCrc: 0x7EE7 }));
  eqJson(planSlots(p), [8, 10], 'noWatch: il piano non tocca 0, 9 e 11');
  eqJson(p.order.slice(0, 5), [8, 10, 0, 9, 11].map(function (k, j) { return j < 2 ? a.data.order[j] : k; }), 'noWatch: foto dell\'orologio in coda');
  f = freshAlbum(); f.a.plan(hello({ settingsCrc: 0x7EE7 })); f.a.applyPayload(pl, { noWatch: true });
  eqJson(slotsOf(f.a), [0], 'noWatch senza highSlots: slot del payload');
  f = freshAlbum(); f.a.plan(hello({ settingsCrc: 0x7EE7 })); f.a.applyPayload(pl, { highSlots: true, noWatch: true, full: true });
  eqJson(slotsOf(f.a), [0], 'noWatch, payload completo: slot del payload');
  /* guardie di _highSlots: voce "solo metadati" (il loader del dev server scarica per slot) */
  var meta = entry(0, 81, 1); delete meta.data; meta.url = '/photo/0.1';
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, order: [0], photos: [meta] }, { highSlots: true, allowUrl: true });
  eqJson(slotsOf(a), [0], 'voce solo metadati: slot del payload');
  /* due voci sullo stesso slot, una della foto locale e una nuova: slot invariati */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 82, 1)] }, {});
  a.applyPayload({ v: 1, order: [0], deleted: [0], photos: [entry(0, 82, 1), entry(0, 83, 1)] }, O);
  eqJson(slotsOf(a), [0], 'slot aggiunto e tenuto insieme: slot del payload');
  eq(pid(a, 0), 83, 'slot aggiunto e tenuto insieme: vince l\'ultima voce');
  /* stessa foto elencata e fra le eliminazioni: resta dov'e' */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, photos: [entry(0, 84, 1)] }, {});
  a.applyPayload({ v: 1, order: [0], deleted: [0], photos: [entry(0, 84, 1)] }, O);
  eqJson(slotsOf(a), [0], 'stesso id con deleted [0]: resta nello slot 0');
})();

/* ============================================================ 13. AF: aspetto dell'ora foto per foto */

sec('13. AF/D205-D209: aspetto per foto (look), piano, tabella ALBUM_LOOKS, snapshot, pagina');

var ZERO12 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
/* 12 parole: words({0: 0x123}) */
function words(o) { var a = ZERO12.slice(), k; for (k in o) { a[+k] = o[k]; } return a; }
/* parola → coppia di byte LE della tabella, scritta qui e non con album.js */
function le(ws) { var b = []; ws.forEach(function (w) { b.push(w % 256, Math.floor(w / 256)); }); return b; }
function lhello(ws, o) { var h = hello(o); h.settingsCrc = 0x7EE7; h.looks = ws; return h; }
function plook(a, k) { var p = a.data.photos[k]; return p ? p.look : null; }
function phLook(pl, slot) { var i; for (i = 0; i < pl.photos.length; i++) { if (pl.photos[i].slot === slot) { return pl.photos[i].look; } } return 'ERR'; }
function lk(slot, id, look) { return { slot: slot, photo_id: id, look: look }; }
function save(a, p, o) { p.v = 1; return a.applyPayload(p, o || {}); }
/* ciò che la pagina riceve per lo slot k, passando dal JSON come nell'hash */
function shownLook(a, k) { var p = JSON.parse(JSON.stringify(a.pagePhotos()))[k]; return p ? p.look : null; }
/* foto nello slot, già registrata sul telefono */
function withPhoto(slot, id, look) {
  var f = freshAlbum();
  save(f.a, { photos: [entry(slot, id, 1)], looks: look ? [lk(slot, id, look)] : undefined });
  return f;
}
var NONE = [-1, -1, -1, -1];

(function () {
  /* parola: valori calcolati a mano (D206) e andata e ritorno su tutte le 65.536 parole */
  var T = [[NONE, 0], [[2, 3, -1, -1], 0x13], [[1, 4, 2, -1], 0x76], [[2, 5, 2, -1], 0x7B], [[1, 2, 3, -1], 0x8E], [[1, 0, -1, -1], 0x06],
           [[-1, -1, -1, 3], 0x400], [[0, -1, -1, -1], 1], [[-1, -1, -1, 0], 0x100], [[2, 5, 3, 4], 0x59B]];
  var w, u, valid = 0, bad = 0;
  T.forEach(function (t) {
    eq(Album.packLook(t[0]), t[1], 'packLook ' + JSON.stringify(t[0]));
    eqJson(Album.unpackLook(t[1]), t[0], 'unpackLook 0x' + t[1].toString(16));
  });
  eq(Album.packLook(undefined), 0, 'packLook(assente) = 0');
  for (w = 0; w <= 0xFFFF; w++) {
    u = Album.unpackLook(w);
    if (u) { valid++; if (Album.packLook(u) !== w) { bad++; } }
  }
  eq(valid, 4 * 7 * 5 * 6, 'parole valide: 4 x 7 x 5 x 6');
  eq(bad, 0, 'parole valide: andata e ritorno esatta');
  [-1, 0x10000, 1.5, null, undefined, '1', 0x800, 0x1C, 0xA0, 0x600].forEach(function (x) {
    eq(Album.unpackLook(x), null, 'unpackLook(' + x + ') = null');
  });
})();

(function () {
  /* rilettura dal disco: i tre stati restano distinti, un look fuori formato sparisce e la foto resta */
  function p(id, l) { var r = rec(id, C6); if (l !== undefined) { r.look = l; } return r; }
  var badOnes = [[0, 0, 0], [3, 0, 0, 0], [0, 6, 0, 0], [0, 0, 4, 0], [0, 0, 0, 5], [-2, 0, 0, 0], [0, 0, 0, '1'], [0.5, 0, 0, 0], 'x', { length: 4 }, null, 7];
  var a = storedAlbum({ photos: [p(1), p(2, NONE), p(3, [1, -1, 2, 0])], order: [0, 1, 2] }).load();
  eq(plook(a, 0), undefined, 'album vecchio: look assente');
  check(!('look' in a.data.photos[0]), 'album vecchio: nemmeno la chiave (JSON identico a prima)');
  eqJson(plook(a, 1), NONE, 'esplicito tutto -1 conservato');
  eqJson(plook(a, 2), [1, -1, 2, 0], 'esplicito conservato');
  badOnes.forEach(function (b) {
    var x = storedAlbum({ photos: [p(9, b)], order: [0] }).load();
    check(pid(x, 0) === 9 && !('look' in x.data.photos[0]), 'look fuori formato ' + JSON.stringify(b) + ': tolto, foto tenuta');
  });
  /* snapshot: looks normalizzato (12 interi u16 oppure null) */
  [[words({ 1: 5 }), words({ 1: 5 })], [undefined, null], [null, null], [[1, 2], null], [words({ 0: -1 }), null], [words({ 0: 70000 }), null],
   [words({ 0: '1' }), null], ['x', null]].forEach(function (t) {
    var f = storedAlbum({}), w = { at: 1, format: 1, slots: [], foreign: [], looks: t[0] };
    f.st.setItem(Album.WKEY, JSON.stringify(w));
    eqJson(f.load().data.watch.looks, t[1], 'snapshot looks ' + JSON.stringify(t[0]));
  });
})();

(function () {
  /* applyPayload: ogni transizione fra i tre stati */
  var f = withPhoto(3, 0x33), a = f.a, r, n;
  function step(look, exp, changed, what) {
    r = save(a, { looks: [lk(3, 0x33, look)] });
    eqJson(plook(a, 3), exp, what);
    eq(r.changed, changed, what + ': changed');
    eq(r.errors.length, 0, what + ': nessun errore');
    eqJson(plook(new Album(f.st, log), 3), exp, what + ': su disco');
  }
  check(!('look' in a.data.photos[3]), 'foto nuova senza looks: assente');
  step(NONE, NONE, true, 'assente → esplicito tutto -1');
  step(NONE, NONE, false, 'esplicito uguale: nessun cambio');
  step([0, 1, -1, 3], [0, 1, -1, 3], true, '-1 → voci');
  step([0, 1, -1, 2], [0, 1, -1, 2], true, 'una voce cambiata');
  step(NONE, NONE, true, 'voci → tutto -1');
  step([2, -1, -1, -1], [2, -1, -1, -1], true, 'di nuovo una voce');
  eq(r.ok && a.data.settingsSet, false, 'gli aspetti non toccano settingsSet');
  eq(a.data.orderGen, 1, 'ne\' l\'ordine');
  /* senza la chiave looks: niente cambia (delta, full, foto idempotente) */
  save(a, { order: [3] });
  save(a, { photos: [entry(3, 0x33, 1)] }, { full: true });
  eqJson(plook(a, 3), [2, -1, -1, -1], 'payload senza looks: aspetto conservato, anche in full con la stessa foto');
  /* stesso id, CRC nuovo (altro ritaglio): la scelta e' della foto e resta */
  save(a, { photos: [entryB(3, 0x33, 1)] });
  eqJson(plook(a, 3), [2, -1, -1, -1], 'stesso photo_id, altro CRC: aspetto conservato');
  /* sostituzione con un altro id: la foto nuova non eredita */
  save(a, { photos: [entry(3, 0x34, 1)] });
  check(pid(a, 3) === 0x34 && !('look' in a.data.photos[3]), 'sostituita: la foto nuova non eredita');
  /* foto e aspetto nello stesso payload */
  save(a, { photos: [entry(5, 0x55, 1)], looks: [lk(5, 0x55, [1, 2, 3, 4])] });
  eqJson(plook(a, 5), [1, 2, 3, 4], 'foto nuova con aspetto');
  /* l'array del chiamante non viene tenuto per riferimento */
  var mine = [1, 1, 1, 1]; save(a, { looks: [lk(5, 0x55, mine)] }); mine[0] = 2;
  eqJson(plook(a, 5), [1, 1, 1, 1], 'copia, non riferimento');
  /* voci rotte: errore della voce, il resto vale */
  n = LOGS.length;
  r = save(a, { looks: [null, 'x', lk(12, 0x55, NONE), lk(5, 0x99, NONE), lk(7, 0x55, NONE), lk(5, 0x55, [0, 0, 0]), lk(5, 0x55, [0, 0, 0, 5]),
                        lk(3, 0x34, [0, -1, -1, -1])], order: [5, 3] });
  eq(r.ok, true, 'voci rotte: payload ok'); eq(r.errors.length, 7, 'voci rotte: 7 errori');
  eqJson(plook(a, 5), [1, 1, 1, 1], 'voci rotte: foto 5 invariata');
  eqJson(plook(a, 3), [0, -1, -1, -1], 'voci rotte: la voce buona vale');
  eqJson(a.data.order, [5, 3], 'voci rotte: il resto del payload vale');
  check(asciiLogs(n), 'voci rotte: log ASCII');
  /* AF-rev: al piu' 12 voci; la tredicesima e' un errore e non vale */
  r = save(a, { looks: words({}).map(function () { return lk(5, 0x55, [1, 1, 1, 1]); }).concat([lk(5, 0x55, [2, 2, 2, 2])]) });
  check(r.ok && hasErr(r, 'looks: 13 voci'), 'troppe voci: errore'); eqJson(plook(a, 5), [1, 1, 1, 1], 'troppe voci: la tredicesima non vale');
  r = save(a, { looks: { 0: 1 } }); check(r.ok && hasErr(r, 'looks non e\' un array') && !r.changed, 'looks non array: errore, nessun effetto');
  /* photo_id int32 negativo = lo stesso id u32 */
  save(a, { photos: [entry(6, 0x80000001, 1)], looks: [lk(6, 0x80000001 | 0, [0, 0, 0, 0])] });
  eqJson(plook(a, 6), [0, 0, 0, 0], 'photo_id con segno');
  /* un aspetto per una foto eliminata dallo stesso payload: errore, niente foto fantasma */
  r = save(a, { deleted: [6], looks: [lk(6, 0x80000001, NONE)] });
  check(a.data.photos[6] === null && hasErr(r, 'foto diversa o assente'), 'aspetto di una foto eliminata: errore');
  /* foto non registrata (dati rotti): il suo aspetto non finisce su quella che c'era */
  save(a, { photos: [entryB(5, 0x56, 1, { crc: 1 })], looks: [lk(5, 0x56, [2, 2, 2, 2])] });
  check(pid(a, 5) === 0x55, 'foto rotta: resta la vecchia'); eqJson(plook(a, 5), [1, 1, 1, 1], 'foto rotta: aspetto della vecchia intatto');
  /* rollback: JSON non scritto → aspetto di prima, in RAM e su disco */
  f.st.failPattern = ALBUM_RE;
  r = save(a, { looks: [lk(5, 0x55, [2, 2, 2, 2])] });
  check(!r.ok && !r.changed && hasErr(r, ROLLED_BACK), 'rollback: ok falso');
  eqJson(plook(a, 5), [1, 1, 1, 1], 'rollback: aspetto di prima in RAM');
  f.st.failPattern = null;
  eqJson(plook(new Album(f.st, log), 5), [1, 1, 1, 1], 'rollback: e su disco');
})();

(function () {
  /* T3: stessa immagine tolta e rimessa nello stesso slot (stesso id, stesso CRC: ramo idempotente) */
  var f = withPhoto(4, 0x44, [1, 5, 2, 3]), a = f.a, w = Album.packLook([1, 5, 2, 3]), pl, r;
  r = save(a, { deleted: [4], photos: [entry(4, 0x44, 1)] });
  eqJson(plook(a, 4), NONE, 'tolta e rimessa: "come le altre" ESPLICITO');
  eq(r.changed, true, 'tolta e rimessa: changed');
  pl = a.plan(lhello(words({ 4: w }), { valid: [[4, C6]] }));
  eqJson(planSlots(pl), [], 'tolta e rimessa: la foto non riparte');
  eqJson(pl.looks, le(ZERO12), 'tolta e rimessa: la tabella azzera la parola dell\'orologio');
  /* con un aspetto scelto alla riaggiunta: vale quello */
  save(a, { deleted: [4], photos: [entry(4, 0x44, 1)], looks: [lk(4, 0x44, [0, -1, -1, -1])] });
  eqJson(plook(a, 4), [0, -1, -1, -1], 'rimessa con una scelta: vale la scelta');
  /* due Salva: tolta (orologio lontano), poi rimessa prima che l'eliminazione sia arrivata */
  save(a, { looks: [lk(4, 0x44, [1, 5, 2, 3])] });
  save(a, { deleted: [4] });
  eqJson(a.data.deleted, [4], 'eliminazione pendente');
  save(a, { photos: [entry(4, 0x44, 1)] });
  pl = a.plan(lhello(words({ 4: w }), { valid: [[4, C6]] }));
  eqJson([planSlots(pl), pl.deletes, pl.looks], [[], [], le(ZERO12)], 'rimessa in un secondo Salva: la parola vecchia non torna');
  /* una voce rotta non conta come rimessa: la foto e la sua scelta restano */
  save(a, { looks: [lk(4, 0x44, [1, 1, 1, 1])] });
  save(a, { deleted: [4], photos: [entry(4, 0x45, 1, { crc: 1 })] });
  eqJson(plook(a, 4), [1, 1, 1, 1], 'voce rotta su uno slot tolto: niente cambia');
  /* senza eliminazione la stessa foto rimandata conserva l'aspetto */
  save(a, { photos: [entry(4, 0x44, 1, { name: 'nuovo nome' })] });
  eqJson(plook(a, 4), [1, 1, 1, 1], 'stessa foto senza deleted: aspetto conservato');
})();

(function () {
  /* D179: le voci seguono le loro foto negli slot alti */
  var f = freshAlbum(), a = f.a, p, s0;
  p = { v: 1, order: [0, 1], deleted: [], photos: [entry(0, 0x21, 1), entry(1, 0x22, 1)],
        looks: [lk(1, 0x22, [1, -1, -1, -1]), lk(0, 0x21, [-1, 4, -1, -1])] };
  s0 = JSON.stringify(p);
  eq(a.applyPayload(p, { highSlots: true }).errors.length, 0, 'slot alti: nessun errore');
  check(pid(a, 11) === 0x21 && pid(a, 10) === 0x22, 'slot alti: 0->11, 1->10');
  eqJson([plook(a, 11), plook(a, 10)], [[-1, 4, -1, -1], [1, -1, -1, -1]], 'slot alti: ogni aspetto con la sua foto');
  eq(JSON.stringify(p), s0, 'slot alti: payload del chiamante intatto');
  /* una foto gia' nota resta dov'e', col suo aspetto, mentre l'aggiunta sale; una voce rotta non fa danni */
  f = withPhoto(2, 0x31); a = f.a;
  a.applyPayload({ v: 1, order: [2, 0], photos: [entry(0, 0x32, 1)],
                   looks: [null, lk(2, 0x31, [2, -1, -1, -1]), lk(0, 0x32, [0, -1, -1, -1])] }, { highSlots: true });
  eqJson([plook(a, 2), plook(a, 11)], [[2, -1, -1, -1], [0, -1, -1, -1]], 'slot alti: foto ferma e foto spostata');
})();

(function () {
  /* piano: chi decide ogni parola della tabella */
  var W = 0x123, L = [1, 4, 2, -1], LW = 0x76, f, a, pl, h, before;
  /* orologio 1.2.0: looks assente o null → piano identico a oggi, anche con aspetti espliciti */
  f = withPhoto(0, 1, L); a = f.a;
  [undefined, null, [1, 2, 3], words({ 0: -5 })].forEach(function (x) {
    pl = a.plan(lhello(x, { valid: [[0, C6]] }));
    eq(pl.looks, null, 'HELLO con looks ' + JSON.stringify(x) + ': nessuna tabella');
    eq(a.data.watch.looks, null, 'HELLO con looks ' + JSON.stringify(x) + ': snapshot null');
  });
  pl = a.plan(lhello(null, {}));
  eqJson([planSlots(pl), phLook(pl, 0), pl.looks], [[0], 0, null], 'orologio 1.2.0: la foto parte senza parola');
  /* cambio del solo aspetto: nessuna foto, ordine, eliminazione */
  save(a, { order: [0] }); ackOrder(a, [[0, C6]]);
  pl = a.plan(lhello(ZERO12, { valid: [[0, C6]] }));
  eqJson([planSlots(pl), pl.order, pl.deletes, pl.settings], [[], null, [], null], 'solo aspetto: nel piano nient\'altro');
  eqJson(pl.looks, le(words({ 0: LW })), 'solo aspetto: tabella con la parola del telefono');
  check(pl.looks.length === 24 && pl.looks.every(function (b) { return b >= 0 && b <= 255; }), 'tabella: 24 byte 0..255');
  /* gia' in vigore: niente */
  eq(a.plan(lhello(words({ 0: LW }), { valid: [[0, C6]] })).looks, null, 'convergenza: nessun messaggio');
  /* esplicito tutto -1 toglie la parola; poi convergenza */
  save(a, { looks: [lk(0, 1, NONE)] });
  eqJson(a.plan(lhello(words({ 0: LW }), { valid: [[0, C6]] })).looks, le(ZERO12), 'tutto -1: toglie');
  eq(a.plan(lhello(ZERO12, { valid: [[0, C6]] })).looks, null, 'tutto -1: convergenza');
  /* assente: il telefono non impone niente */
  a = withPhoto(0, 1).a;
  pl = a.plan(lhello(words({ 0: W }), { valid: [[0, C6]] }));
  eqJson([planSlots(pl), pl.looks], [[], null], 'look assente: la parola dell\'orologio resta');
  check(!('look' in a.data.photos[0]), 'look assente: resta assente dopo il piano');
  /* foto nuova: parola nel BEGIN, tabella ferma (lo slot tiene la parola dell'HELLO, che e' della foto di prima) */
  a = withPhoto(0, 1, L).a;
  pl = a.plan(lhello(words({ 0: W, 7: W }), { valid: [[0, 0xAB], [7, 0xCD]] }));
  eqJson([planSlots(pl), phLook(pl, 0), pl.looks], [[0], LW, null], 'foto da inviare: parola nel BEGIN, nessun MSG 13');
  a = withPhoto(0, 1).a;
  pl = a.plan(lhello(words({ 0: W }), { valid: [[0, 0xAB]] }));
  eqJson([phLook(pl, 0), pl.looks], [0, null], 'foto da inviare senza look: 0, non la parola della foto di prima');
  /* tutto insieme: 0 esplicita sull'orologio, 1 da inviare, 2 da eliminare, 3 assente, 4 estranea, 5 esplicita uguale */
  a = freshAlbum().a;
  save(a, { photos: [entry(0, 10, 1), entryB(1, 11, 1), entry(2, 12, 1), entry(3, 13, 1), entry(5, 15, 1)],
            looks: [lk(0, 10, L), lk(1, 11, [0, 0, 0, 0]), lk(5, 15, L)] });
  save(a, { deleted: [2] });
  h = lhello(words({ 0: 1, 1: 2, 2: 3, 3: 0x101, 4: 0x102, 5: LW }), { valid: [[0, C6], [1, C6], [2, C6], [3, C6], [4, 0x99], [5, C6]] });
  before = JSON.stringify(h);
  pl = a.plan(h);
  eqJson([planSlots(pl), pl.deletes, phLook(pl, 1)], [[1], [2], 0x125], 'misto: foto 1 con la sua parola, eliminazione 2');
  eqJson(pl.looks, le(words({ 0: LW, 1: 2, 2: 3, 3: 0x101, 4: 0x102, 5: LW })), 'misto: cambia solo lo slot 0');
  eq(JSON.stringify(h), before, 'misto: l\'HELLO non viene alterato');
  eqJson(a.data.watch.looks, words({ 0: 1, 1: 2, 2: 3, 3: 0x101, 4: 0x102, 5: LW }), 'misto: snapshot = HELLO');
  /* parola che questo telefono non capisce (orologio piu' nuovo): rispecchiata tale e quale */
  pl = a.plan(lhello(words({ 0: 1, 4: 0xF800 }), { valid: [[0, C6], [4, 0x99]] }));
  eqJson(pl.looks.slice(8, 10), [0, 0xF8], 'parola estranea ignota: conservata');
  /* foto propria senza payload, altro contenuto sull'orologio: la sua parola non si tocca (T2) */
  a = storedAlbum({ photos: [{ id: 1, name: '', look: L, fmts: { 1: { len: LEN6, crc: C6, stored: false } } }], order: [0] }).load();
  pl = a.plan(lhello(words({ 0: 0x22B }), { valid: [[0, 0xAB]] }));
  eqJson([planSlots(pl), pl.looks], [[], null], 'foto non inviabile: la parola dell\'orologio resta');
  /* formato sconosciuto, o foto senza il formato dell'orologio: nessuna tabella */
  a = withPhoto(0, 1, L).a;
  eq(a.plan(lhello(ZERO12, { format: 9, valid: [[0, C6]] })).looks, null, 'formato ignoto: nessuna tabella');
  eq(a.plan(lhello(ZERO12, { format: 2, valid: [[0, C1]] })).looks, null, 'foto senza quel formato: nessuna tabella');
  /* il piano non rilegge i payload (F12) */
  f = withPhoto(0, 1, L); f.st.reads = {};
  f.a.plan(lhello(ZERO12, { valid: [[0, C6]] })); f.a.pagePhotos();
  eq(f.st.readsOf(PKEY(0, 1)), 0, 'nessuna rilettura del payload');
})();

(function () {
  /* snapshot dopo gli esiti, e la pagina riaperta senza un nuovo HELLO */
  var A = 0x123, L = [1, 4, 2, -1], LW = 0x76, f, a, pl, disk;
  function done(o) { var s = { photosOk: 0, photosFailed: 0, settings: null, order: 'OK', deletes: [], photoCodes: [] }, k; for (k in o) { s[k] = o[k]; } a.onDone(s); }
  function words2() { return a.data.watch.looks; }
  /* T1: B (senza look) sostituisce A (0x123) nello slot 0 */
  f = withPhoto(0, 1); a = f.a;
  pl = a.plan(lhello(words({ 0: A, 6: A }), { valid: [[0, 0xAB], [6, 0xCD]] }));
  eq(shownLook(a, 0), undefined, 'prima dell\'invio: CRC diverso, nessuno specchio');
  a.onPhotoResult(pl.photos[0], true, 'OK'); done();
  eqJson(words2(), words({ 6: A }), 'foto sostituita: la parola vecchia sparisce dallo snapshot');
  eq(shownLook(a, 0), undefined, 'foto sostituita: la pagina non mostra l\'aspetto di quella di prima');
  disk = new Album(f.st, log);
  eqJson(disk.data.watch.looks, words({ 6: A }), 'foto sostituita: snapshot su disco');
  /* B con un aspetto suo: la parola del BEGIN */
  a = withPhoto(0, 1, L).a;
  pl = a.plan(lhello(words({ 0: A }), { valid: [[0, 0xAB]] }));
  a.onPhotoResult(pl.photos[0], false, 'STORAGE_ERR');
  eqJson(words2(), words({ 0: A }), 'foto fallita: snapshot fermo');
  a.onPhotoResult(pl.photos[0], true, 'OK'); done();
  eqJson(words2(), words({ 0: LW }), 'foto con aspetto: nello snapshot la parola del BEGIN');
  /* tabella OK insieme a una foto e a un\'eliminazione: ognuno il suo */
  a = freshAlbum().a;
  save(a, { photos: [entry(0, 10, 1), entry(1, 11, 1), entry(2, 12, 1)], looks: [lk(0, 10, L), lk(1, 11, [0, -1, -1, -1])] });
  save(a, { deleted: [2] });
  pl = a.plan(lhello(words({ 0: A, 1: A, 2: A, 3: A }), { valid: [[0, C6], [1, 0xAB], [2, C6], [3, 0xCD]] }));
  a.onPhotoResult(pl.photos[0], true, 'OK');
  done({ deletes: ['2:OK'], looks: 'OK' });
  eqJson(words2(), words({ 0: LW, 1: 1, 3: A }), 'tabella + foto + eliminazione: snapshot = orologio');
  /* tabella non riuscita: snapshot fermo */
  ['STORAGE_ERR', 'send failed', null, undefined].forEach(function (code) {
    a = withPhoto(0, 10, L).a;
    a.plan(lhello(words({ 0: A }), { valid: [[0, C6]] }));
    done(code === undefined ? {} : { looks: code });
    eqJson(words2(), words({ 0: A }), 'looks ' + code + ': snapshot fermo');
  });
  /* orologio 1.2.0: gli esiti non inventano una tabella */
  a = withPhoto(0, 10, L).a;
  pl = a.plan(lhello(null, {}));
  a.onPhotoResult(pl.photos[0], true, 'OK'); done();
  eq(words2(), null, 'orologio 1.2.0: snapshot looks null');
})();

(function () {
  /* pagePhotos: esplicito > specchio > assente, sempre senza rendere esplicito lo specchio */
  var a, W = 0x123, U = [2, -1, 0, 0], f = withPhoto(0, 1), s;
  a = f.a;
  eq(shownLook(a, 0), undefined, 'nessuno snapshot: assente');
  a.plan(lhello(words({ 0: W, 1: W }), { valid: [[0, C6], [1, 0x99]] }));
  eqJson(shownLook(a, 0), U, 'specchio della parola dell\'orologio');
  eqJson(a.pagePhotos().length, 12, '12 voci'); eq(a.pagePhotos()[1], null, 'foto estranea: null come oggi');
  check(!('look' in a.data.photos[0]) && !('look' in a.state().photos[0]), 'lo specchio non entra nell\'album');
  s = JSON.stringify(a.data.photos[0]);
  a.pagePhotos()[0].look.push(1);
  eq(JSON.stringify(a.data.photos[0]), s, 'scrivere nella copia non tocca l\'album');
  save(a, { order: [0] });
  check(!('look' in new Album(f.st, log).data.photos[0]), 'e nemmeno il disco, dopo un Salva');
  /* l'esplicito vince, anche tutto -1 */
  save(a, { looks: [lk(0, 1, NONE)] });
  eqJson(shownLook(a, 0), NONE, 'esplicito tutto -1 batte lo specchio');
  /* guardie: slot vuoto, CRC diverso, parola 0, parola ignota, foto senza il formato dello snapshot */
  [[lhello(words({ 0: W }), {}), 'slot vuoto'], [lhello(words({ 0: W }), { valid: [[0, 5]] }), 'CRC diverso'],
   [lhello(ZERO12, { valid: [[0, C6]] }), 'parola 0'], [lhello(words({ 0: 0x800 }), { valid: [[0, C6]] }), 'parola ignota'],
   [lhello(words({ 0: W }), { format: 2, valid: [[0, C1]] }), 'altro formato'], [lhello(null, { valid: [[0, C6]] }), 'orologio 1.2.0'],
   /* AF-rev: conta lo stato VALID, non il solo CRC */
   [(function () { var h = lhello(words({ 0: W }), { valid: [[0, C6]] }); h.slots[0].state = 0; return h; })(), 'slot non VALID con lo stesso CRC']
  ].forEach(function (t) {
    var b = withPhoto(0, 1).a;
    b.plan(t[0]);
    eq(shownLook(b, 0), undefined, 'nessuno specchio: ' + t[1]);
  });
})();

(function () {
  /* due telefoni sulla stessa foto: chi non ha deciso rispetta l'altro; due scelte esplicite → l'ultimo che si collega */
  var one = withPhoto(0, 1, [1, 4, 2, -1]).a, two = withPhoto(0, 1).a, w = words({});
  function link(a) { var pl = a.plan(lhello(w.slice(), { valid: [[0, C6]] })); if (pl.looks) { w[0] = pl.looks[0] + 256 * pl.looks[1]; return 1; } return 0; }
  eqJson([link(one), w[0], link(two), w[0], link(one)], [1, 0x76, 0, 0x76, 0], 'il secondo telefono non ha deciso: niente messaggi');
  eqJson(shownLook(two, 0), [1, 4, 2, -1], 'e la sua pagina mostra la scelta del primo');
  save(two, { looks: [lk(0, 1, [0, -1, -1, -1])] });
  eqJson([link(two), w[0], link(two), link(one), w[0], link(one)], [1, 1, 0, 1, 0x76, 0], 'due scelte: vince l\'ultimo che si collega, senza cicli');
})();

/* ============================================================ 14. S21/D231: formato 3 (raw6r, Pebble Round 2) */

sec('14. S21/D231: formato 3 (raw6r, Pebble Round 2)');

/* Elenco dei formati, gemelli, ritorno a una versione vecchia e confronto con la 1.3.0: test_formats.js. */
var R3 = fixture.raw6r.b64, C3 = fixture.raw6r.crc >>> 0, LEN3 = 40680;
var bytes3b = b64.decode(R3); bytes3b[LEN3 - 1] ^= 1;                       /* l'ultimo byte: chi leggesse solo 34.200 B non lo vedrebbe */
var R3b = b64.encode(bytes3b), C3b = crcm.crc32(bytes3b) >>> 0;
var ALL3 = [[1, LEN6, C6, R6], [2, LEN1, C1, R1], [3, LEN3, C3, R3]], ALL3B = [[1, LEN6, C6b, R6b], [2, LEN1, C1b, R1b], [3, LEN3, C3b, R3b]];

/* Voce del formato f; `b` = la "foto B". */
function e3(slot, id, f, b, over) {
  var t = (b ? ALL3B : ALL3)[f - 1], e = { slot: slot, photo_id: id, fmt: f, len: t[1], crc: t[2], data: t[3] }, k;
  for (k in (over || {})) { e[k] = over[k]; }
  return e;
}
/* Album con una foto (id 1) nello slot 0 nei formati `fs` ('13' = raw6 + raw6r), chiamate registrate da qui in poi. */
function withFmts(fs, storeOpts) {
  var f = freshAlbum(storeOpts), rm = f.st.removeItem, set = f.st.setItem;
  f.a.applyPayload({ v: 1, photos: fs.split('').map(function (x) { return e3(0, 1, +x); }) }, {});
  f.calls = [];
  f.st.removeItem = function (k) { f.calls.push('del ' + k.replace('galleria.v1.', '')); rm(k); };
  f.st.setItem = function (k, v) { f.calls.push('set ' + k.replace('galleria.v1.', '')); set(k, v); };
  f.dels = function () { return f.calls.filter(function (c) { return /^del/.test(c); }).map(function (c) { return c.slice(4); }).join(' '); };
  f.keys = function () { return f.st.keys().filter(function (k) { return /\.p\d+\.\d$/.test(k); }).map(function (k) { return k.replace('galleria.v1.', ''); }).join(' '); };
  return f;
}
function fmtsOf(a, k) { var p = a.data.photos[k]; return p ? Object.keys(p.fmts).join('') : null; }
function brief(a) { return a.summary().split(' ordine')[0]; }
/* L'album ricaricato dal disco e' lo stesso */
function reread(f, what) { eq(JSON.stringify(new Album(f.st, log).state().photos), JSON.stringify(f.a.state().photos), what + ': riletto identico'); }

(function () {
  /* andata e ritorno: 54.240 caratteri in p<k>.3, riletti da un album nuovo con byte e CRC giusti */
  var f = freshAlbum(), a = f.a, r = a.applyPayload({ v: 1, photos: [e3(4, 0x44, 3, false, { name: 'tonda.jpg' })] }, {}), got = null, pl;
  eqJson([r.ok, r.changed, r.added, r.errors], [true, true, [4], []], 'raw6r: registrata');
  eq(R3.length, 54240, 'raw6r: 54.240 caratteri');
  eqJson(f.st.keys(), ['galleria.v1.album', 'galleria.v1.p4.3'], 'raw6r: chiavi scritte');
  eq(f.st.mem[PKEY(4, 3)], R3, 'raw6r: payload tale e quale');
  eqJson(pfmts(a, 4), { 3: { len: LEN3, crc: C3 } }, 'raw6r: metadati');
  eq(brief(a), '1 foto [4:R]', 'raw6r: riepilogo');
  eq(JSON.parse(f.st.mem[Album.KEY]).v, 1, 'raw6r: la versione dell\'album resta 1');
  a = new Album(f.st, log);
  f.st.resetReads();
  pl = a.plan(hello({ format: 3 }));
  eq(f.st.payloadReads(), 0, 'raw6r: il piano non legge i payload');
  eqJson(pl.photos.map(function (p) { return [p.slot, p.photoId, p.format, p.length, p.crc, p.name]; }), [[4, 0x44, 3, LEN3, C3, 'tonda.jpg']], 'raw6r: voce del piano');
  pl.photos.forEach(function (p) { p.load(function (err, b) { got = err || b; }); });
  check(got && got.length === LEN3 && crcm.crc32(got) === C3 && got[0] === b64.decode(R3)[0] && got[LEN3 - 1] === b64.decode(R3)[LEN3 - 1], 'raw6r: 40.680 byte giusti da load()');
  /* foto raw6r su un orologio di formato 1 o 2, foto raw6 su un orologio 3: nessun invio, foto intatta */
  [1, 2].forEach(function (x) { eq(a.plan(hello({ format: x })).photos.length, 0, 'raw6r su un orologio di formato ' + x + ': nessun invio'); });
  a.applyPayload({ v: 1, photos: [e3(5, 0x55, 1)] }, {});
  var n0 = LOGS.length;
  eqJson(planSlots(a.plan(hello({ format: 3 }))), [4], 'raw6 su un orologio di formato 3: nessun invio');
  check(logsSince(n0).split(' | ').indexOf('[album] slot 5: foto per un altro orologio (non formato 3)') >= 0, 'raw6 su un orologio 3: riga di log');
  eq(a.count(), 2, 'e nessuna foto si perde');
  /* gia' sull'orologio con lo stesso CRC: non riparte; con il CRC del raw6 si' */
  a.applyPayload({ v: 1, photos: [e3(4, 0x44, 1)] }, {});
  eq(a.plan(hello({ format: 3, valid: [[4, C3]] })).photos.length, 0, 'raw6r gia\' sull\'orologio: niente');
  eq(a.plan(hello({ format: 3, valid: [[4, C6]] })).photos.length, 1, 'orologio 3 con un altro CRC: riparte');
  eq(a.data.watch.format, 3, 'lo snapshot ricorda il formato 3');
})();

(function () {
  /* voci raw6r rotte: ognuna un errore, la foto che c'era resta */
  var f = withFmts('3'), a = f.a, cut = R3.slice(0, -1), r;
  [[{ len: LEN6 }, 'slot 0: len 34200 non valida per fmt 3'], [{ len: LEN3 + 3 }, 'slot 0: len 40683 non valida per fmt 3'], [{ crc: undefined }, 'slot 0: crc mancante'],
   [{ data: cut }, 'slot 0 fmt 3: data di 54239 caratteri'], [{ data: R3 + 'AAAAAAAAA' }, 'slot 0 fmt 3: data di 54249 caratteri'], [{ data: R3 + 'AAAA' }, 'slot 0 fmt 3: lunghezza 40683 invece di 40680'],
   [{ data: R6, len: LEN3 }, 'slot 0 fmt 3: data di 45600 caratteri'], [{ crc: C3b }, 'slot 0 fmt 3: crc 0x' + C3.toString(16) + ' invece di 0x' + C3b.toString(16)],
   [{ data: undefined }, 'slot 0 fmt 3: senza data'], [{ fmt: '3' }, 'foto 0: fmt 3 non valido'], [{ fmt: 4 }, 'foto 0: fmt 4 non valido']
  ].forEach(function (t) {
    r = a.applyPayload({ v: 1, photos: [e3(0, 2, 3, false, t[0])] }, {});
    eqJson(r.errors, [t[1]], 'voce raw6r rotta');
    check(!r.changed && pid(a, 0) === 1 && f.st.mem[PKEY(0, 3)] === R3, 'voce raw6r rotta (' + t[1] + '): la foto che c\'era resta');
  });
  /* un raw6 dichiarato come formato 3 con la lunghezza di un raw6r, e viceversa: mai byte di un formato sotto il nome di un altro */
  r = a.applyPayload({ v: 1, photos: [{ slot: 1, photo_id: 5, fmt: 1, len: LEN6, crc: C3, data: R3 }] }, {});
  eqJson([r.errors.length, a.count()], [1, 1], 'raw6r dichiarato raw6: rifiutato');
})();

(function () {
  /* album misto: 12 foto x 3 formati = 36 voci, 0 errori; il piano manda ogni volta le 12 foto del formato dell'orologio */
  function many() { var out = [], k, f; for (k = 0; k < 12; k++) { for (f = 1; f <= 3; f++) { out.push(e3(k, 100 + k, f)); } } return out; }
  var f = freshAlbum(), a = f.a, r = a.applyPayload({ v: 1, photos: many() }, { full: true }), total = 0, writes, k;
  eqJson([r.ok, r.errors, a.count()], [true, [], 12], '36 voci: nessun errore, 12 foto');
  eq(brief(a), '12 foto [0:61R 1:61R 2:61R 3:61R 4:61R 5:61R 6:61R 7:61R 8:61R 9:61R 10:61R 11:61R]', '36 voci: riepilogo');
  eq(f.st.keys().length, 37, '36 voci: 36 payload + album');
  f.st.keys().forEach(function (key) { if (key !== Album.KEY) { total += f.st.mem[key].length; } });
  eq(total, 12 * (45600 + 4032 + 54240), '36 voci: caratteri di payload');
  a = new Album(f.st, log);
  f.st.resetReads();
  ALL3.forEach(function (t) {
    var pl = a.plan(hello({ format: t[0] })), good = 0;
    eq(pl.photos.length, 12, 'album misto, orologio ' + t[0] + ': 12 foto');
    check(pl.photos.every(function (p) { return p.format === t[0] && p.length === t[1] && p.crc === t[2]; }), 'album misto, orologio ' + t[0] + ': formato, lunghezza e CRC suoi');
    eq(f.st.payloadReads(), 0, 'album misto, orologio ' + t[0] + ': nessun payload letto dal piano');
    pl.photos.forEach(function (p) { p.load(function (err, b) { if (!err && b.length === t[1] && crcm.crc32(b) === t[2]) { good++; } }); });
    eq(good, 12, 'album misto, orologio ' + t[0] + ': 12 payload giusti');
    f.st.resetReads();
  });
  /* di nuovo lo stesso stato completo: idempotente, nessun payload riscritto o tolto */
  writes = f.st.sets; k = f.st.removes;
  r = a.applyPayload({ v: 1, photos: many() }, { full: true });
  eqJson([r.changed, r.errors, f.st.sets - writes, f.st.removes - k], [false, [], 1, 0], '36 voci di nuovo: solo il JSON, nessuna rimozione');
  /* la 37a: letta fino alla 36, stato completo inaffidabile, nessuna eliminazione implicita */
  a.applyPayload({ v: 1, deleted: [11] }, {});
  r = a.applyPayload({ v: 1, photos: many().slice(0, 33).concat([e3(3, 103, 1), e3(3, 103, 2), e3(3, 103, 3), e3(11, 111, 3)]) }, { full: true });
  eqJson(r.errors, ['photos: 37 voci, al piu\' 36', SKIPPED], '37 voci: errori');
  eqJson([a.data.photos[11], a.count()], [null, 11], '37 voci: la 37a non si legge');
  r = a.applyPayload({ v: 1, photos: many().slice(3, 36).concat([e3(3, 103, 1), e3(3, 103, 2), e3(3, 103, 3), e3(5, 105, 1)]) }, { full: true });
  eqJson([r.deleted, pid(a, 0)], [[], 100], '37 voci senza lo slot 0: non viene eliminato');
  /* 36 voci raw6r rotte: gli errori non interrompono il payload (tetto 40) */
  r = a.applyPayload({ v: 1, photos: many().map(function (e) { e.crc = 1; e.photo_id = 9; return e; }) }, { full: true });
  eq(r.errors.length, 36, '36 voci rotte: 36 errori, letto fino in fondo');
  eq(a.count(), 12, '36 voci rotte: l\'album resta');
  /* e nemmeno con la 37a voce, che aggiunge un errore suo: il tetto degli errori sta sopra quello delle voci */
  r = a.applyPayload({ v: 1, photos: many().concat(e3(0, 1, 3)).map(function (e) { e.crc = 1; e.photo_id = 9; return e; }) }, {});
  eqJson([r.errors.length, hasErr(r, 'troppi errori')], [37, false], '37 voci rotte: 36 lette, 37 errori, mai interrotto');
})();

(function () {
  /* foto sostituita o eliminata: quali payload si tolgono, e in che ordine (D231, regola a) */
  function run(have, photos, exp, keysAfter, what, payload) {
    var f = withFmts(have), p = payload || { v: 1, photos: photos }, r = f.a.applyPayload(p, { allowUrl: true });
    eqJson([r.ok, r.errors], [true, []], what + ': ok');
    eq(f.dels(), exp, what + ': rimozioni');
    eq(f.keys(), keysAfter, what + ': chiavi rimaste');
    check(f.calls.indexOf('set album') >= 0 && f.calls.slice(0, f.calls.indexOf('set album')).every(function (c) { return /^set/.test(c); }), what + ': rimozioni solo dopo il JSON');
    reread(f, what);
    return f;
  }
  var url = { data: undefined, url: '/x' };
  /* raw6r fra i metadati: si toglie */
  run('13', [e3(0, 2, 1, true)], 'p0.2 p0.3', 'p0.1', 'raw6+raw6r → raw6');
  run('13', [e3(0, 2, 3, true)], 'p0.1 p0.2', 'p0.3', 'raw6+raw6r → raw6r');
  run('123', [e3(0, 2, 2, true)], 'p0.1 p0.3', 'p0.2', 'tre formati → raw1');
  run('123', [e3(0, 2, 1, true), e3(0, 2, 3, true)], 'p0.2', 'p0.1 p0.3', 'tre formati → raw6 + raw6r');
  run('123', [e3(0, 2, 3, true), e3(0, 2, 1, true), e3(0, 2, 2, true)], '', 'p0.1 p0.2 p0.3', 'tre formati → tre formati');
  run('3', [e3(0, 2, 1)], 'p0.2 p0.3', 'p0.1', 'solo raw6r → raw6');
  run('13', [e3(0, 2, 1), e3(0, 3, 3), e3(0, 4, 2)], 'p0.1 p0.3', 'p0.2', 'tre foto di fila nello stesso slot: nessun orfano');
  run('13', [e3(0, 2, 3, true, url)], 'p0.3 p0.1 p0.2', '', 'raw6+raw6r → raw6r da scaricare (dev)');
  /* raw6r NON fra i metadati: la sua chiave non si tocca (Time 2 e Duo come nella 1.3.0) */
  run('1', [e3(0, 2, 1, true)], 'p0.2', 'p0.1', 'raw6 → raw6: nessuna chiamata su p0.3');
  run('12', [e3(0, 2, 2, true)], 'p0.1', 'p0.2', 'raw6+raw1 → raw1');
  run('1', [e3(0, 2, 3)], 'p0.1 p0.2', 'p0.3', 'raw6 → raw6r');
  run('1', null, 'p0.1 p0.2', '', 'eliminata una foto raw6', { v: 1, deleted: [0] });
  run('13', null, 'p0.1 p0.2 p0.3', '', 'eliminata una foto raw6+raw6r', { v: 1, deleted: [0] });
  run('3', null, 'p0.1 p0.2 p0.3', '', 'eliminata una foto solo raw6r', { v: 1, deleted: [0] });
  /* raw6r fra i metadati ma con `stored` falso (dev, o il loader che ha scritto i byte e non il JSON): si toglie lo stesso */
  var f = freshAlbum(), a = f.a;
  a.applyPayload({ v: 1, photos: [e3(0, 1, 1), e3(0, 1, 3, false, url)] }, { allowUrl: true });
  eq(pstored(a, 0, 3), false, 'raw6r da scaricare: stored falso');
  a.setLoader(function (slot, x, cb) { cb(null, R3); });
  f.st.failPattern = ALBUM_RE;
  loadCrc(a.plan(hello({ format: 3 })));                                    /* p0.3 scritto, JSON no */
  f.st.failPattern = null;
  eqJson([/"3":\{[^}]*"stored":false/.test(f.st.mem[Album.KEY]), f.st.has(PKEY(0, 3))], [true, true], 'raw6r scritto dal loader ma non segnato su disco');
  a = new Album(f.st, log);
  a.applyPayload({ v: 1, photos: [e3(0, 2, 1, true)] }, {});
  eq(f.st.has(PKEY(0, 3)), false, 'foto sostituita: il raw6r non segnato non resta orfano');
  /* stesso id con un formato in piu' o un altro ritaglio: gli altri formati restano */
  f = withFmts('1');
  var r = f.a.applyPayload({ v: 1, photos: [e3(0, 1, 3)] }, {});
  eqJson([r.added, r.updated, fmtsOf(f.a, 0), f.dels(), f.keys()], [[], [0], '13', '', 'p0.1 p0.3'], 'raw6r aggiunto alla stessa foto');
  r = f.a.applyPayload({ v: 1, photos: [e3(0, 1, 3, true)] }, {});
  eqJson([r.updated, pcrc(f.a, 0, 3), pcrc(f.a, 0, 1), f.dels()], [[0], C3b, C6, ''], 'raw6r rifatto: il raw6 resta');
  /* reset: toglie tutto cio' che c'e' */
  f = withFmts('123'); f.a.reset();
  eqJson(f.st.keys(), [], 'reset: storage vuoto');
})();

(function () {
  /* scritture che falliscono */
  function fails(have, re, photos, errs, keep, what) {
    var f = withFmts(have), before = JSON.stringify(f.st.mem), r;
    f.st.failPattern = re;
    r = f.a.applyPayload({ v: 1, photos: photos }, {});
    f.st.failPattern = null;
    eqJson(r.errors, errs, what + ': errori');
    if (keep) { eqJson([r.ok, r.changed, r.added, r.updated], [false, false, [], []], what + ': esito'); }
    ['p0.1', 'p0.2', 'p0.3'].forEach(function (k) { if (keep || re.test('galleria.v1.' + k)) { eq(f.st.mem['galleria.v1.' + k], JSON.parse(before)['galleria.v1.' + k], what + ': ' + k + ' come prima'); } });
    if (keep) { eq(f.st.mem[Album.KEY], JSON.parse(before)[Album.KEY], what + ': JSON come prima'); }
    reread(f, what);
    return f;
  }
  var f;
  /* JSON dell'album non scritto: tornano i byte di tutti e tre, qualunque cosa si stesse mettendo */
  fails('123', ALBUM_RE, [e3(0, 2, 1, true), e3(0, 2, 2, true), e3(0, 2, 3, true)], [ROLLED_BACK], true, 'JSON fallito, tre formati sostituiti');
  fails('123', ALBUM_RE, [e3(0, 2, 3, true)], [ROLLED_BACK], true, 'JSON fallito, raw6r al posto di tre formati');
  fails('13', ALBUM_RE, [e3(0, 2, 1, true), e3(0, 3, 3, true), e3(0, 3, 2, true)], [ROLLED_BACK], true, 'JSON fallito, due foto di fila');
  fails('1', ALBUM_RE, [e3(0, 1, 3)], [ROLLED_BACK], true, 'JSON fallito, raw6r aggiunto alla stessa foto');
  fails('3', ALBUM_RE, [e3(0, 1, 3, true)], [ROLLED_BACK], true, 'JSON fallito, raw6r rifatto');
  /* quota sul solo raw6r */
  f = fails('3', /\.p0\.3$/, [e3(0, 2, 3, true)], ['slot 0 fmt 3: quota, foto non registrata'], false, 'quota sul raw6r');
  eqJson([pid(f.a, 0), pcrc(f.a, 0, 3)], [1, C3], 'quota sul raw6r: resta la foto di prima');
  /* quota sul terzo formato di una foto nuova: la foto resta con i due riusciti, il raw6r della VECCHIA se ne va */
  f = withFmts('123'); f.st.failPattern = /\.p0\.3$/;
  var r = f.a.applyPayload({ v: 1, photos: [e3(0, 2, 1, true), e3(0, 2, 2, true), e3(0, 2, 3, true)] }, {});
  eqJson([r.ok, r.errors, pid(f.a, 0), fmtsOf(f.a, 0), f.keys()], [true, ['slot 0 fmt 3: quota, foto non registrata'], 2, '12', 'p0.1 p0.2'], 'quota sul terzo formato');
  reread(f, 'quota sul terzo formato');
  /* foto eliminata ma JSON fallito: nessuna rimozione */
  f = withFmts('13'); f.st.failPattern = ALBUM_RE;
  r = f.a.applyPayload({ v: 1, deleted: [0] }, {});
  eqJson([r.ok, r.deleted, f.dels(), f.keys(), pid(f.a, 0)], [false, [], '', 'p0.1 p0.3', 1], 'eliminazione con il JSON fallito: resta tutto');
})();

(function () {
  /* un formato corrotto (o sparito), gli altri buoni: la foto resta finche' ne ha uno; l'orologio dell'altro formato la riceve */
  function bad(st, k, x) { st.mem[PKEY(0, x)] = k === 'sparito' ? undefined : corruptB64(st.mem[PKEY(0, x)] || 'AAAA'); if (k === 'sparito') { delete st.mem[PKEY(0, x)]; } }
  [['13', 1, '3'], ['13', 3, '1'], ['23', 3, '2'], ['23', 2, '3'], ['123', 3, '12'], ['123', 1, '23']].forEach(function (t) {
    ['corrotto', 'sparito'].forEach(function (how) {
      var f = withFmts(t[0]), what = 'formati ' + t[0] + ', ' + t[1] + ' ' + how, left = +t[2].charAt(0), got;
      bad(f.st, how, t[1]);
      got = loadCrc(f.a.plan(hello({ format: t[1] })));
      eq(got, 'ERR payload ' + (how === 'sparito' ? 'assente' : 'corrotto'), what + ': load');
      eqJson([f.a.count(), fmtsOf(f.a, 0), f.dels(), f.a.data.order], [1, t[2], 'p0.' + t[1], [0]], what + ': la foto resta con gli altri');
      reread(f, what);
      eq(f.a.plan(hello({ format: t[1] })).photos.length, 0, what + ': non si ripianifica');
      eq(loadCrc(f.a.plan(hello({ format: left }))), ALL3[left - 1][2], what + ': il formato ' + left + ' parte ancora');
      if (t[2].length === 1) {
        bad(f.st, how, left);
        loadCrc(f.a.plan(hello({ format: left })));
        eqJson([f.a.count(), f.a.data.order, f.keys()], [0, [], ''], what + ': persi tutti: foto tolta');
        reread(f, what + ', persi tutti');
      }
    });
  });
  /* con il loader del dev server il raw6r si riscarica: metadati conservati */
  var f = withFmts('13'), n = 0;
  bad(f.st, 'corrotto', 3);
  f.a.setLoader(function (slot, x, cb) { n++; eqJson([slot, x], [0, 3], 'loader: slot e formato'); cb(null, R3); });
  eq(loadCrc(f.a.plan(hello({ format: 3 }))), 'ERR payload corrotto', 'raw6r corrotto in dev');
  eqJson([fmtsOf(f.a, 0), pstored(f.a, 0, 3)], ['13', false], 'raw6r corrotto in dev: da riscaricare');
  eq(loadCrc(f.a.plan(hello({ format: 3 }))), C3, 'raw6r corrotto in dev: riscaricato');
  eqJson([n, pstored(f.a, 0, 3), f.st.mem[PKEY(0, 3)] === R3], [1, true, true], 'raw6r corrotto in dev: salvato');
})();

(function () {
  /* rilettura: un raw6r su disco senza `stored` si sonda una volta (tre esiti); con metadati rotti sparisce solo lui */
  function photo(fm) { var p = rec(7, C6); p.fmts[1].stored = true; p.fmts[3] = fm; return p; }
  var good = { len: LEN3, crc: C3 }, s, a;
  s = storedAlbum({ photos: [photo(good)], order: [0] }); s.st.mem[PKEY(0, 3)] = R3; a = s.load();
  eqJson([pstored(a, 0, 3), s.st.readsOf(PKEY(0, 3)), s.st.readsOf(PKEY(0, 1))], [true, 1, 0], 'raw6r senza stored: sondato, c\'e\'');
  check(/"3":\{[^}]*"stored":true/.test(s.st.mem[Album.KEY]), 'raw6r senza stored: esito scritto');
  s = storedAlbum({ photos: [photo(good)], order: [0] }); a = s.load();
  eq(pstored(a, 0, 3), false, 'raw6r senza stored: sondato, non c\'e\'');
  s = storedAlbum({ photos: [photo(good)], order: [0] }); s.st.mem[PKEY(0, 3)] = R3; throwOnPayloads(s.st, true); a = s.load();
  eq(pstored(a, 0, 3), null, 'raw6r senza stored: lettura che lancia, da riprovare');
  throwOnPayloads(s.st, false);
  eqJson([loadCrc(a.plan(hello({ format: 3 }))), pstored(a, 0, 3)], [C3, true], 'raw6r senza stored: deciso dal piano');
  [{ len: LEN6, crc: C3 }, { len: LEN3 }, { len: LEN3, crc: 'x' }, null, 7].forEach(function (b) {
    a = storedAlbum({ photos: [photo(b)], order: [0] }).load();
    eq(fmtsOf(a, 0), '1', 'raw6r su disco non valido ' + JSON.stringify(b) + ': la foto resta con il raw6');
  });
  s = storedAlbum({ photos: [{ id: 7, name: '', fmts: { 4: good, 99: good, '03': good } }], order: [0] }).load();
  eq(s.count(), 0, 'solo formati ignoti: nessuna foto');
  s = storedAlbum({ photos: [{ id: 7, name: '', fmts: { 3: { len: LEN3, crc: C3 | 0, stored: true }, 4: good } }], order: [0] }).load();
  eqJson(pfmts(s, 0), { 3: { len: LEN3, crc: C3 } }, 'solo raw6r (CRC con segno) + formato ignoto: resta il raw6r');
  check(!!s.data.photos[0] && !('4' in s.data.photos[0].fmts), 'il formato ignoto non entra');
})();

(function () {
  /* aspetti per foto con il raw6r: parola nel piano per la foto nuova, tabella (MSG 13) per quella gia' sull'orologio */
  var f = freshAlbum(), a = f.a, pl, L = [1, 4, 2, -1], L2 = [2, 3, -1, -1];
  save(a, { photos: [e3(0, 1, 1), e3(0, 1, 3), e3(2, 3, 3, true), e3(5, 6, 1)], looks: [lk(0, 1, L), lk(2, 3, L2), lk(5, 6, L)] });
  pl = a.plan(lhello(ZERO12, { format: 3 }));
  eqJson([planSlots(pl), phLook(pl, 0), phLook(pl, 2), pl.looks], [[0, 2], 0x76, 0x13, null], 'raw6r nuove: parola nel PHOTO_BEGIN, nessuna tabella');
  if (pl.photos[0]) { a.onPhotoResult(pl.photos[0], true, 'OK'); }
  eqJson([a.data.watch.looks[0], a.data.watch.slots[0].crc], [0x76, C3], 'esito: snapshot con il CRC del raw6r');
  pl = a.plan(lhello(words({ 0: 5, 2: 0x13, 7: 0x8E }), { format: 3, valid: [[0, C3], [2, C3b], [7, 99]] }));
  eqJson([planSlots(pl), pl.looks], [[], le(words({ 0: 0x76, 2: 0x13, 7: 0x8E }))], 'raw6r gia\' sull\'orologio: tabella, le altre parole rispecchiate');
  pl = a.plan(lhello(words({ 0: 0x76, 2: 0x13 }), { format: 3, valid: [[0, C3], [2, C3b]] }));
  eqJson([planSlots(pl), pl.looks], [[], null], 'raw6r con la parola giusta: silenzio');
  /* sul Round 2 lo slot 5 tiene una foto che il telefono ha solo in raw6: non si tocca, nemmeno la parola */
  pl = a.plan(lhello(words({ 0: 0x76, 2: 0x13, 5: 1 }), { format: 3, valid: [[0, C3], [2, C3b], [5, C6]] }));
  eqJson([planSlots(pl), pl.looks, pl.deletes], [[], null, []], 'foto senza raw6r: la parola dell\'orologio resta');
  /* orologio 1.2.0-like (senza LOOKS): foto si', aspetti no */
  pl = a.plan(lhello(undefined, { format: 3 }));
  eqJson([planSlots(pl), phLook(pl, 0), pl.looks], [[0, 2], 0, null], 'HELLO senza LOOKS: parola 0');
  /* specchio per la pagina: vale il CRC del formato dello snapshot (3) */
  f = freshAlbum(); a = f.a;
  save(a, { photos: [e3(0, 1, 1), e3(0, 1, 3), e3(1, 2, 3)] });
  a.plan(lhello(words({ 0: 0x76, 1: 0x13 }), { format: 3, valid: [[0, C3], [1, C3]] }));
  eqJson([shownLook(a, 0), shownLook(a, 1)], [L, L2], 'pagePhotos: specchio dell\'orologio rotondo');
  a.plan(lhello(words({ 0: 0x76 }), { format: 3, valid: [[0, C6]] }));
  eq(shownLook(a, 0), undefined, 'pagePhotos: il CRC del raw6 non vale su un orologio 3');
  check(!!a.data.photos[0] && !('look' in a.data.photos[0]), 'pagePhotos: lo specchio non entra nell\'album');
})();

(function () {
  /* due orologi sullo stesso telefono, Time 2 e Round 2: ognuno riceve il suo formato e poi tace */
  var f = freshAlbum(), a = f.a, pt2 = [[0, C6], [1, C6]], r2 = [[0, C3], [2, C3]], pl;
  a.applyPayload({ v: 1, photos: [e3(0, 1, 1), e3(0, 1, 3), e3(1, 2, 1), e3(2, 3, 3)] }, {});
  eqJson(planSlots(a.plan(hello({ format: 1 }))), [0, 1], 'Time 2: le sue due');
  a.onDone({ order: 'send failed', error: 'send failed', deletes: [] });
  pl = a.plan(hello({ format: 3 }));
  eqJson([planSlots(pl), pl.order], [[0, 2], [0, 1, 2, 255, 255, 255, 255, 255, 255, 255, 255, 255]], 'Round 2: le sue due, ordine completo');
  a.onDone({ order: 'OK', deletes: [] });
  /* S23: l'ordine arrivato al Round 2 non spegne quello ancora da mandare al Time 2 */
  pl = a.plan(hello({ format: 1, valid: pt2, settingsCrc: 0x7EE7 }));
  eqJson([pl.photos.length, pl.order], [0, [0, 1, 2, 255, 255, 255, 255, 255, 255, 255, 255, 255]], 'Time 2: il suo ordine non era mai arrivato');
  a.onDone({ order: 'OK', deletes: [] });
  [[1, pt2], [3, r2], [1, pt2], [3, r2]].forEach(function (t) {
    pl = a.plan(hello({ format: t[0], valid: t[1], settingsCrc: 0x7EE7 }));
    eqJson([pl.photos.length, pl.order, pl.deletes, pl.settings], [0, null, [], null], 'orologi alternati, formato ' + t[0] + ': niente da mandare');
  });
  eq(a.data.watch.format, 3, 'lo snapshot e\' dell\'ultimo');
})();

(function () {
  /* slot alti (pagina aperta senza HELLO): i tre formati della stessa foto si spostano insieme */
  var f = freshAlbum(), a = f.a, r;
  r = a.applyPayload({ v: 1, photos: [e3(0, 1, 1), e3(0, 1, 2), e3(0, 1, 3), e3(1, 2, 3)], order: [1, 0], looks: [lk(1, 2, [2, -1, -1, -1])] }, { highSlots: true });
  eqJson([r.ok, r.added, brief(a), a.data.order], [true, [11, 10], '2 foto [10:R 11:61R]', [10, 11]], 'slot alti con il raw6r');
  eqJson(plook(a, 10), [2, -1, -1, -1], 'slot alti: l\'aspetto segue la foto raw6r');
  eqJson(f.st.keys(), ['galleria.v1.album', 'galleria.v1.p10.3', 'galleria.v1.p11.1', 'galleria.v1.p11.2', 'galleria.v1.p11.3'], 'slot alti: chiavi');
})();

(function () {
  /* le strade comuni ai formati, una per una sul raw6r */
  var f = freshAlbum(), a = f.a, url = { data: undefined, url: '/x' }, n0 = LOGS.length, r, pl, late = [], got = null;
  /* solo metadati e nessun loader: niente da mandare; poi arrivano i byte della stessa foto */
  a.applyPayload({ v: 1, photos: [e3(0, 1, 3, false, url)] }, { allowUrl: true });
  eq(a.plan(hello({ format: 3 })).photos.length, 0, 'raw6r mai scaricato e nessun loader: fuori dal piano');
  check(logsSince(n0).indexOf('[album] slot 0: payload fmt 3 assente e nessun loader: saltata') >= 0, 'raw6r mai scaricato: riga di log');
  r = a.applyPayload({ v: 1, photos: [e3(0, 1, 3)] }, {});
  eqJson([r.ok, r.added, r.updated, pstored(a, 0, 3), loadCrc(a.plan(hello({ format: 3 })))], [true, [], [0], true, C3], 'stessi metadati, arrivano i byte: scritti e mandati');
  reread(f, 'raw6r completato');
  /* ritaglio rifatto (stesso id, altro CRC) fra il piano e l'invio: la foto salta e il raw6r nuovo non si tocca */
  pl = a.plan(hello({ format: 3 }));
  a.applyPayload({ v: 1, photos: [e3(0, 1, 3, true)] }, {});
  eqJson([loadCrc(pl), pcrc(a, 0, 3), f.st.mem[PKEY(0, 3)] === R3b], ['ERR foto cambiata dopo il piano', C3b, true], 'raw6r rifatto dopo il piano');
  eq(loadCrc(a.plan(hello({ format: 3 }))), C3b, 'raw6r rifatto: parte al piano dopo');
  /* lo stesso mentre il dev server risponde: i byte vecchi non sovrascrivono i nuovi */
  f = freshAlbum(); a = f.a;
  a.applyPayload({ v: 1, photos: [e3(0, 1, 3, false, url)] }, { allowUrl: true });
  a.setLoader(function (slot, x, cb) { late.push(cb); });
  pl = a.plan(hello({ format: 3 }));
  if (pl.photos[0]) { pl.photos[0].load(function (err) { got = err; }); }
  a.applyPayload({ v: 1, photos: [e3(0, 1, 3, true)] }, {});
  late.forEach(function (cb) { cb(null, R3); });
  eqJson([late.length, got, f.st.mem[PKEY(0, 3)] === R3b, pstored(a, 0, 3)], [1, 'foto cambiata durante il caricamento', true, true], 'raw6r rifatto durante lo scarico');
})();

(function () {
  /* slot alti: lo stesso tetto di voci di applyPayload, 36 e non piu' 24 */
  function many(n) { var out = [], k, x; for (k = 0; k < n; k++) { for (x = 1; x <= 3; x++) { out.push(e3(k, 100 + k, x)); } } return out; }
  function put(entries) { var a = freshAlbum().a, r = a.applyPayload({ v: 1, photos: entries }, { highSlots: true }); return [r.ok, r.errors.length, a.data.photos.map(function (p) { return p ? p.id - 100 : null; })]; }
  eqJson(put(many(9)), [true, 0, [null, null, null, 8, 7, 6, 5, 4, 3, 2, 1, 0]], 'slot alti: 27 voci, nove foto spostate');
  eqJson(put(many(12)), [true, 0, [11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]], 'slot alti: 36 voci, dodici foto spostate');
  eqJson(put(many(12).concat(e3(0, 100, 1))), [true, 1, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]], 'slot alti: 37 voci, il payload resta com\'e\'');
})();

/* ============================================================ 15. S23/D243: piu' orologi di formato diverso (campo `due`) */

sec('15. S23/D243: due orologi sullo stesso telefono (campo `due`)');

/* Foto numero n nel formato f: byte propri, quindi CRC e id propri. */
var POOL15 = {};
function foto(f, n) {
  var k = f + '.' + n, b, i;
  if (!POOL15[k]) {
    b = [];
    for (i = 0; i < [0, LEN6, LEN1, LEN3][f]; i++) { b.push((i * 31 + n * 17 + f * 5 + (i >> 8)) & 255); }
    POOL15[k] = { fmt: f, len: b.length, crc: crcm.crc32(b) >>> 0, data: b64.encode(b), name: ['', 'T2-', 'Duo-', 'R2-'][f] + n };
    POOL15[k].id = (POOL15[k].crc & 0x7FFFFFFF) || 1;
  }
  return POOL15[k];
}
function nome(c) { var k; for (k in POOL15) { if (POOL15[k].crc === c) { return POOL15[k].name; } } return '?' + c; }

/* Un telefono e tre orologi. L'orologio qui e' ridotto a cio' che conta: 12 slot {crc, look}, un ordine, la rotazione che salta
 * gli slot vuoti (rotation.c). `log15` = le chiamate allo storage, nell'ordine. */
function Mondo() {
  var self = this, set;
  this.st = memStorage(); this.scritte = [];
  set = this.st.setItem;
  this.st.setItem = function (k, v) { self.scritte.push(k.replace('galleria.v1.', '')); set(k, v); };
  this.w = {};
  [1, 2, 3].forEach(function (f) { self.w[f] = { slots: [null, null, null, null, null, null, null, null, null, null, null, null], order: [] }; });
  this.riavvia();
}
Mondo.prototype.riavvia = function () { this.a = new Album(this.st, log); };
/* Foto messa da un altro telefono (o prima di una reinstallazione). */
Mondo.prototype.altrui = function (f, slot, n) { this.w[f].slots[slot] = { crc: foto(f, n).crc, look: 0 }; return foto(f, n).name; };
Mondo.prototype.hello = function (f) {
  var v = [], ws = ZERO12.slice();
  this.w[f].slots.forEach(function (s, k) { if (s) { v.push([k, s.crc]); ws[k] = s.look; } });
  return lhello(ws, { format: f, valid: v });
};
/* HELLO, piano, messaggi, esiti; cade = il telefono si scollega subito dopo l'HELLO. Rende il piano. */
Mondo.prototype.sync = function (f, cade) {
  var w = this.w[f], a = this.a, pl = a.plan(this.hello(f)), sum = { order: null, deletes: [], photoCodes: [] };
  if (cade) { a.onDone({ error: 'send failed', order: null, deletes: [] }); return pl; }
  if (pl.looks) { w.slots.forEach(function (s, k) { if (s) { s.look = pl.looks[2 * k] | (pl.looks[2 * k + 1] << 8); } }); sum.looks = 'OK'; }
  if (pl.order) { w.order = pl.order.filter(function (k) { return k < 12; }); sum.order = 'OK'; }
  pl.deletes.forEach(function (k) { w.slots[k] = null; sum.deletes.push(k + ':OK'); });
  pl.photos.forEach(function (p) {
    p.load(function (err, b) {
      if (err || p.format !== f || crcm.crc32(b) >>> 0 !== p.crc) { check(false, 'foto partita male: ' + (err || p.format + ' su ' + f)); return; }
      w.slots[p.slot] = { crc: p.crc, look: p.look };
      a.onPhotoResult(p, true, 'OK');
    });
  });
  a.onDone(sum);
  return pl;
};
Mondo.prototype.tiene = function (f) { return this.w[f].slots.map(function (s, k) { return s ? k + ':' + nome(s.crc) : ''; }).filter(Boolean).join(' '); };
Mondo.prototype.gira = function (f) {
  var w = this.w[f];
  return w.order.filter(function (k) { return w.slots[k]; }).map(function (k) { return nome(w.slots[k].crc); }).join(' ');
};
/* Niente da mandare a nessuno dei due. */
Mondo.prototype.taciono = function (x, y) {
  var self = this;
  return [x, y].every(function (f) { var p = self.sync(f); return !p.photos.length && !p.deletes.length && !p.order && !p.looks; });
};
Mondo.prototype.due = function () { return JSON.parse(this.st.mem[Album.KEY]).due; };
/* `deleted` e `orderDirty` come stanno SU DISCO: e' cio' che leggerebbe una versione <= 1.3.0. */
Mondo.prototype.vista = function () { var j = JSON.parse(this.st.mem[Album.KEY]); return [j.deleted, j.orderDirty]; };
/* La pagina aperta con l'orologio f collegato: configState() di index.js + tessere e slot liberi della specifica S23 §4. */
Mondo.prototype.pagina = function (f) {
  var a = this.a, st = a.state(), w = (st.watch && st.watch.format === f) ? st.watch : null, mie = [], altre = [], estranee = [], hid = [], P = { deleted: [], added: [], looks: [] };
  st.order.forEach(function (k) { var p = st.photos[k]; (p.fmts[f] ? mie : altre).push({ slot: k, name: p.name, id: p.id, mia: !!p.fmts[f] }); });
  if (w) { w.foreign.forEach(function (k) { if (st.photos[k]) { hid.push(k); } else if (st.deleted.indexOf(k) < 0) { estranee.push({ slot: k, name: '', estranea: true }); } }); }
  P.tiles = mie.concat(altre, estranee);
  function libero(anche) {
    var k;
    for (k = 0; k < 12; k++) { if (hid.indexOf(k) < 0 && !P.tiles.some(function (t) { return t.slot === k; }) && (anche || P.deleted.concat(st.deleted).indexOf(k) < 0)) { return k; } }
    return anche ? -1 : libero(true);
  }
  P.libero = function () { return libero(false); };
  P.del = function (n) {                                                   /* n = nome della foto, o slot di una estranea */
    var i = P.tiles.map(function (t) { return typeof n === 'number' ? t.slot : t.name; }).indexOf(n), t = P.tiles.splice(i, 1)[0];
    if (t.nuova) { P.added = P.added.filter(function (e) { return e.slot !== t.slot; }); } else { P.deleted.push(t.slot); }
    return t.slot;
  };
  P.add = function (q, look) {
    var k = libero(false), i = 0;
    while (i < P.tiles.length && P.tiles[i].mia) { i++; }
    P.tiles.splice(i, 0, { slot: k, name: q.name, id: q.id, mia: true, nuova: true });
    P.added.push({ slot: k, photo_id: q.id, fmt: q.fmt, len: q.len, crc: q.crc, data: q.data, name: q.name });
    if (look) { P.looks.push(lk(k, q.id, look)); }
    return k;
  };
  P.primaDi = function (x, y) { var i = P.tiles.map(function (t) { return t.name; }), t = P.tiles.splice(i.indexOf(x), 1)[0]; P.tiles.splice(P.tiles.map(function (q) { return q.name; }).indexOf(y), 0, t); };
  P.nomi = function () { return P.tiles.map(function (t) { return t.slot + ' ' + (t.estranea ? 'estranea' : t.name + (t.mia ? '' : ' (altro)')); }).join(' | '); };
  P.salva = function () {
    var r = a.applyPayload({ v: 1, order: P.tiles.map(function (t) { return t.slot; }), deleted: P.deleted, photos: P.added, looks: P.looks.length ? P.looks : undefined },
                           { highSlots: true, noWatch: !w, fmt: f });
    eqJson(r.errors, [], 'Salva: nessun errore');
    return r;
  };
  return P;
};
/* Punto di partenza: `na` foto messe con A e gia' sul suo orologio, B collegato una volta, `nb` foto messe con B. */
function partenza(A, B, na, nb) {
  var m = new Mondo(), p, i;
  m.sync(A); p = m.pagina(A); for (i = 1; i <= na; i++) { p.add(foto(A, i)); } p.salva(); m.sync(A); m.sync(B);
  if (nb) { p = m.pagina(B); for (i = 1; i <= nb; i++) { p.add(foto(B, i)); } p.salva(); m.sync(B); }
  return m;
}

[[1, 2, 'Duo: '], [1, 3, 'Round 2: '], [3, 1, 'Round 2, poi Time 2: ']].forEach(function (c) {
  var A = c[0], B = c[1], w = 'con B = ' + c[2];
  function fa(n) { return foto(A, n).name; }
  function fb(n) { return foto(B, n).name; }

  (function () {
    /* a) con B collegato si toglie una foto di A. Il telefono non parla mai di A a B, e se lo ricorda sul disco */
    var m = partenza(A, B, 2, 1), p = m.pagina(B), n, d = {};
    eq(p.nomi(), '2 ' + fb(1) + ' | 0 ' + fa(1) + ' (altro) | 1 ' + fa(2) + ' (altro)', w + 'a: la pagina con B');
    p.del(fa(1)); p.salva();
    d[A] = { del: [[0, foto(A, 1).crc]], ord: true };
    eqJson([m.due(), m.a.data.deleted, m.a.data.orderDirty], [d, [], false], w + 'a: segnata per A; la vista, che e\' di B, non ne parla');
    n = m.sync(B);
    eqJson([n.photos.length, n.deletes, n.order], [0, [], null], w + 'a: a B non arriva niente');
    n = m.sync(A);
    eqJson([n.deletes, m.tiene(A), m.tiene(B)], [[0], '1:' + fa(2), '2:' + fb(1)], w + 'a: sparisce da A, e solo da A');
    eq(m.due(), undefined, w + 'a: detto tutto, il campo sparisce');
    m.scritte = [];
    check(m.taciono(A, B), w + 'a: poi silenzio');
    eqJson(m.scritte, ['watch', 'watch'], w + 'a: e cambiare orologio non riscrive l\'album');
  })();

  (function () {
    /* a2) come a, ma B ha una foto di un altro telefono in quello slot: non si vede e non si tocca */
    var m = new Mondo(), p, x = m.altrui(B, 0, 77);
    m.sync(A); p = m.pagina(A); p.add(foto(A, 1)); p.salva(); m.sync(A); m.sync(B);
    eqJson(m.a.data.watch.foreign, [0], w + 'a2: la foto di A non copre quella che B ha li\'');
    p = m.pagina(B); p.del(fa(1)); p.salva();
    eqJson([m.sync(B).deletes, m.tiene(B)], [[], '0:' + x], w + 'a2: B tiene la sua');
    eqJson([m.sync(A).deletes, m.tiene(A)], [[0], ''], w + 'a2: A perde quella tolta');
  })();

  (function () {
    /* b) album pieno di foto di A: con B se ne toglie una e nello stesso Salva se ne mette una, nello stesso slot */
    var m = partenza(A, B, 12, 0), p = m.pagina(B), k, x = {};
    eq(p.libero(), -1, w + 'b: dodici foto sono dodici anche con B');
    k = p.del(fa(5));
    eq(p.add(foto(B, 1)), k, w + 'b: lo slot si riusa');
    p.salva();
    x[A] = { del: [[k, foto(A, 5).crc]], ord: true }; x[B] = { del: [], ord: true };
    eqJson(m.due(), x, w + 'b: la voce c\'e\' anche se nello slot ora c\'e\' una foto di B');
    m.sync(B);
    eqJson([m.sync(A).deletes, m.tiene(A).split(' ').length, m.tiene(A).indexOf(fa(5) + ' '), m.tiene(B)], [[k], 11, -1, k + ':' + fb(1)], w + 'b: A ne ha undici, B una');
    check(m.taciono(A, B), w + 'b: poi silenzio');
  })();

  (function () {
    /* c) sostituzione diretta nello stesso slot (solo dev server) */
    var m = partenza(A, B, 2, 0), q = foto(B, 1);
    m.a.applyPayload({ v: 1, photos: [{ slot: 0, photo_id: q.id, fmt: q.fmt, len: q.len, crc: q.crc, data: q.data, name: q.name }] }, {});
    m.sync(B); m.sync(A);
    eqJson([m.tiene(A), m.tiene(B)], ['1:' + fa(2), '0:' + fb(1)], w + 'c: ognuno le sue');
  })();

  (function () {
    /* d) ordine di A cambiato, A cade prima della sync, si collega B, poi torna A */
    var m = partenza(A, B, 3, 2), p, gb = m.gira(B);
    m.sync(A); p = m.pagina(A); p.primaDi(fa(2), fa(1)); p.salva(); m.sync(A, true);
    eq(m.vista()[1], true, w + 'd: su disco, l\'ordine in attesa e\' di A');
    eq(m.sync(B).order, null, w + 'd: a B non si manda un ordine che per lui non cambia');
    eq(m.vista()[1], false, w + 'd: e collegato B il disco non lo dice piu\' (una versione vecchia lo manderebbe a B)');
    m.riavvia(); m.sync(A);
    eqJson([m.gira(A), m.gira(B)], [[fa(2), fa(1), fa(3)].join(' '), gb], w + 'd: A riceve il suo');
  })();

  (function () {
    /* d2) con B collegato si riordinano le foto di B: ad A niente */
    var m = partenza(A, B, 3, 2), p = m.pagina(B);
    p.primaDi(fb(2), fb(1)); p.salva();
    check(m.sync(B).order !== null, w + 'd2: B riceve l\'ordine');
    eq(m.gira(B), fb(2) + ' ' + fb(1), w + 'd2: e lo segue');
    m.sync(A); eq(m.sync(A).order, null, w + 'd2: A no');
    eq(m.gira(A), [fa(1), fa(2), fa(3)].join(' '), w + 'd2: A gira come prima');
  })();

  (function () {
    /* e) aspetti: la foto tolta con B e rimessa con A non e' doppia e nasce "come le altre" */
    var m = new Mondo(), p;
    m.sync(A); p = m.pagina(A); p.add(foto(A, 1), [1, 4, 2, -1]); p.salva(); m.sync(A); m.sync(B);
    eq(m.w[A].slots[0].look, 0x76, w + 'e: aspetto su A');
    p = m.pagina(B); p.del(fa(1)); p.add(foto(B, 1)); p.salva(); m.sync(B);
    m.sync(A); p = m.pagina(A); p.add(foto(A, 1)); p.salva(); m.sync(A);
    eq(m.tiene(A).split(fa(1)).length - 1, 1, w + 'e: su A una volta sola');
    eq(m.w[A].slots.filter(Boolean)[0].look, 0, w + 'e: senza l\'aspetto di prima');
    /* lo stesso prima che A sappia della rimozione: stessa foto, stesso slot. La voce cade e l'aspetto si toglie */
    m = new Mondo(); m.sync(A); p = m.pagina(A); p.add(foto(A, 1), [1, 4, 2, -1]); p.salva(); m.sync(A); m.sync(B);
    p = m.pagina(B); p.del(fa(1)); p.salva(); m.sync(B);
    m.a.applyPayload({ v: 1, photos: [{ slot: 0, photo_id: foto(A, 1).id, fmt: A, len: foto(A, 1).len, crc: foto(A, 1).crc, data: foto(A, 1).data }] }, {});
    p = m.sync(A);
    eqJson([p.deletes, p.photos.length, m.w[A].slots[0] && m.w[A].slots[0].look], [[], 0, 0], w + 'e: rimessa uguale: non parte e non si toglie, l\'aspetto si\'');
  })();

  (function () {
    /* h) pagina aperta con B quando l'ultimo HELLO e' di A: niente snapshot, slot alti, le foto di B restano */
    var m = new Mondo(), p, x = [m.altrui(B, 0, 71), m.altrui(B, 1, 72)], y = m.altrui(A, 5, 73);
    m.sync(A); p = m.pagina(B);
    eq(p.nomi(), '', w + 'h: l\'estranea di A non si mostra');
    p.add(foto(B, 1)); p.salva(); m.sync(B);
    eqJson([m.tiene(B), m.tiene(A)], ['0:' + x[0] + ' 1:' + x[1] + ' 11:' + fb(1), '5:' + y], w + 'h: nessuna foto coperta');
    /* e se l'HELLO di B arriva a pagina aperta, gli slot che ha si saltano */
    m = new Mondo(); x = [m.altrui(B, 11, 71)]; m.altrui(A, 10, 73);
    m.sync(A); p = m.pagina(B); m.sync(B); p.add(foto(B, 1)); p.salva(); m.sync(B);
    eq(m.tiene(B), '10:' + fb(1) + ' 11:' + x[0], w + 'h: slot alti guardando l\'orologio giusto');
    /* Salva prima dell'HELLO di B: lo snapshot di A non dice niente sugli slot di B */
    m = new Mondo(); m.altrui(A, 11, 73); m.sync(A); p = m.pagina(B); p.add(foto(B, 1)); p.salva();
    eqJson(m.a.data.order, [11], w + 'h: lo slot 11 e\' di A, per B e\' libero');
  })();

  (function () {
    /* i) una "solo sull'orologio" di A tolta con A; B ha una foto sua in quello slot, e si collega prima */
    var m = new Mondo(), p, y = m.altrui(A, 5, 73), x = m.altrui(B, 5, 74), d = {};
    m.sync(A); p = m.pagina(A); eq(p.nomi(), '5 estranea', w + 'i: la pagina con A'); p.del(5); p.salva();
    d[A] = { del: [[5, foto(A, 73).crc]] };
    eqJson([m.due(), m.a.data.deleted], [d, [5]], w + 'i: segnata per A, col suo CRC');
    eqJson([m.sync(B).deletes, m.tiene(B)], [[], '5:' + x], w + 'i: B tiene la sua');
    eqJson([m.vista(), m.due()], [[[], false], d], w + 'i: collegato B, l\'eliminazione di A e\' via dalla vista anche su disco');
    eqJson([m.sync(A).deletes, m.tiene(A), y !== x], [[5], '', true], w + 'i: A la perde');
  })();

  (function () {
    /* j) eliminazione in attesa per A; intanto un altro telefono ha messo una foto in quello slot */
    var m = partenza(A, B, 1, 0), p = m.pagina(B), y;
    p.del(fa(1)); p.salva(); m.sync(B); y = m.altrui(A, 0, 75);
    eqJson([m.sync(A).deletes, m.tiene(A), m.a.data.watch.foreign, m.due() === undefined || !m.due()[A]], [[], '0:' + y, [0], true], w + 'j: la foto dell\'altro telefono resta');
    /* senza cambiare orologio lo slot si elimina com'era fino alla 1.3.0 */
    m = partenza(A, A, 1, 0); p = m.pagina(A); p.del(fa(1)); p.salva(); m.altrui(A, 0, 75);
    eqJson(m.sync(A).deletes, [0], w + 'j: stesso orologio, regola di sempre');
  })();

  (function () {
    /* k) foto di A sostituita su A senza sync, poi tolta con B: su A c'e' ancora la prima */
    var m = partenza(A, B, 1, 0), p, d = {};
    m.sync(A); p = m.pagina(A); p.del(fa(1)); p.libero = null; p.add(foto(A, 2));
    p.added[0].slot = 0; p.tiles[0].slot = 0;                              /* la pagina sceglierebbe lo slot 1: qui si prova il riuso */
    p.salva(); m.sync(A, true);
    d[A] = { del: [[0, foto(A, 1).crc]], ord: true };
    eqJson([m.due(), m.a.data.deleted], [d, []], w + 'k: voce nascosta sotto la foto nuova');
    m.sync(B); p = m.pagina(B); p.del(fa(2)); p.salva(); m.sync(B); m.riavvia();
    eqJson([m.sync(A).deletes, m.tiene(A)], [[0], ''], w + 'k: A resta vuoto');
    /* e se B non c'entra: la nuova copre la vecchia, nessuna eliminazione, la voce sparisce da sola */
    m = partenza(A, B, 1, 0); m.sync(A); p = m.pagina(A); p.del(fa(1)); p.add(foto(A, 2)); p.added[0].slot = 0; p.tiles[0].slot = 0; p.salva();
    d = m.sync(A);
    eqJson([d.deletes, d.photos.length, m.tiene(A)], [[], 1, '0:' + fa(2)], w + 'k: coperta');
    m.sync(A); eqJson([Object.keys(m.a.data.due), m.a.data.deleted], [[], []], w + 'k: niente piu\' da dire');
  })();

  (function () {
    /* k2) foto di B nello slot di una foto di A appena tolta; il payload di quella di B si perde: ad A l'eliminazione arriva
     * lo stesso (cade solo la voce del formato perso) */
    var m = partenza(A, B, 1, 0), p = m.pagina(B), d = {};
    p.del(fa(1)); p.add(foto(B, 1)); p.added[0].slot = 0; p.tiles[0].slot = 0; p.salva();
    delete m.st.mem[PKEY(0, B)];
    m.a.plan(m.hello(B)).photos[0].load(function (err) { eq(err, 'payload assente', w + 'k2: la foto di B non parte'); });
    d[A] = { del: [[0, foto(A, 1).crc]], ord: true };
    eqJson([m.a.count(), m.due()[A]], [0, d[A]], w + 'k2: persa la foto di B, la voce di A resta');
    m.riavvia();
    eqJson([m.sync(A).deletes, m.tiene(A)], [[0], ''], w + 'k2: e A la perde');
  })();

  (function () {
    /* l) il caso a con il PKJS riavviato a ogni passo, come fa l'app quando si cambia orologio */
    var m = partenza(A, B, 2, 1), p;
    m.riavvia(); p = m.pagina(B); p.del(fa(1)); p.salva(); m.riavvia(); m.sync(B); m.riavvia(); m.sync(A);
    eqJson([m.tiene(A), m.tiene(B)], ['1:' + fa(2), '2:' + fb(1)], w + 'l: come senza riavvii');
  })();

  (function () {
    /* m) foto di A mai mandate a B: una riga di log sola, tutte le altre strade zitte */
    var m = partenza(A, B, 3, 0), n = LOGS.length, pl = m.sync(B);
    eqJson([pl.photos.length, pl.deletes, pl.order, m.tiene(B)], [0, [], null, ''], w + 'm: niente a B');
    eqJson(LOGS.slice(n).filter(function (l) { return /altro orologio/.test(l); }), ['[album] slot 0,1,2: foto per un altro orologio (non formato ' + B + ')'], w + 'm: una riga per HELLO');
    check(asciiLogs(n), w + 'm: log solo ASCII');
    n = LOGS.length; m.sync(A);
    eq(logsSince(n).indexOf('altro orologio'), -1, w + 'm: con il suo orologio la riga non c\'e\'');
  })();
});

(function () {
  /* "0", il primo che si collega: cio' che si toglie prima di ogni HELLO. Vale per lui solo, anche se poi il PKJS riparte */
  var m = new Mondo(), n;
  m.altrui(1, 9, 1); m.altrui(2, 9, 1);
  m.a.applyPayload({ v: 1, deleted: [9] }, {});
  eqJson([m.due(), m.a.data.deleted], [{ 0: { del: [[9, 0]] } }, [9]], 'primo orologio: voce "0", CRC ignoto');
  n = m.a.plan(m.hello(1));
  eqJson(n.deletes, [9], 'primo orologio: la elimina');
  eqJson(m.due(), { 0: { del: [[9, 0]] } }, 'primo orologio: il JSON non si riscrive per questo');
  m.riavvia();                                                             /* il PKJS muore prima degli esiti */
  eqJson(m.a.data.due, { 1: { del: [[9, 0]], ord: false } }, 'riletta: lo snapshot dice di chi e\'');
  m.scritte = [];
  eqJson(m.sync(2).deletes, [], 'il secondo orologio non c\'entra');
  eqJson([m.scritte, m.due()], [['album', 'watch'], { 1: { del: [[9, 0]] } }], 'e adesso il formato si scrive, PRIMA dello snapshot nuovo');
  m.riavvia(); eqJson([m.a.data.deleted, m.sync(1).deletes, m.tiene(1), m.tiene(2)], [[], [9], '', '9:Duo-1'], 'tornato il primo: eliminata da lui');
  /* un orologio di formato ignoto riceve solo le voci "0", mai quelle degli altri */
  m = partenza(1, 2, 2, 0); m.sync(1); m.pagina(1); m.a.applyPayload({ v: 1, deleted: [0] }, { fmt: 1 });
  n = m.a.plan(hello({ format: 7, valid: [[0, 5], [1, 5]] }));
  eqJson([n.deletes, n.order, m.a.data.watch.foreign, m.a.data.deleted], [[], null, [0], []], 'formato ignoto: nessuna eliminazione di un altro');
  eqJson(m.sync(1).deletes, [0], 'e a chi tocca arriva ancora');
  m = new Mondo(); m.a.applyPayload({ v: 1, deleted: [9] }, {});
  eqJson(m.a.plan(hello({ format: 7, valid: [[9, 5]] })).deletes, [9], 'formato ignoto ma primo: la voce "0" si\'');
})();

(function () {
  /* album di una versione <= 1.3.0 con cose in sospeso: sono dell'ultimo orologio che ha visto; se non ne ha visti, del primo */
  function vecchio(watch, valid) {
    var f = storedAlbum({ photos: [rec(1, C6)], order: [0], deleted: [4, 2, 0], orderDirty: true });
    if (watch) { f.st.setItem(Album.WKEY, JSON.stringify({ at: 1, format: watch, maxChunk: 4096, settingsCrc: 1, slots: hello({ valid: valid }).slots, foreign: [] })); }
    f.st.writes = {};
    return f;
  }
  var f = vecchio(1), a = f.load(), pl;
  eqJson([a.data.deleted, a.data.orderDirty, a.data.due], [[4, 2], true, { 1: { del: [[4, 0], [2, 0]], ord: true } }], 'album vecchio: in sospeso per l\'ultimo orologio visto');
  eqJson([f.st.writesOf(Album.KEY), f.st.payloadReads()], [1, 1], 'album vecchio: una scrittura sola, quella della migrazione di S7');
  pl = a.plan(hello({ format: 2, valid: [[2, 5], [4, 5]] }));
  eqJson([pl.deletes, pl.order], [[], null], 'album vecchio, si collega un altro orologio: niente');
  pl = new Album(f.st, log).plan(hello({ format: 1, valid: [[2, 5], [0, C6]] }));
  eqJson([pl.deletes, pl.order && pl.order[0]], [[2], 0], 'album vecchio, torna il suo: eliminazione e ordine');
  a = vecchio(null).load();
  pl = a.plan(hello({ format: 2, valid: [[2, 5], [4, 5]] }));
  eqJson(pl.deletes, [4, 2], 'album vecchio senza snapshot: il primo che si collega');
  /* di QUALE foto parlava lo dice lo snapshot, se in quello slot ne ha una: cambiato orologio, una foto che un altro telefono
   * ha messo li' nel frattempo non si tocca */
  f = vecchio(1, [[2, 5], [0, C6]]); a = f.load();
  eqJson(a.data.due, { 1: { del: [[4, 0], [2, 5]], ord: true } }, 'album vecchio: il CRC viene dallo snapshot, 0 se li\' non ha niente');
  eqJson(a.plan(hello({ format: 1, valid: [[2, 9], [0, C6]] })).deletes, [2], 'album vecchio, stesso orologio: lo slot si elimina com\'era fino alla 1.3.0');
  f = vecchio(1, [[2, 5], [0, C6]]); f.load().plan(hello({ format: 2 }));
  eqJson(new Album(f.st, log).plan(hello({ format: 1, valid: [[2, 9], [0, C6]] })).deletes, [], 'album vecchio, cambiato orologio: la foto di un altro telefono resta');
  f = vecchio(1, [[2, 5], [0, C6]]); f.load().plan(hello({ format: 2 }));
  eqJson(new Album(f.st, log).plan(hello({ format: 1, valid: [[2, 5], [0, C6]] })).deletes, [2], 'album vecchio, cambiato orologio: quella giusta si toglie');
  eqJson(vecchio(2, [[2, 5]]).load().data.due, { 2: { del: [[4, 0], [2, 5]], ord: true } }, 'album vecchio, ultimo orologio un Duo: voce e CRC suoi');
  /* niente in sospeso: niente campo */
  a = storedAlbum({ photos: [rec(1, C6)], order: [0] }).load();
  eqJson([a.data.due, a.data.deleted, a.data.orderDirty], [{}, [], false], 'album vecchio senza niente in sospeso');
})();

(function () {
  /* JSON ostile: resta solo cio' che torna; mai un'eccezione */
  function due(d, over) {
    var o = { photos: [rec(1, C6, C1)], order: [0], due: d }, k;
    for (k in (over || {})) { o[k] = over[k]; }
    return storedAlbum(o).load().data;
  }
  eqJson(due({ 1: { del: [[3, 7], [3, 7], [12, 1], [-1, 1], 'x', null, [4], [5, -1], [6, 'z'], [7, null], [8, 1.5], [9, 0], [10, '7']], ord: 1 }, 2: { ord: true }, 4: { del: [[1, 1]] }, x: 3 }).due,
         { 1: { del: [[3, 7], [5, 0xFFFFFFFF], [9, 0]], ord: false }, 2: { del: [], ord: true } }, 'due ostile: voci pulite, un CRC non intero non diventa 0');
  [{}, [], { 1: null }, { 1: 7, 2: 'x', 3: [] }, { 1: { del: 'x', ord: 'x' } }, { 1: { del: {} } }].forEach(function (d) {
    eqJson(due(d, { deleted: [4], orderDirty: true }).due, {}, 'due ' + JSON.stringify(d) + ': niente in sospeso, `deleted` non conta');
  });
  [null, 7, 'x', false].forEach(function (d) {
    eqJson(due(d, { deleted: [4], orderDirty: true }).due, { 0: { del: [[4, 0]], ord: true } }, 'due ' + JSON.stringify(d) + ': come se mancasse');
  });
  /* un CRC rovinato non e' «qualunque foto»: sul Time 2, dove nello slot c'e' la foto di un altro telefono, non si elimina niente.
   * Lo 0 scritto come numero invece lo e' (stesso orologio di prima: la regola del CRC di chi ha cambiato orologio non c'entra) */
  [['CRC null', [0, null], []], ['CRC stringa', [0, '' + C6], []], ['CRC assente', [0], []], ['CRC 0', [0, 0], [0]]].forEach(function (c) {
    var f = storedAlbum({ due: { 1: { del: [c[1]] } } });
    f.st.setItem(Album.WKEY, JSON.stringify({ at: 1, format: 1, maxChunk: 4096, settingsCrc: 1, slots: hello({ valid: [[0, 0x7777]] }).slots, foreign: [] }));
    eqJson(f.load().plan(hello({ format: 1, valid: [[0, 0x7777]] })).deletes, c[2], 'due, ' + c[0] + ': deletes sul Time 2');
  });
  (function () {
    /* lo stesso con la storia intera: foto tolta dal Time 2 con il Duo collegato, voce rovinata sul disco, il Time 2 torna con la foto di un altro */
    [['buono', function (e) { return e; }], ['null', function (e) { return [e[0], null]; }], ['stringa', function (e) { return [e[0], '' + e[1]]; }],
     ['assente', function (e) { return [e[0]]; }]].forEach(function (c) {
      var m = partenza(1, 2, 1, 0), p = m.pagina(2), j;
      p.del(foto(1, 1).name); p.salva();
      j = JSON.parse(m.st.mem[Album.KEY]);
      eqJson(j.due[1].del, [[0, foto(1, 1).crc]], 'CRC ' + c[0] + ': la voce per il Time 2');
      j.due[1].del[0] = c[1](j.due[1].del[0]);
      m.st.mem[Album.KEY] = JSON.stringify(j);
      m.altrui(1, 0, 9); m.riavvia();
      eqJson(m.sync(1).deletes, [], 'CRC ' + c[0] + ': la foto di un altro telefono resta');
    });
  })();
  /* voci su uno slot che ha una foto: restano (nascoste), ma non nella vista */
  eqJson(due({ 1: { del: [[0, 5], [8, 6]] } }).deleted, [8], 'voce nascosta: fuori dalla vista');
})();

(function () {
  /* la vista `deleted`/`orderDirty`: solo l'ultimo orologio visto */
  var m = partenza(1, 2, 3, 2), a = m.a, j;
  a.applyPayload({ v: 1, deleted: [2, 4, 0] }, { fmt: 2 });
  j = JSON.parse(m.st.mem[Album.KEY]);
  eqJson([j.deleted, j.orderDirty, Object.keys(j.due)], [[4], true, ['1', '2']], 'vista scritta nel JSON: solo l\'orologio 2');
  check(/eliminazioni \[4\]/.test(a.summary()), 'riepilogo: la vista');
  m.sync(2); eqJson([a.data.deleted, a.data.orderDirty], [[], false], 'orologio 2 servito');
  a.plan(m.hello(1));
  eqJson([a.data.deleted, a.data.orderDirty], [[0, 2], true], 'vista dell\'orologio 1');
  a.onDone({ order: 'OK', deletes: ['2:OK', '0:STORAGE_ERR'] });
  eqJson(a.data.due, { 1: { del: [[0, foto(1, 1).crc]], ord: false } }, 'esiti: solo cio\' che l\'orologio ha confermato');
  a = partenza(1, 2, 1, 1).a;
  a.applyPayload({ v: 1, deleted: [0, 1] }, { fmt: 2 });
  a.onDone({ order: 'OK', deletes: ['0:OK', '1:OK'] });
  eqJson([a.data.due[1].del.length, a.data.due[2]], [1, { del: [], ord: true }], 'esiti di una sync con 2: la voce di 1 resta; l\'ordine, cambiato dopo il piano, pure');
  /* eliminazione confermata sotto una foto per un altro orologio: il JSON si aggiorna */
  m = partenza(1, 2, 1, 0); a = m.a; a.applyPayload({ v: 1, deleted: [0], photos: [{ slot: 0, photo_id: 5, fmt: 2, len: LEN1, crc: C1, data: R1 }] }, { fmt: 2 });
  a.plan(m.hello(1)); a.onDone({ deletes: ['0:OK'] });
  eqJson(m.due()[1], { del: [], ord: true }, 'eliminazione confermata sotto una foto del Duo: tolta anche dal disco');
})();

(function () {
  /* cambiando orologio l'album si riscrive solo se il disco non dice piu' la stessa cosa: `due` e la vista */
  var m = partenza(1, 2, 2, 1);
  m.a.applyPayload({ v: 1, deleted: [0] }, { fmt: 1 }); m.sync(1, true);
  function cambia(f) { m.scritte = []; m.sync(f, true); return m.scritte; }
  m.riavvia(); eqJson([cambia(2), m.vista()], [['album', 'watch'], [[], false]], 'cambio di orologio: vista riscritta, PRIMA dello snapshot');
  m.a.plan(m.hello(2)); eqJson([cambia(3), cambia(2)], [['watch'], ['watch']], 'poi fra due orologi a cui non c\'e\' niente da dire: solo lo snapshot');
  m.riavvia(); eqJson(cambia(3), ['watch'], 'anche con il PKJS ripartito');
  eqJson([cambia(1), m.vista()], [['album', 'watch'], [[0], true]], 'torna quello a cui c\'e\' da dire: la vista e\' la sua');
  /* la scrittura dell'album fallisce al cambio (memoria piena): la rifa' il cambio dopo, anche se la vista in RAM non cambia piu' */
  m.st.failPattern = /\.album$/; m.riavvia(); m.sync(2, true); m.st.failPattern = null;
  eqJson(m.vista(), [[0], true], 'album non scritto al cambio: su disco resta la vista di prima');
  m.riavvia(); eqJson([cambia(3), m.vista()], [['album', 'watch'], [[], false]], 'e il cambio dopo la corregge');
  m.riavvia(); eqJson(m.sync(1).deletes, [0], 'l\'eliminazione arriva al suo orologio');
  m = new Mondo(); m.sync(1); m.sync(2); m.riavvia(); m.sync(3);
  eqJson([m.scritte, m.st.has(Album.KEY)], [['watch', 'watch', 'watch'], false], 'telefono senza album: cambiare orologio non ne scrive uno');
})();

(function () {
  /* reset() con qualcosa in sospeso: non ne resta traccia, nemmeno come scrittura al cambio di orologio */
  var m = partenza(1, 2, 2, 1);
  m.a.applyPayload({ v: 1, deleted: [0] }, { fmt: 2 }); m.a.reset(); m.scritte = [];
  eqJson([m.sync(1).deletes, m.sync(2).deletes, m.scritte, m.st.has(Album.KEY)], [[], [], ['watch', 'watch'], false], 'reset(): niente in sospeso');
})();

(function () {
  /* opts.fmt: una "solo sull'orologio" e' dell'orologio della PAGINA, non dell'ultimo HELLO */
  var m = new Mondo();
  m.altrui(1, 5, 1); m.altrui(2, 5, 1); m.sync(1); m.sync(2);
  m.a.applyPayload({ v: 1, deleted: [5] }, { fmt: 1 });
  eqJson([m.due(), m.a.data.deleted], [{ 1: { del: [[5, 0]] } }, []], 'pagina di 1, ultimo HELLO di 2: voce per 1, CRC non noto');
  eqJson([m.sync(2).deletes, m.sync(1).deletes, m.tiene(2)], [[], [5], '5:Duo-1'], 'eliminata da 1');
  m.a.applyPayload({ v: 1, deleted: [5] }, {});
  eqJson(m.due(), { 1: { del: [[5, 0]] } }, 'senza opts.fmt: l\'ultimo HELLO');
  m = new Mondo(); m.altrui(2, 5, 1); m.sync(2);
  [undefined, null, 99, '2'].forEach(function (x) {
    m.a.applyPayload({ v: 1, deleted: [5] }, { fmt: x });
    eqJson(m.a.data.due, { 2: { del: [[5, foto(2, 1).crc]], ord: false } }, 'opts.fmt ' + JSON.stringify(x) + ': vale l\'ultimo HELLO, col CRC dello snapshot');
  });
})();

(function () {
  /* voci e foto che arrivano nello stesso slot */
  var m = partenza(1, 3, 1, 0), a = m.a, q = foto(1, 2), r = foto(3, 1), c1 = foto(1, 1).crc;
  function metti(x, slot) { return a.applyPayload({ v: 1, photos: [{ slot: slot, photo_id: x.id, fmt: x.fmt, len: x.len, crc: x.crc, data: x.data, name: x.name }] }, {}); }
  a.applyPayload({ v: 1, deleted: [0] }, { fmt: 3 });
  metti(r, 0); eqJson(m.due()[1].del, [[0, c1]], 'coperta da una foto per un altro orologio: resta');
  metti(q, 0); eqJson(m.due()[1].del, [[0, c1]], 'coperta da una foto per lo stesso orologio: resta, nascosta');
  metti(foto(1, 1), 0); eqJson(m.due()[1].del, [[0, q.crc]], 'rimessa uguale: la sua voce cade, quella della foto di mezzo no');
  /* una voce senza CRC cade con una foto per quell'orologio, non con quella di un altro */
  m = new Mondo(); a = m.a; m.altrui(1, 6, 9); m.sync(3); a.applyPayload({ v: 1, deleted: [6] }, { fmt: 1 });
  metti(r, 6); eqJson(m.due()[1].del, [[6, 0]], 'voce senza CRC: una foto del Round 2 non la toglie');
  metti(q, 6); eqJson((m.due()[1] || { del: 'assente' }).del, [], 'voce senza CRC: una foto del Time 2 si\'');
  /* "solo sull'orologio" tolta e coperta nello stesso Salva da una foto poi tolta con un altro orologio */
  m = new Mondo(); a = m.a; m.altrui(1, 4, 9); m.sync(1);
  a.applyPayload({ v: 1, deleted: [4], photos: [{ slot: 4, photo_id: q.id, fmt: 1, len: q.len, crc: q.crc, data: q.data }] }, { fmt: 1 });
  m.sync(3); a.applyPayload({ v: 1, deleted: [4] }, { fmt: 3 }); m.riavvia();
  eqJson([m.sync(1).deletes, m.tiene(1)], [[4], ''], 'estranea coperta e mai sostituita: tolta lo stesso');
  /* payload della foto nuova perso: come nella 1.3.0, sull'orologio resta quella di prima e torna visibile */
  m = partenza(1, 3, 1, 0); a = m.a; m.sync(1); a.applyPayload({ v: 1, deleted: [0], photos: [{ slot: 0, photo_id: q.id, fmt: 1, len: q.len, crc: q.crc, data: q.data }] }, { fmt: 1 });
  delete m.st.mem[PKEY(0, 1)];
  a.plan(m.hello(1)).photos[0].load(function () {});
  eqJson([a.count(), a.data.due[1].del], [0, []], 'payload perso: la voce nascosta cade');
  eqJson([m.sync(1).deletes, m.a.data.watch.foreign, m.tiene(1)], [[], [0], '0:T2-1'], 'payload perso: la foto di prima resta, estranea');
  m = partenza(1, 2, 2, 2); a = m.a; m.w[1].slots[1] = null; delete m.st.mem[PKEY(1, 1)];
  a.plan(m.hello(1)).photos[0].load(function () {});
  eqJson([a.count(), Object.keys(m.due())], [3, ['1']], 'payload perso: l\'ordine cambia solo per il suo orologio');
})();

(function () {
  /* a chi si rimanda l'ordine */
  var m = partenza(1, 2, 3, 2), a = m.a;
  function chi(p) { a.applyPayload(p, {}); return [1, 2].filter(function (f) { return a.data.due[f] && a.data.due[f].ord; }).join(''); }
  m.sync(1); check(m.taciono(1, 2), 'ordine: si parte in pari');
  eqJson(a.data.order, [3, 4, 0, 1, 2], 'ordine: prima le foto dell\'ultima pagina');
  eq(chi({ v: 1, order: [0, 3, 1, 4, 2] }), '', 'mescolate senza cambiare le due sequenze: a nessuno');
  eq(chi({ v: 1, order: [0, 4, 1, 3, 2] }), '2', 'cambia solo la sequenza del Duo');
  m.sync(2);
  eq(chi({ v: 1, order: [1, 4, 0, 3, 2] }), '1', 'cambia solo la sequenza del Time 2');
  m.sync(1);
  eq(chi({ v: 1, order: [0, 3, 1, 4, 2] }), '12', 'cambiano tutte e due');
  /* foto in due formati (solo dev server): e' nella sequenza di tutti e due */
  m = new Mondo(); a = m.a;
  a.applyPayload({ v: 1, photos: [entry(0, 7, 1), entry(0, 7, 2), entry(1, 8, 1)] }, {}); m.sync(1); m.sync(2);
  eq(chi({ v: 1, order: [1, 0] }), '1', 'due formati: per il Duo la sequenza e\' la stessa');
  m.sync(1); a.applyPayload({ v: 1, deleted: [0] }, {});
  eqJson([m.due(), m.sync(1).deletes, m.sync(2).deletes], [{ 1: { del: [[0, C6]], ord: true }, 2: { del: [[0, C1]], ord: true } }, [0], [0]], 'due formati: tolta da tutti e due gli orologi');
})();

/* ============================================================ esito */

var bugIds = Object.keys(g_bugs).sort();
console.log('album: ' + g_ok + ' ok, ' + g_fail + ' falliti' +
            (bugIds.length ? ' (di cui ' + bugIds.reduce(function (n, k) { return n + g_bugs[k]; }, 0) +
             ' asserzioni sui BUG NOTI del sorgente: ' + bugIds.join(', ') + ')' : ''));
if (bugIds.length) {
  console.log('  BUG A — album.js:319-331 applyPayload: le eliminazioni sono applicate DOPO le foto, quindi');
  console.log('          un payload che elimina e riempie lo stesso slot perde la foto nuova e lascia lo');
  console.log('          slot fra le eliminazioni pendenti (design §5.1: "uno slot riempito da questo');
  console.log('          payload non può restare fra le eliminazioni pendenti").');
  console.log('  BUG B — album.js:171-178 _load: l\'ordine viene già ripulito prima di _fixOrder, che quindi');
  console.log('          non si accorge della correzione e non marca orderDirty: l\'ordine corretto non');
  console.log('          viene mai inviato all\'orologio.');
  console.log('  BUG C — album.js:175 _load: `deleted` non viene filtrato contro le foto presenti, così un');
  console.log('          JSON incoerente fa mandare ALBUM_ORDER e ALBUM_DELETE per lo stesso slot.');
}
process.exit(g_fail ? 1 : 0);
