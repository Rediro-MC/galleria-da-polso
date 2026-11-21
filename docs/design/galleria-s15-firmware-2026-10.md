# S15-analisi — Firmware PebbleOS 4.37 → 4.41.2 (+ `main`), verifica della fix della issue #2106, numero di foto

> **Stato: analisi, 18/10/2026.** Nessuna riga di codice cambiata. Risponde a tre domande dell'utente: (Q1) che cosa è
> cambiato nei firmware di Pebble Time 2 e Pebble 2 Duo che tocca Galleria; (Q2) la nostra issue
> [coredevices/PebbleOS#2106](https://github.com/coredevices/PebbleOS/issues/2106) è stata risolta davvero, e come;
> (Q3) possiamo alzare il numero di foto (oggi 12). Le decisioni D142–D154 in §6 sono **proposte**, non prese.
> Il documento che vale per il persist resta `galleria.md` §4; qui ci sono i fatti nuovi del firmware e il piano.

## 0. Metodo

- **Clone parziale** di `coredevices/PebbleOS` in `~/galleria-gate/fw-2026-10-18/PebbleOS` (HEAD `origin/main` `6e85f0be`
  del 17/10/2026, `--filter=blob:none`), tag da v4.36.2 a v4.41.2 e i rami di release; brief per gli agenti in
  `~/galleria-gate/fw-2026-10-18/BRIEF.md`, file di lavoro in `~/galleria-gate/fw-2026-10-18/work/<agente>/` (fuori repo).
- **Workflow** `galleria-fw-2026-10-18` (tutti i sub-agenti su **Opus 5.5** per richiesta esplicita dell'utente di questa
  sessione, orchestrazione e sintesi **Fable**): 20 sweep dei commit per range × area (1.247 commit fra v4.36.2 e
  `origin/main`, letti con `--stat`, i diff dove toccavano Galleria), un agente per changelog/rollout, uno per la mappa dei
  dispositivi, 6 lenti (fix sul campo, fix nel codice/sicurezza, costi dopo la fix, vincoli orologio, vincoli telefono,
  prodotto e processo), 2 scettici per lente, 2 verificatori per ogni finding medio/alto, un critico di completezza.
  Il primo giro è caduto a metà (48 agenti su 75 — 77 pianificati in tutto, §7 — per un errore transitorio del
  servizio, HTTP 403; gli sweep, il changelog, i dispositivi e 5 lenti su 6 erano già finiti); ripreso con
  `resumeFromRunId` (i 27 risultati dalla cache, gli altri rieseguiti). Esito della verifica in §7.
- Verifiche fatte a mano dall'orchestratore: `git merge-base --is-ancestor` del fix sui tag; `git status` del repo
  invariato dopo i 75 agenti; lettura di `pfs_seek`, `settings_raw_iter.c`, `settings_file_get` e `persist_read_data`
  a v4.39.0 per la correzione di §5.1.

## 1. Le release e che cosa contengono

Tutte le release GitHub hanno il corpo vuoto: le note ufficiali stanno nel changelog Notion di Core Devices
(`ndocs.repebble.com/pebbleos-changelog`), che ha **una voce cumulativa per 4.38.4** (29/09) e **una per 4.41.1**
(«Oct 12, 2026», modificata il 14/10) con la riga **«Apps with a lot of saved data open faster.»**. Le versioni
4.37.0, 4.38.0–4.38.3, 4.39.0, 4.40.0, 4.41.0 e 4.41.2 non hanno note proprie. L'OTA ai dispositivi Core passa da
`dash.repebble.com` per numero di serie e traccia dell'account (internal/beta/pubblica): **da fuori non si vede quale
versione sia distribuita a chi**. Indizi pubblici: utenti su 4.38.4 fino al 16/10, un contributor su 4.41.1 il 15/10.

| Tag | Data | Fix #2106 (`477499b3`) | Per Galleria (dettaglio in §3) |
|---|---|---|---|
| v4.36.2 | 26/08 | no | l'ultima versione vista sul nostro PT2 (20/09/2026) |
| v4.37.0 | 07/09 | no | kernel nativo al posto di FreeRTOS; **syscall 10× più lente sul PT2** (solo 4.37.0); su Pebble 2 Duo guardia dello stack spenta e lingue integrate tolte |
| v4.38.0 | 21/09 | no | lingue integrate tolte anche dal PT2; syscall su stack dedicato anche su flint; screenshot reali con colori giusti; via lo «schermo grigio» dopo un modale |
| v4.38.1–4.38.4 | 21–29/09 | no | `preferred_content_size()` legge la chiave nuova «systemTextSize» (4.38.1); launcher aperto da una watchface dello store non riavvia più il 2 Duo (4.38.4); overflow dello stack = chiusura dell'app, non riavvio |
| v4.39.0 | 05/10 | **no** (21 commit prima) | tick del kernel una volta al minuto con `MINUTE_UNIT` (batteria); **task watchdog che può riavviare l'orologio durante una sync lunga** (solo 4.39.0); SDK minor del firmware 0x6a → 0x6b; CRC in hardware sul PT2 |
| **v4.40.0** | 07/10 | **sì** | **la fix**; `did_change` perso della Quick View non riavvia più; **`%b` con contesto «MonthAbbr»: mesi inglesi con i pack it/fr/es/pt** (§3.4, **confermato alle fonti in §7.2**); shake con asse e direzione veri; watchdog corretto |
| v4.41.0 | 12/10 | sì | GCC 15.2 + picolibc «per dimensione» (memcpy byte a byte); worker rotti (non ci riguarda); BT: discovery che non resta più incastrata |
| v4.41.1 | 14/10 | sì | hotfix dei worker; è la versione nel changelog pubblico |
| **v4.41.2** | 16/10 | sì | «Latest» su GitHub: revert di tre modifiche alle notifiche, righe dei menu di Obelix; **niente che tocchi Galleria** |
| `origin/main` | 17/10 | sì | 244 commit non rilasciati: syscall con argomenti controllati (`PBL_SYSCALL`), allowlist degli eventi, accelerometro/I2C/PMIC sul «device model», record persist a lunghezza zero (§2, «Rischi residui») |

Linee senza fix: `v4.38-branch` (4.38.1–4.38.4), `4.36-branch`, `v4.33-branch` (l'emulatore dell'SDK 4.33.1 gira il
firmware **v4.33.2**, non 4.33.1), e le linee di fabbrica `v4.27`, `v4.30`, `v4.9.142` (SDK minor 0x66/0x58: Galleria,
timbrata 0x6a, lì non gira comunque). Le immagini QEMU (`qemu_emery`/`qemu_flint`, anche `sdkshell_*`) sono pubblicate
**in ogni release da v4.34.0 a v4.41.2** (nessuna 4.33.x; la prima stesura di questa riga diceva «da v4.38.4»: corretta dallo scettico «sul campo», §7.3), non solo in 4.39/4.40 come diceva il brief.

## 2. Q2 — La issue #2106 è risolta? Sì, nel modo che la nostra issue indicava come alternativa sicura

**Chiusura.** `state: closed`, `state_reason: completed`, 2026-10-06T09:39:50Z, chiusa in automatico dal «Fixes #2106»
della **PR #2289** «services/filesystem/pfs: walk forward from the current page on seek» (autore `gmarull`, Gerard
Marull-Paretas, co-autore «Claude Opus 5.5 (1M context)»; aperta 09:28:10Z, fusa 09:39:49Z dallo stesso autore, 0
review, 0 commenti, CI verde con unit test e test di integrazione in QEMU, nessuna misura su hardware). Zero commenti
sulla issue. Nessun backport sui rami 4.38/4.36/4.33 (job «backport» della PR `SKIPPED`).

**Che cosa fa il commit `477499b3`** (`fw/services/filesystem/pfs.c`): `File` ha un campo nuovo `curr_vpg` (indice
*virtuale* della pagina corrente nella catena del file: 0 alla creazione, all'apertura e quando il descrittore esce dalla
cache; +1 a ogni cambio pagina in `pfs_read`/`pfs_write`; `curr_page = INVALID_PAGE` se `get_next_page` fallisce).
`pfs_seek()` **non invalida più** `curr_page`. `scan_to_offset()` calcola `target_vpg = offset / 4.068` e, se
`curr_vpg <= target_vpg`, **cammina in avanti dalla pagina corrente**; altrimenti riparte da `start_page` (o dalla page
cache, che i settings file continuano a **non** usare). Una passata dell'iteratore dei record scende così da
O(record × pagine) a O(record + pagine) letture flash. È esattamente la seconda via del paragrafo «What we are explicitly
not proposing» della nostra issue («a seek that walks forward from a still-valid `curr_page` … never a stale pointer»):
il timore annotato in `PIANO.md` §7 («conservare `curr_page` corromperebbe il file system») riguardava la versione
ingenua col puntatore stantio, non questa.

**Le nostre quattro proposte** (page cache all'apertura, una passata invece di due, compattazione a rapporto fuori dal
percorso critico, API per azzerare il proprio file persist) **non sono state implementate**: restano le 2 passate
all'apertura (`bootup_check` + `compute_stats`), la ricerca lineare per ogni chiave nuova o assente, la compattazione
solo quando `used + dead + rec > max_space_total` (630.458 B al gradino da 512 KiB, 1.260.998 B a 1 MiB), la quota da
1 MiB con partenza a 4 KiB, `PERSIST_DATA_MAX_LENGTH` 256. Dopo il fix, `pfs.c` ha avuto solo refactoring treewide
(C23, `nullptr`, include): da v4.39.0 a v4.41.2 il percorso persist differisce **per quel solo commit**.

**Numeri dichiarati dalla PR** (test con contatore di letture flash e QEMU emery, file growable 1 MiB/4 KiB, valori
da 256 B): 2.000 seek+read su 32 pagine 32.486 → 2.033 letture; apertura di un file da 400 record 10.989 → 859; chiave
assente 5.494 → 429; apertura con 1.600 record (630 KB) 156–172 → 8–9 ms; chiave assente 78–87 → 4–11 ms; 800 chiavi
nuove 6.141 → 1.211 ms. La PR stessa avverte: «QEMU flash reads are much cheaper than on hardware … the ratio is what
matters».

**Che cosa aspettarsi sul PT2** (lente «costi», simulatore che segue chiamata per chiamata `pfs.c` + `settings_*` +
le sequenze di Galleria; riproduce esattamente i tre conteggi dei test della PR e, calibrato sui nostri 14 numeri di S8
su fw 4.36.2, dà **4,7 µs per lettura flash**; i valori «dopo» dipendono da un costo di CPU per passo ipotizzato 2 µs,
±30 %: **sono stime, da misurare**):

| emery, foto nell'album | 12 | 16 | 20 | 24 |
|---|---|---|---|---|
| Avvio persist (apertura + manifest), prima → dopo | 1,23 s → 34 ms | 2,20 s → 46 ms | 3,39 s → 57 ms | 4,89 s → 68 ms |
| Foto in rotazione (134 chunk adiacenti) | 79 → 15 ms | 102 → 15 | 124 → 15 | 148 → 15 |
| Sync dell'ultima foto, lato orologio | 52 s → 2,0 s | 94 → 2,5 | 146 → 3,0 | 212 → 3,6 |
| Riempimento completo, lato orologio | 4 min → 26 s | 9 min → 35 s | 18 min → 57 s | 30 min → 71 s |
| Compattazione del file | 4,9 → 3,6 s | 7,0 → 4,8 | 9,4 → 6,0 | 12,1 → 7,2 |

Il file gonfio del 04/09 (2.160 record, prima chiamata persist misurata 2.140–2.160 ms, riprodotta a 2.188) aprirebbe in
**~46 ms**: l'avviso «si avvia lentamente» (soglia 400 + 100·n ms) e la cura «rimuovi e reinstalla» su fw ≥ 4.40 non
servono più per la velocità (i record morti continuano a occupare spazio e ad avvicinare le compattazioni). La
compattazione resta cara perché il fix accelera solo le letture, non le ~3.800 scritture e la programmazione della NOR.

**Rischi residui del fix.** Fusa senza approvazioni registrate su GitHub e senza misure su hardware dichiarate nella PR:
se il nuovo `scan_to_offset` sbagliasse pagina, qualunque errore di `pfs_read`/`pfs_seek` dentro l'iteratore porta a `fatal_logic_error` (`settings_raw_iter.c`),
cioè **file persist dell'app cancellato e riavvio** (album perso). Dalle 13 issue PebbleOS e 12 di `mobileapp` aperte
dal 01/10 nessuna riguarda persist/pfs/settings, ma le segnalazioni degli utenti passano dall'app, non da GitHub. Su
`main`, dopo la 4.41.2: `3e30c163` (PR #2457) mette una guardia su letture/scritture di record da 0 B (fino alla 4.41.2
una `persist_read_data(k, buf, 0)` su una chiave esistente cancella il file persist e riavvia: Galleria rifiuta sempre le
lunghezze zero, `storage.c:420/438`, e va tenuto così); `ccd99882` + PR #2435 portano le syscall persist su `PBL_SYSCALL`
con gli stessi controlli dei buffer (le chiamate di Galleria passano). La migrazione dei CRC della 4.39 (unità hardware
sul PT2 per buffer ≥ 32 B; CRC-8 delle chiavi e header PFS restano in software) è bit-identica su 20.000 casi di prova:
i file persist scritti da 4.36/4.38 restano leggibili.

**È già sui polsi?** Il changelog pubblico attribuisce la riga «Apps with a lot of saved data open faster» alla 4.41.1;
per il nostro PT2 (4.36.2 il 20/09) non lo sappiamo: va letto in Impostazioni → Sistema → Informazioni, nell'app
Core Devices, con `pebble ping --phone <IP> -vvv | grep -i watchversion` o dalla riga `watch: fw X.Y.Z` dei log.

## 3. Q1 — Che cosa cambia per Galleria, per release

Confermato a priori dagli sweep: in nessun range cambiano `PERSIST_DATA_MAX_LENGTH` (256), la quota persist (1 MiB),
la RAM delle app (segmento 135.168 B emery / 67.584 B flint, stack 4/2 KiB), i limiti AppMessage, le API
dell'SDK (`exported_symbols.json` revision 109 da v4.32.0 a `main`; nessun SDK pubblicato dopo 4.33.1). Galleria 1.0.0
(timbrata SDK 5.0x6a) gira identica su tutte le release ≥ 4.32 e non va ricompilata.

### 3.1 v4.37.0 — kernel nativo, regressioni temporanee
- **Kernel nativo PebbleOS al posto di FreeRTOS** (serie `06d0e5db…17e5626c`): tutto ciò che Galleria fa (tick, AppMessage,
  persist, timer, tap) gira su uno scheduler nuovo; nessuna API cambia. **Tutte le nostre misure di campo sono su 4.36.2
  (FreeRTOS)**: qualunque confronto va rifatto sul firmware attuale.
- `f01149f5`: su obelix ogni ritorno da syscall scandiva i 4 KiB di stack (38 µs invece di 3,7 µs per syscall; corretto da
  `573de68c` in 4.38.0). Per Galleria qualche ms in più per foto letta/ridisegno: misure prese su 4.37.0 sarebbero gonfiate.
- Pebble 2 Duo (ARMv7-M): guardia MPU dello stack dell'app spenta (`2c1b41ba`, corretto da `42159dc8` in 4.38.0) → un
  overflow non dava fault ma corruzione silenziosa; e le syscall giravano ancora sui 2 KiB dell'app (fino alla 4.37.x).
  **Sul 2 Duo la versione minima sensata è la 4.38.0.**
- `42b87b43`: sul 2 Duo le 8 lingue integrate escono dal firmware (vedi 3.2).
- Rischio residuo da 4.37 a oggi (ipotesi dal codice, mai osservato): con il kernel nativo un'attesa bloccata interrotta
  dalla chiusura forzata (deinit > 3 s) ritorna `-EINTR` e i lock di flash/PFS non controllano il ritorno → possibile
  assert. Galleria superava i 3 s solo nei messaggi di sync su file grande senza fix; con 4.40+ gli handler restano corti
  **tranne due casi** (scettico «prodotto/mancanze», §7.3): la crescita del file a 1 MiB (18ª foto, 7–16 s stimati) e le
  compattazioni (~6 s a 20 foto). Una sola syscall persist lunga tiene il task dell'app in modo privilegiato: se nel frattempo
  si esce dal quadrante (Select, Su/Giù), dopo 3 s + 3 s il process manager fa `PBL_CROAK("task stuck inside privileged
  code!")` → riavvio (`process_manager.c:87-95, :421` a v4.41.2, stesso codice dalla 4.36.2); il task watchdog invece non
  c'entra, la riscrittura lo sospende per 60 s (`settings_file.c:232`). Finestra = durata della syscall − 3 s: oggi a 12 foto
  0,6 s con fix (1,9 s senza) ogni ~5,6 sostituzioni; a 20 foto ~3 s ogni ~15 e 4–13 s alla 18ª. Criterio C11 in §6.
- «Text Size» passa da Settings → Notifications a Settings → Display: il runbook S8 (`galleria-s8-runbook-android.md`,
  passo 7 e card) e `PIANO.md` §7 dicono ancora Notifications, vero solo fino alla 4.36.2.

### 3.2 v4.38.x — lingue, Text Size, stabilità del 2 Duo
- **`90dc8ead`: lingue integrate tolte da tutti gli orologi** (PT2 compreso). Restano «English» e il language pack
  installato dal telefono («Custom»). Chi aveva l'italiano *integrato* e nessun pack, dopo l'aggiornamento ha l'orologio
  in inglese: con la lingua **automatica** (default) Galleria mostra «Sat 18 Oct», «6,532» e la pagina in inglese. Non è un
  bug di Galleria (segue il sistema); rimedi: installare il pack dal telefono (l'app 1.15 «Load published language packs
  with legacy fallbacks») o scegliere la lingua in «Lingua (pagina e data)» (tabelle proprie di `datefmt.c`). Da scrivere in
  FAQ/README.
- **`87a24379`/`cd76e1d2` (4.38.1)**: `preferred_content_size()` legge la nuova preferenza «systemTextSize» (default della
  piattaforma) e non più «textStyle»: chi aveva «Larger» impostato dalle Notifiche vedeva Galleria in ExtraLarge fino alla
  4.38.0 e **torna al layout normale** finché non imposta Display → Text Size. Dalla 4.39.0 il telefono può sincronizzarla.
- `2a222a1a` (4.38.0): su flint le syscall girano su uno stack dedicato con guardia → i 2 KiB della regola 5 restano tutti
  all'app; un overflow chiude solo Galleria. `4dd31d4e` (4.38.4): aprire il launcher da una watchface dello store non
  riavvia più il 2 Duo (prima: HardFault «ogni volta», attribuibile dagli utenti alla watchface).
- `185551cc`: gli screenshot `pebble screenshot --phone` dal PT2 non hanno più righe dai colori falsi se presi durante un
  aggiornamento del display (i nostri screenshot reali sono tutti su 4.36.2: artefatti possibili, non del vetro).
  `72c4944a`: via il «flash grigio» di ~400 ms tornando a Galleria da una notifica sul PT2.
- SDK nel repo: `e432fa9b`/`fa2f8baf` correggono dipendenze di build (messageKeys, resource ball) che **l'SDK 4.33.1 ha
  ancora**: `pebble clean` dopo ogni modifica a messageKeys o risorse in `package.json`.

### 3.3 v4.39.0 — batteria, un rischio di riavvio, SDK minor 0x6b
- **`0ecf7a16` + `2d421578`**: il kernel pubblica il tick ogni secondo solo se un task chiede `SECOND_UNIT`; con
  `MINUTE_UNIT` (Galleria) l'orologio dorme fra un minuto e l'altro (Core Devices: 137,1 → 108,1 µA a riposo con TicToc;
  `5be4f3a2` porta a 102,3 µA). **La prova batteria O7 va fatta su ≥ 4.39, e mai confrontata con numeri di 4.36.**
  Effetti collaterali: dopo uno spostamento dell'ora il tick del minuto può arrivare fino a ~60 s in ritardo, una volta
  (rompe `emu-set-time` + screenshot immediato sulle immagini QEMU ≥ 4.39); ipotesi non verificata: una correzione RC10K
  all'indietro proprio al cambio di minuto può far saltare un tick `MINUTE_UNIT` sul PT2 (si vedrebbe come minuto
  mostrato in ritardo).
- **`71f4cfd2` (solo 4.39.0)**: task watchdog nuovo con controllo ogni 10 s sul PT2; il throttling dell'app non faceva in
  tempo e **un'app che affama KernelBG per > 6 s faceva riavviare l'orologio**. Un PHOTO_DATA di Galleria su file grande
  senza fix durava 6–13 s: rischio reale per chi è rimasto sulla 4.39.0 (due giorni «Latest»). Corretto da `a8772bc5` in
  4.40.0.
- `ab3d69ab`: dimensioni dell'app a 24 bit e **SDK minor 0x6a → 0x6b**: un'app compilata con un SDK futuro non gira su
  ≤ 4.38.4; il minor resta 0x6b anche in 4.40/4.41, quindi **nessun SDK può «richiedere» la fix**: il gate va fatto a
  runtime (§4.2). `e663a0fb`: i falsi contatti del touch non tengono più accesa la retroilluminazione (~27 % delle ore
  di flotta su 4.33–4.36, 3,7 %/h): altra ragione per rifare le misure di batteria. `b794f76f`: Impostazioni e selettore
  dei quadranti tornano al quadrante dopo 60 s → Galleria viene rilanciata più spesso (ogni rientro = apertura persist).
- CRC in hardware sul PT2 (`37d0a9aa`): ~10 ms in meno a ogni avvio (ricalcolo del CRC del pacchetto risorse da 176.668 B).

### 3.4 v4.40.0 — la fix e due cose da sapere
- **`477499b3`**: §2.
- **`3fa5ca7e` — rischio alto per la data automatica** (confidenza 0,85 dello sweep; **confermato da Fable alle fonti la sera
  del 18/10, §7.2**: `i18n_get` fa una sola ricerca e i cataloghi it/fr/es/pt al 18/10 non hanno le voci MonthAbbr): `strftime
  %b` cerca nel pack le chiavi con contesto «MonthAbbr» e, se mancano, **ritorna l'inglese**. Nei pack pubblicati il
  14/10/2026 (`coredevices/pebbleos-translations`, letti i `.mo` dentro i `.pbl`) **it_IT, fr_FR, pt_PT non hanno le
  chiavi nuove, es_ES non ha né le vecchie né le nuove, de_DE ha solo le nuove**. Con lingua automatica su 4.40+ un PT2
  con il pack italiano mostra «Dom 18 Oct» invece di «Dom 18 Ott» (8 mesi su 12 cambiano; fr 1, pt 7; es inglese con
  qualunque firmware; de giusto solo da 4.40). Con la lingua forzata (`datefmt.c`) non cambia nulla. Opportunità: in
  automatico, per i 6 locali noti, usare il mese di `datefmt` quando `strftime` ritorna l'abbreviazione inglese; oppure
  far aggiungere le 12 stringhe MonthAbbr ai pack su translate.repebble.com (post pubblico: conferma + disclosure AI).
- `574ae051`: un `did_change` dell'area non ostruita perso (coda da 32 eventi piena mentre l'app è lenta, p.es. in sync)
  non fa più riavviare l'orologio alla WillChange successiva; Galleria regge il `did_change` in ritardo
  (`ui_time_unobstructed_changed` è idempotente).
- `8e2db2eb`/`46ce67dc`: lo shake riporta asse e direzione veri (prima sempre `AXIS_Z`, 0): Galleria li ignora; un gesto
  «foto precedente» basato sul segno sarebbe possibile solo con fw ≥ 4.40 e andrebbe protetto dal gate.
- `7f4a516b`, `16a80fc4`: niente più reset con raffiche di notifiche/AMS (iPhone + musica) né premendo Su/Giù con un
  quick launch verso un'app non installata (ogni reset riavvia Galleria: apertura persist, shake azzerato).
- `44f72f0d`: la Quick View segue il Text Size dell'utente nel testo, non nell'altezza (59/51 px): i nostri numeri valgono.

### 3.5 v4.41.0–4.41.2 — toolchain, BT, nulla sul persist
- **`0150156d` (4.41.0)**: firmware compilato con GCC 15.2 e picolibc «per dimensione»: `memcpy`/`memset`/`memmove`/`strlen`
  copiano **un byte alla volta** (verificato con `objdump` sugli ELF pubblicati: memcpy da 236 a 26 B). Sul PT2 ogni
  lettura flash è un `memcpy` dalla NOR mappata: +0,6–0,8 ms per foto letta/azzerata, +0,1–0,4 ms sull'apertura già
  corretta. Trascurabile per Galleria, ma **i tempi fra 4.40.0 e 4.41.x mescolano fix PFS e cambio di libc**: per isolare la
  fix confrontare 4.39.0 con 4.40.0, o metterlo in conto.
- `fc8ba81c`/`8b1ca7f4`: struct dell'applib non più packed con padding compensato: heap delle app invariato (è il segmento
  fisso); effetto collaterale: **nessun worker partiva in 4.41.0** (FIRM-4571, corretto in 4.41.1; Galleria non ha worker).
- `f89909b4`/`f6de4801`: una discovery GATT che non parte (buffer esauriti da uno streaming del telefono, cioè proprio una
  sync a ridosso della riconnessione) non lascia più incastrata la coda fino al riavvio; use-after-free spegnendo il BT.
  `149fe3b6`: un telefono senza bond non può più avviare l'abbinamento se l'orologio non è «pairable» → **nel gate «un
  orologio, due telefoni» (D134) se l'iPhone ha perso il bond bisogna aprire Impostazioni → Bluetooth sull'orologio**.
- `8bbd9f84`: sul PT2 un lettore dell'RTC (anche `time()` dell'app) che prelazionava il setter durante la sync dell'ora
  poteva bloccare l'orologio ~30 s fino al watchdog hardware; `81c5c994`: il modale «Ping» non si accumula più (**dopo
  `pebble ping` premere Indietro: il modale copre Galleria e le toglie il focus**, mai annotato nei runbook).
- 4.41.2: tre revert sulle notifiche e righe dei menu di Obelix a 50 px: nessun effetto su Galleria.
- Immagini QEMU 4.39.0/4.40.0 hanno un blocco QEMU-only sugli erase (`5d2ba40c`, corretto in 4.41.0): per prove in emulatore
  usare le 4.41.x (`pebble wipe` fra una campagna e l'altra).

### 3.6 `origin/main` (non rilasciato, 244 commit)
- **`c44a24c3` + PR #2435 (15–16/10)**: tutta l'interfaccia syscall riscritta con `PBL_SYSCALL` (tipi degli argomenti,
  buffer controllati, stringhe terminate, ≤ 128 timer per processo; **un argomento che fallisce il controllo uccide
  l'app**); `fc210226`: allowlist dei 21 tipi di evento sottoscrivibili (tick, shake, BT, focus, unobstructed, health,
  batteria, outbox sent: quelli di Galleria ci sono); `c7e7d908`: inbox AppMessage legata al task App. Le chiamate di
  Galleria sono state controllate una per una e passano; resta il rischio di regressione di una riscrittura di due giorni
  → **smoke test sull'orologio alla prima release che la contiene** (avvio, una foto in sync, shake, Quick View, log «Rejecting
  subscription»/«syscall_failed»).
- `5cc815ed`/`ba4d09eb`/`c81722f4`: accelerometro, I2C e PMIC nPM1300 sul «device model» (~1.400 righe l'uno): soglie
  dello shake e lettura della batteria invariate sulla carta; `emu-tap` non passa dal driver → shake e % batteria da
  riprovare sul polso. `a30b9d06`: su flint la cache istruzioni resta accesa durante il sleep (CRC32 e snprintf più
  rapidi). `498650bf`: slot di estensione dei font LECO nei pack (con i pack attuali nulla cambia; da ricontrollare se
  uscissero pack con LECO più alti). `5e3a3b8d`: tabella degli offset dei glifi letta oltre la fine (Galleria non espone i
  codepoint mancanti). `d884f298`/`666722d6`: `struct tm` → `pbl_tm` solo nel firmware, SDK invariato (revision 109).

### 3.7 Che cosa NON è cambiato (verificato in ogni range)
Persist e PFS (fuori dal fix), AppMessage e `dict_calc_buffer_size` (ABI invariato), area non ostruita e altezza della
Quick View, `accel_tap_service`, `health_service_sum_today`, `battery_state`/`connection_service`, font Gothic/LECO nei
glifi usati da Galleria, `applib_malloc.json` per gli oggetti di Galleria, defconfig di obelix e asterix.

## 4. Q3 — Alzare il numero di foto: sì, da 12 a 20, dietro un gate sul firmware; il vincolo che lega è il telefono

### 4.1 Vincoli, uno per uno

| Vincolo | Oggi (12) | 16 | 20 | 24 | Fonte |
|---|---|---|---|---|---|
| Manifest in una chiave da 256 B (`GalManifest` = 30 + 17·N) | 234 B | 302 ✗ | 370 ✗ | 438 ✗ | `gal_types.h`; `PERSIST_DATA_MAX_LENGTH` 256 anche su `main` |
| Schema 3 con `GalSlotMeta` da 10 B (`state, format, crc32, photo_id`; 30 + 11·N) | — | 206 | **250 ✓** | 294 ✗ | lente orologio, `sizeof` con arm-gcc |
| Spazio vivo su emery (35.808 B/foto reali) e quota al 75 % di 1 MiB (786.375 B) | 41 % | 55 % | **68 %** | **82 % ✗** (NO_SPACE dalla 22ª) | `sync_proto.c:95-104`; massimo 21 foto |
| Gradino del file persist | 512 KiB, ~5,6 sostituzioni fra due compattazioni | 512 KiB pieno al 91 %: **una compattazione ogni ~1,6 sostituzioni** | cresce a 1 MiB alla 18ª foto (riscrittura una tantum di ~630 KB), poi ~15 sostituzioni | 1 MiB, ~11 | `settings_file.c:39,516-529` |
| Maschere `uint16_t seen/skip_mask` | ok | ok | **uint32** | uint32 | `rotation.c`, `sync_proto.c`, `model.c` |
| `ROT_SHAKE_MOD` = mcm(1..N) | 27.720 | 720.720 | **232.792.560 (u32)** | 5,35·10⁹ ✗ (non entra in 32 bit) | `rotation.h`, `test_rotation.c:995` |
| HELLO.SLOTS (5 B/slot) e outbox esatta | 60 B / 119 B | 80 / 139 | **100 / 159 (+ CAP u8 = 167)** | 120 / 179 | `sync.c:466-476`; minimo garantito 636 B |
| ALBUM_ORDER | esattamente 12 B | da accettare 12..N con riempimento 0xFF | idem | idem | `sync_proto.c:303` |
| URL `data:` della config page su emery, miniature vere (Android/Firefox: 1,06–2,16 k car. su 19 foto) / caso peggiore | 221–230 k / 293 k | 230–242 k / 326 k | **239–254 k / 359 k** | 248–265 k / 392 k | moduli veri (`mkurl.js`; rifatti in modo indipendente dallo scettico con `sk_url.js`, stessi numeri); album vuoto oggi 194.693 (emery) / 171.027 (flint), 194.241 / 170.575 senza snapshot dell'HELLO; costo fisso ≈ 103 B per foto |
| URL su emery con le **miniature dell'iPhone** (3.370–3.850 car. sulle 2 foto del 06/09: effetto WebKit **non confermato**) | 250,6–258,3 k | — | **288–301 k** | — | `matrix.jsonl` della lente telefono; +37,6–42,7 k da 12 a 20: con un tetto WKWebView di 300 k, 20 sarebbe al bordo (19–22 foto) |
| Telefoni: massimo URL aperto | Android **209.247** (S14, 19/09, 5 foto, 6 aperture: `run_s14_and_02.log:204`; 206.331 era il valore con 4 foto); iPhone **138.249** (06/09, pagina della 0.2.0 in percent-encoding: la forma base64 di oggi **non è mai stata aperta** su iPhone) | | | | tetto Chromium 2 MiB; WKWebView non noto |
| `localStorage` del telefono (~47 k car. per foto emery) | 0,6 M | 0,8 M | 0,95–1,04 M | 1,14–1,24 M | provato fino a **12 foto su Android** (S8, 30/08: 0,57 M car., riletto da un runtime nuovo) e 2 su iPhone, mai oltre; su Android ogni `setItem` riscrive per intero le SharedPreferences (~1,2 MB a 24 foto); avviso iOS a 4 MiB |
| Ritorno della pagina per Salva | 900 KB Android / 200 KB iOS (non 150: quello era uno stato del gate); una foto nuova ≈ 47,8 k car. | | Android 18–19 foto per Salva (1 Salva da 12 a 20, 2 da zero); iPhone **4** per Salva (3 solo con miniature al tetto): 2–3 da 12 a 20, 5–7 da zero | | `index.js:525`, `page_core.js:229-234`; ⚠️ il ritorno su Android oltre **235.343** car. non è mai stato provato (passo 5d di S8 mai fatto) e con N > 12 il tetto di 900 KB ammette lotti da ~930 k |
| RAM | statico 29.300/29.188 B | | **≈ +78 B bss, −48 B heap** | | `arm-none-eabi-nm` sull'ELF |
| Flint | file 38 KB, già sul bordo del gradino da 32 KiB (0 sostituzioni di margine) | 51 KB | 64 KB (6 % della quota) | 77 KB | il fix pesa poco; il gate sul firmware non serve tecnicamente |

**16 è il numero peggiore** fra 12, 16, 20 e 24 (17 sarebbe ancora peggio: ~0,6 sostituzioni di margine): resta nel gradino da 512 KiB pieno al 91 % e il firmware riscriverebbe tutto il file
(~0,57 MB, 3,3–7,6 s anche con il fix, dentro un handler di AppMessage) ogni 1–2 sostituzioni. **24 è escluso** senza
eccezioni alla regola 8 (≤ 75 % della quota), al record da 256 B e allo shake. **20** sta sotto il 75 %, entra in un
record unico da 250 B, cresce una volta a 1 MiB (alla 18ª foto: ~4.700 record riscritti in 1–2 messaggi — con ogni probabilità in **due** riscritture: prima la compattazione dello spazio morto lasciato dalle sostituzioni, poi la crescita vera ~80 chunk dopo —, **7–16 s con il
fix, 26–35 s senza**, stima) e poi regge ~15 sostituzioni fra due compattazioni. In alternativa ≤ 15 (nessuna crescita,
≥ 2 sostituzioni di margine).

### 4.2 Perché serve un gate sul firmware (su emery)
Sotto la 4.40 i costi crescono col **quadrato** del file: con 20 foto avvio ~3,2–3,4 s su file pulito (6,6–9,8 s gonfio),
~146 s per sincronizzare la 20ª foto, ~17–18 min per riempire l'album; e sulla 4.39.0 i messaggi lunghi rischiano il
riavvio da watchdog (§3.3). Il gate non può essere statico: l'SDK timbra solo il minor (0x6a; un SDK a 0x6b ammetterebbe
anche la 4.39.0 senza fix e bloccherebbe del tutto l'app sui firmware vecchi). Quindi **a runtime**:
`watch_info_get_firmware_version()` (già chiamata in `main.c:83`), regola pura `cap = (fmt == RAW1 || (major, minor) ≥
(4, 40)) ? 20 : 12`, applicata in `prv_quota_ok` (NO_SPACE al PHOTO_BEGIN, prima di qualsiasi dato; NO_SPACE è già
`PERMANENT` nel PKJS), annunciata al telefono con **CAP u8** nell'HELLO (18ª messageKey, poi `pebble clean`), SLOTS resta
lungo 20 × 5 così gli slot oltre il tetto non spariscono dal telefono se il firmware torna indietro. Nightly fra il fix e
v4.40.0 si presentano come 4.39.0: falso negativo innocuo. Per l'emulatore (fw 4.33.2) un `GALLERIA_DEBUG_CAP`.
Lato telefono `Pebble.getActiveWatchInfo().firmware` (major, minor, patch) esiste nell'app Core Devices: basta per il
messaggio «aggiorna PebbleOS per arrivare a 20», ma la capienza la decide l'orologio.

**Quattro vincoli aggiunti dagli scettici (18/10 sera, §7.3).** (1) **Il firmware può tornare indietro**: l'app Core Devices
esegue i downgrade proposti dal server (`is_downgrade` → `canDowngrade`, `EngDashOta.kt:56`) e il sideload di un `.pbz`
(`FirmwareUpdater.kt`, riavvio in PRF sul PT2 dual-slot); il file persist sopravvive (formato invariato: `SETTINGS_FILE_VERSION`
1, `PFS_VERS` 1, cancellato solo da `APP_REMOVED`) → il gate va **rivalutato a ogni avvio e a ogni HELLO**, e lo stato «più
foto della capienza» (slot 12–19 validi su fw < 4.40) va **progettato** (D152): ruotarli senza scrivere chiavi nuove, testi
della pagina con n > tetto, soglia D27 che con 20 slot validi diventerebbe 2,4 s e scatterebbe su un file sano; la cura
«rimuovi e reinstalla» lì farebbe tornare solo 12 foto. (2) **Versioni miste**: un PKJS 1.0.0 (secondo telefono, D134)
davanti a un orologio a 20 slot manda un ORDER da 12 B e pianifica solo fino allo slot 11 (simulato in node dallo scettico):
l'orologio deve **fondere** un ORDER più corto (accodare gli slot VALID non elencati, come già `storage_commit_slot`), non
respingerlo; `SYNC_PROTO_VERSION` resta 1 e la versione `v = 1` dell'album JSON resta 1 (un PKJS 1.0.0 con `d.v ≠ 1`
cancellerebbe l'intero album del telefono, `album.js:200-204`) — D151. (3) **Per piattaforma**: su flint (file ~38 KB, una
passata ≈ 1/125 di emery) il gate sul firmware non ha base tecnica; ma senza gate flint + iPhone arriverebbe a 264–277 k di
URL con 20 foto → la pagina deve applicare comunque `cap_eff = min(CAP, budget dell'URL per sistema operativo)`, calcolato da
`location.href.length` più la foto in arrivo (miniatura e nome noti), come fa già `NEXT_PHOTO_KB` per il ritorno. (4) **Dove
vive il cap sul telefono**: lo snapshot `galleria.v1.watch` è uno per telefono e la pagina può aprirsi prima dell'HELLO della
sessione (`requestConfigurationUrl` aspetta solo `readyState` e `openURL`) → salvare nello snapshot anche piattaforma e `fw` e
usare il cap solo se combaciano con `getActiveWatchInfo()`, altrimenti 12; **CAP = 0** (album disabilitato, quota < 1 MiB)
deve restare un valore valido. Il tetto va passato anche a `freeSlot`/`renderTiles`/`album_full` (`page_core.js:203-218`,
`page.js:807/908`): oggi una sostituzione su un album pieno sceglierebbe lo slot 12 e la foto non arriverebbe mai.

### 4.3 Lato telefono: tre correzioni da fare comunque, anche a 12
`album.js` perde oggi la capienza dell'orologio (`plan()` la riporta a `MAX_SLOTS`, `page_core.normWatch` la forza a 12):
con un album più grande della capienza (due orologi, firmware vecchio, downgrade) l'ORDER viene respinto con
`BAD_FORMAT` **permanente** a ogni sync, le foto con `k ≥ cap` vengono ripianificate a ogni HELLO e `wslots[k].state`
(`album.js:612`) ~~lancia un `TypeError` che `sync.js` cattura saltando l'intera sync~~ — **smentito da due scettici
(18/10 sera)**: oggi `wslots` ha sempre `MAX_SLOTS` voci e `d.deleted` è filtrato da `isSlot`, quindi il `TypeError` non
esiste; restano veri il `BAD_FORMAT` permanente dell'ORDER e la ripianificazione a ogni HELLO delle foto `k ≥ cap`. Correzioni: `cap` dalla lunghezza
di `HELLO.SLOTS` (12 se manca) e da CAP, foto oltre il tetto saltate, ORDER lungo `cap`, guardia `wslots[k] &&`, `cap` e
`fw` nello snapshot e nello stato della pagina; `MAX_SLOTS` del telefono a 20 solo come massimo di lettura. I testi del
tetto sono già parametrici (`{0}`): servono 1–2 chiavi nuove in 6 lingue (+ glossario, tripwire `glosscheck`) e vanno
riscritte `help_why`, `help_sync`, `fix_*` («mezzo minuto l'una», «rimuovi e reinstalla» valgono solo sotto la 4.40).
Peso della pagina: le chiavi i18n **non** pesano sulla pagina (viaggiano nell'hash dell'URL, ~0,4–0,7 k car. l'una;
`config_page.js` contiene solo gli indici `T(n)`): pesa solo il codice nuovo di `page_core.js`/`page.js` contro i 958 B di
margine → spostare commenti a fine riga su righe proprie. La leva «`MAX_THUMB_CHARS` a 3.000» va scartata così com'è:
`sanitizePhoto`/`thumbFits` scarterebbero le miniature già salvate (iPhone 3,4–3,9 k) → abbassare solo la soglia di
generazione in `makeThumb`. In più né pypkjs né `fake_pebble.js` riproducono il timeout ACK di 10 s dell'app Core Devices
(messaggio elaborato dall'orologio, NACK dal telefono, duplicato rimandato): serve un guasto «ACK in ritardo» nello shim.

### 4.4 Il vincolo che lega: l'URL sull'iPhone
La 1.0.0 è **già** a 194.693 caratteri con album vuoto contro i 138.249 mai superati su iPhone (P15 mai fatto): lo stato
dell'iPhone è ignoto oggi, con qualunque N. Android ha aperto 209.247 (5 foto): 12 foto vere lo superano del 6–10 %, 20
del 14–21 %, il caso peggiore a 24 dell'88 % (392 k, contro i 2 MiB di Chromium); con le miniature che l'iPhone produce
(3,4–3,9 k car.: 2 foto, effetto non confermato) 12 foto sono già 251–258 k e 20 foto 288–301 k. L'utente aveva già
risposto su P15 il 19/09 («mai probabilmente»): D145 va letta di conseguenza (tetto 12 su iOS **di serie**, non di riserva). Leve misurate sull'URL: terser senza
mangle −23.760; maschere di un solo font −34.808 (emery); RLE delle maschere −25.849 (stima da D45); dizionari a 2
lingue −25.376. La leva «deflate dell'hash» stimata dalla lente telefono va ridotta di ~6,7 k (doppia codifica base64 dentro il JSON): −34,8 k
maschere emery, −18,6 k dizionari. Se l'iPhone tiene ≥ 300 k → 20 (al bordo con le sue miniature) e 24 solo con miniature piccole; se tiene ~206 k → 20 con RLE + terser; se
tiene solo 138 k → ~9 foto, e solo con tutte le leve. **La bisezione dell'URL sull'iPhone (195 k → 265 k → 400 k) va fatta
prima di scrivere il codice di N.**

### 4.5 Costo stimato (lente orologio + lente telefono)
C di produzione ≈ +160/−105 righe (`gal_types.h`, `storage.c` migrazione 2 → 3 con lettura del V2 in `s_backup`,
`sync_proto.*`, `sync.c`, `rotation.*`, `model.c`, `ui_photo.c`, `package.json`), test C ≈ 400–500 righe (pin da
spostare: 234 → 250, 60 → 100, 69 → 110, 119 → 167, 27.720 → 232.792.560, 17 → 18 messageKeys, `ping()` di
`test_sync.c` oltre `GAL_MAX_SLOTS`); PKJS/pagina ≈ 95 righe + test (`test_album`, `test_page`, `test_sync_engine`,
`fakewatch.js`, dev server `MAX_SLOTS`). V1 (214 B) mai pubblicato: si può togliere; V2 congelato su 12 per la migrazione.
Downgrade: una 1.0.0 che trova lo schema 3 fa reset (album e impostazioni persi, chunk degli slot ≥ 12 orfani, ~286 KB);
dalla CLI una release non si annulla (dashboard non verificata): un rollback sarà una release che legge lo schema 3.
Versione **1.1.0**, non 2.0.0.

Altri vincoli dagli scettici (18/10 sera): la PR #2289 è stata misurata fino a **1.600 record / 630 KB** (test unitari a 400
record, 800 chiavi nuove su file vuoto): 20 foto (~2.700 record vivi, regime a 1 MiB, crescita 512 KiB → 1 MiB) **escono
dall'involucro provato a monte** → un passo intermedio a 18 foto sul PT2 e N3 ripetuto prima del rilascio; la migrazione
2 → 3 riscrive la chiave 0 e la manda **in coda** al file (come la 1 → 2, F04): sotto la 4.40 `OPEN_MS` a 12 foto sale da
~0,8 a ~1,2 s (ancora sotto la soglia di 1,6 s) e gli `open=` di Z (prima) e di N (dopo) non sono confrontabili alla pari;
all'avvio che migra la riga `storage:` stampa ancora `schema=2` (`storage.c:322` logga lo schema letto), `schema=3`
dall'avvio dopo. Due ipotesi sul telefono mai verificate con l'app 1.15: che l'aggiornamento dallo store arrivi
all'orologio come `APP_UPGRADED` (persist conservato, `app_install_manager.c:427-437`) e non come rimozione + installazione,
e che «Rimuovi e reinstalla» conservi il `localStorage` del PKJS (provato una volta sola, 05/09, Android, sideload) → due
prove lampo prima di Z1. La 1.1.0 non verrebbe mai provata su hardware **sotto** la 4.40 (D146 aggiorna il PT2 subito dopo
Z0): tenere un orologio sotto la 4.40 fino al gate, oppure dichiarare che quel ramo si prova solo in emulatore.

## 5. Correzioni ai nostri documenti (dalla lettura del firmware)

### 5.1 Issue #2106, «about four chain walks per record» → **uno**
Verificato a v4.39.0: `persist_read_data` = `settings_file_get_len` + `settings_file_get` (`applib/persist.c`). Nella
lettura in sequenza dei 134 chunk l'offset del file dopo `read_val` è già sull'header successivo, `settings_raw_iter_next`
cerca l'offset corrente (nessuna invalidazione: `pfs_seek` azzerava `curr_page` **solo se l'offset cambiava**,
`pfs.c:1112-1115`), e anche `read_key`/`read_val` della prima ricerca cadono sull'offset corrente. La sola invalidazione è
la **rilettura della chiave nella seconda ricerca** (`key_matches` → `settings_raw_iter_read_key`: seek indietro di 4 B)
→ **un cammino di catena per chunk** (con 12 foto 101 letture per chunk: 97 `get_next_page` + 4), non quattro. Le
conclusioni dell'issue non cambiano; il testo pubblicato resta com'è salvo decisione dell'utente (una correzione pubblica
va con nota «Edited»).

### 5.2 Altre
- «2,1 s di prima chiamata persist con 12 foto» (`CLAUDE.md`, PIANO, brief) si riferisce al **file gonfio** del 04/09 (2.160
  record: 1.610 vivi di cui 1.072 orfani, 550 morti, chiave 0 in coda dalla migrazione 1 → 2). Un file pulito da 12 foto
  costava ~0,82 s + 0,41 s (manifest) prima del fix.
- L'emulatore dell'SDK 4.33.1 gira il firmware **v4.33.2** (`GIT_TAG` nell'ELF), non 4.33.1; i log «watch: fw 4.33.2» lo
  dicevano già.
- Il tetto del ritorno della pagina è 900 KB (Android) / 200 KB (iOS), non 150 KB (`CLAUDE.md` dell'app, §Config page).
- L'overhead reale per chiave persist è 12 B (header 8 + chiave 4): la stima NO_SPACE (16 B) è prudente; 35.808 B reali
  per foto raw6 contro 36.344 stimati; il limite al 75 % è 21 foto in entrambi i casi.
- Text Size: Settings → Display (dalla 4.37.0), non Notifications (runbook S8, `PIANO.md` §7 «rilievi smentiti»).
- v4.41.0 è un commit di `main` (`daa377d8`), non «main + 7»: i 7 commit del `v4.41-branch` sono 4.41.1 (3) e 4.41.2 (4).
- `~/galleria-gate/fw-2026-10-18/gh/` (diff e metadati della PR) non esisteva quando gli agenti sono partiti: erano nello
  scratchpad di sessione; copiati prima della ripresa del workflow.
- **L'archivio dei gate è nel Cestino dal 18/09/2026** (`~/.local/share/Trash/files/galleria-gate/`: `ux/ux1…ux4`
  con `mkurl12.js`, `shots.py`, `mkstate_*`, `photos/`, `s9/`, `s10/`, `perf/`): la pulizia del 17–18/09 lo aveva spostato
  lì «da sfoltire con l'utente» e `apps/galleria/CLAUDE.md` e il `README.md` di radice lo citano ancora come presente.
  Finché il Cestino non viene svuotato si recupera con un `mv`; altrimenti gli script dell'URL a N foto vanno riscritti
  (`mkurl.js` della lente telefono, in `work/lens_cons_phone/`, è un sostituto).
- **Dagli scettici (18/10 sera):** il massimo URL aperto su Android è **209.247** caratteri (19/09, 5 foto,
  `run_s14_and_02.log:204`), non 206.331 (valore con 4 foto, riportato in `galleria-s14-feature-v1.md:249` e
  `CONTINUA-QUI.md:75`); `galleria.md:177` «compattazione dopo ~3 sostituzioni» è sbagliato già a 12 foto (~5,6 su file
  pulito, soglia 630.458 B); le release GitHub di PebbleOS sono **243** (dalla v4.9.9-core0 del 02/06/2025), tutte con corpo
  vuoto; i `.pbl` dei language pack escono come release continue di `coredevices/pebbleos-translations` (ultima il 14/10
  18:13Z); sulle linee MFG/recovery 4.27/4.30/4.9.142 Galleria «non parte» (rifiutata al caricamento con «Incompatible
  SDK»), non «non si installa»; sotto la 4.40 una sync lenta non è solo lenta: la chiusura forzata dopo 3 s conta come crash
  e al secondo entro 60 s compare «Galleria is not responding» con ritorno al quadrante di sistema (`app_manager.c:470-495`)
  — mitigazione solo lato orologio: `MAX_CHUNK` più piccolo nell'HELLO su fw < 4.40 (stima, da misurare); il comando QEMU
  manuale per le immagini di release va lanciato con il wrapper del progetto e **senza `-s`/`-gdb`** (PebbleOS#2390: con
  fw ≥ 4.39 lo stub gdb blocca la UART dei comandi `pebble … --qemu`), e dalla 4.39 la shell SDK non rilancia più la
  watchface dopo `pebble install` (`74c7fed0`): le procedure del `CLAUDE.md` di radice valgono per la 4.33.2.

## 6. Proposte di decisione (D142–D154, da prendere con l'utente)

| # | Tema | Raccomandazione | Perché |
|---|---|---|---|
| D142 | N massimo | **20** nel formato persistito (schema 3, record unico da 250 B) | §4.1: 16 è nella zona peggiore del gradino da 512 KiB, 24 viola il 75 % e i 256 B |
| D143 | Gate sul firmware | capienza 20 solo con **fw ≥ 4.40.0** letto sull'orologio e annunciato nell'HELLO (CAP); sotto, 12; su flint tecnicamente non serve: scegliere una regola sola per un testo unico dello store, o esentare flint; **gate continuo** (rivalutato a ogni avvio e a ogni HELLO: il firmware può tornare indietro) con lo stato «oltre il tetto» di D152; in ogni caso la pagina applica un budget dell'URL per sistema operativo | §4.2 |
| D144 | Versione | **1.1.0** | compatibile, migrazione automatica, firmware minimo invariato (4.32) |
| D145 | iPhone e URL | **P15 con 12 e con 20 foto prima della release, bloccante**; poiché l'utente il 19/09 aveva detto «mai probabilmente» su P15: **di serie** tetto a 12 quando la pagina gira su iOS finché P15 a N non passa (non di riserva); leve pronte: terser, RLE delle maschere, un font, 2 lingue | §4.4 |
| D146 | Ordine dei lavori | (1) **Z0** prova lampo con l'album di oggi (`[sync] HELLO … open=` e `watch: fw`), (2) Z1–Z5 misura zero a 12 foto col firmware nuovo e la build M della 1.0.0 (stesso albero di `dd628c0`), (3) decisione su N con i numeri veri, (4) spec S15 + codice + test + emulatore, (5) N1–N9 sul PT2 — con un passo a **18 foto** prima di 20, la prova «esci dal quadrante durante la 18ª foto e durante una compattazione» (C11), il downgrade del firmware con 20 foto (C12), il downgrade dell'app N8 per ultimo, la release del firmware del gate fissata, la build P reinstallata alla fine —, P15 iPhone, flint se c'è; prima di Z1 due prove lampo («Rimuovi e reinstalla» conserva il localStorage con l'app 1.15? l'aggiornamento dallo store arriva come APP_UPGRADED?), (6) documenti e store su richiesta, (7) facoltativo: commento su #2106 con le misure (disclosure AI, conferma) | i numeri della PR sono di QEMU: «the ratio is what matters» |
| D147 | Testi della pagina legati al firmware | subito una chiave «L'orologio ne tiene 12: con PebbleOS 4.40 o più recente fino a 20»; `help_why`/`help_sync`/`fix_*` riscritti dopo le misure | prevenire «perché solo 12?»; tempi dichiarati solo misurati |
| D148 | Descrizione dello store | due sostituzioni: «up to 20 rotate on the watch (12 before PebbleOS 4.40)» e «Version 1.1.0» (853 car.) | la riga «rimuovi e reinstalla» resta vera sotto la 4.40 |
| D149 | Modelli per la linea di lavoro | regola permanente (alta/medio-alta → Fable) **oppure** l'override di questa sessione (tutti i sub-agenti su Opus): da chiedere all'utente prima delle sessioni di implementazione | il C e il protocollo sono «alta» per la regola del 27/08 |
| D150 | Funzioni collegate | solo N; valutare F14 «la foto nuova si vede subito» (con 20 foto a 30 min un giro dura 10 h) | F15 «Togli tutte» sfora il margine della pagina |
| D151 | Compatibilità in avanti | ogni release futura legge lo schema 3; `SYNC_PROTO_VERSION` resta 1 e la versione `v = 1` dell'album JSON resta 1; l'orologio **fonde** un ORDER più corto della capienza invece di respingerlo | §4.2 (2): PKJS 1.0.0 su un secondo telefono, downgrade dell'app |
| D152 | Stato «oltre il tetto» | su fw < 4.40 con slot validi ≥ 12: ruotarli senza scrivere chiavi nuove (nessuna scrittura in `deinit`), pagina con testo «l'orologio ne mostra N: con PebbleOS 4.40 ne tiene 20», soglia D27 calcolata sugli slot ≤ tetto | §4.2 (1): il firmware può tornare indietro |
| D153 | Testi «rimuovi e reinstalla» | nello store, nel README e in `fix_lead`/`fix_step_1..4`/`fix_tail`/`help_why`/`slow_lead` mettere **prima** «aggiorna PebbleOS (4.41.1 o più recente)» e poi la reinstallazione, che resta la cura sotto la 4.40 | changelog pubblico 4.41.1: «Apps with a lot of saved data open faster.» |
| D154 | Smoke test prima dell'implementazione | provare la 1.0.0 sul PT2 già sulla 4.41.x: `cd76e1d2` (`preferred_content_size()` legge la nuova preferenza), `e7fb3419` (watchdog nei file persist), `574ae051` (Quick View), più la prossima release da `main` con `PBL_SYSCALL` | scettico «sul campo/mancanze» |

Criteri proposti per il gate sul PT2 con fw ≥ 4.40: C1 `open` ≤ 150 ms con 12 foto su file nuovo; C2 `init tot` ≤ 500 ms
con 20; C3 `photo` ≤ 200 ms; C4 `ch avg` ≤ 250 ms alla 20ª foto; C5 ≤ 30 s per foto in media, la 18ª (crescita a 1 MiB)
chiude con `c=0`; C6 dopo ~15 sostituzioni la compattazione chiude con `c=0`; C7 `crc ok` su 20 foto, `valid=20` dopo 5
riavvii, migrazione 2 → 3 con `valid=12`; C8 heap invariato ±200 B; C9 P15 a N foto aperta su iPhone; C10 facoltativo 48 h; **C11** (scettico prodotto) uscita dal quadrante con Select durante
la 18ª foto e durante una compattazione: nessun riavvio (`PBL_CROAK`), file valido al rientro; **C12** downgrade del
firmware sotto la 4.40 con 20 foto: rotazione e pagina nello stato di D152, nessun falso allarme D27.

## 7. Verifica adversariale

**Stato al 18/10/2026 sera.** Il workflow (77 agenti pianificati, tutti su Opus 5.5 per richiesta dell'utente; orchestratore
Fable) ha avuto due interruzioni esterne: 48 agenti caduti per un errore transitorio del servizio (HTTP 403; ripresa con
`resumeFromRunId`), poi 43 caduti per il limite d'uso. Al momento di scrivere sono **completi 34
agenti**: 22 sweep (20 per release/area + changelog + dispositivi), 6 lenti, **6 scettici** (fatti/mancanze delle lenti
telefono, sul campo, prodotto). **Rilanciati** i 43 mancanti: 6 scettici (lenti orologio, costi, sicurezza del
fix), 36 verificatori su 18 commit, critico di completezza; il loro esito va in §7.5. Il finding più grave per l'utente
(`3fa5ca7e`) l'ha verificato Fable alle fonti (§7.2) senza aspettarli.

### 7.1 Lente «sicurezza del fix» (Opus, completata alla ripresa)
Verdetto: **PR #2289 corretta e sicura** per il file persist di Galleria e per PFS. Invariante dimostrato sul codice di
v4.41.2 («se `curr_page` è valida, `curr_vpg` è il suo indice e la catena da `start_page` è intatta»: 6 punti di scrittura
sempre in coppia; catena immutabile perché PFS non ha rename/truncate/resize, un file aperto non si scollega e la GC
ricopia le pagine vive allo stesso indirizzo) **e** verificato con un harness host sui sorgenti veri: fuzz differenziale
pre-fix/fix 400 seed × 100.000 operazioni (0 discrepanze, flash identica al bit), carico «Galleria» 30 seed × 300
iterazioni con 12 foto, 7 raddoppi e 479 riscritture (0 violazioni), 9 mutanti tutti uccisi, conteggi della PR riprodotti
(32.486 → 2.033; 10.989 → 859; 5.495 → 430). **La patch ingenua che temevamo (mutante M0: `pfs_seek` che conserva
`curr_page` senza indice) corrompe davvero il file system**, perché anche la GC fa seek all'indietro sul proprio file
(`pfs.c:1937, :1989`): consegna come libere pagine non cancellate e distrugge il file persist di Galleria dopo 24–28
scritture. La PR non è quella patch: è la seconda alternativa che la nostra issue indicava. Letture flash per Galleria con
12 foto, pre-fix → fix: riempimento 47,9 M → 1,46 M; prima chiamata dopo un riavvio 172.767 → 3.451; chiave assente
86.387 → 1.729; sostituzione di una foto 10,25 M → 144.799 (rapporti, non tempi). `curr_vpg` occupa il padding di
`FileDesc` (40 B prima e dopo). Rischi residui, bassi: invariante mantenuto per convenzione senza assert; rilevazione pigra
di un link corrotto dietro la pagina corrente (dati mai sbagliati; alla scoperta il settings layer cancella il file e
riavvia, come prima); fusa senza approvazioni registrate su GitHub (`reviewDecision` = REVIEW_REQUIRED) e senza
misure su hardware dichiarate nella PR (backport SKIPPED); nessuna delle quattro proposte della issue implementata, nemmeno su `main 6e85f0be`. Raccomandazione: lato app
nessuna difesa nuova; tenere le mitigazioni per i firmware ≤ 4.39.0 e i rifiuti delle lunghezze zero in `storage.c`.
Materiale: `~/galleria-gate/fw-2026-10-18/work/lens_fix_safety/r2/`.

### 7.2 Il finding `3fa5ca7e` («MonthAbbr»), verificato da Fable alle fonti — **CONFERMATO**
- Firmware (commit `3fa5ca7e`, 06/10, in v4.40.0+): `timelocal.c` marca i 12 mesi abbreviati con
  `i18n_ctx_noop("MonthAbbr", …)`, cioè msgid `"MonthAbbr\4Jan"`; `i18n_get` (`fw/services/i18n/i18n.c:418-455`) fa
  **una sola** ricerca nel pack con quel msgid esatto e, se manca, lo mette in cache come «non traducibile» e ritorna
  `prv_message_from_msgid`, cioè il testo inglese dopo il separatore. Nessun secondo tentativo senza contesto. Il test
  unitario della PR (`test_strftime.c`: «Mai.» solo quando il finto pack conosce `"MonthAbbr\4May"`) lo conferma.
- Galleria in lingua automatica compone la data con `strftime(…, "%b", t)` (`ui_time.c:563`).
- Cataloghi sorgente di `coredevices/pebbleos-translations` letti il 18/10 (ramo principale): **it_IT, fr_FR, es_ES, pt_PT
  hanno 0 voci «MonthAbbr»** e tengono le vecchie traduzioni piatte («Gen», «Janv.», «ene», «Jan»→pt), ultimi commit del
  29/09/2026, prima del firmware; **de_DE ha le 12 voci nuove** (06/10, stesso giorno del commit) e ha perso quelle piatte
  (resta solo «May»→«Mai», che è anche il mese per esteso). Il `pebbleos.pot` contiene le 12 chiavi (rigenerato, ultimo il
  18/10 09:11Z): su Weblate sono voci da tradurre, non ancora tradotte in it/fr/es/pt. I `.pbl` escono come release
  continue del repo (ultima «Language packs 38613181841-1», 14/10 18:13Z): sono i pack che gli sweep hanno letto nei `.mo`.
- Quindi: **su PebbleOS ≥ 4.40.0 con il pack italiano, francese, spagnolo o portoghese installato, `%b` ritorna il mese
  inglese** («Dom 18 Oct»); con il pack tedesco succede il contrario sui firmware < 4.40. Chi non ha pack (inglese) non vede
  nulla; con la lingua forzata (`datefmt.c`) Galleria non è toccata. Non verificato: la differenza fra il sorgente es_ES
  (traduzioni piatte presenti) e il `.mo` del pack del 14/10 letto dagli sweep (es senza voci), forse voci `fuzzy`: non
  cambia l'esito sulla 4.40+.
- Rimedio lato app senza aspettare i pack: in automatico, per i 6 locali noti, se `strftime %b` ritorna un'abbreviazione
  inglese e il locale non è inglese, usare il mese di `datefmt`; lato comunità: tradurre le 12 stringhe su
  translate.repebble.com (azione pubblica → conferma dell'utente e disclosure AI).

### 7.3 Scettici delle lenti telefono, sul campo, prodotto (6 completati)
Verdetto comune: le tre lenti **reggono nel merito**; le correzioni di fatto sono state riportate in §1, §3.1, §4, §5 e §6
(segnate «scettico»). In sintesi:
- **Sul campo** (fatti: 9 confutazioni, 4 aggiunte; mancanze: 2 confutazioni, 9 omissioni). Fix e tag confermati, anche
  nessun backport su `v4.19`/`v4.31`; release GitHub 243, non 40; persist/FS toccati anche da #2435 (`persist.c`,
  `PBL_SYSCALL`) e dallo strato flash (#2319, #2273), nessuna regressione; l'allowlist degli eventi è della PR #2425 («Not
  tested on hardware or QEMU») e copre tutti gli eventi di Galleria; dei 244 commit non rilasciati 7 sono cherry-pick già
  usciti (237 inediti); `test_file_transfer` esiste (filesystem), manca solo un test di persist; CRC32 degli header PFS
  invariata (1 M confronti); `reviewDecision` della PR era REVIEW_REQUIRED; comando QEMU manuale solo con il wrapper e
  senza `-s` (PebbleOS#2390); **il firmware può tornare indietro** e il persist sopravvive; su flint la fix quasi non conta
  (~1/125); **nessun PT2 dimostrato su ≥ 4.40** (l'utente di mobileapp#459 ha un 2 Duo; i PT2 segnalati dopo il 25/09 sono
  tutti su 4.38.x); sotto la 4.40 la sync lenta espone a «not responding» e, plausibile non dimostrato, al riavvio
  FIRM-4491; i consigli «rimuovi e reinstalla» di store/README/pagina sono superati dalla 4.41.1 (D153); il salto
  4.38 → 4.41 porta anche `cd76e1d2`, `e7fb3419`, `574ae051` (D154); una 1.0.0 che trova lo schema 3 lascia orfani i
  chunk degli slot ≥ 12.
- **Telefono** (fatti: 10 confutazioni, 6 aggiunte; mancanze: 3 confutazioni, 10 omissioni). Miniature Android
  1,06–2,16 k car. su 13 foto di S8, come Firefox: la tesi «telefoni > Firefox» resta solo per l'iPhone (2 foto, 3,4–3,9 k);
  `localStorage` Android provato fino a 12 foto; modello dell'URL rifatto in modo indipendente e coincidente; costo fisso
  ≈ 103 B per foto; leva deflate sovrastimata di ~6,7 k; pavimento BLE 1,9 s su Android (non 3–3,5 s); il fattore della PR
  per le chiavi nuove è ×5,1 (12ª foto ≈ 12 s con fix, non 5–9); il NACK isolato si recupera con il duplicato riconosciuto
  (ACK), non con SEQ_ERR; le chiavi i18n non pesano sulla pagina; il `TypeError` di `album.js:612` non esiste; «sync corte
  su iPhone» è falso quando l'album va rimandato tutto (reinstallo, orologio nuovo); servono il budget dell'URL per sistema
  operativo nella pagina (anche su flint), la fusione dell'ORDER corto per i PKJS vecchi, cap nello snapshot legato a
  piattaforma + fw, CAP = 0 valido, il ritorno Android > 235 k mai provato, un guasto «ACK in ritardo» negli shim,
  `MAX_THUMB_CHARS` da non toccare, la pagina chiusa senza salvare se la sessione PKJS cambia, `CONFIGURATION_URL_TIMEOUT`
  10 s, Gadgetbridge non verificato.
- **Prodotto** (fatti: 11 confutazioni, 7 aggiunte; mancanze: 5 confutazioni, 9 omissioni). Android 209.247, non 206.331;
  il «falso allarme D27 da 16 foto» confrontava la soglia con apertura + manifest invece che con `OPEN_MS` (su file sano
  scatterebbe verso 21–23 foto; a 16 solo al limite dopo la migrazione 2 → 3); iPhone 4 foto per Salva (3 nel caso
  peggiore); compattazioni a 20 foto sotto i 10 s dell'ACK con la fix, solo la crescita alla 18ª può superarli; orfani
  permanenti dopo un downgrade dell'app ~286 KB, non 716; «non si torna indietro» falso; «basta passare il tetto ai testi»
  falso (`freeSlot`); «lo store non annulla» vale per la CLI; **riavvio `PBL_CROAK` uscendo dal quadrante durante una
  syscall persist lunga** (§3.1, C11); stato «oltre il tetto» dopo un downgrade del firmware non progettato (D152); la 1.1.0
  non verrebbe mai provata su hardware sotto la 4.40; vincoli PROTO = 1 e album `v = 1` (D151); N = 20 fuori
  dall'involucro provato dalla PR (1.600 record / 630 KB); emulatore con immagini 4.41 non verificato (QEMU pebble14 senza
  watchdog CMSDK né UART3 → forse serve il QEMU pebble19 del PebbleOS-SDK); due ipotesi sul telefono mai verificate
  (upgrade dallo store = `APP_UPGRADED`; «Rimuovi e reinstalla» conserva il `localStorage`); pagina con 20 tessere ≈ +1.100
  px e fino a 19 tocchi per riordinare; l'utente aveva già detto «mai probabilmente» su P15; tre screenshot flint dello
  store ancora da caricare; `fix_lead`/`fix_step_1..4`/`help_btn`/`slow_lead` da rivedere oltre a `fix_tail`; archivio del
  gate UX nel Cestino; N1 si aspetta `schema=2` all'avvio che migra.

### 7.4 Che cosa resta da verificare (43 agenti rilanciati)
Scettici delle lenti orologio, costi e sicurezza del fix; verificatori diff/rilevanza di `477499b3`, `3fa5ca7e` (già
confermato in §7.2), `71f4cfd2`, `5be4f3a2`, `90dc8ead`, `2a222a1a`, `177a3e0`/`4dd31d4`, `87a24379`/`cd76e1d2`, `0ecf7a16`,
`e663a0fb`, `574ae051`, `f89909b4`, `6a774abb`/`c6eb0192`, `42b87b43`, `ab3d69ab`; critico di completezza. Le stime della
lente costi (simulatore a 4,7 µs per lettura) restano **non verificate** finché i loro scettici non finiscono: in questo
documento sono sempre marcate come stime, da misurare sul PT2 (D146, Z1–Z5).

### 7.5 Esito della ripresa
*(mai compilato: l'esito dei 43 agenti rilanciati il 18/10 non è stato raccolto; la fix è stata poi verificata su codice, emulatore e PT2 con PebbleOS 4.47.2 in `galleria-s16-firmware-2026-11.md` §2 — nota del 21/11/2026)*

## 8. Fonti e file di lavoro
- PR #2289 e issue #2106 (`gh api`), changelog Notion (`work/changelog/pebbleos_changelog_official.txt`), release packs del
  14/10 (`work/sweep_r5_applib/packs`), sorgenti dell'app Core Devices letti per `localStorage` e `getActiveWatchInfo`
  (`work/lens_cons_phone/gh/`), simulatore PFS (`work/lens_fix_cost/pfs_sim.py`, `validate_pr.py`, `scenarios.json`),
  struct dello schema 3 compilate (`work/lens_cons_watch/hostcheck/gal_types_v3_sketch.h`), URL a N foto
  (`work/lens_cons_phone/mkurl.js`, `table.jsonl`), bozze di descrizione e note 1.1.0 (`work/lens_cons_product/`).
- Rapporti JSON dei 27 agenti del primo giro: nel journal del workflow (archivio locale della sessione, fuori repo), con
  copie in testo nello stesso archivio.
- Ripresa (18/10 sera): lente sicurezza `work/lens_fix_safety/r2/`; scettici `work/skeptic_fix_field_facts/r2/`,
  `work/skeptic_fix_field_missing/`, `work/skeptic_cons_phone_facts/r2/`, `work/skeptic_cons_phone_missing/`,
  `work/skeptic_cons_product_facts/`; cataloghi dei language pack scaricati da Fable il 18/10 in `work/monthabbr/`
  (`it_IT`, `fr_FR`, `es_ES`, `pt_PT`, `de_DE` `tintin.po` + `pebbleos.pot`).
