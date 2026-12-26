# Galleria da Polso — watchface fotografica per Pebble Time 2 e Pebble 2 Duo

> **English.** *Galleria* is a watchface for the Pebble Time 2 (`emery`, 200×228, 64 colours) and Pebble 2 Duo (`flint`, 144×168 B/W) that rotates **your own photos**, cropped on the phone, behind a big crisp clock whose colour adapts to the picture. Written in C (watch) + PebbleKit JS (phone), with a config page that crops/dithers the photos in the browser and streams them to the watch over AppMessage. This repository is the whole workspace: the app (`apps/galleria`), the tooling, the research notes and the session-by-session development plan. Everything below is in Italian.

Questo repository è l'**area di lavoro completa** dei progetti Pebble: la watchface **Galleria** (`apps/galleria`, pubblicata: **1.2.0 dal 24/12/2026**, per PebbleOS 4.44.3 o superiore; prima **0.1.0 beta** e **0.2.0** il 05/09/2026, **0.4.0** il 18/09/2026, con la pagina delle impostazioni rifatta e lo spagnolo e il portoghese, **1.0.0** il 20/09/2026 e **1.1.0** lo stesso 24/12/2026), due app di prova usate per misurare la piattaforma (`apps/hello-emery`, `apps/heapprobe`), gli strumenti (`tools/`), la ricerca e i documenti di design (`docs/`) e il piano di sviluppo. È pensato per essere **clonato su qualsiasi computer** e ripreso da lì con Claude Code. Sul ramo git `round2` è in lavorazione la **1.4.0**, per il **Pebble Round 2** (`gabbro`, 260×260 rotondo): per ora solo la foto, provata solo in emulatore; la 1.4.0 non è pubblicata (sotto, «Stato»).

| emery (Pebble Time 2) | flint (Pebble 2 Duo) |
|---|---|
| ![Galleria su emery](docs/design/galleria/s9_emery_a_anton_scura.png) | ![Galleria su flint](docs/design/galleria/s9_flint_a_anton_chiara.png) |

## Ripartire su un computer nuovo

Requisiti: Linux x86_64 (verificato su Ubuntu 26.04), **niente sudo** (tutto va in `$HOME`), `git`, `curl`, `gcc`, `make`, `node` ≥ 22 con `npm` (test JS; `pebble sdk install` usa `npm`), `python3` con **Pillow** (strumenti e test), `apt-get`/`dpkg-deb` disponibili anche senza root (servono solo per estrarre le librerie di QEMU). Opzionali: Firefox snap + geckodriver (gate della config page nel browser), un display X/Wayland per l'emulatore (altrimenti `--vnc`).

```bash
git clone https://github.com/Rediro-MC/galleria-da-polso.git ~/ProgettiClaude/Pebble   # il percorso canonico usato nei documenti
~/ProgettiClaude/Pebble/tools/setup-env.sh                    # idempotente: uv, Python 3.13, pebble-tool 5.5.1 (dipendenze da tools/pebble-tool-constraints.txt), SDK 4.44 (707 MB), librerie QEMU, hook in ~/.bashrc
# per il lavoro sul Pebble Round 2: git -C ~/ProgettiClaude/Pebble switch round2   (un clone nuovo si apre su main)
exec bash                                                     # oppure: . ~/ProgettiClaude/Pebble/tools/pebble-env.sh
pebble --version && pebble sdk list                           # atteso: Pebble Tool v5.5.1 (active SDK: v4.44)

cd ~/ProgettiClaude/Pebble/apps/galleria
make -C test                                                  # test host: C (gcc), node, Python (104 s a macchina scarica il 26/12/2026)
pebble build 2>&1 | grep -A4 "MEMORY USAGE"
pebble install --emulator emery --logs                        # watchface nell'emulatore (screenshot: pebble screenshot --emulator emery --no-open shot.png)
```

Se il clone sta in un'altra cartella funziona lo stesso (`tools/pebble-env.sh` e `tools/setup-env.sh` deducono il percorso dalla propria posizione), ma i comandi nei documenti usano `~/ProgettiClaude/Pebble`. Il progetto usa un solo SDK, il 4.44: serve per sviluppo, emulatore, test, CI e, dalla Galleria 1.1.0, anche per le release dello store, che partono quindi solo su PebbleOS ≥ 4.44.3 (D168, decisa dall'utente il 22/11/2026; fino alla 1.0.0 le release erano compilate con il 4.33.1, fw ≥ 4.32). La build di riserva con il 4.33.1 (D169) non c'è più dal 24/12/2026 (D185).

I due repository di riferimento in `tools/` (`sdk-docs/`, 215 MB, e `pebble-watchface-agent-skill/`) **non sono versionati**: come riclonarli è scritto in `tools/README.md` §1–2. Fuori dal repo restano anche, sotto `~/galleria-gate/`, le **foto di prova** (`photos/`) e i **gate ripetibili della config page** (`ux/ux1…ux4/`: `mkstate_ux*.js`, `shots.py`, `scan_px.py`, `scan_words.py`, `cmp_preview.py`, `mkurl12.js` e gli screenshot completi di ogni giro) — su un clone pulito non ci sono, e i comandi che li nominano in `apps/galleria/CLAUDE.md` e in `docs/design/galleria-s13-ux-casual.md` vanno rieseguiti solo con quell'albero a fianco. Vale anche per i riferimenti del gate in emulatore di `tools/gate/` (per la 1.3.0 `gate/af2a` per gli screenshot e `gate/af2f` per i flussi telefono-orologio; per la 1.2.0 `s20-2026-12-24/banco/s20b` e `…/s20f`); `realm_guard.js`, che serve a `tools/galleria_csp_check.py`, non è nel repo per la sua licenza (GPL-3.0) e lo scarica lo strumento. Non sono versionati neppure i **log dell'orologio reale** e dell'emulatore (`apps/*/*.log`, `.gitignore`): i numeri che contano sono riportati nei documenti, in particolare in `docs/design/galleria-s8-risultati.md`.

## Come si lavora (Claude Code)

- `CLAUDE.md` (radice) — regole del progetto e di codice C; `apps/galleria/CLAUDE.md` — regole e comandi dell'app.
- `docs/CONTINUA-QUI.md` — **stato dei lavori e prossima sessione**: è il primo file da leggere.
- `apps/galleria/PIANO.md` — piano a sessioni (**S0–S12**, poi **UX-1…UX-4**, **S14–S20**, **AF** e **S21**), esiti, tabella memoria, decisioni, problemi aperti.
- `docs/design/galleria.md` — design (scelte **D1–D48**, wireframe, modello dati, protocollo, budget); le decisioni proseguono in `docs/design/galleria-s13-ux-casual.md` (**D49–D135**) e in `docs/design/galleria-s14-feature-v1.md` (**D136–D141**, S14), nelle analisi del firmware `galleria-s15-firmware-2026-10.md` e `galleria-s16-firmware-2026-11.md` (**D142–D161**, proposte), in `galleria-s17-toolchain-2026-11.md` (**D162–D167**), in `galleria-s18-release-110.md` (**D168–D180**, la 1.1.0), in `galleria-s19-piano-blocchi.md` (**D181–D184**, il piano dei prossimi blocchi), in `galleria-s20-base-nuova-120.md` (**D185–D204**, la 1.2.0), in `galleria-af-aspetto-per-foto.md` (**D205–D222**, l'aspetto dell'ora foto per foto: la 1.3.0, non ancora pubblicata) e in `galleria-s21-round2.md` (**D223–D237**, la foto sul Pebble Round 2: la 1.4.0, in lavorazione sul ramo `round2`). Specifiche di sessione: `galleria-s6-config-page.md`, `galleria-s7-qa.md`, `galleria-s8-*.md` (hardware, runbook Android, risultati, stile), `galleria-s9-*.md` (pubblicazione, issue PebbleOS), `galleria-s10-i18n.md`, `galleria-s11-*.md` (lingue es/pt, analisi anteprima), `galleria-s12-anteprima.md`, `galleria-s13-ux-casual.md`, `galleria-s13-ux4-gate-telefono.md`, `galleria-s14-feature-v1.md`, più la richiesta iniziale dell'utente in `galleria-richiesta-iniziale.txt` (tutti in `docs/design/`, indice in `docs/design/README.md`).
- `PIANO-SVILUPPO-PEBBLE.md` — piano generale della piattaforma (numeri, regole, matrice di QA, pubblicazione); `docs/ricerca/` — report di ricerca del 24–26/08/2026 (indice in `docs/ricerca/README.md`).
- Il lavoro è organizzato in sessioni; i compiti si dividono fra i modelli secondo **D172** (22/11/2026): **Fable** = orchestratore e scrittura del codice C dell'orologio, **Opus** = tutto il resto (regola in `CLAUDE.md` di radice, §Regole operative); ogni sessione lascia il repo compilabile e aggiorna `CONTINUA-QUI.md`.

## Struttura

```
apps/galleria/        watchface Galleria: src/c (C), src/pkjs (PebbleKit JS + config page), i18n/ (149 chiavi × 6 lingue),
                      resources/ (digits, fonts, photos), test/ (host: C, node, Python), store/ (listing, icone, screenshot),
                      README.md, PIANO.md, CLAUDE.md
apps/hello-emery/     smoke test dell'ambiente (Fase 0), compilato anche dalla CI
apps/heapprobe/       sonda di memoria (misure heap emery/flint, log in docs/fase0/)
tools/                README.md (24 sezioni numerate: una per strumento o gruppo di strumenti)
                      ambiente:  setup-env.sh, pebble-tool-constraints.txt, pebble-env.sh, qemu-pebble-wrapper, setup-adb.sh
                      release:   pbw_info.py (timbro SDK, firmware minimo, manifest, permessi, piattaforme, versione e UUID di un .pbw)
                      Galleria:  photo_prep.py, gen_digits.py, build_config_page.py, build_i18n.py, galleria_devserver.py,
                                 round_geom.py e gen_round_table.py (righe visibili dello schermo rotondo, S21),
                                 galleria_browser.py, galleria_gloss_check.py, galleria_logstats.py, gen_test_cards.py,
                                 gen_font_previews.py (fuori dalla build dal 13/09/2026, tenuto come strumento),
                                 galleria_csp_check.py (config page con la CSP dell'app Android, in Firefox),
                                 gate/ (gate ripetibile in emulatore: screenshot, flussi e Pebble Round 2; confronto del codice
                                 macchina; firmware delle release di PebbleOS; con il proprio README)
                      icone e colore: svg2pdc.py, pebble_image_routines.py, palette/, test/ (icon.svg → icon.pdc),
                                 upstream-py2/ (originali Python 2 di Pebble, non modificati)
docs/                 CONTINUA-QUI.md   stato dei lavori e prossimo passo
                      design/           README.md (indice), galleria.md, galleria-s6…s21-*.md, galleria-af-*.md, galleria-richiesta-iniziale.txt,
                                        galleria/ (208 screenshot dei gate e dello store, 6,5 MiB, con il proprio README delle licenze)
                      ricerca/          README.md (indice), 12 report + verifica-risultati.json, galleria/ (7 approfondimenti)
                      fase0/            log e screenshot delle misure del 24/08/2026 (heap, emulatori)
.github/workflows/    CI (4 job): build delle 3 app con pebble-tool 5.5.1 e SDK 4.44, timbro, permessi e piattaforme controllati con
                      pbw_info.py, e test host di Galleria; piattaforme attese: ramo round2 = emery, flint, gabbro; main e la
                      procedura di release = emery, flint, finché il Round 2 non esce; hello-emery e heapprobe = emery, flint sempre
```

## Stato e licenze

- Stato: **pubblicata** — nello store Core dal 05/09/2026: https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8 (autore Rediro; **0.1.0 beta**, tag git `v0.1.0-beta`, e **0.2.0** multilingua, tag `v0.2.0`, lo stesso giorno). **0.4.0 pubblicata il 18/09/2026** (tag git `v0.4.0`; nello store l'app si chiama **«Galleria»**, rinominata dall'utente dalla dashboard, verificato il 19/09/2026): **pagina delle impostazioni rifatta** (aggiungi foto in cima, anteprima della watchface con la tua foto e l'ora, «Altre impostazioni» ripiegate) **e spagnolo e portoghese** (pagina e data dell'orologio in sei lingue). (La **0.3.0** non è mai stata pubblicata: le sue novità sono uscite con la 0.4.0 e delle sue release notes resta solo il testo in `apps/galleria/store/LISTING.md` §3.1.) **1.0.0 pubblicata il 20/09/2026** (tag git `v1.0.0`, commit `dd628c0`; sessione S14; record della release in `apps/galleria/store/PUBLISH.md`): terza disposizione **«Ora in basso, info sopra»**, intervalli di rotazione «ogni 6 h» e «ogni 12 h», contorno automatico dell'ora già dal 15 % e «Ottimizza per lo schermo dell'orologio» spuntata di serie. Lo stesso giorno è andata online la sua **descrizione** (`PATCH` di `apps/galleria/store/PUBLISH.md` §0.1, 827 caratteri, lanciato su richiesta dell'utente; dal 24/12/2026 prima quella della 1.1.0, poi quella della 1.2.0). Il 20/09/2026 è stata aperta anche la issue [`coredevices/PebbleOS#2106`](https://github.com/coredevices/PebbleOS/issues/2106) sull'apertura lenta dei file persist (bozza e verifica in `docs/design/galleria-s9-issue-pebbleos.md`). **1.1.0 pubblicata il 24/12/2026** con la sua descrizione (sessione S18, `docs/design/galleria-s18-release-110.md`; tag git `v1.1.0` sul commit `1885716`, codice in `27fbced`, CI verde; record della release in `apps/galleria/store/PUBLISH.md`): richiede **PebbleOS 4.44.3 o più recente**; in lingua automatica il mese della data non resta in inglese quando il language pack dell'orologio non lo traduce; un telefono nuovo mostra le impostazioni dell'orologio e non le azzera al primo Salva; un evento della batteria che non cambia nulla non fa più ridisegnare; testi di aiuto aggiornati. È girata per la prima volta su un orologio vero il 25/12/2026, con una foto caricata da Android. **1.2.0 pubblicata il 24/12/2026** alle 23:36 con la sua descrizione (sessione S20, `docs/design/galleria-s20-base-nuova-120.md`; dal commit `7b88741`, CI verde; tag git `v1.2.0` su quel commit, messo il 25/12/2026; record della release in `apps/galleria/store/PUBLISH.md`): stesso programma della 1.1.0, con i permessi dichiarati nel modo nuovo (uno solo, «Health», per i passi). Per decisione dell'utente (D204) è uscita senza una prova su un orologio o un telefono veri; la prova si è fatta subito dopo, il 25/12/2026, con l'app installata dallo store su un Pebble Time 2 e un telefono Android: installazione, passi, pagina delle impostazioni e una foto, nessun difetto trovato. Non provati: l'aggiornamento sopra un'installazione esistente, il permesso negato, l'iPhone, il Pebble 2 Duo. **Su `main` c'è la 1.3.0, non ancora pubblicata** (sessione AF del 25/12/2026, `docs/design/galleria-af-aspetto-per-foto.md`; su GitHub dal 26/12/2026): l'aspetto dell'ora foto per foto, cioè disposizione, font, stile cifre e colore diversi per una singola foto; non è mai girata su un orologio vero. **Sul ramo `round2` è in lavorazione la 1.4.0, non pubblicata** (sessione S21 del 26/12/2026, `docs/design/galleria-s21-round2.md`): la 1.3.0 più la foto per il Pebble Round 2, che nell'emulatore riempie il cerchio, arriva dal telefono finto e sopravvive al riavvio. Manca il resto: l'ora è ancora fuori posto (blocco 3 del piano), la pagina delle impostazioni non conosce il Round 2 e le foto aggiunte da lì non gli arrivano (blocco 4), e nessun Round 2 vero è mai stato provato. Il codice macchina per Pebble Time 2 e Pebble 2 Duo è identico a quello della 1.3.0. Restano i passi sull'hardware (batteria 48 h, Pebble 2 Duo reale, iPhone oltre al primo giro del 06/09) e le migliorie in `apps/galleria/PIANO.md` §7/§8.
- Licenza del codice: **MIT** — testo in [`LICENSE`](LICENSE) («Copyright (c) 2026 Rediro»); autore **Rediro**. Font delle cifre: SIL OFL 1.1 (`apps/galleria/resources/fonts/`). Foto demo: **CC0 1.0** da Wikimedia Commons, senza obbligo di attribuzione (`apps/galleria/resources/photos/README.md`).
- Materiale di terzi ridistribuito nel repository (codice Pebble MIT, palette Apache-2.0, font OFL, foto CC0, screenshot storici CC-BY-SA-4.0): [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).
