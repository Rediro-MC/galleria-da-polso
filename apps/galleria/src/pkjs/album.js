/* album.js — l'album del telefono (S5b): foto, ordine, impostazioni ed eliminazioni pendenti
 * in localStorage, e il "piano" di sync calcolato a ogni HELLO (docs/design/galleria.md §5.1).
 *
 * Modulo PURO: nessun `Pebble`, nessun XHR. Riceve uno `storage` con getItem/setItem/removeItem
 * (localStorage sul telefono e in pypkjs, un oggetto in memoria nei test node) e un `log`.
 * ES5 (WebView Android, JavaScriptCore iOS, pypkjs); nessuna eccezione esce dai metodi pubblici:
 * gli errori tornano nei risultati e nel log.
 *
 * Chiavi:
 *   galleria.v1.album        JSON {v, photos[12], order[], orderGen, settings{}, settingsSet, deleted[], orderDirty}
 *   galleria.v1.watch        JSON {at, format, maxChunk, settingsCrc, openMs, looks, slots[12], foreign[]} = ultimo HELLO (per la config page)
 *                            (`openMs`, v1.9: ms dell'apertura del file persist sull'orologio; null se l'HELLO non lo porta;
 *                            `looks`, AF: 12 parole con l'aspetto di ogni foto; null se l'orologio non le manda, <= 1.2.0)
 *   galleria.v1.p<slot>.<fmt>  payload base64url senza padding (fmt 1 raw6 emery, 2 raw1 flint, 3 raw6r gabbro)
 *
 * Formati (S21/D231): l'elenco unico e' formats.js; qui nessuna lunghezza e nessun "altro formato". Una foto puo'
 * averne uno, due o tutti e resta nell'album finche' ne ha almeno uno buono. Regola delle rimozioni (goneFmts): via
 * dallo slot una foto, i payload raw6 e raw1 si tolgono sempre, come fino alla 1.3.0; quello di un formato piu' nuovo
 * solo se i metadati della foto lo elencano. Con un Time 2 o un Duo la sequenza delle chiamate allo storage resta
 * quindi, chiamata per chiamata, quella di prima. `v` dell'album resta 1: una versione <= 1.3.0 legge le foto che
 * hanno anche raw6 o raw1 e alla prima scrittura dimentica il raw6r (il payload .3 resta orfano nello storage finche'
 * quello slot non riceve un altro raw6r).
 *
 * Campo `stored` (S7, F12): ogni formato dei metadati (`photos[k].fmts[fmt].stored`) dice se il
 * payload è su disco. Il JSON dell'album è la SOLA fonte per plan()/summary()/state()/applyPayload():
 * nessuno di questi legge le chiavi `p<slot>.<fmt>` (45,6 KB l'una su emery, 54,2 su gabbro). `true` = setPayload
 * riuscito, `false` = voce "solo metadati" (dev, `url`); il campo sparisce col formato. Un payload
 * sparito con `stored` true si scopre in load(): i metadati del formato vengono rimossi
 * (_dropCorrupt) e il prossimo HELLO non la ripianifica — nessun ciclo di retry. Gli album scritti
 * prima di S7 (senza il campo) vengono migrati alla rilettura: una sonda per formato, UNA sola
 * volta, poi il JSON viene riscritto (`v` resta 1). La sonda ha TRE esiti (_probeStored): se il
 * getItem lancia il campo resta null = "non deciso" e la migrazione non è fatta (si riprova al
 * prossimo _load e nel primo plan() che tocca quel formato) — un errore di lettura transitorio non
 * deve mai registrare un `false` permanente, che impedirebbe per sempre l'invio della foto.
 *
 * Campo `look` (AF, D205/D206/D209: docs/design/galleria-af-aspetto-per-foto.md): aspetto dell'ora di UNA foto,
 * `photos[k].look` = [layout, font, digit_style, text_color], ogni voce -1 ("come le altre") o il valore
 * dell'impostazione. Tre stati: ASSENTE (album scritto fino alla 1.2.0, o questo telefono non ha mai deciso: il
 * telefono non impone niente e la pagina mostra cio' che dice l'orologio), ESPLICITO con almeno una voce, ESPLICITO
 * tutto -1 ("come le altre", deciso qui: toglie dall'orologio un aspetto che c'era). `v` dell'album resta 1.
 *
 * Regole del piano (stateless come le foto sull'orologio):
 *   foto → da inviare se lo slot sull'orologio non è VALID con lo stesso CRC del formato nativo;
 *   deletes → slot in `deleted` ancora VALID sull'orologio;
 *   order → se orderDirty o se il piano contiene foto/eliminazioni (ordine locale + slot VALID
 *           "estranei": il telefono non elimina mai ciò che l'utente non ha eliminato);
 *   settings → se l'utente le ha mai impostate (settingsSet) e HELLO.CRC (CRC-16 dei primi 18 B di
 *              GalSettings) è assente o diverso dal nostro;
 *   specchio (S18/D174) → finché settingsSet è falso, un HELLO che porta il blob SETTINGS (20 B,
 *              byte 18-19 = CRC-16 LE uguale a HELLO.CRC, ricodifica identica) riallinea
 *              d.settings a quelle dell'orologio: la pagina mostra le impostazioni vere, settingsSet
 *              resta falso e il telefono non manda SETTINGS. Blob assente (orologio 1.0.0), lungo
 *              != 20 o che non torna → nessun allineamento (comportamento di prima).
 *   aspetti (AF/D208) → solo se l'HELLO porta `looks`. Foto da inviare: la sua parola in photos[i].look (va nel
 *              PHOTO_BEGIN). Foto gia' sull'orologio con lo stesso CRC e `look` esplicito: la parola del telefono
 *              nella tabella `looks` (MSG 13). Tutto il resto (foto estranee, foto senza `look`, slot nel piano delle
 *              foto o delle eliminazioni) conserva la parola dell'HELLO. La tabella e' nel piano solo se differisce
 *              dall'HELLO. Due telefoni con la stessa foto e aspetti espliciti diversi: vince l'ultimo che si collega.
 * Le foto del piano hanno load(cb) al posto di bytes: il motore decodifica una foto per volta.
 *
 * Regole di applyPayload (revisione post code-review S5b, F6/F8/F10):
 *   una modifica è registrata solo se è INTERA su disco: payload nuovo scritto PRIMA di toccare la
 *   foto vecchia (quota ⇒ la vecchia resta intatta), rimozioni di payload solo DOPO il JSON
 *   dell'album, JSON non scritto ⇒ rollback dei payload + rilettura dal disco (ok=false,
 *   changed=false); una voce rotta con slot valido è "elencata" (la foto locale non si tocca) e in
 *   `full` le eliminazioni implicite si fanno solo se ogni voce era identificabile. I byte da
 *   rimettere in caso di rollback si decidono sui metadati con cui lo slot è ENTRATO nella chiamata
 *   (snapOrig/prevOf), non su quelli già sostituiti: le rimozioni sono pendenti fino a _save(), sul
 *   disco c'è ancora il payload della foto vecchia (revisione S7).
 *   Impostazioni (S18/D174): fusione a tre vie fra quelle MOSTRATE dalla pagina (opts.shown, da
 *   pageShownSettings: D178; se manca, le correnti), quelle del payload e le correnti: cambiano solo i campi che l'utente ha
 *   toccato (payload != mostrate), gli altri restano quelli correnti (magari riallineati
 *   all'orologio mentre la pagina era aperta). Nessun campo toccato → nessun effetto, nemmeno su
 *   settingsSet. Se la pagina è stata aperta senza lo snapshot dell'orologio (d.watch ancora null, o
 *   opts.noWatch: l'HELLO è arrivato a pagina aperta) le foto AGGIUNTE da un payload delta della
 *   PAGINA (opts.highSlots, che index.js passa solo da webviewclosed) vanno negli slot liberi più
 *   alti (11, 10…) e l'ordine viene rimappato (_highSlots).
 *   Aspetti (AF/D209): `looks` si applica DOPO le foto e la rinumerazione, solo alla foto con quel photo_id; una foto
 *   tolta e rimessa riparte da "come le altre" esplicito. */
var b64 = require('./b64');
var crc = require('./crc');
var formats = require('./formats');

var V = 1;
var KEY = 'galleria.v1.album';
var WKEY = 'galleria.v1.watch';           /* ultimo HELLO: chiave separata, riscritta a ogni HELLO senza toccare l'album */
var PKEY = 'galleria.v1.p';
var MAX_SLOTS = 12;
var FMTS = formats.LIST;                   /* S21/D231: elenco unico dei formati, in ordine di id */
var MAX_PHOTO_ENTRIES = FMTS.length * MAX_SLOTS;   /* 36 voci foto per payload (una per formato) — dopo MAX_SLOTS e FMTS: var hoisting! */
var MAX_THUMB_CHARS = 6000;               /* miniatura ≤ 4 KB PNG in data-URL (design §6) */
var MAX_ERRORS = MAX_PHOTO_ENTRIES + 4;   /* 40: sopra il numero di voci, quindi un payload con tutte le voci rotte ma con lo slot buono non si interrompe */
var SLOT_NONE = 0xFF;
var FMT_RAW6 = 1, FMT_RAW1 = 2, FMT_RAW6R = 3;
var FMT_LEN = {};
FMTS.forEach(function (f) { FMT_LEN[f.id] = f.len; });
var INTERVALS = [0, 5, 15, 30, 60, 180, 360, 720, 1440];   /* S14/D139: 360 = ogni 6 h, 720 = ogni 12 h */
var SETTINGS_SCHEMA = 1;
var SETTINGS_BYTES = 20;

/* [nome, min, max, default] — stessi intervalli di settings_validate() (settings.c). */
var SETTINGS_FIELDS = [
  ['layout', 0, 2, 0],            /* S14/D136: 2 = GAL_LAYOUT_A_BOTTOM ("ora in basso") */
  ['font', 0, 5, 0],
  ['clock_mode', 0, 2, 0],
  ['leading_zero', 0, 2, 0],
  ['text_color', 0, 4, 0],
  ['outline', 0, 2, 0],
  ['interval_min', 0, 1440, 30],
  ['order', 0, 1, 0],
  ['shake_next', 0, 1, 1],
  ['info_row', 0, 15, 15],
  ['digit_style', 0, 3, 0],       /* S8: byte 12 del blob (ex primo `reserved`); l'ordine dell'array non e' quello dei byte */
  ['lang', 0, 6, 0]               /* S10/D31, S11/D39: byte 13 (ex secondo `reserved`); 0 = auto, 1 en, 2 it, 3 de, 4 fr, 5 es, 6 pt */
];

/* AF/D206: aspetto di una foto. Voci nell'ordine di `look`: [bit di partenza, valore massimo, maschera]; nella
 * parola il campo vale valore + 1 (0 = "come le altre"). Gemello di src/c/look.h: bit 11-15 riservati, a 0. */
var LOOK_FIELDS = [[0, 2, 3], [2, 5, 7], [5, 3, 7], [8, 4, 7]];   /* layout, font, digit_style, text_color */
var LOOK_RESERVED = 0xF800;

/* ---- helper puri ---- */

function isInt(v) { return typeof v === 'number' && isFinite(v) && Math.floor(v) === v; }
function isArray(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
function isSlot(v) { return isInt(v) && v >= 0 && v < MAX_SLOTS; }
function isFmt(v) { return formats.get(v) !== null; }
function u32(v) { return isInt(v) ? (v >>> 0) : 0; }   /* -123 (int32 dal JS) → uint32 */

/* Formati di cui togliere il payload quando la foto `p` (o null) lascia il suo slot: raw6 e raw1 sempre, alla cieca,
 * come fino alla 1.3.0; gli altri solo se i metadati li elencano, `stored` o no (S21/D231). In ordine di id. */
function goneFmts(p) {
  var out = [], i, f;
  for (i = 0; i < FMTS.length; i++) {
    f = FMTS[i].id;
    if (f === FMT_RAW6 || f === FMT_RAW1 || (p && p.fmts[f])) { out.push(f); }
  }
  return out;
}

function sameArray(a, b) {
  var i;
  if (!a || !b || a.length !== b.length) { return false; }
  for (i = 0; i < a.length; i++) { if (a[i] !== b[i]) { return false; } }
  return true;
}

function uniqueSlots(list) {
  var out = [], seen = {}, i, v;
  if (!list || typeof list.length !== 'number') { return out; }
  for (i = 0; i < list.length; i++) {
    v = list[i];
    if (isSlot(v) && !seen[v]) { seen[v] = true; out.push(v); }
  }
  return out;
}

/* `look` valido (4 interi, ognuno -1..massimo) → copia nuova; altrimenti null. */
function cleanLook(l) {
  var out = [], i;
  if (!isArray(l) || l.length !== LOOK_FIELDS.length) { return null; }
  for (i = 0; i < LOOK_FIELDS.length; i++) {
    if (!isInt(l[i]) || l[i] < -1 || l[i] > LOOK_FIELDS[i][1]) { return null; }
    out.push(l[i]);
  }
  return out;
}

/* [layout, font, digit_style, text_color] → parola di 16 bit; assente (undefined/null) → 0. */
function packLook(l) {
  var w = 0, i;
  if (!l) { return 0; }
  for (i = 0; i < LOOK_FIELDS.length; i++) { w |= (l[i] + 1) << LOOK_FIELDS[i][0]; }
  return w;
}

/* Parola → [layout, font, digit_style, text_color]; null se non e' valida (bit riservati, campo fuori intervallo). */
function unpackLook(w) {
  var out = [], i, v;
  if (!isInt(w) || w < 0 || w > 0xFFFF || (w & LOOK_RESERVED)) { return null; }
  for (i = 0; i < LOOK_FIELDS.length; i++) {
    v = ((w >> LOOK_FIELDS[i][0]) & LOOK_FIELDS[i][2]) - 1;
    if (v > LOOK_FIELDS[i][1]) { return null; }
    out.push(v);
  }
  return out;
}

/* Le 12 parole di HELLO.LOOKS (o dello snapshot) → copia nuova; qualunque altra forma → null. */
function cleanWords(a) {
  var out = [], k;
  if (!isArray(a) || a.length !== MAX_SLOTS) { return null; }
  for (k = 0; k < MAX_SLOTS; k++) {
    if (!isInt(a[k]) || a[k] < 0 || a[k] > 0xFFFF) { return null; }
    out.push(a[k]);
  }
  return out;
}

function defaultSettings() {
  var s = {}, i;
  for (i = 0; i < SETTINGS_FIELDS.length; i++) { s[SETTINGS_FIELDS[i][0]] = SETTINGS_FIELDS[i][3]; }
  return s;
}

/* Impostazioni validate campo per campo: valore mancante o fuori intervallo → default del campo
 * (mai un blob che l'orologio rifiuterebbe con BAD_FORMAT). `base` = valori correnti per un
 * aggiornamento parziale. */
function normalizeSettings(obj, base) {
  var s = {}, i, f, v;
  for (i = 0; i < SETTINGS_FIELDS.length; i++) {
    f = SETTINGS_FIELDS[i];
    v = (obj && obj[f[0]] !== undefined) ? obj[f[0]] : (base ? base[f[0]] : undefined);
    if (typeof v === 'string' && v !== '' && isFinite(+v)) { v = +v; }
    if (!isInt(v) || v < f[1] || v > f[2]) { v = f[3]; }
    if (f[0] === 'interval_min' && INTERVALS.indexOf(v) < 0) { v = f[3]; }
    s[f[0]] = v;
  }
  return s;
}

function sameSettings(a, b) {
  var i, k;
  for (i = 0; i < SETTINGS_FIELDS.length; i++) {
    k = SETTINGS_FIELDS[i][0];
    if (a[k] !== b[k]) { return false; }
  }
  return true;
}

/* GalSettings (settings.h, 20 B packed): schema, layout, font, clock_mode, leading_zero,
 * text_color, outline, interval_min u16 LE, order, shake_next, info_row, digit_style, lang,
 * reserved[4], crc16 LE. Il byte 12 (`digit_style`, S8/D21) era il primo dei sei `reserved` e il
 * byte 13 (`lang`, S10/D31) il secondo: i blob vecchi valgono 0 ("pieno" e "lingua automatica"),
 * nessuna migrazione. */
function settingsBytes(s) {
  var b = [SETTINGS_SCHEMA, s.layout, s.font, s.clock_mode, s.leading_zero, s.text_color, s.outline,
           s.interval_min & 0xFF, (s.interval_min >> 8) & 0xFF, s.order, s.shake_next, s.info_row,
           s.digit_style, s.lang, 0, 0, 0, 0];   /* byte 12 = digit_style, 13 = lang, poi reserved[4] */
  var c = crc.crc16(b);
  b.push(c & 0xFF, (c >> 8) & 0xFF);
  return b;
}

function settingsCrc(s) {
  return crc.crc16(settingsBytes(s).slice(0, SETTINGS_BYTES - 2));
}

/* Inversa di settingsBytes (S18/D174): blob GalSettings (almeno 14 B) -> oggetto con i 12 campi,
 * NON validato (lo fa normalizeSettings); schema, reserved e CRC non entrano. null se non è un array. */
function decodeSettings(b) {
  if (!b || typeof b.length !== 'number' || b.length < 14) { return null; }
  return { layout: b[1], font: b[2], clock_mode: b[3], leading_zero: b[4], text_color: b[5], outline: b[6],
           interval_min: (b[7] & 0xFF) | ((b[8] & 0xFF) << 8), order: b[9], shake_next: b[10], info_row: b[11],
           digit_style: b[12], lang: b[13] };
}

/* Impostazioni dell'orologio dal blob dell'HELLO (S18/D174), oppure una stringa col motivo del
 * rifiuto (solo ASCII: finisce nel log). Il blob vale solo se è di 20 byte 0..255, i byte 18-19 LE
 * sono HELLO.CRC, il CRC-16 dei 18 byte ricalcolato torna e la ricodifica dei valori normalizzati
 * dà gli STESSI 20 byte (valori fuori intervallo, reserved non nulli, schema diverso -> rifiuto; il
 * solo CRC non basterebbe: a 16 bit due blob diversi possono averlo uguale). */
function watchSettings(b, helloCrc) {
  var i, c, obj;
  if (!isArray(b) || b.length !== SETTINGS_BYTES) { return 'lunghezza ' + (b ? b.length : '?'); }
  for (i = 0; i < SETTINGS_BYTES; i++) { if (!isInt(b[i]) || b[i] < 0 || b[i] > 255) { return 'byte ' + i; } }
  if (!isInt(helloCrc)) { return 'HELLO senza CRC'; }
  c = helloCrc & 0xFFFF;
  if ((b[18] | (b[19] << 8)) !== c) { return 'crc del blob 0x' + (b[18] | (b[19] << 8)).toString(16) + ', HELLO 0x' + c.toString(16); }
  if (crc.crc16(b.slice(0, SETTINGS_BYTES - 2)) !== c) { return 'crc ricalcolato diverso'; }
  obj = normalizeSettings(decodeSettings(b), null);
  if (!sameArray(settingsBytes(obj), b)) { return 'valori non ricodificabili'; }
  return obj;
}

/* Impostazioni come la pagina le MOSTRA (S18/D178): copia normalizzata con le stesse regole, nello
 * stesso ordine, di applyRules/applyUnavailable in config/page.js. La pagina le applica all'apertura
 * e al Salva rimanda TUTTI i campi: la fusione a tre vie di applyPayload deve partire da questi
 * valori, o un Salva senza tocchi conterebbe come modifica (Pebble 2 Duo con lo stile 2/3 o il
 * colore 3/4 nelle impostazioni dell'orologio). `fmt` = formato che la pagina codifica (2 = bianco e
 * nero). Pura: l'argomento non cambia. Chi tocca quelle regole nella pagina le tocca anche qui. */
function pageShownSettings(settings, fmt) {
  var s = normalizeSettings(settings, null);
  if (s.layout === 1 && s.font === 3) { s.font = 0; }              /* LECO non esiste con l'ora grande */
  if (s.font === 3) { s.digit_style = 0; }                         /* LECO: nessuno sprite, nessuno stile */
  if (fmt === FMT_RAW1) {                                          /* voci assenti sul Duo (D86) */
    if (s.digit_style === 2) { s.digit_style = 1; } else if (s.digit_style === 3) { s.digit_style = 0; }
    if (s.text_color === 3) { s.text_color = 1; } else if (s.text_color === 4) { s.text_color = 2; }
  }
  return s;
}

function newPhotoId() {
  var t = (new Date().getTime()) & 0x7FFFFFFF;
  var r = Math.floor(Math.random() * 0x7FFFFFFF);
  return ((t ^ r) >>> 0) || 1;
}

function emptyData() {
  var photos = [], k;
  for (k = 0; k < MAX_SLOTS; k++) { photos.push(null); }
  return { v: V, photos: photos, order: [], orderGen: 0, settings: defaultSettings(), settingsSet: false, deleted: [], orderDirty: false, watch: null };
}

/* Rilegge un record foto dal JSON, scartando ciò che non torna. `stored` assente o non booleano
 * (album scritto prima di S7) → null = "da sondare": lo risolve _migrateStored(). */
function sanitizePhoto(p) {
  var out, i, f, fm, look, n = 0;
  if (!p || typeof p !== 'object' || !isInt(p.id) || p.id === 0) { return null; }
  out = { id: u32(p.id), name: (typeof p.name === 'string') ? p.name.slice(0, 64) : '', fmts: {} };
  if (typeof p.thumb === 'string' && p.thumb.length <= MAX_THUMB_CHARS) { out.thumb = p.thumb; }
  look = cleanLook(p.look);                /* AF: assente o fuori formato → assente ("non deciso qui") */
  if (look) { out.look = look; }
  for (i = 0; i < FMTS.length; i++) {
    f = FMTS[i].id;
    fm = p.fmts ? p.fmts[f] : null;
    if (fm && fm.len === FMT_LEN[f] && isInt(fm.crc)) {
      out.fmts[f] = { len: fm.len, crc: u32(fm.crc),
                      stored: (fm.stored === true) ? true : ((fm.stored === false) ? false : null) };
      n++;
    }
  }
  return n ? out : null;
}

/* ---- Album ---- */

function Album(storage, log) {
  this.s = storage;
  this.log = log || function () {};
  this.loader = null;                      /* dev: function (slot, fmt, cb(err, b64str)) */
  this.data = null;
  this._load();
}

Album.prototype._load = function () {
  var raw = null, d = null, k, self = this;
  try { raw = this.s.getItem(KEY); } catch (e) { raw = null; }
  if (raw !== null && raw !== undefined) {
    try { d = JSON.parse(raw); } catch (e) { d = null; }
  }
  if (!d || typeof d !== 'object' || d.v !== V || !d.photos || typeof d.photos.length !== 'number') {
    if (raw !== null && raw !== undefined) { this.log('[album] album in localStorage non valido: azzerato'); }
    this.data = emptyData();
    this.data.watch = this._loadWatch();   /* lo snapshot dell'HELLO ha la sua chiave: vale anche con album vuoto */
    return;
  }
  this.data = emptyData();
  for (k = 0; k < MAX_SLOTS; k++) { this.data.photos[k] = sanitizePhoto(d.photos[k]); }
  /* ordine GREZZO: lo ripulisce _fixOrder, che marca orderDirty se deve correggerlo (test S5b, bug B) */
  this.data.order = (d.order && typeof d.order.length === 'number') ? Array.prototype.slice.call(d.order) : [];
  this.data.settings = normalizeSettings(d.settings, null);
  this.data.settingsSet = !!d.settingsSet;
  this.data.deleted = uniqueSlots(d.deleted).filter(function (k) { return !self.data.photos[k]; });   /* bug C */
  this.data.orderDirty = !!d.orderDirty;
  this.data.orderGen = isInt(d.orderGen) ? d.orderGen : 0;
  this.data.watch = this._loadWatch();
  this._fixOrder();
  if (this._migrateStored()) { this._save(); }
};

/* Migrazione una tantum (S7, F12): i formati senza il campo `stored` (album di S5b/S6) vengono
 * sondati UNA volta per formato e il JSON viene riscritto; da lì in poi nessuna lettura dei payload
 * fuori da load(). Ritorna il numero di formati DECISI (0 = niente da migrare, niente da riscrivere).
 * Una sonda che non risponde (getItem che lancia) lascia il campo a null: la migrazione non è fatta
 * e si riprova al prossimo _load (o nel primo plan che tocca quel formato) — mai un `false`
 * permanente per un errore di lettura transitorio (revisione S7). */
Album.prototype._migrateStored = function () {
  var d = this.data, k, p, i, f, v, n = 0, pend = 0;
  for (k = 0; k < MAX_SLOTS; k++) {
    p = d.photos[k];
    if (!p) { continue; }
    for (i = 0; i < FMTS.length; i++) {
      f = FMTS[i].id;
      if (p.fmts[f] && p.fmts[f].stored === null) {
        v = this._probeStored(k, f);
        if (v === null) { pend++; continue; }       /* non deciso: ci si riprova, il campo resta null */
        p.fmts[f].stored = v;
        n++;
      }
    }
  }
  if (n) { this.log('[album] migrazione: campo stored sondato per ' + n + ' formati'); }
  if (pend) { this.log('[album] migrazione: ' + pend + ' formati non sondabili, riprovo piu\' avanti'); }
  return n;
};

/* Sonda a TRE esiti dell'esistenza di un payload: true = c'è, false = non c'è, null = non si sa
 * (getItem ha lanciato). Serve solo alla migrazione e al primo plan che trova un campo non deciso:
 * a regime `stored` viene dai metadati e nessun payload si rilegge (F12). */
Album.prototype._probeStored = function (slot, fmt) {
  var v;
  try {
    v = this.s.getItem(pkey(slot, fmt));
  } catch (e) {
    this.log('[album] sonda del payload slot ' + slot + ' fmt ' + fmt + ' fallita: ' + e);
    return null;
  }
  return (typeof v === 'string' && v.length > 0);
};

Album.prototype._loadWatch = function () {
  var raw = null, w = null;
  try { raw = this.s.getItem(WKEY); } catch (e) { raw = null; }
  if (typeof raw !== 'string') { return null; }
  try { w = JSON.parse(raw); } catch (e) { w = null; }
  if (!w || typeof w !== 'object' || !w.slots || typeof w.slots.length !== 'number') { return null; }
  /* Snapshot scritto prima di v1.9 (senza `openMs`): resta valido, il campo vale null. */
  w.openMs = isInt(w.openMs) ? (w.openMs & 0xFFFF) : null;
  w.looks = cleanWords(w.looks);           /* AF: snapshot di prima, o di un orologio <= 1.2.0 → null */
  return w;
};

/* L'album (senza `watch`, che ha la sua chiave): una scrittura per applyPayload/onDone. */
Album.prototype._save = function () {
  var d = this.data, w = d.watch;
  try {
    d.watch = undefined;
    this.s.setItem(KEY, JSON.stringify(d));
    d.watch = w;
    return true;
  } catch (e) {
    d.watch = w;
    this.log('[album] salvataggio dell\'album fallito: ' + e);
    return false;
  }
};

Album.prototype._saveWatch = function () {
  try { this.s.setItem(WKEY, JSON.stringify(this.data.watch)); } catch (e) { this.log('[album] snapshot HELLO non salvato: ' + e); }
};

/* Ogni slot con foto sta nell'ordine (una volta sola) e nessuno slot vuoto ci sta: se serve
 * correggere, orderDirty. */
Album.prototype._fixOrder = function () {
  var d = this.data, out = [], k;
  uniqueSlots(d.order).forEach(function (k) { if (d.photos[k]) { out.push(k); } });
  for (k = 0; k < MAX_SLOTS; k++) {
    if (d.photos[k] && out.indexOf(k) < 0) { out.push(k); }
  }
  if (!sameArray(out, d.order)) {
    d.order = out;
    d.orderDirty = true;
    d.orderGen++;
  }
};

function pkey(slot, fmt) { return PKEY + slot + '.' + fmt; }

Album.prototype.getPayload = function (slot, fmt) {
  var v = null;
  try { v = this.s.getItem(pkey(slot, fmt)); } catch (e) { v = null; }
  return (typeof v === 'string' && v.length > 0) ? v : null;
};

Album.prototype.hasPayload = function (slot, fmt) {
  return this.getPayload(slot, fmt) !== null;
};

Album.prototype.setPayload = function (slot, fmt, str) {
  try {
    this.s.setItem(pkey(slot, fmt), str);
    return true;
  } catch (e) {
    this.log('[album] scrittura del payload slot ' + slot + ' fmt ' + fmt + ' fallita: ' + e);
    return false;
  }
};

Album.prototype.removePayload = function (slot, fmt) {
  try { this.s.removeItem(pkey(slot, fmt)); } catch (e) { /* già assente */ }
};

/* Solo per reset(): dentro applyPayload le rimozioni di payload sono rimandate a dopo _save(). */
Album.prototype._clearSlot = function (slot) {
  var self = this, p = this.data.photos[slot];
  this.data.photos[slot] = null;
  goneFmts(p).forEach(function (f) { self.removePayload(slot, f); });
};

/* Decodifica e verifica un payload base64url: ritorna i byte oppure una stringa di errore. */
function decodeChecked(str, fmt, expectedCrc) {
  var bytes, c;
  try { bytes = b64.decode(str); } catch (e) { return 'base64: ' + e.message; }
  if (bytes.length !== FMT_LEN[fmt]) { return 'lunghezza ' + bytes.length + ' invece di ' + FMT_LEN[fmt]; }
  c = crc.crc32(bytes);
  if (c !== expectedCrc) { return 'crc 0x' + c.toString(16) + ' invece di 0x' + expectedCrc.toString(16); }
  return bytes;
}

/* payload = {v:1, settings?, order?, deleted?, photos?: [{slot, photo_id, fmt, len, crc, data?, url?, name?, thumb?}],
 *            looks?: [{slot, photo_id, look: [layout, font, digit_style, text_color]}]}   (AF/D209, passo 3b)
 * opts.full: stato completo (slot non elencati → eliminati); opts.allowUrl: voci senza `data`
 * ammesse come "solo metadati" (dev server, payload scaricato a richiesta dal loader);
 * opts.shown (S18): impostazioni mostrate dalla pagina (pageShownSettings), per la fusione a tre vie
 *   del passo 5;
 * opts.highSlots (S18): payload della pagina → con d.watch null le foto aggiunte vanno negli slot alti;
 * opts.noWatch (S18): la pagina era partita senza snapshot → slot alti anche se d.watch ora c'è.
 *
 * Una voce con slot valido conta come "elencata" anche se il resto è rotto (fmt/len/crc/data): la
 * foto locale di quello slot non si tocca e non finisce nemmeno fra le eliminazioni esplicite. Se
 * qualche voce NON è identificabile (photos non array, troppe voci, voce non oggetto, slot non
 * valido, payload interrotto per troppi errori) in modalità `full` le eliminazioni implicite vengono
 * saltate (errore "eliminazioni implicite saltate"): il telefono non elimina mai per un errore di
 * trasferimento. `{v:1}` full senza `photos` resta "album svuotato".
 *
 * Ordine delle scritture: il payload nuovo si scrive PRIMA di toccare la foto vecchia (stessa chiave,
 * si sovrascrive: quota ⇒ "foto non registrata" e la vecchia resta intatta, metadati e payload); le
 * RIMOZIONI di payload (altri formati della foto sostituita, voce dev senza data, slot eliminati) si
 * eseguono SOLO dopo un _save() riuscito. Se _save() fallisce, ogni payload scritto in questa chiamata
 * viene riportato al valore precedente (o rimosso), l'album viene riletto dal disco e l'esito è
 * ok=false, changed=false, added/updated/deleted vuoti: RAM = disco, mai payload orfani né metadati
 * che puntano a byte diversi (revisione post code-review, F6/F8/F10).
 * Ritorna {ok, changed, added[], updated[], deleted[], errors[]}. */
Album.prototype.applyPayload = function (payload, opts) {
  var d = this.data;
  var self = this;
  var res = { ok: true, changed: false, added: [], updated: [], deleted: [], errors: [] };
  var ids = {}, listed = {}, i, e, slot, fmt, id, crcv, cur, bytes, payload64, prev, k, key, order, st, w;
  var shown, incoming, touched, look;
  var fullUnsafe = false;   /* voci non identificabili: in `full` niente eliminazioni implicite */
  var written = [];         /* [slot, fmt, valore precedente | null] per ogni setPayload riuscito (rollback) */
  var pending = {};         /* 'slot.fmt' → [slot, fmt]: rimozioni di payload rimandate a dopo _save() */
  var orig = {};            /* slot → {fmt: stored} dei metadati ORIGINALI, prima di ogni mutazione */
  var prevs = {};           /* 'slot.fmt' → byte del payload ORIGINALE (o null): letti una volta sola */
  var gone = {};            /* AF: slot tolti da questo payload, o in un Salva di prima e non ancora dall'orologio */
  opts = opts || {};
  if (!payload || typeof payload !== 'object' || payload.v !== V) {
    res.ok = false;
    res.errors.push('payload non valido (v ' + (payload ? payload.v : '?') + ')');
    return res;
  }
  if (opts.highSlots && (d.watch === null || opts.noWatch) && !opts.full) { payload = this._highSlots(payload); }   /* S18/D174: slot 0 */
  (isArray(payload.deleted) ? uniqueSlots(payload.deleted) : []).concat(d.deleted).forEach(function (k) { gone[k] = true; });
  /* AF/D209: foto messa in uno slot appena tolto = foto appena aggiunta, che nella pagina nasce "come le altre". Va
   * detto ESPLICITO: se e' la stessa immagine (stesso id e CRC: ramo idempotente, o eliminazione mai arrivata
   * all'orologio) la foto non riparte, e con `look` assente tornerebbe l'aspetto di prima. */
  function resetLook(s, p) {
    if (gone[s] && (!p.look || packLook(p.look))) { p.look = [-1, -1, -1, -1]; res.changed = true; }
  }
  function pendRemove(s, f) { pending[s + '.' + f] = [s, f]; }
  /* un payload scritto ora annulla una rimozione decisa prima per la stessa chiave (voce dev senza
   * data seguita da una con data; secondo formato della stessa foto nuova) */
  function wrote(s, f, p) { delete pending[s + '.' + f]; written.push([s, f, p]); }
  /* Metadati con cui lo slot è entrato in QUESTA chiamata, copiati la prima volta che lo si tocca:
   * dopo una sostituzione `d.photos[s]` è già il record NUOVO (fmts vuoto per gli altri formati) e non
   * direbbe più che sul disco c'è ancora il payload della foto vecchia — la rimozione è solo
   * PENDENTE, si esegue dopo _save() (revisione S7). */
  function snapOrig(s) {
    var p, m = null;
    if (Object.prototype.hasOwnProperty.call(orig, s)) { return orig[s]; }
    p = d.photos[s];
    if (p) {
      m = {};
      FMTS.forEach(function (x) { if (p.fmts[x.id]) { m[x.id] = p.fmts[x.id].stored; } });
    }
    orig[s] = m;
    return m;
  }
  /* Byte da rimettere su questa chiave se _save() fallisce: quelli con cui la chiamata è iniziata.
   * Si leggono SOLO se i metadati originali non dicono "assente" (F12: mai un getItem da 45-54 KB
   * alla cieca; `stored` null = non deciso ⇒ si legge, il rollback deve essere esatto) e una volta
   * sola per chiave, sempre PRIMA della prima setPayload su quella chiave. */
  function prevOf(s, f) {
    var kk = s + '.' + f, m;
    if (!Object.prototype.hasOwnProperty.call(prevs, kk)) {
      m = snapOrig(s);
      prevs[kk] = (m && m[f] !== undefined && m[f] !== false) ? self.getPayload(s, f) : null;
    }
    return prevs[kk];
  }

  /* 1. foto: una voce per formato (al più MAX_PHOTO_ENTRIES voci; gli errori si fermano a MAX_ERRORS) */
  if (payload.photos !== undefined && !isArray(payload.photos)) { res.errors.push('photos non e\' un array'); fullUnsafe = true; }
  if (isArray(payload.photos)) {
    if (payload.photos.length > MAX_PHOTO_ENTRIES) { res.errors.push('photos: ' + payload.photos.length + ' voci, al piu\' ' + MAX_PHOTO_ENTRIES); fullUnsafe = true; }
    for (i = 0; i < payload.photos.length && i < MAX_PHOTO_ENTRIES; i++) {
      if (res.errors.length >= MAX_ERRORS) { res.errors.push('troppi errori: payload interrotto'); fullUnsafe = true; break; }
      e = payload.photos[i];
      if (!e || typeof e !== 'object') { res.errors.push('foto ' + i + ': voce non valida'); fullUnsafe = true; continue; }
      slot = e.slot; fmt = e.fmt;
      if (!isSlot(slot)) { res.errors.push('foto ' + i + ': slot ' + slot + ' non valido'); fullUnsafe = true; continue; }
      listed[slot] = true;      /* elencato appena lo slot è noto: una voce rotta non cancella la foto locale */
      if (!isFmt(fmt)) { res.errors.push('foto ' + i + ': fmt ' + fmt + ' non valido'); continue; }
      if (e.len !== FMT_LEN[fmt]) { res.errors.push('slot ' + slot + ': len ' + e.len + ' non valida per fmt ' + fmt); continue; }
      if (!isInt(e.crc)) { res.errors.push('slot ' + slot + ': crc mancante'); continue; }
      crcv = u32(e.crc);
      id = u32(e.photo_id);
      if (!id) {
        if (!ids[slot]) { ids[slot] = newPhotoId(); }
        id = ids[slot];
      }
      payload64 = null;                                       /* i byte base64url da scrivere (null = voce dev "solo metadati") */
      if (typeof e.data === 'string' && e.data.length) {
        /* lunghezza base64url attesa (senza padding) prima di decodificare: niente lavoro su stringhe enormi */
        if (e.data.length < Math.ceil(FMT_LEN[fmt] * 4 / 3) || e.data.length > Math.ceil(FMT_LEN[fmt] * 4 / 3) + 8) {
          res.errors.push('slot ' + slot + ' fmt ' + fmt + ': data di ' + e.data.length + ' caratteri');
          continue;
        }
        bytes = decodeChecked(e.data, fmt, crcv);
        if (typeof bytes === 'string') { res.errors.push('slot ' + slot + ' fmt ' + fmt + ': ' + bytes); continue; }
        payload64 = e.data;
      } else if (!(opts.allowUrl && typeof e.url === 'string')) {
        res.errors.push('slot ' + slot + ' fmt ' + fmt + ': senza data');
        continue;
      }
      snapOrig(slot);                                         /* prima di ogni mutazione dello slot */
      cur = d.photos[slot];
      if (cur && cur.id === id && cur.fmts[fmt] && cur.fmts[fmt].crc === crcv) {
        if (payload64 && !cur.fmts[fmt].stored) {              /* stessi metadati, payload mancante: lo aggiungo */
          prev = prevOf(slot, fmt);
          if (this.setPayload(slot, fmt, payload64)) { cur.fmts[fmt].stored = true; wrote(slot, fmt, prev); res.updated.push(slot); res.changed = true; }
          else { res.errors.push('slot ' + slot + ': quota'); }
        }
        if (typeof e.name === 'string' && e.name !== cur.name) { cur.name = e.name.slice(0, 64); res.changed = true; }
        if (typeof e.thumb === 'string' && e.thumb.length <= MAX_THUMB_CHARS && e.thumb !== cur.thumb) { cur.thumb = e.thumb; res.changed = true; }
        resetLook(slot, cur);
        continue;                                               /* idempotente */
      }
      /* PRIMA il payload nuovo (la stessa chiave si sovrascrive), POI la foto vecchia: se setItem
       * lancia (quota) l'album resta com'era — mai distruggere prima di aver scritto */
      if (payload64) {
        /* per il rollback: i byte con cui la chiamata ha trovato la chiave (o null). Si decide sui
         * metadati ORIGINALI dello slot, non su `cur`: due voci (una per formato) della stessa foto
         * nuova lasciano `cur` con fmts vuoto, ma il payload dell'altro formato della VECCHIA è
         * ancora sul disco (rimozione pendente) — revisione S7. */
        prev = prevOf(slot, fmt);
        if (!this.setPayload(slot, fmt, payload64)) {
          res.errors.push('slot ' + slot + ' fmt ' + fmt + ': quota, foto non registrata');
          continue;
        }
        wrote(slot, fmt, prev);
      } else {
        pendRemove(slot, fmt);                                  /* dev, solo metadati: il payload vecchio di questo formato non vale più */
      }
      if (!cur || cur.id !== id) {
        /* foto nuova (o sostituita) nello slot: via i metadati e, dopo il salvataggio, i payload degli
         * ALTRI formati della vecchia (quello di questo formato è già stato sovrascritto): goneFmts */
        goneFmts(cur).forEach(function (f) { if (f !== fmt) { pendRemove(slot, f); } });
        cur = { id: id, name: (typeof e.name === 'string') ? e.name.slice(0, 64) : '', fmts: {} };
        if (typeof e.thumb === 'string' && e.thumb.length <= MAX_THUMB_CHARS) { cur.thumb = e.thumb; }
        d.photos[slot] = cur;
        if (res.added.indexOf(slot) < 0) { res.added.push(slot); }
      } else {
        /* stesso id, CRC diverso (o formato in più) */
        if (res.updated.indexOf(slot) < 0 && res.added.indexOf(slot) < 0) { res.updated.push(slot); }
      }
      cur.fmts[fmt] = { len: FMT_LEN[fmt], crc: crcv, stored: payload64 ? true : false };
      resetLook(slot, cur);
      res.changed = true;
    }
  }

  /* 2. eliminazioni esplicite (ma uno slot elencato da questo stesso payload resta: test S5b, bug A);
   * 3. stato completo: slot locali non elencati — solo se ogni voce era identificabile */
  var toDelete = (isArray(payload.deleted) ? uniqueSlots(payload.deleted) : []).filter(function (k) { return !listed[k]; });
  if (opts.full && fullUnsafe) { res.errors.push('stato completo con voci non identificabili: eliminazioni implicite saltate'); }
  if (opts.full && !fullUnsafe) {
    for (k = 0; k < MAX_SLOTS; k++) {
      if (d.photos[k] && !listed[k] && toDelete.indexOf(k) < 0) { toDelete.push(k); }
    }
  }
  toDelete.forEach(function (k) {
    if (d.photos[k]) {
      goneFmts(d.photos[k]).forEach(function (f) { pendRemove(k, f); });
      d.photos[k] = null;                                       /* subito in RAM; i payload dopo _save() */
      res.deleted.push(k); res.changed = true;
    }
    if (d.deleted.indexOf(k) < 0) { d.deleted.push(k); res.changed = true; }
  });
  /* uno slot riempito da questo payload non può restare fra le eliminazioni pendenti */
  d.deleted = d.deleted.filter(function (k) { return !d.photos[k]; });

  /* 3b. aspetti per foto (AF/D209), a foto registrate e slot tolti: ogni voce vale solo per la foto con quel
   * photo_id (una foto non registrata o sostituita non prende l'aspetto di un'altra). Voce rotta = errore della
   * voce, il resto del payload vale. */
  if (payload.looks !== undefined && !isArray(payload.looks)) { res.errors.push('looks non e\' un array'); }
  if (isArray(payload.looks)) {
    if (payload.looks.length > MAX_SLOTS) { res.errors.push('looks: ' + payload.looks.length + ' voci, al piu\' ' + MAX_SLOTS); }
    for (i = 0; i < payload.looks.length && i < MAX_SLOTS; i++) {
      e = payload.looks[i];
      if (!e || typeof e !== 'object' || !isSlot(e.slot)) { res.errors.push('looks ' + i + ': voce non valida'); continue; }
      cur = d.photos[e.slot];
      look = cleanLook(e.look);
      if (!look) { res.errors.push('looks slot ' + e.slot + ': aspetto non valido'); continue; }
      if (!cur || cur.id !== u32(e.photo_id)) { res.errors.push('looks slot ' + e.slot + ': foto diversa o assente'); continue; }
      if (!cur.look || !sameArray(cur.look, look)) { cur.look = look; res.changed = true; }
    }
  }

  /* 4. ordine */
  if (isArray(payload.order)) {
    order = [];
    uniqueSlots(payload.order).forEach(function (k) { if (d.photos[k]) { order.push(k); } });
    for (k = 0; k < MAX_SLOTS; k++) { if (d.photos[k] && order.indexOf(k) < 0) { order.push(k); } }
    if (!sameArray(order, d.order)) { d.order = order; d.orderDirty = true; d.orderGen++; res.changed = true; }
  } else {
    /* senza ordine esplicito: via gli slot vuoti, in coda gli slot nuovi (fatto da _fixOrder) */
  }
  this._fixOrder();
  if (res.added.length || res.deleted.length) { d.orderDirty = true; }

  /* 5. impostazioni, fusione a tre vie (S18/D174): `shown` = quelle che la pagina ha mostrato
   * (opts.shown; se manca, PKJS riavviato o dev server, le correnti). Un campo conta come TOCCATO
   * solo se il payload lo porta diverso da `shown` (un campo assente dal payload vale `shown`); i
   * campi toccati si applicano sopra le correnti (che un HELLO può aver riallineato all'orologio
   * mentre la pagina era aperta), gli altri restano. Almeno un campo toccato → da qui in poi il
   * telefono è l'autorità (settingsSet) e le manda quando il CRC dell'orologio differisce. Nessun
   * campo toccato (Salva senza cambiare nulla) → nessun effetto: un telefono che non le ha mai
   * impostate resta uno specchio dell'orologio e non gli rimanda né i default né altro. Residuo
   * accettato: pagina salvata con un campo toccato PRIMA di qualunque HELLO → gli altri campi sono
   * i default del telefono (come prima di S18). */
  if (payload.settings && typeof payload.settings === 'object') {
    shown = normalizeSettings((opts.shown && typeof opts.shown === 'object') ? opts.shown : d.settings, null);
    incoming = normalizeSettings(payload.settings, shown);
    st = normalizeSettings(d.settings, null);
    touched = 0;
    for (i = 0; i < SETTINGS_FIELDS.length; i++) {
      key = SETTINGS_FIELDS[i][0];
      if (incoming[key] !== shown[key]) { st[key] = incoming[key]; touched++; }
    }
    if (touched) {
      st = normalizeSettings(st, null);
      if (!sameSettings(st, d.settings)) { d.settings = st; res.changed = true; }
      if (!d.settingsSet) { d.settingsSet = true; res.changed = true; }
    }
  }

  /* 6. salvataggio: a JSON scritto si eseguono le rimozioni rimandate; se il JSON non si scrive
   * la modifica viene annullata per intero (payload riportati al valore precedente o rimossi, in
   * ordine inverso; album riletto dal disco) e l'esito lo dice: RAM = disco. */
  if (this._save()) {
    for (key in pending) {
      if (Object.prototype.hasOwnProperty.call(pending, key)) { this.removePayload(pending[key][0], pending[key][1]); }
    }
  } else {
    for (i = written.length - 1; i >= 0; i--) {
      w = written[i];
      if (w[2] !== null && this.setPayload(w[0], w[1], w[2])) { continue; }
      this.removePayload(w[0], w[1]);
    }
    this._load();
    res.ok = false; res.changed = false;
    res.added = []; res.updated = []; res.deleted = [];
    res.errors.push('album non salvato: modifiche annullate');
    this.log('[album] album non salvato: ' + written.length + ' payload annullati, album riletto dal disco');
  }
  if (res.errors.length) { this.log('[album] applyPayload: ' + res.errors.join('; ')); }
  return res;
};

/* S18/D174 (slot 0): payload delta di una pagina aperta senza che questo telefono avesse mai visto un
 * HELLO (che può essere arrivato dopo, a pagina aperta: opts.noWatch). La pagina, senza snapshot, sceglie per le foto nuove gli slot liberi dal più
 * basso, ma l'orologio può già avere foto lì (dell'altro telefono, o di prima della reinstallazione):
 * il piano le sovrascriverebbe. Qui le foto AGGIUNTE (slot senza foto locale, o con
 * una foto che questo stesso payload elimina: la pagina riusa quello slot) passano negli slot liberi più ALTI (11, 10, …: l'orologio si riempie dal
 * basso) e `order` e `looks` (AF: ogni voce segue la sua foto) vengono rimappati allo stesso modo, prima che si scriva qualunque payload.
 * Una foto di id diverso su uno slot NON eliminato è una sostituzione e resta dov'è (spostarla
 * lascerebbe nell'album anche la vecchia).
 * Candidati: slot senza foto locale, non fra le eliminazioni (pendenti o del payload) e non usati
 * da una voce che resta dov'è, né VALID sull'orologio se lo snapshot ora c'è. Se i candidati non bastano, o una voce aggiunta è "solo metadati"
 * (dev: il loader scarica per slot), il payload resta com'è. Ritorna una COPIA (l'oggetto del
 * chiamante non cambia) o il payload stesso. Nessun payload si sposta dopo (F12 resta). */
Album.prototype._highSlots = function (payload) {
  var d = this.data, ph = payload.photos, added = [], keep = {}, cand = [], map = {}, desc = [];
  var ws = d.watch ? d.watch.slots : [], when = d.watch ? 'pagina aperta prima dell\'HELLO' : 'nessun HELLO ancora';
  var i, e, id, k, out, del = isArray(payload.deleted) ? uniqueSlots(payload.deleted) : [];
  function copyWithSlot(src, slot) {
    var c = {}, f;
    for (f in src) { if (Object.prototype.hasOwnProperty.call(src, f)) { c[f] = src[f]; } }
    c.slot = slot;
    return c;
  }
  if (!isArray(ph) || !ph.length || ph.length > MAX_PHOTO_ENTRIES) { return payload; }
  for (i = 0; i < ph.length; i++) {
    e = ph[i];
    if (!e || typeof e !== 'object' || !isSlot(e.slot)) { continue; }
    id = u32(e.photo_id);
    if (!d.photos[e.slot] || (d.photos[e.slot].id !== id && del.indexOf(e.slot) >= 0)) {
      if (!(typeof e.data === 'string' && e.data.length)) { return payload; }
      if (added.indexOf(e.slot) < 0) { added.push(e.slot); }
    } else {
      keep[e.slot] = true;
    }
  }
  if (!added.length) { return payload; }
  for (i = 0; i < added.length; i++) { if (keep[added[i]]) { return payload; } }   /* slot "aggiunto" e "tenuto" insieme: non si tocca */
  del = del.concat(d.deleted);
  for (k = MAX_SLOTS - 1; k >= 0; k--) {
    if (!d.photos[k] && !keep[k] && del.indexOf(k) < 0 && !(ws[k] && ws[k].state === 1)) { cand.push(k); }
  }
  if (cand.length < added.length) {
    this.log('[album] ' + when + ': slot alti insufficienti, foto nuove dove le ha messe la pagina');
    return payload;
  }
  for (i = 0; i < added.length; i++) {
    map[added[i]] = cand[i];
    if (added[i] !== cand[i]) { desc.push(added[i] + '->' + cand[i]); }
  }
  if (!desc.length) { return payload; }
  out = {};
  for (k in payload) { if (Object.prototype.hasOwnProperty.call(payload, k)) { out[k] = payload[k]; } }
  out.photos = [];
  for (i = 0; i < ph.length; i++) {
    e = ph[i];
    out.photos.push((e && typeof e === 'object' && isSlot(e.slot) && map[e.slot] !== undefined) ? copyWithSlot(e, map[e.slot]) : e);
  }
  if (isArray(payload.order)) {
    out.order = [];
    for (i = 0; i < payload.order.length; i++) {
      k = payload.order[i];
      out.order.push((isSlot(k) && map[k] !== undefined) ? map[k] : k);
    }
  }
  if (isArray(payload.looks)) {
    out.looks = [];
    for (i = 0; i < payload.looks.length; i++) {
      e = payload.looks[i];
      out.looks.push((e && typeof e === 'object' && isSlot(e.slot) && map[e.slot] !== undefined) ? copyWithSlot(e, map[e.slot]) : e);
    }
  }
  this.log('[album] ' + when + ': foto nuove negli slot alti (' + desc.join(',') + ')');
  return out;
};

/* Piano di sync per l'HELLO ricevuto (sync.js provider.plan). hello = {format, maxChunk,
 * settingsCrc|null|undefined, openMs, slots: [12 × {state, crc}], settings: 20 byte|null (S18),
 * looks: 12 parole|null|undefined (AF)}. */
Album.prototype.plan = function (hello) {
  var d = this.data, self = this, ws, mirrored = false;
  var fmt = hello.format, slots = hello.slots || [];
  var out = { photos: [], settings: null, order: null, deletes: [], looks: null };
  var k, p, w, valid, myCrc, foreign = [], orderBytes, i, wslots = [], stored, probed = false;
  var words = cleanWords(hello.looks), table = words ? words.slice() : null;   /* AF: null = orologio <= 1.2.0, niente aspetti */

  for (k = 0; k < MAX_SLOTS; k++) {
    w = slots[k] || { state: 0, crc: 0 };
    wslots.push({ state: w.state ? 1 : 0, crc: u32(w.crc) });
  }

  if (!isFmt(fmt)) {
    this.log('[album] HELLO con formato ' + fmt + ' sconosciuto: nessuna foto');
  }
  for (k = 0; k < MAX_SLOTS; k++) {
    p = d.photos[k];
    w = wslots[k];
    valid = w.state === 1;
    if (!p) {
      if (valid && d.deleted.indexOf(k) < 0) { foreign.push(k); }
      continue;
    }
    if (!isFmt(fmt)) { continue; }
    if (!p.fmts[fmt]) {
      this.log('[album] slot ' + k + ': nessun payload nel formato ' + fmt + ' dell\'orologio (da rifare il ritaglio)');
      continue;
    }
    if (valid && w.crc === p.fmts[fmt].crc) {                      /* già sull'orologio */
      if (table && p.look) { table[k] = packLook(p.look); }        /* AF: solo un aspetto ESPLICITO si impone */
      continue;
    }
    stored = p.fmts[fmt].stored;
    if (stored === null) {
      /* migrazione non conclusa (la sonda di _load non aveva risposto): una sonda UNA TANTUM qui,
       * e l'esito finisce nel JSON insieme al resto del piano. Se anche questa non risponde la foto
       * salta SOLO per questo piano: il campo resta da sondare, mai un `false` permanente. */
      stored = this._probeStored(k, fmt);
      if (stored === null) {
        this.log('[album] slot ' + k + ': stato del payload fmt ' + fmt + ' illeggibile: saltata');
        continue;
      }
      p.fmts[fmt].stored = stored;
      probed = true;
    }
    if (!stored && !this.loader) {                                 /* F12: mai un getItem del payload nel piano */
      this.log('[album] slot ' + k + ': payload fmt ' + fmt + ' assente e nessun loader: saltata');
      continue;
    }
    out.photos.push(this._planPhoto(k, fmt, p, table ? packLook(p.look) : 0));
  }

  /* eliminazioni: solo quelle ancora VALID; le altre sono già fatte */
  var deletedBefore = d.deleted.length;
  d.deleted = d.deleted.filter(function (k) {
    if (wslots[k].state === 1) { out.deletes.push(k); return true; }
    return false;
  });

  /* AF/D208: la tabella parte solo se dice qualcosa di nuovo. Si congela qui: un Salva a sync in corso vale per il
   * piano dopo. _planLooks/_helloLooks servono a onDone per lo snapshot. */
  this._helloLooks = words;
  this._planLooks = null;
  if (table && !sameArray(table, words)) {
    this._planLooks = table;
    out.looks = [];
    for (k = 0; k < MAX_SLOTS; k++) { out.looks.push(table[k] & 0xFF, (table[k] >> 8) & 0xFF); }
  }

  if (d.orderDirty || out.photos.length || out.deletes.length) {
    this._planOrderGen = d.orderGen;      /* onDone azzera orderDirty solo se l'ordine è ancora questo (revisione S5b) */
    orderBytes = [];
    d.order.forEach(function (k) { if (orderBytes.length < MAX_SLOTS) { orderBytes.push(k); } });
    foreign.forEach(function (k) { if (orderBytes.length < MAX_SLOTS && orderBytes.indexOf(k) < 0) { orderBytes.push(k); } });
    while (orderBytes.length < MAX_SLOTS) { orderBytes.push(SLOT_NONE); }
    out.order = orderBytes;
  }

  /* S18/D174, specchio: un telefono che non ha mai salvato impostazioni proprie prende quelle
   * dell'orologio (settingsSet resta falso: a ogni HELLO valido si riallinea di nuovo, quindi non
   * diventa mai l'autorità per un secondo telefono o un secondo orologio, D134). */
  if (!d.settingsSet && hello.settings !== undefined && hello.settings !== null) {
    ws = watchSettings(hello.settings, hello.settingsCrc);
    if (typeof ws === 'string') {
      this.log('[album] impostazioni dell\'orologio rifiutate (' + ws + ')');
    } else if (!sameSettings(ws, d.settings)) {
      d.settings = ws;
      mirrored = true;
      this.log('[album] impostazioni allineate all\'orologio (crc 0x' + settingsCrc(ws).toString(16) + ')');
    }
  }

  myCrc = settingsCrc(d.settings);
  if (d.settingsSet &&
      (hello.settingsCrc === undefined || hello.settingsCrc === null || (hello.settingsCrc & 0xFFFF) !== myCrc)) {
    out.settings = settingsBytes(d.settings);
  }

  d.watch = { at: new Date().getTime(), format: fmt, maxChunk: hello.maxChunk | 0,
              settingsCrc: (hello.settingsCrc === undefined) ? null : hello.settingsCrc,
              /* v1.9 (perf 04/09): tempo di apertura del file persist; la config page avvisa se e'
               * sopra la soglia. Orologio vecchio (campo assente) -> null, mai un avviso. */
              openMs: isInt(hello.openMs) ? (hello.openMs & 0xFFFF) : null,
              looks: words ? words.slice() : null,
              slots: wslots, foreign: foreign };
  this._saveWatch();
  /* eliminazioni già fatte sull'orologio: via dalla lista; `probed` = campi `stored` appena decisi */
  if (deletedBefore !== d.deleted.length || probed || mirrored) { this._save(); }
  this.log('[album] piano: ' + out.photos.length + ' foto, ' + out.deletes.length + ' eliminazioni, ordine ' +
           (out.order ? 'si\'' : 'no') + ', impostazioni ' + (out.settings ? 'si\'' : (d.settingsSet ? 'no' : 'mai impostate')) +
           (foreign.length ? ', estranei [' + foreign.join(',') + ']' : ''));
  return out;
};

/* Un payload locale che non torna con i metadati CORRENTI è corrotto: via il payload e, senza un
 * loader che possa riscaricarlo, anche i metadati del formato (mai una foto "zombie" che non si può
 * più inviare, revisione S5b). */
Album.prototype._dropCorrupt = function (slot, fmt, why) {
  var p = this.data.photos[slot];
  this.log('[album] slot ' + slot + ' fmt ' + fmt + ': payload locale corrotto (' + why + '): rimosso');
  this.removePayload(slot, fmt);
  if (!p) { return; }
  if (this.loader) {
    /* il payload si può riscaricare: i metadati restano, ma l'invariante "stored ⇒ payload su
     * disco" va ristabilita */
    if (p.fmts[fmt] && p.fmts[fmt].stored) { p.fmts[fmt].stored = false; this._save(); }
    return;
  }
  delete p.fmts[fmt];
  if (!FMTS.some(function (x) { return !!p.fmts[x.id]; })) { this.data.photos[slot] = null; this._fixOrder(); }   /* nessun formato rimasto */
  this._save();
};

/* `look` (AF) = parola che viaggia nel PHOTO_BEGIN, congelata al piano: se cambia prima dell'invio ci pensa il
 * prossimo HELLO, con ALBUM_LOOKS. */
Album.prototype._planPhoto = function (slot, fmt, p, look) {
  var self = this;
  var photo = { slot: slot, photoId: p.id, format: fmt, length: FMT_LEN[fmt], crc: p.fmts[fmt].crc, name: p.name, look: look };
  photo.load = function (cb) {
    /* L'album può essere cambiato dopo il piano (Save durante la sync): il piano vale solo se lo slot
     * ha ancora la stessa foto; altrimenti la foto salta e il prossimo HELLO rifà il piano. */
    var cur = self.data.photos[slot], str, r;
    if (!cur || cur.id !== photo.photoId || !cur.fmts[fmt] || cur.fmts[fmt].crc !== photo.crc) {
      return cb('foto cambiata dopo il piano');
    }
    str = self.getPayload(slot, fmt);
    if (str !== null) {
      r = decodeChecked(str, fmt, photo.crc);
      if (typeof r === 'string') {
        self._dropCorrupt(slot, fmt, r);
        return cb('payload corrotto');
      }
      return cb(null, r);
    }
    if (!self.loader) {
      /* i metadati dicono `stored` ma il payload non c'è più (localStorage ripulito dal sistema,
       * rollback che non ha potuto ripristinarlo): via i metadati del formato, così il prossimo
       * HELLO non la ripianifica all'infinito (F12) */
      if (cur.fmts[fmt].stored) { self._dropCorrupt(slot, fmt, 'payload assente'); }
      return cb('payload assente');
    }
    self.loader(slot, fmt, function (err, s) {
      var r2, cur2 = self.data.photos[slot];
      if (err || typeof s !== 'string') { return cb('loader: ' + (err || 'vuoto')); }
      if (!cur2 || cur2.id !== photo.photoId || !cur2.fmts[fmt] || cur2.fmts[fmt].crc !== photo.crc) {
        return cb('foto cambiata durante il caricamento');
      }
      r2 = decodeChecked(s, fmt, photo.crc);
      if (typeof r2 === 'string') { return cb('loader: ' + r2); }
      if (!self.setPayload(slot, fmt, s)) { self.log('[album] slot ' + slot + ': payload non salvato (quota), invio comunque'); }
      else if (!cur2.fmts[fmt].stored) { cur2.fmts[fmt].stored = true; self._save(); }   /* F12: da qui il piano lo sa senza rileggerlo */
      cb(null, r2);
    });
  };
  return photo;
};

/* Esiti della sync (sync.js provider.onDone). */
Album.prototype.onDone = function (summary) {
  var d = this.data, changed = false, watchChanged = false, self = this, w = d.watch, k;
  if (!summary) { return; }
  if (summary.order === 'OK' && d.orderDirty && this._planOrderGen === d.orderGen) { d.orderDirty = false; changed = true; }
  (summary.deletes || []).forEach(function (s) {
    var parts = String(s).split(':'), k = +parts[0];
    if (parts[1] === 'OK' && isSlot(k) && d.deleted.indexOf(k) >= 0) {
      d.deleted.splice(d.deleted.indexOf(k), 1);
      changed = true;
    }
    if (parts[1] === 'OK' && self._watchSlot(k, 0, 0, 0)) { watchChanged = true; }   /* S6: snapshot per la config page */
  });
  /* AF: tabella accettata → nello snapshot i soli slot che cambiava rispetto all'HELLO; gli altri (foto arrivate ed
   * eliminazioni di questa stessa sync) li ha gia' aggiornati _watchSlot. */
  if (summary.looks === 'OK' && this._planLooks && w && w.looks) {
    for (k = 0; k < MAX_SLOTS; k++) {
      if (this._planLooks[k] !== this._helloLooks[k]) { w.looks[k] = this._planLooks[k]; watchChanged = true; }
    }
  }
  if (changed) { this._save(); }
  if (watchChanged) { this._saveWatch(); }
};

/* S6: lo snapshot dell'HELLO (`watch`, stato per la config page) viene aggiornato con gli esiti della
 * sync, così la pagina aperta subito dopo non mostra "da inviare" foto appena arrivate né slot
 * appena eliminati. Il prossimo HELLO lo sostituisce comunque per intero. AF: con lo slot cambia anche la parola
 * dell'aspetto (`look`: quella mandata nel PHOTO_BEGIN, 0 per uno slot svuotato), altrimenti la foto nuova, che ha il
 * CRC giusto, mostrerebbe nella pagina l'aspetto di quella che ha sostituito. */
Album.prototype._watchSlot = function (slot, state, crc, look) {
  var w = this.data.watch, i;
  if (!w || !w.slots || !isSlot(slot)) { return false; }
  w.slots[slot] = { state: state, crc: crc };
  if (w.looks) { w.looks[slot] = look | 0; }
  if (w.foreign) {
    i = w.foreign.indexOf(slot);
    if (i >= 0) { w.foreign.splice(i, 1); }
  }
  return true;
};

Album.prototype.onPhotoResult = function (photo, ok, code) {
  this.log('[album] foto slot ' + (photo ? photo.slot : '?') + ': ' + (ok ? 'OK' : 'fallita (' + code + ')'));
  if (ok && photo && this._watchSlot(photo.slot, 1, u32(photo.crc), photo.look)) { this._saveWatch(); }
};

Album.prototype.setLoader = function (fn) { this.loader = fn; };

Album.prototype.settingsBytes = function () { return settingsBytes(this.data.settings); };
Album.prototype.settingsCrc = function () { return settingsCrc(this.data.settings); };

/* Stato per la config page (S6) e per i log. `watch` e' lo snapshot dell'ultimo HELLO: porta anche
 * `at` (quando) e `openMs` (v1.9: apertura del file persist sull'orologio, null se non noto), da cui
 * la pagina ricava l'avviso di avvio lento. */
Album.prototype.state = function () {
  var d = this.data;
  return { v: V, photos: d.photos, order: d.order.slice(), settings: d.settings, settingsSet: d.settingsSet,
           deleted: d.deleted.slice(), orderDirty: d.orderDirty, watch: d.watch };
};

/* AF/D209: le foto per la config page, con `look` gia' DECISO: quello esplicito di questo telefono, altrimenti lo
 * specchio dell'orologio (parola dello snapshot, se lo slot e' VALID con lo stesso CRC e la parola e' != 0), altrimenti
 * assente. Le voci con uno specchio sono COPIE: state() da' le foto per riferimento e scriverci renderebbe esplicito, e
 * poi definitivo su disco, cio' che questo telefono non ha mai deciso. */
Album.prototype.pagePhotos = function () {
  var d = this.data, w = d.watch, out = [], k, p, ws, look, c, f;
  for (k = 0; k < MAX_SLOTS; k++) {
    p = d.photos[k];
    ws = (w && w.looks && w.slots) ? w.slots[k] : null;
    if (p && !p.look && ws && ws.state === 1 && w.looks[k] && p.fmts[w.format] && p.fmts[w.format].crc === u32(ws.crc)) {
      look = unpackLook(w.looks[k]);
      if (look) {
        c = {};
        for (f in p) { if (Object.prototype.hasOwnProperty.call(p, f)) { c[f] = p[f]; } }
        c.look = look;
        p = c;
      }
    }
    out.push(p);
  }
  return out;
};

Album.prototype.count = function () {
  var n = 0, k;
  for (k = 0; k < MAX_SLOTS; k++) { if (this.data.photos[k]) { n++; } }
  return n;
};

/* Una riga per il log. Fra parentesi quadre slot:formati, con le lettere di formats.js: "0:61R" = raw6, raw1, raw6r. */
Album.prototype.summary = function () {
  var d = this.data, parts = [], k, p;
  function tags(fmts) { return FMTS.map(function (x) { return fmts[x.id] ? x.tag : ''; }).join(''); }
  for (k = 0; k < MAX_SLOTS; k++) {
    p = d.photos[k];
    if (p) { parts.push(k + ':' + tags(p.fmts)); }   /* niente getItem dei payload: costano 45-54 KB l'uno */
  }
  return this.count() + ' foto [' + parts.join(' ') + '] ordine [' + d.order.join(',') + ']' + (d.orderDirty ? '*' : '') +
         ' eliminazioni [' + d.deleted.join(',') + '] settings crc 0x' + settingsCrc(d.settings).toString(16);
};

Album.prototype.reset = function () {
  var k;
  for (k = 0; k < MAX_SLOTS; k++) { this._clearSlot(k); }
  this.data = emptyData();
  try { this.s.removeItem(KEY); } catch (e) { /* niente */ }
  try { this.s.removeItem(WKEY); } catch (e) { /* niente */ }
};

module.exports = Album;
module.exports.MAX_SLOTS = MAX_SLOTS;
module.exports.FMT_RAW6 = FMT_RAW6;
module.exports.FMT_RAW1 = FMT_RAW1;
module.exports.FMT_RAW6R = FMT_RAW6R;
module.exports.FMT_LEN = FMT_LEN;
module.exports.KEY = KEY;
module.exports.WKEY = WKEY;
module.exports.payloadKey = pkey;
module.exports.defaultSettings = defaultSettings;
module.exports.normalizeSettings = normalizeSettings;
module.exports.settingsBytes = settingsBytes;
module.exports.settingsCrc = settingsCrc;
module.exports.decodeSettings = decodeSettings;
module.exports.pageShownSettings = pageShownSettings;
module.exports.SETTINGS_FIELDS = SETTINGS_FIELDS;
module.exports.packLook = packLook;       /* AF/D206 */
module.exports.unpackLook = unpackLook;
module.exports.INTERVALS = INTERVALS;   /* S14/D139: i test pinnano la lista unica degli intervalli */
