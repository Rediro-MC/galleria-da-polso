# S17 — Migrazione della toolchain: pebble-tool 5.0.40 → 5.2.0, SDK 4.33.1 → 4.44 (le release restano sul 4.33.1)

> **Stato: migrazione dell'ambiente di sviluppo, 21–22/11/2026.** Nessuna riga di codice C cambiata. Le modifiche al
> repo (setup, CI, vincoli delle dipendenze, `tools/pbw_info.py`, `package.json`, commenti del PKJS e dei test,
> documenti) **non sono committate** (commit solo su richiesta dell'utente) e **la CI nuova non è mai girata**.
> Richiesta dell'utente (21/11/2026): passare al nuovo SDK e al nuovo pebble-tool; per l'ambiente supera D159 di S16
> («restare sull'SDK 4.33.1»), per le release vale D162. Le decisioni **D162–D167** (§9) sono **prese dall'orchestratore**
> come scelte prudenti («non cambiare ciò che gli utenti ricevono senza una scelta esplicita dell'utente») e sono **da
> confermare con l'utente**, che può rovesciarle.
>
> → **24/12/2026 (S18)**: **D162 è rovesciata per le release da D168** (scelta dell'utente: dalla 1.1.0 si compila con
> l'SDK **4.44**, solo PebbleOS 4.44.3 o superiore); il 4.33.1 è la **build di riserva** (D169, aggiorna D166) e D165 è
> aggiornata da D170. Vedi `galleria-s18-release-110.md` §8–§9. Le modifiche di S17 sono state **committate e pushate il
> 24/12/2026** con `27fbced`, insieme a S18, e la **CI a due SDK** ha girato per la prima volta: **verde**. La
> **1.1.0** è stata pubblicata il 24/12/2026 con l'SDK 4.44 e `pebble publish --pbw` (record in
> `apps/galleria/store/PUBLISH.md`).
>
> → **24/12/2026 (S20)**: il tool è ora il **5.5.1** (D187) e l'unico SDK è il **4.44**: il 4.33.1 e il 4.17 sono stati tolti
> dal disco (D185; è anche la proposta (d) del §9), quindi la build di riserva di D169 non c'è più. La CI ha il solo 4.44 e con
> questa matrice non è ancora girata su GitHub. Vedi `galleria-s20-base-nuova-120.md` §1 e §5.

## 0. Metodo

- **Gate ripetibile prima/dopo**: gli stessi script (`gate_core.sh`, `gate_flows.sh`, fuori dal repo, §12) con le due
  toolchain, emulatore in esclusiva: test host, build pulite delle tre app e delle varianti di debug, screenshot a ora
  fissa, log, heap, `heapprobe`, flussi PKJS; confronto con `compare.py`. Baseline il 21/11 dalle 18:40 alle 23:17;
  aggiornamento 23:21–23:22; gate nuovo dal 21/11 alle 23:22 al 22/11 alle 00:24; flussi nuovi 00:24–00:30.
- **Lenti in sola lettura** sui sorgenti delle due versioni: `tool_cli`, `pypkjs3`, `sdk_c_abi` (API C, ABI, header,
  build), `fw_minimo` (loader del firmware a ogni tag, app del telefono, store), `manifest_v2`, `inventario_repo` (righe
  dei documenti che cambiano, INV00–INV30); **scettici** su `sdk_c_abi`, `fw_minimo`, `manifest_v2`. **Prove in
  emulatore** il 22/11, 10:15–10:47: affermazioni dei documenti con tool 5.2.0 e fw 4.44.3 (§6), firmware minimo sulle
  immagini QEMU delle release (§3).
- **Modelli**: orchestratore **Fable**; **tutti gli agenti su Opus** per istruzione dell'utente (Fable solo come
  orchestratore): 9 lenti e scettici, 1 baseline dei flussi, 2 per le modifiche al repo, 2 per le prove in emulatore, più
  7 per i documenti (verificatore dei fatti, 3 redattori, 2 revisori, correttore): 21 agenti arrivati in fondo. **Classificazione per importanza** (regola del progetto): *alta* = lenti
  `sdk_c_abi`, `fw_minimo`, `manifest_v2`, i tre scettici, baseline dei flussi, prove in emulatore, `tools/pbw_info.py`
  e manifest; *medio-bassa* = lenti `tool_cli`, `pypkjs3`, script di setup, CI, commenti del PKJS; *bassa* = inventario
  del repo, documenti. **Per l'istruzione dell'utente anche i compiti alti sono andati a Opus.**

## 1. L'ambiente, prima e dopo (`new/env.txt`)

| Cosa | Prima (fino al 21/11/2026) | Dopo |
|---|---|---|
| pebble-tool | 5.0.40 | **5.2.0** (Python del venv 3.13.15) |
| SDK attivo | 4.33.1 | **4.44** (4.33.1 e 4.17 restano installati) |
| Firmware dell'emulatore | 4.33.2 | **4.44.3** |
| QEMU | 10.1.5-pebble14 | **10.1.5-pebble19** (stesse librerie: `tools/qemu-pebble-wrapper` e `tools/pebble-env.sh` invariati) |
| gcc ARM | 14.2.1 | 14.2.1 (toolchain identica al byte) |
| pypkjs | 2.0.7 (V8) | **3.0.4** (quickjs-ng 0.18.0.2) |
| libpebble2 / Pillow del venv | 0.0.31 / 12.3.0 | 0.0.35 / 13.0.0 |
| Dati dell'emulatore | `~/.local/share/pebble-sdk/4.33.1/<piatt>/` | `~/.local/share/pebble-sdk/4.44/<piatt>/` |

- Comandi: `pebble kill`; `uv tool install pebble-tool==5.2.0 --python 3.13 --force`; `TMPDIR=$HOME/galleria-gate/tmp
  pebble sdk install 4.44` (versione esplicita). Dipendenze: `new/freeze-pebble-tool-5.2.0.txt`, fissate da D164. Disco:
  da zero su una home finta 707 MB (4.44) e 767 MB (4.33.1); sulla home vera (`du -sm`, 22/11) 709 e 785 MiB. Backup
  della toolchain vecchia (SDK, venv del tool 5.0.40, freeze): `~/pebble-toolchain-backup-2026-11-21/`, 1,8 GB,
  cancellabile quando la migrazione è consolidata. L'SDK 4.33.1 è ancora scaricabile (HTTP 200 il 22/11).
- Ogni versione di SDK ha la sua cartella dati (flash dell'emulatore e `localStorage` di pypkjs): con il 4.44 l'album del
  «telefono» riparte vuoto e `pebble wipe` tocca solo l'SDK attivo.

## 2. Risultati misurati prima/dopo (`cmp_old_new/REPORT.md`)

1. **Test host**: `make -C apps/galleria/test` verde con entrambe (61 s prima, 66 s dopo).
2. **Build pulite senza define** (footprint = «Total footprint in RAM» stampato dalla build):

   | App | 4.33.1 emery / flint | 4.44 emery / flint | Differenza |
   |---|---|---|---|
   | Galleria | 29.300 / 29.188 B | **29.408 / 29.296 B** | +108 B |
   | Galleria, heap del report | 101.772 / 36.348 B | 101.664 / 36.240 B | −108 B |
   | Galleria, `pebble-app.bin` | 27.876 / 27.764 B | 27.980 / 27.868 B | +104 B |
   | Galleria, risorse | 176.668 / 50.596 B | 176.668 / 50.596 B (sha uguale) | 0 |
   | Galleria build M (`TIMING`+`HEAP`) | 30.812 / 30.700 B | 30.920 / 30.808 B | +108 B |
   | hello-emery | 833 / 833 B | 944 / 944 B | +111 B |
   | heapprobe | 1.368 / 1.364 B | 1.476 / 1.472 B | +108 B |

   Il `.text` dei sorgenti esce identico al byte: `nm` è uguale salvo i due simboli nuovi dell'avvio dell'SDK
   (`pbl_process_entry` 112 B, `s_atexit_run` 4 B) e `__pbl_app_info`, l'header, da 130 a 132 B; spariscono `.init` e
   `.fini`. La formula «`size -A` .text+.data+.bss **+ 256**» vale per Galleria con il 4.33.1; con il 4.44 è **+ 248**
   (header 132 + build-id 36 + .got 68 + .got.plt 12) e cambia da app ad app: fa fede il «Total footprint in RAM» della
   build (per Galleria emery con il 4.44 coincide con la colonna `dec` di `arm-none-eabi-size` senza `-A`: 29.408).
   `pebble build --sdk 4.33.1` dà ancora 29.300 / 29.188 B.
3. **Screenshot a ora fissa** (18 varianti di layout, font, stile, lingua, colore, più 12 h, Quick View, ExtraLarge,
   batteria; emery e flint): **85, di cui 77 identici al pixel**; gli 8 diversi dipendono per costruzione dall'ora reale
   (3 della prova Bluetooth, 4 della scossa, `m_flint`). Il fw 4.44.3 disegna Galleria come la 4.33.2, LECO compreso.
   **Log dell'app** (29): le righe `storage:`, `settings:`, `ui_time:`, `luma(...)` sono **identiche**; cambiano solo
   ora, heap e tempi (colore e alone invariati).
4. **Heap in emulatore dopo il primo render**: `used` identico, `free` −104 B su emery e su flint in tutte e tre le righe.

   | Build | fw 4.33.2 emery / flint | fw 4.44.3 emery / flint |
   |---|---|---|
   | senza define (layout A, Anton) | 41.972 / 24.692 B | **41.868 / 24.588 B** |
   | `DEMO_INDEX=1 DEBUG_LAYOUT=2` («Ora in basso») | 42.020 / 24.740 B | 41.916 / 24.636 B |
   | `DEMO_INDEX=1 DEBUG_LAYOUT=1` («Ora grande») | 38.044 / 24.272 B | 37.940 / 24.168 B |

   −112 B compare solo con `DEMO_INDEX=1` da solo (42.028 → 41.916 e 24.748 → 24.636) e in `heapprobe` a `main` su emery
   (129.680 → **129.568 B**; flint 64.144 → **64.040 B**, −104). `malloc` massima 124 KiB su emery e 32 KiB su flint
   (128 e 64 KiB → `NULL`), `GBitmap` full-screen −45.640 / −3.400 B: invariati.
5. **Persist e disegno** (tempi di QEMU, non dell'orologio): la build M all'avvio legge **una** foto (slot 0, `valid=2`):
   `init: open=11 … tot=56 ms` → `open=3 … tot=26 ms` su emery (flint `tot` 29 → 20 ms), foto 6 → 3 ms su emery, 1 → 1 ms
   su flint. Sulla build seed (4–5 letture) la foto costa 5–8 ms → 3–6 ms su emery, 0–1 ms su flint con entrambe. `draw`:
   emery 2–3 ms (prima) e 2–5 ms (dopo), flint 16–19 ms (prima) e 16–17 ms (dopo).
6. **Flussi PKJS**: **12 su 12 OK con entrambe** (F0, F1, F2, F3.crc, F3.dup, F3.interrupt, F4, F5, F6, F7, F8.emery,
   F8.flint; `SUMMARY.txt` ha 13 righe perché la prima è l'intestazione): sync a freddo di 3 foto su emery e flint,
   riavvio senza ritrasmissioni, scenari `dup`, `crc`, `interrupt`, impostazioni dal dev server, pagina vera via
   `emu-app-config` + Firefox headless con Salva, album ancora presente dopo `pebble kill`. Differenze attese: `pkjs>`
   senza il prefisso `./src/pkjs/index.js:99:0`; `pkjs> WARN: localhost is on the local network…` a ogni avvio **perché
   la copia provata non aveva ancora `"manifestVersion": 1`** (con la v1 non deve comparire); sync più rapida (emery
   787 / 972 / 1.657 → 687 / 824 / 890 ms per foto, flint 203 / 200 / 233 → 196 / 187 / 220 ms; dal `JS_READY` a fine
   sync 3.678 → 2.625 ms e 1.050 → 788 ms); `maxChunk` 4096 / 3072 invariato; stato della pagina 81.852 → 81.851 car.
7. **Avvisi di build**: gli stessi 2 del linker (segmento RWX); con il 4.44 e senza `manifestVersion` anche «package.json
   declares no usesPermissions…», sparito con D163. **`.pbw`**: 1.088.192 B nel gate nuovo (copia senza
   `"manifestVersion": 1` e prima dei commenti del PKJS); con il repo di oggi **1.089.004 B** (gate `final`, 22/11).

## 3. Firmware minimo: una build 4.44 parte solo da PebbleOS 4.44.3

- **Timbro**: l'SDK 4.44 timbra ogni app **5.0x6e (5.110)**, struct dell'header 0x10.0x01; il 4.33.1 **5.0x6a
  (5.106)**, struct 0x10.0x00. Non c'è modo di abbassarlo.
- **Regola** (lente `fw_minimo` + scettico, verificata sul sorgente a ogni tag e sui firmware pubblicati per PT2 e 2 Duo):
  un'app parte se «major == 5 e minor dell'app ≤ minor del firmware». Minor del firmware: 4.32.0–4.38.4 = 0x6a;
  4.39.0–4.42.0 (tutte le 4.41.x) = 0x6b; 4.43.0–4.44.2 = 0x6d; **4.44.3–4.44.4 = 0x6e**; 4.45.0–4.47.2 = 0x6f. Quindi
  **build 4.44 → solo firmware ≥ 4.44.3; build 4.33.1 → da 4.32.0 a 4.47.2**.
- **Visto in esecuzione** sulle immagini QEMU delle release (22/11):

  | Firmware | `.pbw` SDK 4.33.1 (5.106) | `.pbw` SDK 4.44 (5.110) |
  |---|---|---|
  | 4.41.3 emery | parte | **rifiutato** (console: «…(5.110), we only support version (5.107)») |
  | 4.44.2 emery e flint | parte | **rifiutato** («…we only support version (5.109)») |
  | 4.44.3 emery e flint | parte | parte |
  | 4.47.2 emery (firmware del PT2 dell'utente) | parte | parte |
  | 4.33.2 (emulatore `--sdk 4.33.1`) | parte | **rifiutato**: `pebble install` stampa «App install failed.» (rc 1 dopo 16 s) |

- **Che cosa vede l'utente**: l'installazione «riesce» (l'app sostituisce la versione precedente), è il lancio che
  fallisce: riquadro con il triangolo di avviso e **«This app requires a newer version of the Pebble firmware.»** (su flint
  troncato). **Caso dello store riprodotto** su 4.44.2 (sola BlobDB insert, come fa il telefono): Galleria si chiude e
  compare il menu; dopo circa 30 s senza tasti il riquadro, che non scade e torna 30 s dopo ogni Indietro; Indietro dal
  menu dà un ciclo di riquadri (13 pressioni di fila; né Indietro tenuto, Select, Su, Giù o l'attesa lo chiudono). **Un
  riavvio non risolve**: se ne esce solo scegliendo un'altra watchface da «Watchfaces» entro i 30 s (Galleria resta
  «Active», ultima voce: serve Su) oppure aggiornando il firmware.
- **Nessun filtro a monte**: né l'app del telefono né lo store filtrano per firmware; le app si aggiornano da sole a ogni
  sync del locker, l'aggiornamento automatico del firmware è spento di serie (si può accendere). Da qui D162.
- Il QEMU dell'SDK attivo (pebble19) avvia tutte le immagini delle release provate (emery 4.41.3, 4.44.2, 4.44.3, 4.47.2;
  flint 4.44.2, 4.44.3): il QEMU dell'SDK 4.33.1 non serve più. Con `--qemu` diretto il tool 5.2.0 non stampa «App
  install succeeded.»: riuscita = rc 0, rifiuto = rc 1 con `TimeoutError` dopo 15 s.

## 4. Manifest v1 e v2

- Con l'SDK 4.44 l'`appinfo.json` del `.pbw` porta `manifestVersion: 2` di serie e la build di Galleria avvisa
  «package.json declares no usesPermissions…». `"manifestVersion": 1` nel blocco `"pebble"` di `package.json` tiene il
  comportamento di oggi (app «legacy»): è **D163** (opzione A), identico alla 1.0.0 pubblicata, nessun avviso;
  hello-emery e heapprobe restano come sono (senza PKJS non cambia nulla).
- La v2 corretta per Galleria sarebbe `"manifestVersion": 2` + `"usesPermissions": ["Health"]` (mai `LocalNetwork`, mai
  `pebble convert-manifest`), ma con la v2 la pagina `data:` riceve CSP / content blocker sul telefono e non è mai stata
  provata così: opzione B, rimandata alla prossima release con il gate della pagina sul telefono (Android e iPhone, app
  ≥ 2.0.0). Un futuro SDK (revisione 114, già sul ramo main di PebbleOS) rifiuterà la build di Galleria in v1.
  → 24/12/2026 (S20): la soglia letta poi nel sorgente dell'app Pebble (`PermissionRegistry.kt`) è il timbro **5.113**
  (non 114). Che da lì fallisca la build di un'app che usa la salute senza dichiarare `Health` è solo riferito (piano S19
  §2.1, dal sorgente di PebbleOS): in S20 non è stato ricontrollato. La 1.2.0, in preparazione, passa
  al manifest 2 con `Health` (D182, D189).

## 5. pebble-tool 5.2.0 e pypkjs 3.0.4, in breve

- **Ora dell'emulatore**: la 5.2.0 rimette l'ora del PC solo con il comando che AVVIA l'emulatore; la 5.0.40 la mandava
  a ogni connessione (verificato sul sorgente). `emu-set-time` ora resta (§6).
- **Invariati**: `emu-app-config`, formato dei log, «App install succeeded.», «MEMORY USAGE»; `pebble analyze-size`
  ancora rotto; `--sunlight` da non usare (QEMU pebble19 non lo conosce). **SDK**: `pebble sdk install latest` segue il
  canale dell'account loggato → sempre versione esplicita; il download (~240 MB) va in `$TMPDIR`; il venv degli SDK deve
  avere lo stesso Python del tool (3.13), altrimenti viene ricreato.
- **`pebble publish` compila con l'SDK ATTIVO**: con il 4.44 attivo una release uscirebbe timbrata 5.110. L'opzione
  nuova che ci serve è `--pbw FILE` (`--sdk` c'era già nella 5.0.40). Per D162 la release si compila con `pebble build
  --sdk 4.33.1`, si controlla con `tools/pbw_info.py` (D165) e si carica con `pebble publish --pbw build/galleria.pbw`
  (`apps/galleria/store/PUBLISH.md`, sezione «Dal 22/11/2026 (S17)»); `pebble publish --sdk 4.33.1` compilerebbe e
  caricherebbe in un colpo solo, senza il controllo prima.
- **pypkjs 3.0.4**: nessuna rottura per il PKJS di Galleria. AppMessage in ingresso con le sole chiavi-nome (`gv()` di
  `sync.js` regge); righe `pkjs>` senza il prefisso `./src/pkjs/index.js:N:0`; `localStorage` ancora `dbm.dumb` (il
  ripiego dev `removeItem`+`setItem` serve ancora); `pebble kill` manda SIGTERM, non SIGKILL.
- **Il pin del solo tool non fissa le dipendenze**: `uv tool install pebble-tool==5.0.40` oggi installa già pypkjs 3.0.4
  e Pillow 13 (visto nel log della CI del 21/11). Da qui il file di vincoli di D164.

## 6. Affermazioni dei documenti riverificate (tool 5.2.0 + fw 4.44.3, 22/11/2026)

| Affermazione (dove) | Esito |
|---|---|
| «emulatore già avviato: una watchapp resta nel launcher, premere Select» (`CLAUDE.md` Comandi) | **CAMBIATA**: l'app parte sempre, emulatore fresco o già avviato, watchface (rilanciata) e watchapp (3 prove). Select su una watchface apre ancora il launcher |
| «pypkjs risincronizza l'ora dopo pochi s: screenshot subito» (`CLAUDE.md` Comandi) | **CAMBIATA**: l'ora di `emu-set-time` resta e scorre; non la rimettono `emu-steps`, `emu-time-format`, screenshot, reinstall, `pebble logs`. Solo un QEMU nuovo riparte con l'ora del PC e 0 passi. Era il tool 5.0.40, non pypkjs |
| Salto dell'ora di ore esatte | **Né 4.44.3** (emery e flint) **né 4.33.2** (solo emery; flint 4.33.2 non provato) ridisegnano una watchface a `MINUTE_UNIT`: l'ora vecchia resta fino al cambio di minuto (≤ 60 s); un salto che cambia il minuto si vede entro ~3 s |
| «`[PHONESIM] [WARNING] …footer` dopo `emu-tap` o Quick View: rumore innocuo» | **CAMBIATA**: le genera solo `pebble screenshot`, circa 21 righe per scatto; resta rumore innocuo |
| «`emu-bt-connection` non consegna l'evento a `connection_service`» | **CONFERMATA** su emery e flint (nessuna riga `bt:`, nessuna icona). Ogni comando fa ripartire `JS_READY`/`HELLO` del PKJS; fuori da una sync il tool resta raggiungibile |
| «`emu-set-content-size` ha effetto al riavvio dell'app» | **CONFERMATA**: il comando chiude l'app e porta al launcher; al riavvio `cs=3 band=110` |
| «`emu-app-config`: query ≤ 64 KB» | **CONFERMATA e precisata**: `/close?` accetta al più **65.514 B** (HTTP 200 e `webviewclosed`); da 65.515 B risponde 414 e il comando resta appeso |
| «`pebble analyze-size` stampa 0» | **CONFERMATA**; `arm-none-eabi-size` senza `-A` dà nella colonna `dec` il footprint della build (29.408 per Galleria emery) |
| «`pebble wipe` cancella anche il `localStorage` di pypkjs» | **CONFERMATA, percorso cambiato**: solo i dati dell'SDK attivo (`~/.local/share/pebble-sdk/4.44/`); 4.33.1/ e 4.17/ restano |
| «`dbm.dumb` si chiude pulito solo a `pebble install`» | il `localStorage` è sopravvissuto a `pebble kill` dopo una sync (flusso F7): il ripiego dev continua a funzionare |
| «APP_LOG troncato a ~100 caratteri, prefisso compreso» (`apps/galleria/CLAUDE.md`) | **PRECISATA**: il firmware tronca il **corpo** a **87 caratteri** (il prefisso `file:riga> ` si aggiunge). **Nuovo**: 255 caratteri ok, **256 → «App fault»** (emery e flint, fw 4.44.3); oltre 256 non provato |
| «`persist_write_*` ritorna i byte scritti» | **CONFERMATA**: int 4, data n, string strlen+1, bool 1; `persist_write_data` oltre 256 B troncato a 256 senza errore; `persist_get_max_size()` = 1.048.576 |
| `app_message_inbox_size_maximum()`; Quick View su emery | 8.200 su emery e su flint (outbox 8.200); peek 59 px (area libera 169), misurato sui pixel |
| Persist con 12 foto in emulatore | il fw 4.44.3 **ha la correzione della issue #2106**: fine della sync ~19 s dopo l'install (avvio dell'app compreso); per foto 0,66–2,06 s lato PKJS e 0,71–1,98 s lato C, 12ª 1,05 s (C) e 1,13 s (PKJS); poi `init: open=11 … tot=40 ms`. Il caso «senza correzione» vuole l'emulatore `--sdk 4.33.1` |

## 7. Insidie dell'emulatore

- **Salto dell'ora di ore esatte** (§6): non è un cambio del firmware. Che il ridisegno visto nel gate vecchio sul 4.33.2
  venisse dal tool 5.0.40, che mandava l'ora a ogni connessione, è una **deduzione non provata**: la controprova con il
  QEMU pebble14 non è riuscita (install in timeout, QEMU mai registrato dal tool).
- **Comandi `emu-*` a vuoto dopo un avvio a freddo**: visti il 21/11 con pebble-tool 5.0.40 (tre volte su tre); con il
  5.2.0 il 22/11 non si sono ripresentati nei 2 casi provati, che non bastano per dichiararla superata.
- Verso un emulatore avviato con `--sdk 4.33.1` anche ogni comando `emu-*` vuole `--sdk 4.33.1`; `pebble install
  --emulator emery --sdk 4.33.1` vuole `~/.local/share/pebble-sdk/4.33.1/emery/qemu_spi_flash.bin` (se manca, il tool
  ci copia quello dell'SDK attivo; nelle prove del 22/11 è stato ricreato con `bunzip2 -c` da
  `~/.local/share/pebble-sdk/SDKs/4.33.1/sdk-core/pebble/emery/qemu/qemu_spi_flash.bin.bz2`). `pebble ping
  --qemu` lascia un modale «Ping» sullo schermo; `pebble emu-button click up` su una watchface apre la timeline e chiude
  l'app; Galleria legge i passi solo al tick del minuto (dopo `emu-steps` lo screenshot mostra il valore vecchio);
  `pebble kill` cerca gli emulatori in `$TMPDIR/pb-emulator.json`.

## 8. Modifiche al repo (non committate; nessuna al codice C dell'orologio)

| File | Che cosa | Verifica |
|---|---|---|
| `tools/setup-env.sh` | tool 5.2.0 con file di vincoli; SDK con versione esplicita: prima 4.33.1 (release) poi 4.44 (attivo); `pebble kill` prima; `TMPDIR` sotto la home; `latest` rifiutato | da zero su home finte: 70–75 s, uscita 0; seconda corsa 3,6–3,8 s senza installare nulla |
| `tools/pebble-tool-constraints.txt` (nuovo) | 51 versioni delle dipendenze del tool verificate dal gate | freeze del venv identico |
| `tools/pbw_info.py` (nuovo) | legge un `.pbw`: struct, timbro SDK, firmware minimo, `manifestVersion`, permessi; `--expect-sdk`, `--expect-manifest`, `--max-fw-min` | selftest 55 controlli; provato sui 7 `.pbw` dei gate |
| `.github/workflows/build.yml` | tool 5.2.0 + vincoli; matrice SDK 4.44 × 4.33.1 × 3 app; passo «Timbro» con `pbw_info.py` | YAML valido; **mai girata** (si vedrà al primo push) |
| `apps/galleria/package.json` | `"manifestVersion": 1` (D163) | build 4.44 senza avviso, 29.408 / 29.296 B; `--sdk 4.33.1` 29.300 / 29.188 B |
| `apps/galleria/test/Makefile` | selftest di `pbw_info.py` nel target `pyselftest` | — |
| `tools/README.md` | versioni, Pillow 13.0.0, note su pypkjs 3; nuove §20 (`pbw_info.py`) e §21 (vincoli) | — |
| `src/pkjs/{sync,devserver,index}.js`, `test/test_dumb_durability.py`, `test/shim/fakewatch.js`, `test/test_sync_engine.js`, `test/shim/pebble.h`, `tools/galleria_logstats.py` | solo commenti resi veri per pypkjs 3 e per `pebble kill` (SIGTERM) | AST/token identici; `make -C test` verde; bundle PKJS 367.502 → **367.885 B** |

## 9. Decisioni D162–D167 — prese dall'orchestratore, da confermare con l'utente

- **D162 — due SDK, due ruoli.** SDK **4.44** = sviluppo, emulatore, test, CI (attivo di serie). SDK **4.33.1** = SDK
  delle **release dello store**, **finché l'utente non decide di alzare il firmware minimo** da 4.32 a 4.44.3 (decisione
  sua: una release compilata con il 4.44 smetterebbe di partire su tutti gli orologi con firmware ≤ 4.44.2, §3). Il
  codice deve quindi compilare con entrambi: niente API nuove del 4.44.
- **D163 — manifest.** `apps/galleria/package.json` riceve `"manifestVersion": 1` (opzione A, §4); la v2 con
  `"usesPermissions": ["Health"]` (opzione B) è rimandata alla prossima release, con il gate della pagina sul telefono.
- **D164 — pin.** `pebble-tool==5.2.0`, Python 3.13, più `tools/pebble-tool-constraints.txt` usato da
  `tools/setup-env.sh` e dalla CI con `uv tool install … --constraints`; SDK sempre con versione esplicita.
- **D165 — guardia sul timbro.** `tools/pbw_info.py` nella checklist di `store/PUBLISH.md` e nella CI; per una release
  con il 4.33.1: `--expect-sdk 5.106 --expect-manifest legacy --max-fw-min 4.32.0`.
- **D166 — CI.** Matrice **SDK 4.44 × 4.33.1** per ogni app (la build di release non deve rompersi di nascosto), con
  `pbw_info.py --expect-sdk` per ciascun SDK.
- **D167 — documenti storici.** Racconti di sessioni passate, ricerche datate e record delle release non si toccano; si
  aggiornano solo i documenti di stato corrente (i tre `CLAUDE.md`, i due README, setup, CI, `PIANO.md` §5/§7/§8,
  `CONTINUA-QUI.md`, `PUBLISH.md`/`LISTING.md` dove dicono come si pubblica, `tools/README.md`).

**Proposte per l'utente, NON applicate**: (a) alzare il firmware minimo e compilare le release con il 4.44; (b) opzione B
del manifest; (c) `tick_timer_service_subscribe(MINUTE_UNIT | HOUR_UNIT, …)` per ridisegnare subito dopo un salto
dell'ora di ore intere (cambio di fuso): su ogni firmware provato in emulatore (4.33.2 e 4.44.3) l'ora resta vecchia
fino al minuto successivo, al più 60 s; sull'orologio reale non provato; (d) rimuovere l'SDK 4.17 (serviva a D5, chiusa).
→ 26/12/2026 (S22): la **(c) è scartata** dall'utente: «non aggiornare subito dopo cambio di fuso se al massimo bisognerà
aspettare 1 minuto» (**D240**, `galleria-s22-round2-ora.md` §1.1).

## 10. Che cosa NON è stato fatto, e i limiti

- Nessuna release, nessun commit, nessun push. **La CI nuova non è mai girata**: matrice e passo «Timbro» si vedranno al
  primo push. **Nessuna prova sull'orologio reale** con build nuove (il PT2 dell'utente ha PebbleOS 4.47.2, che accetta
  sia le build 4.33.1 sia le build 4.44). **`pebble publish --pbw` mai eseguito** (→ 24/12/2026: eseguito per la
  1.1.0, record in `apps/galleria/store/PUBLISH.md`). Opzione B non applicata.
- Tutto ciò che viene dall'emulatore vale come **rapporti e comportamenti**, non come tempi dell'orologio (ms di QEMU).
- **Gate `final` sul repo modificato** (22/11, 10:51–11:27, `final/`): build delle tre app verdi su emery e flint
  (Galleria 29.408 / 29.296 B, nessun avviso `usesPermissions`, `.pbw` 1.089.004 B), `make -C test` verde in 63 s,
  72 scatti a ora fissa su 72 verificati e **identici al pixel** a quelli del gate `new`, 12 flussi PKJS su 12 OK;
  con `"manifestVersion": 1` la riga `WARN: localhost…` non compare più in nessun log. Non rifatti in `final` i passi
  `small`, `seed` e `btoff` (codice C e app di prova invariati rispetto a `new`).

## 11. Che cosa di S16 è superato (S16 resta com'è, D167: questa sezione fa da nota)

- **S16 §3.2 punto 11** («con ogni probabilità parte solo su 4.44.3, 4.44.4 e ≥ 4.45.0 … **non verificato**») →
  **verificato** sul sorgente a ogni tag, sui firmware pubblicati e in esecuzione sulle immagini QEMU (§3).
- **D159** («restare sull'SDK 4.33.1 per le release; provare l'SDK 4.44 in un ambiente separato») → **superata per
  l'ambiente** (richiesta dell'utente del 21/11), **confermata per le release** da D162 (da confermare con l'utente).
- «pypkjs risincronizza l'ora» (`CLAUDE.md` di radice; S16 §3.3 punto 14 e §7.1 ne davano già la causa nel tool) →
  **confermato: era il tool** — la 5.0.40 mandava l'ora del PC a ogni connessione, la 5.2.0 solo all'avvio (§5, §6).
- S16 §2.2, collaterale (a): le immagini QEMU delle release si avviano ora con il QEMU dell'SDK 4.44 (§3). S16 §7.2: ora
  l'emulatore (4.44.3) ha la fix; per il caso senza fix serve `--sdk 4.33.1` (§6).

## 12. Fonti e file di lavoro

Tutto sotto `~/galleria-gate/sdk-2026-11-21/` (fuori dal repo):
- `FATTI-FINALI.md` (numeri finali, modifiche, prove) e `DECISIONI.md` (fatti delle lenti, D162–D167): le fonti di
  questo documento, con le correzioni di un verificatore sui dati grezzi già applicate qui.
- Gate: `gate_core.sh` (insidie in testa), `gate_flows.sh`, `compare.py`; risultati in `old/` (toolchain vecchia),
  `new/` (`env.txt`, `uv_install.log`, `sdk_install.log`, `freeze-pebble-tool-5.2.0.txt`), `final/` (repo di oggi);
  confronto in `cmp_old_new/REPORT.md`. Backup della toolchain vecchia: `~/pebble-toolchain-backup-2026-11-21/`.
- `analisi/<lente>/RESULT.md` e `RESULT.json` (`tool_cli`, `pypkjs3`, `sdk_c_abi`, `fw_minimo`, `manifest_v2`,
  `inventario_repo`, `scettico_*`); `prove/verifiche_emulatore.json`, `prove/fw_minimo_qemu.json` (lavoro in
  `work/verifiche_emulatore/` e `work/fw_minimo_qemu/runs/`); `modifiche/strumenti_ci.json`, `modifiche/commenti_pkjs.json`.
