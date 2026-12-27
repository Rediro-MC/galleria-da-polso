# Galleria — S20, blocco 1: base nuova e release 1.2.0

> **S20, iniziata il 24/12/2026 sera. Specifica e contratti della sessione; i risultati vanno in §5 a fine lavoro.**
> È il blocco 1 del piano `galleria-s19-piano-blocchi.md` (§4): un solo SDK, pebble-tool 5.5.1, permessi nuovi, scheda
> dello store, verso la release **1.2.0**. **Zero C e zero modifiche alla pagina**: il binario dell'orologio resta quello
> della 1.1.0. Modelli (D172): Fable orchestra e scrive il C (qui solo la sonda del §2.13), Opus fa tutto il resto.
> Evidenze fuori dal repo: `~/galleria-gate/s20-2026-12-24/`.
> → **24/12/2026 notte (S20)**: la **1.2.0 è pubblicata** (24/12/2026, 23:36), su richiesta dell'utente e senza la prova su
> Android (**D204**, §1): si prova dopo, con l'app installata dallo store. Risultati in §5.8.
> → **25/12/2026 (S20)**: **prova con l'app dello store fatta** sul Pebble Time 2 dell'utente con un telefono Android, nessun difetto
> trovato. Che cosa è stato visto e che cosa no: §5.9.

## 1. Decisioni

Risposte dell'utente del 24/12/2026 sera alle domande 1–7 del piano («Procediamo con blocco 1»):

| # | Decisione dell'utente | Domanda |
|---|---|---|
| **D185** | La riserva 4.33.1 sparisce da setup, CI e documenti; dal disco si tolgono gli SDK 4.33.1 e 4.17 a collaudo verde, tenendo il backup della toolchain del 21/11 e una copia dell'archivio 4.33.1 | 1 |
| **D186** | Due release: la 1.2.0 con i permessi nuovi, poi il Pebble Round 2 con il numero successivo | 2 |
| **D187** | Si passa a pebble-tool 5.5.1 | 3 |
| **D188** | La prova sul telefono a fine blocco si fa **solo con Android** | 4 |
| **D189** | Motivo mostrato accanto al permesso: «To show today's steps on the watchface» | 5 |
| **D190** | Impatto sulla batteria: documentare, guardare la sezione della dashboard, ricontrollare due settimane dopo ogni release | 6 |
| **D191** | Confermate in blocco D164, D167, D170 e D173–D180; accettata la memoria libera di «Ora grande» sul Time 2 com'è oggi (35.764 B nel caso peggiore), con soglie per piattaforma | 7 |

Scelte dell'orchestratore per questo blocco (dal piano, §3 e §4):

| # | Scelta | Perché |
|---|---|---|
| **D192** | Blocco a zero C e zero pagina; la release pubblica **un file congelato** con il suo SHA-256, senza ricompilare | la prova sul telefono vale per un file |
| **D193** | Ogni prova su telefoni e orologi veri usa «Galleria Test»: nome `Galleria Test`, UUID `78b2285a-2a77-4b5d-aad6-19d6a99e7626`, generata in una copia fuori dal repo. L'UUID vero resta immutabile | un `.pbw` con l'UUID vero stacca l'app dallo store |
| **D194** | Il numero **1.2.0** va a questa release; il «Ritorno indietro» per i firmware vecchi userà un numero mai usato | D186 |

Scelte dell'orchestratore dopo il primo giro di lavoro (24/12/2026 sera, esiti in `~/galleria-gate/s20-2026-12-24/WORKFLOW_A_RESULT.json`):

| # | Scelta | Perché |
|---|---|---|
| **D195** | **pebble-tool 5.5.1 resta**, anche se la prova sulla 4.48.3 (§2.1, punto 4) è gialla: con il tool di serie la sync delle foto nell'emulatore 4.48.3 non si completa (0 giri su 15). Il punto 5 del §2.1 («si torna al 5.2.0») non si applica | build, 78 scatti e 12 flussi sono identici a prima; il difetto è una corsa in pypkjs 3.1.0 (`javascript/pebble.py`: `pending_acks[tid]` viene registrato dopo che `send_message()` ritorna, e la conferma dell'orologio arrivata prima si perde), riguarda solo il «telefono finto» dell'emulatore e si aggira con un ritardo di 40 ms sulla console (`ritardo.py`, 6 sync su 6) o con `ponte.py`; il 5.2.0 con la 4.48 non parla affatto, quindi tornare indietro peggiorerebbe |
| **D196** | `realm_guard.js` dell'app Pebble **non entra nel repo**: `tools/galleria_csp_check.py` lo scarica al tag indicato e ne controlla lo SHA-256 | è codice GPL-3.0 e il repo è MIT; la CSP, che è un dato, resta nel file come costante |
| **D197** | La descrizione dello store dice «Photo upload tested on Android.» solo se la prova su Android è riuscita (variante A). Una prova **fallita** per uno dei criteri di D198 ferma la release, con qualunque variante. La variante B, senza quella frase, serve solo se l'utente decide esplicitamente di uscire **senza** la prova | la frase deve essere vera il giorno della release; la prova resta il gate (§3) |
| **D198** | Criteri di blocco della prova su Android: oltre a quelli del piano, bloccano la release un permesso diverso dalla salute nella scheda dell'app, i passi che non tornano dopo aver ridato il permesso, le impostazioni perse nell'aggiornamento e una Galleria vera diversa da prima a fine prova | proposti dal redattore del runbook, accolti |
| **D199** | Gli script di `tools/gate/` escono con 1 e chiudono con una riga `ESITO: …` quando un passo fallisce, e rifiutano un `GATE_PLATS` vuoto o sbagliato | rilievi dello scettico sul porting: una corsa rotta sembrava verde |

Scelte dell'orchestratore dopo le revisioni indipendenti (24/12/2026 sera, esiti in `~/galleria-gate/s20-2026-12-24/WORKFLOW_B2_RESULT.json`: 79 rilievi di cinque lenti e del verificatore della scheda dei fatti, nessuno contestato):

| # | Scelta | Perché |
|---|---|---|
| **D200** | **Soglie di memoria libera per piattaforma** (D191), dopo il primo render, build senza define, in emulatore: Time 2 «Ora in alto» e «Ora in basso» **≥ 40.000 B** (oggi 41.300), «Ora grande» con il font peggiore **≥ 35.000 B** (oggi 35.764 con Francois One); Pebble 2 Duo **≥ 23.500 B** (oggi 24.020) e «Ora grande» **≥ 22.500 B** (oggi 23.080). Sostituiscono la soglia di guardia di D28 («sotto 38 KB in B si ridiscute»). Con la Quick View aperta in «Ora grande» sul Time 2 il valore è solo stimato (≈ 28 KB): si misura nel blocco 2 prima di fissare una soglia | valori di oggi meno un margine di 500–1.300 B: servono a vedere una regressione, non a promettere memoria |
| **D201** | `tools/pbw_info.py` prende l'opzione **`--expect-uuid`** (confronta `appinfo.json` e l'header di ogni binario) e mostra l'UUID nella stampa; la riga della release e la CI di Galleria la usano con l'UUID vero. Controlla anche che i file di ogni piattaforma esistano e siano lunghi quanto dice `manifest.json`, e che la versione nell'header coincida con quella attesa | una build «Galleria Test» (D193) passava tutte le attese della release; l'UUID vero è immutabile |
| **D202** | La prova su un firmware più nuovo di quello dell'SDK entra nel repo: `tools/gate/fw_release.sh` (avvia il QEMU dell'SDK con le immagini di una release di PebbleOS) e `tools/gate/ritardo.py` (il ritardo di 40 ms che serve alla sync delle foto, D195) | «solo firmware nuovo»: senza quegli aiuti nessuno può rifare la prova sulla 4.48.3, che è il firmware di chi usa l'app oggi |
| **D203** | Prima del publish, oltre alla prova su Android: tutto committato e pushato **su richiesta dell'utente**, CI verde, e i sorgenti di quel commit uguali a quelli da cui è nato il file congelato; il blocco del publish in `store/PUBLISH.md` è autosufficiente (ridefinisce il percorso del file, ripete i controlli, si ferma al primo che fallisce) | con la variabile del percorso vuota `pebble publish` 5.5.1 ricompila e pubblica una build nuova invece di fermarsi (riprodotto a secco sul codice del tool) |

Decisione dell'utente della notte del 24/12/2026, dopo il commit e il push del blocco 1:

| # | Decisione dell'utente | Conseguenza |
|---|---|---|
| **D204** | «publish direttamente su pebble store, facciamo la prova direttamente con app installata da store» | la 1.2.0 esce **senza** la prova su Android con «Galleria Test»: è la deroga prevista da D197, quindi la descrizione è nella **variante B**, senza «Photo upload tested on Android.»; la prova si fa dopo, con l'app dello store |

Conseguenza di D188: l'iPhone non viene provato. La descrizione dello store non dirà che la 1.2.0 è provata su iPhone, e
la lunghezza dell'URL della pagina su iPhone resta un'incognita aperta (piano §2.5).

## 2. Contratti: chi tocca che cosa

Regole per tutti: copie dell'app solo con il comando `rsync` del `CLAUDE.md` di radice, mai `pebble clean` in una copia;
niente commit, push, publish; l'emulatore e il comando `pebble` sono di **una catena alla volta** (qui la catena T, poi
il banco); ogni catena scrive solo i suoi file.

### 2.1 Catena T — pebble-tool 5.5.1 (ambiente ed emulatore in esclusiva)

1. **Prima** (tool 5.2.0): build delle tre app su copie; per ogni piattaforma footprint e SHA-256 delle sezioni `.text` e
   `.data` (estratte con `objcopy`). Riferimenti già pronti del 24/12: `~/galleria-gate/sdk-2026-11-21/s18c` (72 scatti) e
   `s18f` (12 flussi).
2. **Cambio**: `pebble kill`; `uv tool install "pebble-tool==5.5.1" --python 3.13 --force` **senza vincoli**; freeze
   salvato. Ritorno: `uv tool install "pebble-tool==5.2.0" --python 3.13 --constraints <file dei vincoli di git> --force`.
3. **Dopo**, con gli script originali del gate (`~/galleria-gate/sdk-2026-11-21/gate_core.sh` e `gate_flows.sh`, etichetta
   `s20t`): footprint 29.952 / 29.840 B; `.text` e `.data` con lo stesso SHA-256 di «prima»; **72 scatti su 72 identici**
   a `s18c`; **12 flussi su 12** come `s18f`, con un `emu-app-config` completo; comandi `emu-*` con effetto visibile.
4. **PebbleOS 4.48.3** (immagini `sdkshell_qemu_*` di emery e flint, già in
   `~/galleria-gate/s19-2026-12-24/verifica/fw-4483/img/`; scaricare flint se manca): con
   `--qemu localhost:P --pypkjs --platform X --qemu-console localhost:P+1` install, log, scatto e **sync di 2 foto** dal
   dev server. È la prima esecuzione di pypkjs 3.1.0: se la sync si ferma, riprovare con `pypkjs==3.0.4` (che la 5.5.1
   accetta) e dirlo.
5. **Uscita**: se i punti 3–4 non sono verdi, si torna al 5.2.0 (punto 2), si scrive che cosa non va e il blocco prosegue
   con il tool vecchio; le prove sulla 4.48 passano allora dal ponte `…/fw-4483/ponte.py`.
6. **Se verde**, file del repo (solo questa catena): `tools/pebble-tool-constraints.txt` rigenerato dal freeze (commenti di
   testa aggiornati), `tools/setup-env.sh` (`PT_VERSION` 5.5.1 **e un solo SDK**, §2.2), `.github/workflows/build.yml`
   (§2.2), `apps/galleria/package.json` (§2.4). Poi `setup-env.sh` provato da zero su una home finta, due corse.

### 2.2 Un solo SDK (stessa catena T, dopo il gate)

- `tools/setup-env.sh`: via `PEBBLE_SDK_RELEASE` e tutto ciò che installa la riserva; resta la versione esplicita (mai
  `latest`) e l'SDK 4.44 attivo. Commenti di testa riscritti.
- `.github/workflows/build.yml`: `PEBBLE_TOOL_VERSION` 5.5.1; matrice con il solo `4.44` (da 7 a 4 job); nel passo «Timbro»
  via il ramo 4.33.1, resta il ramo `*) exit 1`; per Galleria le attese `--expect-manifest 2 --expect-permissions Health
  --expect-platforms emery,flint`; **regola nuova per ogni app**: se l'ELF di una piattaforma contiene un simbolo
  `health_service_*` (letto con `nm`), il `.pbw` deve avere manifest 2 e dichiarare `Health`.
- Il 4.17 non compare in questi file: è solo sul disco (§2.12) e nei documenti (§2.11).

### 2.3 Catena P — `tools/pbw_info.py` e `tools/README.md` §20

- Tabella dei timbri: `0x74` → firmware minimo 4.48.0 (0x70–0x73 restano ignoti: mai usciti in una release).
- `--expect-permissions LISTA`: nomi separati da virgola (`Health`), oppure `none`. Confronta l'insieme dei **nomi** in
  `usesPermissions` di `appinfo.json` (voci a stringa o a oggetto con `name`); fallisce per ogni differenza, quindi anche
  se compaiono `LocalNetwork` o `Internet`. La stampa normale mostra nome, motivo e `required` di ogni voce.
- `--expect-platforms LISTA` (`emery,flint`): confronta sia `targetPlatforms` di `appinfo.json` sia i binari davvero
  presenti nel `.pbw`; fallisce per ogni differenza.
- Selftest estesi (casi positivi e negativi per le due opzioni e per il timbro nuovo); i casi 5.106 e «legacy» restano
  come prove negative e storiche. Uscita 2 per argomenti malformati, come oggi.

### 2.4 Manifest (catena T, punto 6)

In `apps/galleria/package.json`, e nient'altro: `"version": "1.2.0"`; `"manifestVersion": 2`; dopo `capabilities`,
`"usesPermissions": [{"name": "Health", "reason": "To show today's steps on the watchface"}]`. `capabilities` invariate,
nessun `required`. **Mai `LocalNetwork`, mai `pebble convert-manifest`.** `hello-emery` e `heapprobe` non si toccano.

### 2.5 Catena G — il gate ripetibile entra nel repo

Da `~/galleria-gate/sdk-2026-11-21/` a `tools/gate/`: `gate_core.sh`, `gate_flows.sh`, `compare.py`, `flows_parse.py`,
`gen_flow_photos.py`, `sigdfl.py` e le foto sintetiche che servono (generate, non copiate, se possibile). Cambi ammessi:
percorso del repo ricavato dalla posizione dello script; cartella delle uscite da `GATE_ROOT` (di serie
`~/galleria-gate/gate`); elenco delle piattaforme da `GATE_PLATS` (di serie `emery flint`) al posto dei `for plat in emery
flint` scritti a mano; via i rami per il tool 5.0.40. **A parità di piattaforme le uscite devono restare confrontabili
con `s18c` e `s18f`.** In questa catena niente emulatore: solo `bash -n`, lettura e prove a secco; il collaudo vero è il
banco (§2.7). Documentazione in `tools/README.md` (paragrafo nuovo).

### 2.6 Catena C — prova ripetibile della pagina con la CSP dell'app

Dalla prova del 24/12 (`~/galleria-gate/s19-2026-12-24/permessi/csp/`): uno script nel repo che apre la pagina vera in
Firefox headless con la stessa CSP e lo stesso `realm_guard.js` che l'app Pebble inietta alle app con manifest 2, carica
una foto e salva, e confronta con la stessa corsa senza CSP (stessi byte del ritorno). Va accanto al test del browser che
c'è già (`make -C test browsertest`), fuori dalla suite di serie se chiede Firefox. Fonte della CSP citata nel file.

### 2.7 Banco (dopo T, P, G, C; emulatore in esclusiva)

Con gli script di `tools/gate/`: build pulita; `.text` e `.data` identiche alla 1.1.0; `make -C test`; **72 scatti su 72**
e **12 flussi su 12** su firmware 4.44.3, con la riga `WARN … localhost` attesa e innocua; su 4.48.3 avvio, passi, sync di
2 foto e un controllo negativo (timbro alterato a 5.117: deve comparire il riquadro del firmware); la prova §2.6;
`pbw_info.py` con tutte le attese della release.

### 2.8 File congelato e «Galleria Test»

- **Candidato**: build pulita dal repo, controllo con `pbw_info.py`, copia in
  `~/galleria-gate/s20-2026-12-24/release/galleria_1.2.0_candidato.pbw` con il suo SHA-256. La release pubblica quel file.
- **Due build di prova** con nome e UUID di D193, in copie fuori dal repo: `galleria_test_controllo_1.1.0.pbw` dal tag
  `v1.1.0` (permessi vecchi) e `galleria_test_1.2.0.pbw` dai sorgenti candidati. Controllo: ciascuna ha `.text` e `.data`
  uguali alla build vera corrispondente e lo stesso JavaScript, salvo ciò che contiene nome e UUID.

### 2.9 Catena R — runbook della prova su Android

`docs/design/galleria-s20-prova-android.md`: 45–60 minuti, Pebble Time 2 aggiornato a PebbleOS 4.48.3, **solo Android**
(D188). Passi del piano §4, 1.6: (a) versioni; Galleria «sideloaded» sì o no, e che cosa non accettare; `schema=2` dal
log; (b) controllo con la build 1.1.0 di prova: la pagina si apre vuota e con 5 o più foto; (c) build 1.2.0 di prova
installata sopra: foto rimaste, pagina, Salva, passi, scheda dei permessi, negare e ridare `Health`; poi rimozione e
installazione da zero: finestra di installazione, che cosa è stato cancellato (D158); (d) sonda dei tempi del §2.13, se
pronta; (e) dashboard: sezione «Battery Impact» e i tre screenshot flint in attesa dal 20/09. Per ogni passo: che cosa fa
l'utente, che cosa lancia Claude al banco (`pebble … --phone <IP>`), esito atteso, casella dell'esito.

### 2.10 Catena S — testi dello store

`store/release_notes_1.2.0.txt` (inglese, ASCII, corto); `store/description.txt` con una riga sui permessi (nessun accesso
a internet, legge solo i passi) e senza dire che la 1.2.0 è provata su iPhone; `store/LISTING.md` (testi della 1.2.0 e
come funziona l'impatto sulla batteria); `store/PUBLISH.md`: procedura della 1.2.0 con il file congelato e le attese
nuove, «Ritorno indietro» riscritto («Mark Draft» dalla dashboard, poi il tag `v1.1.0` con un numero mai usato), frase su
«mettere in bozza» corretta, nota su `pebble app-update` (provare prima in sola lettura; la ricetta con la `PATCH` resta
di riserva), controllo di `battery_impact` due settimane dopo la release. Niente va online senza richiesta.

### 2.11 Catena D — regole e documenti (alla fine, con la scheda dei fatti verificata)

`CLAUDE.md` di radice, dell'app e di `src/pkjs`; `README.md` × 2; `PIANO-SVILUPPO-PEBBLE.md`; `tools/README.md`;
`docs/design/README.md`; `docs/CONTINUA-QUI.md`; `apps/galleria/PIANO.md`; questo file (§5). In più, dall'inventario del 24/12
(`~/galleria-gate/s20-2026-12-24/INVENTARIO-DOC.md`): `THIRD-PARTY-NOTICES.md`, `apps/hello-emery/README.md`,
`apps/galleria/store/README.md`, `docs/ricerca/README.md`, `docs/design/galleria.md`, la docstring di
`tools/galleria_logstats.py`, i commenti di `apps/galleria/test/shim/pebble.h` e del `Makefile` dei test (bersaglio
`csptest`), le istruzioni ancora vive dei due runbook vecchi. La storia non si riscrive
(D167). Nei file vivi non resta nessun rimando alla riserva, salvo tre commenti nel C (blocco 3).

### 2.12 SDK vecchi via dal disco (D185; solo a banco verde)

Prima: copia degli archivi ufficiali dell'SDK 4.33.1 in `~/galleria-gate/s20-2026-12-24/sdk-archivio/` con SHA-256 e due
righe su come reinstallarlo. Poi `pebble kill`, `pebble sdk uninstall 4.33.1` e `4.17`, cartelle dei dati dei due SDK;
l'SDK attivo deve restare il 4.44. Il backup `~/pebble-toolchain-backup-2026-11-21/` **non si tocca**.
`pebble sdk uninstall` toglie l'SDK e i dati delle piattaforme ma lascia vuota la cartella `~/.local/share/pebble-sdk/<versione>/`:
si toglie con `rmdir`. Prima della rimozione, l'archivio si prova con un'installazione in una home finta.

### 2.13 Corsia del Round 2 (fuori dal repo, non blocca la 1.2.0)

Sonda di disegno `~/galleria-gate/s20-2026-12-24/sonda/drawprobe/`: foto a 6 bit espansa in una striscia a 8 bit e
disegnata con le funzioni normali, a confronto con la scrittura nel framebuffer; millisecondi su 100 ripetizioni, heap.
Il C lo scrive Fable; Opus la compila e ne controlla la correttezza nell'emulatore `gabbro`; i tempi veri si leggono sul
Pebble Time 2 nella prova §2.9 (d).

### 2.14 Catena F — firmware delle release in `tools/gate/` (D202; dopo il banco, emulatore in esclusiva)

Dagli script della prova T3 (`~/galleria-gate/s20-2026-12-24/toolchain/fw4483/lib.sh`, `ritardo.py`): `tools/gate/fw_release.sh`
avvia il QEMU dell'SDK attivo con le immagini `sdkshell_qemu_*` di una release di PebbleOS già scaricate (porte di controllo
e console, flash nuova a ogni avvio, attesa del firmware partito, chiusura per PID) e stampa la riga di comando `pebble …
--qemu … --qemu-console …` da usare; `tools/gate/ritardo.py` è il proxy della console. Le immagini non entrano nel repo: il
README dice come scaricarle e ne riporta gli SHA-256. Collaudo: PebbleOS 4.48.3 su emery e flint con il file congelato
(avvio, passi, sync di 2 foto con il ritardo; senza ritardo la sync si ferma, come previsto).

## 3. Gate

- **Gate del blocco** (senza l'utente): §2.1 verde (o ritorno al 5.2.0 documentato), §2.7 verde, file congelato con SHA-256,
  documenti allineati, `make -C test` verde.
- **Gate della release**: prova su Android superata con «Galleria Test»; commit, push e CI verde (D203); poi, solo su
  richiesta dell'utente, `pebble publish --pbw` del file congelato con le attese `--expect-sdk 5.110 --expect-manifest 2
  --expect-permissions Health --expect-platforms emery,flint --max-fw-min 4.44.3 --expect-version 1.2.0 --expect-uuid
  6f2dd646-a76a-44ff-8719-b012d04c79a4`.
  → 24/12/2026 notte (S20): **chiuso con una deroga dell'utente (D204)**. La prova su Android è stata saltata e si fa con l'app dello
  store; commit, push e CI verde c'erano. Pubblicazione in §5.8.
  → 25/12/2026 (S20): prova con l'app dello store fatta, con i limiti scritti in §5.9.

## 4. Che cosa resta fuori

Codice C, pagina e PKJS; la pulizia dell'avviso «si avvia lentamente» (blocco 4); i commenti del C che citano il 4.33.1
(blocco 3); tutto il Round 2 salvo la sonda.

## 5. Risultati

### 5.1 I file (24/12/2026, 20:19; cartella `~/galleria-gate/s20-2026-12-24/release/`, tutti in sola lettura)

| File | Byte | SHA-256 | Che cos'è |
|---|---|---|---|
| `galleria_1.2.0_candidato.pbw` | 1.123.907 | `9789f7aecc5d807cd53ae23f1cbd87c980ec77da8659acd819bf606288700991` | **file congelato** della release 1.2.0 (UUID vero): è quello pubblicato il 24/12/2026 (§5.8); **non va mai installato a mano** su un telefono o un orologio |
| `galleria_test_controllo_1.1.0.pbw` | 1.123.778 | `2cd8deae07318eeb1304e2461bb85fb5a79d1f879f1105abc8c617caa2431f00` | «Galleria Test» dai sorgenti del tag `v1.1.0` (manifest 1, nessun permesso dichiarato): la prova di controllo su Android |
| `galleria_test_1.2.0.pbw` | 1.123.923 | `121c4b2148d7db38d54e1bdc6b85362d524bb17ed2f1f40c47766de9110d4f02` | «Galleria Test» dai sorgenti candidati (manifest 2, `Health`): la prova vera su Android |

Le due «Galleria Test» hanno nome `Galleria Test` e UUID `78b2285a-2a77-4b5d-aad6-19d6a99e7626`; rispetto alla build vera
corrispondente cambiano solo nome, UUID, CRC, orari e build-id (`.text`, `.data`, risorse e JavaScript identici al byte).
Dettaglio dei confronti: `release/CANDIDATO.md`.

In un'altra cartella, e solo per il passo D del runbook: la **sonda dei tempi** del Round 2 (non è Galleria, non entra nel repo e
non si pubblica), `~/galleria-gate/s20-2026-12-24/sonda/drawprobe/build/drawprobe.pbw`, versione 3 del 24/12/2026 alle 22:14,
SHA-256 `5439ac63c0a7fb17fc9655517a1522dc1875183c621cd1605643ff7ecbba0d03`, UUID `26d8e850-75f6-418b-937c-ca545750e9f3`.

### 5.2 Banco in emulatore (24/12/2026): verde

Evidenze fuori dal repo, in `~/galleria-gate/s20-2026-12-24/` (`banco/X2.md`, `X3.md`, `X5.md`, `release/CANDIDATO.md`).

| Prova | Esito |
|---|---|
| 72 scatti, `tools/gate/gate_core.sh s20b all` | `ESITO: 0 problemi` in 43 min 30 s; 72 su 72 identici al pixel a `s18c` (1.1.0, tool 5.2.0) e a `s20t` (1.1.0, tool 5.5.1) |
| 12 flussi, `tools/gate/gate_flows.sh s20f` | `ESITO: 0 passi falliti`; rispetto a `s20t` cambiano solo `mver` 1→2, `perm` -→Health, `warn_pkjs` 0→1 e i tempi di F8 |
| `make -C test` | verde in 73 s |
| Numeri della build | footprint 29.952 B emery / 29.840 B flint, risorse 176.668 / 50.596 B: identici alla 1.1.0 |
| Heap dopo il primo render | 41.300 B emery / 24.020 B flint; «Ora grande» 37.372 / 23.600 B con Anton, 35.764 / 23.080 B con Francois One: identici alla 1.1.0 e dentro le soglie di D200 |
| File congelato contro la 1.1.0 pubblicata | 27 byte diversi per piattaforma in `pebble-app.bin`, tutti spiegati (versione, CRC, orario delle risorse, build-id); risorse e JavaScript identici al byte; i flag dell'header non cambiano: il manifest 2 non lascia tracce nel binario |
| File congelato su fw 4.44.3 e su PebbleOS 4.48.3, emery e flint | avvio, passi, Quick View, stesso heap; sulla 4.48.3 sync di 2 foto riuscita con il ritardo di 40 ms (D195) |
| Controllo negativo (copia con timbro 5.117) | rifiutata con il riquadro del firmware troppo vecchio |
| Permesso `Health` negato e ridato (emery, con una copia modificata di pypkjs) | passi «-», poi tornano |
| Prova generale dell'aggiornamento («Galleria Test» 1.1.0 → 1.2.0, in emulatore) | foto e impostazioni restano, nessuna foto ritrasmessa |
| Config page con la CSP dell'app Pebble (`tools/galleria_csp_check.py`, Firefox) | uscita 0; controprova `--without data:` uscita 1 |

Nessuna di queste prove dice come si comporta l'app Android vera: quello lo dice solo la prova sul telefono (§2.9).
→ 25/12/2026 (S20): che cosa si è visto con l'app dello store su un telefono Android vero: §5.9.

### 5.3 Strumenti

- **pebble-tool 5.5.1** (D187): build identiche a quelle del 5.2.0, 78 scatti su 78 e 12 flussi su 12 uguali a prima. Unico
  giallo: con le immagini QEMU di PebbleOS 4.48.3 la sync delle foto non si completa con il tool di serie (0 giri su 15),
  per una corsa in pypkjs 3.1.0 (D195); si aggira con `tools/gate/ritardo.py`.
- **`tools/pbw_info.py`** (D201): `--expect-uuid`, coerenza con `manifest.json`, versione nell'header; 281 selftest. Il file
  congelato passa la riga del §3; `galleria_test_1.2.0.pbw` viene respinta (UUID di prova).
- **CI** (`.github/workflows/build.yml`): tool 5.5.1, solo SDK 4.44, passi «Timbro» e «Permesso Health». Provata in locale con
  build vere: 16 casi su 16, 9 dei quali negativi. Su GitHub è partita con questa matrice per la
  prima volta con il push della notte del 24/12/2026: **verde**, 4 job su 4 (run 51678281136, commit `7b88741`).
- **`tools/gate/`** (D199): `gate_core.sh`, `gate_flows.sh`, `compare.py`, più `fw_release.sh` e `ritardo.py` (D202) per le
  release di PebbleOS più nuove dell'SDK. Rivisti da uno scettico, corretti e riconvalidati in emulatore (corsa breve `s20h`,
  0 problemi; interruzione con SIGTERM e SIGINT pulita). Riferimenti per la 1.2.0: `s20b` (scatti) e `s20f` (flussi).
- **`tools/galleria_csp_check.py`** (D196) e bersaglio `make -C test csptest`, fuori da `all`.
- **`tools/setup-env.sh`**: tool 5.5.1 e solo SDK 4.44; ora è eseguibile. Provato da una home vuota (due corse). La prova
  di **aggiornamento** da una macchina che ha già il tool 5.2.0, preparata in una home isolata, **non è stata eseguita**: il
  comando di installazione è stato rifiutato alla richiesta di permesso.
- **Ultimi ritocchi agli script del gate**: in `gate_flows.sh` un `App fault` nel log dà `KO` al flusso; `fw_release.sh stop`
  toglie un'istanza dall'elenco solo se tutto si è chiuso. Riprovati a secco e dal vero (flussi F1 e F5; flint con la 4.48.3).

### 5.4 Un solo SDK (D185)

Gli SDK 4.33.1 e 4.17 sono stati tolti dal disco il 24/12/2026 alle 20:38, a banco verde; resta il solo 4.44, attivo. Prima
l'archivio del 4.33.1 (`~/galleria-gate/s20-2026-12-24/sdk-archivio/`) è stato provato in una home isolata: reinstallazione
in 21 s e tag `v1.1.0` compilato con `pebble build --sdk 4.33.1` (29.844 / 29.732 B). Il backup della toolchain del
21/11/2026 non è stato toccato.

### 5.5 Corsia del Round 2: sonda `drawprobe` e orologio di `time_ms`

- Formato a 6 bit impacchettati: 40.680 B sul rotondo (54.240 pixel memorizzati, 53.560 visibili), 34.200 B sul Time 2. I tre
  modi di disegno danno pixel giusti (controlli a zero) in emulatore, su gabbro e su emery.
- Tempi in emulatore, mediana in ms per disegno intero / fascia. fw 4.44.3: gabbro base 0,50 / 0,29, strip 0,99 / 0,58, fb
  0,32 / 0,19; emery base 0,38 / 0,18, strip 0,80 / 0,39, fb 0,22 / 0,11. PebbleOS 4.48.3, emery: base 0,08 / 0,05, strip
  0,50 / 0,25, fb 0,24 / 0,12. Cambiano con il firmware e non dicono nulla sull'hardware: i tempi veri si leggono sul
  Time 2 (passo D del runbook).
- **Scoperta**: nell'emulatore dell'SDK (fw 4.44.3) i secondi e i millisecondi di `time_ms` scattano sfasati (scarto
  costante per avvio: visti 361, 521, 742–747 ms); con PebbleOS 4.48.3 in QEMU sono coerenti. Galleria calcola le sue durate
  con secondi e millisecondi insieme: su un firmware con lo sfasamento una durata può uscire 1000 ms più lunga, oppure 0
  (dedotto, non provato), `OPEN_MS` compreso. Nessun codice cambiato: voce aperta per il blocco che tocca il C.
- La sonda è alla versione 3: conta il tempo con i soli millisecondi, controlla i pixel senza passare dal codice che disegna,
  dice sullo schermo «misuro», «fine», «INCOMPLETA» o «ERRORE». Riverificata in emulatore con il `.pbw` che andrà
  sull'orologio: 30 giri regolari su 30, emery e gabbro, PebbleOS 4.44.3 e 4.48.3 (gabbro con la 4.48.3: base 0,14 / 0,065,
  strip 0,64 / 0,36, fb 0,32 / 0,19). Restano limiti minori di segnalazione: la scritta «fine» non dice se un controllo ha
  trovato pixel sbagliati, e un errore del timer durante il disegno si legge solo nel log; per questo **il giro si giudica
  dal log** (runbook, passo D). Mai provata su un orologio vero.
- → 25/12/2026 (S20): nelle poche durate lette sull'orologio vero con la 4.48.3 (13 ms, 1476 e 1639 ms, `open=1-3 ms`) non si vedono salti di 1000 ms; la sonda sull'orologio non è stata fatta.
- **Bozza della specifica del blocco 2** (l'altra metà del passo 1.9 del piano): scritta il 24/12/2026, fuori dal repo, non decide
  nulla: `~/galleria-gate/s20-2026-12-24/round2/BOZZA-SPECIFICA-S21.md`.

### 5.6 Stato dei gate del §3

- **Gate del blocco**: §2.1 verde con il giallo di D195; §2.7 verde; file congelato con SHA-256 (§5.1); documenti allineati
  in due passate con rilettori; `make -C test` verde. **Chiuso al banco il 24/12/2026**: a fine sessione i test host sono
  stati rifatti (verdi), una build di controllo in una copia ha dato 29.952 / 29.840 B con `.text` e `.data` uguali al
  riferimento, e quattro critici in sola lettura (completezza, coerenza, strumenti, lettura a freddo) non hanno trovato
  rilievi gravi: le loro correzioni, tutte piccole, sono applicate.
- **CI su GitHub**: il piano §4 la metteva nel gate del blocco; qui sta nel gate della release (D203), perché serve un push che
  solo l'utente autorizza. «Blocco fatto» vuol dire quindi **al banco**. Il push, chiesto dall'utente, è della notte del 24/12/2026 e la CI
  partita con quello è **verde** (run 51678281136, 4 job su 4).
- **Gate della release**: **chiuso con una deroga**. La **1.2.0 è pubblicata** (24/12/2026, 23:36; §5.8). **Commit e push fatti** la
  notte del 24/12/2026, su richiesta dell'utente, in un solo commit su `main` con il piano S19 (`7b88741`); CI verde su quel
  commit. La prova su Android non è stata fatta prima della release: l'utente l'ha spostata a dopo, con l'app dello store (D204).
- **Prova con l'app dello store**: **fatta** nella notte fra il 24 e il 25/12/2026, superata per ciò che è stato visto (§5.9).
- **Record della release e documenti**: committati e pushati il 25/12/2026, su richiesta dell'utente («committa e pusha su
  github»): `16dfa97`, CI **verde** (run 51685578438, 4 job su 4). Lo stesso giorno, su richiesta dell'utente («metti tag»), il tag
  annotato `v1.2.0` messo su `7b88741` e inviato a GitHub.

### 5.7 Che cosa resta aperto

La prova con l'app dello store (D204) è fatta; restano le cose **non viste** elencate in §5.9, da provare quando capita: prima di tutto
l'aggiornamento sopra un'installazione esistente, alla prossima release, e il permesso negato e ridato. La descrizione dello store
resta la variante B: la frase «Photo upload tested on Android.» si aggiunge solo su richiesta dell'utente (§5.9).
Prima del blocco 2 servono le risposte alle domande 8–11 del piano. → 26/12/2026 (S22): chiuse tutte, la 8 e la 10
dall'orchestratore (D224, D225), la 9 e la 11 dall'utente (D238–D240).
Restano anche: iPhone (D188); la corsa di pypkjs
3.1.0 mai segnalata a monte; lo sfasamento di `time_ms` e `OPEN_MS`; il «Ritorno indietro» mai eseguito per intero; le
soglie di D200, scelte dall'orchestratore, che l'utente può cambiare. Inoltre: la sonda mai provata sul Time 2 vero;
l'aggiornamento con `setup-env.sh` dal tool 5.2.0, non eseguito (§5.3); il passo `variants` del gate, non rifatto dopo le ultime
correzioni agli script (i riferimenti restano `s20b` e `s20f`); per la batteria (D190) la sezione della dashboard, mai aperta
(passo E1 del runbook), e `battery_impact`, da rileggere **lunedì 11/01/2027** e poi una volta al mese; nessun set di scatti di S20 in
`docs/design/galleria/`, chiesto dal piano §3, regola 1: i 72 scatti sono identici al pixel a quelli della 1.1.0 e restano fuori dal repo.

### 5.8 Pubblicazione (24/12/2026, 23:36)

Il record unico della release è in `apps/galleria/store/PUBLISH.md`; qui la forma breve.

- **Richiesta**: dell'utente, D204 (§1). Prova su Android saltata, descrizione nella variante B.
- **Prima**: i controlli di `PUBLISH.md`, uno per uno, tutti con l'esito atteso. Commit `7b88741` (`HEAD` = `origin/main`, albero
  pulito), CI verde (run 51678281136).
- **Publish**: blocco autosufficiente di `PUBLISH.md` lanciato com'era scritto, 7 controlli passati, poi `pebble publish --pbw`
  del file congelato con pebble-tool 5.5.1 (la sua prima esecuzione di `publish`): uscita 0, «Release created successfully»;
  nessuna build, nessun emulatore, nessuno screenshot caricato. API: `published_date` 2026-12-24T22:36:37.422 UTC.
- **File**: quello che lo store serve, scaricato alle 23:40, è identico al byte al file congelato (SHA-256
  `9789f7aecc5d807cd53ae23f1cbd87c980ec77da8659acd819bf606288700991`, §5.1).
- **Descrizione**: 941 caratteri, caricata alle 23:40 con `pebble app-update --name Galleria --description "$DESC"`, alla sua
  prima esecuzione (uscita 0). Il `PATCH` di `PUBLISH.md` §0.1 non è servito.
- **Dopo**: confronto esatto prima/dopo sull'API, **24 voci su 24 OK**: fra queste `manifest_version` 2, il solo permesso `Health`
  con il motivo di D189, timbro 5.110 su emery e flint, note e descrizione uguali ai file, immagini invariate. La pagina web
  mostra «Permissions Health», «Version 1.2.0» e «Battery Impact: Not enough data yet».
- **Imparato**: l'API pubblica sta dietro una cache (`s-maxage=300`) e per alcuni minuti dopo il publish l'indirizzo senza
  parametri ha dato ancora la 1.1.0. Non si rilancia: si guarda con `pebble app-update` senza opzioni, che legge soltanto, o con
  l'API pubblica più `?nc=<numero>`.
- **Batteria** (D190): `battery_impact` è ancora vuoto; si rilegge lunedì 11/01/2027, poi una volta al mese.
- **Prima della prova con l'app dello store**: se la Galleria sul telefono risulta «installata manualmente», lo store non la
  aggiorna da solo e per passare alla sua versione l'app Pebble chiede «Sostituisci», che cancella foto e impostazioni (letto nel
  sorgente dell'app, mai provato): servono prima le foto originali a portata di mano. Chi ha già la Galleria dello store riceve
  la 1.2.0 come aggiornamento; in emulatore foto e impostazioni restano (§5.2), su un telefono vero non è mai stato visto.
  → 25/12/2026 (S20): la prova è fatta (§5.9), ma l'aggiornamento sul telefono vero resta non visto.
- **Se la prova va male**: «Ritorno indietro (dalla 1.2.0)» in `PUBLISH.md`, mai provato. È un'azione pubblica: la decide l'utente.

### 5.9 Prova con l'app dello store (25/12/2026)

**Esito: superata per ciò che è stato visto**, nessun difetto trovato. Non è una prova completa: in fondo c'è l'elenco di ciò che non è
stato visto.

- **Quando e come**: notte fra il 24 e il 25/12/2026, dalle 23:59 alle 00:12, subito dopo la pubblicazione. L'utente ha detto «facciamo
  test su mio pebble». Si è usata la **Galleria dello store** (D204): dal computer non è stato installato niente. Claude ha solo letto
  il log e fatto scatti, un collegamento per volta; l'utente guardava telefono e orologio e riferiva.
- **Apparecchi**: Pebble Time 2 dell'utente (scheda obelix) con **PebbleOS 4.48.3**, lingua it_IT; telefono **Android** con l'app
  Pebble (versione dell'app non letta).
- **Partenza**: Galleria **1.1.0** dello store (versione letta dall'utente nella scheda dell'app), album vuoto.
- **In mezzo**: dopo la prova della 1.1.0 l'utente ha **disinstallato e reinstallato** l'app dallo store, due volte. Non era chiesto: si
  voleva vedere l'aggiornamento sopra l'installazione esistente. Avvii da zero alle 00:04:44 e alle 00:07:30. Quale versione fosse quella
  delle 00:04:44 non si sa; dopo la seconda reinstallazione l'utente ha letto **1.2.0** nella scheda.

| Che cosa | Esito | Come lo sappiamo |
|---|---|---|
| **1.1.0**: avvio, passi, data | in funzione con una foto di esempio, un numero di passi, «Gio 24 Dic»; è la prima volta della 1.1.0 su un orologio vero | scatto delle 23:59 |
| **1.1.0**: pagina e una foto | pagina aperta (URL di 194.207 caratteri), Salva dopo 32 s (risposta di 47.862 caratteri); foto di 34.200 B in **9 messaggi, 1.552 ms** (conferme 74–320 ms); `commit 2 photo 1476 ch max 193 avg 37 heap 41380`; `crc ok 134 ch 13 ms`; `open=2ms` | log |
| Disinstallare e reinstallare | alla chiusura 0 B ancora allocati; a ogni avvio da zero `schema=0 manifest=default valid=0`, impostazioni di serie, album del telefono vuoto, nessun errore dell'app (alle 00:04:44 il primo invio del telefono è stato rifiutato, `nack`, e il nuovo tentativo è riuscito) | log |
| **1.2.0** installata dallo store | versione 1.2.0 nella scheda; è comparsa l'autorizzazione a leggere i dati sulla salute | riferito dall'utente |
| **1.2.0**: avvio | heap libero dopo il primo render **41.300 B, uguale all'emulatore**; `sync: open(4153/146) -> 0 chunk=4096`; `open=1-3 ms` (148 ms solo al primissimo avvio su un file persist nuovo, alle 00:04:44, quando la versione installata non è nota); nessun «App fault», nessun `MISMATCH` | log |
| **1.2.0**: passi | un numero di passi, non «-»: il permesso `Health` funziona | scatto delle 00:08 |
| **1.2.0**: data con il language pack italiano vero | «Ven 25 Dic» e `ui_time: lang=0 sep=46 mon=t`: il mese viene dalla tabella della watchface (D173), finora provata solo con l'hook in emulatore | scatto e log |
| **1.2.0**: pagina con il manifest 2 | si apre (stesso URL di 194.207 caratteri); una foto aggiunta, «Ora in basso» scelta, Salva dopo 88 s (risposta di 48.297 caratteri) | log e utente |
| **1.2.0**: impostazioni | accettate (`sync: msg=10 … code=0`) e applicate subito, senza riavvio: fascia `[122,228)` di «Ora in basso» | log |
| **1.2.0**: foto | 34.200 B in **9 messaggi, 1.719 ms** (conferme 65–466 ms); `commit 2 photo 1639 ch max 331 avg 52 heap 41380`; `crc ok 134 ch 13 ms`; `photosOk` 1, `photosFailed` 0 | log |
| **1.2.0**: aspetto dopo il Salva | la foto dell'utente con «Ora in basso»: riga delle informazioni sopra le cifre, cifre nere con il contorno | scatto delle 00:11 |
| **1.2.0**: scheda dei permessi | non c'è più la dicitura delle autorizzazioni «legacy»; c'è l'autorizzazione ai dati sulla salute, concessa | riferito dall'utente |

**Non visto o non fatto**:

- l'**aggiornamento sopra l'installazione esistente** (1.1.0 → 1.2.0) con foto e impostazioni che restano: in emulatore restano (§5.2),
  sul telefono vero non è stato osservato;
- il permesso **negato e ridato** (passi «-», poi di nuovo il numero);
- più di una foto e l'album da 12; Quick View; «Ora grande»;
- Pebble 2 Duo; iPhone;
- la sonda dei tempi (passo D del runbook);
- la versione dell'app Pebble, non letta; la scritta «(installata manualmente)», non riferita (la 1.1.0 era quella dello store).

**Descrizione dello store**: con questa prova la frase «Photo upload tested on Android.» (variante A, D197) sarebbe vera, ma online c'è
ancora la variante B. Rimetterla è una modifica pubblica della scheda e si fa solo su richiesta dell'utente, che non l'ha chiesta.

Log e scatti stanno nell'archivio locale, fuori dal repo: gli scatti mostrano dati personali.
