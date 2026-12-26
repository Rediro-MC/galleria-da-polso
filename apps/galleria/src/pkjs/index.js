/* index.js — PKJS di Galleria (S5b): album in localStorage (album.js) + motore di sync (sync.js,
 * S5a) + config page (S6: pagina inlinata in config_page.js, stato nell'hash, payload intero in webviewclosed;
 * docs/design/galleria-s6-config-page.md); in emulatore (Pebble.platform === 'pypkjs') il dev server tools/galleria_devserver.py
 * fa le sue veci (devserver.js): stato dell'album da GET /state.json, payload delle foto scaricati a
 * richiesta, pagina di prova aperta da `pebble emu-app-config`. Design: docs/design/galleria.md §5.1. */
var sync = require('./sync');
var Album = require('./album');
var dev = require('./devserver');
var b64 = require('./b64');

var DEV = (typeof Pebble !== 'undefined' && Pebble.platform === 'pypkjs');

var album = null;
var scenario = 'photo';               /* solo dev: guasti iniettati nel motore (state.hooks.scenario), one-shot */
var scenarioFired = false;
var chunkNo = 0;
var devOpenMs = null;                 /* solo dev: HELLO.OPEN_MS finto (state.hooks.open_ms, --open-ms); null = valore vero */
var devLang = null;                   /* solo dev: lingua automatica forzata (state.hooks.lang, --lang); null = quella dell'orologio */

/* Ripresa automatica (S5b, F9): una sync finita con errori viene ritentata con un backoff lungo —
 * ogni tentativo è solo JS_READY → HELLO → diff, quindi costa nulla se non c'è niente da fare.
 * Tre classi di esito (retryClass):
 *  - 'link' — summary.error in TRANSIENT (telefono scollegato a metà, orologio muto, watchdog):
 *    retry SENZA tetto = ripresa alla riconnessione, voluta (un JS_READY per tentativo);
 *  - 'photo' — esiti per foto / impostazioni / ordine / aspetti (AF: summary.looks) / eliminazione con un codice non in PERMANENT
 *    (STORAGE_ERR, CRC_ERR, BUSY, 'load: …', …; SEQ_ERR non è mai un esito: il motore riprende da
 *    solo): al più RETRY_PHOTO_MAX retry consecutivi di questa classe (photoRetries), poi si rinuncia
 *    fino al prossimo HELLO spontaneo (ready, riconnessione, Save della pagina);
 *  - 'permanent' — summary.error non transitorio (NOT_SUPPORTED, …) o solo codici PERMANENT:
 *    nessun retry automatico.
 * retryCount (gradino del backoff) cresce a ogni scheduleRetry e si azzera in cancelRetry (sync
 * riuscita, rinuncia, errore permanente); photoRetries conta solo i retry di classe 'photo' e si
 * azzera anche a ogni esito 'link', così una foto trova sempre i suoi RETRY_PHOTO_MAX tentativi anche
 * dopo una lunga disconnessione (revisione 29/08). */
var RETRY_MS = [30000, 60000, 120000, 300000, 600000];
var TRANSIENT = { 'send failed': true, 'watchdog': true };                        /* classe 'link': senza tetto */
var PERMANENT = { 'NOT_SUPPORTED': true, 'BAD_FORMAT': true, 'NO_SPACE': true };   /* mai ritentare */
var RETRY_PHOTO_MAX = 3;
var retryCount = 0;
var photoRetries = 0;   /* retry consecutivi di classe 'photo' (tetto RETRY_PHOTO_MAX) */
var retryTimer = null;

function scheduleRetry(why) {
  var ms = RETRY_MS[Math.min(retryCount, RETRY_MS.length - 1)];
  retryCount++;
  if (retryTimer) { clearTimeout(retryTimer); }
  log('[sync] ' + why + ': nuovo tentativo fra ' + (ms / 1000) + ' s (' + retryCount + ')');
  retryTimer = setTimeout(function () { retryTimer = null; sync.resync(); }, ms);
}

function cancelRetry() {
  if (retryTimer) { clearTimeout(retryTimer); retryTimer = null; }
  retryCount = 0;
  photoRetries = 0;
}

/* Esito fallito = codice ≠ 'OK'; 'send failed' è un guasto di collegamento (classe 'link', vedi retryClass). */
function isFailCode(c) { return typeof c === 'string' && c !== 'OK' && c !== 'send failed'; }

/* '<slot>:<code>' → '<code>' (il codice può contenere ':', es. 'load: …'). */
function codeOf(item) { var s = String(item), i = s.indexOf(':'); return (i < 0) ? s : s.slice(i + 1); }

/* Esiti falliti di una sync: [{label, code}] con label '<slot>:<code>' per le foto
 * (summary.photoCodes), 'settings:<code>', 'order:<code>', 'looks:<code>' (AF), 'delete:<slot>:<code>'. */
function failedOutcomes(summary) {
  var out = [], codes = summary.photoCodes || [], dels = summary.deletes || [], i, c;
  for (i = 0; i < codes.length; i++) {
    c = codeOf(codes[i]);
    if (isFailCode(c)) { out.push({ label: String(codes[i]), code: c }); }
  }
  if (isFailCode(summary.settings)) { out.push({ label: 'settings:' + summary.settings, code: summary.settings }); }
  if (isFailCode(summary.order)) { out.push({ label: 'order:' + summary.order, code: summary.order }); }
  if (isFailCode(summary.looks)) { out.push({ label: 'looks:' + summary.looks, code: summary.looks }); }
  for (i = 0; i < dels.length; i++) {
    c = codeOf(dels[i]);
    if (isFailCode(c)) { out.push({ label: 'delete:' + dels[i], code: c }); }
  }
  return out;
}

function labelsOf(items) {
  var a = [], i;
  for (i = 0; i < items.length; i++) { a.push(items[i].label); }
  return a.join(',');
}

/* 'link' | 'photo' | 'permanent' | 'none' (vedi sopra). */
function retryClass(summary) {
  var items, i, retryable = false, codes = summary.photoCodes || [];
  if (summary.error) { return TRANSIENT[summary.error] ? 'link' : 'permanent'; }
  /* difesa: sync.js chiude la sync (abortSync → summary.error) su un invio fallito; se mai un
   * 'send failed' arrivasse come esito di una foto, resta un guasto di collegamento */
  for (i = 0; i < codes.length; i++) { if (codeOf(codes[i]) === 'send failed') { return 'link'; } }
  items = failedOutcomes(summary);
  if (!items.length) { return 'none'; }
  for (i = 0; i < items.length; i++) { if (!PERMANENT[items[i].code]) { retryable = true; } }
  return retryable ? 'photo' : 'permanent';
}

function log(m) { console.log(m); }

/* localStorage se c'è e funziona (WebView Android, JSCore iOS, pypkjs: persistente), altrimenti
 * un oggetto in memoria (l'album vive fino alla chiusura del PKJS: meglio di un crash).
 *
 * pypkjs (S5b, F11): il suo localStorage è un dbm.dumb di CPython, che aggiorna l'indice su disco
 * (.dir) solo in _commit() (chiusura pulita = `pebble install`, e __delitem__) e in _addkey (chiave
 * NUOVA); la riscrittura in place di un valore esistente resta solo in memoria → con `pebble kill`
 * (SIGTERM; `--force` = SIGKILL: nessuno dei due chiude il dbm.dumb, pypkjs non gestisce SIGTERM)
 * l'indice punta alla versione vecchia e il JSON riletto è troncato (album azzerato).
 * Un padding a lunghezza fissa in unità UTF-16 non garantisce lo stesso numero di blocchi da 512 B
 * (il file è UTF-8: 'città' e i multipli attraversati cambiano il conto), quindi in modalità dev
 * ogni scrittura è removeItem + setItem: durabile per qualsiasi lunghezza/charset, al costo di un
 * .dat che cresce (512 B per album, ~45 KB per payload; `pebble wipe` azzera). I valori già paddati
 * su disco si rileggono (JSON.parse e b64.decode ignorano gli spazi) e vengono sostituiti nudi alla
 * prima riscrittura. Sul telefono (SharedPreferences / NSUserDefaults) nulla cambia. */
function safeStorage() {
  var probe = 'galleria.v1.probe';
  try {
    if (typeof localStorage !== 'undefined' && localStorage) {
      localStorage.setItem(probe, '1');
      localStorage.removeItem(probe);
      return {
        getItem: function (k) { var v = localStorage.getItem(k); return (v === undefined) ? null : v; },
        setItem: function (k, v) {
          if (!DEV) { localStorage.setItem(k, v); return; }
          /* dev: removeItem + setItem (vedi sopra); se setItem lancia il valore vecchio è già stato
           * tolto → lo si rimette, così il rollback di album.js (F8) rilegge l'album di prima */
          var old = localStorage.getItem(k);
          localStorage.removeItem(k);
          try { localStorage.setItem(k, v); }
          catch (e) {
            if (old !== null && old !== undefined) { try { localStorage.setItem(k, old); } catch (e2) { /* niente */ } }
            throw e;
          }
        },
        removeItem: function (k) { localStorage.removeItem(k); }
      };
    }
  } catch (e) {
    log('[album] localStorage non disponibile (' + e + '): album solo in memoria');
  }
  var mem = {};
  return {
    getItem: function (k) { return Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null; },
    setItem: function (k, v) { mem[k] = String(v); },
    removeItem: function (k) { delete mem[k]; }
  };
}

/* Lo storage e' UNO per runtime: album e galleria.v1.cfg (D180) devono finire nello stesso posto
 * anche quando safeStorage() ripiega sull'oggetto in memoria. */
var store = null;
function storage() {
  if (!store) { store = safeStorage(); }
  return store;
}

/* L'album nasce al primo evento che lo usa: 'ready', showConfiguration o webviewclosed (che in un
 * runtime ricreato a pagina aperta puo' arrivare prima del 'ready': D180). */
function ensureAlbum() {
  if (!album) { album = new Album(storage(), log); }
}

/* ---- guasti di prova (solo dev; gli stessi scenari della fixture di S5a) ---- */
var hooks = {
  beforeData: function (photo, offset, n) {
    if (!DEV || scenarioFired) { return undefined; }
    chunkNo++;
    if (scenario === 'seq' && chunkNo === 2) { scenarioFired = true; return 'skip'; }
    if (scenario === 'dup' && chunkNo === 1) { scenarioFired = true; return 'dup'; }
    if (scenario === 'interrupt' && chunkNo === 3) { scenarioFired = true; return 'stop'; }
    return undefined;
  }
};

var provider = {
  plan: function (hello) {
    /* v1.9 (perf 04/09): in emulatore l'apertura del file persist è quasi istantanea, quindi l'avviso
     * di avvio lento della config page non si vedrebbe mai: `--open-ms N` del dev server lo forza.
     * La sostituzione è loggata QUI, dove avviene (F45): il log '[sync] HELLO … open=' di sync.js
     * è scritto PRIMA di provider.plan e riporta — giustamente — il valore vero dell'orologio,
     * quindi senza questa riga il run.log e la config page si contraddirebbero. (`DEV &&` e' ridondante:
     * devOpenMs viene scritto solo da applyDevState, che gira solo in DEV; resta come cintura.) */
    if (DEV && devOpenMs !== null && hello) {
      log('[dev] HELLO.OPEN_MS forzato a ' + devOpenMs + ' ms (orologio: ' +
          ((hello.openMs === null || hello.openMs === undefined) ? 'ignoto' : hello.openMs + ' ms') + ')');
      hello.openMs = devOpenMs;
    }
    var p = album.plan(hello);
    chunkNo = 0;
    if (DEV && scenario === 'crc' && !scenarioFired && p.photos.length) {
      /* CRC dichiarato sbagliato → l'orologio risponde CRC_ERR. Alterato DOPO il caricamento: la verifica
       * locale di load() usa il CRC vero, altrimenti scarterebbe il payload prima di ogni invio. */
      scenarioFired = true;
      (function (ph) {
        var orig = ph.load;
        ph.load = function (cb) {
          orig(function (err, bytes) {
            if (!err) { ph.crc = (ph.crc ^ 0x5A5A5A5A) >>> 0; log('[dev] scenario crc: CRC della foto slot ' + ph.slot + ' alterato'); }
            cb(err, bytes);
          });
        };
      })(p.photos[0]);
    }
    return p;
  },
  onPhotoResult: function (photo, ok, code) { album.onPhotoResult(photo, ok, code); },
  /* orologio irraggiungibile all'avvio, o HELLO mai arrivato dopo i rinvii di JS_READY (F5) */
  onReadyFailed: function (why) { scheduleRetry(why || 'JS_READY non consegnato'); },
  onDone: function (summary) {
    var cls, items, labels;
    album.onDone(summary);
    log('[album] ' + album.summary());
    if (!summary) { return; }
    cls = retryClass(summary);
    if (cls === 'link') {
      photoRetries = 0;
      scheduleRetry('sync con errori (' + (summary.error || 'send failed') + ')');
      return;
    }
    items = failedOutcomes(summary);
    labels = labelsOf(items);
    if (cls === 'photo' && photoRetries < RETRY_PHOTO_MAX) {
      photoRetries++;
      scheduleRetry('sync con errori (' + labels + ')');
    } else if (cls === 'photo') {
      log('[sync] ' + items.length + ' esiti falliti dopo ' + photoRetries + ' tentativi (' + labels + '): rinuncio fino al prossimo HELLO');
      cancelRetry();
    } else if (cls === 'permanent') {
      log('[sync] errore permanente (' + (summary.error || labels) + '): nessun nuovo tentativo automatico');
      cancelRetry();
    } else {
      cancelRetry();
    }
  }
};

/* ---- payload (config page / dev server) ---- */

/* S18/D174: `page` c'e' solo per un payload chiuso dalla pagina (webviewclosed); al 'ready' del dev
 * server manca. page.shown = le impostazioni che la pagina mostrava, per la fusione a tre vie di
 * album.applyPayload; page.noWatch = la pagina era partita senza lo snapshot di un HELLO: le foto
 * aggiunte vanno negli slot alti (album._highSlots) anche se l'HELLO e' arrivato nel frattempo. */
function applyPayload(payload, full, page) {
  var r = album.applyPayload(payload, { full: full, allowUrl: DEV, shown: page ? page.shown : undefined,
                                        highSlots: !!page, noWatch: !!(page && page.noWatch) });
  log('[album] payload ' + (full ? 'completo' : 'delta') + ': ' + (r.ok ? 'ok' : 'ERRORE') +
      ', cambiato ' + r.changed + ', nuove [' + r.added.join(',') + '] aggiornate [' + r.updated.join(',') +
      '] eliminate [' + r.deleted.join(',') + ']' + (r.errors.length ? ' errori: ' + r.errors.join('; ') : ''));
  log('[album] ' + album.summary());
  return r;
}

/* Stato dal dev server: completo solo se lo dichiara (full: true, come /state.json e /save.json
 * oggi); un payload delta (S6) non va applicato come stato completo (F10). */
function applyDevState(state, page) {
  var om, next, lg, nextLang;
  if (state && state.hooks && typeof state.hooks.scenario === 'string') {
    scenario = state.hooks.scenario;
    if (scenario !== 'photo' && scenario !== 'none') { log('[dev] scenario di guasto "' + scenario + '"'); }
  }
  /* HELLO.OPEN_MS finto: ramo COMPLETO (F45). Ogni stato del dev server (/state.json, /save.json,
   * relay) porta `hooks`, ma `open_ms` solo con --open-ms: uno stato con `hooks` e SENZA l'hook
   * (dev server riavviato senza il flag per la controprova "l'avviso sparisce") deve AZZERARE il
   * valore forzato, altrimenti l'HELLO resterebbe falsificato fino al riavvio del PKJS. Uno stato
   * senza `hooks` del tutto (altra origine) non tocca l'hook, come per `scenario`. */
  if (state && state.hooks) {
    om = state.hooks.open_ms;
    next = (typeof om === 'number' && isFinite(om) && om >= 0) ? (om & 0xFFFF) : null;
    if (om !== undefined && om !== null && next === null) { log('[dev] hook open_ms non valido (' + om + '): ignorato'); }
    if (next !== devOpenMs) {
      log(next === null ? '[dev] hook open_ms rimosso: HELLO.OPEN_MS torna quello dell\'orologio'
                        : '[dev] hook open_ms: HELLO.OPEN_MS forzato a ' + next + ' ms (avviso di avvio lento)');
    }
    devOpenMs = next;
  }
  /* Lingua automatica finta (S10/D33, --lang): stessa regola dell'hook open_ms — uno stato con
   * `hooks` e SENZA `lang` AZZERA l'hook (dev server riavviato senza il flag), uno stato senza
   * `hooks` del tutto non lo tocca. Serve a vedere la config page in una delle sei lingue (D39)
   * senza cambiare la lingua dell'orologio (in emulatore non e' nemmeno cambiabile: en_US fisso). */
  if (state && state.hooks) {
    lg = state.hooks.lang;
    nextLang = (typeof lg === 'string' && LANGS[lg] === 1) ? lg : null;
    if (lg !== undefined && lg !== null && nextLang === null) { log('[dev] hook lang non valido (' + ascii8(lg) + '): ignorato'); }
    if (nextLang !== devLang) {
      log(nextLang === null ? '[dev] hook lang rimosso: lingua automatica dall\'orologio'
                            : '[dev] hook lang: lingua automatica forzata a ' + nextLang);
    }
    devLang = nextLang;
  }
  return applyPayload(state, !!(state && state.full === true), page);
}

/* Album non salvato e modifiche annullate (album.js, F8): l'orologio ha già ciò che c'è su disco. */
function rolledBack(r) { return r.ok === false && r.changed === false; }

function parseResponse(r) {
  var text = r, payload;
  if (typeof text !== 'string' || text.length === 0) { return null; }
  try {
    if (text.charAt(0) !== '{') { text = decodeURIComponent(text); }
    payload = JSON.parse(text);
  } catch (e) {
    log('[config] risposta della pagina non valida (' + e + '): ignorata');
    return null;
  }
  return (payload && typeof payload === 'object') ? payload : null;
}

/* ---- eventi Pebble ---- */

/* start() la prima volta; a un secondo 'ready' nello stesso runtime (riconnessione sull'app
 * Android) il motore è già avviato → resync() (nuovo JS_READY → HELLO → diff). */
function startOrResync() {
  if (!sync.start({ provider: provider, log: log, hooks: hooks })) {
    log('[sync] motore gia\' avviato: resync');   /* F-S8-2: solo ASCII nei log (l'app taglia i byte accentati) */
    sync.resync();
  }
}

Pebble.addEventListener('ready', function () {
  ensureAlbum();
  log('[album] pronto (' + (DEV ? 'dev server ' + dev.base : 'telefono') + '): ' + album.summary());
  if (!DEV) {
    startOrResync();
    return;
  }
  album.setLoader(function (slot, fmt, cb) { dev.fetchPhotoB64(slot, fmt, cb); });
  dev.fetchState(function (err, state) {
    if (err) {
      log('[dev] dev server non raggiungibile (' + err + '): parto con l\'album locale');
    } else {
      applyDevState(state);
    }
    startOrResync();
  });
});

/* ---- config page (S6, docs/design/galleria-s6-config-page.md §2 e §10) ----
 * Lo stato (album.state() + piattaforma/formato/tetto) viaggia nell'HASH dell'URL come base64url
 * dei byte UTF-8 del JSON: identico sul telefono (data: URL con la pagina inlinata da config_page.js)
 * e in emulatore (pagina servita dal dev server; `pebble emu-app-config` aggiunge ?return_to=
 * prima dell'hash). La pagina produce sempre e solo il formato dell'orologio collegato (fmt; per un
 * Pebble Round 2 ancora il raw6 del Time 2, fino al blocco 4: vedi pageFmt).
 * S12/D44: sul telefono la PAGINA viaggia in base64 standard (`;base64,`) invece del
 * percent-encoding — 1,333 caratteri per byte invece di 1,659 — e l'hash resta base64url.
 * Ripiego, se una WebView non aprisse la forma base64: rimettere questa riga sola
 *   url = 'data:text/html;charset=utf-8,' + encodeURIComponent(CONFIG_HTML) + '#' + hash; */
var CONFIG_HTML = null;   /* require pigro: config_page.js è una stringa da ~60 KB generata da tools/build_config_page.py */

function watchPlatform() {
  var info = null;
  try { info = (typeof Pebble.getActiveWatchInfo === 'function') ? Pebble.getActiveWatchInfo() : null; }
  catch (e) { info = null; }                         /* app vecchia o orologio non collegato */
  return (info && typeof info.platform === 'string') ? info.platform : 'unknown';
}

/* ---- lingua (S10, D33; S11/D39: + es, pt) ----
 * La lingua "automatica" della pagina e' quella dell'OROLOGIO (getActiveWatchInfo().language,
 * p.es. 'it_IT'): coincide con quella di notifiche e calendario ed e' l'unica che il PKJS
 * conosce su iOS, dove `navigator` non esiste (in pypkjs vale sempre 'en-GB'). Ripieghi, in
 * ordine: navigator.language se il runtime ce l'ha, poi 'en'. In DEV l'hook `lang` del dev
 * server (--lang) vince su tutto: prova la pagina nelle sei lingue senza toccare l'orologio.
 * Le sei lingue della pagina; le altre (ru, nl...) ricadono su 'en' (l'orologio, in auto,
 * continua a usare strftime e quindi il suo language pack: D33). L'ordine e' quello di
 * GalSettings.lang 1..6 (D39: es e pt in coda) ed e' lo stesso di page_core.js LANGS e degli
 * array di i18n.js: build_config_page.py controlla che le tre liste coincidano. */
var LANG_ORDER = ['en', 'it', 'de', 'fr', 'es', 'pt'];   /* ordine fisso nello stato della pagina (unica copia) */
var LANGS = (function () {                                /* insieme derivato: revisione S11 (R-JS), niente quarta copia */
  var m = {}, i;
  for (i = 0; i < LANG_ORDER.length; i++) { m[LANG_ORDER[i]] = 1; }
  return m;
}());

/* '<xx>' dai primi due caratteri del locale ('it_IT', 'de-CH' -> 'it', 'de'), null se non e' una
 * delle sei lingue della pagina. */
function langOf(loc) {
  var xx = (typeof loc === 'string') ? loc.slice(0, 2).toLowerCase() : '';
  return (LANGS[xx] === 1) ? xx : null;
}

/* Testo di un log ridotto ad ASCII stampabile e a 8 caratteri (F-S8-2: l'app inoltra i byte UTF-8
 * contando i caratteri; una riga con un accento fa cadere `pebble logs`). */
function ascii8(v) { return String(v).replace(/[^\x20-\x7E]/g, '?').slice(0, 8); }

/* Lingua dell'orologio collegato: 'it_IT', 'en_GB', ... oppure null (app vecchia, orologio
 * scollegato, campo assente). Accanto a watchPlatform(), stesso trattamento degli errori. */
function watchLanguage() {
  var info = null;
  try { info = (typeof Pebble.getActiveWatchInfo === 'function') ? Pebble.getActiveWatchInfo() : null; }
  catch (e) { info = null; }                         /* app vecchia o orologio non collegato */
  return (info && typeof info.language === 'string' && info.language) ? info.language : null;
}

/* Codice della lingua automatica ('en'|'it'|'de'|'fr'|'es'|'pt') + una riga di log che dice DA DOVE viene. */
function langAuto() {
  var loc = watchLanguage(), code = langOf(loc), nav = null, navCode;
  if (DEV && devLang) { log('[config] lang auto=' + devLang + ' (hook dev)'); return devLang; }
  if (code) { log('[config] lang auto=' + code + ' (watch ' + ascii8(loc) + ')'); return code; }
  if (typeof navigator !== 'undefined' && navigator && typeof navigator.language === 'string') { nav = navigator.language; }
  navCode = langOf(nav);
  if (navCode) { log('[config] lang auto=' + navCode + ' (navigator ' + ascii8(nav) + ')'); return navCode; }
  log('[config] lang auto=en (default, watch ' + (loc === null ? 'assente' : ascii8(loc)) + ')');
  return 'en';
}

/* Dizionari della pagina (S10/D35): require PIGRO di ./i18n (generato da tools/build_i18n.py,
 * come config_page.js), tutte e sei le lingue perche' il select della pagina cambi lingua
 * senza tornare al PKJS. Modulo assente o malformato -> null: la pagina resta in inglese minimo
 * invece di non aprirsi. I testi hanno accenti: non finiscono MAI in un log (F-S8-2). */
var I18N = null;
var i18nTried = false;

function i18nDicts() {
  var m = null, out = {}, i, code, n = -1, v;
  if (i18nTried) { return I18N; }
  i18nTried = true;
  try { m = require('./i18n'); }
  catch (e) {
    log('[config] i18n.js mancante (' + e + '): eseguire tools/build_i18n.py');
    return null;
  }
  for (i = 0; i < LANG_ORDER.length; i++) {
    code = LANG_ORDER[i];
    v = m ? m[code] : null;
    if (Object.prototype.toString.call(v) !== '[object Array]' || v.length === 0 || (n >= 0 && v.length !== n)) {
      log('[config] i18n.js malformato (' + code + '): pagina senza dizionari');
      return null;
    }
    n = v.length;
    out[code] = v;
  }
  I18N = out;
  return I18N;
}

/* ---- maschere delle cifre per l'anteprima (S12, D45) ----
 * `src/pkjs/digit_masks.js` (generato da `tools/gen_digits.py --masks-js`) porta, per piattaforma,
 * font e taglia, la maschera a 1 bit del solo RIEMPIMENTO di ogni glifo (anello e ombra la pagina
 * li ricostruisce). Alla pagina servono soltanto la piattaforma COLLEGATA e i glifi dell'ora
 * campione: tutto il resto sarebbe peso morto nell'URL. I font restano TUTTI, e cosi' le due
 * taglie, perche' l'anteprima si ridisegna al volo quando si cambia font o layout senza tornare
 * al PKJS. Nella taglia B il ':' non c'e' (la strip B non lo ha: --no-colon-b), e i glifi assenti
 * o di larghezza 0 vengono saltati.
 * Il modulo e' il pezzo piu' grosso del PKJS dopo la pagina: require PIGRO come config_page.js e
 * i18n.js, e se manca (build senza --masks-js) `masks` vale null e la pagina mostra la sola foto
 * invece di non aprirsi. Niente accenti nei log (F-S8-2). */
var PREVIEW_TIME = '12:34';                       /* ora campione dell'anteprima (D46) */
var MASKS = null;
var masksTried = false;

function masksModule() {
  var m = null;
  if (masksTried) { return MASKS; }
  masksTried = true;
  try { m = require('./digit_masks'); }
  catch (e) {
    log('[config] digit_masks.js mancante (' + e + '): anteprima senza cifre');
    return null;
  }
  if (!m || typeof m !== 'object' || m.v !== 1) {
    log('[config] digit_masks.js malformato: anteprima senza cifre');
    return null;
  }
  MASKS = m;
  return MASKS;
}

/* Sottoinsieme del modulo per l'hash: { v, <piattaforma>: { <font>: { a|b: { …metriche, glyphs } } } }.
 * `fmt` = quello di pageFmt: con un Round 2 (gabbro) e' 1, quindi maschere emery, fino al blocco 4. */
function previewMasks(fmt) {
  var m = masksModule(), plat = (fmt === 2) ? 'flint' : 'emery', src, dst, out;
  var fonts = 0, glyphs = 0, widths = 0, bits = 0, fname, sname, font, size, sz, g, ch, i, k;
  var sub, sizes;
  if (!m) { return null; }
  src = m[plat];
  if (!src || typeof src !== 'object') {
    log('[config] digit_masks.js senza la piattaforma ' + plat + ': anteprima senza cifre');
    return null;
  }
  dst = {};
  for (fname in src) {
    if (!Object.prototype.hasOwnProperty.call(src, fname)) { continue; }
    font = src[fname];
    if (!font || typeof font !== 'object') { continue; }
    sub = {};
    sizes = 0;
    for (sname in font) {
      if (!Object.prototype.hasOwnProperty.call(font, sname)) { continue; }
      size = font[sname];
      if (!size || typeof size !== 'object') { continue; }
      sz = {};
      for (k in size) {                            /* metriche (strip_h, digit_h, ring, shadow, cell_w, …) */
        if (Object.prototype.hasOwnProperty.call(size, k) && k !== 'glyphs') { sz[k] = size[k]; }
      }
      sz.glyphs = {};
      for (i = 0; i < PREVIEW_TIME.length; i++) {
        ch = PREVIEW_TIME.charAt(i);
        if (Object.prototype.hasOwnProperty.call(sz.glyphs, ch)) { continue; }   /* gia' preso ('1' e '2' una volta sola) */
        if (sname === 'b' && ch === ':') { continue; }                           /* la strip B non ha il ':' */
        g = size.glyphs ? size.glyphs[ch] : null;
        if (!g || !g.w || typeof g.bits !== 'string') { continue; }
        sz.glyphs[ch] = { w: g.w, bits: g.bits };
        glyphs++;
        bits += g.bits.length;
      }
      /* Revisione S12 (V1): la griglia D25 (prv_grid_steps) usa il riempimento della cifra PIU' LARGA fra le 10,
       * non solo di quelle disegnate: le altre viaggiano con il solo `w` (niente bit: non si disegnano). */
      for (i = 0; i < 10; i++) {
        ch = String(i);
        if (Object.prototype.hasOwnProperty.call(sz.glyphs, ch)) { continue; }
        g = size.glyphs ? size.glyphs[ch] : null;
        if (!g || !g.w) { continue; }
        sz.glyphs[ch] = { w: g.w };
        widths++;
      }
      sub[sname] = sz;
      sizes++;
    }
    /* Revisione S12 (R-K): il sottoalbero si assegna, e si conta nel log, solo se il font ha
     * almeno una taglia valida: un font malformato non viaggia nell'hash come oggetto vuoto. */
    if (sizes > 0) {
      dst[fname] = sub;
      fonts++;
    }
  }
  out = { v: 1 };
  out[plat] = dst;
  log('[config] masks ' + plat + ': ' + fonts + ' font, ' + glyphs + ' glifi + ' + widths + ' larghezze, ' + bits + ' car. di bit');
  return out;
}

/* Formato della pagina: vince l'orologio COLLEGATO (revisione S6 #5: con due orologi lo snapshot
 * dell'ultimo HELLO puo' essere dell'altro); lo snapshot serve solo se la piattaforma non e' nota.
 * Pebble Round 2 (`gabbro`, formato nativo 3; S21): la pagina non lo conosce ancora, quindi fino al blocco 4 riceve 1,
 * come lo snapshot con formato 3 a orologio scollegato. Limite voluto: si apre con il ritaglio del Time 2 e le foto
 * aggiunte da li' (raw6) restano nell'album ma non vanno a quell'orologio. */
function pageFmt(platform, watch) {
  if (platform === 'flint') { return 2; }
  if (platform !== 'unknown') { return 1; }
  return (watch && (watch.format === 1 || watch.format === 2)) ? watch.format : 1;
}

/* Snapshot dell'HELLO per la pagina, senza `looks` (AF/D209): l'aspetto di ogni foto e' gia' deciso in
 * photos[k].look (album.pagePhotos) e la pagina non deve rifare il conto. Copia: lo snapshot vero non cambia. */
function pageWatch(watch) {
  var out = {}, k;
  if (!watch) { return null; }
  for (k in watch) { if (Object.prototype.hasOwnProperty.call(watch, k) && k !== 'looks') { out[k] = watch[k]; } }
  return out;
}

function configState() {
  var st, platform = watchPlatform(), fmt, mirrored;
  ensureAlbum();
  st = album.state();
  fmt = pageFmt(platform, st.watch);
  /* cap_kb: 900 (Android). Pebble.platform è il runtime ('pebble' sul telefono, 'pypkjs' in emulatore), NON
   * l'OS: iOS non è riconoscibile da qui (revisione S6 #4) → è la pagina ad abbassare il tetto a 200 KB
   * quando navigator.userAgent è iPhone/iPad/iPod. */
  /* lang_auto (S10/D33) = lingua della pagina quando settings.lang vale 0; i dizionari (D35) e
   * le maschere delle cifre (S12/D45) vanno IN CODA: sono i pezzi grossi dello stato e cosi'
   * l'inizio dell'hash resta leggibile. */
  /* S18/D174: la pagina usa settingsSet SOLO per la nota «l'orologio usa le sue impostazioni»
   * (page.js, settingsNote). Un telefono specchio (settingsSet falso) che mostra proprio le
   * impostazioni dell'orologio (CRC uguale a quello dell'ultimo HELLO) non ha niente da avvertire. */
  mirrored = !!st.watch && typeof st.watch.settingsCrc === 'number' &&
             Album.settingsCrc(st.settings) === (st.watch.settingsCrc & 0xFFFF);
  return { v: 1, platform: platform, fmt: fmt, cap_kb: 900, dev: DEV, lang_auto: langAuto(),
           settings: st.settings, settingsSet: st.settingsSet || mirrored, photos: album.pagePhotos(), order: st.order,
           deleted: st.deleted, watch: pageWatch(st.watch), preview_time: PREVIEW_TIME,
           masks: previewMasks(fmt), i18n: i18nDicts() };
}

var cfgOpenedAt = 0;                                /* S8: ms fra Pebble.openURL e webviewclosed (tempo nella pagina) */
/* S18/D174+D178: le impostazioni che la pagina MOSTRA dall'ultima apertura, per la fusione a tre
 * vie di webviewclosed; null = nessuna pagina aperta da QUESTO runtime.
 * cfgNoWatch = quella pagina e' partita senza snapshot dell'orologio (ha scelto gli slot alla cieca).
 * D180: scegliere una foto manda l'app in secondo piano e il runtime del PKJS puo' essere ricreato a
 * pagina aperta, quindi i due valori hanno una copia in localStorage, CFG_KEY = {"shown": {...},
 * "noWatch": bool}: scritta in showConfiguration, tolta a ogni webviewclosed, letta solo li' e solo se
 * la memoria e' vuota; mai toccata da HELLO e sync. Uno storage che lancia costa una riga di log. */
var CFG_KEY = 'galleria.v1.cfg';
var cfgShown = null;
var cfgNoWatch = false;

/* Eccezione dello storage per un log: solo ASCII (F-S8-2; su iOS il testo puo' essere tradotto) e corta. */
function errText(e) { return String(e).replace(/[^\x20-\x7E]/g, '?').slice(0, 40); }

function cfgForget() {
  try { storage().removeItem(CFG_KEY); }
  catch (e) { log('[config] ' + CFG_KEY + ' non tolta (' + errText(e) + ')'); }
}

/* Da chiamare dopo cfgForget(): se la scrittura fallisce non deve restare la copia di un'apertura
 * precedente (il setItem di safeStorage in dev rimette il valore vecchio, che qui non c'e' piu'). */
function cfgRemember() {
  try { storage().setItem(CFG_KEY, JSON.stringify({ shown: cfgShown, noWatch: cfgNoWatch })); }
  catch (e) { log('[config] ' + CFG_KEY + ' non scritta (' + errText(e) + '): solo in memoria'); }
}

/* {shown, noWatch} dalla copia su disco, o null se manca o non ha la forma attesa. */
function cfgRecall() {
  var raw = null, o = null;
  try { raw = storage().getItem(CFG_KEY); }
  catch (e) { log('[config] ' + CFG_KEY + ' non letta (' + errText(e) + ')'); }
  if (raw === null || raw === undefined) { return null; }
  try { o = JSON.parse(raw); } catch (e2) { o = null; }
  if (!o || typeof o !== 'object' || !o.shown || Object.prototype.toString.call(o.shown) !== '[object Object]' ||
      typeof o.noWatch !== 'boolean') {
    log('[config] ' + CFG_KEY + ' non valida: ignorata');
    return null;
  }
  return { shown: Album.normalizeSettings(o.shown), noWatch: o.noWatch };
}

Pebble.addEventListener('showConfiguration', function () {
  var hash = '', url, cs = null;
  cfgShown = null;
  cfgNoWatch = false;
  cfgForget();                                      /* D180: anche se lo stato qui sotto non si costruisce */
  try {
    cs = configState();
    cfgShown = Album.pageShownSettings(cs.settings, cs.fmt);   /* D178: come la pagina le mostra, non come le riceve */
    cfgNoWatch = !cs.watch;
    cfgRemember();
    hash = b64.encodeUtf8(JSON.stringify(cs));
  }
  catch (e) { log('[config] stato non serializzabile (' + e + '): pagina senza stato'); }
  if (DEV) {
    url = dev.base + '/config.html#' + hash;
    log('[config] apro ' + dev.base + '/config.html (stato: ' + hash.length + ' car.)');
  } else {
    if (CONFIG_HTML === null) {
      try { CONFIG_HTML = require('./config_page'); }
      catch (e) {                                     /* solo host/test: nel .pbw il modulo generato c'è sempre */
        log('[config] config_page.js mancante (' + e + '): eseguire tools/build_config_page.py');
        CONFIG_HTML = '<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Galleria</title>' +
                      '<p>Pagina di configurazione non inclusa nel pacchetto (config_page.js mancante).</p><p><a href="pebblejs://close#">Chiudi</a></p>';
      }
    }
    url = 'data:text/html;charset=utf-8;base64,' + b64.encodeUtf8Std(CONFIG_HTML) + '#' + hash;
    log('[config] apro la pagina (URL ' + url.length + ' car., stato ' + hash.length + ')');
  }
  cfgOpenedAt = new Date().getTime();
  Pebble.openURL(url);
});

Pebble.addEventListener('webviewclosed', function (e) {
  var payload = parseResponse(e && e.response), r, t0,
      page = cfgShown ? { shown: cfgShown, noWatch: cfgNoWatch } : cfgRecall();
  log('[config] pagina chiusa: risposta di ' + ((e && typeof e.response === 'string') ? e.response.length : 0) + ' car.' +
      (cfgOpenedAt ? ' dopo ' + (new Date().getTime() - cfgOpenedAt) + ' ms' : ''));
  cfgOpenedAt = 0;
  cfgShown = null;
  cfgNoWatch = false;
  cfgForget();                                      /* sempre: anche risposta vuota, non valida o token dev rifiutato */
  if (!payload) { log('[config] pagina chiusa senza modifiche'); return; }
  ensureAlbum();                                    /* runtime ricreato e 'ready' non ancora arrivato: la sync parte da li' */
  /* ne' memoria ne' copia (D180): ripiego sulle correnti, ma come la pagina le mostra (D178) */
  if (!page) {
    page = { shown: Album.pageShownSettings(album.data.settings, pageFmt(watchPlatform(), album.data.watch)), noWatch: false };
  }
  if (payload.dev) {
    if (!DEV) { log('[config] token dev fuori dall\'emulatore: ignorato'); return; }
    log('[dev] salvataggio seq ' + payload.seq + ': rileggo lo stato');
    dev.fetchSave(function (err, state) {
      if (err) { log('[dev] /save.json non raggiungibile: ' + err); return; }
      if (rolledBack(applyDevState(state, page))) { log('[config] modifiche annullate: nessuna sync'); return; }
      sync.resync();
    });
    return;
  }
  if (payload.v !== 1) { log('[config] payload v' + payload.v + ' non supportato'); return; }
  t0 = new Date().getTime();
  r = applyPayload(payload, false, page);
  log('[config] payload applicato in ' + (new Date().getTime() - t0) + ' ms');   /* S8: costo del localStorage del telefono */
  if (rolledBack(r)) { log('[config] modifiche annullate: nessuna sync'); return; }
  sync.resync();
});
