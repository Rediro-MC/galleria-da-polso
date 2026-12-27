# CLAUDE.md — app **Galleria** (`apps/galleria`)

Watchface per Pebble Time 2 (`emery`) + Pebble 2 Duo (`flint`): foto dal telefono a rotazione come sfondo,
ora grande e nitida, colore testo automatico. C'è anche il Pebble Round 2 (`gabbro`, 260×260 rotondo): la foto (blocco 2),
l'ora (blocco 3, S22) e la pagina sul telefono (blocco 4, S23) ci sono, nello store dalla 1.4.0 ma visti **solo in emulatore**. Valgono **tutte** le regole di
`../../CLAUDE.md` (root); qui solo ciò che è specifico dell'app. I numeri qui sotto sono l'**ultima misura verificata (sessione S22,
26/12/2026: SDK 4.44, heap in emulatore con fw 4.44.3; in S23 il C non è cambiato)** e riguardano la **1.4.0**, quella online. Il codice macchina
di emery e flint **non è più** quello della **1.3.0** (aspetto dell'ora foto per foto, D222): cambia il solo `storage.c`, senza la conversione dei dati
di settembre (D239, −632 B). **Online c'è la 1.4.0**, pubblicata il 27/12/2026 alle 20:17 (S24, D278) senza la prova sul telefono (D279), con dentro
gli aspetti per foto (la 1.3.0 non è mai uscita da sola, D247) e il Round 2. **Mai provata su un orologio o un telefono veri**: la prova con l'app dello store
spetta all'utente e l'esito non è ancora noto. Prima c'era la 1.2.0, senza gli aspetti per foto: il suo C è
quello della 1.1.0 (D192); il 25/12/2026 la 1.1.0 e la 1.2.0 hanno girato sul Pebble Time 2 dell'utente, PebbleOS 4.48.3 e
telefono Android, con una foto sola (che cosa si è visto e che cosa no è in fondo a questo file). La fonte unica dei numeri, con la loro storia, sono `PIANO.md` §5 e `../../docs/design/galleria.md` §8, non questo file.

## Da leggere a inizio sessione
1. `PIANO.md` (piano a sessioni: fare la sessione indicata in §8 "Stato", una per volta) e `../../docs/CONTINUA-QUI.md`.
2. `../../docs/design/galleria.md` (scelte di design, wireframe, modello dati, protocollo, budget) e
   `../../docs/design/README.md` (indice dei documenti di design, dal 17/09/2026: quale documento vale per quale
   sessione e quali sono storici o bozze sospese).
3. Per il multilingua: `../../docs/design/galleria-s10-i18n.md` (D31–D38, glossario di traduzione),
   `../../docs/design/galleria-s11-lingue-es-pt.md` (D39–D42: spagnolo e portoghese) e `i18n/README.md`.
4. Per l'anteprima nella config page: `../../docs/design/galleria-s12-anteprima.md` (D43–D48: tetto della pagina
   a 96 KB, URL in base64, maschere delle cifre, che cosa mostra l'anteprima).
5. Per la config page **di oggi**: `../../docs/design/galleria-s13-ux-casual.md` §2 (principi e lessico), §3 (struttura),
   §13 (D80–D103 struttura), §14 (D104–D125 flusso della foto), §15 (D126–D135, UX-4: gate sul telefono, note di design,
   store, lettura pre-gate del 17/09); il gate sul telefono è `../../docs/design/galleria-s13-ux4-gate-telefono.md`.
6. Per la **1.1.0** (S18: mese in automatico, impostazioni e telefono nuovo, batteria, testi, release con l'SDK 4.44):
   `../../docs/design/galleria-s18-release-110.md` (§3 protocollo, §7 residui e limiti, §8 release, §9 decisioni D168–D180).
7. Per il **blocco 1** (S20, 1.2.0: un solo SDK, pebble-tool 5.5.1, permessi nuovi):
   `../../docs/design/galleria-s20-base-nuova-120.md` (§1 decisioni D185–D204, §2 contratti, §3 gate, §5 risultati: banco verde, 1.2.0 pubblicata il 24/12/2026 e prova su Android con l'app dello store, D204, fatta il 25/12/2026) e il runbook della
   prova sul telefono, `../../docs/design/galleria-s20-prova-android.md`. Per i **blocchi successivi** (S21–S24, Pebble Round 2):
   `../../docs/design/galleria-s19-piano-blocchi.md` (§3 regole comuni, §4 blocchi, §5 decisioni dell'utente: le domande 1–7
   hanno risposta, D185–D191; per la 8 e la 10 l'orchestratore ha preso l'opzione consigliata, D224 e D225; le altre, 9 e 11–16, hanno
   risposta dal 26/12/2026: D238–D246, nella specifica al punto 10).
8. Per la **1.3.0** (aspetto dell'ora foto per foto: sessione AF, 25/12/2026, fuori dal piano S19 e prima del blocco 2; mai uscita da sola, è nella 1.4.0):
   `../../docs/design/galleria-af-aspetto-per-foto.md` (§1 decisioni D205–D222, §2 contratto C, §3 PKJS, §4 pagina, §5 prove, §7
   domande per l'utente). Da leggere prima di toccare persist, protocollo, `ui_time.c` o la sezione «Aspetto dell'ora» della pagina.
9. Per il **blocco 2** (S21, 1.4.0, nata sul ramo `round2` e da S24 su `main`: la foto sul Pebble Round 2):
   `../../docs/design/galleria-s21-round2.md` (§1 decisioni D223–D237, §3 formato raw6r, §4 orologio, §5 telefono, §8 gate e soglie, §9 che cosa manca).
10. Per il **blocco 3** (S22, stesso ramo e stessa versione: l'ora dentro il cerchio, via la conversione dello schema 1, build di prova per la robustezza):
   `../../docs/design/galleria-s22-round2-ora.md` (§1 decisioni D238–D259, §3 geometria, §4 C e build di prova, §5 persist, §7 robustezza, §8 gate, §9 che
   cosa resta dichiarato). Da leggere prima di toccare `ui_time.c`, `ui_time_rnd.h`, `storage.c` o `gal_chk.h`.
11. Per il **blocco 4** (S23, stesso ramo e stessa versione: la pagina sul telefono per il Round 2, due orologi sullo stesso telefono, via l'avviso di avvio lento):
   `../../docs/design/galleria-s23-round2-pagina.md` (§1 decisioni D260–D277, §3–§5 foto, pagina e anteprima, §6 due orologi, §7 testi, §10 gate, §6.5 e §11 che cosa
   resta dichiarato). Da leggere prima di toccare la pagina, `album.js` o `index.js`.
12. Per il **blocco 5** (S24, 27/12/2026: release 1.4.0 nello store, collaudo della candidata, screenshot e testi):
   `../../docs/design/galleria-s24-release-140.md` (decisioni D278–D286). Da leggere prima di preparare una release.

## Comandi
```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh
cd ~/ProgettiClaude/Pebble/apps/galleria
pebble build 2>&1 | grep -A4 "MEMORY USAGE"            # annotare in PIANO.md §5; SDK attivo 4.44 = sviluppo E release (parte solo su fw ≥ 4.44.3)
pebble clean && pebble build                             # S18/D168: build di RELEASE = SDK attivo 4.44, senza GALLERIA_DEFINES, solo da `main`: controllo e passi in store/PUBLISH.md
#   (S20/D192: si pubblica il file CONGELATO nato da questa build, con il suo SHA-256, senza ricompilare)
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health --expect-platforms emery,flint,gabbro --max-fw-min 4.44.3 --expect-version 1.4.0 --expect-uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 build/galleria.pbw   # D170, D201, attese di S20: uscita 0
#   questo è il controllo di SVILUPPO (1.4.0, D223). La RELEASE si fa da `main`, con le stesse attese (S24: `round2` è unito a `main`, `emery,flint,gabbro`),
#   ma sul file congelato. La 1.4.0 è online dal 27/12/2026: la release dopo vuole un numero nuovo, in `package.json` e in `--expect-version`
pebble install --emulator emery --logs                   # emulatore fresco: la watchface parte
pebble screenshot --emulator emery --no-open shot_emery.png
pebble install --emulator flint && pebble screenshot --emulator flint --no-open shot_flint.png
pebble install --emulator gabbro && pebble screenshot --emulator gabbro --no-open shot_gabbro.png   # S22: l'ora sta tutta nel cerchio; se è tagliata è un difetto
pebble emu-set-timeline-quick-view on --emulator emery   # Quick View (peek 59 px su emery; su gabbro copre le righe 161–219 e sotto, da 220, la foto si vede ancora)
pebble emu-time-format --format 12h --emulator emery     # 12h|24h (NON "12"/"24": fallisce in silenzio)
pebble emu-tap --direction x+ --emulator emery           # shake → foto successiva (S4: log "rot(shake)")
make -C test                                             # uscita 0 in 184 s il 27/12/2026 (S23, con altri lavori in corso), 29 bersagli C. Tutto: test host (gcc) timefmt, crc,
#   photo_codec (+fixture), luma, look (AF: look.h), rotation, storage, storage_adv, sync_proto, model, datefmt, sync e sync_timing (lo stesso test_sync.c come build M; sync.c inalterato con lo shim AppMessage/dict; shim persist/timer/ui_fake in test/shim/; con SRC_DIR=<copia> usare anche
#   OUT=<altra dir> RELATIVO a test/: il target run-% antepone ./) + pyselftest (dentro anche `looks_parse.py` di `tools/gate/`, AF, e da S21 `round_parse.py`, `elf_equiv.py` e `tools/gen_round_table.py`, da S22 `tools/gen_sysfont_metrics.py`) + pagecheck (dal S18 PRIMA di jstest: un artefatto vecchio si scopre lì) + jstest (b64, album, formats (S21), motore sync con orologio finto, smoke, index_retry,
#   devstorage, devpage, pipeline, preview, page) + previewtest (S23) + devtest (dev server --selftest) + dumbtest (dbm.dumb + pebble kill, SIGTERM) + glosscheck (UX-4/D132,
#   tools/galleria_gloss_check.py: la tabella di docs/design/galleria-s10-i18n.md §3 deve coprire TUTTE le chiavi di messages.json con testi uguali parola
#   per parola: ogni chiave nuova o riscritta vuole la sua riga nella tabella) + logstats (galleria_logstats.py --selftest + test_logstats.py) + cards (test_cards.py).
#   S14/D140: in coda a `pagecheck` una tripwire testuale sull'alone automatico (`grep` di `>= LUMA_HALO_PCT` in ui_time.c e luma.c)
#   S18: accanto, la stessa cosa sul cablaggio C di D173 e D175 (7 `grep` su ui_time.c e main.c: prv_auto_month nella data, sonda su dicembre, log `mon=`, hook
#   AUTO_LANG, le due guardie della batteria): chi tocca quelle righe di proposito aggiorna il Makefile e rifà il collaudo in emulatore
#   S21: sempre in `pagecheck`, `gen_round_table.py --check`; la tripwire dell'alone conta DUE copie in luma.c; una nuova vuole `luma_compute_raw6r` in ui_time.c
#   alla riga subito dopo `#if defined(PBL_ROUND)`, dentro `prv_compute_luma`
#   S22: **ui_time.c si prova su PC**: `test_ui_time.c` compila ui_time.c, ui_time_rnd.h e ui_digits.c veri con un disegno finto (shim/ui/, shim/ui_gfx_fake.c), bersagli `test_ui_time` (emery),
#   `_flint`, `_round` e `_round_alarm` (guasto voluto: deve suonare). Pretende: inchiostro ad almeno 6 px dal bordo del cerchio (D252), nessun testo tagliato, nessun ERROR/WARNING, ridisegno
#   della fascia dentro la fascia. Chi sposta righe o fasce dell'ora aggiorna anche lui. Gli serve Pillow. main.c resta fuori: per lui ci sono solo le `grep` qui sopra
make -C test geo-round                                   # S22: programma `ui_time_geo_round`, scrive le stesse righe `geo:` dell'orologio; lo usa gate_round.sh per il confronto
make -C test ctest                                       # solo i 29 bersagli C e geo-round (S21, 25 bersagli: 38,8 s, circa 7 s con -j8). `_round` = lo stesso test compilato come su gabbro, con AddressSanitizer
#   e UBSan (`SAN_FLAGS= OUT=<altra dir>` li toglie; in CI sono obbligatori); test_photo_round = ui_photo_rnd.c inalterato con un framebuffer rotondo finto
make -C test previewtest                                 # S23/D266, dentro `all`: l'anteprima della pagina contro `ui_time.c` vero compilato su PC, pixel per pixel, sulle tre piattaforme (vuole Pillow)
make -C test mutants                                     # S12, S23: 89 difetti voluti in `preview.js` e `pipeline.js`, tutti da scoprire; ~25 s, FUORI da `all`
(cd test && GAL_SEZIONI='^R2' NODE_PATH=shim node test_page.js)   # S23/D271: solo le sezioni con quel nome (qui il Round 2); un giro parziale esce SEMPRE con 3, non vale come verde
make -C test csptest                                     # S20/D196, S23: config page con e senza la CSP dell'app Pebble (manifest 2) in Firefox headless, su emery, flint e gabbro, ~28 s, FUORI da `all`;
#   da rifare a ogni modifica della pagina; la prima volta scarica realm_guard.js (GPL, mai nel repo); se fallisce, make esce sempre con 2: guardare la sua ultima riga, `Error 1` = pagina diversa o rotta, `Error 2` = manca un prerequisito; non è la WebView di Android
../../tools/gate/gate_core.sh s24a all                    # S20: gate ripetibile in emulatore (~1 ora, emulatore in ESCLUSIVA, fa `pebble wipe`; porta 8765 libera; in background).
#   Etichetta (qui s24a, s24f, s24r) sempre nuova; uscite in ~/galleria-gate/gate/; verde = ultima riga `ESITO: 0 problemi`; per fermarlo `kill <PID>` (uscita 130)
#   AF: `af2a` 3.586 s (59 min 46 s), di cui 957 s il passo nuovo `looks` (aspetti per foto; da solo: `gate_core.sh <etichetta> looks`).
#   S23, a C fermo: `s23a` (senza `tests`) 0 problemi in 3.515 s, 119 scatti su 119 identici a `s22a`; `s23r` 0 problemi in 2.624 s; `s23f` 0 passi falliti in 866 s
#   S22: `s22a`, tutti i passi tranne `tests`, `ESITO: 0 problemi` in 3.612 s. 119 PNG attesi = 85 + 34 `lk_*`. In fondo controlla le soglie di D220 (§Vincoli, Budget); da sole:
#   `python3 ../../tools/gate/looks_parse.py soglie ~/galleria-gate/gate/<etichetta> emery flint`
#   S21: con tre piattaforme in `package.json` gate_core.sh e gate_flows.sh restano su emery e flint; per gabbro c'è gate_round.sh, mai gate_flows.sh (il suo dev server non dà il raw6r)
../../tools/gate/gate_round.sh s24r                       # S21/D234, S22: collaudo di gabbro, passi R1 RL R2 R3 R4 R5 T0 T1 T2 T3 T4 T5 T6 T8 R6 T7 (o solo quelli scritti dopo l'etichetta); stesse regole di
#   gate_core.sh, ma si ferma subito se un emulatore è già acceso; esito nell'ultima riga di <etichetta>/round/round.log. I passi R da soli, in S21: 1.244 s
#   S22: T0–T8 = l'ora dentro il cerchio (T0 guasto voluto, T1 disposizioni × font, T2 stili, T3 lingue, T4 batteria e Bluetooth, T5 contatore di sync, T6 testo grande, T7 fogli di scatti
#   **da guardare**, T8 foto demo, rifatto da R6 sulla 4.48.3): ogni disegno con `ink:` `min` ≥ 6 e `bad=0`, e righe `geo:` uguali a quelle del programma host. `s22r2`: `ESITO: 0 problemi` in 2.593 s
#   S24: R6 sulla 4.48.4 = `GATE_FW_IMG=~/galleria-gate/fw-img/v4.48.4 ../../tools/gate/gate_round.sh <etichetta> R6` (`s24r6`: 0 problemi in 387 s); senza GATE_FW_IMG usa la 4.48.3
#   `NO_SPACE` a ogni foto o «App install failed.» = è finito lo spazio dell'emulatore, non un difetto dell'app né dell'orologio vero: `pebble wipe`. Lo script conta le pagine libere e avvisa (sotto 850)
../../tools/gate/gate_round.sh s24p P1 P2 P3 P5 P4        # S23/D272: la PAGINA vera manda foto al Round 2, byte per byte (`P5` prima di `P4`; 218 s in `s23p`). Gira SOLO se scritto; vuole Firefox e geckodriver
../../tools/gate/gate_round.sh s24d D0 D1 D2 D3 D4 D5 D6 D7 D8   # S23: un telefono, due orologi (Time 2 e Round 2), partendo dalla 1.2.0 congelata; sempre insieme e in ordine (280 s in `s23d`). SOLO se scritto
../../tools/gate/gate_round.sh s24b RB                    # S22/D253: robustezza su gabbro, emery e flint, una creazione negata per volta; gira SOLO se scritto. Atteso: mai `NULLCHK` né
#   `App fault`. Guardare anche `foglio_rb_*.png`: un'ora che sparisce senza errori non la vede nessun criterio. `s22b`: 60 corse, 0 problemi in 853 s; con `GATE_ROBUST_IO="1 2 3 4"` 72 corse in 975 s (`s22b2`)
python3 ../../tools/gate/elf_equiv.py confronta ~/galleria-gate/s22-2026-12-26/rif-s22/apps/galleria/build build   # D229, D250: `.text`, `.data`, `.got` di emery e flint identiche
#   al riferimento `rif-s22` (la 1.3.0 meno la conversione dello schema 1; fuori dal repo)? Pochi secondi, senza emulatore, su una build pulita senza define; verde = `ESITO: IDENTICI su emery, flint`; `--simboli` dice in quali funzioni cadono le differenze
python3 ../../tools/gate/elf_equiv.py oggetti ~/galleria-gate/s21-2026-12-26/rif-130/apps/galleria/build build --attesi storage --nuovi round_geom,ui_photo_rnd,gal_chk
#   S22: contro la 1.3.0, file oggetto per file oggetto; verde = `COME DICHIARATO`. Se cambia un file di proposito, dichiararlo in `--attesi`
../../tools/gate/gate_flows.sh s24f                       # i flussi F0–F11 del telefono finto (`af2f` 863 s = 14 min 23 s; S22: `s22f` 874 s); verde = `ESITO: 0 passi falliti` (un `App fault` nel log dà `KO`)
#   AF: 32 righe in SUMMARY.txt = le 12 di prima (F0–F8) + F9.0–F9.8, F10.0–F10.3, F11.0–F11.5 (aspetto dato e tolto, foto nuova con aspetto, 1.2.0 → oggi → 1.2.0 → oggi)
#   + `AF0` (nessuna traccia di aspetti in F1–F7)
#   S23: `gate_flows.sh <etichetta> F4 F6 F6.flint` = la pagina vera su emery e sul Duo; `F6.flint` gira SOLO se scritto; F6 si confronta con `s22f` solo se prima gira F4.
#   `s23f1` (senza F6): 0 passi falliti in 904 s; contro `s22f`, nella corsa completa `s23f`, cambiano solo `js=` in F0, `cfg_open` in F6 e i tempi di F8
D=~/galleria-gate/salva; mkdir -p $D && curl -s -o $D/save.json http://127.0.0.1:8765/save.json && python3 ../../tools/gate/estrai_save.py $D/save.json $D/foto
#   S23: le foto dell'ultimo Salva della pagina, in file, FUORI dal repo (`save.json` le contiene; git lo ignora dal 27/12/2026, i file estratti no); da fare PRIMA di fermare il dev server
python3 ../../tools/gate/compare.py s22a s24a > ~/galleria-gate/gate/cmp.txt
#   S22: finché il C di emery e flint è quello di oggi il riferimento è `s22a` (in ~/galleria-gate/gate/), con heap diverso atteso 0. Contro `s21a` o `af2a` (il C della 1.3.0) l'atteso è
#   119 scatti su 119 identici e tutti e 45 i log con 632 B di heap in più (tre con 640); solo contro `af2a` fanno eccezione `lk_p2_emery` (−3.772 B) e `lk_p3_flint` (+164 B)
#   verde = «Del gate … identici 72 su 72», «Foto lette dall'album» 2 su 2, 0 avvisi di build nuovi, 0 errori nuovi, 0 righe `look:` fuori posto. Heap: «con heap
#   diverso: 0» vale SOLO se il C non è cambiato rispetto al riferimento; la 1.3.0 contro s20b (1.2.0) dava 37 log (25 emery, 12 flint), tutti
#   fra −1.592 e −1.608 B (`af1a` e `af2a`); con i sorgenti di S22, che hanno 632 B di heap in più della 1.3.0, il calo contro s20b si riduce di altrettanto (`s22a`: fra −960 e −976 B, tutti e 37 i log): una differenza diversa è da spiegare. Fra due corse con `looks` possono differire `lk_p2_emery` e `lk_p3_flint`: la prima foto dipende
#   dalla mezz'ora del PC. `compare.py` esce con 0 anche con differenze: leggere le righe. Riferimenti della 1.2.0, fuori dal repo: s20b (scatti) e, lì
#   accanto, s20f (flussi: `diff` dei due SUMMARY.txt); comandi interi, variabili e differenze attese in tools/gate/README.md
../../tools/gate/fw_release.sh start emery ~/galleria-gate/fw-img/v4.48.3 [--ritardo 40]   # S20/D202: un .pbw su un PebbleOS più nuovo di quello dell'SDK (provati: 4.48.3 e, in S24, 4.48.4);
#   stampa i comandi `--qemu` da usare; --ritardo 40 solo per la sync delle foto; si chiude con `fw_release.sh stop tutti`, non con `pebble kill`; immagini e limiti: README lì. Immagini 4.48.3 di emery, flint e gabbro
#   già scaricate in ~/galleria-gate/s19-2026-12-24/verifica/fw-4483/img (26/12/2026: in fw-img/v4.48.3 ci sono solo quelle di gabbro);
#   S24: quelle della 4.48.4, per tutte e tre le piattaforme, sono in ~/galleria-gate/fw-img/v4.48.4
python3 test/gen_sync_fixture.py                         # rigenera test/fixture_photo.js (foto sintetica raw6/raw1/raw6r in base64url per i test node; --check la verifica)
python3 ../../tools/galleria_devserver.py --album a.jpg b.jpg [--scenario seq|dup|crc|interrupt] [--settings '{"font":1}']
#   S5b: dev server = config page dell'emulatore (porta 8765; tools/README.md §11; --dump-page/--dump-json per i test; fermarlo con il PID,
#   non con `pkill -f` da una Bash che contiene lo stesso testo: uccide la shell)
#   pebble wipe && pebble install --emulator emery --logs → il PKJS legge /state.json, scarica le foto a richiesta e le sincronizza (log "[album]"/"[dev]"/"[sync]")
#   S20: con il manifest 2 il log dell'emulatore ha una volta per avvio `WARN: localhost is on the local network…`: attesa e innocua (src/pkjs/CLAUDE.md)
#   S20: `ps` e i log di `pebble … -v` contengono il token dell'account: regola in ../../CLAUDE.md
#   S18: `--settings` con valori uguali ai correnti non manda più SETTINGS; con `--settings`, o dopo un Salva della PAGINA DI PROVA con le impostazioni, il server
#   ripropone tutti i campi a ogni `ready` (può partire un SETTINGS non chiesto); un Salva della config page vera in relay no: per provare «Salva senza tocchi»
#   usare la relay SENZA `--settings` (tools/README.md §11)
#   AF: `--looks '{"1": [1, 4, -1, -1]}'` (con `--album`) dà alla foto dello slot 1 «Ora grande» e Francois One: [layout, font, digit_style, text_color], −1 = come le
#   altre. Per toglierlo quattro −1: riavviare il server senza `--looks` lo lascia com'è
#   S21/D232, gabbro: `--formats raw6,raw1,raw6r --album …`: senza, le foto di `--album` non arrivano a un Round 2. Vale solo per loro: quelle aggiunte dalla pagina vera passano sempre (S23/D270)
BROWSER=true pebble emu-app-config --emulator emery &     # apre (senza browser) il ritorno della pagina: curl -X POST localhost:8765/save -d '{...}'
#   poi curl "localhost:<porta ss -ltnp>/close?<token>" (vedi PIANO §4 S5b)
rm ~/.local/share/pebble-sdk/4.44/emery/qemu_spi_flash.bin   # orologio azzerato con album del "telefono" intatto (pebble wipe cancella anche il localStorage di pypkjs)
#   S17: i dati dell'emulatore stanno sotto la versione dell'SDK ATTIVO (4.44: con un SDK nuovo l'album del "telefono" riparte vuoto; wipe
#   tocca solo quella)
GALLERIA_DEFINES="GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_OUTLINE=1" pebble build   # define di test (wscript): demo 2 fissa (album vuoto), alone forzato;
#   anche GALLERIA_DEBUG_TEXT_COLOR=3 (giallo)/4 (Oxford), GALLERIA_DEBUG_BT_OFF, GALLERIA_DEBUG_PERSIST, GALLERIA_DEBUG_OUTBOX=100 (outbox troppo
#   piccola → WARNING tripwire `dict_write -> 2, msg 2 incompleto`, HELLO con SETTINGS ma senza SLOTS né LOOKS: per il
#   telefono è un orologio senza foto e che non capisce gli aspetti, AF)
GALLERIA_DEFINES="GALLERIA_DEBUG_ROUND=1" pebble build    # S21/D234, solo gabbro: dopo la foto rilegge il framebuffer e scrive `rnd: tab|res|fb … bad=`: atteso `bad=0` e i CRC calcolati da
#   tools/gate/round_parse.py; =2 mette un guasto voluto e `bad` DEVE uscire diverso da 0; mai con GALLERIA_DEBUG_TIMING. `rnd: tab` va riguardata a ogni SDK nuovo
GALLERIA_DEFINES="GALLERIA_DEBUG_GEOM=1 GALLERIA_DEBUG_INK=1" pebble build   # S22/D254, solo gabbro, mai con GALLERIA_DEBUG_TIMING. `pebble wipe` prima, se l'emulatore ha foto con un aspetto
#   proprio: vincono sulle define di disposizione e font. Formato delle righe: specifica S22 §4.3
#   GALLERIA_DEBUG_GEOM=1 posizioni calcolate (righe `geo:`, solo quando cambiano); =2 guasto voluto: cifre 40 px più a destra
#   GALLERIA_DEBUG_INK=1 inchiostro riletto dal framebuffer a ogni disegno (riga `ink:`; atteso `min` ≥ 6 e `bad=0`); esatto solo su una foto a tinta unita di un colore che il testo non usa
#   GALLERIA_DEBUG_CS=3 finge il testo grande dell'orologio: il comando dell'emulatore sul rotondo lo rifiuta
GALLERIA_DEFINES="GALLERIA_DEBUG_CHK=1 GALLERIA_DEBUG_FAIL=4" pebble build   # S22/D253, tutte le piattaforme: robustezza (`gal_chk.h`); circa 5 KB in più, le soglie di memoria non valgono
#   GALLERIA_DEBUG_CHK=1 scrive `NULLCHK <funzione> <file>:<riga>` se l'SDK riceve NULL (atteso: mai; in emulatore un NULL passa in silenzio, sull'orologio vero no); =2 anche ogni creazione e ogni chiamata di I/O contata (`CHK n=`, `CHK io=`)
#   GALLERIA_DEBUG_FAIL=N nega la N-esima creazione (all'avvio sono 7, 5 con il font di sistema); GALLERIA_DEBUG_FAIL_TO=M le nega da N a M
#   GALLERIA_DEBUG_FAILIO=N nega la N-esima chiamata di risorse, persist o AppMessage. Le tre FAIL* solo insieme a GALLERIA_DEBUG_CHK, altrimenti la build si ferma
GALLERIA_DEFINES="GALLERIA_DEBUG_SEED=1 GALLERIA_DEBUG_INTERVAL=1" pebble build   # S4: copia le demo in persist (slot 0/1, =2 riscrive) + rotazione ogni minuto
#   anche GALLERIA_DEBUG_ORDER=1 (casuale), GALLERIA_DEBUG_SETTINGS_SAVE=1 (salva in persist gli hook FONT/LAYOUT/…: poi una build normale li rilegge),
#   GALLERIA_DEBUG_CORRUPT_SLOT=1 (chunk 0 dello slot 1 alterato in lettura → CRC MISMATCH → fallback allo slot successivo)
python3 ../../tools/photo_prep.py --out resources/photos --name demo_1 --stats --preview --preview-dir /tmp/prep foto.jpg   # foto → raw6+raw1 (tools/README.md §9)
#   S21: `--formats raw6,raw1,raw6r` fa anche il raw6r, dal quadrato dentro il ritaglio chiesto; `--formats raw6r` da solo non tocca gli altri due file
#   S22: `--stats` per il tondo valuta le fasce nuove dell'ora, righe 47..148 («Ora in alto») e 108..209 («Ora in basso»)
python3 ../../tools/gen_round_table.py [--check]         # S21/D227: scrive src/c/round_table.h, le righe del cerchio, dalla fonte unica tools/round_geom.py
python3 ../../tools/gen_sysfont_metrics.py [--check]     # S22: scrive test/shim/sysfont_metrics.h, le misure (mai i pixel) dei font di sistema, dalla flash dell'SDK installato; si ferma se un SDK nuovo li cambia
~/.local/share/uv/tools/pebble-tool/bin/python ../../tools/gen_digits.py --fonts-dir resources/fonts --out resources/digits --header src/c/digit_metrics.h --fit-width --no-colon-b --pack --masks-js src/pkjs/digit_masks.js
#   strip cifre + digit_metrics.h + MASCHERE per l'anteprima (S12/D45, 121.107 B: la stima di ~26 KB della spec valeva per UN font), comando
#   CANONICO: --check con le stesse opzioni verifica tabella e modulo (dentro pagecheck); --selftest 63 controlli
GALLERIA_DEFINES="GALLERIA_DEBUG_LAYOUT=1 GALLERIA_DEBUG_FONT=4 GALLERIA_DEBUG_STYLE=2" pebble build   # layout B con Francois One trasparente 3D
#   GALLERIA_DEBUG_LAYOUT (S14/D136): 0 A «Ora in alto», 1 B «Ora grande», 2 A in basso «Ora in basso» (=2 per gli screenshot s14_*_l2_*);
#   GALLERIA_DEBUG_FONT: 0 Anton, 1 Bebas, 2 Barlow, 3 LECO, 4 Francois One, 5 Staatliches; GALLERIA_DEBUG_STYLE (S8-stile): 0 pieno, 1 trasparente,
#   2 trasparente 3D, 3 pieno 3D (su flint 2 vale 1 e 3 vale 0, D26); GALLERIA_DEBUG_LANG (S10/D31, S11/D39): 0 auto (strftime del firmware, mese secondo D173),
#   1 en, 2 it, 3 de, 4 fr, 5 es, 6 pt → data da datefmt.c e separatore delle migliaia
GALLERIA_DEFINES="GALLERIA_DEBUG_AUTO_LANG=2" pebble build   # S18/D173: lingua automatica FINTA (1 en, 2 it, 3 de, 4 fr, 5 es, 6 pt): finge la lingua del locale
#   per il mese e per il separatore delle migliaia (l'emulatore è en_US: il giorno resta inglese, «Thu 24 Dic»); senza effetto con GALLERIA_DEBUG_LANG ≠ 0
GALLERIA_DEFINES="GALLERIA_DEBUG_SEED=1 GALLERIA_DEBUG_LOOK0=0x0013 GALLERIA_DEBUG_LOOK1=0x0076" pebble build   # AF/D214: un aspetto proprio alle foto degli slot 0 e 1
#   (parola di src/c/look.h: bit 0–1 layout+1, 2–4 font+1, 5–7 stile+1, 8–10 colore+1; campo 0 = come le altre). 0x0013 = «Ora in basso» + Font di sistema; 0x0076 =
#   «Ora grande» + Francois One + trasparente 3D; 0x0400 = solo giallo. A ogni avvio, dopo il seed; restano nel persist: una build normale li rilegge (`pebble wipe`)
GALLERIA_DEFINES="GALLERIA_LOG_VERBOSE=1 GALLERIA_DEBUG_HEAP=1 GALLERIA_DEBUG_TIMING=1" pebble build   # S7 (gal_log.h): LOGV = righe per chunk/strip/risorsa/bt;
#   LOGH = `heap <fase>` (services, unsub, qv, shake, sync_end); TIMING = `draw: mode=%u full=%d %d ms` per render e `tick: %d ms` per tick.
#   Log di produzione (≤ 80 car.): `sync: end s= c= n= commit photo ch max avg heap`, `sync: msg= f= -> act= out= code= off= st= heap`,
#   `photo: slot %u persist crc ok|MISMATCH %u ch %d ms heap u/f`, `luma(...): m= b= h= ph= w= bad=(w/b) mean= fg= halo=`,
#   `ui_time: cs= bt= loc= WxH unob= lay= font= mode= band=`, `ui_time: lang= sep= mon=` (S18: mon=f lingua forzata, t tabella, p pack),
#   `batt: %u%% chg= plug= up … min` (S18: solo all'avvio e quando percentuale, carica o spina cambiano),
#   `look: slot= raw= lay= font= sty= col=` e `storage: record schema 3 (looks)` (AF: solo se c'entra una foto con scelte sue; quando, in §Vincoli, Log)
python3 ../../tools/build_i18n.py                        # i18n/messages.json (148 chiavi × 6 lingue it, en, de, fr, es, pt; 46.249 B) → src/pkjs/i18n.js (42.743 B)
#   + test/fixture_i18n.js (ASCII, array nell'ORDINE del file); --check dentro pagecheck (PRIMA di quello della pagina) con la TRIPWIRE di lunghezza
#   D70 (liste OPTIONS 28/36 e LABELS 22 sul testo renderizzato, nessuna eccezione); --selftest 32 (anche in `make -C test pyselftest`)
python3 ../../tools/build_config_page.py                 # S6: inlina src/pkjs/config/ → src/pkjs/config_page.js (strip dei commenti; --check = make -C test pagecheck,
#   DA FARE PRIMA DI OGNI pebble build; --html-out per il browser: riscrive ANCHE config_page.js,
#   aggiungere --out verso un'altra cartella; --selftest 141, anche in `pyselftest`; S23: una chiave del dizionario che la pagina non usa ferma la build). S10: passo i18n = `T('chiave'` → `T(n` e `data-i18n="chiave"` →
#   `data-i18n="n"` (indice in messages.json; chiave inesistente = errore) → mai scrivere T('nome') in un COMMENTO a fine riga: il tool lo converte lo stesso
python3 ../../tools/galleria_devserver.py --page-dir src/pkjs/config [--lang de]
#   S6: config page vera inlinata a ogni GET (`--open-ms` tolto in S23 con l'avviso di avvio lento; S10/S11: --lang
#   en|it|de|fr|es|pt → hooks.lang = lingua AUTOMATICA finta, l'impostazione `lang` resta una voce di --settings) + modalità relay (/state.json
#   senza `full`); senza --album né --page-dir il server è `full` con 0 foto e SVUOTA l'album; fermarlo con il PID
BROWSER=true pebble emu-app-config --emulator emery & python3 ../../tools/galleria_browser.py open-emu
#   S6: Firefox headless via geckodriver (WebDriver stdlib): open-emu legge l'URL dal file ~/pebble-tool-emu-app-config-*.html; poi set-file/drag/
#   wheel/click/set-value/screenshot/narrow URL 400/--script; foto SOTTO $HOME e FUORI dai dot-dir (~/galleria-gate/gate/photos/); --selftest = make -C test browsertest
python3 store/make_assets.py [--check]                   # S7: icone 144/80/48 + 12 screenshot store (5 emery, 3 flint, 4 gabbro) da docs/design/galleria/ (s9_emery_a_anton_scura.png =
#   `emery_screenshot_1`, S9-prep; dal 18/09/2026 emery 2-5, sorgenti `SRC_EMERY_2`…`SRC_EMERY_5`; il settimo, emery_6 da s8stile_* CC-BY-SA, tolto il 19/09;
#   **flint 1-3 dal 20/09/2026 = `store100_flint_*.png`**, tre foto CC0/PD scelte dall'utente che NON sono le demo dell'app — onda di Kanagawa,
#   Terra dalla Luna, gabbiano —, provenienza in store/README.md; S24: gabbro 1-4 = `s22_gabbro_*`, RGBA con gli angoli trasparenti, D282); online tutti e 12 dal
#   27/12/2026; si caricano con la release, `--replace-screenshots` e sempre l'insieme completo dei 12 file (D281);
#   rigenerare dopo ogni gate che li cambia; nomi <piatt>_screenshot_N.png come vuole `pebble publish --screenshots`
pebble app-update | python3 -I store/verifica_screenshot.py store emery=5 flint=3 gabbro=4   # S24/D281: gli screenshot online sono quelli del repo? Sola lettura, dopo ogni publish che li carica;
#   `pebble app-update` SENZA opzioni (con un'opzione scrive nello store); uscita 0 = `ESITO: 0 problemi`, 1 = almeno un KO, 2 = controllo non fatto; `--selftest` = senza rete
# --- S8: orologio REALE via telefono (runbook docs/design/galleria-s8-runbook-android.md; spec galleria-s8-hardware.md §2.1) ---
pebble ping --phone <IP> [-vvv 2>&1 | grep -i watchversion]   # app Pebble: Settings→Connectivity→"Use LAN developer connection" ON + scheda orologio
#   ⋯→"Dev Connection" ON (porta 9000); `--phone` SENZA IP = CloudPebble!
pebble install <galleria_test….pbw> --phone <IP> --logs   # S20/D193: su telefoni e orologi veri SOLO «Galleria Test» (§Vincoli specifici), MAI
#   build/galleria.pbw, che ha l'UUID vero; file e passi in docs/design/galleria-s20-prova-android.md §1–§2; orologio con
#   PebbleOS 4.44.3 o superiore (il .pbw storico del gate UX-4 è build_s8/galleria_p_0.4.0_ux4.pbw: ha l'UUID vero, non si installa più); .pbw PRIMA delle opzioni (con --adb un percorso
#   dopo il flag = seriale); alternative: --adb (wireless debugging: adb pair/connect, app ≥ 1.10.0) o --cloudpebble (pebble login); il printer parte
#   DOPO l'install: per l'avvio completo `pebble logs` + riavvio (Giù/Su)
timeout -s INT 600 pebble logs --phone <IP> > run_s8_NN.log 2>&1   # SEMPRE -s INT (con SIGTERM il log shipping resta acceso: lo spegne solo il gestore
#   di Ctrl-C); exit 124 normale; poi python3 ../../tools/galleria_logstats.py --md run_s8_NN.log
pebble screenshot --phone <IP> [--no-correction] --no-open shot.png  # ok sull'orologio reale (lento, BLE); MAI emu-*/wipe/kill/insert-pin verso l'orologio
#   reale (non funzionano o sono dell'emulatore)
GALLERIA_DEFINES="GALLERIA_DEBUG_TIMING=1 GALLERIA_DEBUG_HEAP=1" pebble build   # build M di S8 (da rigenerare: build_s8/ non è versionato e in locale tiene
#   solo il .pbw del gate UX-4 con gli ELF in p040/ e i .pbw pubblicati 0.1.0 e 0.2.0): draw …info, tick, heap tick, sync: gap; MAI per la batteria.
#   Perf 04/09: `init: open= man= sto= set= mod= win= syn= tot= ms` (open = apertura del file persist da parte del firmware + chiave 0) e `deinit: mod= fl= win= tot= ms`
python3 ../../tools/gen_test_cards.py --check              # S8: test card (~/galleria-gate/cards/) per soglie luma/LUT: nella config page Sfumature «nessuna»,
#   Luminosita' 1, Schiarisci le ombre 0, Ottimizza OFF — S14/D138: la casella è spuntata DI SERIE, quindi va SPENTA a mano —, «Riparti da capo»
#   (il pulsante «Adatta» di S8 oggi si chiama cosi': `btn_fit`/`#fit`)
```

## Vincoli specifici
- `package.json`: UUID `6f2dd646-a76a-44ff-8719-b012d04c79a4` **immutabile**; `version` **1.4.0** (**D223**,
  decisa dall'utente il 26/12/2026), online dal 27/12/2026 (D278); la **1.3.0** (**D222**, sua, stesso giorno: gli aspetti per foto) **non è
  mai uscita da sola**, D247; prima c'era la **1.2.0**, S20/D194, dal 24/12/2026, senza gli aspetti per foto (storia e record delle release: solo `store/PUBLISH.md`, non copiarli
  qui; la 0.3.0 non è mai stata pubblicata); `author` **"Rediro"** (U2;
  finisce in `companyName` del `.pbw`);
  licenza del codice **MIT** (`LICENSE` in radice, U1; terze parti in `THIRD-PARTY-NOTICES.md`); `watchface: true`;
  `targetPlatforms`: emery, flint, gabbro, anche su `main` e nella procedura di release (S24, 27/12/2026);
  `capabilities ["configurable","health"]`; `sdkVersion "3"` non toccare;
  **`"manifestVersion": 2`** e **`"usesPermissions": [{"name": "Health", "reason": "To show today's steps on the watchface"}]`**
  (S20: D182, che rovescia D163; motivo deciso dall'utente, D189), senza `required`: `Health` è l'unico permesso, e l'app Pebble
  legge `usesPermissions` solo con `manifestVersion` ≥ 2; mai `LocalNetwork`, mai `pebble convert-manifest` (aggiungerebbe
  proprio `LocalNetwork`, e non `Health`). La 1.1.0 aveva manifest 1 e nessun permesso.
- **Un solo SDK, il 4.44** (S20: **D185**; D168 resta, D169 cade), per sviluppo, emulatore, test, CI **e release dello store**
  (timbro 5.110: parte solo su PebbleOS ≥ 4.44.3; su un firmware più vecchio l'app si installa ma non parte). Il 4.33.1 non è
  più la build di riserva, e con la riserva cade la regola «niente API nuove del 4.44». Per chi resta su un firmware vecchio c'è solo il
  «Ritorno indietro» di `store/PUBLISH.md` (tag `v1.1.0` compilato con il 4.33.1 e un numero mai usato, D194): il 24/12/2026
  provati l'archivio dell'SDK e quella build; mai provati l'avvio di quel `.pbw` e il publish.
- **Prove su telefoni e orologi veri: solo «Galleria Test»** (S20/D193; vale per ogni installazione dal computer, `--phone`,
  `--adb` e `--cloudpebble`, e anche per la build M di S8): nome `Galleria Test`, UUID
  `78b2285a-2a77-4b5d-aad6-19d6a99e7626`, costruita in una copia fuori dal repo. Un `.pbw` con l'UUID vero caricato a mano stacca
  l'app dallo store: non si aggiorna più da lì, e per tornarci l'app Pebble chiede «Sostituisci», che cancella foto e
  impostazioni (letto nel sorgente dell'app, mai provato).
- **Release = file congelato** (S20/D192, D203): si pubblica con `pebble publish --pbw` proprio il file controllato, con il
  suo SHA-256, senza ricompilare; prima servono la prova su Android (si salta solo se l'utente lo decide esplicitamente, D197), commit e
  push su richiesta dell'utente e la CI verde
  (`store/PUBLISH.md`, «Dal blocco 5 (S24): release 1.4.0»). Sono uscite così la 1.2.0 il 24/12/2026 e la 1.4.0 il 27/12/2026, tutte e due senza
  la prova su Android per decisione dell'utente (D204, D279).
- Budget: statico ≤ 40.000 B emery / ≤ 45.000 B flint / ≤ 40.000 B gabbro, oggi **30.880 / 30.768 / 30.688 B** (S22, 26/12/2026, uguali in S23; D220, D235; = «Total footprint in RAM» della build
  pulita senza define). Contro S21 (31.512 / 31.400 / 31.092): −632 B ovunque per la conversione tolta, +228 su gabbro per l'ora rotonda.
  Con `arm-none-eabi-size -A` è .text+.data+.bss **+ 252** (fino alla 1.2.0 +248: `.got` è passata da 68 a 72 B); senza `-A` è la
  colonna `dec`. Una build con `GALLERIA_DEBUG_AUTO_LANG` occupa meno di quella pulita (visto in S18): mai misurare il budget con quella);
  risorse **176.668 / 50.596 / 189.628 B** (tetto 256 KB); una sola foto in RAM (emery: 8Bit a tutto schermo, 45.600 B; gabbro: raw6r a
  6 bit, 40.680 B, più una striscia 8Bit 260×8: a 8 bit a tutto schermo sarebbero 67.640 B, mai).
  - Heap in S23, a C fermo: come in S22 (`s23a`: 44 log su 45 identici a `s22a`, diverso solo `lk_p3_flint`, +468 B, per la mezz'ora del PC; `s23r`: gabbro 43.404 B al primo disegno,
    37.860 in «Ora grande» con Francois One); soglie D220 e D235 rispettate.
  - **Heap libero dopo il primo render** (`s22a`, emulatore con fw 4.44.3, build SDK 4.44 senza define, layout A con Anton):
    **40.340 B** su emery, **23.060 B** su flint (1.3.0: 39.708 / 22.428; 1.2.0: 41.300 / 24.020); «Ora grande» con Francois One, il font
    peggiore, 34.796 / 22.112 (varianti del gate, build con define). Sull'orologio vero è misurata solo la 1.2.0 (Time 2, PebbleOS 4.48.3, layout di serie, album vuoto,
    25/12/2026): **41.300 B**, come in emulatore.
  - **«Ora grande» raggiunta da una foto con un'altra disposizione** ha circa 2 KB in meno che all'avvio: restano allocati i 2.052 B
    della cache del servizio Health del firmware (D217). Francois One: 32.792 B su emery, 20.108 su flint; con la Quick View aperta 25.212 /
    17.156 (`s22a`, passo `looks`).
  - **gabbro** (S22, prova a mano del 26/12/2026, primo render): **43.404 B** in «Ora in alto» con la build senza define (S21: 42.996); con la sola define della disposizione (statico 30.692 B) 43.396 in «Ora in basso» e 39.420 in «Ora grande» con Anton.
    Collaudo (`s22r2`): 43.404 B al primo disegno, 37.860 in «Ora grande» con Francois One, 35.856 dopo una foto con un'altra disposizione, 28.276 lo stesso con la Quick View.
  - **Soglie D220 e, per gabbro, D235** (AF e S21, confermate in S22 con D256; le prime sostituiscono D200, che valeva per la 1.2.0: emery 40.000 / 35.000 B, flint 23.500 / 22.500 B). Le controlla
    `gate_core.sh` (gabbro: `gate_round.sh`) con la tabella `SOGLIE` di `tools/gate/looks_parse.py`; sono spie di regressione, non limiti di funzionamento:

    | Heap libero, almeno | emery | flint | gabbro |
    |---|---:|---:|---:|
    | primo render, «Ora in alto» e «Ora in basso» con un font a sprite | 38.500 | 22.000 | 41.500 |
    | primo render, «Ora grande» (font peggiore) | 33.500 | 21.000 | 36.500 |
    | «Ora grande» dopo una foto con un'altra disposizione | 31.500 | 19.000 | 34.500 |
    | lo stesso con la Quick View aperta | 24.000 | 16.000 | 27.000 |
- `MINUTE_UNIT` sempre, mai `HOUR_UNIT` in più (D240, dell'utente: dopo un cambio di fuso l'ora si corregge al minuto successivo); **mai secondi**; nessun timer continuo; rotazione foto legata al contatore dei minuti; animazioni: nessuna.
- Ridisegno mirato: al tick solo la fascia dinamica (layout A: fascia dell'ora `[0,106)`; **layout 2 «Ora in basso»
  (S14/D136): la stessa fascia, alta uguale, ancorata al fondo dell'area non ostruita — `[122,228)` su emery
  (`[118,228)` con ExtraLarge), `[92,168)` su flint — che con la Quick View SALE con l'area libera (`[63,169)` /
  `[41,117)`) portandosi dietro riga info, cifre e icone**; layout B: riga MM + "PM" `[118,228)`
  — S8-stile: strip 100 righe da y 119; R10/U8: durante una sync anche il contatore in basso a sinistra della stessa fascia,
  cancellato dal repaint quando `index` torna 0). **S10 (D32): il contatore non ha più parole** — `prv_draw_sync_icon` (freccia
  circolare: `graphics_draw_arc` da 40 a 335 gradi + punta come `GPath` STATICO con i 3 vertici riscritti da `gpoint_from_polar`,
  nessun `gpath_create`; tratto 2 px su emery, 1 su flint; alone come l'icona BT) + `"k/n"` (`s_sync_buf[8]`) a `SYNC_GAP` 3 px;
  lato icona = altezza del font della riga (A 16, 20 con ExtraLarge; B e flint 12) come sub-bitmap della foto + testo/sprite;
  foto intera solo quando cambia foto, layout o (in B) le ore; su gabbro si disegna sempre fino alla riga 259, anche con la Quick View aperta.
  - **Fasce di gabbro** (S22/D248, D251; specifica S22 §3): «Ora in alto» `[47,149)`, «Ora in basso» `[108,210)`, «Ora grande» `[133,260)`; con il testo grande `[47,153)` e
    `[104,210)`. Con la Quick View «Ora in basso» si disegna come «Ora in alto» e «Ora grande» diventa una riga sola senza riga info, `[47,124)`. Cifre centrate da sole, «AM»/«PM» appeso a
    destra (D249); in «Ora grande» il contatore di sync sta sotto i minuti, al centro. **Regola del margine (D252)**: tutto l'inchiostro ad almeno **6 px** dal bordo del cerchio; è una scelta
    prudente, non una misura del vetro. Chi sposta una fascia aggiorna anche le copie negli
    strumenti (`FASCE` in `tools/gate/round_parse.py`, `--stats` del tondo in `tools/photo_prep.py`, `LAYOUT` di `src/pkjs/config/preview.js` con la sua fixture, le fasce scritte in `gate_round.sh`) e rifà `make -C test` (`previewtest` confronta l'anteprima con il C) e i passi T di `gate_round.sh`.
- Moduli C: `main.c`, `ui_time.c` (con `ui_time_rnd.h`, S22: la sua parte rotonda), `ui_photo.c` (schermi rettangolari) e `ui_photo_rnd.c` (S21, rotondo: stessa API `ui_photo.h`), `ui_digits.c`, `model.c` (S4: slot corrente, shake, focus, seed di debug),
  `storage.c` (S4: persist), `sync.c` (S5a: trasporto AppMessage), `settings.c` (S8-stile: `font` 0..5 e `digit_style` — byte 12
  del blob, ex `reserved[0]` —, `gal_font_strip()` in `settings.h`; **S10/D31: `lang`** — byte 13, `enum GalLang` 0 auto / 1 en /
  2 it / 3 de / 4 fr / **5 es / 6 pt** (S11/D39, `GAL_LANG_LAST` = `GAL_LANG_PT`), `reserved[4]`, CRC dei default invariato
  `0x7EE7`, `gal_lang_from_locale()` puro in `settings.h`; **S14/D136: `enum GalLayout` ha il terzo valore
  `GAL_LAYOUT_A_BOTTOM = 2` = `GAL_LAYOUT_LAST`** — nessun byte nuovo nel blob, CRC dei default ancora `0x7EE7`, i confronti
  con `GAL_LAYOUT_B` restano validi (2 ≠ 1) — e `prv_interval_valid` accetta anche **360** e **720**, D139).
  ⚠️ Dal S18 il blob viaggia anche nell'HELLO e il telefono rifiuta `reserved` non nulli: chi usa un byte di `reserved`
  aggiorna **insieme** orologio e PKJS.
  - **Round 2 nel C** (S21, D226–D230, specifica S21 §3–§4; S22, D248–D250, specifica S22 §4): codice rotondo sotto `PBL_ROUND`, oppure in `round_geom.c`, che emery e flint non usano e il linker scarta (D229). `round_geom.c/.h` (puro) dà le colonne visibili di
    ogni riga, gli offset e l'espansione; `round_table.h` è **generato, mai a mano**, lo include solo `round_geom.c` e dalla release non può più cambiare. Il
    colore del testo usa `luma_compute_raw6r`: la regola del Time 2 sui soli pixel visibili.
    **L'ora rotonda sta in `ui_time_rnd.h`**: non è un header qualsiasi, è un pezzo di `ui_time.c`, incluso lì una volta sola dopo le sue variabili statiche e raggiunto con le macro `RND_*`
    (sui rettangolari valgono zero o niente). Il codice rotondo nuovo va lì, non in `ui_time.c`. `prv_round_layout` ha un'assegnazione numerica per campo: la legge `test/gen_preview_fixture.py`,
    come `prv_compute_layout`. Strip e layer NULL restano casi previsti (ogni uso delle metriche è `m ? … : 0`).
  - **`gal_chk.h`/`gal_chk.c`** (S22/D253): build di prova per la robustezza, vuota senza `GALLERIA_DEBUG_CHK`. Entra da `gal_log.h`: in ogni file C che chiama l'SDK `gal_log.h` è
    l'**ultimo** `#include` in testa (in `ui_time.c` dopo viene solo `ui_time_rnd.h`, che è un pezzo di quel file), e ogni chiamata nuova dell'SDK che riceve un puntatore va aggiunta a `gal_chk.h`, altrimenti il controllo non la vede.
  - ⚠️ **Righe invariate** (D229, D250): nei file C condivisi con emery e flint che contengono `APP_LOG`, `ui_time.c` per primo, non si aggiungono né si tolgono righe sopra un `APP_LOG`
    senza compensarle: il numero di riga finisce nel binario e cambia il codice di tutti. Il controllo è `elf_equiv.py confronta` contro **`rif-s22`** (§Comandi), non più contro la 1.3.0, che
    ha ancora la conversione dello schema 1; contro la 1.3.0 si usa `oggetti`. Vale finché emery e flint non devono cambiare: quel giorno si congela un riferimento nuovo.
  - `ui_time.c` (S14/D136): «Ora in basso» **non è una modalità nuova** — sono `MODE_A_LECO`/`MODE_A_SPRITE` più il flag
    `s_lay.bottom` —, `prv_compute_layout` e `prv_strip_fits` sono **identiche** (il parser di `gen_preview_fixture.py` legge
    la prima alla lettera) e ogni posizione passa da `prv_ay(y, h)` = `bottom ? band_y + band_h − y − h : y`, **specchio sul box
    del RIEMPIMENTO** (non sulla strip: l'ultima riga del riempimento è sempre la 218 su emery e la 160 su flint —
    `digits_bottom` 219 / 161 — con ogni font);
    `s_lay.luma_y` = `band_y` porta la fascia **effettiva** a `prv_compute_luma` e le guardie delle icone (sync, BT) confrontano
    `band_y + band_h`; in Quick View `prv_refresh_mode` rifà `prv_layout_time` e, in A, `prv_read_steps` + `prv_layout_info`
    **anche quando cambia solo la fascia** (la modalità non cambia). Gate 19/09: emery fascia `[122,228)`, riga info 124..146,
    inchiostro Anton 154..217 (specchio esatto delle righe 10..73 di «Ora in alto»); flint fascia `[92,168)`.
    S18: `ui_time_band_height()` non c'è più (D177).
  - **Aspetto dell'ora per foto** (AF, D205–D221): ogni foto può avere le sue Disposizione, Font, Stile cifre e Colore, voce per voce;
    voce non scelta = impostazione generale. Bordo di contrasto, formato dell'ora, riga info, lingua e rotazione restano generali; le foto
    demo usano le generali. Formato unico: parola `look` di 16 bit (`look.h`; bit 11–15 riservati a 0; 0 = come le altre). Il campo
    layout ha 2 bit ed è pieno: una quarta disposizione non ci sta (`_Static_assert`).
    `model.c` copia la parola in RAM quando **carica** la foto (`model_current_look()`; `storage_manifest()` può cambiare sotto la foto a
    video durante una sync); `ui_time.c` tiene l'aspetto **effettivo** in `s_look`, scritto solo da `prv_sync_look`. In `ui_time.c`, per
    quelle quattro voci, **mai `settings_get()`**: si legge `s_look`.
    In «Ora grande» senza Quick View `prv_load_strips` scarica la strip A **prima** di caricare la B: mai due strip insieme a un cambio
    foto. `prv_refresh_mode` rimette la palette **sempre** (CUI-1), anche se modalità e fascia non cambiano: non rimetterci l'`if`.
  - **Mese della data in automatico** (S18/D173): con `lang` 0 e locale it/de/fr/es/pt, se `strftime("%b")` di **dicembre** dà
    esattamente `"Dec"` (il pack non traduce i mesi) il mese viene da `MON` di `datefmt.c` per **tutti** i mesi
    (`datefmt_auto_month`, pura; `NULL` = vale il pack); il giorno resta del pack, composto `"%s %d %s"`. Un solo helper,
    `ui_time.c:prv_auto_month`, per la data e per il log; **nessuna cache** (il pack può cambiare a watchface accesa); inglese e
    locale sconosciuti: nessuna sonda. Da sapere, non è una regressione: su flint in francese, con passi a 4 cifre e batteria al
    100 %, i mesi lunghi non entrano e la data scende al livello senza mese («Wed 30»), come con la lingua forzata («Mer 30»).
  - **Batteria** (S18/D175): due guardie, perché il firmware chiama il gestore a ogni minuto con valori identici (visto sul PT2 con
    PebbleOS 4.47.2 e in emulatore con il 4.44.3): `main.c` scrive `batt:` solo se percentuale, carica o spina cambiano
    (`s_batt_logged`; il peek dell'avvio logga sempre), `ui_time_set_battery` esce senza formato, layout né ridisegno se
    percentuale e carica sono uguali.
  - Logica pura senza `pebble.h`: `timefmt.c`, `luma.c`, `crc.c`, `photo_codec.c`, `round_geom.c` (S21), `rotation.c` (S4), `sync_proto.c` (S5a:
    macchina a stati della sync), **`datefmt.c`** (S10/D34 + S11/D40: data abbreviata con la lingua forzata — tabelle
    `WDAY[6][7][5]` + `MON[6][12][7]` = 714 B, identiche ai language pack, formato per lingua «Sat 5 Sep» / «Sab 5 Set» /
    «Sa, 5. Sep» / «Sam 5 Sept.» / «sá 5 sep» / «Sáb 5 de Set» —, `DATEFMT_MAX_LEN` 14, `datefmt_thousands_sep()` en `,`
    it/de/**es/pt** `.` fr **spazio** (D41: nessuna eccezione); in auto l'orologio resta su `strftime`, salvo
    il mese quando il pack non lo traduce: S18/D173, qui sopra) e gli header
    `gal_types.h`/`settings.h`/**`look.h`** (AF: `gal_look_valid`, `gal_look_resolve`, `gal_look_pack`, `static inline`; `test_look.c`); test in `test/` (`storage.c`, `settings.c` e `sync_proto.c` si testano su host con lo shim
    `test/shim/pebble.h`).
  - PKJS (S5b, ES5): `index.js` (eventi Pebble, modalità dev, retry), `album.js` (puro: album in `localStorage`, diff/piano),
    `sync.js` (motore), `formats.js` (S21: elenco unico dei formati foto), `devserver.js`, `crc.js`, `b64.js`; niente `atob`/`Uint8Array`/ES6.
- Persist (`docs/design/galleria.md` §4; **schema 2 dal 04/09/2026**, record 2 **o 3** da AF: voce qui sotto): chiave 0 schema, 1 manifest unico da 234 B
  (`GalManifest` = slot + ordine + **impostazioni**; `shake_offset` riservato: l'app non lo legge né lo aggiorna — 0 su file
  nuovo, un valore vecchio su un file convertito dallo schema 1 da una versione fino alla 1.3.0 — D19; scritto per ultimo nella sync), `1000 + slot·256 + i`
  chunk da 256 B. **Le chiavi 2 e 10 sono riservate** (rotstate e impostazioni dello schema 1): non si leggono, non si scrivono, non si
  cancellano e non si riusano mai, perché le versioni fino alla 1.3.0 le leggono e le cancellano.
  **Lo schema 1 non si converte più** (S22: D239, dell'utente, «togli conversione dei dati di inizio settembre»; D255): un suo file (manifest
  da 214 B, solo build di sviluppo di prima del 05/09/2026) vale come un file senza record: `storage: manifest size 214: ignored`, album
  vuoto, impostazioni di serie, nessuna scrittura all'avvio; alla prima scrittura il record da 234 B ne prende il posto. Provato solo su host.
  12 slot, anche su gabbro (D225: 159 chunk a foto invece di 134, circa 511 KB con 12 foto, stima); file ≤ ~512 KiB; `persist_get_max_size()` ≥ 1 MiB altrimenti modalità demo.
  - **Aspetti nel record (AF, D207)**: `GalSlotMeta` resta di 16 B, con `uint16_t length` + `uint16_t look` al posto di `uint32_t length`
    (i 16 bit alti erano sempre 0): nessuna chiave nuova, nessuna conversione, una foto può avere al massimo 65.535 B. **La chiave 0 si
    scrive sempre 2** (`GAL_SCHEMA`): con un valore maggiore la 1.2.0 cancellerebbe manifest e impostazioni (`prv_reset_meta`; i chunk
    delle foto resterebbero nel file). `manifest.schema` si ricalcola dal contenuto a
    **ogni** scrittura (`prv_write_manifest_any`): 3 (`GAL_SCHEMA_LOOKS`) se almeno una parola è ≠ 0, altrimenti 2; chi non usa la
    funzione, o toglie l'ultimo aspetto, ha un file come quello della 1.2.0.
    `storage_commit_slot` ha un sesto parametro `look` (foto e aspetto nello stesso record, mai quello della foto di prima);
    `storage_clear_slot` lo azzera; `storage_set_looks` con una tabella identica non scrive. `storage_init` mette a 0 in RAM una parola non
    valida o su uno slot senza foto, senza scrivere.
  - **Ritorno alla 1.2.0** (AF, D207; F11 del gate): record 2 → nessun effetto; record 3 → la 1.2.0 lo **ignora senza cancellarlo** (album
    vuoto, impostazioni di serie). Alla prima sync il telefono rimanda le sue foto e, se ne ha di proprie, le impostazioni, e il record
    viene riscritto: si perdono gli aspetti, le foto di un altro telefono e le impostazioni di un telefono «specchio». Tornando alla
    versione nuova prima di una sync è tutto come prima (solo su host). È scritto in `store/PUBLISH.md`, «Nota per la 1.3.0», in fondo
    a «Ritorno indietro (dalla 1.2.0)»; vale per la 1.4.0, che ha portato gli aspetti nello store (D247).
  - **Perché un solo record (revisione perf 04/09)**: sul PT2 reale il firmware apre il file persist senza page cache e ogni
    ricerca di chiave è una scansione lineare (~0,4 s con 12 foto; 2 scansioni già alla prima chiamata persist, che è
    l'apertura; una a vuoto per ogni chiave assente) → mai leggere chiavi che possono mancare; mai scrivere su persist in
    `deinit` (solo impostazioni pendenti via `storage_flush`); **lo shake vive solo in RAM** (D10 rivista: ogni record in più
    — anche 246 B — è un passo in più in ogni scansione, e il tap service scatta ~100 volte al giorno); `s_schema_ok` alzato
    già in `storage_init`; `settings_apply` identiche → nessuna scrittura; `storage_clear_slot` su uno slot già EMPTY →
    `STORAGE_OK` **senza scrivere**; `storage_set_order` con ordine identico non scrive (F9(4)).
  - Con l'album disabilitato (quota < 1 MiB) il record scritto conserva **slot e ordine letti dal file** (copia `s_backup`)
    mentre la copia in RAM resta azzerata: una quota bassa non deve cancellare l'album.
  - Il file si gonfia con le foto sostituite finché il firmware non compatta (~615 KB fisici): l'orologio misura la **prima
    chiamata persist** (`storage_open_ms` = apertura del file da parte del firmware, 2 scansioni, **più la ricerca della
    chiave 0**, la cui posizione dipende dalla storia del file: dopo i chunk della prima foto su un file nuovo, in coda in un
    file convertito dallo schema 1 da una versione fino alla 1.3.0 — F04) e la manda nel `HELLO` (`OPEN_MS`, 17ª messageKey, v1.9) → dal
    27/12/2026 (S23, D244) serve solo a log e misure: la pagina non lo guarda più. Un file gonfio si cura solo con «rimuovi e reinstalla» (la rimozione cancella il
    file persist, l'aggiornamento no), ma così si possono perdere anche le foto sul telefono (D275). Costo di ogni chiave NUOVA in sync = una scansione (12ª foto ≈ 55 s): riempire l'album è cubico nelle foto.
  - **18/10/2026 (S15-analisi, `docs/design/galleria-s15-firmware-2026-10.md`)**: tutto il paragrafo qui sopra vale per
    **PebbleOS < 4.40.0**. La issue #2106 è chiusa dalla **PR #2289** (commit `477499b3`, in **4.40.0, 4.41.0, 4.41.1, 4.41.2**;
    non in 4.39.0 né 4.38.x; l'emulatore dell'SDK 4.33.1 gira la **4.33.2** e non ce l'ha): `pfs_seek` non invalida più
    `curr_page` e `scan_to_offset` cammina in avanti da un `curr_vpg` tracciato → ogni passo di record costa O(1) letture.
    Restano le 2 passate all'apertura, la ricerca lineare per chiave nuova/assente, la compattazione a soglia, i 256 B per
    chiave e la quota di 1 MiB. Stime per il PT2 con 12 foto (simulatore calibrato sui log S8, da misurare): avvio persist
    1,2 s → ~35 ms, 12ª foto in sync 52 s → ~2 s; il file gonfio del 04/09 (2.160 record) aprirebbe in ~46 ms, quindi su
    fw ≥ 4.40 l'avviso `#slow` non scatta più. I «2,1 s con 12 foto» citati nei documenti sono quel file gonfio: un file
    pulito da 12 foto costava ~0,8 s + 0,4 s. Più di 12 foto solo dietro un gate a runtime sulla versione (§4 di S15). **Data in auto su fw ≥ 4.40 con pack
    it/fr/es/pt: `%b` torna in inglese** (`3fa5ca7e`, S15 §7.2: `i18n_get` cerca «MonthAbbr\4Oct» e i cataloghi non l'hanno)
    finché i pack non vengono tradotti; `datefmt.c` (lingua forzata) non è toccato.
  - **21/11/2026 (S16-analisi, `docs/design/galleria-s16-firmware-2026-11.md`)**: fix intatta in tutte le release
    **4.40.0 → 4.47.2** (codice riletto; attorno `pbl_fs`, `subsys/settings` e driver flash riscritti in 4.45–4.47, formato su
    flash invariato). **Misurata sul PT2 reale con 4.47.2 e 4 foto**: `open=12ms` nell'HELLO, foto 12–14 ms uguale per tutti
    gli slot (fw 4.36.2: 90–94 ms e 15–62 ms su file nuovo). In emulatore con 12 foto (A/B sulle immagini QEMU delle
    release): apertura 184–218 → 10–12 ms, 12ª foto 12,3 → 0,89 s. Restano 2 passate, ricerca lineare, 256 B, 1 MiB; la
    misura con 12 foto sul polso manca. **Data in auto**: con il pack it_IT v4 (19/10) il mese esce in inglese su ogni
    firmware (S16 §3.1); es risolto dal pack v8, fr/pt no. → 24/12/2026 (S18): dalla 1.1.0 lo risolve la watchface (D173),
    provato solo con l'hook in emulatore, mai con un pack vero. → 25/12/2026 (S20): visto anche sul Time 2 vero (PebbleOS 4.48.3)
    con il pack italiano, lingua automatica: `mon=t` nel log e data «Ven 25 Dic»; con i pack fr/es/pt/de mai visto.
  - **22/11/2026 (S17)**: l'emulatore dell'SDK **4.44** gira la **4.44.3**, che **ha la correzione**: con 12 foto sintetiche
    la sync finisce ~19 s dopo l'install (avvio compreso), 0,71–1,98 s per foto lato C (12ª 1,05 s), poi
    `init: open=11 … tot=40 ms` e foto letta in 8 ms. Per il caso **senza** correzione serve l'emulatore `--sdk 4.33.1` (fw 4.33.2).
    → 24/12/2026 (S20): il 4.33.1 non fa più parte dell'ambiente (D185) e non è più installato: va prima rimesso dall'archivio
    `~/galleria-gate/s20-2026-12-24/sdk-archivio/` (`LEGGIMI.md`; l'installazione lo attiva: poi `pebble sdk activate 4.44`). Archivio
    provato lo stesso giorno in una home isolata: installazione e build, non l'emulatore.
  - **24/12/2026 (S18)**: la 1.1.0 parte solo su fw ≥ 4.44.3 (D168), quindi l'apertura lenta riguarda ormai la 1.0.0 e la build di
    riserva; l'avviso `#slow` resta nella pagina e l'Aiuto propone prima l'aggiornamento di PebbleOS, poi, «come ultima
    risorsa», rimuovi e reinstalla (D176). → 24/12/2026 (S20): tolta la build di riserva (D185), riguarda solo la 1.0.0.
    → 26/12/2026 (S22): l'utente ha deciso di togliere l'avviso (D244). → 27/12/2026 (S23): tolto dalla pagina, con `--open-ms`; l'Aiuto tiene la
    procedura in una frase e dice che così si possono perdere le foto (D269, D275). Quattro commenti del C lo citano ancora (`storage.c` due, `storage.h`,
    `sync_proto.c`): si riscrivono quando il C cambierà.
  - **25/12/2026 (S20)**: sul Time 2 vero con PebbleOS 4.48.3 e al massimo una foto: `open` 1–3 ms (148 ms al primissimo avvio su un
    file nuovo), foto letta in 13 ms, sync di una foto in 1,6–1,7 s (9 messaggi). Con 12 foto sul polso resta da misurare.
  - ⚠️ `persist_write_int/data` ritornano i **byte scritti** (4/n) in caso di successo, non `S_SUCCESS`: controllare `< 0`
    (verificato in S4, riconfermato su fw 4.44.3 il 22/11/2026). Il firmware tronca il **corpo** di un `APP_LOG` a
    **87 caratteri** (il prefisso `file:riga> ` si aggiunge dopo, e del nome del file restano gli ultimi 15 caratteri: tenerlo entro 15) e un testo formattato di **256 caratteri** manda l'app in
    **«App fault»** (255 va bene; emery e flint, fw 4.44.3, S17; oltre 256 non provato).
- Rotazione (S4, D10): stateless — `rotation_slot(minuti locali, manifest, formato nativo, skip_mask, intervallo, ordine, shake)`;
  ricalcolo nel tick, lettura persist **solo se lo slot cambia**; shake = `accel_tap_service` → offset solo in RAM (mai
  persistito, vale fino al riavvio della watchface); nessun cambio foto fuori focus (`app_focus_service`) né durante una sync
  (`model_sync_hold` da `sync.c`, rilascio a fine sync/timeout), recupero al ritorno; album vuoto/slot illeggibili → demo con
  la stessa rotazione (`GALLERIA_DEMO_INDEX` la fissa).
- Foto: **raw6** (4 px → 3 B, 34.200 B) su emery e **raw1** (1BitPalette MSB-first, 3.024 B) su flint; su gabbro **raw6r** (formato 3, S21/D226, 40.680 B: gli stessi gruppi del
  raw6, ma di ogni riga solo le colonne dentro il cerchio; definizione in `../../docs/design/galleria-s21-round2.md` §3); dithering
  Floyd–Steinberg sul telefono/`tools/photo_prep.py` (il tool è il riferimento byte-esatto per il JS: `pipeline.js`, e ogni
  modifica al tool va replicata in `test_pipeline.js`; da S23 anche il raw6r, `encodeRound`, D264). Emery e flint: un solo `GBitmap` preallocato in `init()` per primo (`ui_photo.c`;
  eccezione documentata alla regola 6 root), riempito a streaming dal `PhotoDecoder` (`photo_codec.h`); gabbro: un blocco da 40.680 B preallocato, letto senza
  decodifica (il decoder rifiuta il formato 3) ed espanso 8 righe per volta mentre si disegna (D228). Niente PNG sull'orologio
  in v1. Le 2 demo in `resources/photos/` sono **CC0 1.0 da Wikimedia Commons** (S9-prep: *Northern Lights at Lauklines Norway*
  di Sebastian Kowalski e *Bryce Canyon After Snow (Unsplash)* di Emanuel Hahn): usabili anche nello store e negli asset di
  `store/`, rigenerabili byte per byte con i comandi `photo_prep.py` annotati in `resources/photos/README.md` (provenienza, SHA,
  CRC32, `--stats`); per gabbro le stesse due foto con un ritaglio quadrato (D233).
- Colore testo: `ui_time_photo_changed()` a ogni cambio foto (luma a freddo), **`ui_time_look_changed()`** se il telefono cambia
  l'aspetto della foto già a video (AF; la chiama `model.c:prv_apply`, mai durante l'hold di una sync), `ui_time_band_changed()` se cambia solo la fascia
  (isteresi), `ui_time_style_changed()`/`ui_time_layout_changed()` per le impostazioni e **`ui_time_lang_changed()`** (S10/D37:
  chiamata da `sync_env_settings_changed` quando cambia `lang` — ricalcola il separatore delle migliaia, riformatta la data,
  ridisegna la fascia info; log `ui_time: lang= sep= mon=`); **`sync_env_settings_changed` esce subito se le impostazioni sono
  identiche** (S18/D177: stesso `memcmp` di `settings_apply`, nessun ridisegno) e **non ricarica strip né palette per una voce che la
  foto a video ha di suo** (AF); mai nel tick; colore, contorno e **stile delle cifre** (`digit_style`)
  diventano palette in `ui_time.c:prv_apply_text_style()` (S8-stile). **S14/D140: l'alone automatico si accende già a
  `bad_pct` ≥ 15 %** (`LUMA_HALO_PCT`, era `>`): **sette** copie della stessa regola — `luma.c` (due: 8 bit e, da S21, raw6r), `ui_time.c`
  (`prv_apply_text_style`), `preview.js`, `photo_prep.py`, `gen_test_cards.py` e, da S21, `tools/gate/round_parse.py` (`L_ALONE`, con le altre soglie della luma) — cambiano insieme, e `pagecheck` ha la
  tripwire `grep` sulle tre copie C.
  **Ordine obbligato a ogni cambio foto o di aspetto (AF, D211)**: foto nel bitmap → `prv_sync_look` → strip, modalità e fascia
  (`prv_look_geometry`) → posizioni → luma **a freddo** sulla fascia nuova → palette → un solo ridisegno (`prv_cold_style`). A freddo anche
  quando il telefono cambia disposizione o font della foto a video (`luma(look)`): è ciò che mostra l'anteprima; se cambiano solo stile o
  colore si passa da `ui_time_style_changed()` (`luma(style)`). L'isteresi resta per Quick View e impostazioni generali.
- Cifre (S3): sprite `2BitPalette` da `resources/digits/` (generate da `tools/gen_digits.py --fit-width --no-colon-b --pack`
  dai TTF OFL in `resources/fonts/`: rigenerare strip **e** `digit_metrics.h` insieme, mai a mano).
  - S7: la taglia B ha 10 glifi, `ink[DIGITS_GLYPH_COLON] = {0,0}` e `ui_digits` tratta i glifi con `w == 0` come assenti,
    `DIGITS_GLYPHS` resta 11; le strip sono **compatte** (glifi adiacenti, `strip_w` = somma degli inchiostri arrotondata a 4 px;
    S8-stile: A Anton 404×72, B Anton 532×100, B Francois One 596×100 su emery) mentre `cell_w` nell'header resta il **passo
    della griglia del layout** che `ui_time.c:prv_strip_fits` confronta con `a_cell`/`b_cell`; `ui_digits` ritaglia solo con
    `ink[].x/.w` e riconosce la palette dal colore (0xFF riempimento, 0xC0 anello, 0xF0 ombra).
  - **S8-stile (D20–D26)**: 4 indici (0 trasparente, 1 riempimento, 2 anello spesso `ring` = R, 3 ombra 3D `shadow` = S), R/S per
    piattaforma — emery 2/2, flint 1/0 (D26: flint senza ombra, strip a 3 colori, stili 3D = piatti) —, `strip_h = righe + 2R + S`
    (72/100 emery, 44/64 flint), `ring`/`shadow` nelle metriche generate; il layout è espresso come **riga del riempimento**
    (emery A 9, B 13/121; flint A 7, B 13/93) con `strip_y = fill_y − ring`; **passo allargato solo al riempimento** (D25:
    `adv = max(passo, ink.w − 2R − S)`, anello e ombra sporgono nei margini delle celle vicine); indice della strip da
    `gal_font_strip()` (0 Anton, 1 Bebas, 2 Barlow, 3 Francois One, 4 Staatliches; LECO nessuna strip); i 4 **stili**
    (`digit_style`) sono **solo palette** (`ui_digits_set_palette(size, fill, ring, shadow)`), stessa risorsa e stesso blit.
  - **Layout B tiene solo la strip B** (S7, D16: la A viene caricata solo per la durata della Quick View in `prv_refresh_mode`,
    mai in `update_proc`, e scaricata al `did_change` che la chiude; fallimento → LECO; AF: layout e font sono quelli
    **effettivi** della foto a video, quindi le strip possono cambiare a ogni cambio foto); LECO solo in A — cioè con
    «Ora in alto» **e** «Ora in basso» (S14/D136), mai con «Ora grande».
- AppMessage (S5a): **una sola inbox** da 4.153 B (emery e gabbro: 41 B di intestazioni + 16 di margine + chunk 4.096 = 16 chunk persist
  per messaggio, 10 messaggi a foto su gabbro; flint 3.129 B) aperta in `init()` e mai chiusa: `app_message_close()` **non è nell'SDK** (D9 rivista); outbox
  esatta **177 B** da `dict_calc_buffer_size` (AF/D208, 9 tuple: `SYNC_HELLO_VALUE_BYTES` = 113 in `sync_proto.h`; erano 146 e 89 dal
  S18, 119 e 69 nella v1.9) con WARNING tripwire se una tupla non entra; chunk rinegoziato a ogni `JS_READY`; `SYNC_REQUEST{COUNT, OFFSET}` (v1.8: "Foto k/n" riprende
  da k dopo un BUSY) e `PHOTO_BEGIN` porta anche `COUNT` = **k** facoltativo (numero d'ordine della foto nella sync, chiave già
  esistente: nessuna messageKey nuova; R01: "Foto k/n" arriva a n/n contando le foto saltate, fallback al contatore
  locale se `COUNT` manca o è 0); protocollo in `sync_proto.c` (puro, stati IDLE/SYNCING, testato su host con lo shim) +
  `sync.c` (dizionari, coda outbox, timer 30 s); `HELLO` porta anche `CRC` delle impostazioni e ogni `STATUS` porta `REPLY_TO`
  = il `MSG` a cui risponde (v1.7) e `OPEN_MS` = ms della prima chiamata persist (v1.9). Le **messageKeys sono 18** (l'ultima, in coda, è `LOOKS`, AF): dopo un cambio di `messageKeys`
  `pebble clean`. **S18/D174: l'`HELLO` porta anche i VALORI delle impostazioni**, tupla `SETTINGS` di 20 B scritta dopo
  `SLOTS` (18 B di `GalSettings` + CRC-16 ricalcolato little endian, uguale a `HELLO.CRC`, mai il campo `crc16` in RAM; chiave
  già esistente, `SYNC_PROTO_VERSION` 1). Il timer di silenzio non allocabile abbandona la sync (WARNING) invece di lasciarla in SYNCING con la
  rotazione congelata; `prv_elapsed_ms` mai negativo.
  - **Aspetti nel protocollo (AF, D208; `SYNC_PROTO_VERSION` resta 1)**: `HELLO.LOOKS` = 24 B (12 parole little endian, slot vuoto = 0), scritta
    **per ultima**, dopo `SETTINGS`; la sua presenza dice al telefono che l'orologio capisce gli aspetti. Una foto **nuova** porta la sua parola
    nel `PHOTO_BEGIN` (`LOOKS` facoltativa di 2 B; assente = 0; vale l'ultimo `BEGIN` accettato) e il commit la scrive con la foto.
    Per le foto **già sull'orologio** c'è **MSG 13 `ALBUM_LOOKS`** (tabella intera, 24 B), che il telefono manda **per primo**, prima di
    `SETTINGS`: accettato in qualsiasi stato, `STATUS` con slot `0xFF`; una sola parola non valida fa rifiutare tutto (`BAD_FORMAT`).
    Una `LOOKS` che non è un array di byte vale assente (D219). Un campo in più nell'`HELLO` si aggiunge insieme in `SYNC_HELLO_VALUE_BYTES`,
    in `sync_init` e nei pin di `test_sync_proto.c`/`test_sync.c`.
  - Lato telefono (S5b, design §5.1): album in `localStorage` (`galleria.v1.album` + `galleria.v1.p<slot>.<fmt>`; S7/F12:
    `fmts[fmt].stored` dice se il payload è su disco e `plan()`/`summary()`/`state()`/`applyPayload()` non rileggono mai i
    payload; `load()` con payload sparito rimuove i metadati del formato, nessun ciclo di retry; album pre-S7 migrati con una
    sonda una tantum), **diff stateless a ogni `HELLO`** (foto per CRC, impostazioni per CRC + `settingsSet`, `ALBUM_ORDER`
    sempre completo, slot estranei mai eliminati), una foto decodificata per volta, HELLO atteso 10 s dopo il JS_READY
    (2 rinvii), retry lungo per classi (`link` senza tetto, `photo` ≤ 3 consecutivi, `permanent` mai), payload nuovo scritto
    prima di toccare la foto vecchia e rollback se il JSON non si scrive.
  - **Impostazioni e telefono nuovo (S18, D174 + D178–D180; regole per chi tocca `album.js`/`index.js` in `src/pkjs/CLAUDE.md`)**:
    *specchio* — un telefono che non ha mai salvato impostazioni sue (`settingsSet` falso) prende quelle dell'orologio a ogni
    HELLO valido e non manda SETTINGS —; *fusione a tre vie* al Salva: cambiano solo i campi diversi da ciò che la pagina
    MOSTRAVA (`Album.pageShownSettings`, D178) e un Salva senza tocchi non ha effetto; *slot alti* (11, 10, …) per le foto
    aggiunte da una pagina aperta senza snapshot dell'orologio (D179); la chiave `galleria.v1.cfg` tiene i tre valori (impostazioni mostrate, pagina senza snapshot e, da S23, il suo formato) se il
    PKJS riparte a pagina aperta (D180). Con `settingsSet` vero nulla cambia: due telefoni con impostazioni proprie → vince
    l'ultimo che si collega (D134).
  - **Aspetti sul telefono (AF, D209; regole in `src/pkjs/CLAUDE.md`)**: `photos[k].look` = `[layout, font, digit_style, text_color]`, −1 = come
    le altre. *Tre stati*: assente = questo telefono non ha mai deciso (la pagina mostra l'aspetto che ha l'orologio, il telefono non lo impone);
    esplicito con almeno una voce; esplicito tutto −1 = «come le altre» deciso qui, e toglie l'aspetto dall'orologio. MSG 13 parte solo
    se la tabella differisce dall'`HELLO`. Con un orologio 1.2.0 non parte niente e la scelta resta sul telefono. Stessa foto su due
    telefoni con aspetti espliciti diversi: vince l'ultimo che si collega.
  - **Residui accettati** (dettaglio in `galleria-s18-release-110.md` §7): un campo cambiato prima di qualunque HELLO porta con sé i
    default del telefono; una foto locale mai inviata e tolta prima del primo HELLO può cancellare la foto che l'orologio ha in
    quello slot; con due orologi di cui uno alla 1.0.0 la nota `settings_note` può mancare; slot liberi insufficienti → le foto
    restano dove le ha messe la pagina; LECO con stile ≠ 0 (solo hook o dev server): cambiando il font lo stile ricompare; finché
    il telefono non è né autorità né specchio la nota dice «valgono quando tocchi Salva» ma un Salva senza modifiche non manda nulla.
    **Di AF (D218)**: (a) una strip che non si carica si riprova solo al cambio di aspetto, alla Quick View o al riavvio; (b) se nello
    stesso Salva una foto torna «come le altre» e cambiano le generali, per la durata di un messaggio usa le generali vecchie; (c) con il
    Font di sistema come generale lo stile generale va a «pieno» (D21) e le foto che lo ereditano lo seguono; (d) una foto aggiunta che
    l'orologio ha già nello stesso slot, senza che il telefono lo sappia, tiene l'aspetto dell'orologio; (e) con due orologi la pagina
    mostra gli aspetti dell'ultimo `HELLO`; (f) un aspetto cambiato con un Salva a sync in corso arriva al giro dopo.
    **Di S22** (difetto vecchio, di emery e flint): in «Ora grande», durante una sync, la barra di «k/n» è tagliata di una riga in fondo allo schermo; `test_ui_time.c` lo
    ammette come noto. Da correggere quando il C dei due orologi cambierà di proposito.
    **Di S23** (difetto vecchio, su tutti e tre gli orologi e anche nella 1.2.0): alle 00:00 i passi sono «-» fino alle 00:01, visto in emulatore su emery; resta
    nella 1.4.0, si corregge in una versione successiva (D273, D280). Residui del telefono: specifica S23 §6.5 e §11.
  - **Insidie dell'emulatore (S18)**: per vedere «impostazioni allineate» su un telefono nuovo installare prima un'ALTRA
    watchface (altrimenti il PKJS di Galleria parte prima che `pebble install --logs` si attacchi); lo specchio resta nel
    `localStorage` di pypkjs fra una build e l'altra (serve un CRC diverso o `pebble wipe`); `settings: persist` non stampa
    `text_color` (per verificarlo serve il CRC); con `GALLERIA_DEBUG_INTERVAL=1` il telefono rifiuta il blob dell'HELLO
    (intervallo fuori lista): lo specchio non si prova con quella build.
  - **Orologio di `time_ms` in emulatore (S20)**: con il fw 4.44.3 secondi e millisecondi sono sfasati di uno scarto costante per
    avvio (visto con la sonda `drawprobe`; con la 4.48.3 sono coerenti; su un orologio vero mai misurato). **Dedotto, non provato**: una
    durata nei log di Galleria, `OPEN_MS` compreso, può uscire 1000 ms più lunga oppure 0 (fino alla 1.3.0 poteva far comparire senza motivo l'avviso di avvio lento).
  - Config page: pagina `data:` **senza `localStorage`**; in emulatore il dev server `tools/galleria_devserver.py` fa le sue
    veci (`Pebble.platform === 'pypkjs'`; `localStorage` di pypkjs = `dbm.dumb` → `removeItem`+`setItem` dev-only in
    `index.js`: il padding a 64 KiB non reggeva con nomi non ASCII).
- Log (S7, `src/c/gal_log.h`, regola 11): in produzione una riga per fase/evento (heap per fase, init dei moduli, un rigo per
  messaggio di controllo della sync, uno per foto ricevuta/caricata, uno per cambio foto, uno per decisione di colore, tutti gli
  ERROR/WARNING), formati ≤ 80 caratteri; tutto il resto è `LOGV` (solo `GALLERIA_LOG_VERBOSE`)
  o `LOGH` (solo `GALLERIA_DEBUG_HEAP`).
  **Righe di AF**: `look: slot=%u raw=%04x lay=%u font=%u sty=%u col=%u` (valori effettivi) quando l'aspetto effettivo cambia **e** c'entra una
  foto con scelte sue, mai all'avvio; `storage: record schema 3 (looks)` all'avvio, solo se il record letto è schema 3; `luma(look): …`.
  Senza aspetti per foto nessuna delle tre deve comparire (D216; `compare.py` e `AF0` cercano le prime due). La riga d'avvio `ui_time: cs= …`
  stampa ora disposizione, font e stile **effettivi**. Solo con gli hook: `looks: debug -> …` e due WARNING `looks: debug slot …`.
  **Righe di S22, solo nelle build di prova** (§Comandi): `geo: …` fino a `geo: end n=<righe>`, `ink: n= … min= bad=`, `NULLCHK …`, `FAIL n=…|io=…`, `CHK …`. In una build normale nessuna deve comparire.
  In produzione S22 non aggiunge righe; `storage: manifest size %d: ignored` esce anche per un file dello schema 1.
  **La forma della riga `luma(…)` la leggono anche altri**: `previewtest` (S23), `test_ui_time.c` e `tools/gate/round_parse.py`. Chi la cambia li aggiorna insieme, o diventano rossi.
- **Config page, anteprima della watchface, i18n della pagina, gate ripetibile**: tripwire e regole in
  `src/pkjs/CLAUDE.md` (caricato solo lavorando sotto `src/pkjs/`; da AF anche le regole della riga «Vale per»): **leggerlo prima** di toccare `test/test_page.js`,
  `test/test_preview.js`, `i18n/messages.json`, `../../tools/build_config_page.py` o `../../tools/build_i18n.py`.
- **Round 2 e telefono** (S23, D243, D263–D277; regole in `src/pkjs/CLAUDE.md`): la pagina conosce il formato 3 e le foto aggiunte da lì arrivano al Round 2. Ogni foto vale
  per il tipo di orologio con cui è stata aggiunta (campo `due` dell'album); **12 posti e impostazioni generali in comune** fra gli orologi. Provato solo su PC e in emulatore,
  dove la pagina arriva dal dev server: mai in una WebView vera, mai con un Round 2 vero. Le foto di `--album` del dev server vogliono ancora `--formats` per arrivare in raw6r.
- Stato dei lavori e delle release: `PIANO.md` §8, `../../docs/CONTINUA-QUI.md`, `store/PUBLISH.md` (non duplicarli qui).
  **Le release notes dello store si scrivono SOLO IN INGLESE** (regola dal 18/09/2026; `store/LISTING.md` §3). Il gate
  P01–P20 sul telefono (`../../docs/design/galleria-s13-ux4-gate-telefono.md`) non è mai stato fatto. **Visto dal vivo
  il 25/12/2026** (Time 2 + Android, 1.2.0 dello store): installazione, avvio, passi, data, config page, una foto, «Ora in basso» applicata
  senza riavvio; **non visti**: aggiornamento sopra un'installazione esistente, permesso negato, più foto, Quick View, «Ora grande», Pebble 2 Duo,
  iPhone (dettaglio: `../../docs/design/galleria-s20-base-nuova-120.md` §5.9). Gli **aspetti per foto** (AF) non sono mai stati provati dal vivo, e nessun Round 2 vero è mai stato provato: l'utente non lo ha (D184), non si cercano
  tester e le prove si fanno solo in emulatore (D242, D245). P09: le impostazioni
  applicate senza riavvio si leggono da `sync: msg=10 … code=0` e `luma(band|style)`, perché `settings: persist` è
  scritta solo in `settings_init` (dal S18 un SETTINGS identico non dà più righe `luma`); un `.pbw` non è riproducibile al byte (`manifest.json` porta un timestamp).
- **Screenshot nel repo** (politica dal 17/09/2026): `docs/design/galleria/` tiene **un set per gate** e ogni PNG è citato per
  nome in un `.md` (`docs/design/galleria/README.md` per le licenze delle immagini); le varianti di lingua/larghezza restano
  nell'archivio locale fuori repo (le serie `s13_ux1_*`/`s13_ux2_*` non sono versionate); `apps/*/*.png`, `*.pbw`, `build_s8/`
  e `.claude/settings.local.json` (pin del modello) sono in `.gitignore`; mai foto personali nel repo, né come file né dentro
  uno screenshot.
- **Log del PKJS solo ASCII** (F-S8-2): l'app Core Devices inoltra le righe `log()` al tool contando i caratteri ma mandando i
  byte UTF-8 → un byte perso per ogni accento e, con un accento in fondo alla riga, `pebble logs` muore (`UnicodeDecodeError` in
  libpebble2). Scrivere `si'`, `gia'`, `piu'`, `e'`, `-` nei messaggi di `index.js`/`album.js`/`sync.js` (i commenti possono
  avere accenti). **I dizionari di `i18n/messages.json` non passano MAI per `log()`** — viaggiano solo nell'hash dell'URL della
  config page; di lingua si logga il solo codice a due lettere (`[config] lang auto=it (watch it_IT)`).
  Righe nuove di S18: `[album] impostazioni allineate all'orologio (crc 0x…)`,
  `[album] impostazioni dell'orologio rifiutate (…)` (una per HELLO rifiutato), `[album] …: foto nuove negli slot alti (0->11,…)` o
  `…: slot alti insufficienti…`, `[config] galleria.v1.cfg non scritta|non letta|non tolta|non valida…`; il testo delle
  eccezioni dello storage passa da `errText` (solo ASCII, 40 caratteri).
  Righe nuove di AF: `[sync] ALBUM_LOOKS -> <codice>`; in `[sync] fine: {…}` la chiave `"looks":"<codice>"`, **ultima** e presente solo se il
  MSG 13 è partito (senza risposta, al posto del codice il motivo della chiusura); un esito diverso da OK entra nei falliti come `looks:<codice>`.
- Mai dichiarare una sessione finita senza build verde su tutte le piattaforme di `package.json`, screenshot controllati e `PIANO.md`/`CONTINUA-QUI.md` aggiornati.
