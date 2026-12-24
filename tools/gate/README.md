# `tools/gate/` – il gate ripetibile di Galleria in emulatore

Rifà gli **stessi passi** prima e dopo un cambio (pebble-tool, SDK, firmware dell'emulatore, sorgenti) e confronta numeri,
log e screenshot. Nato in S17 (21/11/2026), usato in S18, portato nel repo in S20 (24/12/2026). Vuole un pebble-tool ≥ 5.1
(i rami per il 5.0.40 sono stati tolti). Lavora su una **copia** delle app: nel repo non costruisce niente; solo il passo
`tests` gira nel repo (`make -C apps/galleria/test`), quindi prova i sorgenti di quel momento, non la copia.
Prima corsa vera degli script del repo il 24/12/2026: `s20b` (`all`) 0 problemi e 72 su 72 in 43 min 30 s, `s20f` 12 righe OK
su 12 in 364 s.

| File | A che cosa serve |
|---|---|
| `gate_core.sh` | build delle tre app, screenshot a ora fissa, heap, varianti di debug |
| `gate_flows.sh` | flussi del «telefono finto»: sync, guasti, impostazioni, config page vera (Firefox headless), `localStorage` |
| `compare.py` | confronto fra due corse di `gate_core.sh` (Pillow) |
| `flows_parse.py`, `sigdfl.py`, `gen_flow_photos.py` | aiuti di `gate_flows.sh`: lettura dei log, Ctrl-C ai processi in background, tre foto sintetiche |
| `fw_release.sh` | avvia e chiude il QEMU dell'SDK con il firmware di una release di PebbleOS più nuova di quella dell'SDK |
| `ritardo.py` | aiuto di `fw_release.sh`: proxy della console che aggira una corsa di pypkjs 3.1.0, per la sync delle foto |

## Comandi

**Emulatore in esclusiva** per tutta la corsa: gli script fanno `pebble kill` e `pebble wipe` (si perde l'album del «telefono»
dell'SDK attivo). La **porta 8765 deve essere libera per tutti e due** (`ss -ltn 'sport = :8765'` non elenca niente):
`gate_flows.sh` dà KO se è occupata, ma dopo il wipe; `gate_core.sh` non la controlla, e un dev server rimasto acceso può
cambiare gli scatti. Lanciarli in background e guardare `gate.log` / `flows.log`.

**Che cosa serve**: l'ambiente di `tools/setup-env.sh` (requisiti nel `README.md` di radice), `python3` con Pillow e, per F6,
Firefox e geckodriver. `gate_core.sh` e `gate_flows.sh` vogliono un **display** (`DISPLAY` impostato: non usano `--vnc`) e
`TMPDIR` non impostato o uguale a `/tmp`. `fw_release.sh` parte anche senza display. Per i comandi `pebble` scritti a mano, se
`pebble` non si trova: `. tools/pebble-env.sh`.

**Per fermarli**: `kill <PID dello script>` (o Ctrl-C, se girano in primo piano). Tutti e due finiscono il comando in corso
(può volerci più di un minuto: non insistere), chiudono i log e gli emulatori ed escono con 130, **senza** la riga `ESITO`;
in fondo a `gate.log` resta `interrotto: chiudo log ed emulatori`, in fondo a `flows.log` la riga `=== fine … (interrotto)`.
Poi buttare l'etichetta. Provati su `gate_core.sh` con un `pebble` vero: `kill`, `kill -INT` e il SIGINT a tutto il gruppo di
processi, che è quello che manda Ctrl-C (`s20j`, `s20k`); il tasto premuto in un terminale no.

```bash
cd ~/ProgettiClaude/Pebble
tools/gate/gate_core.sh  s21a env builds default variants seed   # ~40 min: gli stessi passi di s18c
tools/gate/gate_core.sh  s21a all                                # ~45 min; in più: tests, small, btoff
GATE_REDO="d1:emery l2_anton:flint" tools/gate/gate_core.sh s21a redo   # rifà solo queste varianti
tools/gate/gate_flows.sh s21f                                    # 6–10 min: tutti i flussi; oppure F1 F2 … F8
```

L'**etichetta** è il nome della corsa. La copia dei sorgenti si fa una volta per etichetta e poi si riusa: dopo un cambio
dei sorgenti serve un'etichetta nuova. **Per una corsa che fa fede usare un'etichetta mai usata** (salvo `redo`): gli script
non cancellano niente, quindi in `shots/`, `logs/` e `build/` resta ciò che la corsa nuova non rifà, e `compare.py` lo legge
come nuovo (`gate_core.sh` avverte con `ATTENZIONE`). `SUMMARY.txt` invece riporta solo i flussi della corsa in corso.

| Variabile | Di serie | Effetto |
|---|---|---|
| `GATE_ROOT` | `~/galleria-gate/gate` | cartella delle uscite |
| `GATE_PLATS` | `"emery flint"` | piattaforme, separate da **spazi**, fra le `targetPlatforms` di Galleria: se è vuota o sbagliata gli script escono subito con 2. Le parti legate a una sola (molte varianti, `btoff`, F1–F4, F6 e F7 sono di `emery`) si saltano se manca, con una riga nel log; F5 gira su tutte le altre (`flint` = riga `F5`, un'altra `<p>` = `F5.<p>`) |
| `GATE_EPOCH`, `GATE_EPOCH_PM` | 21/11/2026 10:08 e 22:08 (ora italiana) | ora fissa degli scatti: non cambiarla se si confronta con un riferimento |
| `GATE_SETTLE`, `GATE_LOGSECS`, `GATE_GRACE` | 3, 20, 3 s | attese |

## Uscite, in `$GATE_ROOT`

- `<etichetta>/`: `gate.log`, `env.txt`, `build/`, `shots/`, `logs/`; `CORE_DONE` se la corsa comprendeva `btoff`.
- `<etichetta>/flows/`: `SUMMARY.txt` (una riga per flusso, `OK` o `KO` e poi `chiave=valore`), `flows.log`, `logs/`, `shots/`.
- `work/<etichetta>/apps/`: la copia compilata. Il `build/` che resta è quello dell'**ultima** variante (dopo `all`, la build
  verbose di `btoff`): per confrontare il codice usare `<etichetta>/build/galleria_clean.pbw`. Per ripulirla
  `pwd` e `rm -rf build`, **mai `pebble clean`**: può cancellare il `build/` dell'originale. Ogni corsa lascia nella copia i
  file `.lock-waf*` di waf, che contengono **tutto l'ambiente della shell** (anche eventuali token): non condividere `work/`; a
  corsa finita si tolgono con `find "$GATE_ROOT/work/<etichetta>" -name '.lock-waf*' -delete` (la build successiva li ricrea).
- `photos/`: le foto sintetiche, sempre gli stessi byte (SHA-256 in `flows/photos.sha256`).

**Esito**: l'ultima riga è `ESITO: N problemi` (`gate_core.sh`, in `gate.log`) o `ESITO: N passi falliti` (`gate_flows.sh`,
in `flows.log`); uscita 0 solo con N = 0, altrimenti 1. Se la riga manca, la corsa si è interrotta. I singoli problemi:
`TEST FALLITI`, `BUILD FALLITA`, `NON CONFERMATO`, `NON VERIFICATO`, `NON RIUSCITO`, `APP FAULT`, `ERRORE` in `gate.log`, `KO` in `SUMMARY.txt`.
L'esito **non** dice:

- se gli scatti sono uguali al riferimento: lo dice `compare.py`;
- se mancano gli scatti 1 e 2 di `btoff` (i comandi `emu-bt-connection` possono fallire): dopo `all` con le due piattaforme in
  `shots/` devono esserci **85** PNG;
- se l'app è andata in crash **dopo** la chiusura del log: i due script cercano `App fault` solo nei log, e in F1–F7 gli scatti
  si fanno a log già chiuso.

In fondo a `flows.log` la riga `processi residui dopo pebble kill` cerca alcune parole (`qemu-pebble`, `galleria_devserver`,
`pypkjs`…) nei comandi di tutti i processi: se la shell che ha lanciato lo script le contiene nel suo comando, compare anche
lei. Non cambia l'esito.

**Crash dell'app**: un `App fault` in un log conta nell'esito di tutti e due gli script, anche se l'app riparte da sola e gli
scatti sono buoni. In `gate_core.sh` è un problema (`APP FAULT in …` in `gate.log`); in `gate_flows.sh` il flusso diventa `KO`,
conta fra i passi falliti e in `flows.log` c'è `APP FAULT in logs/…`. Se succede nella sync di preparazione, il flusso che la
voleva dice `KO prep=fail`. In `SUMMARY.txt` lo conta anche `w_err`, insieme agli altri errori dell'orologio, che da soli
**non** danno `KO`: si vedono nel `diff` con il riferimento.

**Collaudo degli script, 24/12/2026, in emulatore** (tool 5.5.1, fw 4.44.3):

- corsa breve `tests small default seed btoff` (`s20h`): `ESITO: 0 problemi` in 15 min 21 s; contro `s20b` 11 scatti identici
  su 15 (diversi solo i 4 `seed_*_tap*`, presi all'ora del PC), heap diverso 0. Il passo `variants` non è stato rifatto dopo le
  ultime modifiche a `gate_core.sh`;
- un primo giro con 4 problemi (`s20c`, 12 min 57 s) ha scoperto due difetti, corretti: `small` senza `builds` non trovava i
  `.pbw` (ora compila ciò che manca) e `compare.py` dava differenze finte nel blocco MEMORY USAGE e per `galleria_clean.log`;
- interruzione di `gate_core.sh` (`s20d`, `s20e`, `s20i`, `s20j`, `s20k`), anche durante `seed`: uscita 130 in 0,3–15 s, niente
  riga `ESITO`, nessun processo rimasto;
- flussi F1 e F5 con il `KO` sugli `App fault` (`s20m`): 0 passi falliti in 81 s, righe F0, F1 e F5 identiche a `s20f`. Il `KO`
  è provato a secco, con un `pebble` finto che scrive `App fault`, su tutti i flussi da F1 a F7.

`build/galleria_clean.log` viene riscritto dal passo `default` con una build che non ricompila: gli avvisi della build pulita
si contano nella prima riga `build galleria [clean] … warning=N` di `gate.log`.

## Confronto con un riferimento

I riferimenti del 24/12/2026 (SDK 4.44, firmware 4.44.3, footprint 29.952 / 29.840 B) **stanno fuori dal repo**, sotto
`~/galleria-gate/`:

| Cartella | Che cosa | Con |
|---|---|---|
| `s20-2026-12-24/banco/s20b` e `…/s20f` | core `all` (85 scatti) e flussi: **i riferimenti per la 1.2.0** | tool 5.5.1, `manifestVersion` 2 + Health |
| `sdk-2026-11-21/s20t` | core `all` (85 scatti) e flussi | tool 5.5.1, `manifestVersion` 1 |
| `sdk-2026-11-21/s18c` e `…/s18f` | core senza `tests`, `small`, `btoff` (78 scatti) e flussi: la 1.1.0 | tool 5.2.0, `manifestVersion` 1 |

**Dove quelle cartelle non ci sono** (altra macchina, clone del repo) il riferimento si fa da sé: prima del cambio una corsa di
`gate_core.sh` e una di `gate_flows.sh` sui sorgenti di partenza, `ESITO` a 0 e scatti guardati a occhio; poi il cambio,
un'etichetta nuova e il confronto fra le due. Di un riferimento servono `env.txt`, `build/`, `shots/` e `logs/` (core) e
`flows/SUMMARY.txt` (flussi), non `work/`.

```bash
O=~/galleria-gate/s20-2026-12-24/banco; N=~/galleria-gate/gate
python3 tools/gate/compare.py $O/s20b $N/s21a > $N/cmp.txt   # percorsi, o etichette sotto GATE_ROOT; terzo argomento = cartella d'uscita
grep -E '^(Identici|Del gate|- log confrontati)' $N/cmp.txt
diff <(grep -vE '^(#|F8)' $O/s20f/flows/SUMMARY.txt) <(grep -vE '^(#|F8)' $N/s21f/flows/SUMMARY.txt)
```

`compare.py` scrive `REPORT.md` e un `diff_<nome>.png` per ogni scatto diverso in `$GATE_ROOT/cmp_<A>_<B>/`; esce con 0 anche
con differenze, 2 se una cartella non è una corsa. Stampa su stdout l'intero rapporto (decine di KB): mandarlo su file e leggere
prima le righe «Identici», «Del gate» e «log confrontati». Come leggerlo:

- **Scatti**: i 72 di `default` + `variants` sono a ora fissa e devono essere identici. `seed` ne aggiunge 6 che non
  fanno fede: i quattro `seed_*_tap*` sono presi all'ora del PC e, nel confronto del 22/11/2026, è cambiato anche
  `m_flint` (causa non indagata). Il verde è la riga «**Del gate … identici 72 su 72**», non «diversi: 0»: uno scatto perso
  sta fra i «mancanti». La riga «Identici» conta tutti gli scatti (78 con `seed`, 85 con `all`): `all` contro `s18c` dà
  «in piu' … 7» (4 di `small`, 3 di `btoff`), ed è normale. Con una sola piattaforma in `GATE_PLATS`, contro un riferimento
  completo, il verde è **51 su 72** (`emery`) o **21 su 72** (`flint`), con «diversi: 0» e fra i «mancanti» solo scatti dell'altra.
- **Build**: lo SHA di `pebble-app.bin` cambia a ogni build (contiene un orario); contano `.text`, `.data`, `.bss`. Il
  «+256» è la costante del vecchio 4.33.1, tenuta per i riferimenti: il «Total footprint in RAM» vero è in
  `memory_usage.txt` e nelle chiavi `ram_*` di F0.
  «Avvisi nei log di build» deve essere vuota (il percorso della copia è già tolto dal confronto), salvo la riga «non
  confrontabile» per `galleria_clean.log` (una delle due corse non ha ricompilato: vedi §Uscite) e le righe «manca in …» se una
  corsa ha fatto meno passi dell'altra.
- **Heap**: «Heap libero dopo il primo render» deve dire «con heap diverso: **0**» se i sorgenti non cambiano. Contro `s18c` e
  `s20t` una riga «assente» per `dyn_l2_anton_flint.log` è nota: lì la watchface si era riavviata durante il passo.
- **Log**: quasi sempre «DIVERSO», per ore e numero di tick; nei diff i numeri di heap e ms sono coperti da `N`. Guardare solo
  `ERROR`, `WARN` e `App fault`. Con `manifestVersion` 2 e pypkjs ≥ 3.1.0 è atteso l'avviso di `localhost` descritto sotto,
  **una volta per ogni avvio del PKJS** (42 righe in `s20b`): contro `s18c` e `s20t` compare come riga nuova.
- **Flussi**: F8 sono tempi. In F0 `mver`, `perm` e `js` cambiano con il manifest e con il JavaScript.
  `page_px` di F6 dipende anche dalla versione di Firefox (`f44d9233fb88` con lo snap 9229, `a9ae3d9f1a52` con il 9387): se cambia
  da solo, con gli scatti dell'orologio (`px`) uguali, non è una regressione di Galleria.
- **Avviso di `localhost`**: con `manifestVersion` 2 e pypkjs ≥ 3.1.0 `warn_pkjs` vale 1 invece di 0 in F1, F2, F4, F5, F6 e F7
  (visto in `s20f`). Il telefono finto avvisa, una volta per ogni avvio, che `localhost` (il dev server) vorrebbe il permesso
  `LocalNetwork`, che Galleria **non** deve dichiarare; segnala e basta, la richiesta parte lo stesso. Succede anche nei tre F3,
  la cui riga di `SUMMARY.txt` non riporta `warn_pkjs`. Il testo è in `warn_pkjs_txt` dei `.parsed.json` e deve cominciare con
  `WARN:_localhost_is_on_the_local_network`; un altro testo o un altro numero è da indagare.

## Firmware più nuovo di quello dell'SDK

L'emulatore dell'SDK 4.44 gira PebbleOS 4.44.3, ma gli orologi si aggiornano prima dell'SDK (a dicembre 2026: 4.48.3).
`fw_release.sh` prova un `.pbw` sul firmware di una release: avvia il QEMU dell'SDK attivo con le immagini `sdkshell_qemu_*`
di quella release e stampa i comandi `pebble` da usare, che non sono quelli soliti. Vuole pebble-tool 5.5.1.

**Immagini**: si scaricano a mano, fuori dal repo, una cartella per versione.

```bash
gh release download v4.48.3 -R coredevices/PebbleOS -p 'sdkshell_qemu_emery*' -D ~/galleria-gate/fw-img/v4.48.3   # e flint, gabbro
```

| Immagine 4.48.3 (`sdkshell_qemu_<piattaforma>_v4.48.3_…`) | SHA-256 |
|---|---|
| `emery` `micro_flash.bin` | `8ce0d3f2258a7b1848a51a753587442f0632eb2d548bb91351f5a70247ea30af` |
| `emery` `spi_flash.bin` | `8f352319d3c54ba2f76bcdc120456dad8ae5da41e144798019eee88d6d7ba615` |
| `flint` `micro_flash.bin` | `4a497d118f8d7881bebb0ba0ebeac2575499b0f5f8fcdb5aa0e5dc335766f262` |
| `flint` `spi_flash.bin` | `330fc4c64afcf890121482d8fa62008c72eae556a7a86bc27f49f7a834f161fb` |
| `gabbro` `micro_flash.bin` | `030428327b12f853a40898d321df16f9c8444f4ee0406c06fdd11475f49e4e9e` |
| `gabbro` `spi_flash.bin` | `8fb2431897ba36a9ffdaa03fef027e5174fce1a11bd2d1e7ce8e2daab5e8b292` |

**Comandi**

```bash
tools/gate/fw_release.sh start emery ~/galleria-gate/fw-img/v4.48.3 --ritardo 40   # stampa i comandi pronti; flint può stare acceso insieme
python3 tools/galleria_devserver.py --album a.jpg b.jpg      # solo per provare le foto: in un ALTRO terminale, PRIMA dell'installazione (porta 8765)
pebble install FILE.pbw --qemu localhost:13100 --pypkjs --platform emery --qemu-console localhost:13105 --logs   # senza --ritardo: 13101
pebble screenshot --no-open shot.png --qemu localhost:13100                        # tutti gli altri comandi: solo --qemu
tools/gate/fw_release.sh stato
tools/gate/fw_release.sh stop emery-13100                                          # oppure: stop tutti
kill <PID del dev server>                                                          # lo dice `ss -ltnp 'sport = :8765'`
```

- **La flash è nuova a ogni `start`, il «telefono» no**: `localStorage` è quello dell'SDK attivo, lo stesso dell'emulatore
  normale. `start` avverte se c'è già qualcosa; per partire da zero, `pebble wipe` prima di `start`.
- **Le foto arrivano dal dev server**: senza, l'album è vuoto e non c'è nessuna foto da sincronizzare. `fw_release.sh` non lo
  avvia e non lo chiude.
- **`--ritardo 40` serve per le foto.** Senza, la sync si ferma al primo blocco e dopo 60 s il PKJS scrive `watchdog`: pypkjs
  3.1.0 registra l'attesa della conferma dopo aver spedito, e con la 4.48 la conferma arriva prima (D195; righe esatte in testa
  a `ritardo.py`). È un difetto dell'emulatore e non dice nulla sul telefono vero. Quando pypkjs è corretto, `ritardo.py` e
  l'opzione si tolgono. Per avvio, passi e Quick View il ritardo non serve.
- **`stop` non usa `pebble kill`**: chiude per PID QEMU, il proxy e il solo pypkjs avviato dal tool per quella porta,
  e cancella la copia delle immagini e il file di stato `/tmp/pb-qemu-pypkjs-<porta>.json`. Gli altri emulatori restano accesi.
  `pebble kill`, al contrario, questi QEMU non li conosce e non li chiude. Se qualcosa non si chiude o una porta resta occupata,
  `stop` lo dice, esce con 1 e lascia l'istanza in `stato`: tolto l'ostacolo, si ripete `stop`.
  Un `pebble install … --logs` ancora aperto finisce da solo con un `Traceback`: è innocuo.
- **Niente `-v` su `pebble install … --pypkjs` se si salva il log**: il tool vi scrive la riga di comando di pypkjs, token
  dell'account compreso.
- **Che cosa non si prova così**: la pagina delle impostazioni (`emu-app-config`) e l'interruttore dei permessi
  (`emu-permission`), che con `emu-control` ed `emu-set-location` non accettano `--qemu`. `gate_core.sh` e `gate_flows.sh`
  restano sul firmware dell'SDK. `pebble ping` lascia un riquadro sullo schermo: non usarlo prima di uno scatto. Uno scatto subito dopo l'installazione può
  prendere l'animazione di lancio: aspettare qualche secondo.
- Un firmware senza le trame sulla console dà un `ATTENZIONE` e i comandi stampati valgono lo stesso: provato con le immagini
  4.44.3 dell'SDK su `emery` (avvio e log dell'app); le release fra la 4.45 e la 4.47 non sono state provate con questo script.

**Collaudo del 24/12/2026** (tool 5.5.1, PebbleOS 4.48.3, file congelato della 1.2.0, comandi stampati dallo script, un giro
per prova): `emery` e `flint` con `watch: fw 4.48.3`, passi 6,532 visibili e, con `--ritardo 40`, sync di 2 foto su 2; `emery` senza ritardo
0 su 2, `watchdog`; `gabbro` solo la sonda di disegno, arrivata a «fine». Dopo ogni `stop` nessun processo rimasto
e porte libere. Firmware pronto in 2–3 s; dal comando di installazione alla fine della sync 28 s su `emery` e 11 s su `flint`.
Dopo le ultime modifiche a `fw_release.sh` è stato rifatto solo il giro di `flint` con 2 foto (2 su 2, 11 s).

Le insidie dell'emulatore che gli script aggirano sono in testa a `gate_core.sh` e `gate_flows.sh`.
