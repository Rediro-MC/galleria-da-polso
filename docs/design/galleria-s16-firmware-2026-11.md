# S16-analisi — Firmware PebbleOS 4.42 → 4.47.2 (+ main), fix della issue #2106 verificata su codice, emulatore e orologio

> **Stato: analisi, 20–21/11/2026.** Nessuna riga di codice cambiata, nessuna azione pubblica; documenti committati il 21/11/2026 su richiesta dell'utente. Risponde a
> due domande dell'utente: (Q1) «Abbiamo fatto notare un bug su GitHub di Pebble. Dicono che sia sistemato: dimmi se
> effettivamente è così o come possiamo controllare.» ([coredevices/PebbleOS#2106](https://github.com/coredevices/PebbleOS/issues/2106));
> (Q2) «Sono usciti diversi update al firmware. Leggi tutti i changelog (non il codice vero) e analizza cosa potrebbe
> interessare al nostro progetto.» Le decisioni D155–D161 in §5 sono **proposte**, nessuna presa. Per il persist vale
> ancora `galleria.md` §4; per le 20 foto valgono `galleria-s15-firmware-2026-10.md` §4 e §6 (D142–D154, aperte).

## 0. Metodo

- **Perimetro**: le release uscite dopo S15 (18/10, ferma alla 4.41.2), elencate in §1; le linee di fabbrica
  v4.9.142.6–.12 e v4.27.5; `origin/main` fino a `4bbc630fa` (20/11, 505 commit non rilasciati).
- **Fonti**: clone senza blob di `coredevices/PebbleOS`; 1.936 commit esportati come soli messaggi + nomi dei file in 13
  blocchi, tutti letti (conteggio per blocco = atteso); PR, issue, changelog Notion (`ndocs.repebble.com/pebbleos-changelog`),
  changelog dell'app del telefono, SDK 4.44, pebble-tool, cataloghi dei language pack, codice di Galleria. **Regola
  dell'utente: «changelog sì, codice del firmware no»**, salvo gli agenti del bug (codice di PFS / settings / persist / flash).
- **Lavoro e modelli** (istruzione dell'utente per questa sessione: Fable solo orchestratore, tutti i sub-agenti su
  **Opus 5.5** con effort almeno `high`; orchestrazione, sintesi e misure sull'orologio: Fable):
  - workflow «changelog + bug a tavolino»: **29 agenti**, 1.555 chiamate di tool, ≈ 6,3 M token, 99 min, zero errori —
    13 lettori dei blocchi (`high`), `changelog_ufficiale` ed `ecosistema` (`high`), `bug_integrita` (`max`),
    `bug_campo`, `bug_controllo`, `bug_scettico` (`xhigh`), 9 scettici per area (`xhigh`), critico (`xhigh`);
  - workflow «prova in emulatore»: **2 agenti** (`xhigh`), 183 chiamate, ≈ 0,54 M token, 77 min (sperimentatore +
    revisore); 1 agente (`high`) sulla pagina con il telefono nuovo (slot «estranei», §4).
- **Classificazione per importanza** (regola del progetto): alta = `bug_integrita`, `bug_scettico`, prova in emulatore e
  revisione, scettici; medio-alta = `bug_campo`, `bug_controllo`, critico; medio-bassa = lettori, changelog, ecosistema,
  agente «telefono nuovo»; bassa = documenti. **Per l'override dell'utente tutti i livelli sono andati a Opus.**
- **Materiale di lavoro fuori dal repo** (§9). Sessione del 20–21/11/2026, interrotta dal limite d'uso prima dei
  documenti e ripresa il 21/11.

## 1. Le release

Le release GitHub hanno ancora **il corpo vuoto**. Nel changelog ufficiale Notion (letto il 20/11) hanno una voce solo
**4.41.1** (12/10, con «Apps with a lot of saved data open faster.», invariata), **4.44.3** («Nov 4») e **4.47.1**
(«Nov 17»). Temi e motivi degli hotfix da `risultati/blocchi.md` (v4.41.3 dedotto, v4.44.3 non ricavabile dalla fonte).

| Tag | Data | Fix #2106 | Per Galleria (dettaglio in §3) |
|---|---|---|---|
| v4.42.0 | 23/10 | sì | syscall con argomenti controllati (`PBL_SYSCALL`); record da 0 B che non cancellano più il file (`3e30c163`); luce al buio corretta sul PT2; **inizia la regressione dell'accelerometro** (scossa muta) |
| v4.43.0 | 26/10 | sì | microfono per le watchapp (mai per le watchface); cron/ora legale; Stand-By che ora si spegne dal telefono |
| v4.44.0 | 29/10 | sì | riscrittura dei driver; **+64 B di stack per glifo** nel disegno del testo; Service Changed che disconnette gli Android fino a 5 volte |
| v4.44.1 | 30/10 | sì | solo il revert del Service Changed |
| v4.41.3 | 01/11 | sì | ramo 4.41: tzdata 2026e e correzione cron/DST (motivo dedotto: la notte del 25/10); niente per Galleria |
| v4.44.2 | 04/11 | sì | stack dell'ActionMenu e dei menu per le app legacy con 2 KiB |
| v4.45.0 | 04/11 | sì | **driver flash riscritto**, `subsys/fs` e `subsys/settings` (formato su flash invariato), heap nel kernel; sul PT2 **ora che può correre sbagliata**; sul 2 Duo **consumo a riposo ×11**; stack del testo ancora +64 B |
| v4.44.3 | 04/11 | sì | banner del microfono, revision 112 e correzione di `layer_get_unobstructed_bounds()`; voce nel changelog; prima release che accetterebbe un'app dell'SDK 4.44 (non verificato) |
| v4.44.4 | 05/11 | sì | stack del caricamento dei glifi (la 4.44.3 andava ancora in crash nei menu) |
| v4.46.0 | 09/11 | sì | buffer di compattazione grande quanto il record più grande (`c421f7f97`); MTU 247; tick sul confine del minuto; MPU; AppMessage in `subsys/pp`; ora del PT2 corretta; passi mitigati |
| v4.47.0 | 13/11 | sì | **accelerometro risolto**; ~200 ms di pause in meno all'avvio di PFS (`95b05eadd`); devicetree, PT2 senza HAL SiFli; 2 Duo ancora ×11 |
| v4.47.1 | 16/11 | sì | anomalia 122 del QSPI: consumo del 2 Duo di nuovo normale; voce nel changelog |
| **v4.47.2** | 18/11 | sì | `APP_LOG` oltre 255 caratteri che chiudeva l'app (Galleria non ne ha); **firmware dell'orologio dell'utente il 20/11** |
| v4.9.142.6–.12, v4.27.5 | 21/10–10/11 | no | linee di fabbrica (PRF/MFG, caricatore nPM1300, test di carica): solo produzione |
| `origin/main` | 20/11 | sì | 505 commit: errno in PFS/persist, flash del PT2 a 72 MHz, bond in NimBLE, permesso Health applicato, «flexible binaries», SoC SF32LB57 |

4.41.3, 4.44.1–4.44.4 e 4.47.1–4.47.2 vengono da rami di hotfix (su `main` le stesse correzioni hanno altri sha, p.es.
`7bf58aca1` in v4.45.0 per il Service Changed). Quale versione arrivi a chi via OTA non si vede da fuori (canale
stabile/beta per account, rilasci a ondate; dall'app 1.16.0.4 aggiornamenti automatici facoltativi).

## 2. Q1 — La issue #2106 è sistemata? Sì: tre prove indipendenti

Stato su GitHub invariato: #2106 `CLOSED/COMPLETED` dal 06/10/2026 (PR #2289, commit `477499b3`), 0 commenti, 0 reazioni.

### 2.1 Il codice — `risultati/bug.md` (`bug_integrita`, rifatto in modo indipendente da `bug_scettico`)
- `git merge-base --is-ancestor 477499b3 <tag>`: **sì** per v4.40.0, 4.41.0–4.41.3, 4.42.0, 4.43.0, 4.44.0–4.44.4,
  4.45.0, 4.46.0, 4.47.0–4.47.2, `origin/main`, rami `v4.41-branch`, `v4.44-branch`, `v4.47-branch`; **no** per ≤ 4.39.0,
  4.38.x, linee di fabbrica (v4.27.5, v4.30.4, v4.9.142.x), emulatore dell'SDK 4.33.1 (fw 4.33.2). Nessun backport.
- Le quattro funzioni della fix (`scan_to_offset`, `pfs_seek`, `pfs_read`, `pfs_write`) sono **identiche in tutti i 17
  tag da 4.40.0 a 4.47.2** (la 4.40.0 differisce solo per `NULL`/`nullptr`); su `main` cambiano solo i codici d'errore
  (`f79d4e158`, errno). Attorno alla fix quasi tutto è riscritto fra 4.45.0 e 4.47.0: strato `pbl_fs` (`subsys/fs`, PFS
  in `subsys/fs/pfs/pfs.c`), `subsys/settings`, file persist aperti per percorso `/ps<uuid>` (su flash resta `ps<uuid>`),
  driver flash (4.45.0), partizioni dal devicetree (4.47.0, stessi valori). **Formato su flash invariato** (magic «set»,
  versione 1, header PFS uguali al byte).
- **Harness host sui sorgenti veri (eseguito)**, `work/bug_integrita/harness/`: letture flash dei tre test della PR =
  **2.033 / 859 / 430** su v4.41.2, v4.47.2 e `main`; con la fix annullata su v4.47.2 tornano **32.486 / 10.989 / 5.495**.
  Carico «Galleria 12 foto», 20 seed × 300 iterazioni: 0 discrepanze, contenuto della flash identico al bit sulle tre
  versioni. Unico costo nuovo: `pbl_fs` aggiunge **+67–72 % di acquisizioni del mutex PFS** per passo di record (CPU,
  non letture flash). Il driver flash nuovo non è coperto dall'harness: provato sul polso solo in lettura (§2.3: 16
  letture con CRC ok; nessuna scrittura, la sync di una foto non è stata provata).

### 2.2 La prova in emulatore (A/B) — `risultati/emulatore.md`, `work/emu_esperimento/RAPPORTO.md`
- Stessa sonda `persistprobe` (C, SDK 4.33.1: chiave 0 schema, manifest 234 B alla chiave 1, 134 record per foto alle
  chiavi `1000 + slot·256 + i`), stessa sequenza, **stesso binario QEMU** dell'SDK 4.33.1 (10.1.5-pebble14), immagini
  `qemu_emery` delle release GitHub (sha256 = digest delle release), più la 4.33.2 dell'SDK 4.33.1, copia fresca della
  flash a ogni corsa.
- Con 12 foto (~1.600 record), mediane misurate:

  | Grandezza | senza fix (4.33.2 / 4.38.4 / 4.39.0) | con fix (4.40.0 / 4.41.3 / 4.47.2) |
  |---|---|---|
  | prima chiamata persist (apertura) | 218 / 184 / 195 ms | 10–11 / 10,5 / 12 ms |
  | chiave assente | 98 ms (4.39.0) | 6 ms (4.47.2) |
  | rilettura dei 134 record di una foto | 110 ms | 10 ms |
  | scrittura della 12ª foto | 12,3 s | 0,89 s |
  | riempimento 0 → 12 foto | 59 s | 8,3 s |

- Forma delle curve: apertura **24 / 90 / 195 ms** a 4 / 8 / 12 foto senza fix (quadratica), **4 / 8 / 12 ms** con la fix
  (lineare). Il salto cade **fra 4.39.0 e 4.40.0** (la 4.40.0 l'ha misurata il revisore), dove l'unico commit che tocca
  persist/settings/filesystem è `477499b3`. Rapporti coerenti con quelli della PR per QEMU (apertura: ~19× nella PR,
  16–19× qui).
- Giudizio del revisore: **«prova valida con riserve»** — è QEMU (valgono rapporti e forma, non i ms); solo emery; file
  pulito + una riscrittura; la fix non rende costanti le operazioni (riempire l'album rallenta col crescere del file).
- Collaterali: (a) **le immagini QEMU delle release (pubblicate dalla 4.34; provate v4.38.4, v4.39.0, v4.40.0, v4.41.3,
  v4.47.2) si avviano con il QEMU dell'SDK 4.33.1**, lanciato a mano senza `-gdb`/`-s` e collegato con
  `--qemu localhost:<porta>` (niente pypkjs, quindi niente PKJS): Galleria si prova su qualunque firmware senza toccare l'emulatore del progetto; (b) smoke test della 1.0.0 in build di debug
  (`GALLERIA_DEBUG_TIMING=1 GALLERIA_DEBUG_SEED=1`) sulla v4.47.2: parte, legge le foto (crc ok), disegna, heap libero a
  init 39.972 B; (c) **artefatto** di QEMU sulle immagini ≤ 4.41.3: `time_ms()` con secondi e millisecondi disallineati
  (salti di ±1000 ms con `s·1000 + ms`, come in `storage.c:273-278` per `OPEN_MS`); non sulla 4.47.2, non cercato sull'hardware.

### 2.3 La misura sull'orologio dell'utente (20/11/2026) — `work/orologio/`
- PT2 dell'utente, **PebbleOS v4.47.2** (`ping_01.log`: `version_tag=v4.47.2`, `git_hash=833e812` = il tag; recovery
  `v4.9.142`; `language=it_IT`, `language_version=21`), **Galleria 1.0.0 dello store**, Android **nuovo** (album del PKJS
  vuoto), `valid=4` (slot 0, 3, 4, 5), `layout=0 font=5 sty=0 interval=180 order=0 shake=1 lang=0`.
- Misurato in `run_fw4472_01.log` (85 righe, 0 errori/avvisi): `[sync] HELLO proto=1 maxChunk=4096 open=12ms …` →
  **prima chiamata persist 12 ms** (una lettura); `photo: slot N persist crc ok 134 ch NN ms` → **16 letture: 12 ms ×2,
  13 ms ×10, 14 ms ×4, uguali per tutti e quattro gli slot**; `heap after first render: used=59868 free=41900`.
- Riferimenti **prima** della fix, stesso orologio con fw 4.36.2, dai log grezzi di S8/S14:

  | Grandezza | fw 4.36.2 (log) | fw 4.47.2 (`run_fw4472_01.log`) |
  |---|---|---|
  | `open`, 4 foto | 90, 90, 93, 94 ms su file nuovo (`run_s8_10_fresh.log`) | 12 ms (una lettura, storia del file ignota) |
  | `open`, altri casi | 94 ms ×14, 140, 168 ms il 19/09 con `valid=5` (`run_s14_and_02.log`); 2.140–2.160 ms sul file «gonfio» (`run_s8_09_new.log`); 8 ms a file vuoto | — |
  | `photo`, 4 foto | su file nuovo slot 0 15–16 ms, slot 5 31–62 ms (`run_s8_10_fresh.log`) | 12–14 ms per ogni slot |
  | `photo`, altri casi | 410–457 ms (schema 1, `run_s8_07_baseline.log`) e 414–563 ms (schema 2, `run_s8_09_new.log`) sul file gonfio; 55–230 ms con 9–12 foto (`run_s8_05.log`, `run_s8_06.log`) | — |

- Lettura: a parità di foto l'apertura è ~7–8 volte più rapida (12 contro 90–94 ms) e, soprattutto, **il tempo di lettura
  di una foto non dipende più dalla sua posizione nel file** (max/min = 14/12): era la firma del difetto.
- **Limiti**: una sola lettura di `open`; il caso pesante (12 foto; sync della 12ª, ~55 s prima della fix) **non è stato
  misurato**; la storia del file sull'orologio (pulito o con record orfani) non è nota; il confronto è fra momenti diversi
  (04/09 e 19/09 su 4.36.2, 20/11 su 4.47.2), coerente ma non un A/B controllato: l'A/B vero è quello in QEMU (§2.2).
  La misura «Z1–Z5 a 12 foto» di S15 (D146) resta da fare; **Z0 è fatto** (firmware letto: 4.47.2).

### 2.4 Che cosa NON è cambiato, e le modifiche vicine a nostro favore
- Letto a v4.47.2 e su `main`: `PERSIST_DATA_MAX_LENGTH` 256, quota 1 MiB con partenza a 4 KiB, 2 passate all'apertura,
  ricerca lineare per chiave nuova o assente, compattazione solo dentro la scrittura che supera la soglia. **Nessuna delle
  nostre quattro proposte è stata implementata.** A favore: `3e30c163` (PR #2457, 4.42.0) i record da 0 B non cancellano
  più il file; `c421f7f97` (4.46.0) buffer di compattazione grande quanto il record più grande (prima poteva fallire con
  l'heap del kernel frammentato); `95b05eadd` (PR #2694, 4.47.0) niente pause all'avvio (~200 ms secondo il messaggio).

### 2.5 Come ripetere il controllo, e i riscontri pubblici
- Sull'orologio: `pebble ping --phone <IP> -vvv` (campi `version_tag`, `git_hash`), poi `timeout -s INT 600 pebble logs
  --phone <IP>` e riavvio del quadrante (Giù, poi Indietro) + qualche scossa: righe `[sync] HELLO … open=` e `photo: slot
  … ms`. In emulatore: `work/emu_esperimento/RAPPORTO.md` §7 (`scripts/run_fw.sh` sulle immagini `qemu_emery_v4.39.0_*` e
  `qemu_emery_v4.47.2_*` scaricate con `gh release download`).
- Riscontri pubblici (`bug_campo`): nel changelog solo la riga della 4.41.1; nessuna segnalazione di persist lento,
  corrotto o azzerato dopo la 4.40 (issue PebbleOS e `mobileapp`, forum), nessuna conferma su hardware prima della nostra.

## 3. Q2 — Che cosa interessa a Galleria e al progetto nei firmware 4.42 → 4.47.2

Nessun rilievo di gravità alta. In ordine di importanza per noi; evidenze in `risultati/verificati.md` e `nuovi_critico.md`.

### 3.1 Galleria 1.0.0 sui polsi
1. **Mesi abbreviati in inglese nella data in lingua automatica** (seguito di S15 §7.2). Il pack **it_IT v4** pubblicato
   il 19/10 (in vigore il 20/11) non ha né le voci «MonthAbbr» né i mesi «piatti»: con il pack italiano `strftime %b` dà
   il mese inglese **su ogni firmware** (su fw < 4.40 resta giusto solo «Mag»). Le traduzioni («Gen.»…«Dic.», col punto)
   sono nel catalogo dal 21/10 (`e98f2f02` di `coredevices/pebbleos-translations`) ma non pubblicate. Francese e
   portoghese: voci presenti dal 12/11 ma «fuzzy», pack v3 del 29/09 invariati → mese inglese su fw ≥ 4.40.
   **Spagnolo risolto** dal pack v8 (22/10; mesi maiuscoli, giorni minuscoli). Tedesco a posto; i giorni (`%a`) non
   hanno il problema. Per l'utente (`it_IT`, `lang=0`) a novembre non si vede («Nov» coincide), **dal 1° dicembre
   comparirebbe «Dec» invece di «Dic»**. Non verificato (`language_version=21` non corrisponde alla numerazione «v4» dei
   pack). Rimedi: «Italiano» in «Lingua (pagina e data)» (`datefmt.c`), o D155.
2. **PT2, firmware 4.42.0–4.46.0 (comprese le pubbliche 4.44.x): accelerometro che si inceppa** dopo un riavvio a caldo
   (il vecchio LIS2DW12 resta acceso e tiene alta la linea di interrupt condivisa): scossa muta, quindi niente «foto
   successiva», e passi dimezzati. Da `54a3dd660` (4.42.0), mitigata in 4.46.0 (`88634f016`), **risolta in 4.47.0**
   (`75bc0fad5`). Sulla 4.47.2 dell'utente la scossa funziona (15 eventi nel log); che `accel_tap_service` passi dallo
   stesso interrupt è una deduzione.
3. **PT2 fino alla 4.41.x: la luce non si accendeva al buio** (tap/polso) se l'angolo in alto a sinistra (40×80 px) era
   scuro (compensazione del sensore di luce sotto lo schermo): Galleria è più esposta perché lì c'è la foto. Corretto in
   4.42.0 (`a8a26b004`, PR #2532; la PR dichiara di non essere stata provata su hardware), annunciato nella 4.44.3. Mai osservato da noi.
4. **PT2, solo 4.45.0: l'ora può correre sbagliata** (calibrazione dell'RC10K, `a26e7ac80`; segnalati 9 minuti in 2 ore,
   issue #2732); corretto in 4.46.0 (`0baaa1feb`, `72be3ea63`, PR #2739), la 4.45 non riceve patch.
5. **Pebble 2 Duo, 4.45.0–4.47.0: consumo a riposo ~11 volte più alto** (~730 µA invece di ~64 µA in modalità aereo;
   anomalia 122 del QSPI nRF52840 con il driver flash nuovo `f932295ca`); corretto in **4.47.1** (`74d944a7d`, su `main`
   `dbbc882f3`, PR #2856). Misure di batteria su flint solo con ≥ 4.47.1.
6. **4.44.0–4.44.3 e 4.45.0: più stack nel disegno del testo** (+64 B per glifo caricato, `ec240e08a`, PR #2592): app
   con stack da 2 KiB chiuse nei menu; corretto in 4.44.4 (`a0f4a1e69`, `8edf8fc17`) e 4.46.0 (`8f262bacf`, `b32ddb449`).
   Per Galleria su flint (2 KiB, `graphics_draw_text`) rischio mai osservato né misurato.
7. **Evento batteria ogni minuto sulla 4.47.2** (osservazione nostra, non da changelog): in `run_fw4472_01.log` la riga
   `batt: 7% chg=0 plug=0` compare a ogni minuto (:01) con valori identici, per 9 minuti di fila dopo il riavvio del
   quadrante (una volta anche subito prima del riavvio); il 19/09 su 4.36.2 solo ai cambi. `ui_time_set_battery()`
   (`ui_time.c:1053-1060`) ridisegna sempre in layout A e `prv_log_battery()` (`main.c:20-25`) logga sempre: un render e una riga in più al
   minuto. Non sappiamo se accade solo a batteria bassa (7 %). Proposta D157.
8. Cambi che **non richiedono nulla**: syscall con argomenti controllati (`PBL_SYSCALL`, PR #2435, 4.42.0) e MPU più
   stretta (PR #2757, 4.46.0) — Galleria passa sulla 4.47.2 vera e in QEMU, sui percorsi esercitati il 20/11; Bluetooth
   più veloce dalla 4.46.0 (MTU 247, PDU da 251 B, `0b0a24c88`) e correzioni di PPoGATT; tick sul confine del minuto dalla
   4.46.0 (`4d343cba2`); al display solo le righe cambiate dalla 4.42.0 (PR #2536); `layer_get_unobstructed_bounds()`
   conta la posizione del layer (`411f68ff3` in 4.44.3, `23e992065` in 4.45.0; il nostro è all'origine: nessun effetto);
   heap invariato (libero dopo il primo render 41.900 B sullo stesso PT2 sia con 4.36.2 in S14, il 19/09,
   `run_s14_and_02.log:420`, sia il 20/11 con 4.47.2; 41.972 B in emulatore in S14).

### 3.2 Vincoli delle decisioni aperte D142–D154
9. Limiti del persist **invariati** (256 B, 1 MiB) e fix presente da 4.40.0: l'analisi di S15 per le 20 foto (schema 3,
   gate a runtime su fw ≥ 4.40) resta valida. Il firmware dell'utente ora è noto (4.47.2).
10. **Config page impacchettata nel `.pbw`** (`configPage` in `package.json`, messaggi in tempo reale con il PKJS;
    `868ed6149`): toglierebbe il tetto dell'URL `data:` (220–290 k caratteri), il vincolo che lega per le 20 foto. Costi:
    SDK ≥ 4.44, `manifestVersion` 2 (Galleria smette di essere «legacy»: permessi da dichiarare, Health compreso), app del
    telefono ≥ 2.0.0. Non provata.
11. **Un'app compilata con l'SDK 4.44 è timbrata 5.0x6e** (oggi 5.0x6a): con ogni probabilità parte solo su firmware
    **4.44.3, 4.44.4 e ≥ 4.45.0** (minor = revision − 2, `b38a38576`; la revision 112 entra solo con `2acda4073` in
    v4.44.3 e `a0b5df8a6` in v4.45.0), non sulla 4.41.1 pubblica. **Non verificato** (codice del loader, o un `.pbw` di
    prova sulle immagini QEMU 4.44.2 e 4.44.3). Fino ad allora le release si compilano con l'SDK 4.33.1 (fw minimo 4.32).
12. Con l'SDK 4.44 le app su emery possono superare i 64 KiB statici (fino a 128 KiB; header largo da `ab3d69ab3`, già in
    v4.39.0): il «tetto hard 65.535 B» del `CLAUDE.md` vale per l'SDK 4.33.1.
13. **«Rimuovi e reinstalla»**: secondo la issue `mobileapp` #496 (aperta), con l'app nuova rimuovere un'app ne cancella
    anche i dati sul telefono; la pagina promette «le tue foto sono al sicuro nel telefono» (`fix_tail`): da riverificare
    con D153. Collegato: `mobileapp` #429 / PR #454 (aperta) — su Android il `localStorage` del PKJS (tutto l'album)
    può svuotarsi o tornare indietro se l'app Pebble muore durante la riscrittura.

### 3.3 Strumenti e regole del progetto
14. **SDK 4.44** pubblicato il 04/11/2026 (`pebble sdk list` lo offre); richiede **pebble-tool ≥ 5.1.0** (noi 5.0.40;
    5.1.0 del 28/10, ultimo 5.2.0 del 12/11), che porta **pypkjs 3** (quickjs-ng al posto di V8); emulatore con fw 4.44.3
    (con la fix). pebble-tool 5.1.0 corregge `emu-app-config` e la nostra insidia di `emu-set-time` (ogni comando rimetteva
    l'ora del PC: causa vera di «pypkjs la risincronizza dopo pochi secondi»). **Non adottati**: serve una sessione
    dedicata in un ambiente separato (`pebble sdk install` attiva da solo l'SDK).
15. **App del telefono 2.0.0** (18/11): permessi e restrizioni delle pagine impostazioni per tutte le app. Galleria 1.0.0
    resta «legacy» e la sua pagina `data:` non usa nulla di ciò che viene tolto: sulla carta non è toccata, **ma non è mai
    stata aperta con l'app nuova** (il 20/11 è partito il PKJS, non la pagina). Permesso Health applicato dall'orologio
    con un firmware 4.48 non uscito (`main`: `f29e0fb56`, `6930e3d82`). iPhone: dall'app 1.16.0.4 la scelta foto della
    pagina non offre più la fotocamera.
16. **Dev Connection**: dall'app 1.16.0.4 resta accesa fra una disconnessione e l'altra. Nostro, 20/11: con Wi-Fi e rete
    mobile attive l'app mostra l'indirizzo della **rete mobile**, ma il server ascolta sulla Wi-Fi (porta 9000, WebSocket `101`).
17. **Stand-By Mode**: dopo 30 minuti senza movimento l'orologio spegne il Bluetooth (spegnerla dal telefono ha effetto
    solo dalla 4.43.0, `fbd3ee60c`, PR #2569): con l'orologio fermo sulla scrivania cadono Dev Connection, log e sync.
18. I timestamp di `pebble logs` sono **l'ora di arrivo al computer** (`pebble_tool/util/logs.py:136`, `datetime.now()`),
    non quella dell'orologio: non usarli per misurare intervalli brevi.
19. Su `main`, non rilasciato: errno al posto dei codici di stato in PFS/persist (`f79d4e158`, `daf3835b7`, PR #2955; alle
    app arrivano gli stessi valori), flash del PT2 da 24 a 72 MHz (PR #2893), bond Bluetooth nello store di NimBLE (PR
    #2885; al primo avvio il vecchio database viene cancellato: possibile nuovo abbinamento), permesso Health applicato
    dall'orologio, «flexible binaries», SoC SF32LB57. Da rileggere alla prima release che li contiene.

### 3.4 Che cosa non è cambiato
- Limiti e comportamento del persist (§2.4) e formato su flash; le API usate da Galleria (l'accelerometro passa al
  «device model» senza cambi di API); heap dell'app; `maxChunk=4096` nell'HELLO su emery con 4.47.2 (osservato).
- Nessuna correzione dei mesi nei pack it/fr/pt pubblicati; tedesco e giorni della settimana invariati e corretti. I
  **129 rilievi bassi** non verificati uno per uno da uno scettico sono in `risultati/bassi.md`.

## 4. Osservazioni dal campo del 20/11 (non vengono dai changelog)

- **Telefono nuovo** (agente dedicato, lettura del codice di Galleria; i punti non sono in `risultati/`, stanno qui).
  - Le foto già sull'orologio diventano «estranee»: tessere senza anteprima con il badge «solo sull'orologio»
    (`src/pkjs/config/page_core.js:204-207`, `page.js:270-300`), contano nel totale («4 di 12 foto»), non si riordinano né
    importano, si tolgono (✕ due volte, poi Salva). `freeSlot` le considera occupate (`page_core.js:211-218`): le foto
    nuove vanno negli slot liberi (1, 2, 6…11), **senza sovrascriverle**; in rotazione restano in coda (`src/pkjs/album.js:616-622`).
  - **Difetto**: l'HELLO porta solo il CRC delle impostazioni, non i valori; la pagina mostra i default del telefono e
    `buildPayload` manda sempre le impostazioni (`page_core.js:247`, `album.js:530-534`, `:625-629`) → **il primo «Salva»
    dal telefono nuovo, qualunque cosa contenga, riporta l'orologio ai valori di fabbrica** (per esempio font 5 → 0,
    intervallo 180 → 30 min); unico avviso la nota `settings_note`. `galleria.md:256` («non sovrascrive con i default») è
    vero solo finché non si tocca Salva. Lo scenario intero (album del telefono vuoto, `settingsSet` falso, estranee a
    slot bassi) non è coperto dai test.
  - Rischio latente: una pagina aperta su un telefono che non ha mai ricevuto un HELLO non conosce le estranee e una foto
    nuova andrebbe nello slot 0 sovrascrivendo quella vecchia (`page_core.js:195`, `:216`; `album.js:588`).
- **Scossa**: nella prima prova 5 scosse «normali» hanno prodotto 12 cambi foto (3, 1, 3, 3, 2); nella seconda 3 scosse
  singole e secche ne hanno prodotti 3. Nei log del 19/09 (fw 4.36.2) 38 eventi, quasi tutti singoli. **Non è una
  regressione dimostrata**; `prv_tap_handler` (`src/c/model.c:127-129`) non ha antirimbalzo. Proposta facoltativa D160.
- Batteria dell'orologio al 7 % durante la prova (segnalato all'utente).

## 5. Proposte di decisione (D155–D161) — nessuna presa

| # | Tema | Proposta | Perché |
|---|---|---|---|
| D155 | Mesi in lingua automatica | in automatico, per i 6 locali noti, usare i mesi di `datefmt` quando il pack non li traduce; decidere **per pack intero** (sondare una volta un mese, p.es. gennaio) e non mese per mese | §3.1 punto 1; evita date miste con il pack spagnolo |
| D156 | Impostazioni con un telefono nuovo | il primo Salva non deve riportare l'orologio ai default: o la pagina manda le impostazioni solo se l'utente le ha toccate, o l'HELLO porta anche i valori (20 B) e la pagina li mostra | §4; con test dello scenario |
| D157 | Evento batteria | non ridisegnare né loggare se percentuale, carica e spina non sono cambiate | §3.1 punto 7 |
| D158 | Testi «rimuovi e reinstalla» | riverificare con l'app 2.0.0 se la rimozione cancella anche l'album sul telefono e riscrivere `fix_*`/store/README di conseguenza (insieme a D153) | §3.2 punto 13 |
| D159 | SDK | restare sull'SDK 4.33.1 per le release; provare l'SDK 4.44 in un ambiente separato (timbro su immagini QEMU 4.44.2/4.44.3, prototipo di `configPage`) prima di qualunque scelta | §3.2 punti 10–11, §3.3 punto 14 |
| D160 | Scossa | facoltativo: ignorare una seconda scossa entro ~1 s | §4 |
| D161 | Issue #2106 | facoltativo: commento con le nostre misure (azione pubblica: conferma dell'utente e dichiarazione che lo scrive Claude) | §2 |

Restano aperte, invariate, D142–D154 di S15 (20 foto); di D146 **Z0 è fatto** (firmware del PT2: 4.47.2), Z1–Z5 no.
Domande per l'utente: c'è un Pebble 2 Duo per le prove? «Stand-By Mode» è accesa? Sull'Android l'album è mai sparito?

## 6. Prove possibili con l'orologio (non fatte)

- Caso pesante: portare l'album a 12 foto dal telefono nuovo e cronometrare la sync (prima della fix la 12ª foto costava
  ~55 s; in QEMU con la fix 0,9 s contro 12,3 s) — attenzione a D156 prima di salvare.
- Pagina di configurazione con l'app 2.0.0 (aprire, aggiungere una foto, salvare) su Android e, se possibile, iPhone.
- Mesi: guardare la data il 1° dicembre, oppure una sonda che stampa `strftime %b` per i 12 mesi. Evento batteria a
  orologio carico; Quick View e layout con LECO sulla 4.47.2; Pebble 2 Duo se disponibile.

## 7. Correzioni

### 7.1 Ai nostri documenti (da fare; il 21/11/2026 solo la nota datata in `apps/galleria/CLAUDE.md`, il rimando in `docs/design/README.md` e le due correzioni a S15 §1 e §7.5 segnate qui sotto)
- S15 §2 e `apps/galleria/CLAUDE.md` (paragrafo «18/10/2026»): le stime «da misurare» ora hanno una prima misura reale
  (§2.3) e l'A/B in QEMU (§2.2); la fix è presente fino alla 4.47.2. S15 §7.3 «nessun PT2 dimostrato su ≥ 4.40» e §2
  «il firmware del nostro PT2 non è noto»: superati (4.47.2 il 20/11).
- S15 §3.6 attribuisce a `666722d6` il passaggio `struct tm` → `pbl_tm`: è solo `d884f2980`; la tabella di S15 §1 rimanda
  per i record da 0 B a «§3.7» (sezione sbagliata); S15 §7.5 («esito della ripresa») non è mai stato compilato. → S15 §1 e §7.5 corretti il 21/11/2026 (rimando a §2, «Rischi residui»; nota datata in §7.5).
- `CLAUDE.md` di radice: «pypkjs la risincronizza dopo pochi s» descrive l'effetto, la causa è che ogni comando del tool
  rimetteva l'ora del PC (corretto in pebble-tool 5.1.0, che non abbiamo); «tetto hard 65.535 B» vale per l'SDK 4.33.1.
- `galleria.md:256` (impostazioni di un telefono che non le ha mai impostate) e `:268` (testo del badge): vedi §4.

### 7.2 Ai rapporti degli agenti (vale questo documento)
- «Il firmware dell'orologio dell'utente non è noto» (`bug_scettico`, revisore dell'emulatore, `bug_campo`): superato
  (4.47.2, misura in §2.3). «Una pausa di 8 s dentro il gestore della scossa» (uno scettico): non è un rilievo, i
  timestamp sono l'ora di arrivo al computer (§3.3 punto 18).
- Firmware minimo di un'app compilata con l'SDK 4.44: vale «≥ 4.44.3 / 4.45.0, non verificato» (critico), non «≈ 4.43.0».
  `411f68ff3` è in v4.44.3/v4.44.4 (e `23e992065` in v4.45.0), non in v4.44.1.
- Le soglie di compattazione «630.458 B / 1.260.998 B» sono un minimo che dipende dai riavvii durante il riempimento.
  L'SDK 4.44 non serve per vedere la fix in emulatore: bastano le immagini QEMU delle release (§2.2).

## 8. Verifica e limiti

- **Rilievi**: 205 grezzi (76 medi/alti, 129 bassi) → 70 voci verificate dagli scettici (17 confermate, 52 ridimensionate,
  1 «non verificabile senza codice», il timbro dell'SDK 4.44; **12 medie, nessuna alta**); 34 nuovi dagli scettici, 7 dal critico.
- **Non letto, per scelta dell'utente**: il codice del firmware fuori da PFS / settings / persist / flash. Dell'app del
  telefono solo gli oggetti dei commit e alcune issue (#429, #454, #471, #495–#497, #507, #514). Sul campo un solo log
  del PT2 con 4.47.2: non provati la sync di una foto sull'orologio, la Quick View, LECO, il 2 Duo, la pagina con l'app 2.0.0.
- **Dove varrebbe una lettura mirata del codice** (critico, `nuovi_critico.md` «da_guardare_nel_codice»):
  1. loader / `app_install_manager`: rifiuto di un `.pbw` timbrato 0x6e su 4.41.x–4.44.2 (4.42.0 compresa), e con quale errore
     (decide il firmware minimo con l'SDK 4.44; alternativa senza codice: un `.pbw` di prova sulle immagini QEMU);
  2. applib persist + `subsys/settings` in 4.45.0–4.47.2: `ENOSPC` diventa sempre `E_OUT_OF_STORAGE`? Un errno grezzo
     (−EIO = −5 = `E_OUT_OF_MEMORY` e −ENXIO = −6 = `E_OUT_OF_STORAGE` in `pebble.h`; Galleria distingue solo
     `E_OUT_OF_STORAGE`, `storage.c:59`/`:72`, e ritenta, `:203`) arriva all'app?
  3. `subsys/pp` e `app_session` (4.46.0): `app_message_inbox_size_maximum()` decide il chunk; su flint mai osservato;
  4. filtro di `tick_timer_service` dopo `4d343cba2`: che cosa riceve un'app `MINUTE_UNIT` all'ora legale;
  5. servizio stationary (Stand-By Mode): valore di serie, condizioni che lo bloccano, evento a `connection_service`;
  6. `getActiveWatchInfo().language` con più language pack (4.42+): ne dipende la lingua automatica (`index.js:368-371`);
  7. «watchface peek fitting» (`e4b7fb7f4`) e «timeline peek squish or shift» (`0283afd8d`): se l'utente può schiacciare
     o spostare una watchface che usa `unobstructed_area` (Quick View, «Ora in basso»);
  8. fuori dal firmware: `WebViewJsRunner.persistLocalStorage` dell'app Android 2.0.0 e dati alla rimozione (#429, #496).
- **Contraddizioni risolte** (critico, oltre a §7.2): revision 110 del microfono confusa con il minor 0x6e, header largo
  per oltre 64 KiB già in v4.39.0; tick allo stesso minuto di un'altra ora: per `MINUTE_UNIT` «nessun cambio» (deduzione);
  errno di `persist_read_data` solo apparente (grezzo in lettura in 4.45.0–4.47.2 secondo il messaggio di `daf3835b7`,
  che su `main` lo corregge; codice non letto, punto 2); Quick View con testo Extra Large alta uguale (`78c9e0af0`).
  **Non risolta**: se l'app 2.0.0 chieda il permesso Health a una watchface legacy solo con «Ask before older apps use
  permissions» (serve una prova). «Syscall» e «heap invariato» valgono per emery/PT2 e i percorsi esercitati il 20/11.

## 9. Fonti e file di lavoro

Tutto sotto `~/galleria-gate/fw-2026-11-20/` (fuori dal repo):
- `BRIEF.md` (brief), `SINTESI.md` (sintesi dell'orchestratore, fonte di questo documento), `chunks/` (13 blocchi), `PebbleOS/`.
- `risultati/`: `bug.md`, `emulatore.md`, `emulatore_RAPPORTO.md`, `verificati.md` (70 voci), `nuovi_critico.md` (34
  nuovi + critico), `fonti.md` (changelog ed ecosistema), `blocchi.md`, `bassi.md` (129); JSON grezzi accanto.
- `work/orologio/` (`ping_01.log`, `run_fw4472_01.log`); `work/emu_esperimento/` (`RAPPORTO.md`, immagini, sonda
  `persistprobe`, `scripts/run_fw.sh`); `work/bug_integrita/` (diff di PFS/settings/persist fra v4.41.2, v4.47.2 e `main`,
  `harness/RUN.txt`); `work/changelog_ufficiale/` (Notion e app al 20/11, confronto con il 18/10); `work/ecosistema/`
  (cataloghi dei pack in `lang/`, SDK 4.44 in `sdk444/`).
- Log prima della fix (fw 4.36.2): `~/galleria-archivio-2026-09-17/logs-s8-persist/` (`run_s8_05.log`, `run_s8_06.log`,
  `run_s8_07_baseline.log`, `run_s8_09_new.log`, `run_s8_10_fresh.log`) e `~/galleria-gate/s14/phone/run_s14_and_02.log`.
