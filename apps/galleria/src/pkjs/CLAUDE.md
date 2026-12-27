# CLAUDE.md — Galleria, lato telefono: config page e anteprima (`apps/galleria/src/pkjs`)

Spostato da `apps/galleria/CLAUDE.md` il 20/11/2026: valgono tutte le regole di quel file e di quello di radice. I percorsi
`docs/…` e `tools/…` sono relativi alla radice del workspace, `test/`, `i18n/`, `store/` ad `apps/galleria`. I conteggi dei
test li dà `make -C test`; qui solo i principali, a S23 (27/12/2026): `test_page.js` **3.899** (sorgenti) / **3.924**
(inlinato), `test_formats.js` **4.264**, `test_album.js` **2.682**, `test_sync_engine.js` **1.017**, `test_index_retry.js` **777**,
`test_pipeline.js` **576**, `test_preview.js` **3.724** e `test_preview_oracle.js` **41** (nuovo, bersaglio `previewtest`).

L'**aspetto dell'ora foto per foto** (AF, D205–D221, `docs/design/galleria-af-aspetto-per-foto.md` §3–§4) è la **1.3.0**, mai uscita da sola:
è online dentro la 1.4.0 dal 27/12/2026, mai provato dal vivo; la 1.2.0 non ce l'ha. Le regole per non romperlo sono qui sotto, nelle voci «AF».

Il **formato 3, raw6r**, cioè la foto del Pebble Round 2 (dalla 1.4.0), lo conoscono `album.js`, `devserver.js` e il motore di sync (S21, D231,
`docs/design/galleria-s21-round2.md` §5) e, da S23, anche la pagina (D263–D277, `docs/design/galleria-s23-round2-pagina.md`). Tutto provato solo
su PC e in emulatore. Regole nelle voci «S21» e «S23».

- **Config page** — struttura (id, CSS, sezioni, footer, tessere, ARIA) in `docs/design/galleria-s6-config-page.md`, design §6
  e `docs/design/galleria-s13-ux-casual.md` §13–§14; per ciò che è cambiato in S23 (editor e tessere tonde, foto di un altro orologio, Aiuto) vince
  `docs/design/galleria-s23-round2-pagina.md` §4, §6 e §7: S6 descrive ancora `#slow`. **Non duplicarla qui**; qui solo tripwire e regole che fanno sbagliare.
  - Sorgenti ES5 in `src/pkjs/config/` (niente `localStorage`, niente risorse esterne, nessun backtick: vengono inlinate in
    una stringa); **`config_page.js` generato** da `tools/build_config_page.py` (mai a mano; `make -C test pagecheck` prima di
    `pebble build`). S7: `state.v` obbligatorio = 1, miniatura facoltativa, `title` sui nomi, `scrollIntoView` dell'editor,
    regola dei pulsanti disabilitati che deve VINCERE la cascata (`test_page.js` §4e ha un motore minimo di specificità: un
    pulsante nuovo vuole una voce in `FAM_BTN`).
  - **Dopo ogni modifica alla pagina rilanciare anche `make -C test csptest`** (S20/D196, ~28 s sulle tre piattaforme, fuori da `all`): con il manifest 2
    l'app Pebble apre la pagina sotto una CSP, e `tools/galleria_csp_check.py` pretende stesso ritorno e stessi screenshot con e
    senza. Gira in Firefox, non nella WebView di Android: decide la prova sul telefono.
  - **Chi tocca la pagina, `album.js` o `index.js` lancia anche i passi con la pagina vera** (S23/D272; emulatore in esclusiva, fanno `pebble wipe`): `gate_round.sh <etichetta> P1 P2 P3 P5 P4`,
    `gate_round.sh <etichetta> D0 D1 D2 D3 D4 D5 D6 D7 D8` e `gate_flows.sh <etichetta> F4 F6 F6.flint`. `P`, `D` e `F6.flint` girano solo se scritti nel comando: senza, un esito verde non dice
    niente della pagina con un Round 2 o con un Duo, né dei due orologi (`tools/gate/README.md`, «La pagina vera e i due orologi»).
  - **Peso** (S23, 27/12/2026): HTML inlinato **93.085 B** (modulo `config_page.js` 96.090 B; erano 90.798 / 93.767 in AF, 84.977 / 87.751 nella 1.2.0);
    **tetto 96 KB = 98.304 B** (D43) → margine **5.219 B**. L'**avviso soft** oltre **84 KB = 86.016 B** è superato: accettato
    (D212), quindi oggi `build_config_page.py` lo stampa a ogni giro ed è atteso; la soglia dell'avviso non è stata cambiata.
    Leva a costo zero: i commenti a fine riga di
    `page.js`/`page_core.js` su righe proprie (l'inliner toglie le righe di commento intere, NON i commenti in coda al codice:
    38 spostati in UX-3 = −2.250 B). Il vincolo che lega davvero è la lunghezza dell'URL
    sul telefono: misurare la pagina a ogni aggiunta.
  - **URL `data:`** (D44): `data:text/html;charset=utf-8;base64,` + `b64.encodeUtf8Std(html)` + `#` + hash base64url (ripiego
    per una WebView che non aprisse la forma base64 = una riga in `index.js`, commento sopra `showConfiguration`). Misure del
    **14/09/2026**, con la pagina di allora (85.476 B) — in S14 la pagina cala di 418 B e la sua parte base64 passa da 113.968 a
    113.412 caratteri (in S18, con 84.977 B, a 113.304; in AF, con 90.798 B, a **121.064** = ⌈90.798 / 3⌉ × 4), quindi i totali qui sotto sono storici.
    **Oggi (S23), ad album vuoto con l'orologio già visto: 212.275 caratteri su emery / 188.608 su flint / 212.276 su gabbro** (inizio S23: 208.073 / 184.407 / 208.075),
    già oltre il più lungo mai aperto su un telefono vero (209.247): non provato. La spia `URL_MAX` di `test_index_retry.js` (caso `ab6`: 215.000 / 191.000 / 215.000) ferma una
    crescita non voluta; con 12 foto non rimisurato a pagina finita. Il 14/09, album vuoto:
    **195.223 caratteri su emery / 171.556 su flint** (36 di prefisso + 113.968 di pagina + 1 + hash 81.218 / 57.551); **con 12
    foto e miniature vere 221.703 / 198.020, caso peggiore con miniature al tetto 292.908 / 269.225** (calcolo con i moduli veri
    in `~/galleria-gate/ux/ux4/mkurl12.js`, archivio locale fuori repo: il dev server non manda miniature e in emulatore il PKJS
    apre sempre il dev server, quindi l'URL si ricava dalla formula di `index.js`; ⚠️ **18/10/2026: quell'archivio
    `~/galleria-gate/ux/*` sta nel Cestino dal 18/09/2026** (`~/.local/share/Trash/files/galleria-gate/`, pulizia del
    repo): finché non viene svuotato si recupera con un `mv`; un sostituto di `mkurl12.js` è
    `~/galleria-gate/fw-2026-10-18/work/lens_cons_phone/mkurl.js`, che con la pagina della 1.0.0 dà **194.693** caratteri ad
    album vuoto su emery e 221–230 k con 12 foto vere, ≈ +2,2–2,9 k per foto, 8,2 k nel caso peggiore). Tetto Android 2 MiB (198–201 k aperti il 06/09, **209.247 il 19/09 con 5 foto**); iPhone aperto con 128–138 k il 06/09, **mai oltre**: gate zero D59 con 12 foto da fare dall'utente (runbook UX-4);
    se non regge, le leve sono l'RLE delle maschere (×2,86, −28 k) o mandare solo il font scelto. Hash =
    `b64.encodeUtf8(JSON(configState()))` (`index.js`): impostazioni, foto, ordine e snapshot dell'album più `platform`, `fmt`, `cap_kb`, `dev`,
    `lang_auto`, `i18n` (**tutti e sei** i dizionari: **43.840** caratteri, S23; 42.690 in AF, 36.584 nella 1.2.0), `masks`, `preview_time`; AF: le foto escono da
    `album.pagePhotos()` e lo snapshot da `pageWatch()`, senza `looks`. Payload delta `{v:1, settings, order, deleted, photos, looks?}` con **un solo
    formato per foto** (quello dell'orologio); `looks` manca se nessun aspetto è stato toccato; lo snapshot dell'HELLO si aggiorna con gli esiti della sync.
  - **Formato della pagina** (S23/D263, `pageFmt` in `index.js`): `gabbro` 3, `flint` 2, ogni altra piattaforma nota 1; a orologio scollegato vale quello dell'ultimo
    HELLO. Con il formato 3 le maschere delle cifre sono quelle di emery, sotto la chiave **`emery`**. Lo snapshot va alla pagina **solo se è del suo formato**;
    altrimenti `watch` è nullo e valgono gli slot alti (casi `aa*` e `ab*` di `test_index_retry.js`).
  - **i18n** (S10 D35/D36, S11 D39, UX-3 D116, **S14 D137/D141**, **AF**, **S23**): **148 chiavi × 6 lingue** in `i18n/messages.json`
    (46.249 B), `src/pkjs/i18n.js` = `test/fixture_i18n.js` **42.743 B** (S23: via `slow_lead` e `fix_step_1`…`fix_step_4`, in coda `help_steps`, `watch_fmt_round`,
    `msg_removed_other`, `photos_cap_other`; **una chiave che la pagina non usa ferma `build_config_page.py`**, quindi testo e uso si aggiungono insieme. AF: 15 chiavi in coda alle 134 di prima, nessuna tolta, riscritto solo
    l'italiano di `preview_note_leco`; cambio lingua istantaneo nella pagina; S14: fuori
    `font_prev`/`font_next`, dentro `opt_layout_a_bottom`, riscritte `lbl_info_row` «Insieme all'ora», `preview_note_info`
    «sopra o sotto l'ora» e `opt_font_leco` «Font di sistema (tranne Ora grande)»; **S18/D176: nessuna chiave nuova**, riscritte nelle 6 lingue
    `help_sync`, `help_why`, `fix_lead`, `fix_tail`, `slow_lead` — niente tempi in `help_sync`/`fix_tail`, niente promesse di
    sicurezza, il requisito «PebbleOS 4.44.3» in `help_why`). I sorgenti usano **chiavi**
    (`T('chiave')`, `T('chiave', a, b)` con `{0}`/`{1}`, `data-i18n`/`data-i18n-title` su nodi di testo vuoti) e il passo i18n
    le sostituisce con l'**indice**: nessun testo e nessun nome di chiave nell'artefatto, chiave inesistente = errore. ⚠️
    **`T()` vuole la chiave LETTERALE nella chiamata**: il passo converte solo `T('nome'` e `data-i18n="nome"`; `T(KEYS[k])`
    nell'artefatto non viene convertito e `GalI18nKeys` non esiste → si vedrebbe il nome della chiave (tenere array di TESTI
    `[T('a'), T('b')]`). AF: un testo che **cita un'etichetta** della pagina la riceve come parametro, mai scritta nel dizionario
    (`T('preview_cap_all', T('lbl_for'))` con «{0}» nella chiave), così non resta indietro se l'etichetta cambia; mai `T('nome')` in un commento a fine riga.
    Chiavi solo dev/prova e `err_*` (nel `title` di `#msg`) cablate in inglese (D72, D83);
    lessico unico di S13 §2.2 e §12 («le tue foto», «Foto N» = posizione visibile, «Togli», mai
    slot/album/vetro/watchface), option minuscole (D68); i pin dei test passano da `Tit('chiave')` (U-02: mai testi italiani
    cablati in `test_page.js` salvo i 3 load-bearing); select «Lingua (pagina e data)» = ultima riga visibile in `#misc` (D49);
    glossario S10 §3 con la tripwire `glosscheck` (D132).
    **Pin dei testi dell'Aiuto** (`test_page.js`, S18): `LANG_PIN` ha un campo con un nome per ogni regola (S23): vietati `sicuro`,
    `tempo` e `lento` (l'avvio lento non si nomina più); pretesi `condizione` (le foto si possono perdere, per tutti gli orologi), `ultima`, `salute`, `permessi` e `consenti`; `FW_MIN = '4.44.3'` è il
    PebbleOS minimo che `help_why` deve dire: se cambia il firmware minimo della release si cambiano **insieme** la costante e le sei
    lingue di `help_why`.
  - **Avviso «si avvia lentamente» tolto** (S23, D244, D269): via `#slow` e l'hook `--open-ms`. `OPEN_MS` resta nell'`HELLO`, nel log e nello snapshot, ma la pagina non lo guarda più.
  - Aiuti sotto «Stile cifre»: `#s_style_hint` **solo con stile 1 o 2 (a contorno) E font 0–2** (in `applyRules`, D98; AF: sui valori effettivi);
    `#styleFlintHelp` solo con `fmt === 2` e stile trasparente (R13: anello di 1 px; S18/D177: prima `platform === 'flint'`).
- **Anteprima della watchface** (S12, D43–D48; zero C): `#wfPrev` con il canvas `#wfPreview` (400×456 emery / 288×336 flint / 520×520 gabbro a ×2,
  `image-rendering: pixelated`, mostrato a 200/144/260 px CSS; sul tondo è trasparente fuori dal cerchio), ultima voce di «Aspetto dell'ora».
  - **Che cosa mostra (AF, invariante di D210)**: sempre ciò che le tendine stanno cambiando. `pvTile()` sceglie la foto (quella di «Vale per»;
    con «tutte le foto» quella dell'occhio, ma solo se non ha scelte sue) ed `eff()` i valori. Una foto già
    salvata non ha pixel nella pagina: **solo le cifre** su fondo neutro, con una didascalia che lo dice (D213: niente miniatura
    ingrandita; confermato dall'utente, D262); con il Font di sistema resta la sola nota.
  - **Anteprima rotonda** (S23/D266): `preview.js` porta la geometria di `ui_time_rnd.h`; `LAYOUT.gabbro` è una **copia** delle righe del C e cambia con loro. Il cerchio ha una
    formula sola in tutta la pagina, `roundMinX` di `pipeline.js`: mai scriverne un'altra. `previewtest` confronta l'anteprima con `ui_time.c` vero, pixel per pixel, sulle tre
    piattaforme: se diventa rosso dopo un cambio del C, è `preview.js` a essere indietro.
  - ⚠️ 1:1 solo con `#wfPreview { box-sizing: content-box; width: auto; max-width: 100% }` e `cv.style.width = r.width/2`:
    senza `content-box` il `border-box` globale lascia 198 px e l'anteprima non è 1:1 (503 pixel diversi; con la regola giusta
    la riga «12» è identica all'emulatore, 1.541 pixel bianchi, `docs/design/galleria/s12_*.png`).
  - `preview.js` (modulo puro, UMD come `pipeline.js`): foto con i pixel esatti + ora campione **«12:34»**, porting di
    `prv_compute_layout`/`prv_grid_steps`/`prv_place_row_fit`/`prv_layout_time`/`ui_digits_draw`, di `luma.c` (colore automatico
    **a freddo**, senza isteresi) e di `prv_apply_text_style`; **non** mostra riga info, AM/PM, Quick View e ExtraLarge; la
    **griglia è sempre quella a 24 h** (il PKJS non conosce `clock_is_24h_style()`: cambia davvero solo flint + Bebas in A, passo
    26 invece di 28 e riga 116 px invece di 124). Pixel solo delle foto aggiunte in sessione (`G.pixels`/`G.pvSlot`, occhio sulle
    tessere `kind === 'new'`, D47); **LECO**: in A sola foto, in B cifre Anton (`prv_load_strips`: `strip_b = sprite ? strip : 0`);
    qualunque errore degrada a «Anteprima non disponibile» senza rompere la pagina.
  - **Maschere** (D45, `digit_masks.js` 121.107 B, solo il riempimento a 1 bit): nell'hash **solo la piattaforma collegata e solo
    i glifi di `preview_time`** più il solo `w` degli altri digit (`prv_grid_steps` misura la cifra più larga fra le 10: senza le
    larghezze flint Staatliches A sbaglia il passo di 1 px); modulo assente o malformato → `masks: null` e sola foto (un font
    malformato non viaggia come sottoalbero vuoto). Bundle PKJS `build/pebble-js-app.js` **426.928 B** (S23, 27/12/2026, SDK
    4.44; 412.646 B in S21, 408.197 B in AF, 383.595 B in S18, 367.885 B in S17, 367.502 B in S14; fino a S17 la crescita rispetto a S10 era tutta `digit_masks.js` + la pagina, in
    S18 è `album.js`, `index.js` e `sync.js`).
- **Aspetto per foto nella pagina (AF, D205–D221): regole per chi tocca `page.js`/`page_core.js`**:
  - **L'aspetto sta sulla TESSERA**: `look` (scelte di adesso) e `look0` (com'erano all'apertura o alla nascita), mai in una mappa per slot:
    muore con lei e uno slot riusato non eredita niente. `forT` = di chi sono i valori nelle quattro tendine (`null` = tutte le foto, una
    tessera, `draft` = la foto nell'editor); si cambia solo con `setFor`, salvo `addOk`, che passa la scelta dalla bozza alla tessera nuova.
  - **`readSettings()` rende SEMPRE le impostazioni generali** (con una foto scelta le prende da `gen0`): mai leggere
    `el('s_layout'|'s_font'|'s_digit_style'|'s_text_color').value` per costruire il payload, o un Salva scrive l'aspetto di una foto su tutte. Per
    ciò che si vedrà sull'orologio c'è `eff()`.
  - **Una voce alla volta**: `lookChanged` scrive solo la tendina toccata; se torna a mostrare il valore iniziale rimette il grezzo di `look0`
    (sul Duo «pieno con ombra» si mostra «pieno», e andare e tornare non deve far perdere l'ombra al Time 2). Nel payload entrano solo le
    tessere con `look` ≠ `look0` (`looksOf`), e `snapshot()` li conta: senza, «Chiudi» li perderebbe in silenzio.
  - «come le altre» esiste solo in `optList(n)`, usata sia per riempire sia per ritradurre: con due elenchi, al cambio di lingua slittano tutti i
    testi. `OPTS` resta senza quella voce (`applyUnavailable` usa il valore come indice).
  - Con una foto scelta `applyRules` può solo **spegnere** voci, mai scrivere l'aspetto della foto (`forT.look`): un Font di sistema della
    foto sotto «Ora grande» resta selezionato ma spento (l'orologio usa Anton). Sul Duo `applyUnavailable` porta la **tendina** al valore
    equivalente (stile 2→1 e 3→0, colore 3→1 e 4→2): quello vero resta in `forT.look`, e per questo `lookChanged` confronta con `duo()`.
  - `fillFor()` rifà la riga ed è chiamata da `renderTiles`: segue aggiunte, tolte, riordini e lingua. Foto di altri telefoni e foto senza il
    formato di questo orologio non ci sono; senza foto adatte la riga è nascosta, salvo con l'editor aperto.
  - **Editor** (D219): due voci, «tutte le foto» e «solo questa foto»; la foto nasce con scelte sue solo se **al momento di «Usa questa foto»** la
    riga è su «solo questa foto». È voluto: non recuperare la bozza negli altri casi. `closeEditor` la azzera sempre.
  - **Una sola arma per volta** (D219, D221): «Stesso aspetto per tutte» chiede due tocchi con `G.armDel = 'all'`, la stessa variabile della ✕;
    armare l'uscita disarma le altre e viceversa. Chi scrive un messaggio suo senza passare da `updateKb` chiama prima `disarm()`.
  - `csptest` apre la pagina ad album vuoto, dove la riga non c'è: «Vale per» è provata da `test_page.js` (sezioni AF).
- **Regole della pagina che fanno sbagliare** (UX-2 D80–D103, UX-3 D104–D125; il comportamento completo è in S13 §13–§14):
  - `applyRules` DEVE girare dopo `applyLang`: `optTexts()` riscrive le option e cancella il suffisso `opt_style_no_flint`
    (sul Duo stili 2/3 e colori 3/4 = `disabled` **+ `hidden`** con rimappaggio `UNAVAIL`/`applyUnavailable`, D86).
  - **Il Duo è `fmt === 2`, tutto il resto è a colori: «a colori» si chiede con `fmt !== 2`, mai con `fmt === 1`** (S23), o il Round 2 perde la correzione dei colori senza nessun messaggio.
  - **«Duo» = `fmt === 2`, mai `platform === 'flint'`** (S18/D177): vale per il Duo collegato e per quello scollegato
    (`platform` `unknown`, ultimo HELLO in bianco e nero); pin 4g/7e con le controprove a `fmt` 1.
  - **`applyRules`/`applyUnavailable` hanno un gemello**: `pageShownSettings(settings, fmt)` in `album.js` (S18/D178) replica le
    tre regole nello stesso ordine — layout 1 + LECO → Anton; LECO → stile 0; `fmt` 2: stile 2→1 e 3→0, colore 3→1 e 4→2 —
    perché la fusione del Salva parte da ciò che la pagina MOSTRA. Chi cambia una regola cambia l'altra: pin di parità in
    `test_page.js` §4h (1.080 combinazioni, tre formati: pagina salvata senza tocchi = `pageShownSettings`).
  - **Il 2º giro di `test_page.js` non si salta più** (S18, G45): `inlinedVariant` fallisce se `config_page.js` manca o ha una
    struttura vecchia; uno ben formato ma non rigenerato lo riconosce solo `build_config_page.py --check` (`pagecheck`, che
    gira prima di `jstest`).
  - **Foto di un altro orologio** (S23, D268, D276): tessera con `hasFmt` falso, dopo quelle di questo orologio e prima delle «solo sull'orologio». Solo le tessere per cui `movable(t)` è
    vero hanno le frecce; `fmt` e `rnd` della tessera sono della **foto**, non dell'orologio collegato. `buildTiles` rende anche `tiles.hid`, gli slot dove questo orologio ha una foto coperta da
    una dell'album per un altro orologio: chi rifà l'elenco lo conserva e `freeSlot` non li dà mai, o una foto si perde. Senza snapshot nessuna tessera è `pending`.
  - **Tetto** (S23): `NEXT_PHOTO_KB` `{1: 52, 2: 11, 3: 60}` in `page_core.js` è il caso peggiore di una foto, non una media.
  - **Test**: `GAL_SEZIONI='^R2'` fa girare solo le sezioni del Round 2 (esce sempre con 3). `stateEmery()` ha una foto del solo Duo; chi vuole tre foto spostabili usa `stateOwn()`.
  - `updatePhotosCap()` da `renderTiles`/`settingsChanged`, mai da `applyLang` (all'avvio le select sono vuote).
  - Bordo di contrasto **mai disabilitato** (D62); `#infoRow` nascosta solo se **nessuna** disposizione in uso, generale o di una foto
    con il formato di questo orologio, è «Ora in alto» o «Ora in basso» (AF), con i bit conservati;
    `initToggle(btnId, bodyId, scroll)` ritorna `setOpen` (`#helpBtn` passa ancora da `initToggle`, ma da S23 si apre solo al tocco: il `setOpen` restituito non si usa).
  - CSS: `.btn` è `inline-flex` e in un flex container lo spazio fra due `<span>` sparisce → serve `gap: 6px` (senza, la
    freccia ▾ si incolla al testo); `#fontPrev, #fontNext { font-size: 22px; line-height: 1 }` (altrimenti 44,4 px);
    `.btn.danger` e `.tbtns button.arm` scritte PRIMA della regola dei disabilitati (stessa specificità: vince l'ordine);
    `.tbtns` 88 px con **`flex-shrink: 0`** (senza, la colonna si restringe a 54/44 px); `#zoomRow .rlab` senza `min-width`
    («Riparti da capo» resta sulla riga dello slider).
  - Footer: con l'editor aperto `#save`/`#cancel` restano ATTIVI e dicono «Usa questa foto / Non aggiungere» (`save()` →
    `addOk()`, `cancel()` → `cancelCrop()`); «Esci comunque» rosso al primo tocco (`cancelArmed`, nessun timer, D66);
    `data-i18n` tolti dai due pulsanti (i testi li scrive `footerLabels`, anche al cambio lingua); i flag
    `msgIsCap`/`msgIsArm`/`msgIsUnsaved` dicono «a schermo c'è QUEL messaggio» e `setMsg` li azzera in testa: il disarmo di
    `updateKb` svuota `#msg` solo se contiene ancora il suo.
  - Tessere: ✕ a due tocchi (`G.armDel`; **disarmo = qualunque altra azione, perché tutte passano da `updateKb`**); `.name` su
    due righe con uno ZWSP U+200B prima dell'estensione nel SOLO testo visibile (`title`, `aria-label` e messaggi puliti);
    in «Aggiungi foto» durante il caricamento **`#file` NON è disabilitato** (il test 3f sceglie due file di fila).
  - Editor: UN solo `renderPreview()` (canvas scelto da `G.editorOpen && ed.last`; con `ed.last` nullo esce senza disegnare);
    `#preview` 200/144/260 px CSS `content-box` come `#wfPreview`; `#crop` è `content-box` con bordo 1 px e `getBoundingClientRect`
    è il border box → `pos()` toglie 1 px e divide per `r.width − 2` (G16: il solo CSS NON rendeva `pos()` esatta, 31 px di
    dito valevano 30,79; pin sull'asse y e tripwire `border-width`/`padding` in `test_page.js`, D135).
  - **Gate ripetibile** (script nell'archivio locale `~/galleria-gate/ux/ux2`, `ux3`, `ux4`, fuori repo): `node mkstate_ux*.js` →
    `python3 shots.py` (stati + flussi a 400 e 360 px, dev server `--page-dir` su 8765) → `scan_px.py` (scroll orizzontale) +
    `scan_words.py` + `prevshot*.py`/`cmp_preview.py` (canvas 1:1 contro `s12_emery_b_francois_t3d_dark.png`) + `canvas_eq.py`
    (`toDataURL` di `#preview` == `#wfPreview` dopo «Usa questa foto»). ⚠️ Insidie: **gli hash di stato vanno rigenerati DOPO
    ogni fusione del dizionario** (hash a 132 chiavi contro la pagina a 135 = OGNI etichetta scambiata: sembrava la pagina
    rotta, era il gate); lo screenshot di un elemento a **offset frazionario** (es. `#wfPreview` a y = 671,6 px) NON è
    confrontabile al pixel (mezzo pixel di ricampionamento): identità dei canvas con `toDataURL`, confronto con l'emulatore
    nascondendo il footer fisso (copre la parte bassa del canvas) e con `block: 'start'`; `ps | grep` + `kill` (come `pkill -f`)
    in una Bash il cui testo contiene il nome del processo **uccide la shell stessa**; con 2 foto del gate (47 KB l'una) il
    tetto di 150 KB dello stato del gate (`cap_kb`; quello reale è 900 KB Android / 200 KB iOS, S15 §5.2) non scatta
    (94 + 52 ≤ 150): lo stato del tetto vicino è `cap_kb: 140`; `HTML.length` in node conta
    caratteri UTF-16, i byte della pagina sono `wc -c` dell'HTML (85.476 vs 85.448); i **rapporti R3–R5** in
    `~/galleria-gate/ux/ux4/rapporti/` (archivio locale) hanno numeri di riga scritti prima di G16: dopo `pos()` (~703)
    `page.js` ha 2 righe in più e `test_page.js` 15 sparse → `grep -n` prima di copiarli in un documento; la dedup dei
    workflow per `file:riga/5` fonde finding su righe adiacenti. Misure: pagina
    it con 3 foto a 400 px ≈ 1.895 px (1.959 a fine UX-2; il «≤ 1.500» del piano era una stima sbagliata, D100), editor aperto
    +520 px; `G.timing` resample 1–4 ms + encode 1–7 + render 0–4 su Firefox desktop.
- **PKJS: regole di S23, due orologi sullo stesso telefono** (D243, D267; specifica S23 §6):
  - Ogni foto vale per gli orologi del suo **formato**. **`due` è la fonte** di ciò che resta da dire: `due[formato] = {del: [[slot, crc], …], ord: true}`; la chiave `"0"` è «il primo
    orologio che si collega». **`deleted` e `orderDirty` sono solo la sua vista** per l'ultimo orologio visto: mai scriverli a mano, li rifà `_refreshView`. Si passa da `addDue` e
    `_markOrder`: `_markOrder` rifà la vista da sé; dopo `addDue`, o un'altra modifica a `due`, `_refreshView` va chiamata.
  - CRC 0 = «qualunque foto in quello slot». Una voce con un CRC non intero si **scarta**, mai 0: cancellerebbe la foto di un altro. Dopo un cambio di orologio parte solo se il CRC è proprio quello, o 0.
  - Una voce può stare in uno slot con una foto locale: è **nascosta**, non è un errore, e se cade non fa riscrivere il JSON.
  - Una foto senza il formato dell'orologio collegato non occupa lo slot. Una riga di log per HELLO: `[album] slot 0,1: foto per un altro orologio (non formato 2)`.
  - **Chi ha un orologio solo deve vedere la 1.3.0**: stessi messaggi, log e chiamate allo storage, a meno di `due` nel JSON. Lo pretende `test_formats.js` §5; §7 prova vite a caso con tre orologi.
  - Le versioni fino alla 1.3.0 ignorano `due` e alla prima scrittura lo perdono: nessuna foto raw6 o raw1 si perde (§4). `v` resta 1.
  - 12 posti e impostazioni generali sono **in comune** fra gli orologi. Casi rari dichiarati: specifica S23 §6.5.
- **PKJS: regole di S21 sui formati delle foto** (D231):
  - **`formats.js` è l'elenco unico** `{id, ext, len, tag}`; mai più «l'altro formato» o una lunghezza scritta altrove. Numeri e lunghezze sono permanenti: stanno negli
    album salvati e sull'orologio. Un formato nuovo è una riga lì più i **gemelli**: `src/c/photo_codec.h`, `FMT_LEN` in `test/shim/fakewatch.js` e
    `test/fixture_photo.js` e, da S23, `FMT_LEN` in `config/page_core.js` (questi li confronta `test_formats.js`), `PLATFORM` in `test/shim/fake_pebble.js` (nessun controllo) e `tools/galleria_devserver.py` (si confronta con `formats.js` nel suo `--selftest`).
    Da S23 il formato è scritto a mano anche in `pageFmt` (`index.js`), `decodeState` e `NEXT_PHOTO_KB` (`page_core.js`), `PLAT` (`preview.js`), nelle misure di `pipeline.js` e di `page.js`,
    in `FORMATS` di `tools/galleria_csp_check.py` e in `EXT` di `tools/gate/estrai_save.py`.
  - **Rimozioni** (`goneFmts` in `album.js`): i payload dei formati 1 e 2 si tolgono sempre, alla cieca, come fino alla 1.3.0; quello del formato 3 **solo se i metadati
    della foto lo elencano**. Così su Time 2 e Duo la sequenza delle chiamate allo storage non cambia. Conseguenza accettata: dopo un ritorno a una versione vecchia un
    payload raw6r può restare nello storage, mai letto né mandato, finché quello slot non riceve un altro raw6r.
  - **Payload raw6r orfano** (senza metadati): nasce da un ritorno a una versione vecchia, oppure se il JSON dell'album diventa illeggibile e l'album riparte vuoto.
    Non lo toglie **nemmeno eliminare la foto**: se ne va solo quando quello slot riceve un altro raw6r. Costa 54.240 caratteri a slot. Tolti questi due casi, con la sola
    versione nuova non ne nascono, nemmeno con scritture che falliscono (`test_formats.js`; il caso del JSON illeggibile viene dalla revisione di S21).
  - L'album resta alla **versione 1**; al più 36 voci foto per Salva (`MAX_PHOTO_ENTRIES`) e 40 errori (`MAX_ERRORS`); nel riepilogo la lettera del raw6r è `R` (`0:61R`).
  - **`test/fixture_album_130.js` e `fixture_album_120.js` non si modificano mai**: sono `album.js` della 1.3.0 e della 1.2.0, il metro di `test_formats.js`. Se il
    comportamento con i formati 1 e 2 cambia di proposito si rivede il test (§5), con la decisione scritta accanto. Come formato non valido nei test si usa `99`, non `3`.
- **PKJS: regole di AF per chi tocca `album.js`, `index.js`, `sync.js`** (D206, D208, D209; specifica §3):
  - **`photos[k].look` assente ≠ tutto −1**: assente = questo telefono non ha mai deciso; `[-1,-1,-1,-1]` = «come le altre» deciso qui, e si impone.
    Lo specchio dell'orologio non si scrive **mai** nell'album: `pagePhotos()` lo mette su una **copia** (`state()` dà le foto per riferimento) e
    toglie alla pagina il conto da fare; `pageWatch()` leva `looks` dallo snapshot.
  - `plan()`: con `hello.looks` nullo (orologio ≤ 1.2.0) niente MSG 13 e niente `LOOKS` nel `PHOTO_BEGIN`. La tabella parte dalle parole
    dell'`HELLO` e cambia solo per le foto proprie con `look` esplicito e lo **stesso CRC** già sull'orologio; una foto da inviare porta la sua
    parola nel `BEGIN` (con parola 0 la tupla si omette). MSG 13 solo se la tabella differisce. Ordine dei messaggi: **13**, 10, 11, 12…, 3, 5,
    6…, 7, 9; un esito diverso da OK del 13 non ferma la sync (`index.js` lo conta fra i falliti, come `ALBUM_ORDER`).
  - `applyPayload`: `looks` si applica **dopo** le foto e dopo `_highSlots` (che rimappa anche le sue voci), solo se `photo_id` coincide; una voce
    rotta è un errore della voce, non del payload. Una foto messa in uno slot appena tolto (`gone`) riparte da «come le altre» **esplicito**
    (`resetLook`): stessa immagine = stesso id e CRC, e senza tornerebbe l'aspetto di prima.
  - Lo snapshot `galleria.v1.watch` ha `looks` (12 parole o `null`) e si aggiorna con gli esiti: foto arrivata → parola del `BEGIN`, slot
    svuotato → 0, MSG 13 `OK` → solo gli slot che cambiava. Con AF `galleria.v1.cfg` e la `v` dell'album non sono cambiati (da S23 `cfg` ha in più `fmt`; `v` resta 1).
  - I byte di `HELLO.LOOKS` si leggono con `& 0xFF` (possono arrivare con segno).
  - **Gemelli del formato**: `src/c/look.h`, `LOOK_FIELDS` in `album.js`, `lookValid` in `test/shim/fakewatch.js`; pagina e dev server prendono gli
    intervalli dalle proprie tabelle delle impostazioni. Un valore nuovo in una delle quattro voci li cambia tutti insieme.
  - Dev server: `--looks` passa da `/state.json` (`looks: [{slot, photo_id, look}]`, intero ad `applyPayload`); il Salva della pagina vera accetta
    `looks`, la pagina di prova no.
- **PKJS: regole di S18 per chi tocca `album.js`, `index.js`, `sync.js`** (D174, D178–D180; contratto e residui in
  `docs/design/galleria-s18-release-110.md` §2.2, §3 e §7):
  - **`settingsSet` resta falso per lo specchio**: `plan()` riallinea `d.settings` all'orologio a ogni HELLO con il blob valido
    ma non alza mai il flag; lo alza solo `applyPayload` quando almeno un campo del payload è diverso da `opts.shown`. Alla
    pagina `configState()` passa `settingsSet || mirrored` (`mirrored` = CRC delle correnti uguale a quello dell'ultimo HELLO):
    la pagina lo usa SOLO per la nota `settings_note`.
  - Il blob dell'HELLO vale solo se è di 20 byte, con il CRC giusto e **ricodifica identica byte per byte** (schema ≠ 1,
    `reserved` non nulli, valori fuori lista → una riga di log e nessun allineamento): un byte nuovo del blob si aggiorna
    insieme in C, `settingsBytes`/`decodeSettings` e `test/shim/fakewatch.js`.
  - Nella fusione un campo assente dal payload vale «non toccato»; `opts.shown` = `Album.pageShownSettings(cs.settings, cs.fmt)`
    (`cfgShown`), mai la copia grezza di ciò che riceve la pagina.
  - `noWatch` (`cfgNoWatch` = pagina aperta senza snapshot, o con quello di un altro formato, S23) si decide all'**APERTURA**, non al Salva: gli slot alti
    (`_highSlots`) valgono anche se l'HELLO arriva a pagina aperta; solo per i payload della pagina (`opts.highSlots`), mai per
    lo stato del dev server al `ready`; una sostituzione su uno slot non eliminato resta dov'è.
  - Chiave **`galleria.v1.cfg`** = `{"shown": {12 campi}, "noWatch": bool, "fmt": 1..3}` (`fmt` da S23: di quale orologio è una «solo sull'orologio» tolta dalla pagina; può mancare): scritta in `showConfiguration`, tolta all'inizio di
    ogni apertura e a **ogni** `webviewclosed` (anche con risposta vuota o non valida), letta solo lì e solo se la memoria è
    vuota; mai toccata da HELLO e sync; `album.js` non la conosce. Uno storage che lancia costa una riga di log, mai la pagina.
  - Un `webviewclosed` può arrivare prima del `ready`: usare `ensureAlbum()` e l'unico `storage()` del runtime.
  - Log solo ASCII, eccezioni comprese (`errText`): regola F-S8-2 in `apps/galleria/CLAUDE.md`.
- **Emulatore con pypkjs 3.1.0** (pebble-tool 5.5.1 dal 24/12/2026, S20; QuickJS al posto di V8 già con la 3.0.4 del tool
  5.2.0, S17): nessuna rottura per il PKJS con il fw 4.44.3.
  Le righe arrivano come `pkjs> [sync] …`, **senza** il prefisso `./src/pkjs/index.js:N:0` (resta con pypkjs ≤ 2.0.7 e
  sull'app vera: `tools/galleria_logstats.py` legge le due forme); l'AppMessage in ingresso porta **solo le chiavi-nome** (la
  2.0.7 dava anche i numeri): `gv()` di `sync.js` prova il numero e poi il nome, quindi regge; la riga
  `pkjs> WARN: localhost is on the local network…` alla prima XHR verso il dev server compare **solo con un `.pbw` manifest
  v2**, quindi dalla 1.2.0 (D182) **c'è, una volta per avvio, ed è attesa e innocua**: la richiesta parte lo stesso e riguarda il
  solo emulatore. Non la si fa tacere dichiarando `LocalNetwork`, e mai `pebble convert-manifest`
  (lo aggiungerebbe da solo, per l'URL di `devserver.js`).
  - **Con PebbleOS 4.48.3 in emulatore la sync delle foto si ferma al primo blocco** (`photosOk 0`, dopo 60 s `watchdog`; 0 giri
    su 15 il 24/12/2026, S20/D195): è una corsa di pypkjs 3.1.0, che perde la conferma dell'orologio se arriva prima che
    `pending_acks` sia registrato (`pypkjs/javascript/pebble.py`). Non è un difetto di `sync.js` né del firmware e non dice nulla sul
    telefono vero: non «correggere» il motore per questo. Trattenendo di 40 ms le trame dell'orologio sulla console: 6 sync su 6.
    Lo fa `tools/gate/fw_release.sh start <piatt> <immagini> --ritardo 40` (D202); le foto vengono dal dev server
    (`tools/galleria_devserver.py --album …`), da avviare **prima** dell'installazione. Istruzioni in `tools/gate/README.md`.
