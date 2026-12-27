# Galleria — S24, blocco 5: unione in `main` e release 1.4.0

> **La 1.4.0 è pubblicata nello store Pebble dal 27/12/2026 alle 20:17** (ora locale), su richiesta dell'utente. È la prima release per il
> **Pebble Round 2** (`gabbro`) e la prima con l'aspetto dell'ora foto per foto. Questo documento dice che cosa si è deciso, che cosa si è
> controllato e come è andata. È il blocco 5 del piano `galleria-s19-piano-blocchi.md` (§4).
> **Vale**: suite su PC, CI e collaudo del file pubblicato in emulatore, sulle tre piattaforme; lo store serve proprio quel file.
> **Non vale**: niente è stato provato su orologi o telefoni veri prima del publish (D279). La prova dal vivo spetta all'utente, con l'app dello
> store, e quando si scrive il suo esito non è noto. Nessun Round 2 vero è mai stato provato. Tutto il resto al §9.
> Nessun sorgente dell'app è cambiato in S24. Evidenze fuori dal repo: `~/galleria-gate/s24-2026-12-27/`.
> Comandi e record della release: `apps/galleria/store/PUBLISH.md`, «Dal blocco 5 (S24): release 1.4.0».

## 0. In breve

- I blocchi 3 e 4 del Round 2 (`galleria-s22-round2-ora.md`, `galleria-s23-round2-pagina.md`), fino a qui solo nell'albero di lavoro, sono
  committati (`5d816b3`) e `round2` è unito a `main`. La 1.4.0 porta anche l'aspetto per foto (`galleria-af-aspetto-per-foto.md`): la 1.3.0 non è
  mai uscita da sola (D247).
- Prima del commit, un controllo sulle informazioni private: niente di privato fra i file caricati (§2).
- Prima del publish, una rilettura dell'insieme con cinque lenti (nessun rilievo sul codice, §3) e il collaudo del file congelato in
  emulatore, compreso l'aggiornamento sopra la 1.2.0 (§7).
- Con la release sono cambiati gli screenshot dello store: quattro nuovi per il Round 2 e i tre del Pebble 2 Duo rifatti il 20/09/2026, che nello
  store non erano mai arrivati. Online sono 12 (§6, §8).
- Tag `v1.4.0` su `2e48dc8`.

## 1. Decisioni

### 1.1 Dell'utente (27/12/2026)

La richiesta, con le sue parole: «Procediamo con rilascio e commit su github. Prima controlla che non ci siano info private che verrebbero caricate
per sbaglio. Una volta caricato tutto su github procedi a rilasciare sul pebble store l'ultima versione. Carica anche le ultime foto sullo store che
avevamo cambiato ma mai caricato sullo store. Usa FABLE come orchestratore e OPUS per tutto il resto.»

| # | Decisione | Che cosa vuol dire |
|---|---|---|
| **D278** | La richiesta qui sopra | Commit e push dei blocchi 3 e 4, unione in `main` (attua D261), release 1.4.0 nello store (D247: una sola release), caricamento dei tre `flint_screenshot_*` rifatti il 20/09/2026 |
| **D279** | «Pubblica senza prova» | Si pubblica **senza** la prova sul Pebble Time 2 con «Galleria Test». È la deroga prevista da D197, come D204 per la 1.2.0; la prova si fa dopo, con l'app presa dallo store. L'orchestratore aveva consigliato di provare prima: pagina e album cambiano anche per chi ha Time 2 e 2 Duo; l'aspetto per foto non è mai stato visto dal vivo; l'indirizzo della pagina ad album vuoto (212.275 caratteri) è più lungo di qualunque pagina mai aperta su un telefono vero (209.247) |
| **D280** | «Lascia com'è» | Il trattino al posto dei passi alle 00:00 non si corregge in questa release: esce il codice collaudato il 27/12. Si correggerà in una versione successiva. Chiude la domanda lasciata da D273 |

### 1.2 Dell'orchestratore (l'utente le può rovesciare)

| # | Scelta | Perché, e che cosa rovescia o conferma |
|---|---|---|
| **D281** | **Screenshot: una sola release con `--replace-screenshots` e l'insieme completo**, 5 emery + 3 flint + 4 gabbro = 12 file, in quest'ordine. Mai il flag con una parte sola delle piattaforme; mai i flint senza il flag | Dalla riga di comando è l'unico modo di togliere i tre flint vecchi. Che cosa cancella il flag lo decide il server e dal sorgente del tool non si capisce: con l'insieme completo il risultato è giusto comunque. Con una parte sola potevano sparire i cinque emery; senza flag i flint sarebbero diventati 6. **Rovescia**, per questa release, il passo 5.3 del piano S19 («mai `--replace-screenshots`»), scritto quando si pensava che i flint li avesse già caricati l'utente dalla dashboard |
| **D282** | **Quattro screenshot del Round 2**, 260×260, PNG con gli angoli trasparenti, presi dagli scatti del collaudo di S22 senza rifarli | È lo scatto di `pebble screenshot` così com'è, e lo store conserva la trasparenza (visto su altre app). Dal collaudo di S22 il C dell'orologio non è cambiato. Attua D246: solo le due foto demo CC0 |
| **D283** | **Testi dello store**: «tested only in the emulator» per il Round 2 nella descrizione e nella prima riga delle note; nessun «tested on Android», nessuna promessa | Nessuna prova dal vivo prima dell'uscita (D279). Che ogni foto vale per il tipo di orologio con cui è stata aggiunta sta solo nelle note |
| **D284** | **Si pubblica solo dopo il collaudo in emulatore del file congelato**: PebbleOS 4.44.3 e 4.48.4 sulle tre piattaforme, più l'aggiornamento sopra la 1.2.0 congelata | È la prova che resta, visto che quella sul telefono è saltata. Superato (§7) |
| **D285** | **Tag `v1.4.0` alla pubblicazione**, sul commit che era `HEAD` al momento del publish (`2e48dc8`) | L'utente ha chiesto il rilascio e l'orchestratore legge che il tag ne fa parte; per la 1.1.0 e la 1.2.0 l'utente lo aveva chiesto a parte |
| **D286** | **La descrizione vuota della voce `gabbro`** in `hardware_platforms` dell'API dello store si lascia com'è: niente altri `app-update`, niente release per questo | Non si vede né nell'app né sul web e dalla riga di comando non si riempie (§8.3) |

Restano valide D168 (firmware minimo 4.44.3), D192 (file congelato) e D203 (blocco di pubblicazione autosufficiente).

## 2. Controllo sulle informazioni private

Fatto **prima del commit**, in sola lettura, sui 558 file dell'albero (81 modificati, 42 nuovi, il resto già pubblico): 15 agenti Opus in 18 minuti.

- **Metodo**: nove ricerche con metodi diversi, due verificatori, un critico di completezza e tre ricerche in più sui buchi indicati dal critico. Si
  sono cercati segreti (17 famiglie di espressioni regolari, provate prima su esempi finti) e dati personali; le immagini nuove sono state guardate
  una per una e i dati incorporati (base64, fixture) decodificati; le righe aggiunte nei documenti e nel codice nuovo lette una per una; controllati
  anche file ignorati, `.gitignore` e identità git.
- **Esito**: fra i file caricati **nessun segreto e nessun dato personale**; nessun rilievo da fermare il push. Le immagini nuove mostrano solo le due
  foto demo CC0, tinte unite e immagini sintetiche.
- **Quattro ritocchi** prima del commit: `README.md` (tolto un percorso locale inutile), `tools/gate/README.md` (il comando d'esempio scriveva
  `save.json`, che contiene le foto dell'ultimo Salva, dentro il repo; ora scrive in `~/galleria-gate/salva/`), `.gitignore` (regole valide in tutto
  l'albero per `.lock-waf*`, `*.pbw`, `save.json`, `state.json`, `cookies*.txt`, `realm_guard.js`) e `apps/galleria/PIANO.md` (testo superfluo in una riga).
- **Da rifare prima di ogni push**: `python3 -I ~/galleria-gate/s24-2026-12-27/wf/privacy/G1/ricontrollo.py <bozze dei messaggi>` guarda righe nuove,
  messaggi dei commit non ancora su GitHub, tag nuovi e autore dei commit; uscita 0 = niente da guardare. Prima del publish si guarda anche dentro
  il `.pbw` congelato e gli screenshot: fatto, niente di privato.

## 3. Rilettura dell'insieme prima della release

Cinque lenti Opus in sola lettura, 8 minuti. **Via libera**: nessun rilievo bloccante o alto; 8 rilievi medi o bassi, tutti su documenti e
procedura, **nessuno sul codice**. Gli scettici non sono partiti: non c'era nessun rilievo grave da smentire. Prove in
`~/galleria-gate/s24-2026-12-27/wf/rilettura/` (`R1`–`R5`).

| Lente | Che cosa ha provato | Esito |
|---|---|---|
| **R1**, orologio che si aggiorna da una versione pubblicata (0.1.0 … 1.2.0) | I file di `src/c` che scrivono i dati sono identici nei sei tag, e tutte le versioni pubblicate scrivono lo schema 2: è vero che nessuna ha mai scritto lo schema 1, la cui conversione è stata tolta (D239). Su PC, 1.800 file di dati scritti dal codice vero dei sei tag (300 per versione, fino a 12 foto) e letti da quello di oggi, con AddressSanitizer e UBSan | 0 differenze, 0 scritture al primo avvio |
| **R2**, telefono che si aggiorna | L'`album.js` vero di ogni tag scrive e quello di oggi rilegge: 6 tag × 3 telefoni × 150 vite a caso | Nessuna foto persa, cancellata dall'orologio o rimandata senza motivo |
| **R3**, pacchetto | Rispetto alla 1.2.0, in `package.json` cambiano solo `version`, `gabbro` in `targetPlatforms`, `LOOKS` in coda alle `messageKeys` (le 17 di prima hanno gli stessi numeri) e le due risorse demo di gabbro; `wscript` invariato. La modalità di sviluppo del telefono si accende solo in emulatore | Niente di bloccante; controlli rifatti sul file congelato (§5) |
| **R4**, ritorno alla 1.2.0 | Su PC, `storage.c` e `album.js` veri dei tag davanti a dati scritti dalla 1.4.0: la 1.2.0 non cancella niente | Niente di bloccante; rilievi sui documenti, qui sotto |
| **R5**, Round 2 vero | `round_table.h` contro i sorgenti del firmware: 130 valori su 130 uguali a `display_gabbro.c` (4.44.3) e a `ls013b7dd02.h` (4.48.3, la tabella della scheda tecnica del pannello). In produzione l'app non cattura mai il framebuffer: con una maschera diversa si vedrebbe al più un disegno sbagliato. Se mancasse la memoria per la foto (40.680 B): ora su fondo nero, nessun crash. La funzione più pesante usa 84 B di stack | Nessun rilievo |

**Rilievi di R4, chiusi in `store/PUBLISH.md`**: mancava il passo operativo «La 1.4.0 dà problemi» (rilievo medio), ora in testa a «Ritorno indietro (dalla
1.2.0)»; tre frasi delle note per la 1.3.0 e la 1.4.0 erano più pessimiste o meno complete del codice, ora precisate con una nota datata; aggiunta la riga
sulle combinazioni viste solo su PC.

**Non verificabile da qui** (R2): che l'app Pebble conservi il `localStorage` durante l'aggiornamento e che apra un indirizzo di 212.000–238.000
caratteri. Se l'indirizzo fosse troppo lungo la pagina non si aprirebbe, e il codice non se ne accorgerebbe.

## 4. Commit, unione in `main` e CI

Partenza: `round2` a `453e160`, `main` a `0ec5ac3` (la 1.3.0). L'albero di lavoro era identico al byte alla copia di sicurezza di S23, quindi le verifiche
finali di S23 valgono per questi sorgenti.

| Ora | Che cosa | Esito |
|---|---|---|
| 19:40 circa | `make -C test` sull'albero con i quattro ritocchi | uscita 0 in 151 s |
| 19:46 | Commit dei blocchi 3 e 4 su `round2`: **`5d816b3`**, 124 file (82 modificati, 42 nuovi), e push | CI **verde**, run 52154662043, 4 job su 4 |
| 19:48 | Unione in `main` (D261, D278): avanzamento semplice da `0ec5ac3` a `5d816b3`, nessun commit di unione | i due rami coincidono |
| 19:59 | Commit della preparazione della release su `main`: **`2e48dc8`**, 21 file (15 modificati, 6 nuovi), e push; `round2` portato allo stesso commit | CI **verde**: run 52156234759 su `main` (4 job su 4, finita alle 20:03) e 52156237540 su `round2` |
| 20:00–20:03 | `make -C test` sull'albero committato | uscita 0 in 151 s |
| 20:20 | Tag annotato **`v1.4.0`** su `2e48dc8`, inviato a GitHub (D285) | fatto |

`2e48dc8` non contiene sorgenti dell'app: rispetto a `5d816b3`, sotto `src`, `resources`, `package.json` e `wscript` cambia solo il documento
`src/pkjs/CLAUDE.md`, che non entra nel `.pbw`. Questo documento e gli altri aggiornati dopo il publish stanno nel commit che porta il record della release.

Da qui in poi si lavora su `main`. Il ramo `round2` resta su GitHub: cancellarlo spetta all'utente.

## 5. File congelato

- **File**: `~/galleria-gate/s24-2026-12-27/release/galleria_1.4.0_candidato.pbw`, **1.441.114 B**, SHA-256
  `9e81acb361b9ba09a4f1975b8a1c6f8be2ec37024aab84dec52d8bd6d70823f3`, in sola lettura.
- **Come nasce**: `pebble clean && pebble build` su `main` a `5d816b3`, il 27/12/2026 alle 19:50, SDK 4.44, senza `GALLERIA_DEFINES`, con i sorgenti uguali al
  commit prima e dopo la build.
- **Controllo**: `pbw_info.py` con tutte le attese (comando in `PUBLISH.md`) uscita 0: versione 1.4.0, emery, flint e gabbro, manifest 2, solo `Health`, 18
  `appKeys`, firmware minimo 4.44.3. Nei tre binari nessuna stringa delle build di prova.

| | emery | flint | gabbro |
|---|---:|---:|---:|
| Statico | 30.880 B | 30.768 B | 30.688 B |
| Risorse | 176.668 B | 50.596 B | 189.628 B |

Sono i numeri di S22 e S23. **È il codice collaudato in S23**, per confronto membro per membro con la build finale di quella sessione:

- risorse delle tre piattaforme, `pebble-js-app.js` e la sua mappa **identici al byte**;
- i tre `pebble-app.bin` diversi solo nei 2 byte del timbro orario dell'intestazione; `manifest.json` solo nei timbri e nel CRC che ne deriva;
  `appinfo.json` solo nell'ordine delle due `capabilities`;
- `elf_equiv.py confronta` contro `rif-s22`: `ESITO: IDENTICI su emery, flint`.

## 6. Store: screenshot, testi, strumenti, procedura

### 6.1 Screenshot (D281, D282)

| File in `apps/galleria/store/` | Sorgente in `docs/design/galleria/` | Che cosa mostra |
|---|---|---|
| `gabbro_screenshot_1.png` (59.976 B) | `s22_gabbro_alto_demo1.png` | «Ora in alto», aurora |
| `gabbro_screenshot_2.png` (52.414 B) | `s22_gabbro_grande_demo2.png` | «Ora grande», Bryce Canyon |
| `gabbro_screenshot_3.png` (61.595 B) | `s22_gabbro_basso_demo2.png` | «Ora in basso», Bryce Canyon |
| `gabbro_screenshot_4.png` (57.867 B) | `s22_gabbro_grande_francois_3d.png` | «Ora grande», Francois One, trasparente 3D |

Pixel identici alle sorgenti, trasparenza compresa: 14.504 pixel trasparenti ognuno, gli angoli fuori dal cerchio. I cinque emery e i tre flint sono i file che
c'erano già nel repo.

**Studio del tool** (pebble-tool 5.5.1, in sola lettura: `~/galleria-gate/s24-2026-12-27/wf/store-studio/RAPPORTO.md`):

- la piattaforma è il testo prima del primo `_` nel nome del file; il tool non controlla numero, misura né piattaforma;
- `--replace-screenshots` manda solo una richiesta al server: il tool non cancella niente. Un'altra app, Harbor Weather, aveva fatto così il 07/12/2026 con
  l'insieme completo (7 piattaforme, 35 file);
- se il server rifiuta gli screenshot (errore 400) il tool ripete **senza** screenshot, e se ne rifiuta una parte lo scrive soltanto: in entrambi i casi
  l'uscita resta 0. Va quindi letto il log: «Uploaded screenshots: 12», nessun «warnings», nessun «retrying upload without screenshots»;
- `pebble app-update` non tocca gli screenshot. Fuori da una release si cambiano dalla dashboard; mai una release in più solo per loro.

Rischi e piano B sono in `PUBLISH.md`; non sono serviti. Gli 8 screenshot online prima della release sono copiati in
`~/galleria-gate/s24-2026-12-27/wf/store-studio/online/`.

### 6.2 Testi (D283)

- `store/release_notes_1.4.0.txt`: 748 caratteri, sei righe, solo in inglese. `store/description.txt`: 1.072 caratteri, tre righe cambiate su nove (Round 2,
  aspetto per foto, «Version 1.4.0»).
- Gli stessi testi sono in `store/LISTING.md` §2.3 e §3.S24, con la tabella che lega ogni affermazione alla sua fonte.

### 6.3 Strumenti

- **`store/make_assets.py`**: per gabbro conserva la trasparenza (prima gli angoli sarebbero diventati neri); gli 11 file di prima restano identici al byte.
  `--check` guarda anche che ci siano al massimo 5 screenshot per piattaforma, nessuno in più nella cartella, e gli angoli dei gabbro. Uscita 0.
- **`store/verifica_screenshot.py`** (nuovo, sola lettura): prende la scheda lato sviluppatore da `pebble app-update` senza opzioni, scarica gli screenshot
  pubblici e li confronta con i file del repo per numero, ordine, misura e pixel; la soglia è 1,0 su 255 di differenza media, perché lo store ricodifica i
  PNG. Uscita 0 = uguali, 1 = `KO`, 2 = controllo non fatto. `--selftest` senza rete: 119 ok, 0 falliti. Provato sullo store vero prima del publish: 5 emery
  «ok», 3 flint «KO» (online c'erano i vecchi), come atteso.

### 6.4 Procedura e prova a secco

La procedura è in `PUBLISH.md`: controlli da leggere uno per uno, poi un blocco autosufficiente che ripete **8 controlli** e si ferma al primo che fallisce,
poi le verifiche. Alle 20:04 il blocco, estratto dal file committato e con la sola riga `pebble publish` sostituita da un `echo`, ha passato tutti e 8 i
controlli. Prima del push, nello stesso commit, era stato corretto un punto: i due confronti dei sorgenti escludono il documento `src/pkjs/CLAUDE.md`,
altrimenti il controllo 5 si sarebbe fermato per un documento. Lo stato dello store di prima è salvato in `release/` (`prima.json`, `scheda_prima.json`).

Asset, procedura e note di stato sono passati per tre catene autore, scettico, correttore: 3 rilievi medi e 9 bassi, tutti corretti.

## 7. Collaudo del file congelato in emulatore (D284)

Dalle 19:52 alle 20:15 del 27/12/2026, quindi finito prima del publish. **Tutti i passi OK, nessun difetto dell'app, nessun passo ripetuto.** Rapporto, log e
scatti: `~/galleria-gate/s24-2026-12-27/candidata/`; il passo `R6` in `~/galleria-gate/gate/s24r6/`.

PebbleOS 4.44.3 è quello dell'emulatore dell'SDK; la 4.48.4 è l'ultima release, uscita il 26/12/2026, avviata con `tools/gate/fw_release.sh`.

| Passo | Esito | Che cosa si è visto |
|---|---|---|
| emery, flint, gabbro su 4.44.3 | OK | avvio pulito, foto demo, riga con passi, batteria e data |
| gabbro su 4.48.4, passo `R6` di `gate_round.sh` | `ESITO: 0 problemi`, 387 s | le tre disposizioni, 189 disegni giudicati, guasto voluto riconosciuto. **Build di prova** dagli stessi sorgenti, non il file congelato |
| emery su 4.48.4: la **1.2.0** congelata | OK | 2 foto su 2 e impostazioni non di serie (Francois One, «Ora in basso») |
| poi la **1.4.0 installata sopra**, senza azzerare niente | OK | foto e impostazioni rilette, niente rimandato dal telefono; i due scatti, prima e dopo, **identici al pixel** |
| poi una terza foto e un aspetto proprio alla prima | OK | foto arrivata, aspetto applicato |
| flint su 4.48.4 | OK | avvio pulito, 2 foto su 2 |
| gabbro su 4.48.4 | OK | avvio pulito, 2 foto su 2 in formato 3 (40.680 B l'una, 10 messaggi a foto), foto e ora dentro il cerchio |

Le righe di log che decidono, per l'aggiornamento e per l'aspetto:

```
storage: quota=1048576 album=1 schema=2 manifest=persist valid=2
settings: persist layout=2 font=4 …
photo: slot 0 persist crc ok …
[album] piano: 0 foto, 0 eliminazioni, ordine no, impostazioni no
[sync] ALBUM_LOOKS -> OK
look: slot=0 raw=0016 lay=1 font=4 …
```

In nessun log compaiono `App fault`, `ERROR`, `WARNING` dell'app, `MISMATCH`, `NO_SPACE` o righe delle build di prova.

| Heap libero dopo il primo disegno | emery | flint | gabbro |
|---|---:|---:|---:|
| 4.44.3 | 40.340 B | 23.060 B | 43.404 B |
| 4.48.4 | 40.124 B (2 foto, «Ora in basso», Francois One) | 23.060 B | 43.404 B |

Sulla 4.44.3 sono i numeri di S22 e S23. In «Ora grande» raggiunta da una foto con un'altra disposizione, emery ha 32.792 B (soglia D220: 31.500).

Da sapere: sulla 4.48.4 due scritture lente isolate durante le sync (290 ms su emery, 291 ms su gabbro, con medie di 60 e 51 ms). Le foto sono arrivate
intere; la causa non è stata indagata, forse è la flash dell'emulatore.

**Che cosa non copre**: telefoni e orologi veri; e, con il file congelato, la pagina delle impostazioni, la Quick View, la scossa, le 12 ore, l'album da 12 foto e
l'aggiornamento dalla 1.2.0 su flint. Questi li coprono i passi di S23, con build dagli stessi sorgenti.

## 8. Publish e verifiche

### 8.1 Publish

- Lanciato una volta sola il blocco di `PUBLISH.md`, com'era nel commit `2e48dc8`: 8 controlli passati, poi `pebble publish --pbw` del file congelato, dalle
  20:17:51 alle 20:18:03, **uscita 0**. Nello store `published_date` è 2026-12-27T19:17:54 UTC.
- Nel log (`publish_140.log`, copia in `release/`): «PBW Version: 1.4.0», «Publish Version: 1.4.0», «Platforms: emery, flint, gabbro», «Resolved existing
  appstore app ID: cdf80cc3bf6745b1a310e4c8», «Release created successfully», «Uploaded screenshots: 12»; nessun «warnings», nessun «retrying». Nessuna build,
  nessun emulatore.
- È stata la prima esecuzione di `--screenshots` in una release nuova (alla creazione dell'app, il 05/09/2026, c'era già) e di `--replace-screenshots`.

### 8.2 Screenshot e descrizione

- **Screenshot** (20:18:15, `verifica_screenshot.py`): **12 «ok» su 12, `ESITO: 0 problemi`**. Differenza media: emery 0,04–0,14, come prima; flint 0,00, e sono
  quelli nuovi; gabbro 0,09–0,11, con i 14.504 pixel trasparenti conservati. Il flag ha quindi tolto i tre flint vecchi e gli emery sono rimasti gli stessi.
  L'API pubblica, chiesta per piattaforma alle 20:18:54, ne dà 5, 3 e 4.
- **Descrizione**: caricata alle 20:18:23 con `pebble app-update --name Galleria --description`, uscita 0.

### 8.3 Confronto sull'API pubblica (20:18:37)

**22 voci su 23 OK.** Fra queste: titolo, versione, note e descrizione uguali ai file, changelog, permesso solo `Health` con il suo motivo, timbro 5.110 sulle tre
piattaforme, gabbro compatibile, emery e flint ancora compatibili. **Il file servito dallo store è il file congelato**: stessi byte, stesso SHA-256.

**Una voce `NO`: «descrizione per piattaforma».** Dentro `hardware_platforms` la voce `gabbro` ha la descrizione vuota; emery e flint hanno il testo nuovo.
Rimandare la descrizione identica alle 20:19:20 non ha cambiato niente. Che cosa se ne sa (`~/galleria-gate/s24-2026-12-27/wf/descrizione-gabbro/`):

- **non ha effetti visibili**: la pagina web mostra la descrizione generale (visto) e così fa l'app Pebble per telefono (letto nel suo sorgente, non visto su
  un telefono); la descrizione generale c'è anche chiedendo l'app per gabbro;
- è un comportamento dello store: su 23 watchface con gabbro e almeno un'altra piattaforma, 6 hanno la stessa voce vuota, e sono quelle che hanno aggiunto
  gabbro con una release successiva alla creazione (dedotto dalle note di rilascio: il sorgente del server non è pubblico);
- `pebble app-update` manda una descrizione sola, senza piattaforma: da lì non si riempie. Si lascia così (**D286**).

### 8.4 Pagina web e tag

- https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8, letta alle 20:20: descrizione nuova con «(Round 2 tested only in the emulator)», «Platforms 2 Duo, Time 2,
  Round 2», «Permissions Health», «Updated 2026-12-27», «Version 1.4.0», «Battery Impact: Not enough data yet».
- Tag `v1.4.0`: §4.

## 9. Che cosa resta dichiarato o non fatto

- **Nessuna prova su orologi o telefoni veri prima del publish** (D279). Mai visti dal vivo: l'aggiornamento sopra un'installazione esistente (con nessuna
  versione), la pagina di oggi con il suo indirizzo più lungo, l'aspetto per foto. L'esito della prova dell'utente non è noto quando si scrive.
- **Nessun Round 2 vero è mai stato provato** (D184, D242, D260): resa dello schermo, tempi di disegno e di sync, consumo, pagina con un Round 2 vero collegato. Lo
  store lo dichiara.
- **Il trattino al posto dei passi alle 00:00** resta, per un minuto al giorno, su tutti e tre gli orologi (D273, D280).
- **La descrizione vuota della voce `gabbro`** nell'API dello store resta (D286).
- **La regressione completa in emulatore non è stata rifatta in S24** (`gate_core.sh`, `gate_flows.sh`, `gate_round.sh` intero): vale quella finale di S23, sugli stessi
  sorgenti (§5). In S24: suite su PC due volte verde, CI verde e il collaudo del §7, con i limiti scritti lì.
- iPhone mai provato con questa versione (l'ultima prova è del 06/09/2026, con la 0.2.0); gate P01–P20 sul telefono mai fatto; 12 foto sul polso mai misurate.
- **Domande aperte per l'utente**, da prima: i 12 posti e le impostazioni generali in comune fra gli orologi (conseguenza di D243); il bordo di contrasto foto per
  foto; il numero da dare a una correzione urgente.

## 10. Che cosa fare dopo

1. **Prova dal vivo, dell'utente**: aprire la Galleria dello store sul telefono, lasciarla aggiornare alla 1.4.0 **senza disinstallarla**, e guardare che foto e
   impostazioni siano rimaste e che la pagina delle impostazioni si apra. È la prima prova dal vivo della 1.4.0 e la prima volta che si vedrebbe un
   aggiornamento sopra un'installazione esistente. Poi, se si vuole, un aspetto proprio a una foto.
2. **Batteria** (D190): `battery_impact` è ancora vuoto; si rilegge **lunedì 11/01/2027**, poi una volta al mese. È la data già fissata per la 1.2.0.
3. **Se la 1.4.0 dà problemi**: `PUBLISH.md`, «Ritorno indietro (dalla 1.2.0)», passo «La 1.4.0 dà problemi». In breve: prima leggere che cosa si perde, poi «Mark Draft»
   dalla dashboard sulla sola 1.4.0 (lo store torna alla 1.2.0) e rimettere la descrizione della 1.2.0. È un'azione pubblica: la decide l'utente. Mai provato.
4. **Prossima versione**: correggere il trattino delle 00:00 (D280).

## 11. Chi ha fatto che cosa (D172)

- **Fable (orchestratore)**: piano del blocco, le due domande all'utente, decisioni D281–D286, contratto dei comandi di pubblicazione, triage di tutti i rilievi,
  controllo di tutti gli scatti, commit, push, unione e tag, file congelato e suoi confronti, prova a secco, publish e verifiche. **Nessuna riga di C**: i
  sorgenti non sono cambiati.
- **Opus**, 34 agenti prima dei documenti finali:

| Agenti | Che cosa |
|---:|---|
| 15 | controllo sulle informazioni private (§2) |
| 5 | rilettura dell'insieme (§3) |
| 9 | preparazione della release: tre catene autore, scettico, correttore (§6) |
| 1 | studio del caricamento degli screenshot |
| 1 | bozze dei testi dello store |
| 1 | ritocchi dopo il controllo sulle informazioni private |
| 1 | collaudo del file congelato in emulatore (§7) |
| 1 | analisi della descrizione per piattaforma (§8.3) |

I documenti scritti dopo il publish, questo compreso, sono di altri agenti Opus. Dalla richiesta (19:10 circa) alle verifiche dopo il publish (20:18) è passata poco più
di un'ora.
