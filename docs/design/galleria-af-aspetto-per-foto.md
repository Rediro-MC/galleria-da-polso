# Galleria — AF: aspetto dell'ora foto per foto (specifica e contratti)

> **Stato: specifica dell'orchestratore, 25/12/2026, versione 2** (dopo sei lenti di scettici Opus con verificatore: 49 rilievi,
> 48 confermati in tutto o in parte, nessuno bloccante; che cosa è cambiato è in §8). Sessione «AF», fuori dal piano S19
> (costruita prima del blocco 2, S21). → **26/12/2026**: è la versione **1.3.0** (D222), su GitHub e non ancora nello store. Esito in §9.
> → **26/12/2026 (S22)**: la 1.3.0 **non esce da sola**. L'utente: «uscirà tutto in un blocco solo la 1.4.0» (**D247**). Chi usa lo store
> riceverà l'aspetto per foto con la **1.4.0**, insieme al Pebble Round 2.
> Richiesta dell'utente (25/12/2026): «…sembra che abbiamo perso la possibilità di avere l'aspetto dell'ora personalizzato foto
> per foto: ora "disposizione", "font", "Stile cifre" e "colore ora" sono gli stessi su tutte le foto (…automatico funzionerebbe
> anche… ma anche lui non permette di avere una scelta specifica foto per foto)».
> Mappe di partenza (fuori dal repo): `~/galleria-gate/aspetto-foto-2026-12-25/wf/*.md`.

## 0. Premessa accertata

**Non è una regressione.** Un aspetto dell'ora per singola foto non è mai esistito: `GalSlotMeta` è uguale dal primo commit a
`v1.2.0`, il payload della pagina ha sempre avuto un solo `settings`, nessun documento lo progetta o lo promette (due agenti,
codice per tag e documenti/archivi; rapporti `storia_codice.md`, `storia_documenti.md`). Da foto a foto oggi cambiano solo il
bianco/nero automatico e il bordo di contrasto automatico. L'osservazione dell'utente resta giusta: le quattro voci valgono per
tutte le foto e la pagina non lo dice. Causa probabile dell'impressione (dedotta): con l'editor aperto l'anteprima mostra quella
foto con le tendine correnti, quindi sembra di scegliere «per quella foto». **Si costruisce come funzione nuova.**

## 1. Decisioni (D205–D221 dell'orchestratore: l'utente può rovesciarle; D222 dell'utente)

| N. | Decisione |
|---|---|
| **D205** | Ogni foto può avere **le sue** Disposizione, Font, Stile cifre e Colore dell'ora. La scelta è **voce per voce**: ogni voce vale «come le altre» (= impostazione generale) finché non la si sceglie per quella foto. «Colore dell'ora: automatico» è una scelta valida per una foto. Il **Bordo di contrasto** resta generale. |
| **D206** | Formato unico dell'aspetto di una foto: **parola di 16 bit** `look`. Bit 0–1 `layout + 1`, bit 2–4 `font + 1`, bit 5–7 `digit_style + 1`, bit 8–10 `text_color + 1`; campo 0 = «come le altre»; bit 11–15 riservati, **devono essere 0**. `look == 0` = nessuna scelta. Valida se: riservati a 0, campo font ≤ 6, campo stile ≤ 4, campo colore ≤ 5 (il campo layout, 2 bit, è sempre valido). |
| **D207** | Persist: l'aspetto vive in `GalSlotMeta`, al posto dei 16 bit alti di `length` (`uint32_t length` → `uint16_t length` + `uint16_t look`): **il record resta di 234 B**, byte per byte compatibile (nei record di oggi quei bit sono 0 = «come le altre»), restano 22 B liberi. **Lo schema del record si ricalcola dal contenuto a ogni scrittura**: `manifest.schema` = 3 (`GAL_SCHEMA_LOOKS`) se almeno una parola è ≠ 0, altrimenti 2 (`GAL_SCHEMA`, che resta 2); **la chiave 0 resta sempre 2**. Chi non usa la funzione, o toglie l'ultimo aspetto, ha un file identico a quello della 1.2.0. Ritorno alla 1.2.0: record schema 2 → nessun effetto; record schema 3 → la 1.2.0 lo **ignora senza cancellarlo** (album vuoto in RAM, impostazioni di serie): se nel frattempo un telefono si collega rimanda le sue foto e, se ne ha di proprie, le impostazioni, e il record viene riscritto (perse le foto di un altro telefono, le impostazioni di un telefono «specchio» e gli aspetti, che il PKJS 1.2.0 toglie anche dal suo album); se si torna alla versione nuova prima di una sync, tutto è come prima. Da scrivere nel «Ritorno indietro» della release che porta la funzione. |
| **D208** | Protocollo (`SYNC_PROTO_VERSION` resta 1): 18ª messageKey **`LOOKS`** in coda; **`HELLO.LOOKS`** = 24 B (12 parole little endian, slot per slot; slot vuoto = 0), scritta dopo `SETTINGS` → outbox **177 B**. La presenza di `HELLO.LOOKS` è il segnale «questo orologio capisce gli aspetti». **Una foto nuova porta il suo aspetto nel `PHOTO_BEGIN`**: tupla `LOOKS` facoltativa di 2 B (assente = «come le altre»), tenuta con la foto in arrivo e scritta dal commit **nello stesso record** (mai l'aspetto della foto che stava prima nello slot, mai una finestra con la foto nuova e l'aspetto sbagliato). **`ALBUM_LOOKS` = MSG 13** (tabella intera, 24 B, risposta `STATUS`) serve alle foto **già sull'orologio** e parte **per primo**, prima di `SETTINGS`. `storage_clear_slot` azzera l'aspetto dello slot. |
| **D209** | Telefono: `photos[k].look` facoltativo = `[layout, font, digit_style, text_color]`, ogni voce −1 («come le altre») o il valore dell'impostazione. Tre stati: **assente** (questo telefono non ha mai deciso: la pagina mostra ciò che dice l'orologio, il telefono non lo impone), **esplicito** (anche tutto −1). `v` dell'album resta 1. Tabella di `ALBUM_LOOKS` = parola del telefono per le foto proprie con `look` esplicito che sono **già** sull'orologio con lo stesso CRC; **parola dell'HELLO** per tutto il resto (foto estranee, foto senza `look`, slot nel piano delle foto o delle eliminazioni: ci pensano commit e clear). Si manda solo se differisce dall'HELLO. Le impostazioni generali e i meccanismi di S18 (specchio, fusione a tre vie, `galleria.v1.cfg`) non cambiano. Due telefoni con la **stessa** foto e aspetti espliciti diversi: vince l'ultimo che si collega (come D134). |
| **D210** | Pagina: in «Aspetto dell'ora», sopra Disposizione, la riga **«Vale per»** con una tendina: «tutte le foto» (il valore all'apertura) e una voce per ogni foto propria con il formato di questo orologio, con accanto la miniatura della foto scelta. Con una foto scelta le quattro tendine mostrano le scelte di quella foto, con **«come le altre»** come prima voce. **Invariante: l'anteprima mostra sempre ciò che le tendine stanno cambiando** (foto scelta: quella foto, con i pixel veri se aggiunta in questa apertura, altrimenti solo le cifre sul fondo neutro con una didascalia onesta; «tutte le foto»: una foto senza voci proprie, o il fondo neutro). **Con l'editor di una foto aperto** la riga offre «tutte le foto» e «solo questa foto»: la scelta per la foto che si sta aggiungendo nasce lì e passa alla tessera. Un pulsante riporta la foto scelta a «come le altre» e, con «tutte le foto», tutte le foto insieme; una riga avvisa che le scelte fatte per una sola foto non cambiano con le generali; le tessere con un aspetto proprio hanno un segno. Le foto «estranee» (di un altro telefono) e quelle senza il formato di questo orologio non compaiono; senza foto adatte la riga non c'è. |
| **D211** | Orologio: il modello copia in RAM la parola `look` della foto **quando la carica** (durante una sync il manifest cambia sotto la foto a video); `ui_time.c` tiene l'aspetto **effettivo** (generali + scelte della foto) e lo usa al posto di `settings_get()` per le quattro voci. Ordine a ogni cambio foto: foto nel bitmap → aspetto effettivo → strip/modalità/fascia → posizioni → luma **a freddo** → palette → un solo ridisegno. Lo stesso ordine, con la luma a freddo, quando il telefono cambia disposizione o font **della foto a video** (è ciò che mostra l'anteprima e che la foto avrà al giro dopo); l'isteresi resta per Quick View e impostazioni generali. Passando da un layout A a «Ora grande» con la Quick View chiusa la strip A si scarica **prima** di caricare la B. Le foto demo usano le impostazioni generali. |
| **D212** | La pagina supera l'avviso soft di 86.016 B: accettato per questa funzione (tetto duro 98.304 B invariato); la soglia dell'avviso si decide a pagina misurata. |
| **D213** | Niente miniatura ingrandita dietro le cifre per le foto già salvate (resta D46, «anteprima onesta»): è una domanda per l'utente (§7). |
| **D214** | Hook di prova per l'emulatore: `GALLERIA_DEBUG_LOOK0` e `GALLERIA_DEBUG_LOOK1` (parole `look`), applicati dopo `GALLERIA_DEBUG_SEED` agli slot 0 e 1 con il percorso di scrittura vero. |
| **D215** | `package.json` non cambia versione in questa sessione; numero e data della release sono dell'utente. Nessun commit, push o publish senza richiesta. |
| **D216** | Non regressione: senza aspetti per foto l'orologio si comporta e disegna come la 1.2.0 e il file persist resta schema 2. Criterio: 72 scatti su 72 identici a `s20b`, più `m_emery`/`m_flint` (foto lette dall'album), più i `px` dei flussi F1, F2, F4, F5, F6, F7 uguali a `s20f`; nessuna riga `look:` e nessuna `storage: record schema 3`; nei log cambiano solo i numeri di heap, `sync: open(…/177)` e i numeri di riga dei sorgenti. |
| **D217** | Le soglie di memoria libera di D200 valevano per la 1.2.0: questa funzione costa circa 1,5 KB di statico più 31 B di outbox. Le soglie nuove si fissano **sulla misura** del gate, per piattaforma e disposizione, con una colonna in più per «Ora grande» **dopo** un layout A (lì restano allocati i 2.052 B della cache del servizio Health). Sono spie di regressione, non limiti di funzionamento. |
| **D218** | Residui accettati: (a) una strip che non si carica viene riprovata solo al prossimo cambio di aspetto, alla Quick View o al riavvio, come oggi; (b) se nello stesso Salva una foto torna «come le altre» e cambiano le generali, per la durata di un messaggio la foto a video usa le generali vecchie; (c) con il font generale LECO lo stile generale va a 0 (D21) e le foto che lo ereditano lo seguono; (d) una foto appena aggiunta che l'orologio ha **già** nello stesso slot (stessa immagine, e il telefono non lo sa: pagina aperta prima di un HELLO, o secondo telefono) tiene l'aspetto che ha sull'orologio: rendere esplicito «come le altre» farebbe vincere questo telefono sulla scelta di un altro; (e) con due orologi lo specchio degli aspetti in pagina usa l'ultimo HELLO, come già le impostazioni (S18); (f) un aspetto cambiato con un Salva a sync in corso arriva al giro dopo. |
| **D219** | Decisioni prese sui rilievi delle catene (25/12/2026): una tupla `LOOKS` che non è un array di byte vale **assente** (stessa regola di `DATA`, `ORDER`, `SETTINGS`), nel `PHOTO_BEGIN` e nel MSG 13; nell'editor la foto nasce con le scelte proprie **solo se al momento di «Usa questa foto» la riga è su «solo questa foto»** (è ciò che l'anteprima sta mostrando; le scelte provvisorie si ritrovano tornando su quella voce); «Stesso aspetto per tutte» chiede **due tocchi**, come la ✕, e non c'è con l'editor aperto; uno slot senza foto non ha mai un aspetto, nemmeno in un file rovinato. |
| **D220** | **Soglie di memoria libera fissate sulla misura del gate `af1a`, riconfermata identica da `af2a`** (25/12/2026; sostituiscono D200; emulatore con fw 4.44.3, build SDK 4.44; spie di regressione, non limiti di funzionamento). Dopo il primo render, «Ora in alto» e «Ora in basso» con un font a sprite: emery **≥ 38.500 B**, flint **≥ 22.000 B** (misurati 39.684–39.764 e 22.428–22.484, con Bebas su emery 40.252; con la build pulita 39.708 e 22.428). «Ora grande» dopo il primo render, font peggiore (Francois One): emery **≥ 33.500 B**, flint **≥ 21.000 B** (misurati 34.164 e 21.480). «Ora grande» raggiunta da una foto con layout A (aspetti misti, riga `heap shake`), font peggiore: emery **≥ 31.500 B**, flint **≥ 19.000 B** (misurati 32.160 e 19.476). Lo stesso con la Quick View aperta: emery **≥ 24.000 B**, flint **≥ 16.000 B** (misurati 24.580 e 16.524, da `af2a` dentro il gate; è la prima misura di questo caso, che D200 lasciava senza soglia). Footprint statico della build pulita: emery ≤ 40.000 B, flint ≤ 45.000 B (oggi 31.512 / 31.400). Le soglie e i tetti li controlla il gate. |
| **D221** | Decisioni sui rilievi della revisione incrociata (6 lenti + 6 verificatori, 25/12/2026 sera; rapporti `lente_*.md`). **C**: accolta CUI-1 (in `prv_refresh_mode` la palette delle cifre si rimette **sempre**: se la strip B non si carica, alla chiusura della Quick View la A veniva ricreata con la palette del PNG; era una regressione rispetto alla 1.2.0, possibile solo con un'allocazione fallita); **non** accolta CUI-2 (il rimedio aggiungeva letture dei passi nei casi comuni). **Pagina**: la nota sotto «tutte le foto» diceva il falso (una foto con una sola voce propria segue le generali per le altre): riscritta; una frase nell'anteprima quando si guarda una foto con «Vale per» su «tutte le foto»; una riga in «Altre impostazioni» quando è scelta una foto (quelle voci valgono per tutte); nome del file in «Vale per» senza estensione e con 8 caratteri di coda; i due pulsanti a doppio tocco non restano più armati insieme; ritocchi a quattro testi. **Non** accolti: «come le altre» resta (lessico di D205), numero sulle tessere. **Test**: ciclo su tutti i 12 slot per lo schema 2/3 e per la pulizia all'avvio; orologio finto dei test (`fakewatch.js`) allineato al C in tre rami d'errore. **Gate**: oracolo per il cambio di aspetto dal vivo (righe `look:` e `luma(look)`, uno scatto senza sonda sull'ora), passo con le impostazioni generali cambiate sotto una foto con scelte proprie, heap alla chiusura della Quick View, soglie di D220 e tetti statici controllati dagli script, chiave 0 nei flussi. |
| **D222** | **Dell'utente, 26/12/2026** («carica e commita su github come 1.3.0»): questa funzione è la versione **1.3.0** (`package.json`), committata e caricata su GitHub. Supera D215 per il numero, il commit e il push. **Non** comprende la pubblicazione nello store né il tag `v1.3.0`, che come per le release precedenti si mette alla pubblicazione: tutti e due solo su richiesta. La release del Pebble Round 2, prevista come 1.3.0 dal piano S19, prende il numero dopo. |

## 2. Contratto C (orologio) — lo scrive Fable

### 2.1 `look.h` (nuovo, header puro, senza `pebble.h`)

```c
typedef struct { uint8_t layout, font, digit_style, text_color; } GalLook;   /* valori EFFETTIVI (enum di settings.h) */
#define GAL_LOOK_NONE   0u                    /* come le altre */
/* GAL_LOOKS_BYTES (24 = 12 slot x 2 B, little endian) sta in gal_types.h, accanto a GAL_MAX_SLOTS */
bool     gal_look_valid(uint16_t look);       /* D206 */
GalLook  gal_look_resolve(const GalSettings *st, uint16_t look);   /* campo 0 → valore di st */
uint16_t gal_look_pack(int layout, int font, int digit_style, int text_color);   /* −1 = come le altre; prove e hook */
```

`gal_look_resolve` è una pura sovrapposizione campo per campo: le combinazioni «impossibili» restano come oggi (LECO con
«Ora grande» → l'orologio usa Anton; LECO ignora lo stile; sul Duo gli stili 3D sono piatti e giallo/blu diventano bianco/nero).

### 2.2 `gal_types.h`, `storage.c/.h`

- `GalSlotMeta`: `state u8, format u8, generation u16, length u16, look u16, crc32 u32, photo_id u32` = 16 B; manifest 234 B.
- `GAL_SCHEMA` resta 2 (schema scritto di serie e valore della chiave 0); `GAL_SCHEMA_LOOKS` = 3 (solo `manifest.schema`).
- `storage_init`: chiave 0 > 3 o < 0 → reset (come oggi sopra il 2); record da 234 B valido con `schema` 2 **o** 3; una parola
  `look` non valida letta dal file diventa 0; una riga `storage: record schema 3 (looks)` solo se il record letto è schema 3.
  A ogni scrittura del manifest (dopo l'eventuale copia da `s_backup` con l'album disabilitato) `schema` = 3 se almeno una
  parola è ≠ 0, altrimenti 2. Nessuna scrittura in più all'avvio, nessuna chiave nuova.
- `storage_commit_slot(slot, format, length, crc32, photo_id, look)`: **un parametro in più**; `length` > 65.535 →
  `STORAGE_ERR` (65.535 accettato, 65.536 rifiutato: era accettato); la parola data si scrive con la foto, senza validarla.
- `storage_clear_slot`: oltre a `state`, `look = 0` (uno slot già vuoto con `look` ≠ 0 non esiste: resta «senza scrivere»).
- **Nuova** `StorageResult storage_set_looks(const uint8_t *looks_le, bool *changed)`: 24 B; per ogni slot `VALID` la parola
  data, per gli altri 0; tabella uguale a quella in RAM → `STORAGE_OK` senza scrivere e `*changed = false`; altrimenti una
  scrittura del manifest con ripristino se fallisce. Album disabilitato → `STORAGE_DISABLED`. Non valida le parole (lo fa il chiamante).

### 2.3 `sync_proto.c/.h`, `sync.c`

- `SYNC_MSG_ALBUM_LOOKS = 13`; `SYNC_F_LOOKS = 1u << 10`; `SyncIn.looks`/`looks_len`; `SyncOut.looks` (HELLO, buffer statico).
- `PHOTO_BEGIN`: tupla `LOOKS` **facoltativa** di 2 B (parola little endian). Assente → 0; lunghezza ≠ 2 o parola non valida →
  `STATUS{BAD_FORMAT}`. Vale l'ultimo `BEGIN` accettato (ripresa compresa); il commit del `PHOTO_END` la scrive con la foto.
  Un `PHOTO_END` ritrasmesso dopo il commit non tocca l'aspetto.
- `HELLO`: tupla `LOOKS` (24 B) **dopo** `SETTINGS`; `SYNC_HELLO_VALUE_BYTES` = 113; outbox =
  `dict_calc_buffer_size(9, 1,1,1,2,2,2, 60, 20, 24)` = **177 B**.
- `ALBUM_LOOKS`, in qualsiasi stato: manca `LOOKS`, lunghezza ≠ 24 o una parola non valida → `STATUS{BAD_FORMAT}`; altrimenti
  `storage_set_looks`; errore di storage → codice corrispondente (`NOT_SUPPORTED` con album disabilitato); riuscita →
  `STATUS{OK}` (slot `0xFF`, `REPLY_TO` 13) e, **solo se la tabella è cambiata**, `sync_env_album_changed()`.
- `sync_env_settings_changed`: i confronti su layout/font/stile/colore si fanno sull'aspetto **effettivo** prima/dopo
  (`gal_look_resolve(before, raw)` contro `gal_look_resolve(now, raw)`, `raw = model_current_look()`); `outline` resta generale.
  Le chiamate restano `ui_time_layout_changed()` / `ui_time_style_changed()` / `ui_time_request_full_redraw()`.

### 2.4 `model.c/.h`, `ui_time.c/.h`

- `uint16_t model_current_look(void)`: parola della foto a video (copia in RAM presa al caricamento; 0 per le demo).
- `prv_apply`: se la foto non è cambiata ma la parola del suo slot nel manifest sì → aggiorna la copia e chiama la **nuova**
  `ui_time_look_changed()`; mai durante l'hold di sync (si applica al rilascio).
- `ui_time_photo_changed()`: firma invariata; se layout o font effettivi cambiano rifà strip, modalità, fascia e posizioni prima
  della luma a freddo. `ui_time_layout_changed()`, `ui_time_style_changed()`, `ui_time_init()` riallineano l'aspetto effettivo.
- **Nuova** `void ui_time_look_changed(void)`: stessa foto, aspetto forse cambiato: disposizione o font → strip, fascia e
  posizioni nuove e poi colore **a freddo** (log `luma(look)`); solo stile/colore → percorso di `ui_time_style_changed`;
  nulla di cambiato → nessun ridisegno. Guardie: niente senza layer; il modello confronta la parola solo per uno slot vero.
- Log di produzione nuovo (≤ 80 caratteri), una riga quando l'aspetto effettivo cambia **e c'entra un aspetto per foto**
  (parola ≠ 0 adesso o subito prima): `look: slot=%u raw=%04x lay=%u font=%u sty=%u col=%u`. Mai all'avvio e mai senza
  aspetti per foto (D216). La riga d'avvio `ui_time: cs=… lay= font= sty=` stampa i valori **effettivi** (uguali a oggi senza aspetti).
- `test/Makefile` ha tripwire testuali su `ui_time.c` (`>= LUMA_HALO_PCT`, righe di S18) e `gen_preview_fixture.py` legge
  `prv_compute_layout` alla lettera: quelle righe non si toccano.

### 2.5 Hook (D214)

`GALLERIA_DEFINES="GALLERIA_DEBUG_SEED=1 GALLERIA_DEBUG_LOOK0=0x… GALLERIA_DEBUG_LOOK1=0x…"`: blocco a sé in `model_init`,
**a ogni avvio**, dopo il seed e prima della prima foto: `storage_set_looks` con le parole date per gli slot 0 e 1 (le altre
restano quelle del manifest). Parola non valida o slot senza foto: scartata con un WARNING. Riga
`looks: debug -> %d changed=%d slot0=%04x slot1=%04x`.

## 3. Contratto PKJS (telefono) — Opus

**Nomi fissati (valgono per PKJS, pagina, dev server, test e gate).**
- Album: `photos[k].look` = `[layout, font, digit_style, text_color]`, interi, −1 = «come le altre»; intervalli −1..2, −1..5,
  −1..3, −1..4. Parola = `(l+1) | (f+1)<<2 | (s+1)<<5 | (c+1)<<8`.
- Snapshot `galleria.v1.watch`: `looks` = 12 interi (parole), oppure assente/`null` se l'orologio non li manda.
- Payload della pagina e `/state.json` del dev server: `looks: [{slot, photo_id, look}]`, chiave **assente** se vuota.
- Stato per la pagina (`configState`): **solo** `photos[k].look`, già deciso dal PKJS: quello esplicito, altrimenti lo specchio
  dell'orologio (parola dello snapshot, se lo slot è `VALID` con lo stesso CRC e la parola è ≠ 0), altrimenti assente. Va
  costruito su una **copia** delle foto: `state()` le restituisce per riferimento e scriverci renderebbe esplicito lo specchio.
- Riepilogo `[sync] fine: {…}`: `"looks":"<codice>"` come **ultima** chiave, presente solo se `ALBUM_LOOKS` è partito.
  Riga nuova `[sync] ALBUM_LOOKS -> <codice>` (solo ASCII). Le righe `[sync] HELLO` e `[album] piano:` non cambiano.

**`sync.js`**
- `parseHello` → `looks`: 12 interi (u16 LE, byte letti con `& 0xFF`: su Android arrivano con segno) se la tupla `LOOKS` è
  lunga 24, altrimenti `null`. Con `null` (orologio 1.2.0) non parte mai né MSG 13 né la tupla nel `PHOTO_BEGIN`.
- `ALBUM_LOOKS` (MSG 13, `LOOKS` = array di 24 byte) è un passo ordinario del piano, **il primo**: ordine dei messaggi
  13, 10, 11, 12…, 3, 5, 6…, 7, 9. Esito diverso da OK: la sync prosegue; invio fallito: come per `ALBUM_ORDER`.
- `PHOTO_BEGIN`: tupla `LOOKS` = 2 byte con la parola della foto, solo se `hello.looks` c'è; con parola 0 si può omettere.

**`album.js`**
- `sanitizePhoto` conserva `look` se è un array di 4 interi negli intervalli, altrimenti lo toglie (un PKJS 1.2.0 che rilegge
  l'album lo perde: accettato). `_loadWatch` normalizza `looks` (12 interi oppure `null`).
- `applyPayload`: `looks` si applica **dopo** le foto e dopo la rinumerazione degli slot alti (D179: le voci seguono le loro
  foto), solo se `photos[slot]` esiste e `photos[slot].id === photo_id`; voce non valida = errore della voce, non del payload.
  Uno slot che nel payload sta **sia** in `deleted` **sia** in `photos` (stessa immagine tolta e rimessa: stesso id e CRC,
  ramo idempotente) prende `look = [-1,-1,-1,-1]` esplicito **prima** di applicare `looks`. Rollback totale come oggi.
- `plan(hello)` con `hello.looks`: per ogni slot `k` — nel piano delle foto → la parola va nel suo `PHOTO_BEGIN` (`look`
  esplicito impacchettato, altrimenti 0) e in tabella resta la parola dell'HELLO; nel piano delle eliminazioni → parola
  dell'HELLO; foto propria con `look` esplicito, sull'orologio con lo stesso CRC → parola del telefono; altrimenti parola
  dell'HELLO. `ALBUM_LOOKS` è nel piano solo se la tabella differisce da `hello.looks`.
- Snapshot dopo gli esiti: foto OK → `watch.looks[slot]` = parola mandata nel `BEGIN`; eliminazione OK → 0;
  `ALBUM_LOOKS` OK → la tabella mandata. Così la pagina riaperta senza un nuovo HELLO non mostra l'aspetto di una foto sostituita.

**`index.js`**: un `ALBUM_LOOKS` non riuscito conta fra gli esiti falliti (stesse classi di `ALBUM_ORDER`: `NOT_SUPPORTED` e
`BAD_FORMAT` permanenti). `galleria.v1.cfg` non cambia.

Regole invariate: ES5, log solo ASCII, payload nuovo prima del vecchio, rollback totale, nessuna rilettura dei payload.

**Dev server** (`tools/galleria_devserver.py`, `src/pkjs/devserver.js`): `looks` ammesso e validato nel Save della pagina
(i campi sconosciuti restano un 400); opzione `--looks '{"0":[l,f,s,c],…}'` che vale come le altre opzioni del pool (torna
autorità a ogni `ready`) e che il server traduce in `looks:[{slot, photo_id, look}]`; errore di riga di comando senza
`--album`, per uno slot senza foto o per valori fuori intervallo. Per togliere un aspetto: `--looks '{"k":[-1,-1,-1,-1]}'`.

## 4. Contratto pagina — Opus

- **Dove sta l'aspetto**: sulla **tessera** (oggetto della pagina), non in una mappa per slot: `look` (voci grezze, −1 o valore)
  e `look0` (com'erano all'apertura o alla nascita della tessera). Muore con la tessera; uno slot riusato nella stessa apertura
  non eredita nulla. La foto scelta in «Vale per» è un riferimento alla tessera. `normPhoto` conserva `photos[k].look`
  (validando gli intervalli) e `buildTiles` porta anche l'`id` della foto.
- **Una voce alla volta**: il gestore di una tendina scrive solo la sua voce nella tessera scelta; se il valore mostrato torna
  quello iniziale si rimette il grezzo di `look0`. «Toccata» = `look` diverso da `look0`. Solo le tessere toccate entrano nel
  payload come `looks:[{slot, photo_id, look}]`; mai un valore riscritto solo perché il Duo lo mostra convertito. Senza
  modifiche agli aspetti il payload è identico a oggi (nessuna chiave `looks`).
- **Separazione netta**: `readSettings()` restituisce **sempre le impostazioni generali**, qualunque cosa mostrino le tendine;
  `buildPayload`, `snapshot()`/`dirty()`, contatori e regole generali continuano a leggere quelle. Gli aspetti entrano in
  `snapshot()` (altrimenti «Chiudi» perde la modifica in silenzio).
- **«Vale per»** (`#s_for`): «tutte le foto» + una voce per tessera adatta (`kind !== 'foreign'` e con il formato dell'orologio),
  testo «Foto N» + coda del nome; miniatura della foto scelta accanto. Si ricostruisce quando si aggiunge, toglie o riordina;
  se la foto scelta sparisce torna «tutte le foto». Senza tessere adatte la riga è nascosta.
  **Editor aperto**: due voci, «tutte le foto» e «solo questa foto»; con la seconda le tendine scrivono in un aspetto
  provvisorio, copiato sulla tessera quando nasce (prima di `closeEditor`) e azzerato in `closeEditor` in ogni altro caso
  (annulla, secondo file, errore). Dopo l'aggiunta la riga resta su quella foto solo se si era scelto «solo questa foto».
- **Tendine**: l'elenco delle voci mostrate esce da **una sola funzione**, usata sia per riempire sia per ritradurre al cambio
  di lingua; «come le altre» si aggiunge e si toglie davvero dal DOM (su iOS `hidden` non basta, D86).
- **Regole** con una foto scelta: lavorano sui valori **risolti** (generali + foto), possono solo **spegnere** voci, mai scrivere
  nello stato (una LECO propria con «Ora grande» risolta resta selezionata ma spenta: l'orologio usa Anton e l'anteprima
  anche). «Insieme all'ora» si nasconde solo se nessuna disposizione in uso (generale o di una foto) è «Ora in alto»/«Ora in
  basso», e si ricalcola anche quando si toglie una foto.
- **Anteprima** (invariante di D210): foto scelta → quella foto, valori risolti e normalizzati come oggi; senza pixel, solo le
  cifre con una didascalia vera (con LECO solo la nota del font di sistema; con colore automatico dire che il colore lo decide
  l'orologio sulla foto). «Tutte le foto» → la foto di oggi (`pvSlot`) solo se non ha voci proprie, altrimenti il fondo neutro.
  L'occhio su una foto: se è scelta una foto, o se quella ha voci proprie, «Vale per» passa a lei. `preview.js` non cambia.
- **Pulsante e avviso**: «come le altre» per la foto scelta (visibile se ha almeno una voce propria); con «tutte le foto», se
  almeno una foto ha voci proprie, lo stesso pulsante le riporta tutte e una riga dice che ciò che si è scelto per una sola
  foto non cambia. Segno sulle tessere con voci proprie.
- **Testi**: chiavi nuove **in coda** a `i18n/messages.json`, 6 lingue, lessico di S13 §2 (mai «slot», «album», «predefinito»,
  «eredita»); una riga per chiave nel glossario S10 §3; liste D70 di `build_i18n.py` e pin di `test_page.js` aggiornati.
  `preview_cap_none_album` va rivista se diventa falsa.
- **Budget**: tetto duro 98.304 B (prototipo dello scettico: ~89 KB con 7 chiavi); riportare la dimensione finale.
  `make -C test pagecheck` e `csptest` verdi (`csptest` confronta la pagina con e senza CSP ad album vuoto: non prova
  «Vale per», che si prova in `test_page.js` e nel gate).

## 5. Prove

> Aggiornamento del 25/12/2026, sera: qui sotto c'è il piano delle prove; che cosa è girato davvero, con i numeri, è in §9.3.

**Ordine di lavoro.** File condivisi in un passo iniziale di una mano sola (`package.json`, `test/shim/message_keys.js`,
`test/shim/pebble.h`). Poi catene su file disgiunti, ciascuna con i suoi test: **A** C dell'orologio (Fable) con test C, shim C
e `test/Makefile` (Opus); **B** PKJS, `fakewatch.js` e i suoi test; **C** pagina, `messages.json`, glossario, generati e
`test_page.js`; **D** dev server, gate e `galleria_logstats.py`. `test/Makefile`: `look.h` fra le dipendenze di ogni regola
che compila storage, sync_proto, model o sync, più `test_look`.

1. **Host (Opus)**:
   - `test_look.c`: validità, risoluzione, impacchettamento, tutte le parole di 16 bit.
   - `test_storage*.c`: record 1.2.0 riletto (byte 6–7 di ogni slot a zero = «come le altre»); installazione nuova + Salva +
     12 commit senza aspetti → **record schema 2, chiave 0 = 2**; parola ≠ 0 ⇒ schema 3 **nello stesso record** e ritorno a 2
     tolta l'ultima; commit con la parola; clear che azzera; `set_looks` (identica = nessuna scrittura, slot non `VALID` = 0,
     scrittura fallita = ripristino, album disabilitato = `DISABLED` e aspetti conservati nel record); parola non valida nel
     file → 0; 65.535 accettato e 65.536 rifiutato; V1; pin 234/16 invariati, `GAL_SCHEMA` 2 invariato.
   - `test_sync_proto.c`: MSG 13 (assente, lunghezza, parola non valida, identica, in SYNCING, album disabilitato, scrittura
     fallita), `PHOTO_BEGIN` con e senza `LOOKS` (lunghezza ≠ 2, parola non valida, ripresa, sostituzione nello stesso slot:
     la foto nuova non eredita), `PHOTO_END` ritrasmesso, HELLO 113/177 con le parole, MSG ignoti 14 e 15.
   - `test_sync.c`: decodifica, outbox 177, tripwire (a 176 cade `LOOKS` e resta `SETTINGS`; a 146 anche; 119 invariato),
     `sync_env_settings_changed` sull'aspetto effettivo (voce propria: nessuna chiamata), ordine delle notifiche.
   - `test_model.c` + `ui_fake` (`ui_time_look_changed` contata anche nei totali): copia in RAM al caricamento, demo = 0,
     cambio del solo aspetto, niente durante l'hold e applicato al rilascio, slot sostituito durante una sync.
   - JS: `fakewatch.js` come il C (parola nel `BEGIN`, azzeramento a `BEGIN` accettato su slot valido, a `ALBUM_DELETE` e al
     wipe, `LOOKS` nell'HELLO, modalità «orologio 1.2.0»); `test_album.js`, `test_sync_engine.js` (anche chiavi-nome e byte
     negativi: parola 0x008E), `test_index_retry.js`, `smoke_s5b.js`, `test_page.js`, `test_devpage.js`, selftest del dev server.
2. **Emulatore (gate, in esclusiva)**, criteri:
   - **Non regressione (D216)**: `gate_core.sh` → 72 su 72 contro `s20b`, `m_emery`/`m_flint` identici; `gate_flows.sh` →
     `px` di F1, F2, F4, F5, F6, F7 uguali a `s20f`; `grep -c 'look:'` = 0 e nessun `record schema 3` in quei log (lo controlla `AF0`).
   - **Passo `looks`** (nuovo, in coda al gate, con kill + wipe in testa): build `SEED` + `LOOK0/1` a ora fissa. Oracolo: lo
     scatto di una foto con aspetto X è **identico al pixel** allo scatto `s20b` della stessa demo con le generali X
     (coppie: `0x0013`/`0x0076` contro `v_l2_leco_<p>`/`v_b_francois_s2_<p>`; `0x007B`/`0x008E` contro
     `v_l2_staat_s2_emery`/`v_b_barlow_s3_emery`; `0`/`0x0006` contro `v_d0_<p>`/`v_b_anton_<p>` e Quick View; `0`/`0x0400`
     contro `v_a_yellow_emery`). Poi 24 scosse con `GALLERIA_DEBUG_HEAP`: 24 `rot(shake)`, nessun `ERROR`/`alloc failed`,
     `heap shake` a due soli valori dal terzo cambio, stessa riga `luma(photo)` a ogni ritorno; Quick View aperta durante i cambi.
   - **Flusso con il telefono finto** (in coda ai flussi, con reset proprio): `--looks` → aspetto di una foto cambiato senza
     rimandarla (`n_begin=0`, `"looks":"OK"`, scatto diverso), poi tolto (`[-1,-1,-1,-1]`); foto nuova con aspetto (parola nel
     `BEGIN`). Chiavi nuove in `flows_parse.py`: `w_msg13`, `w_schema`.
   - **Aggiornamento** sopra un persist scritto dalla 1.2.0 (`~/galleria-gate/s20-2026-12-24/release/`, senza wipe): foto e
     impostazioni restano, `schema=2`, nessun `ALBUM_LOOKS`, stesso `px`; poi un aspetto (record schema 3); ritorno alla
     1.2.0 (album vuoto in RAM, il telefono rimanda) e di nuovo la build nuova. Gli aspetti persi nel ritorno sono attesi.
   - `compare.py`: toglie il prefisso `file.c:riga>`, confronta anche `look:` e `storage:`, normalizza il secondo numero di
     `open(…/…)`, elenca **senza tagli** ERROR/WARNING/App fault presenti solo nella corsa nuova, e per l'heap dà la
     differenza minima e massima per piattaforma (verde = costante per disposizione). `galleria_logstats.py`: MSG 13 e `look:`.
3. **Numeri (D217, D220)**: statico ≤ 40.000 B emery / 45.000 B flint; heap dopo il primo render per piattaforma e disposizione,
   più «Ora grande» dopo un layout A, con la Quick View chiusa e aperta; soglie di D220, controllate da `gate_core.sh`.

## 6. Rischi tenuti d'occhio

- Aspetto che resta attaccato alla foto sbagliata dopo una sostituzione nello stesso slot → la parola arriva con la foto e si
  scrive al commit (D208); sul telefono lo snapshot si aggiorna con gli esiti e la stessa immagine tolta e rimessa riparte da
  «come le altre»; in pagina l'aspetto sta sulla tessera.
- `readSettings()` che legge le tendine con una foto scelta → un Salva scriverebbe l'aspetto di una foto su tutto l'album.
- Colore automatico diverso dall'anteprima se la luma a freddo è calcolata sulla fascia vecchia → ordine di D211.
- Picco di heap con due strip e frammentazione con cambi frequenti → scarico prima del carico + prova a molti cicli.
- Telefono con album vecchio (campo assente) e orologio vecchio (HELLO senza `LOOKS`): devono comportarsi come oggi.
- Lunghezza dell'URL della pagina su iPhone: già oggi oltre il massimo mai provato (138.249 caratteri); questa funzione la
  porta, ad album vuoto, da 193.759 a **207.624** caratteri su emery (+7,2 %) e da 170.092 a **183.957** su flint (+8,2 %;
  la prima misura era 204.985 / 181.319). Su Android il tetto dichiarato è 2 MiB e il massimo **provato** davvero è 209.247
  caratteri (5 foto, 19/09/2026): con qualche foto lo si supera. Con 12 foto l'URL era già oltre quel valore prima di questa
  funzione (221–293 k calcolati, non ricalcolati con la pagina nuova): la prova con l'album pieno resta da fare (P15).
- Peso della pagina: 90.798 B, cioè 4.782 B sopra l'avviso soft (D212) e 7.506 B sotto il tetto duro di 98.304 B (§9.2).

## 7. Domande per l'utente (non bloccano il lavoro)

1. Anteprima delle foto **già salvate**: oggi la pagina non ne ha i pixel. Va bene vedere solo le cifre (D213), o preferisci la
   miniatura ingrandita e sfocata dietro le cifre, dichiarata «indicativa»?
2. Numero e momento della release (1.3.0 prima del Round 2?). → **26/12/2026**: il numero è **1.3.0**, deciso dall'utente (D222);
   la pubblicazione nello store resta su sua richiesta.
3. Il Bordo di contrasto deve poter essere scelto per foto anche lui? (Nella parola ci sono bit liberi.)

→ **26/12/2026 (S22)**: le domande 1 e 3 restano aperte, rinviate dall'utente: «decideremo in un secondo momento per entrambe» (che la
frase riguardi queste due è una lettura dell'orchestratore, da confermare). Per la 2, vedi **D247**: la release è una sola, la 1.4.0.

→ **27/12/2026 (S23)**: la domanda 1 è **chiusa**. L'utente: «per l'anteprima delle foto va bene così come è» (**D262**): resta D213, solo le cifre su
fondo neutro. La 3 resta senza risposta e non blocca niente: il Bordo di contrasto è generale e resta così.

## 8. Che cosa è cambiato dalla versione 1 (triage dei rilievi)

Rapporti: `~/galleria-gate/aspetto-foto-2026-12-25/wf/scettico_*.md`. Accolti:
- **Persist**: chiave 0 sempre 2 e schema del record ricalcolato dal contenuto (non più «pigro e per sempre»): il ritorno alla
  1.2.0 non cancella nulla; `GAL_SCHEMA` resta 2; limite di lunghezza e hook precisati.
- **Protocollo**: aspetto della foto nuova dentro il `PHOTO_BEGIN` e `ALBUM_LOOKS` per primo: spariscono la finestra fra commit
  e tabella, il caso «foto fallita → aspetto azzerato alla foto vecchia», l'aggancio dopo l'ultima foto e il lampo con `SETTINGS`.
- **Telefono**: snapshot aggiornato con gli esiti; stessa immagine tolta e rimessa; regole di `--looks`; nomi fissati.
- **Orologio**: colore a freddo quando cambia l'aspetto della foto a video; riga `look:` solo con aspetti per foto; soglie di
  heap da rifare sulla misura (D217); tre guardie.
- **Pagina**: «solo questa foto» con l'editor aperto; stato sulla tessera, voce per voce; invariante dell'anteprima; elenco
  unico delle voci; regole che non scrivono; miniatura accanto a «Vale per»; ripristino di tutte; avviso con «tutte le foto».
- **Prove**: oracolo al pixel per il passo `looks`; foto dell'album nella non regressione; aggiornamento e ritorno; strumenti
  del gate adattati.
Non accolti: seconda build in CI con gli hook (basta il gate); numero «N» sulle tessere con un nome (c'è la miniatura).

## 9. Esito (25/12/2026)

Costruita e verde al banco. → **26/12/2026**: è la versione **1.3.0** (D222), committata e caricata su GitHub su richiesta dell'utente.
**Non è pubblicata**: nello store c'è la 1.2.0, senza questa funzione.

### 9.1 Che cosa c'è rispetto al contratto

Tutto ciò che chiedono §2, §3 e §4 è fatto. Aggiunte e precisazioni nate dalle revisioni:

| Dove | Che cosa c'è in più o di diverso |
|---|---|
| `storage.c` | All'avvio anche la parola di uno slot **senza foto** vale 0, non solo quella non valida (D219) |
| `ui_time.c` | `prv_refresh_mode` rimette **sempre** la palette delle cifre (D221, CUI-1): senza, dopo una strip B non caricata, alla chiusura della Quick View la strip A sarebbe tornata con i colori del PNG. Costo 0 B |
| `album.js` | «Riparte da come le altre» vale anche per una foto messa in uno slot tolto in un Salva **precedente** che l'orologio non ha ancora eseguito |
| `sync.js` | Con parola 0 la tupla `LOOKS` del `PHOTO_BEGIN` si omette |
| Pagina, «Vale per» | Il nome della foto perde l'estensione e i suffissi dei Pixel (`.MP`, `.PORTRAIT`, `.NIGHT`, `.COVER`, `.ORIGINAL`); oltre i 9 caratteri restano i puntini e gli ultimi 8: «Foto 3 · …84512399» |
| Pagina, pulsanti | «Stesso aspetto per tutte» chiede due tocchi e non c'è con l'editor aperto (D219); una sola arma per volta fra ✕, «tutte» e uscita |
| Pagina, testi | In più del contratto: la riga in testa ad «Altre impostazioni» e la frase nell'anteprima quando si guarda una foto con «tutte le foto» (D221). In tutto **15 chiavi** nuove (il prototipo di §4 ne aveva 7) e una riscritta nel solo italiano, `preview_note_leco` |
| Gate | Flussi F9–F11 e `AF0` al posto del solo «flusso con il telefono finto»; scatto «dal vivo»; soglie di D220 negli script |

Non toccati, come previsto: `preview.js`, `galleria.v1.cfg`, specchio e fusione a tre vie, `SYNC_PROTO_VERSION`, il blob delle
impostazioni, le risorse.

### 9.2 Numeri finali

| Numero | 1.2.0 | AF |
|---|---:|---:|
| messageKeys | 17 | **18** |
| Outbox (HELLO) | 146 B, 8 tuple | **177 B**, 9 tuple |
| Record del manifest | 234 B | **234 B** |
| Statico emery / flint («Total footprint in RAM») | 29.952 / 29.840 B | **31.512 / 31.400 B** (+1.560) |
| `.text` emery / flint | 28.032 / 27.920 B | **29.524 / 29.412 B** |
| `.data` / `.bss` | 128 / 1.544 B | **132 / 1.604 B** |
| Risorse emery / flint | 176.668 / 50.596 B | invariate |
| Dizionario | 134 chiavi × 6, 39.495 B | **149 × 6, 45.455 B** |
| `i18n.js` | 36.197 B | **41.853 B** |
| Glossario (S10 §3) | 134 chiavi, 67 righe | **149 chiavi, 74 righe**, 900 celle |
| Pagina inlinata / modulo `config_page.js` | 84.977 / 87.751 B | **90.798 / 93.767 B** |
| URL ad album vuoto, emery / flint | 193.759 / 170.092 car. | **207.624 / 183.957 car.** |

Heap libero, emulatore con fw 4.44.3, corsa **`af2a`** (prima riga: build pulita; seconda: variante con i define di disposizione e font,
valore grezzo; ultime due: riportate alla build pulita, +1.472 B):

| Caso | emery 1.2.0 | emery AF | flint 1.2.0 | flint AF |
|---|---:|---:|---:|---:|
| Primo render, «Ora in alto», Anton | 41.300 | **39.708** | 24.020 | **22.428** |
| Primo render, «Ora grande», Francois One | 35.764 | **34.164** | 23.080 | **21.480** |
| «Ora grande» (Francois One) dopo «Ora in basso» | – | **32.160** | – | **19.476** |
| Lo stesso con la Quick View aperta | – | **24.580** | – | **16.524** |

Costo: 1.592–1.608 B in meno in tutti i 37 log confrontati. I valori sono gli stessi della prima corsa, `af1a`. Le soglie sono quelle di
D220, 10 su 10 rispettate. Il margine più stretto è 580 B su emery (Quick View aperta) e 428 B su flint (primo render).

### 9.3 Prove ed esiti

- **Host**: `make -C apps/galleria/test` esce con 0, nessun test fallito (89 s a macchina scarica). Nuovo `test_look` (161); gli
  altri conteggi in `galleria.md` §9. `csptest`: pagina identica con e senza la CSP dell'app Pebble, ad album vuoto.
- **Build** (SDK 4.44, emery e flint): solo i due avvisi già noti del linker; `pbw_info.py` con le attese della 1.2.0 esce con 0.
- **Primo gate in emulatore, `af1a` / `af1f`: verde**, sui sorgenti delle 19:59.
  - `gate_core.sh af1a all`: `ESITO: 0 problemi`, 3.458 s, di cui 823 s il passo `looks`.
  - Non regressione: **72 scatti su 72** identici a `s20b`, 2 foto dell'album su 2, nessuna riga `look:` fuori dal passo dedicato.
  - Aspetti: 30 scatti `lk_*` a 0 pixel dal riferimento esterno; nessuna deriva dell'heap con le scosse.
  - `gate_flows.sh af1f`: `ESITO: 0 passi falliti`, 754 s; `px` di F1, F2, F4, F5, F6, F7 uguali a `s20f`; `AF0` con 0 righe.
  - Aggiornamento e ritorno (F11): sopra la 1.2.0 restano foto e impostazioni; di nuovo con la 1.2.0 il record schema 3 è ignorato, il
    telefono rimanda le 3 foto e gli aspetti si perdono, come previsto da D207.
- **Dopo `af1a`/`af1f`** sono cambiati `ui_time.c` (CUI-1), la pagina, i testi e gli script del gate (F9.5–F9.8, scatti dal vivo,
  Quick View con Francois One, soglie automatiche).
- **Gate definitivo, `af2a` / `af2f`: verde** (25/12/2026, 22:32–23:47), sui sorgenti di oggi.
  - `gate_core.sh af2a all`: `ESITO: 0 problemi`, 3.586 s, di cui 957 s il passo `looks`; 119 PNG.
  - Contro `s20b`: 72 scatti su 72, album 2 su 2, 85 su 85; 0 errori e 0 avvisi nuovi, 0 righe `look:` fuori posto. Contro `af1a`: 115
    scatti comuni su 115 identici.
  - Aspetti: 34 scatti `lk_*` su 34 a 0 pixel dal riferimento esterno, compresi quelli dopo la chiusura della Quick View; alla chiusura
    l'heap torna quello di prima.
  - `gate_flows.sh af2f`: `ESITO: 0 passi falliti`, 863 s; 32 righe tutte OK, F9.5–F9.8 comprese; `px` di F1, F2, F4, F5, F6, F7 uguali a
    `s20f`; `AF0` con 0 righe; scatto dal vivo riuscito in 7 passi su 7.
- **Build 1.3.0** (26/12/2026, dopo il cambio di `package.json`): 31.512 / 31.400 B, `pbw_info.py --expect-version 1.3.0` esce con 0.
  `.text`, `.data`, risorse e JavaScript sono **identici** alla build provata da `af2a`/`af2f`; nell'intestazione cambiano versione, CRC, data
  e identificativo di build. Corsa breve `af3a` (`builds`, `default`): 0 problemi, scatti di emery e flint uguali ad `af2a` e alla 1.2.0,
  heap uguale ad `af2a` (39.708 / 22.428 B). Suite host e `csptest` verdi.

### 9.4 Che cosa non è provato

- Orologio e telefono veri: niente di questa funzione è mai girato lì, né su Time 2 né su Pebble 2 Duo; quindi nemmeno `LOOKS` e
  `ALBUM_LOOKS` attraverso il Bluetooth e l'app Pebble. iPhone e WebView di Android: la pagina è provata solo in Firefox headless.
- URL oltre il massimo aperto davvero (§6) e album con 12 foto.
- In emulatore: aspetti ricevuti dal telefono su flint (solo su host); aspetto cambiato con la Quick View aperta; testo ExtraLarge
  con aspetti misti; colori Oxford, bianco e nero per foto nel gate; ritorno alla 1.2.0 con un telefono «specchio».
- «Vale per» dentro un flusso del gate e sotto la CSP: la provano `test_page.js` e gli scatti in Firefox.
- Il guasto corretto con CUI-1 (strip B che non si carica): solo simulato su host, perché nessun passo del gate fa fallire un'allocazione. `ui_time.c` non ha test su host nel repo.
- Un **riavvio ordinato dell'app** visto una volta su flint nella prova di fumo della bozza, senza «App fault»: causa ignota, mai più
  rivisto in `af1a`/`af1f` e `af2a`/`af2f` né in 60 scatti con scosse. Non rivederlo non lo esclude.
- Traduzioni nuove mai rilette da un madrelingua; lettore di schermo. La CI di GitHub gira dal push del 26/12/2026
  (`gh run list --branch main`).

### 9.5 Residui e compatibilità

- Residui accettati: D218, punti (a)–(f). In più, a pagina pulita «Chiudi» non spegne una ✕ armata.
- Orologio 1.2.0 con telefono nuovo: la scelta resta sul telefono e parte da sola quando l'orologio è aggiornato. Orologio nuovo con
  telefono 1.2.0: gli aspetti sull'orologio restano. Provati su host.
- Il ritorno alla 1.2.0 (D207) è scritto in `apps/galleria/store/PUBLISH.md`, «Nota per la 1.3.0», in fondo a «Ritorno indietro (dalla
  1.2.0)».

### 9.6 Domande ancora aperte per l'utente

Due di §7: anteprima delle foto già salvate e Bordo di contrasto foto per foto (il numero è deciso: 1.3.0, D222). Per pubblicare
servono la richiesta dell'utente, la prova sul telefono con «Galleria Test» (D193; si salta solo se lo decide lui, D197), le note di
rilascio in inglese e la procedura di `apps/galleria/store/PUBLISH.md`.
→ 26/12/2026 (S22): la funzione esce con la **1.4.0** (**D247**), non con una release 1.3.0; le due domande sono rinviate (lettura da confermare, §7).
La prova sul Pebble Time 2 con «Galleria Test» si chiede nel blocco 5 (`galleria-s22-round2-ora.md` §1.1).
→ 27/12/2026 (S23): resta aperta solo quella sul Bordo di contrasto; l'anteprima è decisa (**D262**, §7).

### 9.7 Chi ha fatto che cosa, e dove sono i rapporti

Fable: premessa, specifica, decisioni, tutto il C dell'orologio, triage dei rilievi, controllo degli scatti. Opus: storia e mappe del
codice, scettici, test, PKJS, pagina e testi, strumenti, gate, revisioni, documenti (D172).

Fuori dal repo, in `~/galleria-gate/aspetto-foto-2026-12-25/`: `wf/` (rapporti di tutti i giri; `scheda_fatti.md` raccoglie i numeri
con la fonte, `gate_af.md` il primo gate, `gate_af2.md` quello definitivo, `insieme2.md` l'ultima verifica d'insieme), `fumo/` (prova della bozza), `gate/` (prove in
più e fogli di scatti). Le corse del gate sono in `~/galleria-gate/gate/` (`af1a`, `af1f`, `cmp_af1a.txt`; `af2a`, `af2f`, `cmp_af2a.txt`, `cmp_af1a_af2a.txt`).
