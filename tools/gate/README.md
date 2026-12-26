# `tools/gate/` – il gate ripetibile di Galleria in emulatore

> **AF, 25/12/2026** (aspetto dell'ora foto per foto). Ultima corsa sui sorgenti AF, tutta in emulatore: `af2a` (`all`) `ESITO: 0
> problemi` in **3.586 s** (59 min 46 s), di cui `looks` **957 s**; `af2f` (tutti i flussi) 0 passi falliti in **863 s** (14 min 23 s).
> È la prima corsa vera di scatti «dal vivo», F9.5–F9.8, scosse dispari, prova `qv5` con la Quick View e soglie di D220. La corsa prima
> di queste aggiunte: `af1a` 3.458 s (`looks` 823 s), `af1f` 754 s.

> **S21, 26/12/2026** (Pebble Round 2, blocco 2). In più `gate_round.sh` con `round_parse.py`, il collaudo di `gabbro`, ed `elf_equiv.py`:
> §§ «Pebble Round 2» e «Codice macchina invariato». Il gate di sempre resta su `emery` e `flint` e non cambia: con tre piattaforme in
> `package.json` `GATE_PLATS` di serie è la stessa, e i ritocchi a `compare.py`, `looks_parse.py`, `gate_flows.sh` e `gen_flow_photos.py`
> danno le stesse uscite di prima (provato sulle corse `s20b`, `af1a`, `af2a`, `af3a`). Prima corsa vera di `gate_round.sh`, `s21r`: tutti i
> passi, `R6` compreso, `ESITO: 0 problemi` in **1.244 s** (20 min 44 s).
> Poi il gate di sempre sugli stessi sorgenti, script non cambiati: `s21a` (`all`) 0 problemi in **3.627 s** (60 min 27 s), `s21f` 0 passi falliti in **864 s**;
> contro `af2a` 119 scatti su 119 identici, heap diverso solo in `lk_p2_emery` e `lk_p3_flint` (mezz'ora del PC; contro `af1a`: 0), nei flussi cambia solo `js=`.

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
| `looks_parse.py` | criteri sui log del passo `looks` di `gate_core.sh`, numeri dell'heap e soglie di D220; ha un `--selftest` |
| `gate_round.sh` | collaudo del Pebble Round 2 (`gabbro`): demo, pixel del framebuffer, 12 foto, compattazione, riavvio, firmware più nuovo (S21) |
| `round_parse.py` | criteri di `gate_round.sh`: calcola dal file raw6r che cosa deve dire la build di prova e giudica log e scatti; ha un `--selftest` |
| `elf_equiv.py` | prova che un cambio non tocca il codice macchina di una piattaforma; ha un `--selftest` |
| `flows_parse.py`, `sigdfl.py`, `gen_flow_photos.py` | aiuti di `gate_flows.sh`: lettura dei log, Ctrl-C ai processi in background, quattro foto sintetiche (la quarta solo per F10). `--serie N` dà le foto di `gate_round.sh` |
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
tools/gate/gate_core.sh  s22a env builds default variants seed   # ~40 min: gli stessi passi di s18c
tools/gate/gate_core.sh  s22a all                                # ~60 min; in più: tests, small, btoff, looks
tools/gate/gate_core.sh  s22a looks                              # ~16 min (957 s in `af2a`): solo l'aspetto per foto (kill + wipe da sé)
GATE_REDO="d1:emery l2_anton:flint" tools/gate/gate_core.sh s22a redo   # rifà solo queste varianti
tools/gate/gate_flows.sh s22f                                    # ~15 min: tutti i flussi; oppure F1 F2 … F11
tools/gate/gate_round.sh s22r                                    # ~21 min (1.244 s in `s21r`): Pebble Round 2, sotto; oppure R1 RL R2 … R6
```

L'**etichetta** è il nome della corsa. La copia dei sorgenti si fa una volta per etichetta e poi si riusa: dopo un cambio
dei sorgenti serve un'etichetta nuova. **Per una corsa che fa fede usare un'etichetta mai usata** (salvo `redo`): gli script
non cancellano niente, quindi in `shots/`, `logs/` e `build/` resta ciò che la corsa nuova non rifà, e `compare.py` lo legge
come nuovo (`gate_core.sh` avverte con `ATTENZIONE`). `SUMMARY.txt` invece riporta solo i flussi della corsa in corso.

| Variabile | Di serie | Effetto |
|---|---|---|
| `GATE_ROOT` | `~/galleria-gate/gate` | cartella delle uscite |
| `GATE_PLATS` | `"emery flint"` | piattaforme, separate da **spazi**, fra le `targetPlatforms` di Galleria: se è vuota o sbagliata gli script escono subito con 2. Le parti legate a una sola (molte varianti, `btoff`, F1–F4, F6, F7 e F9–F11 sono di `emery`) si saltano se manca, con una riga nel log; F5 gira su tutte le altre (`flint` = riga `F5`, un'altra `<p>` = `F5.<p>`). Con `gabbro` niente `small`, e quindi niente `all`: hello-emery e heapprobe non lo dichiarano; e niente `gate_flows.sh`, che avvia il dev server senza `--formats`: il raw6r non viene servito e `F5.gabbro` non può riuscire. Per il rotondo c'è `gate_round.sh`, che ignora questa variabile |
| `GATE_EPOCH`, `GATE_EPOCH_PM` | 21/11/2026 10:08 e 22:08 (ora italiana) | ora fissa degli scatti: non cambiarla se si confronta con un riferimento |
| `GATE_REF` | `~/galleria-gate/s20-2026-12-24/banco/s20b` | riferimento del passo `looks`; un file che lì manca si cerca fra gli scatti e i log della **stessa** etichetta (`default` e `variants`), poi è un problema |
| `GATE_OLD_PBW` | `~/galleria-gate/s20-2026-12-24/release/galleria_1.2.0_candidato.pbw` | il `.pbw` vecchio di F11; di quello di serie si controlla lo SHA-256 |
| `GATE_SETTLE`, `GATE_LOGSECS`, `GATE_GRACE` | 3, 20, 3 s | attese |

## Uscite, in `$GATE_ROOT`

- `<etichetta>/`: `gate.log`, `env.txt`, `build/`, `shots/`, `logs/`; `CORE_DONE` se la corsa comprendeva `btoff`.
- `<etichetta>/flows/`: `SUMMARY.txt` (una riga per flusso, `OK` o `KO` e poi `chiave=valore`), `flows.log`, `logs/`, `shots/`.
- `work/<etichetta>/apps/`: la copia compilata. Il `build/` che resta è quello dell'**ultima** variante (dopo `all`, la build
  pulita di `looks`; prima di AF era quella verbose di `btoff`): per confrontare il codice usare `<etichetta>/build/galleria_clean.pbw`. Per ripulirla
  `pwd` e `rm -rf build`, **mai `pebble clean`**: può cancellare il `build/` dell'originale. Ogni corsa lascia nella copia i
  file `.lock-waf*` di waf, che contengono **tutto l'ambiente della shell** (anche eventuali token): non condividere `work/`; a
  corsa finita si tolgono con `find "$GATE_ROOT/work/<etichetta>" -name '.lock-waf*' -delete` (la build successiva li ricrea).
- `photos/`: le foto sintetiche, sempre gli stessi byte (SHA-256 in `flows/photos.sha256`).

**Esito**: l'ultima riga è `ESITO: N problemi` (`gate_core.sh`, in `gate.log`) o `ESITO: N passi falliti` (`gate_flows.sh`,
in `flows.log`); uscita 0 solo con N = 0, altrimenti 1. Se la riga manca, la corsa si è interrotta. I singoli problemi:
`TEST FALLITI`, `BUILD FALLITA`, `NON CONFERMATO`, `NON VERIFICATO`, `NON RIUSCITO`, `APP FAULT`, `ERRORE` e, dal passo
`looks`, `SCATTO DIVERSO`, `RIFERIMENTO MANCANTE`, `SCOSSA SENZA EFFETTO`, `CRITERI NON RISPETTATI` (con le righe `KO` sopra; anche per le soglie di D220, in fondo alla corsa) in `gate.log`, `KO` in `SUMMARY.txt`.
L'esito **non** dice:

- se gli scatti sono uguali al riferimento: lo dice `compare.py`;
- se mancano gli scatti 1 e 2 di `btoff` (i comandi `emu-bt-connection` possono fallire): dopo `all` con le due piattaforme in
  `shots/` devono esserci **119** PNG (85 più i 34 `lk_*` di `looks`);
- se l'app è andata in crash **dopo** la chiusura del log: i due script cercano `App fault` solo nei log, e in F1–F7 gli scatti
  si fanno a log già chiuso.

In fondo a `flows.log` la riga `processi residui dopo pebble kill` cerca alcune parole (`qemu-pebble`, `galleria_devserver`,
`pypkjs`…) nei comandi di tutti i processi: se la shell che ha lanciato lo script le contiene nel suo comando, compare anche
lei. Non cambia l'esito.

**Crash dell'app**: un `App fault` in un log conta nell'esito di tutti e due gli script, anche se l'app riparte da sola e gli
scatti sono buoni. In `gate_core.sh` è un problema (`APP FAULT in …` in `gate.log`); in `gate_flows.sh` il flusso diventa `KO`,
conta fra i passi falliti e in `flows.log` c'è `APP FAULT in logs/…`. Se succede nella sync di preparazione, il flusso che la
voleva dice `KO prep=fail`. In `SUMMARY.txt` lo conta anche `w_err`, insieme agli altri errori dell'orologio. In F1–F7 `w_err`
ed `err_pkjs` da soli **non** danno `KO`: si vedono nel `diff` con il riferimento. In F9–F11 invece devono essere 0 tutti e due,
altrimenti il passo è `KO`; unica eccezione F11.4, dove è atteso `w_err=1`.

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

## Aspetto dell'ora foto per foto (AF)

Specifica: `docs/design/galleria-af-aspetto-per-foto.md` §5.2.

**Passo `looks` di `gate_core.sh`.** `GALLERIA_DEBUG_SEED` copia la demo 0 nello slot 0 e la demo 1 nello slot 1,
`GALLERIA_DEBUG_LOOK0/1` dà a ciascuna un aspetto. L'oracolo è esterno alla funzione: lo scatto deve essere identico **al
pixel** a quello della variante che disegna la stessa demo con le stesse impostazioni **generali**. Una scossa (`emu-tap`)
passa all'altra foto; `lk_tap` controlla che nel log compaia un `rot(shake)` in più.

| Coppia | Piatt. | LOOK0 / LOOK1 | Slot 0 = | Slot 1 = | In più |
|---|---|---|---|---|---|
| `p2` | emery | `0x007B` / `0x008E` | `v_l2_staat_s2` | `v_b_barlow_s3` | 24 scosse, 9 con la Quick View aperta, chiusura |
| `p3` | tutte | `0` / `0x0006` | `v_d0` | `v_b_anton` | Quick View su `b_anton_<p>_qv` e `_qvoff`; su flint anche le scosse di `p2` |
| `p4` | emery | `0` / `0x0400` | `v_d0` | `v_a_yellow` | cambia solo il colore |
| `p1` | tutte | `0x0013` / `0x0076` | `v_l2_leco` | `v_b_francois_s2` | 5 scosse con la Quick View aperta, chiusura: è la misura del caso peggiore di heap |
| `pulita` | tutte | (dal file) | come `p1` | come `p1` | build **senza define** sul persist di `p1`: gli aspetti vengono dal file |

Sul log (`logs/lk_*.log`) `looks_parse.py` vuole: nessun errore; `luma(photo)` di ogni slot uguale a quella della variante, a ogni
passaggio; **una sola** riga `luma(` di qualunque tipo e una riga `look:` per cambio (D211; una `luma(band)` è ammessa solo se
subito dopo c'è `heap qv`, cioè a un cambio di Quick View); nelle scosse, slot alternati, parola costante e `heap shake` costante
per slot dal terzo cambio.

**Chiusura della Quick View.** Con «Ora grande» la Quick View carica una seconda strip, che va liberata alla chiusura. Le scosse a
Quick View aperta sono **dispari** (9, o 5 in `p1`) apposta: così si chiude sulla foto «Ora grande» (scatti `lk_…_qv9` e `lk_p1_…_qv5`).
`looks_parse.py quickview` vuole `heap qv` alla chiusura uguale all'ultimo `heap shake` della stessa foto prima dell'apertura, e lo
stesso per la scossa dopo e per le scosse a Quick View aperta sull'altra foto, che non è «Ora grande». `lk_…_qv8` tiene il nome di quando le scosse erano 8: è lo scatto della foto 0 dopo la chiusura, come prima.
Le corse fatte prima di questa modifica (`af1a`) chiudono in `p2` sull'altra foto: riletto oggi, quel solo criterio dà `KO`.

**Soglie di D220** (25/12/2026, sostituiscono D200): tabella `SOGLIE` di `looks_parse.py`, controllata in fondo a ogni corsa che
comprende `builds`, `variants` o `looks`. Una riga per soglia; se una non è rispettata, o manca la misura che i passi eseguiti
dovevano dare, conta come problema. Una riga `--` è una soglia che quei passi non misurano. Da soli:
`python3 tools/gate/looks_parse.py soglie ~/galleria-gate/gate/<etichetta> emery flint`.

| Byte | emery | misurato (`af2a`) | flint | misurato (`af2a`) |
|---|---:|---:|---:|---:|
| «Total footprint in RAM» della build pulita, al massimo | 40.000 | 31.512 | 45.000 | 31.400 |
| heap al primo disegno, «Ora in alto» e «Ora in basso», almeno | 38.500 | 39.684 | 22.000 | 22.428 |
| heap al primo disegno, «Ora grande», almeno | 33.500 | 34.164 | 21.000 | 21.480 |
| heap di «Ora grande» dopo una foto con un'altra disposizione, almeno | 31.500 | 32.160 | 19.000 | 19.476 |
| lo stesso con la Quick View aperta, almeno | 24.000 | 24.580 | 16.000 | 16.524 |

Per «Ora grande» conta il font peggiore, Francois One: senza una sua misura la soglia non vale.
L'ultima riga la misura `p1`, da `af2a` in poi.

**Da dove vengono i numeri degli aspetti misti**: in fondo al passo, le righe `heap <piatt> lk_pN: «Ora grande» dopo «Ora in alto»: ultimo … B` di
`gate.log`. Sono calcolate, non misurate: `heap shake` delle build con gli hook più la differenza di statico con `lk_pulita`. La riga
«primo render corretto … scarto» confronta la stessa correzione con una misura vera su `lk_pulita`: se lo scarto non è 0, i numeri
vanno corretti di altrettanto o rifatti. Per rifarle: `python3 tools/gate/looks_parse.py heap ~/galleria-gate/gate/<etichetta> emery flint`.

**Da dove viene il riferimento**: ogni riga `lk_… = …: 0 pixel diversi` ne porta il percorso. Se un file manca in `GATE_REF` si usa
quello di questa corsa, cioè del C in prova, e `gate.log` lo dice (`ATTENZIONE riferimento di questa corsa`, con il conto in fondo
al passo). Non è un problema per l'esito, ma lì l'oracolo non è più esterno.

**Flussi F9–F11 di `gate_flows.sh`** (emery, in coda perché un aspetto dato con `--looks` non si toglie riavviando il dev server
senza: cambierebbe gli scatti dei flussi dopo). `KO` anche quando una chiave o un confronto di scatti non è quello atteso; in
`flows.log` la riga `atteso …, trovato …`. Lanciati senza F1 e F4 si confrontano con le impronte note di `s20f` (`px_noto` nello
script; in `SUMMARY.txt` `same_as_…=1:noto`), che valgono per l'SDK 4.44 e l'ora fissa di serie: con un altro `GATE_EPOCH` servono F1 e
F4 nella stessa corsa. Un confronto che non si può fare (`na`) è un `KO`. In F11.4 `w_err=1` è atteso: la 1.2.0 scrive
`manifest invalid … ignored`.

**Scatto «dal vivo»** (F9.1, F9.3, F9.5–F9.8, F11.2). Lo scatto a ora fissa sposta l'ora per la sonda: la foto viene ricaricata, quindi
da solo non prova il ridisegno della foto **già a video**. Perciò in quei passi c'è anche `<passo>_emery_vivo.png`, preso a log chiuso e prima
di ogni altro comando, che dev'essere uguale al pixel a quello a ora fissa: `vivo=1`. Il minuto non deve cambiare: passi e ora fissa si
danno **prima** dell'installazione e lo scatto arriva ~10 s dopo. Altri valori, tutti `KO`: `0` diverso (in `flows.log` quanti pixel e dove),
`tardi` se il minuto può essere cambiato (macchina lenta: rifare il flusso), `freddo` se l'emulatore non era acceso, `nessuno` se lo scatto
non è riuscito. Il log deve avere **una** riga `look:` e, per un cambio di disposizione o font, una `luma(look)`; per un cambio di solo
colore o stile una `luma(style)` e nessuna `luma(look)`. Fa eccezione F9.7, dove non deve cambiare niente: nessuna riga `look:` né
`luma(look|style|band)`.

| Righe | Che cosa | Atteso |
|---|---|---|
| F9.0–F9.4 | tre foto; aspetto alla foto a video; riavvio; aspetto tolto con quattro −1; riavvio | la foto non riparte mai (`n_begin=0`), `looks_res=OK` e `w_msg13=0` solo in F9.1 e F9.3; `w_schema` 2, 3, 3, 2 all'avvio di F9.1–F9.4; F9.1 = scatto di F4, F9.3 = scatto di F1; dal vivo in F9.1 e F9.3 |
| F9.5–F9.8 | stessa foto: solo il colore (giallo); l'aspetto di F9.1; impostazioni generali con altri font e disposizione; impostazioni generali con un altro stile | F9.5 diverso da F9.4, `luma(style)`; F9.6 = F9.1; F9.7 = F9.6, `w_msg10=0` e nessuna riga `look:` (la foto ha font e disposizione suoi); F9.8 diverso da F9.7 (lo stile è ereditato), `sty=1` nella riga `look:`; dal vivo in tutti e quattro |
| F10.0–F10.3 | foto nuova con aspetto; riavvio; un'altra foto nello stesso slot; riavvio | l'aspetto arriva con la foto (`looks_res=-`, scatto = F9.1); la foto nuova non lo eredita (`w_schema=2` in F10.3) |
| F11.0–F11.5 | 1.2.0 con impostazioni proprie; build nuova sopra, senza wipe; un aspetto; riavvio; di nuovo la 1.2.0; di nuovo la build nuova | F11.1: foto e impostazioni restano, `w_schema=2`, stesso scatto; F11.2: dal vivo; F11.4: la 1.2.0 ignora il record (`valid=0`, `w_key0=2`) e il telefono rimanda tutto; F11.5: `w_schema=2`, gli aspetti persi nel ritorno sono attesi |
| `AF0` | log di F1–F7 | `righe_aspetti=0`: nessuna riga `look:`, `record schema 3` o `ALBUM_LOOKS` (D216) |

`w_schema` è lo schema del **record** (3 = almeno un aspetto nel file, 2 = nessuno, `-` = nessun record valido). `w_key0` è la chiave 0
del file, che deve restare 2 dal secondo avvio in poi: con un altro valore la 1.2.0 **azzererebbe** il file invece di ignorare il solo
record. In F9.0, F10.0 e F11.0 il file è nuovo (0). A emulatore freddo la foto a video dipende dall'ora del PC: lì le chiavi `w_look*`
e `w_luma_*` stanno solo nei `.parsed.json`.

## Pebble Round 2 (`gate_round.sh`, S21)

Specifica: `docs/design/galleria-s21-round2.md` §8.2. Emulatore in esclusiva, `pebble wipe` compreso; stessi requisiti degli altri due
(`DISPLAY`, `TMPDIR`, porta 8765 libera). `gabbro` dev'essere fra le `targetPlatforms` di Galleria. Usare un'**etichetta sua**, diversa da
quella di emery e flint: i confronti di `compare.py` restano puliti e il blocco dopo ha un riferimento per il rotondo.

```bash
tools/gate/gate_round.sh s22r > ~/galleria-gate/gate/s22r.stdout 2>&1     # in background, tutti i passi
tools/gate/gate_round.sh s22p R2                                          # un passo solo (~2 min)
tail -1 ~/galleria-gate/gate/s22r/round/round.log                         # ESITO: 0 problemi (passi: R1 RL R2 R3 R4 R5 R6)
```

`pebble kill` chiude **tutti** gli emulatori del tool, di chiunque siano: perciò se all'avvio ce n'è uno acceso lo script esce subito con 2 e non
tocca niente. Esce con 2 anche senza display, con la porta 8765 occupata, con un autotest rosso o, se fra i passi c'è `R6`, con un `gabbro-13120` di
`fw_release.sh` già in elenco (`fw_release.sh stato`, poi `stop gabbro-13120`: `pebble kill` non lo conosce). Uscita 0 = nessun problema, 1 = problemi,
130 = interrotto (`kill <PID>`: può volerci più di un minuto, perché `gate_core.sh` finisce il comando in corso).

| Passo | Che cosa fa | Verde se | Tempo (`s21r`) |
|---|---|---|---:|
| `R1` | `gate_core.sh` con `builds default redo` su cinque varianti: disposizioni 0, 1 e 2, demo 1 e 2, 12/24 ore, Quick View | `gate_core.sh` a 0 problemi; soglie `statico` e `primo` di `gabbro`; a Quick View chiusa scatto uguale al pixel; con la Quick View aperta nelle righe 220–259 si vede la foto, confrontata con il file. I tre scatti a 12 ore **non** li giudica nessun criterio: sotto | 509 s |
| `RL` | il passo `looks` di `gate_core.sh` su `gabbro` (coppie `p3`, `p1` e build pulita). In più rispetto alla specifica: le soglie «Ora grande» dopo un'altra disposizione si misurano solo lì | 0 problemi; il riferimento è R1 della stessa etichetta (`ATTENZIONE` in `gate.log`: atteso) | 289 s |
| `R2` | build di prova `GALLERIA_DEBUG_ROUND=1`, tre disposizioni, due demo, fascia, Quick View; poi `=2`, il guasto voluto | ogni riga `rnd:` uguale agli attesi, e così ogni riga `luma(` (colore dell'ora); ogni foto caricata disegnata per intero; viste proprio le fasce della disposizione (0: `0+106`; 1: `118+142` e `0+81`; 2: `154+106` e `55+106`; le seconde con la Quick View) e nessun'altra; la Quick View ha avuto effetto (`heap qv:`); con `=2` l'allarme suona nei due punti alterati | 102 s |
| `R3` | sync a freddo di 12 foto (`serie_00…11.png`) dal dev server con `--formats` | 12 foto da 40.680 B in 10 messaggi, CRC mandati dal telefono = CRC dei file, nessun errore | 58 s |
| `R4` | le prime quattro foto cambiano (`serie_12…15`) | ripartono solo gli slot 0–3; la compattazione si vede nei tempi | 33 s |
| `R5` | `pebble kill` senza wipe, dev server spento, build pulita; poi build di prova con `GALLERIA_DEBUG_HEAP=1` e 12 scosse | `manifest=persist valid=12`, niente ritrasmesso, scatto uguale a prima; 12 foto con CRC e disegno giusti contro i file del dev server; `heap shake` costante | 72 s |
| `R6` | `R2` sul PebbleOS di una release (`fw_release.sh`, 4.48.3) | come `R2`, con `watch: fw` della versione giusta | 178 s |

`R4` e `R5` lanciati da soli rifanno prima la sync delle 12 foto. Gli scatti di `R3`, `R4` e `R5` sono uguali fra loro: alle 10:08 si vede lo slot 8, che `R4` non
cambia; che si vedano anche le quattro foto nuove lo provano le 12 scosse di `R5`. Se le immagini di `R6` non ci sono (cartelle provate:
`~/galleria-gate/s19-2026-12-24/verifica/fw-4483/img`, poi `~/galleria-gate/fw-img/v4.48.3`; un'altra con `GATE_FW_IMG=<cartella>`) nella corsa completa il passo si salta senza fallire,
e l'ultima riga lo dice: `SALTATI: R6`. Se invece `R6` è fra i passi scritti nel comando, o c'è `GATE_FW_IMG`, è un problema. `GATE_FORMATS` cambia i formati del dev server (di serie `raw6,raw1,raw6r`: 36 voci, album con tre
formati per foto).

**Uscite**: `<etichetta>/round/` con `round.log` (ogni comando, ogni criterio `ok`/`KO`, `PROBLEMA …`, `ESITO`), `SUMMARY.txt` (una riga per
passo), `logs/`, `shots/`, `pbw/` (le build del passo) e `devwork/` (i raw6r serviti: sono gli attesi). `R1` e `RL` scrivono in `<etichetta>/` come
`gate_core.sh`; il loro `gate.log` ha un `ESITO` suo per ogni chiamata, che in `round.log` conta come un problema solo.

**Da guardare a occhio** in `<etichetta>/shots/`: `d1_gabbro_12h.png`, `b_anton_gabbro_12h.png` e `l2_anton_gabbro_12h.png` (12 ore, 22:08: si deve
leggere 10:08 e non 22:08; con la geometria del Time 2 il bordo del cerchio taglia l'ora fino al blocco 3). `gate_round.sh` li fa e basta, e per `gabbro` non c'è ancora un riferimento per `compare.py`.

**Le righe `rnd:` e l'oracolo.** La build di prova rilegge il framebuffer dopo il disegno della foto e prima dell'ora. `bad=0` da solo confronta
il C con sé stesso; la prova sono i **CRC**, che `round_parse.py` ricalcola in Python dal file `.raw6r` e dalla tabella di `tools/round_geom.py`:

| Riga | Quando | Deve dire |
|---|---|---|
| `rnd: tab` | una volta per avvio | `fmt=5 vis=53560 sum=e9bcc000 len=40680 at=-1 bad=0`: la maschera del firmware è la nostra |
| `rnd: res` | a ogni foto caricata | CRC-32 del file; `src=r slot=255` una demo, `src=p` la foto di quello slot |
| `rnd: fb F` | primo disegno intero dopo un caricamento o un cambio di fascia | CRC-32 dei 6 bit di colore dei 53.560 pixel visibili, riga per riga |
| `rnd: fb B` | prima fascia dopo un caricamento o un cambio di fascia | lo stesso sulle righe `y=<prima>+<quante>` |

- `round_parse.py` giudica allo stesso modo le righe `luma(…)` (il colore dell'ora): percentuali, media, bianco o nero, isteresi e alone rifatti dal file, una riga su
  due, colonne pari, solo pixel visibili, con la luminosità dei colori calcolata da `photo_prep.py`. Vale con le impostazioni di serie (colore e bordo automatici).
- Cercare `rnd:` e `photo:`, mai il nome del file: il firmware ne tiene solo gli ultimi 15 caratteri (`ui_photo_rnd.c` ci sta, un nome più lungo esce tagliato).
- La fascia si ridisegna solo a un cambio di minuto **dentro la stessa ora**: in «Ora grande» un'ora nuova ridisegna tutto. A Quick View aperta
  lo script dà una scossa, così si controlla anche una foto **caricata** in quel momento.
- Nelle disposizioni 1 e 2 aprire o chiudere la Quick View cambia la fascia: esce una riga `fb F` in più, senza `rnd: res` davanti. È giusto così. `--vuole` conta
  foto diverse, non righe.
- Gli scatti non bastano: il tool li ritaglia con una maschera più stretta (53.096 pixel su 53.560). Sul bordo rispondono solo le righe `fb`.
- `GALLERIA_DEBUG_ROUND` mai insieme a `GALLERIA_DEBUG_TIMING`: il controllo sta dentro il disegno.

`round_parse.py` da solo:

```bash
P=apps/galleria/resources/photos
python3 tools/gate/round_parse.py attesi $P/demo_1.raw6r $P/demo_2.raw6r                            # le righe rnd: attese; --fascia Y+H per una fascia
python3 tools/gate/round_parse.py log LOG --demo $P/demo_1.raw6r $P/demo_2.raw6r --vuole tab=1,res=2,F=2,B=2,luma=2 --fasce 118+142,0+81   # 1 se una riga non torna o manca
python3 tools/gate/round_parse.py log LOG --demo … --guasto                                         # build con =2: 1 se l'allarme NON suona
python3 tools/gate/round_parse.py scatto $P/demo_2.raw6r SCATTO.png 220 259                         # in quelle righe c'è quella foto
python3 tools/gate/round_parse.py compatta LOG                                                      # tempi delle conferme, foto per foto
```

**Compattazione** (`compatta`). Il firmware non la scrive nei log: si vede da una conferma (`[sync] chunk off=… ack N ms`, orologio del PC) che
supera la mediana di quella foto di almeno 150 ms e ne è almeno 2,5 volte. Taratura (26/12/2026) sui log dell'emulatore `emery` di novembre e dicembre: le pause
sono almeno 160 ms sopra la mediana e almeno 2,7 volte (le più brevi, 160–172 ms, sono in `f11_4_emery.log` di `af1f` e `af2f`: 3,0–3,3 volte, e la prima soglia,
4 volte, non le vedeva); le altre foto arrivano a 2,1 volte (84 ms sopra) o, sulla 4.48.3, a 112 ms sopra (1,3 volte). Che siano compattazioni o crescite del file è
dedotto dalla ripetibilità. **Su `gabbro`** (`s21r`): in `R4` la pausa è alla terza foto, `off=28672`, come diceva il simulatore: 917 ms contro una mediana di 131 (7,0 volte); le altre tre foto
arrivano a 1,3 volte. In `R3` salti uguali sono crescite del file e non contano: foto 2 (`off=32768`, 331 ms), 4 (`off=28672`, 588 ms) e 8 (`off=16384`, 1.134 ms); le altre
al più 2,4 volte, ma solo 88 ms sopra. In `R4`, su un file appena riempito, una pausa ci dev'essere. Se `R4` dice `NON VISTA`, guardare i tempi stampati sopra prima di dare la colpa al C.

**Soglie di heap** (D235): riga `gabbro` della tabella `SOGLIE` di `looks_parse.py`, le stesse grandezze di D220; si cambiano solo lì. Le misure sono
della prova a mano del 26/12/2026 (specifica §8.3); `s21r` ha dato gli stessi numeri, salvo «Ora grande» al primo disegno, 37.460 B: le varianti del gate hanno
`GALLERIA_DEMO_INDEX`, che toglie un po' di codice (48 B in meno di statico). Sono nelle righe `soglia gabbro …` di `round.log`.
Da sole: `python3 tools/gate/looks_parse.py soglie ~/galleria-gate/gate/<etichetta> gabbro`.

| Byte | gabbro | misurato |
|---|---:|---:|
| «Total footprint in RAM» della build pulita, al massimo | 40.000 | 31.092 |
| heap al primo disegno, «Ora in alto» e «Ora in basso», almeno | 41.500 | 42.996 |
| heap al primo disegno, «Ora grande», almeno | 36.500 | 37.412 |
| heap di «Ora grande» dopo una foto con un'altra disposizione, almeno | 34.500 | 35.452 |
| lo stesso con la Quick View aperta, almeno | 27.000 | 27.872 |

Gli ultimi due valori misurati sono riportati alla build pulita: si leggono su una build con i define di prova e al numero letto
si aggiunge il loro costo in memoria (lo fa `looks_parse.py`).

**Collaudo del 26/12/2026, senza emulatore**: tutti i passi con un `pebble` finto (e `R3`–`R5` anche con il dev server e le conversioni
veri); otto tipi di guasto messi apposta, tutti riconosciuti (pixel sbagliati con `bad=0`, allarme muto, build fallita, scosse senza effetto,
`App fault`, niente compattazione, heap che cala, foto sbagliata sotto la Quick View); interruzione in R1, R2 e R6. `round_parse.py` è
provato anche su log e scatti **veri** di `gabbro`, presi a mano nella prova anticipata: 25 righe `rnd:` su 25 giuste dalle demo e 7 su 7 dal
persist con la 4.44.3, 7 su 7 con la 4.48.3; guasto voluto e slot corrotto riconosciuti. Dopo la revisione dello stesso giorno danno `KO` anche: disposizione o Quick View senza effetto, comando della Quick View o scatto fallito, `R6`
chiesto e senza immagini; un `kill` durante l'avvio del QEMU di `R6` lo chiude.

**Corse vere del 26/12/2026** (tool 5.5.1, pypkjs 3.1.0, fw 4.44.3; `R6` con 4.48.3), nessun difetto né dello script né del C:

- `s21r`, tutti i passi, `R6` compreso: `ESITO: 0 problemi` in 1.244 s; 135 righe `rnd:` (53 in `R2`, 53 in `R6`, 29 in `R5`; 83 sono `fb`), tutte uguali agli attesi. Prima, `s21p` (solo `R2`): 107 s;
- poi il controllo delle righe `luma(` in `round_parse.py` (autotest: 152 prove) e di nuovo i passi che lo usano: `s21r2` (`R2`, 110 s) e `s21r3` (`R5 R6`, 320 s), 0 problemi;
  51 righe `luma(` su 51 giuste;
- `kill` durante la sync di `R3` e durante la build di prova di `R6`: uscita 130 dopo 3 s, nessun emulatore, dev server o porta rimasti.

Insidie viste: `processi residui dopo pebble kill` può nominare un `galleria_devserver.py --selftest` lanciato da un `make -C test` di un altro, che non dà
fastidio (usa una porta libera, non la 8765); gli stessi salti di `R3` tornano alle stesse foto e agli stessi blocchi in ogni corsa (`s21r`, `s21r3`).

## Codice macchina invariato (`elf_equiv.py`, S21)

Per un cambio che riguarda una piattaforma sola (il Round 2, sotto `#if defined(PBL_ROUND)`): dimostra che le altre sono rimaste
com'erano, senza emulatore. `equivalenza git:0ec5ac3 apps/galleria --lavoro <cartella fuori dal repo>` compila due copie in cui
`APP_LOG` riceve 0 al posto di `__LINE__` e confronta `.text`, `.data`, `.got` e la dimensione di `.bss` (~8 s; uscita 0 =
equivalenti, 1 = diversi con le funzioni cambiate, 2 = errore). `confronta <build A> <build B> --simboli` è l'identità stretta di
due build già fatte: una riga aggiunta sopra un `APP_LOG` la fa fallire anche se la logica è la stessa. `sezioni <build>` stampa
dimensioni e SHA-256. Non guarda PKJS, risorse e header (la versione dell'app è lì: `pebble-app.bin` cambia comunque). Non
sostituisce gli scatti. Riferimento della 1.3.0, fuori dal repo: `~/galleria-gate/s21-2026-12-26/rif-130/`.

## Confronto con un riferimento

I riferimenti (SDK 4.44, firmware 4.44.3) **stanno fuori dal repo**, sotto `~/galleria-gate/`. Footprint: 31.512 / 31.400 B la 1.3.0,
29.952 / 29.840 B le altre.

| Cartella | Che cosa | Con |
|---|---|---|
| `gate/af2a` e `gate/af2f` | core `all` (119 scatti, `looks` compreso) e flussi F1–F11: **i riferimenti per la 1.3.0** (25/12/2026) | tool 5.5.1; il numero di versione era ancora 1.2.0 |
| `s20-2026-12-24/banco/s20b` e `…/s20f` | core `all` (85 scatti) e flussi: **i riferimenti per la 1.2.0** | tool 5.5.1, `manifestVersion` 2 + Health |
| `sdk-2026-11-21/s20t` | core `all` (85 scatti) e flussi | tool 5.5.1, `manifestVersion` 1 |
| `sdk-2026-11-21/s18c` e `…/s18f` | core senza `tests`, `small`, `btoff` (78 scatti) e flussi: la 1.1.0 | tool 5.2.0, `manifestVersion` 1 |

**Dove quelle cartelle non ci sono** (altra macchina, clone del repo) il riferimento si fa da sé: prima del cambio una corsa di
`gate_core.sh` e una di `gate_flows.sh` sui sorgenti di partenza, `ESITO` a 0 e scatti guardati a occhio; poi il cambio,
un'etichetta nuova e il confronto fra le due. Di un riferimento servono `env.txt`, `build/`, `shots/` e `logs/` (core) e
`flows/SUMMARY.txt` (flussi), non `work/`.

```bash
O=~/galleria-gate/s20-2026-12-24/banco; N=~/galleria-gate/gate
python3 tools/gate/compare.py $O/s20b $N/s22a > $N/cmp.txt   # percorsi, o etichette sotto GATE_ROOT; terzo argomento = cartella d'uscita
grep -E '^(Identici|Del gate|Foto lette|- log confrontati|- righe)|\*\*tutte\*\*' $N/cmp.txt
diff <(grep -vE '^(#|F8)' $O/s20f/flows/SUMMARY.txt) <(grep -vE '^(#|F8|F9|F1[01]|AF0)' $N/s22f/flows/SUMMARY.txt)
```

`compare.py` scrive `REPORT.md` e un `diff_<nome>.png` per ogni scatto diverso in `$GATE_ROOT/cmp_<A>_<B>/`; esce con 0 anche
con differenze, 2 se una cartella non è una corsa. Stampa su stdout l'intero rapporto (decine di KB): mandarlo su file e leggere
prima le righe che dà quel `grep`: scatti («Identici», «Foto lette», «Del gate»), avvisi di build nuovi (**0**), log dell'heap
confrontati con le righe «tutte», errori nuovi (**0**), righe `look:` fuori posto (**0**). Come leggerlo:

- **Scatti**: i 72 di `default` + `variants` sono a ora fissa e devono essere identici. `seed` ne aggiunge 6 che non
  fanno fede: i quattro `seed_*_tap*` sono presi all'ora del PC e, nel confronto del 22/11/2026, è cambiato anche
  `m_flint` (causa non indagata). Il verde è la riga «**Del gate … identici 72 su 72**», non «diversi: 0»: uno scatto perso
  sta fra i «mancanti». La riga «Identici» conta tutti gli scatti (78 con `seed`, 85 con `all`): `all` contro `s18c` dà
  «in piu' … 41» (4 di `small`, 3 di `btoff`, 34 di `looks`), ed è normale (contro `s20b`: 34). La riga «Foto lette dall'album»
  conta a parte `m_emery` e `m_flint`: dal persist, non dalle demo, che i 72 non provano; contro `s20b` dev'essere 2 su 2. Con una sola piattaforma in `GATE_PLATS`, contro un riferimento
  completo, il verde è **51 su 72** (`emery`) o **21 su 72** (`flint`), con «diversi: 0» e fra i «mancanti» solo scatti dell'altra.
- **Build**: lo SHA di `pebble-app.bin` cambia a ogni build (contiene un orario); contano `.text`, `.data`, `.bss`. Il
  «+256» è la costante del vecchio 4.33.1, tenuta per i riferimenti: il «Total footprint in RAM» vero è in
  `memory_usage.txt` e nelle chiavi `ram_*` di F0.
  «Avvisi nei log di build»: le build che il riferimento non ha (`lk_*`) hanno una riga ciascuna, con 2 avvisi noti del linker («LOAD
  segment with RWX permissions», uguali nella 1.2.0), e la riga «righe d'avviso mai viste…», che conta **tutte** le build della corsa nuova, deve dire **0**: se no, i log e gli avvisi sono elencati sopra. L'avviso RWX vale come noto anche per una piattaforma che il riferimento non ha (S21: `build/gabbro/`, una riga per build); ogni altro avviso no. Il resto dev'essere vuoto (il percorso della copia è già tolto dal confronto), salvo la riga «non
  confrontabile» per `galleria_clean.log` (una delle due corse non ha ricompilato: vedi §Uscite) e le righe «manca in …» se una
  corsa ha fatto meno passi dell'altra.
  Con tre piattaforme in `package.json` (S21), contro un riferimento che ne ha due, sono **attese** per le build di Galleria tre note: `appinfo.json` (`targetPlatforms`, le risorse demo di `gabbro` in `resources.media`, `versionLabel`), i
  file `gabbro/…` in più nel `.pbw`, il blocco MEMORY USAGE con `GABBRO` in più. I numeri di emery e flint lì dentro devono restare uguali.
- **Heap**: «Heap libero dopo il primo render» deve dire «con heap diverso: **0**» se i sorgenti C non
  cambiano. Con `all` e le due piattaforme, contro `s20b`, i log confrontati devono essere **37** (25 emery, 12 flint): se sono meno
  un log è sparito. Se il C cambia, il verde è la tabella sotto: differenza quasi uguale per ogni piattaforma e disposizione, con
  un'escursione di pochi byte. Dalla 1.2.0 a AF (`af1a` e `af2a` contro `s20b`) l'atteso è **fra −1.592 e −1.608 B**, escursione 16: 1.560 B di
  statico, 32 di outbox, il resto dall'allineamento a 8 B e dallo statico un po' diverso delle build con define. Un calo più grande, anche
  se uniforme, è da spiegare; il minimo assoluto lo controllano le soglie di D220. Contro `s18c` e
  `s20t` una riga «assente» per `dyn_l2_anton_flint.log` è nota: lì la watchface si era riavviata durante il passo.
  Fra **due corse che hanno entrambe il passo `looks`**, `lk_p2_emery` e `lk_p3_flint` possono avere un heap diverso al primo render
  anche se il C non è cambiato: la prima foto mostrata dipende dalla mezz'ora dell'orologio del PC all'avvio (`rot(init) … slot=1`
  in una corsa, `slot=0` nell'altra) e le due foto hanno disposizioni diverse. I valori di `heap shake` dello stesso passo restano
  identici. Misurato `af1a` → `af2a` (`~/galleria-gate/gate/cmp_af1a_af2a.txt`): 115 scatti comuni su 115 identici, heap uguale in
  43 log su 45, `lk_p2_emery` +4.404 B e `lk_p3_flint` +468 B.
- **Errori**: la sezione «Errori, avvisi e App fault solo in …» li elenca **tutti**, senza tagli, e deve dire **0**. I log non
  portano il livello di `APP_LOG`: si riconoscono dalle parole (`BAD` in `compare.py`), quindi un avviso con parole nuove va
  aggiunto lì (`test_logstats.py` controlla che ogni formato ERROR/WARNING di `src/c` sia riconosciuto). Righe uguali a parte slot,
  offset, heap, ms e CRC contano come la stessa; messaggio, codice e valore di ritorno invece distinguono. Un log che il riferimento non ha (`lk_*`) si confronta con gli errori di tutto il riferimento.
- **Aspetti per foto**: righe `look:` e `record schema 3` fuori dai log `lk_*`: **0** (D216).
- **`sync: open`**: inbox e outbox delle due corse; dalla 1.2.0 a AF l'atteso è `4153/146` → `4153/177` e `3129/146` → `3129/177`.
- **Log**: ancora spesso «DIVERSO», per la foto demo dell'ora del PC e il numero di tick; numeri di riga dei sorgenti, heap, ms,
  outbox e minuto di `rot(` sono tolti o coperti da `N`. I diff sono tagliati a 60 righe: per gli errori c'è la sezione sopra. Con `manifestVersion` 2 e pypkjs ≥ 3.1.0 è atteso l'avviso di `localhost` descritto sotto,
  **una volta per ogni avvio del PKJS** (42 righe in `s20b`): contro `s18c` e `s20t` compare come riga nuova.
- **Contro la 1.3.0** (`af2a`, `af2f`), se il C di emery e flint non cambia: 72 su 72, 2 su 2, **45** log dell'heap con heap diverso **0** (tollerati solo `lk_p2_emery` e
  `lk_p3_flint`, qui sopra), 0 avvisi, errori e righe `look:` nuovi; `sync: open` uguale. Per i flussi, `diff` dei due `SUMMARY.txt` interi senza `#` e F8: atteso diverso solo `js=` in F0.
- **Flussi**: F8 sono tempi. In F0 `mver`, `perm` e `js` cambiano con il manifest e con il JavaScript; con AF anche `appkeys` (17 → 18),
  `bin_*` e `ram_*`, mentre `res_*` resta uguale; in F6 cambiano `page_px` e `cfg_open`. I `px` di F1, F2, F4–F7 devono restare uguali.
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
