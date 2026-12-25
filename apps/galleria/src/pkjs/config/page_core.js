/* page_core.js — Galleria S6: logica pura della config page (stato dall'hash, tessere, payload §3).
 * UMD: window.GalPageCore nel browser, module.exports in node. ES5, nessun DOM. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.GalPageCore = factory(); }
}(this, function () {
  'use strict';
  var MAX_SLOTS = 12, MAX_THUMB_CHARS = 6000, MAX_NAME = 64, INTERVALS = [0, 5, 15, 30, 60, 180, 360, 720, 1440];
  /* v1.9 (perf 04/09, revisione F04): OPEN_MS non misura solo l'apertura del file persist ma
   * anche la ricerca della chiave 0 (lo schema), e ogni ricerca e' una scansione lineare del
   * file: il tempo "normale" cresce quindi con il numero di foto tenute sull'orologio. La soglia
   * dell'avviso #slow e' percio' proporzionale alle foto valide dello snapshot HELLO:
   *   soglia = 400 ms + 100 ms per foto  (0 foto -> 400, 4 -> 800, 12 -> 1.600).
   * Riferimenti misurati sul Pebble Time 2: file nuovo con 4 foto open = 90 ms (nessun avviso),
   * file gonfio di record morti con 4 foto open = 2.145 ms (avviso), 12 foto sane stimate
   * 650-1.200 ms (nessun avviso). */
  var SLOW_BASE_MS = 400, SLOW_PER_PHOTO_MS = 100;
  var FMT_LEN = { 1: 34200, 2: 3024 };
  /* UX-3 (D117 / U-14): quanto pesa nel payload UNA foto in piu', per formato (1 = raw6 emery,
   * 2 = raw1 flint). E' un TETTO, non una media: 45.600 (o 4.032) caratteri base64url di dati
   * + una miniatura fino a MAX_THUMB_CHARS + l'involucro JSON, arrotondati in KB. Con la media
   * (34 + 6) la foto seguente passerebbe il controllo e sforerebbe il tetto al Salva, che e'
   * proprio il momento in cui non si puo' piu' rimediare: su iPhone (200 KB) succede gia' alla
   * quarta foto. La pagina lo usa per spegnere «Aggiungi foto» PRIMA. */
  var NEXT_PHOTO_KB = { 1: 52, 2: 10 };
  /* [nome, min, max, default] = album.js / settings_validate(); S8-stile: font fino a 5 (4 e 5 = i due
   * font nuovi) e digit_style in coda (0 pieno, 1 trasparente, 2 trasparente 3D, 3 pieno 3D; D21).
   * S14/D136: layout fino a 2 (0 ora in alto, 1 ora grande, 2 ora in basso: e' il terzo valore del
   * byte che c'e' gia', nessun campo nuovo nel blob). */
  var SETTINGS_FIELDS = [['layout', 0, 2, 0], ['font', 0, 5, 0], ['clock_mode', 0, 2, 0], ['leading_zero', 0, 2, 0],
    ['text_color', 0, 4, 0], ['outline', 0, 2, 0], ['interval_min', 0, 1440, 30], ['order', 0, 1, 0],
    ['shake_next', 0, 1, 1], ['info_row', 0, 15, 15], ['digit_style', 0, 3, 0],
    /* S10 D31 + S11 D39: lang = 0 auto, 1 en, 2 it, 3 de, 4 fr, 5 es, 6 pt (byte 13 di GalSettings) */
    ['lang', 0, 6, 0]];
  /* Lingue nell'ordine di GalSettings.lang (1..6; D39: es e pt in coda) e nomi nella lingua stessa
   * (endonimi, D36: uguali in tutte le lingue, quindi non stanno nel dizionario). La lista e' la
   * stessa di LANG_ORDER in index.js e degli array di i18n.js: build_config_page.py lo controlla. */
  var LANGS = ['en', 'it', 'de', 'fr', 'es', 'pt'],
      LANG_NAMES = ['English', 'Italiano', 'Deutsch', 'Fran\u00e7ais', 'Espa\u00f1ol', 'Portugu\u00eas'];
  var ENC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  var DEC = (function () {
    var t = [], i;
    for (i = 0; i < 256; i++) { t[i] = -1; }
    for (i = 0; i < 64; i++) { t[ENC.charCodeAt(i)] = i; }
    /* alfabeto standard */
    t[43] = 62; t[47] = 63;
    /* '=' e spazi: ignorati */
    t[61] = -2; t[32] = -2; t[10] = -2; t[13] = -2; t[9] = -2;
    return t;
  })();

  function isInt(v) { return typeof v === 'number' && isFinite(v) && Math.floor(v) === v; }
  function langName(code) { return LANG_NAMES[LANGS.indexOf(code)] || code; }
  /* lingua dei testi: l'override delle impostazioni vince, altrimenti quella dell'orologio (D33) */
  function effectiveLang(settings, langAuto) {
    var v = settings && settings.lang;
    if (isInt(v) && v >= 1 && v <= LANGS.length) { return LANGS[v - 1]; }
    return LANGS.indexOf(langAuto) >= 0 ? langAuto : 'en';
  }
  /* separatore decimale per lingua (D35): en col punto, it/de/fr/es/pt con la virgola (D42).
   * v arriva col punto. */
  function dec(v, lang) { return String(v).replace('.', lang === 'en' ? '.' : ','); }
  function isArray(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function isSlot(v) { return isInt(v) && v >= 0 && v < MAX_SLOTS; }
  function has(list, v) { return list.indexOf(v) >= 0; }
  /* interi 0..11 senza duplicati */
  function slotList(v) {
    var out = [], i;
    if (isArray(v)) { for (i = 0; i < v.length; i++) { if (isSlot(v[i]) && !has(out, v[i])) { out.push(v[i]); } } }
    return out;
  }

  function b64urlToBytes(str) {
    if (typeof str !== 'string') { throw new Error('base64url: a string is required'); }
    var n = str.length, out = new Uint8Array(((n * 3) >> 2) + 3), k = 0, acc = 0, nb = 0, ns = 0, i, c, v;
    for (i = 0; i < n; i++) {
      c = str.charCodeAt(i); v = c < 256 ? DEC[c] : -1;
      if (v >= 0) {
        acc = (acc << 6) | v; nb += 6; ns++;
        if (nb >= 8) { nb -= 8; out[k++] = (acc >> nb) & 255; acc &= (1 << nb) - 1; }
      } else if (v === -1) { throw new Error('base64url: invalid character at ' + i); }
    }
    if ((ns & 3) === 1) { throw new Error('base64url: invalid length'); }
    return out.subarray(0, k);
  }

  function utf8Decode(b) {
    var s = '', buf = [], i = 0, n = b.length, c, cp;
    while (i < n) {
      c = b[i++];
      if (c < 0x80) { cp = c; }
      else if ((c & 0xE0) === 0xC0 && i < n) { cp = ((c & 0x1F) << 6) | (b[i++] & 0x3F); }
      else if ((c & 0xF0) === 0xE0 && i + 1 < n) { cp = ((c & 0x0F) << 12) | ((b[i++] & 0x3F) << 6) | (b[i++] & 0x3F); }
      else if ((c & 0xF8) === 0xF0 && i + 2 < n) { cp = ((c & 7) << 18) | ((b[i++] & 0x3F) << 12) | ((b[i++] & 0x3F) << 6) | (b[i++] & 0x3F); }
      else { cp = 0xFFFD; }
      if (cp > 0xFFFF) { cp -= 0x10000; buf.push(0xD800 | (cp >> 10), 0xDC00 | (cp & 0x3FF)); } else { buf.push(cp); }
      if (buf.length >= 4096) { s += String.fromCharCode.apply(null, buf); buf = []; }
    }
    return s + String.fromCharCode.apply(null, buf);
  }

  /* AF (D205/D209): l'aspetto di UNA foto, quattro voci in quest'ordine: -1 = «come le altre»
   * oppure il valore dell'impostazione. I limiti sono quelli di SETTINGS_FIELDS, non una copia.
   * normLook torna sempre un array NUOVO: un aspetto assente o non valido vale «come le altre»
   * (come sanitizePhoto in album.js, una sola voce fuori posto fa cadere tutto l'aspetto). */
  var LOOK = ['layout', 'font', 'digit_style', 'text_color'];
  function normLook(a) {
    var ok = isArray(a) && a.length === 4, i, f;
    for (i = 0; ok && i < SETTINGS_FIELDS.length; i++) {
      f = LOOK.indexOf(SETTINGS_FIELDS[i][0]);
      if (f >= 0) { ok = isInt(a[f]) && a[f] >= -1 && a[f] <= SETTINGS_FIELDS[i][2]; }
    }
    return ok ? a.slice(0) : [-1, -1, -1, -1];
  }
  /* impostazioni generali + scelte della foto, poi le regole di sempre (LECO, D21) */
  function lookOver(st, look) {
    var s = {}, k, i;
    for (k in st) { s[k] = st[k]; }
    for (i = 0; i < 4; i++) { if (look[i] >= 0) { s[LOOK[i]] = look[i]; } }
    return normalizeSettings(s);
  }
  /* solo le tessere TOCCATE, cioe' con l'aspetto diverso da com'era all'apertura (o alla nascita):
   * il resto non si riscrive mai, neppure se il Duo lo mostra convertito */
  function looksOf(tiles) {
    var out = [], i, t;
    for (i = 0; i < tiles.length; i++) {
      t = tiles[i];
      if (t.look && t.look.join() !== t.look0.join()) { out.push({ slot: t.slot, photo_id: t.id, look: t.look.slice(0) }); }
    }
    return out;
  }

  function defaultSettings() { return normalizeSettings({}); }
  function normalizeSettings(obj) {
    var s = {}, i, f, v;
    obj = (obj && typeof obj === 'object') ? obj : {};
    for (i = 0; i < SETTINGS_FIELDS.length; i++) {
      f = SETTINGS_FIELDS[i]; v = obj[f[0]];
      if (typeof v === 'string' && v !== '' && isFinite(+v)) { v = +v; }
      if (typeof v === 'boolean') { v = v ? 1 : 0; }
      s[f[0]] = (isInt(v) && v >= f[1] && v <= f[2]) ? v : f[3];
    }
    if (!has(INTERVALS, s.interval_min)) { s.interval_min = 30; }
    /* LECO solo nei layout A, in alto e in basso (S14/D136): lo esclude solo l'ora grande */
    if (s.font === 3 && s.layout === 1) { s.font = 0; }
    /* LECO: font di sistema, nessuno sprite (D21) */
    if (s.font === 3) { s.digit_style = 0; }
    return s;
  }

  function defaultState() {
    var photos = [], k;
    for (k = 0; k < MAX_SLOTS; k++) { photos.push(null); }
    return { v: 1, ok: true, platform: 'unknown', fmt: 1, cap_kb: 900, dev: false, settings: defaultSettings(),
             settingsSet: false, photos: photos, order: [], deleted: [], watch: null,
             i18n: null, lang_auto: 'en', masks: null, preview_time: null };
  }
  function normPhoto(p) {
    var out, f, fm;
    if (!p || typeof p !== 'object') { return null; }
    out = { id: isInt(p.id) ? (p.id >>> 0) : 0, name: truncateName(p.name), fmts: {} };
    if (thumbFits(p.thumb)) { out.thumb = p.thumb; }
    if (p.look) { out.look = normLook(p.look); }
    for (f = 1; f <= 2; f++) {
      fm = p.fmts && p.fmts[f];
      if (fm && typeof fm === 'object' && isInt(fm.crc)) { out.fmts[f] = { len: FMT_LEN[f], crc: fm.crc >>> 0 }; }
    }
    return out;
  }
  function normWatch(w) {
    var out, k, s;
    if (!w || typeof w !== 'object') { return null; }
    /* openMs: uno snapshot di prima della v1.9 (o un orologio che non manda OPEN_MS) vale null =
     * "non misurato", mai un avviso. 0 = misurato e trascurabile. */
    out = { at: w.at, format: w.format, maxChunk: w.maxChunk, settingsCrc: w.settingsCrc,
            openMs: (isInt(w.openMs) && w.openMs >= 0) ? w.openMs : null, slots: [], foreign: slotList(w.foreign) };
    for (k = 0; k < MAX_SLOTS; k++) {
      s = isArray(w.slots) ? w.slots[k] : null;
      out.slots.push({ state: (s && s.state === 1) ? 1 : 0, crc: (s && isInt(s.crc)) ? (s.crc >>> 0) : 0 });
    }
    return out;
  }
  /* dizionari dell'hash (D35; S11/D39: sei lingue): { en: [...], ..., es: [...], pt: [...] }, nell'ordine delle
   * chiavi di i18n.js. Si tiene solo cio' che e' un array; niente = null (pagina in "chiavi"). */
  function normI18n(o) {
    var out = null, i, k;
    for (i = 0; o && typeof o === 'object' && i < LANGS.length; i++) {
      k = LANGS[i];
      if (isArray(o[k])) { (out = out || {})[k] = o[k]; }
    }
    return out;
  }
  /* location.hash ('#…' o senza) → stato normalizzato; mai lancia: ok:false + error se non decodificabile.
   * I messaggi di errore sono in INGLESE e cablati: qui il dizionario non c'e' ancora (D35). */
  function decodeState(hash) {
    var s = defaultState(), str = (typeof hash === 'string') ? hash : '', o, k;
    if (str.charAt(0) === '#') { str = str.slice(1); }
    if (!str) { s.ok = false; s.error = 'state missing'; return s; }
    try {
      o = JSON.parse(utf8Decode(b64urlToBytes(str)));
      if (!o || typeof o !== 'object' || isArray(o)) { throw new Error('not an object'); }
    } catch (e) { s.ok = false; s.error = 'invalid state (' + (e && e.message ? e.message : e) + ')'; return s; }
    /* S7 #31: uno stato di un'altra versione non si sa leggere (campi diversi, significati diversi):
     * vale come "non ricevuto" — default, ok:false e Salva disabilitato, come per l'hash rotto. */
    if (o.v !== 1) { s.ok = false; s.error = 'unsupported state version'; return s; }
    if (o.platform === 'emery' || o.platform === 'flint') { s.platform = o.platform; }
    s.fmt = (o.fmt === 1 || o.fmt === 2) ? o.fmt : (s.platform === 'flint' ? 2 : 1);
    if (isInt(o.cap_kb) && o.cap_kb > 0) { s.cap_kb = o.cap_kb; }
    s.dev = o.dev === true; s.settingsSet = o.settingsSet === true;
    s.settings = normalizeSettings(o.settings);
    if (isArray(o.photos)) { for (k = 0; k < MAX_SLOTS; k++) { s.photos[k] = normPhoto(o.photos[k]); } }
    s.order = slotList(o.order); s.deleted = slotList(o.deleted); s.watch = normWatch(o.watch);
    s.i18n = normI18n(o.i18n);
    if (LANGS.indexOf(o.lang_auto) >= 0) { s.lang_auto = o.lang_auto; }
    /* S12 (D45/D46): maschere delle cifre e ora campione dell'anteprima. Facoltative — un PKJS
     * senza digit_masks.js non le manda —, quindi si validano soltanto: un oggetto e una stringa
     * corta, il resto e' null e l'anteprima mostra la sola foto. Il contenuto lo interpreta il
     * motore (preview.js), che non si fida comunque di quello che trova. */
    s.masks = (o.masks && typeof o.masks === 'object' && !isArray(o.masks)) ? o.masks : null;
    s.preview_time = (typeof o.preview_time === 'string' && o.preview_time.length > 0 &&
                      o.preview_time.length <= 8) ? o.preview_time : null;
    return s;
  }

  /* tessere: order → foto fuori da order → estranee dell'HELLO; gli slot in deleted sono esclusi */
  function buildTiles(state) {
    var tiles = [], used = [], del = state.deleted, w = state.watch, f = w ? w.foreign : [], i, k, p, fm, ws;
    function take(k) {
      p = state.photos[k]; fm = p.fmts[state.fmt]; ws = w && w.slots[k];
      used.push(k);
      tiles.push({ slot: k, kind: 'album', id: p.id, look: normLook(p.look), look0: normLook(p.look), name: p.name, thumb: p.thumb || null, hasFmt: !!fm,
                   pending: !!fm && !(ws && ws.state === 1 && ws.crc === fm.crc) });
    }
    for (i = 0; i < state.order.length; i++) { k = state.order[i]; if (state.photos[k] && !has(del, k) && !has(used, k)) { take(k); } }
    for (k = 0; k < MAX_SLOTS; k++) { if (state.photos[k] && !has(del, k) && !has(used, k)) { take(k); } }
    for (i = 0; i < f.length; i++) {
      k = f[i];
      if (!has(del, k) && !has(used, k)) { used.push(k); tiles.push({ slot: k, kind: 'foreign', name: '', thumb: null, hasFmt: true, pending: false }); }
    }
    return tiles;
  }
  /* primo slot libero: prima quelli mai usati, poi quelli appena eliminati; -1 se pieno */
  function freeSlot(tiles, deleted) {
    var used = [], k, pass;
    for (k = 0; k < tiles.length; k++) { used.push(tiles[k].slot); }
    deleted = deleted || [];
    for (pass = 0; pass < 2; pass++) {
      for (k = 0; k < MAX_SLOTS; k++) { if (!has(used, k) && (pass === 1 || !has(deleted, k))) { return k; } }
    }
    return -1;
  }

  /* <= 64 code unit; un surrogato alto rimasto spaiato in coda (emoji a cavallo del taglio) viene scartato:
   * altrimenti JSON.stringify produce "\ud83d" e il JSON non e' ben formato in UTF-8 (revisione S6 #3) */
  function truncateName(name) {
    var s = (typeof name === 'string') ? name.slice(0, MAX_NAME) : '', c = s.length ? s.charCodeAt(s.length - 1) : 0;
    return (c >= 0xD800 && c <= 0xDBFF) ? s.slice(0, s.length - 1) : s;
  }
  /* tetto per l'OS del telefono: Pebble.platform nel PKJS e' il runtime, non l'OS, quindi e' la pagina a
   * riconoscere iOS (userAgent iPhone/iPad/iPod, o iPadOS "MacIntel" con touch) e a scendere a 200 KB (#4) */
  function capForUa(cap, ua, nav) {
    var ios = /iPhone|iPad|iPod/.test(String(ua || '')) ||
              !!(nav && nav.platform === 'MacIntel' && nav.maxTouchPoints > 1);
    cap = (isInt(cap) && cap > 0) ? cap : 900;
    return ios ? Math.min(cap, 200) : cap;
  }
  function thumbFits(t) { return typeof t === 'string' && t.length <= MAX_THUMB_CHARS && t.indexOf('data:image/') === 0; }
  /* AF: looks (aspetti toccati) e' facoltativa; senza, il payload e' quello di sempre.
   * model = {settings, tiles (ordine finale), deleted, added: [{slot, photo_id, fmt, len, crc, data, name, thumb?}]} */
  function buildPayload(model) {
    var tiles = model.tiles || [], added = model.added || [], order = [], photos = [], i, a, e;
    for (i = 0; i < tiles.length; i++) { if (isSlot(tiles[i].slot) && !has(order, tiles[i].slot)) { order.push(tiles[i].slot); } }
    for (i = 0; i < added.length; i++) {
      a = added[i];
      e = { slot: a.slot, photo_id: a.photo_id, fmt: a.fmt, len: a.len, crc: a.crc, data: a.data, name: truncateName(a.name) };
      if (thumbFits(a.thumb)) { e.thumb = a.thumb; }
      photos.push(e);
      if (isSlot(a.slot) && !has(order, a.slot)) { order.push(a.slot); }
    }
    e = { v: 1, settings: normalizeSettings(model.settings), order: order, deleted: slotList(model.deleted), photos: photos };
    a = looksOf(tiles);
    if (a.length) { e.looks = a; }
    return e;
  }
  /* "2150" -> "2,2" ("2.2" in inglese): il numero dell'avviso di avvio lento, un decimale. */
  function secondsText(ms, lang) {
    var d = Math.round((isInt(ms) && ms > 0 ? ms : 0) / 100);
    return dec(Math.floor(d / 10) + '.' + (d % 10), lang);
  }
  /* soglia dell'avviso per QUESTO orologio: 400 ms + 100 ms per ogni foto valida dello snapshot
   * (slot con state 1). Snapshot assente o senza slot -> 400 ms. */
  function slowThresholdMs(watch) {
    var slots = (watch && isArray(watch.slots)) ? watch.slots : [], n = 0, k, s;
    for (k = 0; k < slots.length && k < MAX_SLOTS; k++) { s = slots[k]; if (s && s.state === 1) { n++; } }
    return SLOW_BASE_MS + SLOW_PER_PHOTO_MS * n;
  }
  /* openMs dello snapshot -> secondi da mostrare, oppure null se non c'e' niente da segnalare
   * (campo assente/null = orologio che non lo manda, 0 = non misurato, sotto o sulla soglia =
   * normale per il numero di foto che l'orologio tiene). */
  function slowSeconds(watch, lang) {
    var ms = watch && watch.openMs;
    return (isInt(ms) && ms > slowThresholdMs(watch)) ? secondsText(ms, lang) : null;
  }
  /* UX-2 (D82): CRC-16 del blob delle impostazioni DI FABBRICA, cioe' quello che album.js calcola
   * con settingsCrc(defaultSettings()); e' inchiodato dalla S4 (settings.c: il CRC dei default non
   * cambia) e i test lo riverificano contro album.js, cosi' una modifica alle impostazioni non lo
   * lascia indietro in silenzio.
   * settingsDiffer(watch) = "l'orologio si e' gia' fatto le sue impostazioni": snapshot HELLO
   * presente e CRC diverso da quello di fabbrica. La nota «L'orologio usa le sue impostazioni:
   * queste valgono quando tocchi Salva.» si mostra solo quando questo e' vero — senza snapshot, o
   * con un orologio ancora ai default, non c'e' niente da avvertire. */
  var DEFAULTS_CRC = 0x7EE7;
  function settingsDiffer(watch) {
    return !!watch && isInt(watch.settingsCrc) && (watch.settingsCrc & 0xFFFF) !== DEFAULTS_CRC;
  }
  function payloadKb(payload) { return Math.ceil(JSON.stringify(payload).length / 1024); }
  /* T = il T(chiave, a, b) della pagina; senza (page_core usato da solo) il ripiego e' inglese (D35). */
  function capMessage(kb, capKb, nAdded, T) {
    var k, over;
    if (!(kb > capKb)) { return null; }
    over = T ? T('cap_over', kb, capKb) : 'Too many photos for one transfer (' + kb + ' KB of ' + capKb + ')';
    if (!(nAdded > 0)) { return over; }
    k = Math.min(nAdded, Math.max(1, Math.ceil((kb - capKb) / (kb / nAdded))));
    return T ? T('cap_over_fix', over, k)
             : over + '. Photos to remove with ✕ (among those to save): ' + k + '. Then save; add the others by reopening the settings';
  }

  return { LOOK: LOOK, normLook: normLook, lookOver: lookOver, looksOf: looksOf,
    SETTINGS_FIELDS: SETTINGS_FIELDS, INTERVALS: INTERVALS, MAX_SLOTS: MAX_SLOTS, MAX_THUMB_CHARS: MAX_THUMB_CHARS,
    MAX_NAME: MAX_NAME, FMT_LEN: FMT_LEN, decodeState: decodeState, b64urlToBytes: b64urlToBytes, utf8Decode: utf8Decode,
    defaultSettings: defaultSettings, normalizeSettings: normalizeSettings, defaultState: defaultState, buildTiles: buildTiles,
    freeSlot: freeSlot, buildPayload: buildPayload, payloadKb: payloadKb, capMessage: capMessage, thumbFits: thumbFits,
    truncateName: truncateName, capForUa: capForUa, SLOW_BASE_MS: SLOW_BASE_MS, NEXT_PHOTO_KB: NEXT_PHOTO_KB,
    LANGS: LANGS, langName: langName, effectiveLang: effectiveLang, dec: dec,
    SLOW_PER_PHOTO_MS: SLOW_PER_PHOTO_MS, slowThresholdMs: slowThresholdMs, secondsText: secondsText,
    slowSeconds: slowSeconds, DEFAULTS_CRC: DEFAULTS_CRC, settingsDiffer: settingsDiffer };
}));
