# S18 — Galleria 1.1.0: release con l'SDK 4.44, mese tradotto, telefono nuovo che non azzera le impostazioni

> **Stato: 1.1.0 PUBBLICATA nello store il 24/12/2026 alle 14:17**, su richiesta dell'utente (record unico in
> `apps/galleria/store/PUBLISH.md`, in testa; esito in §8). Codice, test host, build e collaudi in emulatore completi; codice e
> documenti della sessione in `27fbced`, **CI a due SDK verde** al primo giro. Il 24/12/2026, su richiesta dell'utente, il record della
> release è stato committato e pushato e il tag `v1.1.0` messo sul commit `1885716`. **Nessuna prova sull'orologio reale né su telefoni veri**, né prima né dopo (§10).
> Decisioni **D168–D180** in §9: D168, D171 (la versione) e D172 sono dell'utente, le altre dell'orchestratore, che le ha
> annunciate: l'utente può rovesciarle. I dati di partenza sono quelli di S17 (`galleria-s17-toolchain-2026-11.md`).

## 1. Obiettivo, perimetro e decisioni dell'utente

**Obiettivo.** Preparare la versione successiva alla 1.0.0 con i difetti già analizzati in S15, S16 e S17 e mai corretti,
e decidere con quale SDK si pubblica. Il 22/11/2026, dopo un inventario delle cose in sospeso (229 voci), l'utente ha
scelto che cosa entra.

| Voce | Che cosa | Esito |
|---|---|---|
| Release | SDK 4.44, quindi solo PebbleOS ≥ 4.44.3 | **entra** (D168, scelta dell'utente) |
| B1 | mese della data in lingua automatica (proposta D155) | **entra** (D173, §2.1) |
| B2 | impostazioni e telefono nuovo (D156), più la foto nuova sullo slot 0 | **entra** (D174, D178–D180, §2.2) |
| B3 | evento della batteria (D157) | **entra** (D175, §2.3) |
| B5/B6 | testi della pagina, senza codice | **entra** (D176, §2.4) |
| B8 | pulizie | **entra** (D177, §2.5) |
| B7 | antirimbalzo della scossa (D160) | **fuori**: decisione dell'utente («B7 lascia come è») |
| B4 | `MINUTE_UNIT \| HOUR_UNIT` | **fuori**: scelta dell'orchestratore, annunciata e non contestata |
| Manifest v2 | `"manifestVersion": 1` resta (D163) | **fuori**: scelta dell'orchestratore, annunciata e non contestata |
| 20 foto | rinviate alla 1.2.0 | **fuori**: era nella proposta che l'utente ha accettato, senza nominarle |

Decisioni dell'utente del 22/11/2026: **D168** (SDK della release), **D171** (versione 1.1.0), **D172** (modelli) e le voci
qui sopra. Il 24/12/2026 l'utente ha chiesto di riprendere e finire: «completa i lavori interrotti (parte telefono, pagina e
testi, test host del C), il collaudo in emulatore e i documenti. Usa FABLE come orchestratore e per scrivere il codice C,
OPUS per tutto il resto. Niente commit, push o pubblicazione senza il mio via.»

## 2. Che cosa cambia

Parte S18 del diff rispetto a `d92b88d` (committata il 24/12/2026 con `27fbced`, che contiene anche tutta S17): C dell'orologio
10 file, +137 −42 righe; PKJS `album.js` 39.825 → 50.245 B, `index.js` 29.719 → 34.511 B, `sync.js` 32.713 → 33.550 B; pagina
(`page.js`, `page.css`, `pipeline.js`); 30 celle del dizionario; 15 file di test (+2.024 −152 righe, escluso il generato
`test/fixture_i18n.js`; uno, `test_dumb_durability.py`, è di S17: soli commenti) più la fixture
`test/fixtures/logs/run_s18_sintetico.log`; `tools/pbw_info.py` e
`tools/galleria_logstats.py`; `package.json` con `"version": "1.1.0"`. Il codice C è stato scritto il 22/11/2026: **il 24/12/2026
sono cambiati solo tre commenti** (`main.c`, `ui_time.c`, `ui_time.h`: su quali firmware si vede l'evento della batteria a
ogni minuto), perché nessuna lente e nessun collaudo vi ha trovato difetti.

### 2.1 B1 — il mese della data in lingua automatica (D173)

**Difetto.** Con la lingua su «automatica» la data viene da `strftime`, cioè dal language pack dell'orologio: se il pack non
traduce i mesi, chi ha l'orologio in italiano legge un mese inglese accanto a un giorno italiano (S15 §7.2, S16 §3.1).

**Regola.** In automatico, se la lingua del locale è it, de, fr, es o pt e `strftime("%b")` di **dicembre** restituisce
esattamente `"Dec"`, il mese viene dalla tabella `MON` di `datefmt.c`, per tutti i mesi; altrimenti resta quello del pack.
Dicembre è la sonda giusta perché in tutte e cinque le lingue è diverso dall'inglese. Il giorno e il composto `"%s %d %s"`
restano quelli dell'automatico: i formati per lingua («Sa, 5. Sep», «Sáb 5 de Set») valgono solo con la lingua forzata.
Inglese e locale sconosciuti non fanno la sonda.

- Funzione pura `datefmt_auto_month(auto_lang, mon, probe_dec)` in `datefmt.c`; in `ui_time.c` un solo helper,
  `prv_auto_month`, usato dalla data **e** dal log, così non possono divergere.
- **Nessuna cache**: il pack può cambiare a watchface accesa. Costo: per un orologio italiano con il pack che non traduce i
  mesi le `strftime` al minuto restano 2 (giorno e sonda); una in più solo se il pack li traduce; lingua forzata: 0.
- Log `ui_time: lang=%u sep=%d mon=%c`: `f` lingua forzata, `t` tabella, `p` pack.
- Hook `GALLERIA_DEBUG_AUTO_LANG=<1..6>`: finge la lingua del locale per il mese e per il separatore delle migliaia (il giorno
  resta quello del firmware). Con `GALLERIA_DEBUG_LANG` diverso da 0 vince la lingua forzata.

### 2.2 B2 — impostazioni e telefono nuovo (D174, D178, D179, D180)

**Difetto (D156).** Un telefono che non aveva mai salvato impostazioni mostrava nella pagina i **propri** default, non i valori
dell'orologio; il primo «Salva», anche senza toccare nulla, li mandava all'orologio e cancellava font, intervallo e
disposizione scelti dall'altro telefono. Fino al 24/12/2026 era ricostruito leggendo il codice; ora è **riprodotto in
emulatore** sulla 1.0.0 (§5.3).

**Rimedio, in tre pezzi.**
1. **Specchio**: l'orologio manda le sue impostazioni nell'HELLO; il telefono che non ne ha mai salvate di proprie le prende
   e la pagina mostra quelle vere.
2. **Fusione a tre vie al Salva**: cambiano solo i campi che l'utente ha toccato rispetto a ciò che la pagina mostrava. Un
   Salva senza tocchi non manda impostazioni.
3. **Slot alti**: le foto aggiunte da una pagina aperta **senza** sapere che cosa c'è sull'orologio vanno negli slot liberi
   più alti (11, 10, …) invece che dallo 0, dove potevano coprire una foto dell'orologio.

La pagina non cresce per questo (nessun byte nuovo): tutto sta nell'orologio e nel PKJS. Contratto in §3.

### 2.3 B3 — l'evento della batteria (D175)

Il firmware chiama il gestore della batteria anche quando nulla è cambiato: S16 lo aveva visto nei log del PT2 con la 4.47.2, il
collaudo mostra che **anche l'emulatore 4.44.3 lo fa a ogni minuto**, con valori identici. Prima di S18 ogni chiamata costava una riga
`batt:` e un ridisegno. Ora `main.c` scrive `batt:` solo se percentuale, carica o spina cambiano (la lettura dell'avvio logga
sempre) e `ui_time_set_battery` non riformatta e non ridisegna se percentuale e carica, le sole cose a video, sono le stesse.

### 2.4 B5/B6 — i testi della pagina (D176)

→ 27/12/2026 (S23): testi **superati** nella 1.4.0 in lavorazione (D244 dell'utente, D269, D275). `help_why`, `fix_lead` e `fix_tail` sono riscritti,
`slow_lead` e i quattro passi non ci sono più, `help_sync` resta. In particolare `fix_tail` non dice più che le foto «tornano da sole»: dice che
reinstallando si possono perdere. La tabella qui sotto resta come testo della 1.1.0, che è anche quello della 1.2.0 online. I testi di oggi:
`galleria-s23-round2-pagina.md` §7 e `apps/galleria/i18n/messages.json`.

Cinque testi riscritti nelle sei lingue: niente tempi in `help_sync` e `fix_tail` (dipendevano dal firmware), nessuna promessa
di sicurezza sulle foto, requisito «PebbleOS 4.44.3», e la reinstallazione diventa l'ultima risorsa dopo l'aggiornamento del
firmware. Chiavi e segnaposto non cambiano (**134 chiavi**). `{0}` è il numero massimo di foto in `help_why` e i secondi in
`slow_lead`. Testi copiati da `apps/galleria/i18n/messages.json`, che è la fonte:

| Chiave | Lingua | Testo |
|---|---|---|
| `help_sync` | it | Dopo Salva, le foto passano all'orologio una alla volta: l'orologio conta 1/3, 2/3… Tieni aperta l'app Pebble fino alla fine. |
|  | en | After you tap Save, photos go to the watch one at a time: the watch counts 1/3, 2/3… Keep the Pebble app open until it is done. |
|  | de | Nach dem Speichern gehen die Fotos eins nach dem anderen an die Uhr: Die Uhr zählt 1/3, 2/3… Lass die Pebble-App geöffnet, bis alles fertig ist. |
|  | fr | Une fois que vous avez appuyé sur Enregistrer, les photos passent à la montre une par une : la montre compte 1/3, 2/3… Gardez l'app Pebble ouverte jusqu'à la fin. |
|  | es | Después de Guardar, las fotos pasan al reloj de una en una: el reloj cuenta 1/3, 2/3… Mantén abierta la app Pebble hasta el final. |
|  | pt | Depois de Salvar, as fotos vão para o relógio uma de cada vez: o relógio conta 1/3, 2/3… Mantenha o app Pebble aberto até o fim. |
| `help_why` | it | L'orologio tiene al massimo {0} foto. Galleria vuole PebbleOS 4.44.3 o più recente: se l'orologio chiede un PebbleOS più nuovo, o se Galleria è lenta ad avviarsi, aggiorna PebbleOS dall'app Pebble. |
|  | en | The watch holds up to {0} photos. Galleria needs PebbleOS 4.44.3 or newer: if the watch asks for a newer PebbleOS, or if Galleria is slow to start, update PebbleOS from the Pebble app. |
|  | de | Die Uhr fasst höchstens {0} Fotos. Galleria braucht PebbleOS 4.44.3 oder neuer: Wenn die Uhr ein neueres PebbleOS verlangt oder Galleria langsam startet, aktualisiere PebbleOS über die Pebble-App. |
|  | fr | La montre garde au maximum {0} photos. Galleria a besoin de PebbleOS 4.44.3 ou plus récent : si la montre demande une version plus récente de PebbleOS, ou si Galleria est lente à démarrer, mettez à jour PebbleOS depuis l'app Pebble. |
|  | es | El reloj guarda como máximo {0} fotos. Galleria necesita PebbleOS 4.44.3 o más reciente: si el reloj pide un PebbleOS más nuevo, o si Galleria tarda en iniciarse, actualiza PebbleOS desde la app Pebble. |
|  | pt | O relógio guarda no máximo {0} fotos. Galleria precisa do PebbleOS 4.44.3 ou mais recente: se o relógio pedir um PebbleOS mais novo, ou se Galleria iniciar lentamente, atualize o PebbleOS pelo app Pebble. |
| `fix_lead` | it | Se non basta, come ultima risorsa: |
|  | en | If that does not help, as a last resort: |
|  | de | Wenn das nicht hilft, als letzter Ausweg: |
|  | fr | Si cela ne suffit pas, en dernier recours : |
|  | es | Si no basta, como último recurso: |
|  | pt | Se não resolver, como último recurso: |
| `fix_tail` | it | Le tue foto tornano da sole sull'orologio, se il telefono le ha ancora. Riapri questa pagina: se non ci sono più, aggiungile di nuovo, controlla le impostazioni e tocca Salva. |
|  | en | Your photos come back to the watch on their own if the phone still has them. Open this page again: if they are gone, add them again, check the settings and tap Save. |
|  | de | Deine Fotos kommen von allein auf die Uhr zurück, wenn das Telefon sie noch hat. Öffne diese Seite neu: Wenn sie nicht mehr da sind, füge sie erneut hinzu, prüfe die Einstellungen und tippe auf Speichern. |
|  | fr | Vos photos reviennent toutes seules sur la montre si le téléphone les a encore. Rouvrez cette page : si elles n'y sont plus, ajoutez-les de nouveau, vérifiez les réglages et appuyez sur Enregistrer. |
|  | es | Tus fotos vuelven solas al reloj si el teléfono todavía las tiene. Vuelve a abrir esta página: si ya no están, añádelas de nuevo, revisa los ajustes y toca Guardar. |
|  | pt | Suas fotos voltam sozinhas para o relógio se o telefone ainda as tiver. Reabra esta página: se elas não estiverem mais lá, adicione-as de novo, confira as configurações e toque em Salvar. |
| `slow_lead` | it | Galleria ci mette {0} secondi ad avviarsi quando torni all'orologio. Non è un guasto: vedi Aiuto, in fondo alla pagina. |
|  | en | Galleria takes {0} seconds to start when you go back to the watch. Nothing is broken: see Help, at the bottom of the page. |
|  | de | Galleria braucht {0} Sekunden zum Starten, wenn du zur Uhr zurückkehrst. Das ist kein Defekt: Siehe Hilfe unten auf der Seite. |
|  | fr | Galleria met {0} s à démarrer quand vous revenez à la montre. Ce n'est pas une panne : voir Aide, en bas de la page. |
|  | es | Galleria tarda {0} segundos en iniciarse cuando vuelves al reloj. No es una avería: mira Ayuda, al final de la página. |
|  | pt | Galleria leva {0} segundos para iniciar quando você volta ao relógio. Não é um defeito: veja Ajuda, no fim da página. |

`help_btn` e `fix_step_1`…`fix_step_4` restano com'erano. Il glossario (`galleria-s10-i18n.md` §3) è allineato.

### 2.5 B8 — pulizie (D177)

- **C**: tolta `ui_time_band_height()`, che nessuno chiamava; `sync_env_settings_changed` esce subito se le impostazioni sono
  identiche (stesso confronto di `settings_apply`), quindi nessun ridisegno.
- **Pagina**: le due regole del Duo in `page.js` guardano **`fmt === 2`** invece di `platform === 'flint'`: un Pebble 2 Duo
  scollegato arriva come `unknown` con formato 2, e prima gli venivano offerte voci che sul Duo non esistono.
- **Messaggi interni** di `pipeline.js` in inglese (4); commenti «Sotto l'ora» → «Insieme all'ora», il testo di D141.
- **Test (G45)**: `inlinedVariant` di `test_page.js` fallisce se la pagina generata manca o ha una struttura vecchia. Non
  riconosce un artefatto ben formato ma non rigenerato: per questo `pagecheck` ora gira **prima** di `jstest`.

## 3. Contratto del protocollo

### 3.1 Lato orologio: l'HELLO con SETTINGS (D174)

- Una tupla in più, `MESSAGE_KEY_SETTINGS`, scritta **dopo `SLOTS`**: **20 B**. La chiave esisteva già: restano
  **17 messageKeys** e `SYNC_PROTO_VERSION` 1.
- Byte 0–17: copia di `settings_get()` (schema, layout, font, clock_mode, leading_zero, text_color, outline, interval_min
  u16 little endian, order, shake_next, info_row, digit_style, lang, `reserved[4]`). Byte 18–19: CRC-16/CCITT-FALSE di quei
  18 B, little endian, **ricalcolato** e uguale a `HELLO.CRC`.
- Outbox: `dict_calc_buffer_size` con 8 tuple = **146 B** (era 119); `SYNC_HELLO_VALUE_BYTES` = **89** (era 69).
- Con `GALLERIA_DEBUG_OUTBOX=100` l'HELLO esce **senza SLOTS ma con SETTINGS** (7 tuple, 79 B) più il WARNING.
- Non cambiano: `GalSettings` (20 B), CRC dei default `0x7EE7`, il messaggio SETTINGS verso l'orologio, `settings_apply`.

### 3.2 Lato telefono: lo specchio

A ogni HELLO, **prima** di decidere se mandare SETTINGS, se il telefono non ha mai salvato impostazioni proprie
(`settingsSet` falso) e il blob è valido, `album.js` prende le impostazioni dell'orologio.

- **`settingsSet` resta falso**: il telefono si riallinea a ogni HELLO e non manda mai SETTINGS di sua iniziativa.
- **Blob valido** (`watchSettings`): 20 byte, CRC del blob uguale a `HELLO.CRC` e al ricalcolo, e **ricodifica dei valori
  normalizzati identica ai 20 byte**. Il solo CRC-16 non basta: due blob diversi possono averlo uguale. Sono quindi rifiutati
  un HELLO senza CRC, uno schema diverso da 1, `reserved` non nulli e valori fuori lista, con una riga di log per HELLO.
  **Se un domani si usa un byte di `reserved`, orologio e PKJS vanno aggiornati insieme.**
- Con `settingsSet` vero il telefono resta l'autorità e **la sequenza dei messaggi è identica a quella della 1.0.0** (§4).
- Log: `[album] impostazioni allineate all'orologio (crc 0x…)` oppure `[album] impostazioni dell'orologio rifiutate (…)`.
- `configState()` passa alla pagina `settingsSet` vero anche quando le impostazioni del telefono hanno il CRC di quelle
  dell'orologio (`mirrored`): così la nota «L'orologio usa le sue impostazioni» non compare quando la pagina mostra quelle vere.

### 3.3 La fusione a tre vie al Salva e `shown` (D178)

Tre versioni: `shown` (ciò che la pagina mostrava), `incoming` (ciò che rimanda) e le correnti. Per ogni campo, se `incoming`
è diverso da `shown` vince `incoming`, altrimenti resta il valore corrente. Solo se almeno un campo è cambiato le impostazioni
si salvano, normalizzate, e `settingsSet` diventa vero; altrimenti **nessun effetto**. Un campo assente dal payload vale «non
toccato»; uno `shown` che non è un oggetto ripiega sulle correnti.

**D178**: `shown` è ciò che la pagina **mostra**, non ciò che riceve. All'apertura la pagina normalizza i valori e al Salva li
rimanda tutti: senza questa regola, su un Duo un Salva senza tocchi conterebbe come modifica. `Album.pageShownSettings(settings,
fmt)` ripete, nello stesso ordine, le tre regole di `applyRules` in `page.js`:

1. `layout` 1 («Ora grande») con `font` 3 (LECO) → `font` 0 (Anton);
2. `font` 3 → `digit_style` 0;
3. solo con `fmt === 2`: `digit_style` 2 → 1 e 3 → 0, `text_color` 3 → 1 e 4 → 2.

Chi cambia quelle regole nella pagina le cambia anche qui: un pin di `test_page.js` confronta le due parti su 720 combinazioni.

### 3.4 Gli slot alti (D179)

- Si decidono su ciò che la pagina sapeva **all'apertura** (`cfgNoWatch`), non al Salva: coprono anche l'HELLO che arriva a
  pagina aperta. La condizione è `highSlots && (d.watch === null || noWatch) && !full`.
- Valgono solo per i payload della pagina (`webviewclosed`), mai per lo stato del dev server al `ready`.
- Candidati: gli slot liberi dal più alto, esclusi quelli fra le eliminazioni (pendenti o del payload) e, se lo snapshot è
  arrivato nel frattempo, quelli VALID dell'orologio. `order` viene rimappato prima di scrivere i payload. Conta come aggiunta
  anche una foto nuova su uno slot che lo stesso payload elimina; una **sostituzione** su uno slot non eliminato non si sposta.
- Il payload resta com'è se gli slot liberi non bastano (con una riga di log) e, senza log, se una voce aggiunta è «solo
  metadati», se uno slot è insieme aggiunto e tenuto o se le voci superano `MAX_PHOTO_ENTRIES`.

### 3.5 La chiave `galleria.v1.cfg` (D180)

`cfgShown` e `cfgNoWatch` vivono in memoria, ma il telefono può ricreare il runtime del PKJS mentre la pagina è aperta (per
esempio scegliendo una foto, che manda l'app in secondo piano).

- Chiave di `localStorage` **`galleria.v1.cfg`** = `{"shown": {12 campi}, "noWatch": true|false}`. Si toglie all'inizio di
  `showConfiguration`, si riscrive appena calcolati i valori e si toglie a ogni `webviewclosed`, anche con risposta vuota.
- Si legge **solo** in `webviewclosed` e solo se la memoria è vuota. Se manca o non ha la forma attesa vale il ripiego:
  `pageShownSettings` sulle correnti, `noWatch` falso. Una scrittura fallita non blocca la pagina.
- HELLO e sync non la toccano mai; `album.js` non la conosce.
- Un `webviewclosed` arrivato **prima del `ready`** in un runtime ricreato ora crea l'album (`ensureAlbum`), applica e salva;
  la sync parte al `ready`. Nella 1.0.0 lanciava un'eccezione e il Salva si perdeva.

## 4. Verifiche

**Test host**: `make -C test` verde, uscita 0; il giro delle 12:49 del 24/12/2026 è durato 76 s. Il giro intero dopo la
tripwire nuova (13:26) è uscito anch'esso con 0, ma il suo log non è archiviato.

| Test | S18 | Prima (S17) |
|---|---|---|
| `test_datefmt` | 3.734 | 2.341 |
| `test_sync` / build M | 2.256 / 2.436 | 1.983 / 2.163 |
| `test_sync_proto` | 3.676 | 2.596 |
| `test_album.js` | 1.819 | 1.395 |
| `test_sync_engine.js` | 792 | 770 |
| `test_index_retry.js` | 526 | 227 |
| `test_devstorage.js` | 76 | 75 |
| `test_page.js` (sorgenti / inlinato) | 2.910 / 2.935 | 2.694 / 2.719 |
| `test_pipeline.js` | 440 | 439 |
| `pbw_info.py --selftest` | 68 | 55 |
| `galleria_logstats.py --selftest` / `test_logstats.py` | 132 / 313 (15 fixture) | 123 / 295 |

Gli altri test sono invariati. `glosscheck`: allineato (134 chiavi, 810 celle). `test_page.js` ora dura circa 20 s, per le
720 combinazioni di D178 nei due giri.

**Revisioni adversariali**
- **C dell'orologio** — lenti «correttezza» (22/11), «protocollo» e «memoria» (24/12): **nessun difetto**. 64 mutanti dei
  sorgenti: 58 uccisi, 4 equivalenti, 2 sopravvissuti chiusi con test nuovi (un SETTINGS diverso solo in `reserved[]` deve dare
  un ridisegno intero). Prova incrociata C → JS: 4.001 blob generati compilando `settings.h` e `crc.c`, 0 differenze con
  `album.js`, `fakewatch.js`, `parseHello` e `plan`.
- **PKJS** — nel codice lasciato a metà sono stati corretti due difetti veri: `watchSettings` accettava una collisione di
  CRC-16 con `reserved` non nulli; `_highSlots` spostava anche una sostituzione, lasciando un doppione. Poi due revisori: 9
  rilievi, tutti veri (4 su 2 difetti distinti, corretti, il secondo del tutto solo con D180; 3 lacune dei test, chiuse; 2
  residui documentati). 78 mutanti: 64 uccisi, 6 equivalenti, 8 sopravvissuti che erano le 3 lacune. D180: nessun rilievo, 30
  mutanti di cui 28 uccisi e 2 equivalenti.
- **PKJS, lente finale d'insieme** — 555 sequenze casuali da 200 passi. Un solo invariante violato, «foto estranea
  dell'orologio sovrascritta»: 20 segnalazioni, le 11 analizzate vengono tutte da un telefono che non aveva mai visto un HELLO
  (residuo c, §7) e sono giudicate non evitabili. La stessa prova sulla 1.0.0 ne trova 978 in 8 semi. Con `settingsSet` vero
  la sequenza dei messaggi è identica alla 1.0.0 (25 semi × 120 passi). Un rilievo basso, diventato il residuo (f).
- **Pagina** — due revisori, 6 rilievi bassi: 4 corretti nei test e in un commento, 2 rimandati ai documenti. Nell'ultimo giro
  21 mutanti su 21 uccisi.
- **Completezza** — ogni voce della specifica ha codice e test, tranne il cablaggio di B1 e B3 in `ui_time.c` e `main.c`, che
  non si compilano su host: li coprono il collaudo in emulatore (§5.2) e una **tripwire testuale** nuova in coda a `pagecheck`
  (7 `grep` nel `Makefile`; 8 mutanti su copia, tutti presi).

## 5. Collaudi in emulatore e nel browser

Emulatore dell'SDK 4.44 (firmware 4.44.3) salvo dove è detto. Per ogni collaudo un agente con l'emulatore in esclusiva e un
verificatore indipendente sui log grezzi; l'orchestratore ha guardato gli screenshot. Evidenze fuori dal repo in
`~/galleria-gate/s18-2026-11-22/gate/`; quindici scatti sono in `galleria/s18_*.png`, citati qui sotto (provenienza e licenze in
`galleria/README.md`).

### 5.1 Regressione del disegno

Lo stesso gate di S17 su una copia dell'albero: **72 scatti a ora fissa su 72 identici al pixel** a quelli finali di S17; nessun
ERROR né «App fault» nei log.

### 5.2 Il C dell'orologio: 15 prove su 15

- **B1**, 24/12/2026 alle 10:08 con 6.532 passi, lingua del locale finta con l'hook; log `ui_time: lang=0 sep=46 mon=t` (in
  francese `sep=32`):

  | Hook | emery | flint |
  |---|---|---|
  | it | «6.532 100% Thu 24 Dic» — `s18_emery_auto_it_dic.png` | «6.532 100% Thu 24 Dic» — `s18_flint_auto_it_dic.png` |
  | fr | «6 532 100% Thu 24 Déc.» — `s18_emery_auto_fr_dec.png` | «6 532 100% Thu 24 Déc.» |
  | de, pt | «… Thu 24 Dez» | — |
  | es | «… Thu 24 dic» | — |

  Il giorno resta inglese perché in emulatore il pack è en_US. Il confronto con l'italiano **forzato** («Gio 24 Dic») è
  `s18_emery_lang_it_dic.png`: il mese è identico al pixel. Altri mesi visti: «Sat 28 Févr.», «Wed 18 Mars», «Wed 22 Juill.»,
  «Wed 26 Août», «Wed 30 Sept.», «Wed 18 Mär». Controprove: hook 0, 1 e 7 e nessun hook → `mon=p` e «Thu 24 Dec»; hook 2 con
  lingua forzata 3 → `mon=f` e «Do, 24. Dez». Con ExtraLarge nessun crash.
- **Da sapere, non è una regressione**: su flint in francese, con passi a 4 cifre e batteria al 100 %, i mesi lunghi non
  entrano e la data scende al livello senza mese («Wed 30»). Succede uguale con la lingua forzata («Mer 30»): è la regola di
  larghezza che c'era già.
- **B3** (build M), batteria a 80, 80, 60, 60, 40 in carica, 40 in carica, 40, 100: una riga `batt:` e un `draw:` per ogni
  cambio, zero per i comandi identici; in «Ora grande», dove la batteria non si vede, `batt:` a ogni cambio e nessun `draw:`.
  Scatto a 40 % in carica: `s18_emery_batt_40_carica.png`.
- **B2, lato C**: `sync: open(4153/146)` su emery e `(3129/146)` su flint, nessun WARNING; con impostazioni cambiate dagli hook
  il telefono finto si allinea (`crc 0x77d5`) e non manda SETTINGS; con `GALLERIA_DEBUG_OUTBOX=100` escono il WARNING
  `sync: dict_write -> 2, msg 2 incompleto` e un HELLO senza SLOTS ma con SETTINGS, e l'allineamento riesce.
- **Build di riserva 4.33.1** sull'emulatore `--sdk 4.33.1` (**firmware 4.33.2**), emery e flint: parte, `mon=p`,
  `sync: open(4153/146)` su emery e `(3129/146)` su flint, nessun «App fault» — `s18_emery_riserva_4331.png`.
- **Limite delle evidenze**: nelle prove di B1, ExtraLarge e riserva la cattura del log finisce prima dei cambi di data e degli
  scatti. Lì «nessun App fault» e «nessun crash» valgono per l'avvio; dopo, la sola prova è la watchface ancora a schermo con i
  valori giusti. Solo B3 ha il log acceso durante i comandi.

### 5.3 Il telefono nuovo, 1.0.0 contro 1.1.0 (emery)

Orologio con font Staatliches, intervallo di 180 minuti e 3 foto; poi il `localStorage` del telefono finto viene tolto e la flash
dell'orologio resta: è il telefono nuovo. Si salva dalla pagina vera in Firefox headless. La 1.0.0 è il sorgente di `d92b88d`
ricompilato con l'SDK 4.44, non il `.pbw` dello store.

| | 1.0.0 | 1.1.0 |
|---|---|---|
| La pagina mostra | Anton, «ogni 30 min», con la nota «The watch is using its own settings…» — `s18_pagina_telefono_nuovo_100.png` | **Staatliches, «ogni 3 h»**, nessuna nota — `s18_pagina_telefono_nuovo_110.png` |
| Salva senza toccare nulla | parte un SETTINGS da 20 B; al riavvio `layout=0 font=0 … interval=30`: **l'orologio torna ai default** | `payload delta: ok, cambiato false`, nessun SETTINGS |
| L'orologio prima e dopo | `s18_emery_100_prima_salva.png` (Staatliches) → `s18_emery_100_dopo_salva.png` (Anton) | invariato al pixel: `s18_emery_110_dopo_salva.png` |
| Si cambia solo la disposizione | non provato | un solo SETTINGS; al riavvio `layout=2 font=5 sty=0 interval=180`: font e intervallo restano — `s18_emery_110_un_campo.png` |

- Nella coppia della 1.0.0 cambia **anche la foto**, perché l'intervallo è passato da 180 a 30 minuti. La data «Sat 21 Nov» è
  finta. `s18_emery_100_prima_salva.png` e `s18_emery_110_dopo_salva.png` sono lo stesso file al byte: è la prova che con la
  1.1.0 l'orologio è rimasto com'era.
- 1.1.0: le 3 foto dell'orologio restano intatte (0 `PHOTO_BEGIN`, 0 `DELETE`).
- La riga `[album] impostazioni allineate all'orologio (crc 0x77fc)` si è vista in una **prova dedicata** (al secondo tentativo,
  con un'altra watchface installata prima); nella corsa del confronto non compare e l'allineamento è **dedotto** dal CRC di
  partenza del telefono, già `0x77fc`.
- **Pebble 2 Duo (D178)**: orologio con `digit_style` 2 e `text_color` 3; il telefono nuovo si allinea (`crc 0x3a02`, anche qui
  in una prova dedicata) e la pagina mostra «outline only» e «white» — `s18_pagina_duo_specchio_110.png`. **Salva senza tocchi →
  nessun SETTINGS**: l'orologio tiene stile 2 e colore 3.

### 5.4 Flussi del telefono finto

Gli stessi 8 passi F1–F8 di S17: **12 esiti su 12 OK** al primo colpo, in 356 s. Rispetto a S17 cambiano solo le dimensioni di
JS e binari, la lunghezza dello stato della pagina (81.851 → 81.476 caratteri, per i testi nuovi) e i tempi, equivalenti. **7
screenshot su 8 uguali al byte**, compresi tutti e 6 quelli dell'orologio; l'ottavo è la pagina, diversa solo nel blocco
dell'Aiuto.

### 5.5 La pagina nel browser

Firefox headless sull'HTML generato dai sorgenti (84.977 B, identico al byte a quello dentro `config_page.js`), con stati
costruiti dal vero `index.js`.

- **Aiuto** aperto nelle 6 lingue a 360 px (in italiano anche a 400): testi uguali carattere per carattere a `messages.json`,
  nessun `{0}` rimasto, niente tagliato o sovrapposto — `s18_pagina_aiuto_it_360.png`. Avviso `#slow` provato con `openMs` 2150 e
  3 foto nelle 6 lingue.
- **Duo scollegato** (`unknown` con formato 2): le quattro voci «non sul Duo» spente e nascoste, avviso sul contorno sottile,
  riga «Orologio non collegato: foto in bianco e nero» — `s18_pagina_duo_scollegato_it.png`. Controprova con formato 1: tutto
  disponibile.
- **Nota `settings_note`**: presente solo con `settingsSet` falso e CRC dell'orologio diverso; assente per il telefono specchio.
- URL `data:` con 3 foto: 201.947–201.956 caratteri su emery, 178.284–178.285 sul Duo.
- Due note estetiche, **non di S18 e non bloccanti**: in francese a 360 px una didascalia dell'anteprima può andare a capo
  lasciando i due punti a inizio riga (30 chiavi usano lo spazio normale prima di `: ; ? !`); con formato 2 a 360 px la tendina
  «Stile cifre» va sotto la sua etichetta in tutte le lingue (in spagnolo e portoghese anche con formato 1).

**Limiti del collaudo di pagina e telefono finto** (§5.3–§5.5): tutti i Salva passano dal dev server in relay, non dal `webviewclosed` di un telefono vero;
slot alti (D179) e PKJS riavviato a pagina aperta (D180) hanno solo test host; la pagina è stata vista in Firefox desktop, non
in una WebView di telefono; i menu a tendina aperti non si fotografano in headless.

### 5.6 Insidie nuove dell'emulatore e degli strumenti

1. «Telefono nuovo»: al riavvio dell'emulatore la watchface già in flash fa partire il PKJS prima che `pebble install --logs`
   si attacchi, e l'allineamento resta fuori dal log. Per vederlo si installa prima un'altra watchface.
2. La riga `settings: persist …` non stampa `text_color`: per verificarlo serve il CRC.
3. Lo specchio resta nel `localStorage` di pypkjs fra una build e l'altra: per rivedere «impostazioni allineate» serve un CRC
   diverso o un `pebble wipe`.
4. `pebble kill --sdk 4.33.1` esce con 2; il semplice `pebble kill` chiude anche l'emulatore 4.33.1.
5. `tools/build_config_page.py --html-out FILE` riscrive **anche** `src/pkjs/config_page.js`: per generare solo l'HTML
   altrove va aggiunto `--out` verso un'altra cartella.
6. Le build con `GALLERIA_DEBUG_AUTO_LANG` occupano **meno** RAM di quella pulita (29.780 contro 29.952 B su emery): non usarle
   per misurare il budget.
7. `pebble build --sdk 4.33.1` collega con il linker trovato nel `PATH`, quello dell'SDK attivo 4.44: oggi è innocuo, i due SDK
   hanno lo stesso gcc/ld 14.2.1.
8. Con `GALLERIA_DEBUG_INTERVAL=1` il telefono rifiuta il blob dell'HELLO (intervallo fuori lista): lo specchio non si prova
   con quella build.

## 6. Numeri

Misurati il 24/12/2026; statico = «Total footprint in RAM» della build pulita senza define.

| | emery | flint |
|---|---|---|
| **Statico, SDK 4.44 (release)** | **29.952 B** | **29.840 B** |
| Statico, SDK 4.33.1 (riserva) | 29.844 B | 29.732 B |
| Statico prima di S18, SDK 4.44 / 4.33.1 | 29.408 / 29.300 B | 29.296 / 29.188 B |
| Risorse (invariate) | 176.668 B | 50.596 B |
| **Heap libero dopo il primo render**, SDK 4.44, fw 4.44.3, «Ora in alto» con Anton | **41.300 B** | **24.020 B** |
| lo stesso in S17 | 41.868 B | 24.588 B |
| Heap, build di riserva 4.33.1, fw 4.33.2 | 41.404 B | 24.124 B |
| Heap in «Ora grande», S18 / S17 | 37.372 / 37.940 B | 23.600 / 24.168 B |

- **+544 B** di statico su entrambe le piattaforme e con entrambi gli SDK: `.text` +504, `.bss` +40. I pezzi più grandi:
  `prv_auto_month` +124, `gal_lang_from_locale` +78 (non più inline), `datefmt_auto_month` +64, `sync_proto_handle` +52; in
  `.bss` `s_hello_settings` +20 e `s_queue` +16. Unico import nuovo: `strcmp`, presente anche nell'SDK 4.33.1.
- Budget rispettati: statico ≤ 40 KB, heap ≥ 40 KB su emery in «Ora in alto» (O1). **«Ora grande» invece è sotto la soglia di guardia di
  D28** («sotto 38 KB in B si ridiscute»): su emery 37.372 B con Anton (37.940 in S17), 36.864 con Barlow, 35.764 con Francois
  One (36.332 in S17). Da ridiscutere con l'utente (`apps/galleria/PIANO.md` §7.1).
- `sync: open(4153/146)`, costo 4.400 B di heap su emery (era 4.376); `open(3129/146)`, 3.376 B su flint (era 3.352).
- Stack: il percorso del tick passa da 144 a 232 B all'ingresso della `strftime` della sonda; il massimo resta il percorso
  della foto dall'inbox (492 → 500 B); frame più grande 120 B.
- `.pbw` candidato (SDK 4.44): 1.123.763 B; `pebble-js-app.js` 383.595 B (era 367.885). Avvisi di build: i soliti 2 del linker.
- Pagina inlinata **84.977 B** (era 85.058; margine 1.039 B sull'avviso soft di 86.016, tetto 98.304), modulo `config_page.js`
  87.751 B (era 87.832), pagina in base64 113.304 caratteri (era 113.412).
- `messages.json` 39.495 B (era 39.776), `i18n.js` 36.197 B (era 36.482), dizionari nell'hash 36.584 caratteri (erano 36.959);
  134 chiavi × 6 lingue.

## 7. Residui accettati e limiti

Residui noti, accettati **senza codice**:

- **(a)** Una foto locale mai inviata ed eliminata prima di qualunque HELLO lascia il suo slot fra le eliminazioni: al primo
  HELLO cancella la foto che l'orologio avesse lì. C'era già prima di S18; gli slot alti lo rendono più raro.
- **(b)** Telefono specchio con due orologi, di cui uno ancora alla 1.0.0 e ai default: la nota «l'orologio usa le sue
  impostazioni» può mancare.
- **(c)** Slot liberi insufficienti: le foto restano dove le ha messe la pagina (una riga di log), quindi possono ancora
  coprire una foto dell'orologio.
- **(d)** Solo emulatore: con `--settings`, o dopo un Salva della **pagina di prova** con le impostazioni, il dev server
  ripropone tutti i campi a ogni `ready`, senza `shown`, e può partire un SETTINGS che nessuno ha chiesto; un Salva della config
  page vera in relay non lo fa. `--settings` con valori uguali ai correnti non manda più SETTINGS (`tools/README.md` §11).
- **(e)** LECO con stile diverso da 0 sull'orologio (solo con gli hook o il dev server): la pagina mostra 0 e, cambiando solo il
  font, lo stile ricompare.
- **(f)** La nota «L'orologio usa le sue impostazioni: queste valgono quando tocchi Salva.» compare solo finché il telefono non è
  né autorità né specchio (orologio ancora alla 1.0.0, blob rifiutato, pagina aperta prima del primo HELLO con uno snapshot
  vecchio). In quello stato un Salva **senza** modifiche non manda più nulla; appena si cambia un campo partono tutti i valori
  mostrati. È transitorio: PKJS e app dell'orologio viaggiano nello stesso `.pbw`.
- **Prima di qualunque HELLO**: se si salva con un'impostazione toccata, gli altri campi partono dai default del telefono, come
  nella 1.0.0.

Limiti:

- Le prove «prima di qualunque HELLO», «HELLO a pagina aperta» e «PKJS riavviato a pagina aperta» esistono **solo su host**
  (`test_index_retry.js`, casi u, u2, y1–y8). Non è provato che Android o iOS ricreino davvero il runtime a pagina aperta.
- Con due HELLO in coda e un SETTINGS applicato fra i due, il primo esce con il CRC vecchio e il blob nuovo (buffer statico): il
  telefono lo scarta e si riallinea al successivo. Dedotto dal codice, mai riprodotto; è lo schema già accettato di `s_slots_buf`.
- **Due telefoni** (D134): se entrambi hanno salvato impostazioni proprie vince l'ultimo che si collega.

## 8. Release 1.1.0: esito, rischio e testi

**Esito: pubblicata il 24/12/2026 alle 14:17**, su richiesta dell'utente, che conosceva le riserve qui sotto e ha scelto di non
aspettare la prova sull'orologio reale. Build pulita con l'SDK 4.44, controllo di D170 con uscita 0, `pebble publish --pbw`, poi
`PATCH` della descrizione; l'API pubblica dà la 1.1.0 con le sue note (657 caratteri), la descrizione nuova (887), titolo e
immagini invariati. **Il record completo sta in `apps/galleria/store/PUBLISH.md`, in testa**; i testi in
`store/description.txt` e `store/release_notes_1.1.0.txt`. Il controllo di D170:

```bash
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 1 --max-fw-min 4.44.3 --expect-version 1.1.0 build/galleria.pbw
```

La riserva 4.33.1, con le attese `--expect-sdk 5.106 --expect-manifest legacy --max-fw-min 4.32.0 --expect-version 1.1.0`, lo
passa anch'essa (al banco, 24/12/2026).

**Che cosa si è imparato pubblicando** (pebble-tool 5.2.0):
- con `--pbw` il tool non compila e non lancia l'emulatore, ma **non confronta UUID e versione** del `.pbw` con
  `package.json`: la versione la controlla prima `pbw_info.py --expect-version`, l'UUID si legge a mano in `appinfo.json`
  (`unzip -p build/galleria.pbw appinfo.json`);
- la release non tocca titolo, descrizione, icone e screenshot: la descrizione vuole il `PATCH`;
- la richiesta **non è idempotente** e l'API pubblica può restare indietro di qualche decina di secondi (cinque secondi dopo dava
  ancora la 1.0.0): dopo un errore o un timeout si guarda l'API, non si rilancia il publish;
- per la verifica finale serve il confronto esatto prima/dopo: il `grep -m2` che stava nella ricetta di
  §0.1 non leggeva mai il titolo (ricetta corretta il 24/12/2026);
- `pebble-js-app.js.map` dentro il `.pbw` contiene un percorso assoluto dell'SDK (`/home/<utente>/...`), scritto dal webpack
  dell'SDK: nessuna credenziale né email.

**Il rischio di D168.** Le app si aggiornano da sole a ogni sync del locker, l'aggiornamento automatico del firmware è spento di
serie, né lo store né l'app del telefono filtrano per firmware (S17 §3). Chi ha la 1.0.0 su PebbleOS ≤ 4.44.2 riceve quindi la
1.1.0 e **la watchface non parte**: compare «This app requires a newer version of the Pebble firmware.», che torna 30 s dopo ogni
Indietro, anche dopo un riavvio. Quanti siano questi orologi non è noto.

**Le vie d'uscita.**
- **Per l'utente bloccato**: scegliere un'altra watchface da «Watchfaces» entro circa 30 s, prima che il riquadro ritorni
  (Galleria resta «Active» ed è l'ultima voce: serve Su), oppure aggiornare PebbleOS dall'app Pebble. Verificato in QEMU su
  4.44.2 (S17 §3).
- **Per noi**: una release successiva compilata con il **4.33.1** di riserva (D169), la sola che possa riportare la watchface su
  quegli orologi. Il numero va nel formato `major.minor.0`: in pratica **1.2.0**, non 1.1.1, che sarebbe timbrata «1.1» come la
  1.1.0 (`store/PUBLISH.md`, «Ritorno indietro»); le 20 foto, proposte per la 1.2.0, passerebbero allora al numero dopo.
  Mettere la 1.1.0 in bozza («Mark Draft») al più ferma i nuovi download. Nessuna delle due strade è mai stata provata.

**Riserve sui testi dello store**, dette all'utente prima di pubblicare e valide per i testi ora online: il mese in automatico è verificato solo con l'hook,
mai con un language pack vero, e sul Duo in francese, con passi a 4 cifre e batteria al 100 %, cade in 5 delle 6 date provate; le
foto negli ultimi slot liberi sono provate solo su host; la descrizione dice «pick another watchface» senza il limite dei 30 s;
«Photo upload tested on Android and iPhone» è vero per le versioni precedenti (iPhone il 06/09/2026, con la 0.2.0), non per la
1.1.0.

## 9. Decisioni D168–D180

| # | Presa da, quando | Decisione | Rovescia o prende |
|---|---|---|---|
| **D168** | utente, 22/11/2026 | Dalla 1.1.0 la release si compila con l'**SDK 4.44** (timbro 5.110): parte **solo su PebbleOS ≥ 4.44.3**. L'orchestratore l'aveva sconsigliata; rischio e vie d'uscita in §8. | rovescia D162 per le release; supera D159 |
| **D169** | orchestratore, 22/11/2026 | L'SDK **4.33.1 resta** installato e in CI come **build di riserva** (fw ≥ 4.32): è il solo ritorno indietro credibile. Il codice continua a compilare con entrambi: **niente API nuove del 4.44**. | modifica D166 (i ruoli nella matrice) |
| **D170** | orchestratore, 22/11/2026; `--expect-version` il 24/12/2026 | Controllo di release: `pbw_info.py --expect-sdk 5.110 --expect-manifest 1 --max-fw-min 4.44.3 --expect-version 1.1.0`, uscita 0. `--expect-version` confronta `versionLabel` e ferma una release con `package.json` non aggiornato. | aggiorna D165 |
| **D171** | utente, 22/11/2026 (la versione) | Versione **1.1.0**. Conseguenza scritta dall'orchestratore: la descrizione dello store dice «PebbleOS 4.44.3 or newer» e perde il capoverso «Slow to start…». | — |
| **D172** | utente, 22/11/2026, confermata il 24/12/2026 | Modelli: **Fable = orchestratore e codice C dell'orologio; Opus = tutto il resto** (analisi, lenti, scettici, test anche sul C, PKJS, pagina, strumenti, documenti). | risponde a D149; sostituisce i 4 livelli del 05/09/2026 |
| **D173** | orchestratore, 22/11/2026 | B1, mese della data in automatico: sonda su dicembre, tabella `MON` se il pack risponde `"Dec"`, nessuna cache; inglese e locale sconosciuti senza sonda; log `mon=f\|t\|p`; hook `GALLERIA_DEBUG_AUTO_LANG` (§2.1). | prende D155 |
| **D174** | orchestratore, 22/11/2026 | B2: l'HELLO porta le impostazioni dell'orologio (tupla `SETTINGS`, 20 B, dopo `SLOTS`), outbox **146 B**, `SYNC_HELLO_VALUE_BYTES` **89**. Sul telefono specchio, fusione a tre vie, slot alti (§2.2, §3). | prende D156 |
| **D175** | orchestratore, 22/11/2026 | B3: `batt:` solo se percentuale, carica o spina cambiano (l'avvio logga sempre); nessun formato e nessun ridisegno se percentuale e carica sono invariate (§2.3). | prende D157 |
| **D176** → 27/12/2026 (S23): superata da **D269** e **D275** dove parla dell'avvio lento e della reinstallazione; restano il requisito «PebbleOS 4.44.3» e «niente tempi» | orchestratore, 22/11/2026 | B5/B6: `help_sync`, `help_why`, `fix_lead`, `fix_tail`, `slow_lead` riscritti nelle 6 lingue: niente tempi in `help_sync` e `fix_tail`, niente promesse di sicurezza, requisito «PebbleOS 4.44.3» (§2.4). | supera D85, prende D153, attenua D158 |
| **D177** | orchestratore, 22/11/2026 | B8, pulizie: via `ui_time_band_height()`, nessun ridisegno con impostazioni identiche, messaggi di `pipeline.js` in inglese, commenti «Insieme all'ora», G45, regole del Duo su `fmt === 2` (§2.5). | — |
| **D178** | orchestratore, 24/12/2026 | `shown` è ciò che la pagina **mostra**: `Album.pageShownSettings(settings, fmt)` replica le tre regole di `applyRules` e `index.js` la usa per `cfgShown` (§3.3). | completa D174 |
| **D179** | orchestratore, 24/12/2026 | Slot alti decisi su ciò che la pagina sapeva all'**apertura** (`cfgNoWatch`), non al Salva; con lo snapshot arrivato nel frattempo i candidati escludono gli slot VALID dell'orologio (§3.4). | completa D174 |
| **D180** | orchestratore, 24/12/2026 | `cfgShown` e `cfgNoWatch` sopravvivono a un riavvio del PKJS a pagina aperta con la chiave `galleria.v1.cfg`; un `webviewclosed` prima del `ready` viene applicato (§3.5). | completa D178 e D179 |

**D163 resta** (`"manifestVersion": 1`): la v2 vuole prima il gate della pagina sul telefono (S17 §4).

## 10. Non fatto e prossimi passi

**Non fatto**
- **Nessuna prova sull'orologio reale né su telefoni veri per la 1.1.0**, uscita senza: il mese con un language pack italiano vero, l'evento
  della batteria sul PT2 con 4.47.2, lo specchio con l'app Pebble (Android e iPhone), l'HELLO da 146 B attraverso l'app vera.
- Il gate P01–P20 sul telefono (mai fatto), O5/O6 (F11), P15 su iPhone: come prima.
- La build di riserva 4.33.1 non è stata provata su un'immagine 4.44.2, solo sul 4.33.2 dell'emulatore.
- «Mark Draft» e una release dalla build di riserva non sono mai stati provati.
- Tag `v1.1.0` e commit del record della release: solo su richiesta dell'utente → 24/12/2026: fatti, tag `v1.1.0` su `1885716`.
- I tre screenshot flint rifatti il 20/09/2026 restano da caricare dalla dashboard (utente).

**Fatto dopo la prima stesura (24/12/2026)**, su richiesta esplicita dell'utente: commit `27fbced` su `main` (S17 e S18 insieme,
90 file: 69 modificati e 21 nuovi) e push su `origin/main`. **Primo giro della CI a due SDK: verde**, dalle 13:01:48 alle 13:03:39
UTC, 7 job su 7: Galleria, `hello-emery` e `heapprobe` con il 4.44 e con il 4.33.1, più `make -C test`.

| Galleria in CI | Statico emery / flint | Timbro | Firmware minimo | `pbw_info.py` |
|---|---|---|---|---|
| SDK 4.44 (release) | 29.952 / 29.840 B | 5.110 | 4.44.3 | ok (`versionLabel` 1.1.0, `manifestVersion` 1) |
| SDK 4.33.1 (riserva) | 29.844 / 29.732 B | 5.106 | 4.32.0 | ok |

Poi, lo stesso giorno alle 14:17 e sempre su sua richiesta, la **pubblicazione** e il `PATCH` della descrizione (§8); infine,
sempre su sua richiesta, commit e push del record della release e tag `v1.1.0` su `1885716`, il commit dal cui albero pulito è
stato compilato il `.pbw` pubblicato.

**Prossimi passi**: (1) installare la 1.1.0 pubblicata sul PT2 e guardare le quattro cose della prima voce; (2) ascoltare le
segnalazioni di chi resta su PebbleOS ≤ 4.44.2 (§8, vie d'uscita); (3) ridiscutere con l'utente l'heap di «Ora grande» sotto
la soglia di D28 (§6).

## 11. Come è stata condotta la sessione

**Due tempi.** Il **22/11/2026** sera: inventario, decisioni dell'utente, sei dossier di progetto con scettico, specifica unica,
codice C scritto dall'orchestratore, lente «correttezza» sul C, testi tradotti e rivisti. Tre scrittori (PKJS, pagina, test del
C) erano al lavoro quando l'utente ha messo tutto **in pausa alle 19:47**, con i file a metà; stato e diff sono stati
fotografati. Il **24/12/2026**: albero identico al byte alla fotografia, quindi ripresa. Chi riprendeva un file doveva
**verificarlo riga per riga contro la specifica**, non fidarsi: così sono usciti i due difetti del PKJS di §4. A lavoro finito
l'utente ha chiesto commit e push (`27fbced`, CI verde, §10) e poi la pubblicazione, fatta alle 14:17 (§8), e infine la
chiusura del record (commit, push e tag `v1.1.0`, §10).

**Regola dei modelli (D172).** *Alta* → **Fable**: specifica e contratti, codice C dell'orologio, D178–D180, triage dei rilievi,
controllo degli screenshot. *Tutto il resto* → **Opus**: completamento di PKJS, pagina e test del C, revisori e mutanti, lenti sul
C, collaudi e verificatori, strumenti, documenti. Nessun subagente Fable.

| Workflow del 24/12/2026 | Agenti | Token dei subagenti | Durata |
|---|---|---|---|
| Completamento (PKJS, pagina, test C; lenti memoria e protocollo) | 13 | 2,26 M | 42 min |
| Collaudo del C in emulatore e verificatore | 2 | 0,33 M | 32 min |
| D180 e strumenti | 5 | 0,77 M | 15 min |
| Lenti finali e scettici | 4 | 0,76 M | 21 min |
| Collaudo del lato telefono, pagina nel browser, verificatore | 3 | 0,58 M | 23 min |
| Documenti (verifica della scheda dei fatti, 8 redattori, 4 revisori, 6 correttori, controllo finale) | 22 | 4,97 M | 17 min |
| Rifiniture finali dei documenti (redattore e verificatore) | 2 | non misurato | non misurato |
| Registrazione del commit e della CI | 2 | 0,25 M | 2,6 min |
| Preflight della pubblicazione | 3 | 0,38 M | 1,5 min |
| Record della release | 5–6 | non misurato | non misurato |

Il 22/11/2026: inventario 28 agenti (4,36 M), dossier di progetto 12 agenti (1,49 M), due workflow interrotti alla pausa (4 + 4
agenti, 0,58 M + 0,56 M).

**Materiale di lavoro**, fuori dal repo, in `~/galleria-gate/s18-2026-11-22/`: `SPEC.md` (specifica unica), `FATTI.md` (scheda dei
fatti, da cui vengono i numeri di questo documento), `dossier/`, `pausa/`, `ripresa/` (esiti dei workflow, log di test e build,
`.pbw` candidati), `gate/` (script ripetibili ed evidenze dei collaudi).
