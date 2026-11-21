# CLAUDE.md — Galleria, lato telefono: config page e anteprima (`apps/galleria/src/pkjs`)

Spostato da `apps/galleria/CLAUDE.md` il 20/11/2026: valgono tutte le regole di quel file e di quello di radice. I percorsi
`docs/…` e `tools/…` sono relativi alla radice del workspace, `test/`, `i18n/`, `store/` ad `apps/galleria`. I conteggi dei
test non stanno qui: `make -C test`.

- **Config page** — struttura (id, CSS, sezioni, footer, tessere, ARIA) in `docs/design/galleria-s6-config-page.md`, design §6
  e `docs/design/galleria-s13-ux-casual.md` §13–§14: **non duplicarla qui**; qui solo tripwire e regole che fanno sbagliare.
  - Sorgenti ES5 in `src/pkjs/config/` (niente `localStorage`, niente risorse esterne, nessun backtick: vengono inlinate in
    una stringa); **`config_page.js` generato** da `tools/build_config_page.py` (mai a mano; `make -C test pagecheck` prima di
    `pebble build`). S7: `state.v` obbligatorio = 1, miniatura facoltativa, `title` sui nomi, `scrollIntoView` dell'editor,
    regola dei pulsanti disabilitati che deve VINCERE la cascata (`test_page.js` §4e ha un motore minimo di specificità: un
    pulsante nuovo vuole una voce in `FAM_BTN`).
  - **Peso** (S14): HTML inlinato **85.058 B** (modulo `config_page.js` 87.832 B; erano 85.476 / 88.284 fino a UX-4: −418 B,
    le frecce del font tolte da D137 meno «Ora in basso» e i due intervalli); **tetto 96 KB = 98.304 B** (D43), **avviso soft**
    oltre **84 KB = 86.016 B** → margine 13.246 B sul tetto, **958 B** sotto l'avviso. Leva a costo zero: i commenti a fine riga di
    `page.js`/`page_core.js` su righe proprie (l'inliner toglie le righe di commento intere, NON i commenti in coda al codice:
    38 spostati in UX-3 = −2.250 B); `preview.js` inlinato pesa 12.640 B. Il vincolo che lega davvero è la lunghezza dell'URL
    sul telefono: misurare la pagina a ogni aggiunta.
  - **URL `data:`** (D44): `data:text/html;charset=utf-8;base64,` + `b64.encodeUtf8Std(html)` + `#` + hash base64url (ripiego
    per una WebView che non aprisse la forma base64 = una riga in `index.js`, commento sopra `showConfiguration`). Misure del
    **14/09/2026**, con la pagina di allora (85.476 B) — in S14 la pagina cala di 418 B e la sua parte base64 passa da 113.968 a
    **113.412** caratteri (⌈85.058 / 3⌉ × 4), quindi i totali qui sotto vanno rimisurati al prossimo gate. Album vuoto:
    **195.223 caratteri su emery / 171.556 su flint** (36 di prefisso + 113.968 di pagina + 1 + hash 81.218 / 57.551); **con 12
    foto e miniature vere 221.703 / 198.020, caso peggiore con miniature al tetto 292.908 / 269.225** (calcolo con i moduli veri
    in `~/galleria-gate/ux/ux4/mkurl12.js`, archivio locale fuori repo: il dev server non manda miniature e in emulatore il PKJS
    apre sempre il dev server, quindi l'URL si ricava dalla formula di `index.js`; ⚠️ **18/10/2026: quell'archivio
    `~/galleria-gate/ux/*` sta nel Cestino dal 18/09/2026** (`~/.local/share/Trash/files/galleria-gate/`, pulizia del
    repo): finché non viene svuotato si recupera con un `mv`; un sostituto di `mkurl12.js` è
    `~/galleria-gate/fw-2026-10-18/work/lens_cons_phone/mkurl.js`, che con la pagina della 1.0.0 dà **194.693** caratteri ad
    album vuoto su emery e 221–230 k con 12 foto vere, ≈ +2,2–2,9 k per foto, 8,2 k nel caso peggiore). Tetto Android 2 MiB (198–201 k aperti il 06/09, **209.247 il 19/09 con 5 foto**); iPhone aperto con 128–138 k il 06/09, **mai oltre**: gate zero D59 con 12 foto da fare dall'utente (runbook UX-4);
    se non regge, le leve sono l'RLE delle maschere (×2,86, −28 k) o mandare solo il font scelto. Hash =
    `b64.encodeUtf8(JSON(album.state()+{platform,fmt,cap_kb,dev}))` con `lang_auto`, `i18n` (**tutti e sei** i dizionari:
    36.959 caratteri, S14), `masks`, `preview_time`; payload delta `{v:1, settings, order, deleted, photos}` con **un solo formato
    per foto** (quello dell'orologio); lo snapshot dell'HELLO si aggiorna con gli esiti della sync.
  - **i18n** (S10 D35/D36, S11 D39, UX-3 D116, **S14 D137/D141**): **134 chiavi × 6 lingue** in `i18n/messages.json`
    (39.776 B), `src/pkjs/i18n.js` = `test/fixture_i18n.js` **36.482 B** (cambio lingua istantaneo nella pagina; S14: fuori
    `font_prev`/`font_next`, dentro `opt_layout_a_bottom`, riscritte `lbl_info_row` «Insieme all'ora», `preview_note_info`
    «sopra o sotto l'ora» e `opt_font_leco` «Font di sistema (tranne Ora grande)»). I sorgenti usano **chiavi**
    (`T('chiave')`, `T('chiave', a, b)` con `{0}`/`{1}`, `data-i18n`/`data-i18n-title` su nodi di testo vuoti) e il passo i18n
    le sostituisce con l'**indice**: nessun testo e nessun nome di chiave nell'artefatto, chiave inesistente = errore. ⚠️
    **`T()` vuole la chiave LETTERALE nella chiamata**: il passo converte solo `T('nome'` e `data-i18n="nome"`; `T(KEYS[k])`
    nell'artefatto non viene convertito e `GalI18nKeys` non esiste → si vedrebbe il nome della chiave (tenere array di TESTI
    `[T('a'), T('b')]`); mai `T('nome')` in un commento a fine riga.
    Chiavi solo dev/prova e `err_*` (nel `title` di `#msg`) cablate in inglese (D72, D83);
    lessico unico di S13 §2.2 e §12 («le tue foto», «Foto N» = posizione visibile, «Togli», mai
    slot/album/vetro/watchface), option minuscole (D68); i pin dei test passano da `Tit('chiave')` (U-02: mai testi italiani
    cablati in `test_page.js` salvo i 3 load-bearing); select «Lingua (pagina e data)» = ultima riga visibile in `#misc` (D49);
    glossario S10 §3 con la tripwire `glosscheck` (D132).
  - Aiuti sotto «Stile cifre»: `#s_style_hint` **solo con stile 1 o 2 (a contorno) E font 0–2** (`page.js:221`, D98);
    `#styleFlintHelp` solo su flint con stile trasparente (R13: anello di 1 px).
- **Anteprima della watchface** (S12, D43–D48; zero C): `#wfPrev` con il canvas `#wfPreview` (400×456 emery / 288×336 flint a ×2,
  `image-rendering: pixelated`, mostrato a 200/144 px CSS), ultima voce di «Aspetto dell'ora».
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
    malformato non viaggia come sottoalbero vuoto). Bundle PKJS `build/pebble-js-app.js` **367.502 B** (S14; la crescita
    rispetto a S10 è tutta `digit_masks.js` + la pagina).
- **Regole della pagina che fanno sbagliare** (UX-2 D80–D103, UX-3 D104–D125; il comportamento completo è in S13 §13–§14):
  - `applyRules` DEVE girare dopo `applyLang`: `optTexts()` riscrive le option e cancella il suffisso `opt_style_no_flint`
    (su flint stili 2/3 e colori 3/4 = `disabled` **+ `hidden`** con rimappaggio `UNAVAIL`/`applyUnavailable`, D86).
  - `updatePhotosCap()` da `renderTiles`/`settingsChanged`, mai da `applyLang` (all'avvio le select sono vuote).
  - Bordo di contrasto **mai disabilitato** (D62); `#infoRow` nascosta in «Ora grande» con i bit conservati;
    `initToggle(btnId, bodyId, scroll)` ritorna `setOpen` (usata anche da `#helpBtn`).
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
    `#preview` 200/144 px CSS `content-box` come `#wfPreview`; `#crop` è `content-box` con bordo 1 px e `getBoundingClientRect`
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
