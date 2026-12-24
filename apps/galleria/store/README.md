# Asset per lo store — Galleria (S7 §2.12, sorgenti aggiornate in S9-prep, il 18-19/09/2026 e — flint — il 20/09/2026)

Immagini di presentazione dell'app (icone + screenshot) per la pubblicazione con
`pebble publish`. **Generate**, mai ritoccate a mano: l'unica sorgente di verità è
`make_assets.py`. Nessuna cornice, nessun testo aggiunto, nessun fotoritocco.

## Provenienza

Gli asset derivano da screenshot in `docs/design/galleria/`: i due storici dal **gate
S9-prep** (05/09/2026, emulatore, build normale, layout A, font Anton, 24 h, album vuoto
-> foto demo **CC0**); i **sei in più** sono stati chiesti dall'utente nella **notte del
18/09/2026**, a 0.4.0 già pubblicata: tre alle 01:13, tre «ora a tutto schermo» alle
01:21 (più un settimo, poi tolto), fra cui i due `store040_*` girati apposta con
l'emulatore sulla build 0.4.0. Quel settimo, `emery_screenshot_6.png` (layout B
Staatliches trasparente da uno screenshot **S8-stile** del 04/09/2026, con una foto di
prova **CC-BY-SA-4.0**), non è mai stato online ed è stato **tolto il 19/09/2026** su
decisione dell'utente; dal 20/09/2026 i tre flint vengono da tre foto CC0/PD che non sono
le demo (§«Foto degli screenshot flint»), le cinque emery restano demo CC0.

| Sorgente | Piattaforma | Dimensioni | Cosa ne esce |
|---|---|---|---|
| `../../../docs/design/galleria/s9_emery_a_anton_scura.png` (demo 1, aurora sul fiordo: testo bianco, più leggibile nelle icone) | `emery` (Pebble Time 2) | 200x228 | `icon_144/80/48.png` + `emery_screenshot_1.png` |
| `../../../docs/design/galleria/store100_flint_l2_onda.png` (**20/09/2026**: «Ora in basso» su *La grande onda di Kanagawa*, PD; emulatore, build 1.0.0, non una demo dell'app) | `flint` (Pebble 2 Duo) | 144x168 | `flint_screenshot_1.png` |
| `../../../docs/design/galleria/s9_emery_b_francois_trasparente3d_scura.png` (layout B, Francois One trasparente 3D; chiesto dall'utente il 18/09/2026) | `emery` | 200x228 | `emery_screenshot_2.png` |
| `../../../docs/design/galleria/s9_emery_a_anton_chiara.png` (demo 2 chiara: mostra il colore del testo automatico, nero) | `emery` | 200x228 | `emery_screenshot_3.png` |
| `../../../docs/design/galleria/store100_flint_a_terra.png` (**20/09/2026**: «Ora in alto» sulla Terra in falce vista dalla Luna, Apollo 17, NASA/PD) | `flint` | 144x168 | `flint_screenshot_2.png` |
| `../../../docs/design/galleria/store040_emery_b_anton_scura.png` (layout B «Ora grande», Anton pieno; emulatore, build 0.4.0 con `GALLERIA_DEBUG_LAYOUT=1`, 18/09/2026) | `emery` | 200x228 | `emery_screenshot_4.png` |
| `../../../docs/design/galleria/s9_emery_b_francois_trasparente3d_chiara.png` (layout B, Francois One trasparente 3D su demo chiara) | `emery` | 200x228 | `emery_screenshot_5.png` |
| `../../../docs/design/galleria/store100_flint_l2_gabbiano.png` (**20/09/2026**: «Ora in basso» sul gabbiano all'alba, Unsplash/CC0) | `flint` | 144x168 | `flint_screenshot_3.png` |

Le **icone** sono un ritaglio quadrato 200x200 dello screenshot emery, centrato
verticalmente (`y` da 14 a 214, cioè `(228-200)/2`): comprende l'ora grande, la riga
di stato (batteria / passi / data) e la parte alta della foto. Il ritaglio viene poi
ridimensionato con **LANCZOS** alle tre taglie richieste.

Le due foto demo sono **CC0 1.0** (Wikimedia Commons, S9-prep): si possono usare senza
problemi nelle immagini dello store (vale per i **cinque screenshot emery**; il settimo degli
extra, `emery_screenshot_6.png` con foto CC-BY-SA-4.0, è stato tolto il 19/09/2026).
Provenienza, autori e verifica della licenza in
[`../resources/photos/README.md`](../resources/photos/README.md). I **tre screenshot flint**
mostrano dal 20/09/2026 tre foto **che non sono le demo dell'app** (sezione qui sotto): CC0 o
pubblico dominio, verificate via API di Commons come le demo. Se le demo, le sorgenti o il gate
cambiano, **questi asset vanno rigenerati** (`make_assets.py`).

## Foto degli screenshot flint (20/09/2026)

Sul Pebble 2 Duo le demo dell'app (aurora, canyon innevato) in 1 bit diventano una tessitura
grigia: per lo store l'utente ha scelto, fra **190 candidate** CC0/PD di Wikimedia Commons
processate e giudicate in sessione (`PIANO.md` §8, voce del 20/09/2026 sera), tre immagini con
forme nette. **Non sono nel `.pbw`**: sono solo negli screenshot. Licenza verificata con
`extmetadata` dell'API di Commons (`LicenseShortName`), file scaricato dall'URL indicato.

| | `flint_screenshot_1` (onda) | `flint_screenshot_2` (Terra) | `flint_screenshot_3` (gabbiano) |
|---|---|---|---|
| Titolo | *The Great Wave off Kanagawa* (ristampa moderna della xilografia di Hokusai) | *Waning crescent earth seen from the moon* (Apollo 17) | *Sunrise seagull silhouette (Unsplash)* |
| Pagina `File:` | https://commons.wikimedia.org/wiki/File:The_Great_Wave_off_Kanagawa.jpg | https://commons.wikimedia.org/wiki/File:Waning_crescent_earth_seen_from_the_moon.jpg | https://commons.wikimedia.org/wiki/File:Sunrise_seagull_silhouette_(Unsplash).jpg |
| Autore | dopo Katsushika Hokusai (foto della ristampa: opera propria dell'uploader) | NASA | Alex Wigan (Unsplash `alwig64`, 2015) |
| Licenza | **Public domain** (`UsageTerms` «Public domain») | **Public domain** (opera della NASA) | **CC0 1.0** (template `{{Unsplash}}`, `publicdomain/zero/1.0`) |
| Originale | 4335×2990, SHA‑1 `47d3425548c5ff962cb225af1149cdedd2721f55` | 4160×4160, SHA‑1 `448fff0e3a35262ae305daf02ddd5fd03c9b83e2` | 3530×2353, SHA‑1 `d19edd1da14d7c425b53714237c066e7526561f6` |
| Scaricato | l'originale, SHA‑256 `44a8486abdf0330a3fe6b586e407506e738fe075fe0b5dfc43961e358fda7206` | thumb 1920 px (`iiurlwidth=1920`), SHA‑256 `88dbb604e55d0b6e72d5893efd231e725b661e837d4217253a7b73ee89c49309` | l'originale, SHA‑256 `c7e56a9846baef856d2fa9bbf3e708c514af619cfaa3d79af90dc79023c1a4f5` |
| Ritaglio flint (`photo_prep.py`, centrato, default) | `886,0 2562×2990` | `137,0 1645×1920` | `757,0 2016×2353` |
| `.raw1` (3.024 B) CRC32 | `0x518B749F`, 62,2 % bianchi | `0x2CEB3081`, 19,2 % bianchi | `0x192C2B32`, 48,5 % bianchi |
| Disposizione nello screenshot | «Ora in basso» (`layout` 2), testo nero | «Ora in alto», testo bianco | «Ora in basso», testo bianco sul mare |

Comandi (deterministici; il `.raw1` prende il posto di `resources/photos/demo_2.raw1` **solo per la
build dello screenshot**, poi `git checkout` della risorsa; ora 10:08, 6.532 passi):

```bash
cd ~/ProgettiClaude/Pebble
python3 tools/photo_prep.py --out /tmp/bw --name onda   ~/galleria-gate/bw/src/the_great_wave_off_kanagawa.jpg
cp /tmp/bw/onda.raw1 apps/galleria/resources/photos/demo_2.raw1
cd apps/galleria && GALLERIA_DEFINES="GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=2" pebble build   # Terra: senza GALLERIA_DEBUG_LAYOUT
git checkout resources/photos/demo_2.raw1
pebble wipe && pebble install --emulator flint && pebble emu-steps 6532 --emulator flint \
  && pebble emu-set-time 10:08:00 --emulator flint && pebble screenshot --emulator flint --no-open store100_flint_l2_onda.png
```

I JPEG sorgente e i `.raw1` stanno nell'archivio locale `~/galleria-gate/bw/` (`src/`, `raw/`,
`cands/*.json` con i metadati dell'API) e **non** entrano nel repo.

## Rigenerazione

```bash
cd ~/ProgettiClaude/Pebble/apps/galleria
python3 store/make_assets.py            # rigenera (idempotente: riscrive solo ciò che cambia)
python3 store/make_assets.py --check     # verifica senza scrivere (exit 1 se qualcosa differisce)
```

Richiede solo la stdlib di Python 3 e **Pillow**. Lo script fallisce subito se una
sorgente manca o non ha le dimensioni attese.

## File prodotti

| File | Dimensioni | Mode | Uso |
|---|---|---|---|
| `icon_48.png` | 48x48 | RGB | listing / anteprime e procedura Rebble (taglia del vecchio portale) |
| `icon_80.png` | 80x80 | RGB | `pebble publish --icon-small` |
| `icon_144.png` | 144x144 | RGB | `pebble publish --icon-large` |
| `emery_screenshot_1.png` | 200x228 | RGB | screenshot Pebble Time 2 (`pebble publish --screenshots`; online dal 05/09/2026) |
| `flint_screenshot_1.png` | 144x168 | RGB | **20/09/2026**: «Ora in basso» sull'onda di Kanagawa; **da caricare dalla dashboard** al posto di quello online dal 05/09/2026 (demo Bryce Canyon) |
| `emery_screenshot_2.png` | 200x228 | RGB | layout B trasparente 3D: **online al 19/09/2026** (verificato), caricato dall'utente dalla dashboard fra il 18/09 e il 19/09/2026 (la CLI carica screenshot solo dentro una release: `PUBLISH.md` §5) |
| `emery_screenshot_3.png` | 200x228 | RGB | layout A su foto chiara (testo nero automatico): **online al 19/09/2026**, dalla dashboard come sopra |
| `flint_screenshot_2.png` | 144x168 | RGB | **20/09/2026**: «Ora in alto» sulla Terra vista dalla Luna; **da caricare dalla dashboard** al posto di quello online dal 19/09 (demo aurora) |
| `emery_screenshot_4.png` | 200x228 | RGB | layout B «Ora grande», Anton pieno su aurora: **online al 19/09/2026**, dalla dashboard come sopra |
| `emery_screenshot_5.png` | 200x228 | RGB | layout B, Francois One trasparente 3D su demo chiara: **online al 19/09/2026**, dalla dashboard come sopra |
| `flint_screenshot_3.png` | 144x168 | RGB | **20/09/2026**: «Ora in basso» sul gabbiano all'alba; **da caricare dalla dashboard** al posto di quello online dal 19/09 (layout B su demo chiara) |

`store/` ha così **8 screenshot** (5 emery + 3 flint) + 3 icone. I 5 emery sono quelli online al
19/09/2026; i 3 flint sono **nuovi dal 20/09/2026** e vanno caricati dalla dashboard (dalla CLI gli
screenshot si sostituiscono solo dentro una release, `PUBLISH.md` §9): finché non lo sono, online
restano i tre precedenti (demo Bryce Canyon, demo aurora, layout B su demo chiara).

Gli screenshot conservano i pixel della sorgente in `docs/design/galleria/` (nessun
ridimensionamento); l'unica differenza rispetto a quei file è la conversione da RGBA
a **RGB** (canale alfa opaco e inutile, rimosso).

Le copie **online** non sono gli stessi file (verificato il 19/09/2026): lo store
**ri-codifica tutti i PNG in modalità palette** — gli emery (13-18 KB contro i 37-59 KB
del repo) con pochi pixel diversi (differenza media 0,04-0,14 su 255, 19-24 colori
online), i flint (2,8-3,1 KB) pixel-identici a 2 colori —, quindi **nessuno è
byte-identico**. `make_assets.py --check` confronta con i **file del repo**, non con lo
store.

### File di testo

Non sono generati: si scrivono a mano, solo in **inglese** e solo **ASCII**, e hanno la copia byte-identica in
[`LISTING.md`](LISTING.md) (§2 la descrizione, §3 le note).

| File | Caratteri (`wc -m`, con il newline finale) | Stato |
|---|---|---|
| `description.txt` | 942 | testo della **1.2.0**, **online dal 24/12/2026** (S20, variante B; 941 caratteri senza newline, `LISTING.md` §2.2); quello della **1.1.0** (887) è in `LISTING.md` §2.1, quello della 1.0.0 (827) è in `LISTING.md` §2 |
| `release_notes_1.2.0.txt` | 251 | note della **1.2.0**, **pubblicate il 24/12/2026** (S20; record in testa a `PUBLISH.md`) |
| `release_notes_1.1.0.txt` | 658 | note della **1.1.0**, **pubblicate il 24/12/2026** (record in testa a `PUBLISH.md`) |
| `release_notes_1.0.0.txt`, `release_notes_0.4.0.txt`, `release_notes_0.2.0.txt`, `release_notes_0.1.0.txt` | 506, 697, 473, 522 | pubblicate con le rispettive release |

### Nome degli screenshot

`pebble publish --help` (Pebble Tool v5.0.40, riverificato il 05/09/2026; testo identico nella 5.2.0 il 22/11/2026,
`publish.py:1121-1123`) dice, per `--screenshots`:

> Local screenshot/GIF files to upload in `--non-interactive` mode. Filenames must
> start with the platform name, e.g. `emery_screenshot.png`.

Il tool **richiede il prefisso di piattaforma all'inizio del nome**: per questo i file
si chiamano `<piattaforma>_screenshot_N.png` (la spec S7 §2.12 diceva
`screenshot_<piattaforma>_N.png`, corretta il 30/08/2026).

### Taglia delle icone (pebble-tool 5.0.40)

Nel **pebble-tool 5.0.40** i prompt interattivi dicono **`iconSmall` 80x80** e
**`iconLarge` 144x144** (`publish.py:759-760`; identici nella 5.2.0, `:837-838`): `--icon-small` vuole quindi
**`icon_80.png`**, non `icon_48.png` (48x48 era la taglia del vecchio portale Rebble e
resta buona per il listing e le anteprime).

Per una **watchface** il flusso interattivo **non chiede le icone** (il blocco è dentro
`if app_type == "watchapp"`), ma in modalità non interattiva i due flag vengono letti
**a prescindere dal tipo di app** (`publish.py:819-820`) e caricati come
`iconSmall`/`iconLarge` se valorizzati (`:871-889`): passarle funziona. Se il server
rispondesse 400, il comando fallisce **senza creare l'app** e basta rilanciarlo senza i
due flag `--icon-*` (vedi `PUBLISH.md` §5).

## Argomenti di `pebble publish`

```bash
pebble publish \
  --icon-small  store/icon_80.png \
  --icon-large  store/icon_144.png \
  --screenshots store/emery_screenshot_1.png store/flint_screenshot_1.png
```

Il **comando completo** per S9 (nome, versione, descrizione, release notes, `--source`,
`--non-interactive`, `--no-gif-all-platforms`) e i prerequisiti stanno in
[`LISTING.md`](LISTING.md) §6; la ricerca riga per riga sul sorgente del tool, con le
trappole (visibilità, GIF, sostituzione degli screenshot, procedura Rebble), sta in
[`PUBLISH.md`](PUBLISH.md). Galleria è una **watchface**: nessun banner richiesto. Dal
24/12/2026 (S18, D168) la release si costruisce con l'**SDK attivo 4.44** (`pebble build`; parte solo su
PebbleOS ≥ 4.44.3), si controlla con `tools/pbw_info.py` e si carica con `pebble publish --pbw`
(`PUBLISH.md`, sezione «Dal 24/12/2026 (S18)»): così è uscita la **1.1.0** il 24/12/2026, senza toccare icone e
screenshot. → 24/12/2026 (S20): la build di riserva 4.33.1 non fa più parte del progetto (D185); la **1.2.0** è uscita la notte del 24/12/2026
dal file congelato, senza ricompilare e senza toccare icone e screenshot (`PUBLISH.md`, sezione «Dal blocco 1 (S20): release 1.2.0»).
