# Galleria sul Pebble Round 2 — blocco 4 (S23): la pagina sul telefono

> **27/12/2026.** Specifica del blocco 4 del piano `galleria-s19-piano-blocchi.md` (§4), sul ramo `round2`, versione in
> lavorazione **1.4.0**. Scritta dall'orchestratore (Fable) dopo la ricognizione di sette agenti Opus
> (`~/galleria-gate/s23-2026-12-27/wf/R-*.md`, fuori dal repo). Vale per chi scrive il codice, per chi lo prova e per chi
> ne scrive i documenti. **Il C dell'orologio non cambia in questo blocco.** Vale solo per l'emulatore e per il PC: nessun
> Round 2 vero è mai stato provato (D184, D242, D260).

## 0. In breve

- **La pagina conosce il Round 2**: con un `gabbro` collegato riceve il formato 3, ritaglia in un **quadrato con il cerchio
  disegnato sopra**, produce un `raw6r` identico al byte a quello di `tools/photo_prep.py` e mostra l'anteprima **rotonda**,
  con l'ora dove la mette l'orologio (blocco 3).
- **Due orologi sullo stesso telefono** (D243): ogni foto vale per l'orologio con cui è stata aggiunta. Un campo nuovo
  dell'album, `due`, ricorda che cosa resta da dire a ogni tipo di orologio; l'album resta alla versione 1.
- **Via l'avviso «si avvia lentamente»** (D244). Nell'Aiuto resta la procedura per reinstallare, in una frase, e c'è una riga
  nuova sul trattino al posto dei passi.
- **Time 2 e Duo**: sull'orologio non cambia niente (binari identici). Sul telefono cambiano l'album (`due`), l'Aiuto e il
  modo in cui la pagina mostra le foto di un altro orologio. Per il Duo, in più, «Aggiungi foto» si spegne 1 KB prima
  (tetto di peso da 10 a 11 KB a foto).

## 1. Decisioni

### 1.1 Dell'utente

| # | Parole dell'utente | Che cosa vuol dire |
|---|---|---|
| **D243** | «(a) ogni foto vale per l'orologio a cui è stato aggiunto» (26/12/2026) | un album solo; le eliminazioni arrivano all'orologio giusto (§6) |
| **D244** | «(a) rimuoviamo avviso» (26/12/2026) | via l'avviso «si avvia lentamente»; nell'Aiuto resta una procedura breve (§7) |
| **D260** | «ti confermo che non useremo tester solo test su emulatore» (27/12/2026) | conferma D242 e D245: nessun tester, il Round 2 si prova solo in emulatore |
| **D261** | «quando abbiamo finito questi blocchi uniamo tutto a main» (27/12/2026) | l'unione di `round2` in `main` si fa a blocchi finiti (dopo il blocco 5), quando lo chiede lui |
| **D262** | «per l'anteprima delle foto va bene così come è» (27/12/2026) | chiude la prima domanda di AF: per le foto già salvate l'anteprima resta con le sole cifre su fondo neutro (D213) |

Resta senza risposta, e non blocca: il bordo di contrasto foto per foto (seconda domanda di AF). Oggi è generale e resta
così. La prova breve sul Pebble Time 2 prima della release (piano, passo 5.2) si chiede nel blocco 5.

### 1.2 Dell'orchestratore (l'utente le può rovesciare)

| # | Scelta | Perché |
|---|---|---|
| **D263** | **Formato della pagina**: `gabbro` → 3, `flint` → 2, ogni altra piattaforma nota → 1; a orologio scollegato vale il formato dell'ultimo HELLO, se è in `formats.js`. Le maschere delle cifre per il formato 3 sono quelle di **emery**, sotto la chiave `emery`. Lo snapshot dell'orologio va alla pagina **solo se è del formato che la pagina sta configurando** | le strip delle cifre sono le stesse; lo snapshot di un altro orologio darebbe slot liberi e foto estranee sbagliati |
| **D264** | **`pipeline.js`**: `encodeRound` con il corpo in comune con `encodeEmery`; cerchio calcolato **a soli interi** (`roundMinX`), una volta sola per tutta la pagina; `photo_id` dal raw6r con la regola di sempre; «Ottimizza per lo schermo» vale anche per il tondo | byte per byte con `photo_prep.py` in 120 combinazioni su 120; nessun float; 820 B in meno di due copie |
| **D265** | **Editor del Round 2**: cornice quadrata, fuori dal cerchio un velo del colore di pagina al 75 %, cerchio tratteggiato; anteprima a 260 px, 1:1, trasparente fuori dal cerchio con la maschera vera; miniatura JPEG quadrata 50×50, tonda a schermo con il CSS; nessun testo d'aiuto nuovo; `NEXT_PHOTO_KB[3] = 60` | guardato sugli scatti del prototipo a 400, 360 e 320 px; il caso peggiore misurato è 59,05 KB a foto |
| **D266** | **Anteprima rotonda**: porting in `preview.js` della geometria di `ui_time_rnd.h`; fixture alla versione 3 con i casi gabbro; un **oracolo dei pixel in C** (`ui_time.c` vero con un disegno finto) dentro `make -C test` | l'anteprima promette i pixel dell'orologio: il prototipo è uguale al C in 107.040 disegni su 107.040 e a 140 scatti dell'emulatore |
| **D267** | **Due orologi: modello «cose da dire»**, campo `due` dell'album (§6) | l'unico dei tre modelli provati senza errori (0 vite sbagliate su 2.000; il codice di oggi ne sbaglia 595 su 600); nessuna chiave nuova nello storage |
| **D268** | **Foto di un altro orologio nella pagina**: si vedono, **in fondo** all'elenco, spente, con la ✕ attiva e le frecce spente; badge grigio «solo per Time 2 / Duo / Round 2»; **contano nelle 12**; «Stesso aspetto per tutte» non le tocca | nasconderle bloccherebbe chi ha cambiato orologio: posti occupati e nessun modo di liberarli |
| **D269** | **Avviso tolto, variante breve**: via `#slow` e `slow_lead`; la procedura per reinstallare diventa una frase (`fix_lead`), via `fix_step_1`…`fix_step_4`; il pulsante dell'Aiuto dice «Qualcosa non va?»; riga nuova `help_steps`; via l'hook di prova `--open-ms`. `OPEN_MS` resta nel protocollo, nei log e nello snapshot | D244 chiede una procedura «breve»; l'hook serviva solo a far comparire l'avviso |
| **D270** | **Dev server**: una voce di formato 3 mandata dalla pagina è accettata sempre; `/state.json` e `/photo/` restano dietro `--formats` (D232) | la pagina manda il formato dell'orologio, non quello del pool: senza, chi dimentica `--formats` vede «Save failed» |
| **D271** | **Test e strumenti**: filtro `GAL_SEZIONI` in `test_page.js`; guardia sulle chiavi morte in `build_config_page.py`; `gen_sync_fixture.py --check` dentro `pagecheck`; spia sulla lunghezza dell'URL; `csptest` a tre piattaforme; confronto con la 1.3.0 «a un orologio per volta» | buchi trovati dalla ricognizione: una chiave morta, una fixture alterata e un URL cresciuto non facevano cadere niente |
| **D272** | **Collaudo in emulatore**: passi nuovi `P` (dalla pagina vera al Round 2, byte per byte) e `D` (due orologi, andata e ritorno con la 1.2.0, slot conteso) in `gate_round.sh`; la pagina vera anche su flint in `gate_flows.sh`; regressione di Time 2 e Duo con `elf_equiv.py`, `gate_flows.sh` e `gate_core.sh` | l'album cambia per tutti: i flussi del telefono finto vanno rifatti anche se il C è identico |
| **D273** | Il trattino al posto dei passi alle 00:00 (trovato leggendo il firmware, §11) **non si corregge in questo blocco**: si guarda in emulatore e si decide nel blocco 5 | correggerlo cambia il C di tutti e tre gli orologi |
| **D274** | A fine blocco, copia dell'albero di lavoro fuori dal repo, come in S22 (D258) | il lavoro resta non committato (D241) |
| **D275** | **L'Aiuto dice il rischio**: «rimuovi e reinstalla» può cancellare le foto aggiunte nella pagina, per tutti gli orologi (`fix_tail` riscritta); `help_why` dice che le foto sono al massimo 12 «in tutto, anche con più orologi»; i quattro paragrafi dell'Aiuto hanno lo stesso peso a schermo | con l'app Pebble di oggi togliere Galleria svuota anche l'album sul telefono (letto nel sorgente dell'app e visto dal vivo il 25/12/2026): il testo di prima faceva sperare il contrario, e ora il pulsante «Qualcosa non va?» lo apre chiunque |
| **D276** | **La pagina tace dove non sa e parla dove serve**: senza lo snapshot dell'orologio nessuna foto porta «non è ancora sull'orologio»; se l'orologio è vuoto e nell'elenco ci sono solo foto di un altro orologio, il contatore lo dice (`photos_cap_other`); «Stesso aspetto per tutte» parla delle foto «di questo orologio» | dopo un cambio di orologio la pagina può aprirsi prima dell'HELLO: diceva «non è ancora sull'orologio» di tutte le foto che c'erano già. Chi passa dal Time 2 al Round 2 vede come prima cosa foto «solo per Time 2» e due foto di esempio sull'orologio |
| **D277** | **Che cosa si corregge e che cosa si dichiara** fra i rilievi delle lenti: corretti il tetto del Duo (11 KB) e la voce di `due` con un CRC rovinato (si scarta); **non** si cambia il ripiego senza `galleria.v1.cfg` (vale l'orologio collegato) né la parità con la 1.3.0 quando due telefoni usano lo stesso orologio: restano scritti in §6.5 | la correzione del ripiego sbagliava nel caso opposto (provato); guardare sempre il CRC cambierebbe il comportamento di chi ha un orologio solo, che deve restare quello della 1.3.0 (§6.4) |

### 1.3 Che cosa ne è delle decisioni di prima

- **D231** («per i formati 1 e 2 la sequenza delle chiamate allo storage non cambia»): resta vera per **chi ha un orologio
  solo**, a meno del campo `due` dentro il JSON dell'album (§6.4). Con due orologi di formato diverso il comportamento
  cambia di proposito.
- **D232** (dev server, `--formats`): precisata da D270.
- **D237** (residui del blocco 2): chiusi «la pagina non sa del Round 2» e «due orologi»; gli altri restano.
- **D213** (anteprima delle foto salvate): confermata dall'utente (D262).
- **D176** (testi dell'Aiuto, S18): superata da D269 dove parla dell'avvio lento.

## 2. Fatti accertati dalla ricognizione (27/12/2026)

[V] = verificato, con il come nel rapporto citato; [P] = dedotto.

| Fatto | Fonte |
|---|---|
| L'app Pebble dà a `getActiveWatchInfo().platform` il nome in codice dell'orologio: `gabbro` per il Round 2. Tiene **un orologio collegato per volta** e crea un PKJS nuovo a ogni collegamento. Il `localStorage` è per app, **non per orologio**: un album solo per tutti gli orologi del telefono. Nessun numero di serie: si distinguono i formati, non due orologi uguali | [V] sorgente dell'app al 22/12/2026, R-TOOL §1.1, R-DUE §1 |
| pypkjs 3.1.0 dà `gabbro` in emulatore | [V] nel sorgente, [P] mai visto in un log |
| `emu-app-config` accetta solo `--emulator`: la pagina si prova solo sul firmware dell'SDK (4.44.3) | [V] R-TOOL §5.5 |
| pypkjs tiene un `localStorage` **per piattaforma**: per provare «un telefono, due orologi» si copiano i tre file da una cartella all'altra, a emulatore spento. Tiene anche, per piattaforma, una copia dell'ultimo `.pbw` installato (`app_cache`): all'avvio a freddo fa partire **quel** PKJS prima dell'installazione, quindi nella piattaforma d'arrivo va tolta | [V] nel sorgente, R-TOOL §5.4; `app_cache`: visto in emulatore dal collaudo (`wf/G.md`) |
| Oggi con un Round 2 collegato la pagina dice «Orologio non collegato: foto a colori» e una foto solo raw6r le arriva senza formati | [V] R-EDIT §1.1 |
| Con due orologi di formato diverso oggi: una foto tolta con B resta su A; togliendo con B una foto di A si può **cancellare da B una foto mai toccata**; con l'album pieno lo slot riusato lascia su A la foto vecchia, che nessuna tessera mostra; un riordino può non arrivare mai all'altro orologio. Succede già con Time 2 + Duo | [V] R-DUE §2, 13 casi riprodotti |
| L'orologio accetta un ordine che cita slot che non ha e la rotazione li salta; un'eliminazione su uno slot vuoto risponde OK senza scrivere | [V] C letto, `test_rotation` |
| Il trattino al posto dei passi vuol dire quasi sempre **permesso della salute negato** (PebbleOS ≥ 4.48). Con il conteggio dei passi spento l'orologio mostra un numero | [V] sorgente del firmware, R-TXT §3.1 |
| `toDataURL()` in PNG non si confronta fra due sessioni di Firefox (hash diversi a ogni avvio); dentro una sessione sì | [V] R-EDIT §3 |
| Nessuno strumento si accorgeva di una chiave i18n morta, di `fixture_photo.js` alterata, di un pulsante nuovo senza voce in `FAM_BTN` | [V] R-TXT §4.1, R-TEST §0 |

Numeri di partenza: pagina inlinata **90.798 B** (tetto 98.304); 149 chiavi; URL ad album vuoto con l'orologio già visto
**208.073 / 184.407 / 208.075** caratteri (emery / flint / gabbro), circa 237.000 / 214.000 / 238.000 con 12 foto.

## 3. `pipeline.js`: il formato 3 (D264)

Contratto (prototipo provato: `wf/R-PIPE/prototipo.diff`):

```
ROUND_SIDE = 260, RAW6R_BYTES = 40680
roundMinX(y)                    → prima colonna visibile della riga y (0..259); l'ultima è 259 − roundMinX(y)
pack6r(idx)                     → Uint8Array(40680); idx = 67.600 indici a 6 bit, il quadrato intero
encodeRound(rgb, opts)          → {idx, raw, len: 40680, crc, photo_id}; rgb = 202.800 byte RGB (260×260), mai modificato;
                                  opts come encodeEmery (gamma, lift, dither fs|bayer|none, sunlight); idx = quadrato INTERO
cropRect(sw, sh, arg[, aw, ah]) → senza aw, ah vale 200:228 come oggi; per il tondo 1, 1
roundAlpha(rgba, scale)         → lo stesso buffer con alfa 0 fuori dal cerchio (lato 260 × scale)
```

- `roundMinX` è a soli interi: `d = 129 − min(y, 259 − y)`; il più piccolo `k` con `k·k ≥ 16900 − d·d`; risultato `130 − k`.
  La fonte della tabella resta `tools/round_geom.py`: la fixture porta i 130 valori e il test li confronta tutti.
- `encodeRound` fa tono e dithering sull'**intero quadrato** e solo dopo impacchetta le colonne memorizzate (S21 §3): non
  si maschera niente prima.
- `photo_id = (crc32(raw) & 0x7FFFFFFF) || 1`, dal raw6r. La stessa immagine aggiunta per due orologi ha due id: con
  D243 sono due foto.
- `encodeEmery` ed `encodeFlint` devono dare **gli stessi byte di prima** e gli stessi testi d'errore.
- Errori di `encodeRound`: misura sbagliata («encodeRound: need 202800 RGB bytes (260x260), got N»), dithering ignoto.
- In `preview.js`: `unpack6r(raw)` → 67.600 indici, 0 dove il formato non memorizza; errore se la lunghezza non è 40.680.

## 4. Pagina: editor, tessere, nomi (D265, D268)

Prototipo guardabile: `wf/R-EDIT/diff/r-edit.diff` e scatti in `wf/R-EDIT/scatti/`. Regola generale: **il Duo è
`fmt === 2`, tutto il resto è a colori**. Ogni `fmt === 1` rimasto è un errore muto (il Round 2 avrebbe colori non
corretti senza nessun messaggio).

| Punto | Con il formato 3 |
|---|---|
| `page_core.js` `decodeState` | accetta `platform: 'gabbro'` e `fmt: 3` (solo il numero); senza `fmt`, gabbro dà 3 |
| `FMT_LEN`, `NEXT_PHOTO_KB` | `3: 40680`, `3: 60`; per il Duo il tetto passa da 10 a **11** KB (il caso peggiore misurato è 10.579 B: con 10 «Aggiungi foto» poteva spegnersi una foto troppo tardi) |
| `normPhoto` | legge i formati 1..3 |
| misure della foto | 260×260; cornice di ritaglio quadrata; `P.cropRect(…, 1, 1)` |
| velo | fuori dal cerchio `rgba(244,244,246,0.75)`, cerchio tratteggiato nero; il Duo resta com'è |
| codifica | `P.encodeRound`; `sunlight` e le righe «Ottimizza» e «Colori» con `fmt !== 2` |
| Sfumature | Floyd–Steinberg e Bayer, come il Time 2 |
| `#preview` e `#wfPreview` | canvas 520×520, mostrati a 260 px CSS; fuori dal cerchio trasparente; ghiera di fondo tonda |
| miniatura | JPEG 50×50 dagli indici del quadrato intero; a schermo tonda (classe `rnd`), anche in «Vale per» |
| nome | «Pebble Round 2» scritto nel codice (nome proprio, D99); a orologio scollegato `watch_unknown` con la chiave nuova `watch_fmt_round` |

**Foto di un altro orologio** (tessera con `hasFmt` falso, D268):

- stanno **dopo** le foto di questo orologio e prima delle «solo sull'orologio»; frecce spente, ✕ attiva, niente occhio,
  mai in «Vale per»; la tessera ha la classe `other` (spenta);
- badge grigio `badge_no_fmt`, riscritto: «solo per {0}», con il nome corto del suo orologio («Time 2», «Duo»,
  «Round 2»; fra nome e numero uno spazio che non va a capo). La chiave resta, cambia il testo;
- la miniatura ha la forma della **foto** (tonda se è del Round 2), non dell'orologio collegato;
- al secondo tocco sulla ✕ il messaggio è `msg_removed_other` (nuovo): la foto sparirà da quell'orologio quando si salva
  e lo si ricollega;
- contano in «N di 12 foto»; «Stesso aspetto per tutte» non le tocca.

Senza lo snapshot dell'orologio (`watch` nullo) nessuna tessera porta «non è ancora sull'orologio»: la pagina non sa che
cosa c'è sull'orologio, quindi tace (D276).

`buildTiles` rende anche `tiles.hid`: gli slot dove **questo** orologio ha una foto di un altro telefono nascosta da una
foto dell'album per un altro orologio. `freeSlot` non li dà mai (senza, una foto si perdeva in 5 vite su 600).

## 5. Anteprima rotonda (D266)

`GalPreview.render({ fmt: 3, raw: Uint8Array(40680) | null, settings, masks, time, sunlight, scale })` →
`{ rgba, width: 260·s, height: 260·s, luma, pal, drawn, rows, notes, lumaH, lumaY }`.

- Le cifre si leggono da `masks.emery`. `rgba` ha alfa 255 dentro il cerchio e 0 fuori (`P.roundAlpha`).
- Geometria (S22 §3, da `ui_time_rnd.h`): riempimento delle cifre dalla riga 52 («Ora in alto»), 28 e 136 («Ora grande»);
  fascia da 47; «Ora in basso» 3 righe sopra lo specchio; larghezza utile di una riga di cifre = corda del cerchio sulle
  righe con inchiostro meno 6 px per lato (`rowMax`, gemella di `prv_round_row_w`).
- Colore automatico sui **soli pixel visibili**: fasce [47, 149) e [108, 210); in «Ora grande» tutto il cerchio.
  `luma8` prende un parametro in più: la regola dell'alone **non guadagna copie** (restano le sette di S21).
- Come sugli altri orologi l'anteprima non mostra riga info, AM/PM, Quick View, testo grande; con il font di sistema la
  sola foto (cifre Anton in «Ora grande»).
- Fixture `fixture_preview.js` alla **versione 3**: 45 casi (erano 30), 210 glifi, blocco `round`, `max_w` in ogni riga.
  Serve `rows_inset` in `tools/round_geom.py`.
- **Oracolo dei pixel** (`test/preview_oracle.c` + `test/test_preview_oracle.js`): compila inalterati `ui_time.c`,
  `ui_time_rnd.h`, `ui_digits.c`, `luma.c`, `round_geom.c`; la foto e i pixel delle cifre entrano con `--wrap` del linker
  (cifre dai PNG delle strip, non da `digit_masks.js`). Per ogni piattaforma un campione di disegni; l'anteprima deve
  essere uguale **pixel per pixel**. Scopre da solo un C cambiato.

## 6. Due orologi sullo stesso telefono (D243, D267)

### 6.1 Che cosa promette

«Ogni foto vale per l'orologio con cui è stata aggiunta.» Una foto ha un solo formato (la pagina manda sempre e solo
quello dell'orologio collegato) e va solo agli orologi di quel formato. Tolta dalla pagina, sparisce dal **suo** orologio
alla prima occasione, anche se in quel momento è collegato l'altro. L'album è **uno**, con 12 posti in comune.

### 6.2 Il campo `due`

Nel JSON `galleria.v1.album`, **facoltativo** (manca quando non c'è niente in sospeso); `v` resta 1.

```
due: { "<formato>": { del: [[slot, crc], …], ord: true }, … }
```

- `del`: «negli orologi di questo formato questo telefono non vuole più la foto con questo CRC in questo slot»
  (CRC 0 = qualunque foto). `ord`: «a questi orologi va rimandato l'ordine».
- ciò che una versione fino alla 1.3.0 aveva lasciato in sospeso (`deleted`, `orderDirty`, senza `due`) vale per
  **l'ultimo orologio che il telefono ha visto**, cioè per il formato dello snapshot `galleria.v1.watch`. Solo se il
  telefono non ne ha mai visto uno va nella chiave `"0"` = «il primo orologio che si collega». Con un orologio solo le
  due regole coincidono; con due, così l'eliminazione non finisce all'orologio sbagliato (scelta fatta costruendo:
  non serve una scrittura in più al primo HELLO dopo l'aggiornamento). Quelle voci prendono il CRC dallo snapshot, se lì
  lo slot ha una foto; 0 solo se non si sa.
- `due` è **la fonte**. `deleted` e `orderDirty` restano nel JSON come **vista** per l'ultimo orologio visto (più le voci
  `"0"`): servono alla pagina e alle versioni vecchie.

Regole:

1. Ogni volta che una foto lascia il suo posto (tolta, sostituita, slot riusato) si segna slot e CRC **per ogni formato
   che aveva**. Una foto rimessa uguale toglie la sua voce.
2. Una «solo sull'orologio» tolta dalla pagina si segna per il **formato della pagina** (`opts.fmt`, che `index.js`
   ricorda all'apertura in `galleria.v1.cfg`), con il CRC che lo snapshot dà a quello slot.
3. All'HELLO di un orologio di formato F: partono le eliminazioni di `due[F]` il cui slot è ancora VALID; se dall'ultimo
   HELLO si è **cambiato orologio**, solo se il CRC è proprio quello (nel frattempo un altro telefono può averci messo
   una foto sua): una voce con un altro CRC si butta, una con CRC 0 parte sempre. Le voci degli altri formati non si
   toccano. Un orologio di formato ignoto riceve le sole voci `"0"`. Una voce con un CRC non intero, letta da un JSON
   rovinato, si scarta: non diventa «qualunque foto».
4. L'ordine si rimanda solo agli orologi per cui è cambiata la sequenza delle **loro** foto, o in cui una foto è stata
   sostituita nel suo posto.
5. Una foto dell'album che non ha il formato dell'orologio collegato **non blocca lo slot**: se l'orologio ha lì una foto
   sconosciuta, risulta «solo sull'orologio». Nel log una riga sola per HELLO:
   `[album] slot 0,1: foto per un altro orologio (non formato 2)`.
6. `configState` passa `deleted` (la vista) e lo snapshot solo se è del formato della pagina (D263); altrimenti la pagina
   parte senza snapshot e valgono gli slot alti di S18 (D174).

### 6.3 Versioni vecchie

- Una 1.2.0 o una 1.3.0 **legge** tutte le foto raw6 e raw1, ordine e impostazioni, e ignora `due`.
- Alla prima **scrittura** `due` sparisce: si perdono solo le eliminazioni e l'ordine in attesa per l'altro orologio, e le
  foto solo raw6r (D231). Nessuna foto raw6 o raw1 si perde.
- Tornando alla versione nuova, la foto che era da togliere ricompare come «solo sull'orologio» e la ✕ la toglie.
- In `deleted` ci sono solo le eliminazioni dell'ultimo orologio visto, riscritte su disco a ogni cambio di orologio. Se
  si torna alla versione vecchia con un'eliminazione ancora in attesa, vale la regola della vecchia: la riceve il primo
  orologio che si collega. È il difetto di quella versione, uguale con un album scritto solo da lei; con la nuova in
  mezzo non peggiora.

### 6.4 Chi ha un orologio solo

Deve vedere il comportamento della 1.3.0: stesse foto, stessi messaggi all'orologio, stesso log (salvo la riga di §6.2
punto 5, che con un orologio solo non compare) e stessa sequenza di chiamate allo storage, **a meno del campo `due`**
dentro il JSON. Lo prova il §5 di `test_formats.js`, rifatto «a un orologio per volta» contro `fixture_album_130.js`:
l'elenco delle eccezioni ammesse è nel test, e lo scopo è che resti vuoto (anche l'ordine dell'elenco `deleted` è quello
di prima). Fuori dal confronto restano solo gli HELLO di formato ignoto, che sarebbero un secondo orologio.

### 6.5 Che cosa resta

- **Le 12 foto sono in comune**: chi ha 12 foto sul Time 2 e collega un Round 2 deve toglierne per aggiungerne.
- **Le impostazioni generali sono in comune**: un Salva con un orologio le porta anche sull'altro (succede già oggi).
- Due orologi **dello stesso formato** (due Time 2): come oggi.
- **Foto coperta**: se su questo orologio c'è una foto che l'album non conosce (di un altro telefono, o dimenticata dopo
  un ritorno a una versione vecchia, o già lì su un orologio usato) nello stesso posto di una foto dell'album per un altro
  orologio, quella foto gira sull'orologio ma **non ha una tessera**. Non si perde. Per farla comparire: togliere la foto
  che la copre, salvare e riaprire la pagina; compare come «solo sull'orologio» e si può togliere.
- Album pieno con uno slot coperto: tolta la foto che copre, la pagina dice «11 di 12 foto» ma «Aggiungi foto» resta
  spento finché non si salva e si riapre. Non si perde niente.
- Un'eliminazione per un orologio che non si ricollega più resta in lista: circa 15 caratteri per ogni foto tolta o
  sostituita, senza un tetto, finché quell'orologio non si ricollega (12 voci sono circa 200 caratteri). Non va nell'URL.
- Pagina aperta con un orologio, un altro si collega prima del Salva, e nella pagina si toglie una foto «solo
  sull'orologio»: il telefono non sa più quale foto era e toglie quella che trova in quello slot.
- Se nemmeno `galleria.v1.cfg` si è potuta scrivere e il PKJS riparte a pagina aperta, il formato della pagina non si sa
  più e vale l'orologio collegato in quel momento: se è l'altro, una «solo sull'orologio» tolta finisce a lui. Usare al
  suo posto l'orologio dell'ultimo HELLO sbaglierebbe nel caso opposto (provato): resta così.
- Se a un cambio di orologio lo storage rifiuta l'album ma accetta lo snapshot, e il PKJS riparte prima che l'album si
  sia potuto riscrivere, un'eliminazione in attesa può sbagliare: una lasciata dalla versione vecchia passa all'orologio
  sbagliato; una qualunque può togliere la foto che un altro telefono ha messo in quello slot. Il rimedio breve apriva
  un buco peggiore: resta dichiarato.
- Pagina aperta prima dell'HELLO del suo orologio, e al Salva l'ultimo HELLO è di un altro (o non c'è): le foto nuove
  vanno negli slot alti senza sapere che cosa c'è lì (residuo di S18; il caso è cambiato, non cresciuto: una foto di un
  altro telefono nello slot più basso ora resta, una nello slot più alto si può perdere).
- **Due telefoni e un orologio**: un'eliminazione in attesa toglie ciò che trova in quello slot, anche se intanto l'altro
  telefono ci ha messo una foto sua, che torna quando quel telefono si ricollega. È uguale alla 1.2.0 e alla 1.3.0, e
  resta uguale di proposito (§6.4); il CRC oggi si conosce e si potrebbe evitare, ma è una differenza da decidere a parte.
- Dopo aver tolto una foto di un altro orologio la riga grigia sotto il messaggio dice ancora «tocca Salva per inviarle
  all'orologio»: la modifica va salvata, ma arriva all'altro orologio quando si ricollega.

## 7. Avviso tolto, Aiuto e testi (D244, D269)

Diff già provati: `wf/R-TXT/diff_S2B*.patch`.

- **Via**: `#slow`, `#slowLead`, `#slowHelpBtn`, `#slowFix`, il CSS `#slow p`; in `page_core.js` `SLOW_BASE_MS`,
  `SLOW_PER_PHOTO_MS`, `secondsText`, `slowThresholdMs`, `slowSeconds`, `openMs` in `normWatch`; in `page.js` il testo
  e l'apertura automatica dell'Aiuto, `fixProcedure`; l'hook `--open-ms` in `index.js` e nel dev server.
- **Restano**: `OPEN_MS` nell'HELLO, nel log `open=…ms`, nello snapshot `galleria.v1.watch` e nell'hash (dove nessuno lo
  guarda più); `dec()`; la classe `.warn`.
- **Chiavi**: via `slow_lead`, `fix_step_1`, `fix_step_2`, `fix_step_3`, `fix_step_4`; riscritte `help_btn`, `help_why`,
  `fix_lead`, `fix_tail`, `badge_no_fmt`, `msg_alike_arm` e, solo in inglese, `watch_unknown`, `watch_fmt_color`,
  `watch_fmt_bw`; nuove in coda `help_steps`, `watch_fmt_round`, `msg_removed_other`, `photos_cap_other`. Da 149 a **148**.

**La fonte dei testi è `apps/galleria/i18n/messages.json`**, nelle sei lingue; qui sotto solo italiano e inglese, com'erano
a fine blocco (D269, D275, D276).

| Chiave | Italiano | Inglese |
|---|---|---|
| `help_btn` | Qualcosa non va? | Something not right? |
| `help_why` | Puoi avere al massimo {0} foto in tutto, anche con più orologi. Galleria vuole PebbleOS 4.44.3 o più recente: se l'orologio chiede un PebbleOS più nuovo, aggiorna PebbleOS dall'app Pebble. | You can have up to {0} photos in all, even with more than one watch. Galleria needs PebbleOS 4.44.3 or newer: if the watch asks for a newer PebbleOS, update PebbleOS from the Pebble app. |
| `help_steps` | Se al posto dei passi resta «-», Galleria non può leggerli: apri Galleria nell'app Pebble e, nelle autorizzazioni, consenti i dati sulla salute. | If “-” stays in place of the steps, Galleria can't read them: open Galleria in the Pebble app and, under permissions, allow health data. |
| `fix_lead` | Se non basta, come ultima risorsa: nell'app Pebble rimuovi Galleria dall'orologio, poi installala di nuovo. | If that does not help, as a last resort: in the Pebble app, remove Galleria from the watch, then install it again. |
| `fix_tail` | Così si possono perdere le foto aggiunte in questa pagina, per tutti i tuoi orologi. Riaprila: se non ci sono più, aggiungile di nuovo, controlla le impostazioni e tocca Salva. | This can delete the photos you added on this page, for all your watches. Open it again: if they are gone, add them again, check the settings and tap Save. |
| `badge_no_fmt` | solo per {0} | only for {0} |
| `watch_fmt_round` | tonde a colori | round color |
| `watch_unknown` (solo l'inglese cambia) | Orologio non collegato: foto {0} | Watch not connected: {0} photos |
| `msg_removed_other` | Foto tolta: sparirà dal {0} quando salvi e lo ricolleghi | Photo removed: it will disappear from the {0} when you save and reconnect that watch |
| `msg_alike_arm` | Tocca di nuovo per dare lo stesso aspetto a tutte le foto di questo orologio | Tap again to give all photos for this watch the same look |
| `photos_cap_other` | {0} di {1} foto, nessuna per questo orologio, che intanto mostra 2 foto di esempio | {0} of {1} photos, none for this watch: meanwhile it shows 2 sample photos |

`{0}` in `badge_no_fmt` e `msg_removed_other` è il nome corto dell'orologio («Time 2», «Duo», «Round 2»), con uno spazio
che non va a capo fra nome e numero: lo mette `page.js`, non il dizionario. Ordine nel pannello dell'Aiuto: `help_why`,
`help_steps`, `fix_lead`, `fix_tail`, tutti e quattro con lo stesso peso a schermo. Il trattino nei testi è U+002D. Lessico
di S13 §2.2 e glossario di S10 §3 (una riga per chiave nuova o riscritta).

**Il contatore sotto «Aggiungi foto»**: di norma `photos_cap` («3 di 12 foto»). Senza nessuna tessera `photos_cap_empty`
(le due foto di esempio), salvo quando questo orologio ha una foto coperta (`tiles.hid`): allora «0 di 12 foto».
`photos_cap_other` solo se tutte queste cose sono vere: c'è almeno una tessera, c'è lo snapshot di questo orologio, nello
snapshot nessuno slot è valido, nessuna tessera è di questo orologio (né già nell'album né aggiunta adesso).

Ordine dei passi per chi tocca le chiavi: `messages.json` (si toglie dov'è, si aggiunge in coda) → usi in `page.html` e
`page.js` con la chiave letterale → `build_i18n.py` → `build_config_page.py` → glossario → test. **Un solo proprietario
di `messages.json`.**

## 8. `index.js`, dev server, strumenti

| Dove | Che cosa |
|---|---|
| `index.js` `pageFmt` | D263, con `formats.get()` per lo scollegato |
| `index.js` `configState` | snapshot solo se `watch.format === fmt`; `deleted` = la vista |
| `index.js` `galleria.v1.cfg` | porta anche `fmt`; `applyPayload(…, {fmt})` |
| `index.js` | via l'hook `open_ms` (resta `lang`) |
| `tools/galleria_devserver.py` | D270; via `--open-ms`; in relay una riga all'avvio che dice quali formati accetta |
| `tools/galleria_csp_check.py` | terza piattaforma: `'gabbro': (3, 40680)` |
| `tools/build_config_page.py` | guardia: una chiave del dizionario mai usata dalla pagina è un errore |
| `tools/gate/estrai_save.py` (nuovo) | estrae da `/save.json` i payload mandati dalla pagina: è l'oracolo dei passi `P` |
| `tools/gate/gate_round.sh` | passi `P` e `D` (§10.2) |
| `tools/gate/gate_flows.sh` | il corpo di F6 diventa una funzione; passo nuovo con la pagina vera su flint |

## 9. Test

Chi possiede che cosa durante la costruzione (un proprietario per file):

| Autore | File |
|---|---|
| **Motori** | `src/pkjs/config/pipeline.js`, `preview.js`; `test/gen_page_fixture.py`, `fixture_page.js`, `test_pipeline.js`; `test/gen_preview_fixture.py`, `fixture_preview.js`, `test_preview.js`, `mutants_preview.js`; `tools/round_geom.py`; nuovi `test/preview_oracle.c`, `test/test_preview_oracle.js` |
| **Telefono** | `src/pkjs/album.js`, `index.js`, `formats.js` (commento); `test/test_album.js`, `test_formats.js`, `test_index_retry.js`, `smoke_s5b.js` |
| **Pagina e testi** | `src/pkjs/config/page.html`, `page.css`, `page.js`, `page_core.js`; `i18n/messages.json`; glossario in `galleria-s10-i18n.md` §3; liste D70 di `build_i18n.py`; **solo lui** rigenera `i18n.js`, `fixture_i18n.js`, `config_page.js` |
| **Test della pagina** | `test/test_page.js` |
| **Strumenti** | `tools/galleria_devserver.py`, `galleria_csp_check.py`, `build_config_page.py`, `tools/gate/*` |
| **Orchestratore** | `test/Makefile`, questa specifica |

Test nuovi o rifatti:

- `test_pipeline.js`: 18 casi tondi contro `photo_prep.py` (lunghezza, CRC, `photo_id`, indici), `roundMinX` su 260 righe,
  `cropRect` 1:1, errori, `roundAlpha` (53.560 pixel visibili); i casi di emery e flint **invariati**.
- `test_preview.js`: fixture v3, casi gabbro, `unpack6r`, `rowMax` contro `max_w`; mutanti rifatti (tutti uccisi).
- `test_preview_oracle.js`: §5.
- `test_formats.js`: §5 a un orologio per volta contro la 1.3.0 (§6.4); §4 esteso a `due` (ritorno alla 1.2.0 e alla
  1.3.0); **§7 nuovo**: vite a caso con tre orologi (200 vite), 0 foto perse, 0 foto rimaste, 0 ordini sbagliati.
- `test_album.js` §15: i 13 casi di `wf/R-DUE/prove/scenari.js`.
- `test_index_retry.js`: `aa*` aggiornati; casi nuovi `ab*`: lo stato vero di `index.js` con un Round 2, riletto da
  `page_core.decodeState`, dà `gabbro` e 3; snapshot di un altro formato → pagina senza snapshot; `cfg` con `fmt`;
  **spia sulla lunghezza dell'URL** (album vuoto, orologio già visto: il limite si fissa sulla misura finale).
- `test_page.js`: filtro `GAL_SEZIONI` (un giro parziale esce sempre con 3); sezioni 1h, 2a, 4e, 4f, 8e rifatte senza
  l'avviso; parte **R2** in coda: stato gabbro letto, foto aggiunta (260×260, ritaglio 1:1, `encodeRound`, voce
  `{fmt: 3, len: 40680}`), **`sunlight` acceso con il formato 3**, canvas 520×520 a 260 px, Bayer e niente Atkinson, stili e
  colori tutti disponibili, `NEXT_PHOTO_KB[3]`, foto di un altro orologio (posto, badge, azioni, messaggio), miniatura non
  deformata; 4h, 4g, 7e e AF-rev4 estese al formato 3. La parte R2 la scrive un autore **diverso** da chi scrive la pagina,
  partendo da questa specifica.

## 10. Gate del blocco

Tutti senza hardware.

### 10.1 Su PC

1. `make -C apps/galleria/test` uscita 0, con l'oracolo dell'anteprima e i controlli nuovi; `make -C apps/galleria/test
   mutants` tutti uccisi; `make -C apps/galleria/test csptest` verde sulle tre piattaforme.
2. Pagina inlinata sotto il tetto di 98.304 B; URL ad album vuoto misurato per piattaforma e fissato nella spia.
3. `pebble build` verde su emery, flint e gabbro; `pbw_info.py` con le attese del ramo; `elf_equiv.py confronta` contro
   `rif-s22`: **IDENTICI** su emery e flint; le sezioni di gabbro uguali a quelle di inizio blocco
   (`~/galleria-gate/s23-2026-12-27/rif-inizio/sezioni.txt`).
4. Foto byte per byte: Python ↔ JS (`test_pipeline.js`) e JS ↔ C (payload espanso con `round_geom.c`).

### 10.2 In emulatore

| Passo | Che cosa | Verde se |
|---|---|---|
| P1 | una foto aggiunta dalla **pagina vera** (Firefox senza finestra, dev server in relay) arriva al Round 2 | 40.680 B in 10 messaggi; CRC spedito = CRC della pagina; `rnd: res` e `rnd: fb` con `bad=0` e i CRC attesi |
| P2 | una PNG già 260×260, opzioni di serie | il file uscito dalla pagina è uguale a quello di `photo_prep.py` |
| P3–P5 | foto con aspetto proprio; sostituzione nello stesso slot; togli; 12 foto in più Salva | l'orologio ha le foto giuste, niente errori |
| D0–D8 | un telefono, due orologi (emery + gabbro), partendo dalla **1.2.0** congelata: foto di emery mai mandate a gabbro; una foto di emery tolta con gabbro collegato sparisce da emery al suo HELLO; ritorno alla 1.2.0 e di nuovo avanti; poi lo **slot conteso**: i due orologi hanno una foto nello stesso posto e si toglie prima l'una e poi l'altra | nessuna foto persa fra quelle che la 1.2.0 conosce; ogni volta un'eliminazione sola, quella giusta, all'orologio giusto |
| F6 su flint | la pagina vera aperta in emulatore sul Duo | si apre, stato letto, nessun errore |
| regressione | `gate_flows.sh` e `gate_core.sh` su emery e flint, `gate_round.sh` su gabbro | flussi come `s22f` salvo le righe che cambiano di proposito; scatti identici a `s22a`; `ESITO: 0 problemi` |
| anteprima | l'anteprima rotonda contro gli scatti di gabbro del collaudo (`compare_shots.js` della ricognizione, sugli scatti dei passi `T`) | uguali pixel per pixel, tolte la riga info e la cornice che il tool ritaglia. Il confronto con il C vero è già dentro `make` (oracolo, §5) |

**I passi `P`, `D` e `F6.flint` girano solo se scritti nel comando**: senza argomenti `gate_round.sh` e `gate_flows.sh` fanno i
passi di sempre, e un `ESITO: 0 problemi` non dice niente della pagina né dei due orologi. I `D` vanno insieme e in
ordine (lo script lo controlla); `P5` prima di `P4`, così `P4` usa l'album fatto dalla pagina.

Limiti dell'emulatore da rispettare: `tools/gate/README.md` e `apps/galleria/CLAUDE.md` (spazio dei file, `pebble wipe`
che cancella tutte le piattaforme, `emu-app-config` solo con `--emulator`).

## 11. Che cosa resta dichiarato

- **Nessun Round 2 vero**: `getActiveWatchInfo` su un orologio vero, la pagina nella WebView con un Round 2 collegato,
  resa dei colori «ottimizzati» sul pannello.
- **La pagina in una WebView vera** (Android, iPhone) con il formato 3: provata solo in Firefox.
- **Lunghezza dell'URL**: su Time 2 e Round 2 l'URL supera già ad album vuoto il più lungo mai aperto su un telefono
  vero (209.247 caratteri, Android, settembre); con 12 foto lo superava già prima. Il tetto di Android scritto nei
  documenti è 2 MiB: non ci si aspetta un guasto, ma non è provato. Su iPhone non è mai stato aperto niente oltre 138.249.
- **Su iPhone** entrano 3 foto del Round 2 per Salva (4 del Time 2): la pagina lo previene, l'utente lo nota.
- §6.5 (12 foto e impostazioni in comune, due orologi uguali).
- **Trattino alle 00:00** (D273): alle 00:00 i passi sono «-» fino alle 00:01. **Visto in emulatore** il 27/12/2026 (emery,
  PebbleOS 4.44.3; scatti fuori dal repo, `~/galleria-gate/s23-2026-12-27/mezzanotte/`). Causa letta nel C:
  `prv_read_steps` chiede se i passi sono leggibili fra l'inizio di oggi e adesso, e alle 00:00:00 l'intervallo è vuoto.
  Difetto vecchio, su tutti e tre gli orologi e anche nella 1.2.0 pubblicata; su un orologio vero non è mai stato guardato.
- Quattro commenti del C citano ancora l'avviso (`storage.c` due, `storage.h`, `sync_proto.c`): si riscrivono quando il C
  cambierà.

## 12. Risultati (27/12/2026)

**Vale solo per l'emulatore e per il PC: nessun Round 2 vero è mai stato provato (D184, D242, D260). Niente è committato
(D241) e niente è pubblicato.** Rapporti di ogni agente, fuori dal repo: `~/galleria-gate/s23-2026-12-27/wf/`.

### 12.1 Numeri

| Che cosa | Inizio S23 | Fine S23 |
|---|---:|---:|
| Pagina inlinata (tetto 98.304 B) | 90.798 B | **93.085 B** (margine 5.219) |
| Chiavi i18n × 6 lingue | 149 | **148** |
| URL ad album vuoto, orologio già visto: emery / flint / gabbro | 208.073 / 184.407 / 208.075 | **212.275 / 188.608 / 212.276** caratteri (spia: 215.000 / 191.000 / 215.000) |
| Bundle PKJS | 412.646 B | **426.928 B** |
| `album.js` | 60.768 B | 72.832 B |
| Statico dell'orologio: emery / flint / gabbro | 30.880 / 30.768 / 30.688 B | **uguale**: il C non è cambiato |

`elf_equiv.py confronta` contro `rif-s22`: **`ESITO: IDENTICI su emery, flint`**; le sezioni di gabbro hanno gli stessi
SHA-256 di inizio blocco. Build verde sulle tre piattaforme; `pbw_info.py` con le attese del ramo: `esito: ok`.

### 12.2 Su PC

- `make -C apps/galleria/test`: **uscita 0 in 184 s**. `test_page.js` 3.899 / 3.924 ok (erano 3.288 / 3.313), `test_album.js`
  2.682 (2.301), `test_formats.js` 4.264 (2.150), `test_index_retry.js` 777 (657), `test_pipeline.js` 576 (440),
  `test_preview.js` 3.724 (2.511), oracolo dell'anteprima 41 ok con 792 disegni uguali al C; `mutants` 89 uccisi su 89;
  `csptest` verde su emery, flint e gabbro.
- Foto del Round 2 identica al byte a `photo_prep.py`: 120 combinazioni su 120 in node, 10 su 10 nel browser con la pagina vera.
- Anteprima rotonda uguale al C in 107.040 disegni e a 140 scatti dell'emulatore di S22.
- Chi ha un orologio solo: zero scarti con `album.js` della 1.3.0 (4.000 operazioni nella suite, 32.000 fuori).
- Due orologi: 13 casi e vite a caso con tre orologi, 0 finite male (il codice fino alla 1.3.0 ne sbaglia 595 su 600).
- Nove lenti finali con i loro verificatori: nessun rilievo alto, 2 medi e 26 bassi; che cosa ne è stato: D275–D277, §6.5, §11.

### 12.3 In emulatore (PebbleOS 4.44.3)

| Corsa | Che cosa | Esito |
|---|---|---|
| `gate_round.sh s23p2 P1 P2 P3 P5 P4` | dalla pagina vera al Round 2 | **`ESITO: 0 problemi`** (prima corsa pulita `s23p`: 218 s) |
| `gate_round.sh s23d2 D0 … D8` | un telefono, due orologi, dalla 1.2.0 e ritorno, slot conteso | **`ESITO: 0 problemi`** (`s23d`: 280 s) |
| `gate_flows.sh s23ff F4 F6 F6.flint` | la pagina vera su Time 2 e Duo | **`ESITO: 0 passi falliti`** in 140 s; contro `s22f`, in F6 cambia solo la lunghezza dello stato |
| `gate_flows.sh s23f1` (tutti i flussi tranne F6) | telefono finto su Time 2 e Duo | **`ESITO: 0 passi falliti`** in 904 s |
| regressione finale | `gate_round.sh`, `gate_core.sh`, `gate_flows.sh` di sempre | verde. `gate_round.sh s23r` `ESITO: 0 problemi` in 2.624 s (contro `s22r3` 950 scatti su 953 identici; i tre diversi mostrano solo un minuto diverso sull'orologio); `gate_core.sh s23a` (tutti i passi tranne `tests`) `ESITO: 0 problemi` in 3.515 s (`compare.py s22a s23a`: 119 scatti su 119 identici); `gate_flows.sh s23f` `ESITO: 0 passi falliti` in 866 s; i passi nuovi rifatti sui sorgenti definitivi (`s23p2`, `s23d2`, `s23ff2`) verdi |

P1 è andato verde al primo tentativo: una foto aggiunta dalla pagina arriva al Round 2 dell'emulatore con lo stesso CRC nella
pagina, nel telefono, sull'orologio e sullo schermo. Nei passi nuovi **nessun difetto dell'app**; l'unico passo rosso in messa
a punto era dello script (la copia del `.pbw` che pypkjs tiene in `app_cache`, §2). Anteprima contro emulatore: 0 pixel
diversi anche su due foto mandate dalla pagina vera.

Scatti di questo blocco: `docs/design/galleria/s23_*.png` (elenco in `docs/design/galleria/README.md`).

## 13. Come è stato fatto

Modelli secondo D172: **Fable** ha orchestrato (lettura dello stato, brief, questa specifica, scelte di UX sugli scatti dei
prototipi, `test/Makefile`, triage di ogni rilievo, verifica del trattino a mezzanotte, suite e build finali, scatti,
regressione in emulatore); **non ha scritto C**, perché in questo blocco il C non è cambiato. **Opus** ha fatto tutto il
resto, senza subagenti Fable.

| Fase | Agenti Opus | Che cosa |
|---|---:|---|
| Ricognizione | 7 | pipeline, editor, anteprima, due orologi, testi, strumenti, test: fatti verificati e **prototipi in copia**, con gli scatti su cui decidere la UX |
| Costruzione, prima ondata | 15 | cinque catene su file disgiunti nel repo vero (motori, telefono, testi e avviso, strumenti, script del collaudo): autore → scettico con i mutanti → correttore |
| Costruzione, seconda ondata | 5 | la pagina del Round 2 e, da un **autore diverso che non vede il codice**, i suoi test dalla specifica; poi arbitro, scettico, correttore |
| Lenti finali | 17 | nove lenti e otto verificatori |
| Correzioni dopo le lenti | 4 | telefono, pagina e testi, uno scettico in più, ultimi ritocchi |
| Collaudo in emulatore | 1 | passi `P`, `D`, `F6.flint`, messa a punto degli script |
| Documenti e controlli finali | 12 | redattori su file disgiunti, verificatori, correttore, scatti, CI in locale |

Che cosa ha funzionato: decidere la UX **sugli scatti di un prototipo** prima di scrivere la specifica; prototipi della
ricognizione riusati come punto di partenza (la pagina vera è arrivata al Round 2 dell'emulatore al primo tentativo); per
la pagina, test scritti dalla specifica da chi non vede il codice (0 rossi al primo incontro, e 62 difetti messi apposta
per provare che il verde non era vuoto); per il cuore del telefono, il confronto «a un orologio per volta» con la versione
di prima, portato a zero scarti.
