# Galleria da Polso — watchface fotografica per Pebble Time 2 e Pebble 2 Duo

> **English.** *Galleria* is a watchface for the Pebble Time 2 (`emery`, 200×228, 64 colours) and Pebble 2 Duo (`flint`, 144×168 B/W) that rotates **your own photos**, cropped on the phone, behind a big crisp clock whose colour adapts to the picture. Written in C (watch) + PebbleKit JS (phone), with a config page that crops/dithers the photos in the browser and streams them to the watch over AppMessage. This repository is the whole workspace: the app (`apps/galleria`), the tooling, the research notes and the session-by-session development plan. Everything below is in Italian.

Questo repository è l'**area di lavoro completa** dei progetti Pebble: la watchface **Galleria** (`apps/galleria`, pubblicata: **1.1.0 dal 24/12/2026**, per PebbleOS 4.44.3 o superiore; prima **0.1.0 beta** e **0.2.0** il 05/09/2026, **0.4.0** il 18/09/2026, con la pagina delle impostazioni rifatta e lo spagnolo e il portoghese, e **1.0.0** il 20/09/2026), due app di prova usate per misurare la piattaforma (`apps/hello-emery`, `apps/heapprobe`), gli strumenti (`tools/`), la ricerca e i documenti di design (`docs/`) e il piano di sviluppo. È pensato per essere **clonato su qualsiasi computer** e ripreso da lì con Claude Code.

| emery (Pebble Time 2) | flint (Pebble 2 Duo) |
|---|---|
| ![Galleria su emery](docs/design/galleria/s9_emery_a_anton_scura.png) | ![Galleria su flint](docs/design/galleria/s9_flint_a_anton_chiara.png) |

## Ripartire su un computer nuovo

Requisiti: Linux x86_64 (verificato su Ubuntu 26.04), **niente sudo** (tutto va in `$HOME`), `git`, `curl`, `gcc`, `make`, `node` ≥ 22 con `npm` (test JS; `pebble sdk install` usa `npm`), `python3` con **Pillow** (strumenti e test), `apt-get`/`dpkg-deb` disponibili anche senza root (servono solo per estrarre le librerie di QEMU). Opzionali: Firefox snap + geckodriver (gate della config page nel browser), un display X/Wayland per l'emulatore (altrimenti `--vnc`).

```bash
git clone https://github.com/Rediro-MC/galleria-da-polso.git ~/ProgettiClaude/Pebble   # il percorso canonico usato nei documenti
~/ProgettiClaude/Pebble/tools/setup-env.sh                    # idempotente: uv, Python 3.13, pebble-tool 5.2.0 (dipendenze da tools/pebble-tool-constraints.txt), SDK 4.33.1 (riserva, 767 MB) e 4.44 (attivo, 707 MB), librerie QEMU, hook in ~/.bashrc
exec bash                                                     # oppure: . ~/ProgettiClaude/Pebble/tools/pebble-env.sh
pebble --version && pebble sdk list                           # atteso: Pebble Tool v5.2.0 (active SDK: v4.44); installato anche il 4.33.1 (riserva)

cd ~/ProgettiClaude/Pebble/apps/galleria
make -C test                                                  # test host: C (gcc), node, Python (~75 s)
pebble build 2>&1 | grep -A4 "MEMORY USAGE"
pebble install --emulator emery --logs                        # watchface nell'emulatore (screenshot: pebble screenshot --emulator emery --no-open shot.png)
```

Se il clone sta in un'altra cartella funziona lo stesso (`tools/pebble-env.sh` e `tools/setup-env.sh` deducono il percorso dalla propria posizione), ma i comandi nei documenti usano `~/ProgettiClaude/Pebble`. L'SDK attivo è il 4.44: serve per sviluppo, emulatore, test, CI e, dalla Galleria 1.1.0, anche per le release dello store, che partono quindi solo su PebbleOS ≥ 4.44.3 (D168, decisa dall'utente il 22/11/2026; fino alla 1.0.0 le release erano compilate con il 4.33.1, fw ≥ 4.32). Il 4.33.1 resta installato e in CI come build di riserva per fw ≥ 4.32 (`pebble build --sdk 4.33.1`, D169), perciò il codice non usa API nuove del 4.44 (`CLAUDE.md` §Vincoli di progetto). Per la prova con SDK 4.17 (decisione D5): `pebble kill`, poi `pebble sdk install 4.17` (attenzione: attiva da solo l'SDK appena installato → `pebble sdk activate 4.44` dopo; il download passa da `$TMPDIR`, meglio una cartella sotto la home).

I due repository di riferimento in `tools/` (`sdk-docs/`, 215 MB, e `pebble-watchface-agent-skill/`) **non sono versionati**: come riclonarli è scritto in `tools/README.md` §1–2. Fuori dal repo restano anche, sotto `~/galleria-gate/`, le **foto di prova** (`photos/`) e i **gate ripetibili della config page** (`ux/ux1…ux4/`: `mkstate_ux*.js`, `shots.py`, `scan_px.py`, `scan_words.py`, `cmp_preview.py`, `mkurl12.js` e gli screenshot completi di ogni giro) — su un clone pulito non ci sono, e i comandi che li nominano in `apps/galleria/CLAUDE.md` e in `docs/design/galleria-s13-ux-casual.md` vanno rieseguiti solo con quell'albero a fianco. Non sono versionati neppure i **log dell'orologio reale** e dell'emulatore (`apps/*/*.log`, `.gitignore`): i numeri che contano sono riportati nei documenti, in particolare in `docs/design/galleria-s8-risultati.md`.

## Come si lavora (Claude Code)

- `CLAUDE.md` (radice) — regole del progetto e di codice C; `apps/galleria/CLAUDE.md` — regole e comandi dell'app.
- `docs/CONTINUA-QUI.md` — **stato dei lavori e prossima sessione**: è il primo file da leggere.
- `apps/galleria/PIANO.md` — piano a sessioni (**S0–S12**, poi **UX-1…UX-4** e **S14–S18**), esiti, tabella memoria, decisioni, problemi aperti.
- `docs/design/galleria.md` — design (scelte **D1–D48**, wireframe, modello dati, protocollo, budget); le decisioni proseguono in `docs/design/galleria-s13-ux-casual.md` (**D49–D135**) e in `docs/design/galleria-s14-feature-v1.md` (**D136–D141**, S14), nelle analisi del firmware `galleria-s15-firmware-2026-10.md` e `galleria-s16-firmware-2026-11.md` (**D142–D161**, proposte), in `galleria-s17-toolchain-2026-11.md` (**D162–D167**) e in `galleria-s18-release-110.md` (**D168–D180**, la 1.1.0). Specifiche di sessione: `galleria-s6-config-page.md`, `galleria-s7-qa.md`, `galleria-s8-*.md` (hardware, runbook Android, risultati, stile), `galleria-s9-*.md` (pubblicazione, issue PebbleOS), `galleria-s10-i18n.md`, `galleria-s11-*.md` (lingue es/pt, analisi anteprima), `galleria-s12-anteprima.md`, `galleria-s13-ux-casual.md`, `galleria-s13-ux4-gate-telefono.md`, `galleria-s14-feature-v1.md`, più la richiesta iniziale dell'utente in `galleria-richiesta-iniziale.txt` (tutti in `docs/design/`, indice in `docs/design/README.md`).
- `PIANO-SVILUPPO-PEBBLE.md` — piano generale della piattaforma (numeri, regole, matrice di QA, pubblicazione); `docs/ricerca/` — report di ricerca del 24–26/08/2026 (indice in `docs/ricerca/README.md`).
- Il lavoro è organizzato in sessioni; i compiti si dividono fra i modelli secondo **D172** (22/11/2026): **Fable** = orchestratore e scrittura del codice C dell'orologio, **Opus** = tutto il resto (regola in `CLAUDE.md` di radice, §Regole operative); ogni sessione lascia il repo compilabile e aggiorna `CONTINUA-QUI.md`.

## Struttura

```
apps/galleria/        watchface Galleria: src/c (C), src/pkjs (PebbleKit JS + config page), i18n/ (134 chiavi × 6 lingue),
                      resources/ (digits, fonts, photos), test/ (host: C, node, Python), store/ (listing, icone, screenshot),
                      README.md, PIANO.md, CLAUDE.md
apps/hello-emery/     smoke test dell'ambiente (Fase 0), compilato anche dalla CI
apps/heapprobe/       sonda di memoria (misure heap emery/flint, log in docs/fase0/)
tools/                README.md (21 sezioni numerate: una per strumento o gruppo di strumenti)
                      ambiente:  setup-env.sh, pebble-tool-constraints.txt, pebble-env.sh, qemu-pebble-wrapper, setup-adb.sh
                      release:   pbw_info.py (timbro SDK, firmware minimo, manifest e versione di un .pbw)
                      Galleria:  photo_prep.py, gen_digits.py, build_config_page.py, build_i18n.py, galleria_devserver.py,
                                 galleria_browser.py, galleria_gloss_check.py, galleria_logstats.py, gen_test_cards.py,
                                 gen_font_previews.py (fuori dalla build dal 13/09/2026, tenuto come strumento)
                      icone e colore: svg2pdc.py, pebble_image_routines.py, palette/, test/ (icon.svg → icon.pdc),
                                 upstream-py2/ (originali Python 2 di Pebble, non modificati)
docs/                 CONTINUA-QUI.md   stato dei lavori e prossimo passo
                      design/           README.md (indice), galleria.md, galleria-s6…s18-*.md, galleria-richiesta-iniziale.txt,
                                        galleria/ (202 screenshot dei gate e dello store, 6,4 MiB, con il proprio README delle licenze)
                      ricerca/          README.md (indice), 12 report + verifica-risultati.json, galleria/ (7 approfondimenti)
                      fase0/            log e screenshot delle misure del 24/08/2026 (heap, emulatori)
.github/workflows/    CI: build delle 3 app con pebble-tool 5.2.0 × SDK 4.44 (release) e 4.33.1 (riserva), timbro controllato con pbw_info.py,
                      e test host di Galleria (matrice con i due SDK verde al primo giro, 24/12/2026)
```

## Stato e licenze

- Stato: **pubblicata** — nello store Core dal 05/09/2026: https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8 (autore Rediro; **0.1.0 beta**, tag git `v0.1.0-beta`, e **0.2.0** multilingua, tag `v0.2.0`, lo stesso giorno). **0.4.0 pubblicata il 18/09/2026** (tag git `v0.4.0`; nello store l'app si chiama **«Galleria»**, rinominata dall'utente dalla dashboard, verificato il 19/09/2026): **pagina delle impostazioni rifatta** (aggiungi foto in cima, anteprima della watchface con la tua foto e l'ora, «Altre impostazioni» ripiegate) **e spagnolo e portoghese** (pagina e data dell'orologio in sei lingue). (La **0.3.0** non è mai stata pubblicata: le sue novità sono uscite con la 0.4.0 e delle sue release notes resta solo il testo in `apps/galleria/store/LISTING.md` §3.1.) **1.0.0 pubblicata il 20/09/2026** (tag git `v1.0.0`, commit `dd628c0`; sessione S14; record della release in `apps/galleria/store/PUBLISH.md`): terza disposizione **«Ora in basso, info sopra»**, intervalli di rotazione «ogni 6 h» e «ogni 12 h», contorno automatico dell'ora già dal 15 % e «Ottimizza per lo schermo dell'orologio» spuntata di serie. Lo stesso giorno è andata online la sua **descrizione** (`PATCH` di `apps/galleria/store/PUBLISH.md` §0.1, 827 caratteri, lanciato su richiesta dell'utente; dal 24/12/2026 c'è quella della 1.1.0). Il 20/09/2026 è stata aperta anche la issue [`coredevices/PebbleOS#2106`](https://github.com/coredevices/PebbleOS/issues/2106) sull'apertura lenta dei file persist (bozza e verifica in `docs/design/galleria-s9-issue-pebbleos.md`). **1.1.0 pubblicata il 24/12/2026** con la sua descrizione (sessione S18, `docs/design/galleria-s18-release-110.md`; tag git `v1.1.0` sul commit `1885716`, codice in `27fbced`, CI verde; record della release in `apps/galleria/store/PUBLISH.md`, in testa): richiede **PebbleOS 4.44.3 o più recente**; in lingua automatica il mese della data non resta in inglese quando il language pack dell'orologio non lo traduce; un telefono nuovo mostra le impostazioni dell'orologio e non le azzera al primo Salva; un evento della batteria che non cambia nulla non fa più ridisegnare; testi di aiuto aggiornati. Non è ancora stata provata su un orologio o un telefono veri. Restano i passi sull'hardware (batteria 48 h, Pebble 2 Duo reale, iPhone oltre al primo giro del 06/09) e le migliorie in `apps/galleria/PIANO.md` §7/§8.
- Licenza del codice: **MIT** — testo in [`LICENSE`](LICENSE) («Copyright (c) 2026 Rediro»); autore **Rediro**. Font delle cifre: SIL OFL 1.1 (`apps/galleria/resources/fonts/`). Foto demo: **CC0 1.0** da Wikimedia Commons, senza obbligo di attribuzione (`apps/galleria/resources/photos/README.md`).
- Materiale di terzi ridistribuito nel repository (codice Pebble MIT, palette Apache-2.0, font OFL, foto CC0, screenshot storici CC-BY-SA-4.0): [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).
