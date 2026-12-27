# Galleria — listing per lo store (S9, P2)

> Preparato il **05/09/2026** (sessione S9-prep, spec `../../../docs/design/galleria-s9-pubblicazione.md` §2),
> corretto la sera stessa con i 7 rilievi dello scettico L2, i rilievi dell'audit di rilascio e la seconda
> revisione (L4: citazioni di §5 riallineate a `page.js` dopo P5/R13, `--name` non è obbligatorio, preambolo di §5).
> Ogni affermazione della descrizione ha una fonte in §5. La ricerca su `pebble publish` (tool 5.0.40; riletta sulla
> 5.2.0 il 21–22/11/2026, S17) sta in `PUBLISH.md`, in questa stessa cartella; qui c'è il comando pronto, ormai
> **senza segnaposto**: le decisioni **U1–U9** sono state prese dall'utente il **05/09/2026, sera** e sono riportate in §7 — licenza **MIT**
> (`LICENSE` in radice del repo), autore **Rediro**, foto demo CC0 confermate, repo GitHub **reso pubblico** per
> `--source`, SDK 4.33.1 confermato, visibilità gestita sul portale, prima release **0.1.0 (beta)**.
> **Niente viene pubblicato senza la conferma dell'utente** (spec §7): il comando di §6 si lancia a mano.
> **Rivisto il 14/09/2026 (sessione UX-4, decisioni D126/D131)**: lo store è ancora fermo alla **0.2.0**
> «Galleria for Pebble» e la **0.3.0 non è mai uscita**, quindi tutto il lavoro di S11/S12/UX-1/UX-2/UX-3 esce
> con **una sola release 0.4.0** — nuova §3.0 con le release notes 0.4.0, §2 con «Beta 0.4.0» e la variante
> «con anteprima» come alternativa, §5 ricontrollata **riga per riga** sui sorgenti di oggi, §6 e §7 riscritte
> su quello che resta da lanciare (lo fa l'utente, dopo il gate sul telefono).
>
> **Stato al 19/09/2026**: la **0.4.0 è pubblicata** dal **18/09/2026** e il titolo nello store è **«Galleria»**
> (rinominato **dall'utente dalla dashboard**, non con il `PATCH` di `PUBLISH.md` §0.1; verificato sull'API pubblica
> il 19/09/2026). La **mattina** del 19/09 la descrizione online era ancora quella della 0.2.0 — il testo del
> 05/09 senza il prefisso «Beta 0.2.0, », **777 caratteri** —, il `PATCH` di `PUBLISH.md` §0.1 restava da
> lanciare per la sola descrizione e in `store/` c'erano 9 screenshot (6 emery + 3 flint, `make_assets.py`
> esteso la notte del 18/09), 5 emery + 3 flint online.
>
> **Sera del 19/09/2026**: il `PATCH` di `PUBLISH.md` §0.1 è stato **eseguito** (descrizione online = il testo
> «Beta 0.4.0», **794 caratteri**; titolo «Galleria»); `emery_screenshot_6.png` (foto **CC-BY-SA-4.0**, mai
> online) è stato **tolto** su decisione dell'utente: **8 screenshot in `store/`** (5 emery + 3 flint),
> **tutti online**.
>
> **Stato al 20/09/2026**: la **1.0.0 è pubblicata** dalle **00:14 locali del 20/09/2026** (API
> `published_date` 2026-09-19T22:14 UTC; `pebble publish --non-interactive --no-gif-all-platforms --version
> 1.0.0 --release-notes …` con `store/release_notes_1.0.0.txt`, log locale `publish_100.log`; commit `dd628c0`
> + tag `v1.0.0`) e la **descrizione online è quella di §2** = `store/description.txt` (**827 caratteri**:
> «Three layouts», «or shake for the next one», «Version 1.0.0», niente «Beta»), mandata lo stesso giorno
> con un secondo `PATCH` di `PUBLISH.md` §0.1 (HTTP 200). **Titolo «Galleria» e 8 screenshot invariati**
> (`make_assets.py --check` verde prima del publish, niente rigenerazione). Questo documento è stato
> riallineato alla 1.0.0 il **20/09/2026**: §1, §2, §3.S14, §5, §6 e §7.
>
> **Stato al 24/12/2026 (S18)**: la **1.1.0 è pubblicata** dalle **14:17 locali** (record completo in testa a `PUBLISH.md`) e la
> **descrizione online è quella di §2.1** = `store/description.txt` (**887 caratteri**), mandata lo stesso giorno con il `PATCH` di
> `PUBLISH.md` §0.1; titolo, icone e screenshot invariati. Dove le note più vecchie di questo documento dicono «online =
> `store/description.txt`, 827 caratteri» si intende il testo della **1.0.0**, online fino a quel giorno (il blocco di §2). Dalla
> 1.1.0 serve **PebbleOS 4.44.3** (D168, scelta dell'utente). Il 24/12/2026, su richiesta dell'utente, il record della
> release è stato committato e pushato e il tag `v1.1.0` messo su `1885716`. Aggiornati: §1, §2, §2.1, §3.S18, §5, §6 e §7.
> → 24/12/2026 notte (S20): online c'è ora la 1.2.0, nota qui sotto.
>
> **Stato al 24/12/2026 notte (S20, blocco 1)**: la **1.2.0 è pubblicata** dalle **23:36 locali** (record completo in testa a
> `PUBLISH.md`), su richiesta dell'utente e senza la prova su Android (D204). La **descrizione online è quella di §2.2** =
> `store/description.txt` (**941 caratteri**, variante B), caricata alle 23:40 con `pebble app-update`; le note sono in §3.S20; titolo, icone e
> screenshot invariati. Il testo della 1.1.0 (§2.1) è storia. Nuovo §8: impatto sulla batteria.
>
> **Stato al 25/12/2026 (S20)**: **prova con l'app dello store** fatta su Android e Pebble Time 2, superata per ciò che è stato visto; esito
> e limiti nel record in testa a `PUBLISH.md`. Testi online invariati. Record e documenti committati e pushati il 25/12/2026, su
> richiesta dell'utente (`16dfa97`, CI verde); lo stesso giorno, sempre su richiesta, il tag `v1.2.0` messo su `7b88741`.
>
> **Stato al 26/12/2026 (AF)**: nei sorgenti c'è la **1.3.0** (aspetto dell'ora foto per foto, D222), su GitHub e **non pubblicata**. Online
> non cambia nulla; descrizione e note di rilascio della 1.3.0 non sono ancora scritte.
>
> **Stato al 26/12/2026 (S22)**: la prossima release è una sola, la **1.4.0** (dell'utente, **D247**), con dentro l'aspetto dell'ora foto per
> foto e il **Pebble Round 2**: la 1.3.0 non esce da sola. È in lavorazione sul ramo `round2`; online non cambia nulla. Descrizione e note
> della 1.4.0 non sono ancora scritte (blocco 5 del piano) e dovranno coprire tutte e due le novità. Per il Round 2 vale solo l'emulatore:
> niente tester (**D242**), si esce senza aspettarli (**D245**, dell'utente; che valga per il solo Round 2 è una lettura dell'orchestratore, da
> confermare → 27/12/2026, S23: confermata, D260) e la scheda lo dichiara («tested only in the emulator»). I suoi screenshot
> si faranno con le due foto demo CC0 (**D246**).
>
> **Stato al 27/12/2026 (S24, blocco 5)**: i testi della **1.4.0** sono **pronti e non ancora online** (**D283**): descrizione in §2.3 = `store/description.txt`, note in
> §3.S24. `round2` è unito a `main` (D261, D278); si esce senza la prova sul telefono (**D279**), quindi nessun testo dice «tested on». Con la release partono anche 12 screenshot
> (**D281**, **D282**). Procedura: `PUBLISH.md`, «Dal blocco 5 (S24): release 1.4.0»; l'esito starà nel record in testa a quel file. Fino ad allora online c'è la 1.2.0.
>
> **Stato al 27/12/2026 sera (S24)**: la **1.4.0 è pubblicata** dalle **20:17 locali** (record completo in testa a `PUBLISH.md`), su richiesta dell'utente e senza la
> prova sul telefono (D278, D279). La **descrizione online è quella di §2.3** = `store/description.txt` (**1.072 caratteri**), caricata alle 20:18 con `pebble
> app-update`; le note sono in §3.S24; online ci sono i **12 screenshot** di `store/`, i tre flint nuovi compresi. Titolo e icone invariati. Il testo della 1.2.0 (§2.2) è
> storia. La prova con l'app dello store spetta all'utente: esito non ancora noto. Nessun Round 2 vero è mai stato provato.

## 1. Identità dell'app

| Campo | Valore | Fonte |
|---|---|---|
| Nome nello store | **Galleria** dalla **0.4.0** (decisione **D42** di S11, 06/09/2026: si rinomina con il `PATCH` di `PUBLISH.md` §0/§0.1, `--form-string "title=Galleria"`). **Online «Galleria»** (verificato sull'API pubblica il 19/09/2026: rinominata **dall'utente dalla dashboard** fra il 18/09 e il 19/09, non con il `PATCH`, che è stato eseguito **due volte per la sola descrizione**: la sera del **19/09/2026** e il **20/09/2026** con la 1.0.0, `PUBLISH.md` §0.1; → una terza il **24/12/2026** con la 1.1.0; la descrizione della 1.2.0 è andata la notte dello stesso giorno con `pebble app-update --name Galleria`; → 27/12/2026, S24: così anche quella della 1.4.0). Il nome era stato messo da `--name` alla creazione | spec S9 §2 e `galleria-s11-lingue-es-pt.md` D42; `--name` è efficace **solo alla creazione** (`publish.py:806`, `:814`; `PUBLISH.md`, campo *name* e §9), quindi il nome si cambia solo via API/dashboard (`PUBLISH.md` §0) |
| Nome sull'orologio | **Galleria** (`displayName`) | `package.json` → `pebble.displayName` |
| Tipo | **watchface** (dedotto dal `.pbw`, non si dichiara) | `package.json` → `pebble.watchapp.watchface = true`; `PUBLISH.md`, campo *type* |
| Categoria | **nessuna**: per una watchface la CLI non chiede e non invia il campo | `PUBLISH.md`, campo *category* (`publish.py:777-779`, `848`) — sul portale Rebble la categoria è richiesta per le app, non per le watchface |
| Piattaforme | **Pebble Time 2** (`emery`, 200×228, 64 colori), **Pebble 2 Duo** (`flint`, 144×168 B/N) e, dalla **1.4.0** (27/12/2026), **Pebble Round 2** (`gabbro`, 260×260 rotondo, 64 colori), provato solo in emulatore (D242, D260) | `package.json` → `targetPlatforms`; `docs/design/galleria.md` §1 e §3.3 |
| Versione | Online: **1.4.0** — **pubblicata il 27/12/2026 alle 20:17** (record in testa a `PUBLISH.md`; aspetto dell'ora foto per foto, Pebble Round 2, pagina nuova; D223, D247, D278, D279). La **1.3.0** non è mai uscita da sola (D247). **1.2.0** — **pubblicata il 24/12/2026 alle 23:36** (record in testa a `PUBLISH.md`; S20: permessi nuovi di Pebble, manifest 2 con il solo `Health`; watchface e funzioni invariate; D186, D194, D204). **1.1.0** — **pubblicata il 24/12/2026 alle 14:17** (S18: mese in lingua automatica, impostazioni con un telefono nuovo, eventi della batteria, testi di aiuto; PebbleOS ≥ 4.44.3, D168; numero scelto dall'utente, D171). **1.0.0** — **pubblicata il 20/09/2026** (00:14 locali; API `published_date` 2026-09-19T22:14 UTC; commit `dd628c0`, tag `v1.0.0`) — S14: «Ora in basso», intervalli 6 h e 12 h, contorno di contrasto dal 15 %, «Ottimizza» spuntata di serie, via le frecce del font (D136–D141). Già pubblicate: la **0.4.0** il **18/09/2026** (tag `v0.4.0`; beta: spagnolo e portoghese di S11 **più** la pagina delle impostazioni rifatta — S12 anteprima, UX-1/UX-2/UX-3); la **0.1.0** (prima release, beta, decisione **U7**, tag `v0.1.0-beta`) e la **0.2.0** (multilingua en/it/de/fr, tag `v0.2.0`), queste due il 05/09/2026. La **0.3.0 non è mai stata pubblicata** (D126 di UX-4): ne resta solo il testo delle release notes in §3.1 — il file `store/release_notes_0.3.0.txt` è uscito dal repo il 17/09/2026 e il `.pbw` storico non è più in `build_s8/` | `package.json` → `version` = `1.4.0` sul ramo `round2` (D223, in lavorazione) e `1.3.0` su `main` (D222): nessuna delle due è pubblicata, e uscirà solo la 1.4.0 (D247) (→ 27/12/2026, S24: `1.4.0` anche su `main`, dopo l'unione; pubblicata lo stesso giorno, tag `v1.4.0` su `2e48dc8`); quella online fino al 27/12/2026 era `1.2.0`, dal 24/12/2026, S20, commit `7b88741`; `1.1.0` dal 22/11/2026, committato il 24/12/2026 con `27fbced`; `1.0.0` con il commit `dd628c0`, 20/09/2026; 0.4.0 dal 14/09, 0.3.0 solo nel repo dal 06/09, 0.1.0 il 05/09; il `1.0.0` di prima del 05/09 veniva dal commit iniziale `9afe0f0` del 30/08/2026 ed è stato portato a 0.1.0 da `87a4562`) |
| UUID | `6f2dd646-a76a-44ff-8719-b012d04c79a4` (minuscolo, immutabile) | `package.json` → `pebble.uuid` |
| Autore | **Rediro** — decisione **U2** presa il 05/09/2026 (nickname GitHub) | `package.json` → `"author": "Rediro"` (finisce in `companyName` del `.pbw` alla prima ricompilazione); nello store resta probabile che compaia il nome dell'account developer (`PUBLISH.md`, *uncertainties*) |
| Sorgente (`--source`) | `https://github.com/Rediro-MC/galleria-da-polso` — decisione **U4**: il repo viene **reso pubblico** (codice MIT), quindi si passa l'URL esplicito | spec §7 U4; `publish.py:808`, `:817`; `PUBLISH.md`, campo *source* e §6 |
| Licenza del codice | **MIT** — decisione **U1** del 05/09/2026 | `LICENSE` in radice del repo («Copyright (c) 2026 Rediro»); citata nella descrizione (§2) e in §4 |
| Visibilità | **sempre pubblica dalla CLI**: `--is-published` è **inerte** nella 5.0.40 → decisione **U6**: la visibilità (unlisted o pubblica) si gestisce **sul portale developer**, non da qui | `publish.py:548` e `:845-846` (`isPublished`/`visible` costanti `"true"`; nella 5.2.0 `:598` e `:927-928`, S17); `PUBLISH.md` §8 |
| Banner | non serve (obbligatorio solo per le watchapp) | `PUBLISH.md`, *rebble_steps*; `store/README.md` |

## 2. Descrizione per lo store (testo unico, pronto da incollare)

> → **24/12/2026 notte (S20)**: il testo **online e da incollare è quello della 1.2.0, in §2.2** (= `store/description.txt`).
> → **27/12/2026 (S24)**: online c'è ancora quello di §2.2, ma `store/description.txt` porta ora il testo della **1.4.0** (**§2.3**), da caricare dopo il suo publish.
> → **27/12/2026 (S24), 20:18**: il testo **online è quello della 1.4.0, in §2.3** (= `store/description.txt`).
>
> → **24/12/2026 (S18)**: quello della **1.1.0** è in §2.1, online fino alla notte dello stesso giorno. Qui sotto
> resta, come **storia**, quello della **1.0.0**, online dal 20/09 al 24/12/2026: le note che seguono parlano di quello.

> **Riscritta il 20/09/2026 per la 1.0.0** (commit `dd628c0`): **827 caratteri** ASCII (`wc -m store/description.txt` = 828 con il newline finale), **online dal 20/09/2026** con il `PATCH` di `PUBLISH.md` §0.1 (HTTP 200) — **oltre** gli **800** chiesti dall'utente per la 0.4.0, che lo store ha comunque accettato (il suo tetto reale non è noto, riquadro qui sotto). Rispetto al testo della 0.4.0 (794 caratteri, online dalla sera del 19/09/2026) cambiano tre cose, tutte della **1.0.0**, +33 caratteri in tutto: (1) «Two layouts: time with steps, battery and date, or time only» → «**Three layouts: time on top or at the bottom**, with steps, battery and date, or time only» (**S14/D136**); (2) «shake for the next one» → «**or** shake for the next one» (ritocco di forma); (3) «**Beta 0.4.0**» → «**Version 1.0.0**» (numero di versione scelto dall'utente il 20/09/2026); `diff` con 3 righe cambiate su 9. Il resto di questa nota è la storia del testo fino alla 0.4.0, **riscritto il 06/09/2026** (allora per la 0.3.0, che non è mai uscita; per D126 il testo era destinato alla **0.4.0**, uscita il 18/09/2026 **senza** quel testo, mandato poi la **sera del 19/09/2026**): allora **794 caratteri**, sotto il tetto di **800** chiesto dall'utente. Rispetto alla stesura corta del 05/09 (789 caratteri, online dalle 23:27 di quel giorno, `PUBLISH.md` §0; al 19/09/2026, prima del `PATCH`, online c'era quel testo senza il prefisso «Beta 0.2.0, »: **777 caratteri**) cambiano quattro cose, tutte volute: (1) «**Designed for Pebble Time 2 (colour display); also runs on Pebble 2 Duo**» nel primo capoverso al posto della riga piatta «Pebble Time 2 and Pebble 2 Duo» del terzo; (2) «Photo upload tested on Android **and iPhone**» (prova del 06/09, `galleria-s8-risultati.md` §S8b); (3) «Settings page in English, Italian, German, French, **Spanish and Portuguese**»; (4) «**Beta 0.4.0**» (era «Beta 0.3.0» fino al 14/09: D126, unica modifica di UX-4 al testo — *variante minima*, `diff` con la sola riga 9 cambiata). Per far posto: «Pick and crop them on your phone» → «Crop them on the phone», «a shake skips to the next one» → «shake for the next one», «4 styles (solid, transparent, 3D)» → «4 digit styles», «PebbleOS 4.32 or newer» → «PebbleOS 4.32+», «Remove Galleria and install it again» → «Remove and reinstall Galleria».
>
> ⚠️ La descrizione **non si aggiorna con `pebble publish`** (→ 24/12/2026, S20: dal pebble-tool 5.5.1 c'è `pebble app-update`, che ha caricato la descrizione della 1.2.0: `PUBLISH.md`, «Dal blocco 1 (S20)») (`PUBLISH.md` §9): si manda con il `PATCH` multipart di `PUBLISH.md` §0 — **lo stesso comando che porta `title=Galleria`** (D42; il nome è già online, verificato sull'API il 19/09/2026, §1) — oppure si incolla in dashboard (https://appstore-api.repebble.com/dashboard). La release **1.0.0** è uscita il **20/09/2026** (00:14 locali) e **dallo stesso giorno** online c'è il testo di §2 = `store/description.txt` (**827 caratteri**, secondo `PATCH` di `PUBLISH.md` §0.1 **eseguito**, HTTP 200); dalla sera del **19/09/2026** c'era quello della 0.4.0 (**794 caratteri**) e prima ancora quello della 0.2.0, 777 caratteri (nota di testa del documento e blockquote qui sopra). → **24/12/2026**: online il testo della **1.1.0** (§2.1, **887 caratteri**, terzo `PATCH`, HTTP 200) e, dalle 23:40, quello della **1.2.0** (§2.2, **941 caratteri**, con `pebble app-update`). → **27/12/2026**: dalle 20:18 quello della **1.4.0** (§2.3, **1.072 caratteri**, con `pebble app-update`).

Lo store **non è localizzato**: un solo testo in inglese (la riga italiana della prima stesura è
caduta con la riscrittura corta). **827 caratteri** (testo della **1.0.0**, online dal 20/09 al 24/12/2026; in
`store/description.txt` fino al 24/12/2026; erano 794 fino alla 0.4.0), **tutto ASCII**, 5 capoversi: foto e rotazione
(con le piattaforme), ora e layout, limiti e lingue, procedura «rimuovi e reinstalla», crediti e
licenza.

> Il tetto reale dello store Core **non è noto**: nel sorgente di `pebble publish` non c'è nessun controllo di
> lunghezza e le pagine `developer.repebble.com/guides/appstore-publishing/…` danno 404 (`PUBLISH.md`,
> campo *description* e *uncertainties*). L'unico numero pubblicato è **1.600 caratteri** nella documentazione
> **Rebble** ("preparing a submission"), quindi indicativo. L'unico tetto mai fissato è quello chiesto
> dall'utente per la **0.4.0**: **800 caratteri**; il testo della **1.0.0** ne usava **827** (`PATCH` del
> **20/09/2026**, HTTP 200) e quello della **1.1.0** ne usa **887** (`PATCH` del **24/12/2026**, HTTP 200), quello della **1.2.0** **941** (`pebble app-update`, 24/12/2026), quello della **1.4.0** **1.072** (`pebble app-update`, 27/12/2026): accettati, quindi il tetto reale
> continua a non essere noto. Anche gli accenti sono evitati (il multipart va in UTF-8, ma il comportamento
> del server non è provato).

```text
Your photos as the watchface. Designed for Pebble Time 2 (colour display); also runs on Pebble 2 Duo. Crop them on the phone: up to 12 rotate on the watch, or shake for the next one.

Big bitmap clock: 6 fonts, 4 digit styles, white or black text from the photo. Three layouts: time on top or at the bottom, with steps, battery and date, or time only. 12 h or 24 h.

Works offline: photos and settings stay on the watch. PebbleOS 4.32+. Photo upload tested on Android and iPhone. Settings page in English, Italian, German, French, Spanish and Portuguese.

Slow to start after many photo swaps? Remove and reinstall Galleria: photos come back from the phone.

Version 1.0.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso. Fonts: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (OFL). Demo photos: CC0.
```

Lo stesso testo **era** in **`store/description.txt`** fino al 24/12/2026 (oggi nel repo si rilegge con
`git show d92b88d:apps/galleria/store/description.txt`). Il file è quello che manda il `PATCH` di `PUBLISH.md` §0
(`--form-string "description=$(cat store/description.txt)"`; alla prima pubblicazione era il
`--description` del comando di §6) e deve restare byte-identico al blocco del testo **online**, oggi §2.3 (fino al 27/12/2026 §2.2):
`wc -m store/description.txt` per ricontrollare la lunghezza (tetto chiesto dall'utente per la **0.4.0**: **800 caratteri** — il testo della **1.0.0**
ne usa **827**: lo store non ha un tetto noto e ha accettato il `PATCH`).
Verificato il **20/09/2026**: il blocco qui sopra e `store/description.txt` di allora erano byte-identici
(**828** caratteri con il newline finale, **827** senza; tutto ASCII, nessuna virgoletta doppia).
→ 27/12/2026 (S24): il file ora è identico al blocco di **§2.3**, il testo della 1.4.0 da caricare; online c'è ancora quello di §2.2. → caricato lo stesso giorno alle 20:18.

### 2.1 Testo della 1.1.0 — **online il 24/12/2026, fino alle 23:40**

```text
Your photos as the watchface. Designed for Pebble Time 2 (colour display); also runs on Pebble 2 Duo. Crop them on the phone: up to 12 rotate on the watch, or shake for the next one.

Big bitmap clock: 6 fonts, 4 digit styles, white or black text from the photo. Three layouts: time on top or at the bottom, with steps, battery and date, or time only. 12 h or 24 h.

Works offline: photos and settings stay on the watch. Photo upload tested on Android and iPhone. Settings page in English, Italian, German, French, Spanish and Portuguese.

Needs PebbleOS 4.44.3 or newer. On older firmware it does not start and the watch shows a warning: pick another watchface, update PebbleOS from the Pebble app, then switch back.

Version 1.1.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso. Fonts: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (OFL). Demo photos: CC0.
```

→ **24/12/2026 (S20)**: `store/description.txt` porta ora il testo di §2.2; quello qui sopra si rilegge con
`git show v1.1.0:apps/galleria/store/description.txt`.

Copia in **`store/description.txt`** (i due blocchi devono restare byte-identici; verificato il 24/12/2026 con `diff`):
**887 caratteri**, **888** con il newline finale (`wc -m` e `wc -c`: tutto ASCII, nessuna virgoletta doppia), 5 capoversi.
Online dal **24/12/2026** con il `PATCH` di `PUBLISH.md` §0.1, subito dopo la release 1.1.0: identico al file (senza il newline
finale), anche nelle descrizioni delle due piattaforme.
Rispetto al testo della 1.0.0 cambiano tre cose (+60 caratteri):

1. esce «PebbleOS 4.32+.» dal terzo capoverso;
2. il capoverso «Slow to start after many photo swaps? …» lascia il posto a «**Needs PebbleOS 4.44.3 or newer. …**» (D168, D171):
   la lentezza di avvio veniva dal firmware ed è corretta dalla 4.40.0, quindi su un firmware che fa girare la 1.1.0 non serve
   più; al suo posto c'è che cosa succede su un firmware più vecchio e come se ne esce;
3. «Version 1.0.0» → «**Version 1.1.0**».

Supera di 87 gli 800 caratteri chiesti dall'utente per la 0.4.0 e sta sotto i 1.600 della documentazione Rebble; il tetto vero
dello store non è noto. Riserve sul testo («pick another watchface» non dice il limite dei 30 s; «tested on Android and
iPhone» vale per le versioni precedenti): `PUBLISH.md`, «Da sapere sui testi prima di pubblicarli».

### 2.2 Testo della 1.2.0 — **online dal 24/12/2026 (23:40 locali) al 27/12/2026 (20:18 locali)**

```text
Your photos as the watchface. Designed for Pebble Time 2 (colour display); also runs on Pebble 2 Duo. Crop them on the phone: up to 12 rotate on the watch, or shake for the next one.

Big bitmap clock: 6 fonts, 4 digit styles, white or black text from the photo. Three layouts: time on top or at the bottom, with steps, battery and date, or time only. 12 h or 24 h.

Works offline: photos and settings stay on the watch. Galleria asks for one permission, Health, to show your step count; it does not use the internet. Settings page in English, Italian, German, French, Spanish and Portuguese.

Needs PebbleOS 4.44.3 or newer. On older firmware it does not start and the watch shows a warning: pick another watchface, update PebbleOS from the Pebble app, then switch back.

Version 1.2.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso. Fonts: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (OFL). Demo photos: CC0.
```

Copia in **`store/description.txt`** (i due blocchi devono restare byte-identici): **941 caratteri**, **942** con il newline finale,
tutto ASCII, nessuna virgoletta doppia, 5 capoversi. È la **variante B**, caricata il 24/12/2026 alle 23:40, **dopo** la release, con
`pebble app-update` (`PUBLISH.md`, «Dal blocco 1 (S20)»): online identica al file, anche nelle descrizioni delle due piattaforme.
Rispetto alla 1.1.0 cambiano tre cose (+54 caratteri):

1. entra la riga sui **permessi**: «Galleria asks for one permission, Health, to show your step count; it does not use the internet.»;
2. esce «Photo upload tested on Android and iPhone.»: quando è uscita, la 1.2.0 non era stata provata su nessun telefono (**D188**, **D204**);
3. «Version 1.1.0» → «**Version 1.2.0**».

**Perché la variante B.** D197 prevedeva due testi: la variante A (973 caratteri), con «Photo upload tested on Android.», solo dopo una
prova riuscita con «Galleria Test»; la **variante B** (941), senza quella frase, solo se l'utente decideva esplicitamente di uscire
**senza** la prova. L'utente ha deciso così la notte del 24/12/2026 (**D204**): la prova si fa dopo, con l'app installata dallo store.

- A: `it does not use the internet. Photo upload tested on Android. Settings page in English, Italian, …`
- B: `it does not use the internet. Settings page in English, Italian, …`

→ **25/12/2026 (S20)**: la frase «Photo upload tested on Android.» ora è **vera**: con la 1.2.0 dello store una foto è stata caricata da un
telefono Android su un Pebble Time 2 (record in testa a `PUBLISH.md`). Online, nel blocco qui sopra e in `store/description.txt` resta
la **variante B** finché l'utente non chiede di cambiarla: è una modifica pubblica della scheda.

→ **27/12/2026 (S24)**: `store/description.txt` porta ora il testo di §2.3. Quello qui sopra si rilegge con `git show 16dfa97:apps/galleria/store/description.txt`
(il tag `v1.2.0` ha ancora la variante A).

Supera di 141 gli 800 caratteri chiesti dall'utente per la 0.4.0 e di 54 il testo della 1.1.0 (887); lo store l'ha accettato. Resta
sotto i 1.600 della documentazione Rebble. Il tetto vero dello store non è noto.

### 2.3 Testo della 1.4.0 — **online dal 27/12/2026 (20:18 locali)**

Caricato alle 20:18:23, dopo il publish, con `pebble app-update --name Galleria`; online identico al file. Nell'API la descrizione della sola voce `gabbro` di `hardware_platforms`
è **vuota**: non si vede né sulla pagina web né, da quanto si legge nel suo sorgente, nell'app Pebble, e si lascia così (**D286**; record in testa a `PUBLISH.md`).

```text
Your photos as the watchface. Designed for Pebble Time 2 (colour display); also runs on Pebble 2 Duo and on Pebble Round 2 (Round 2 tested only in the emulator). Crop them on the phone: up to 12 rotate on the watch, or shake for the next one.

Big bitmap clock: 6 fonts, 4 digit styles, white or black text from the photo. Three layouts: time on top or at the bottom, with steps, battery and date, or time only. Each photo can have its own layout, font, digit style and time colour. 12 h or 24 h.

Works offline: photos and settings stay on the watch. Galleria asks for one permission, Health, to show your step count; it does not use the internet. Settings page in English, Italian, German, French, Spanish and Portuguese.

Needs PebbleOS 4.44.3 or newer. On older firmware it does not start and the watch shows a warning: pick another watchface, update PebbleOS from the Pebble app, then switch back.

Version 1.4.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso. Fonts: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (OFL). Demo photos: CC0.
```

Copia in **`store/description.txt`** (i due blocchi devono restare byte-identici; verificato il 27/12/2026 con `cmp`): **1.072 caratteri**, **1.073** con il newline finale,
tutto ASCII, nessuna virgoletta doppia, 5 capoversi. Comando e controlli: `PUBLISH.md`, «Dal blocco 5 (S24): release 1.4.0», «Descrizione».
Rispetto alla 1.2.0 cambiano tre righe su nove (+131 caratteri):

1. nel primo capoverso entra il **Pebble Round 2**: «also runs on Pebble 2 Duo and on Pebble Round 2 (Round 2 tested only in the emulator)»;
2. nel secondo entra l'**aspetto per foto**: «Each photo can have its own layout, font, digit style and time colour.»;
3. «Version 1.2.0» → «**Version 1.4.0**».

**Perché così (D283).**

- **Nessun «tested on»**: la 1.4.0 esce senza la prova sul telefono, per decisione dell'utente (**D279**). La frase su Android, vera per la 1.2.0, qui non lo sarebbe.
- **«tested only in the emulator»** per il Round 2: nessun Round 2 vero è mai stato provato (D242, D245, D260), e chi legge deve saperlo prima di installare.
- **I due orologi sullo stesso telefono stanno solo nelle note** (§3.S24): è un caso di pochi, e senza dire che i 12 posti sono in comune la frase resterebbe a metà.

Le alternative scartate sono fuori dal repo, in `~/galleria-gate/s24-2026-12-27/wf/testi/ALTERNATIVE.md`. Resta sotto i 1.600 caratteri della documentazione Rebble; il tetto
vero dello store non è noto; il 05/09/2026, alla creazione dell'app (0.1.0), ne ha accettato uno di 1.493.
→ 27/12/2026 (S24): accettato anche questo, di 1.072.

### Alternativa per l'utente: la variante «con anteprima» (798 caratteri)

> **Non scelta e oggi superata** (D126: con la 0.4.0 è andata in rete la *variante minima* — **mandata la sera
> del 19/09/2026** —, cioè il testo del 06/09 con il solo «Beta 0.3.0» → «Beta 0.4.0»; dal **20/09/2026**
> online c'è il testo della **1.0.0**, `store/description.txt` = §2, **827 caratteri**, che dice già «Three
> layouts: time on top or at the bottom» e «Version 1.0.0»; dal **24/12/2026** quello della **1.1.0**, §2.1, e poi della **1.2.0**, §2.2). Il blocco qui sotto è fermo al **14/09/2026**:
> dell'idea resta solo la frase sull'anteprima, che nel testo in vigore continua a non esserci. Resta qui
> perché è l'unica alternativa preparata e l'utente può riprenderla senza rifare il lavoro: va però riportata
> **sul testo in vigore** (§2.2; → 27/12/2026, S24: §2.3) prima di incollarla in `store/description.txt` e in quel blocco, aggiungendo a
> §5 la riga di fonte indicata sotto.

La novità più visibile della 0.4.0 — l'**anteprima della watchface dentro la pagina** — nel testo minimo
non è nominata. Questa variante la dice con una frase, «*The settings page previews it on your photo.*»
(+45 caratteri), e paga sei tagli piccoli per restare sotto gli 800:

```text
Your photos as the watchface. Designed for Pebble Time 2 (colour); also runs on Pebble 2 Duo. Crop them on the phone: up to 12 rotate on the watch, shake for the next.

Big bitmap clock: 6 fonts, 4 digit styles, white or black text from the photo. Two layouts: time with steps, battery and date, or time only. The settings page previews it on your photo.

Works offline: photos and settings stay on the watch. PebbleOS 4.32+. Upload tested on Android and iPhone. Settings page in English, Italian, German, French, Spanish, Portuguese.

Slow to start after many swaps? Remove and reinstall Galleria: photos come back from the phone.

Beta 0.4.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso. Fonts: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (OFL). Demo photos: CC0.
```

**798 caratteri** senza il newline finale (799 con), ASCII, nessuna virgoletta doppia, 5 capoversi
(misurato il 14/09/2026 con `python3` sul testo qui sopra). Margine sul tetto di 800: **2 caratteri**.

| Taglio | Da | A | Costo | Effetto su §5 |
|---|---|---|---|---|
| «12 h or 24 h.» | presente | tolto | −14 | la **riga 15** resta senza fonte nel testo pubblicato: va marcata «non più dichiarata» |
| «(colour display)» | display | «(colour)» | −8 | riga 2 invariata nella sostanza |
| «shake for the next one» | one | «for the next» | −4 | riga 8 invariata |
| «Photo upload tested…» | Photo upload | «Upload tested…» | −6 | righe 20/21 invariate |
| «after many photo swaps?» | photo swaps | «swaps?» | −6 | riga 23 invariata |
| «Spanish **and** Portuguese» | and | virgola | −4 | riga 22 invariata |
| **frase nuova** | — | «The settings page previews it on your photo.» | **+45** | **riga nuova**: fonte `src/pkjs/config/preview.js` (modulo dell'anteprima), `src/pkjs/config/page.html:69-74` (`#wfPrev`, canvas `#wfPreview`, didascalia) e `page.js` `renderPreview()` — D43–D48 di S12, **D105** di UX-3 (motore unico, canvas scelto dallo stato; D92 per i 200/144 px CSS) |

Se l'utente la vuole, la strada più pulita **non** è limare ancora: è togliere un capoverso intero (per
esempio i crediti dei font, che stanno già in `THIRD-PARTY-NOTICES.md` e in §4 di questo file) e
scrivere la frase per esteso, invece di vivere con 2 caratteri di margine.

### Righe applicate e righe scartate (decisioni del 05/09/2026)

> **Storico, in due righe.** Nella prima stesura lunga (**1.493 caratteri**, 05/09/2026) è entrata la
> riga «Beta 0.1.0. Open source (MIT): github.com/Rediro-MC/galleria-da-polso» (U1, U4, U7), pagata
> accorciando la riga italiana di altrettanti caratteri; sono state **scartate** le due righe di
> attribuzione delle foto demo (avrebbero portato il testo a 1.532 e a 1.600 caratteri), perché le
> foto sono **CC0** e l'attribuzione non è obbligatoria — gli autori stanno in §4, in `README.md`
> §Licenze e in `resources/photos/README.md`. Quel testo non esiste più: in vigore è quello corto di
> §2.2 = `store/description.txt` (**941 caratteri**, 1.2.0): i conti su 1.500/1.600 caratteri sono solo storia.
> → 27/12/2026 (S24): in vigore è quello di §2.3 (**1.072 caratteri**, 1.4.0).

## 3. Release notes

Sono l'**unico campo testuale che si aggiorna a ogni release** dalla CLI (`PUBLISH.md`, campo
*releaseNotes*, `publish.py:547`): nome, descrizione e icone no (§9 di `PUBLISH.md`).

> **Regola dal 18/09/2026 (richiesta dell'utente): le release notes dello store si scrivono SOLO IN INGLESE.**
> Niente più righe per lingua come nella 0.4.0 (§3.0) e nella 0.2.0 (§3.2): quelle restano come storia.
> Restano valide le regole di forma: ASCII puro, nessuna virgoletta doppia, poche righe (5–6 finora),
> `wc -m` annotato.

### 3.S24 Release notes 1.4.0 (AF, S21–S23: aspetto per foto, Pebble Round 2, due orologi) — **pubblicate con la 1.4.0 il 27/12/2026 (20:17 locali)**

```text
Galleria 1.4.0 - runs on Pebble Round 2 (tested only in the emulator), and each photo can have its own clock look.
- Pebble Round 2: the photo fills the round screen and the time stays inside the circle in all three layouts. The settings page shows the circle while you crop, and a round preview.
- Look per photo: under Applies to, pick a photo and give it its own Layout, Font, Digit style and Time color. The rest stays like the others.
- Different watch models on one phone: each photo is for the model you added it with. The 12-photo limit and the general settings are shared.
- The slow start warning is gone. Help now warns that removing and reinstalling Galleria can delete the photos you added.
- Needs PebbleOS 4.44.3 or newer, as before.
```

Online nell'API pubblica identiche al file (senza il newline finale); record della release in testa a `PUBLISH.md`.
Copia in **`store/release_notes_1.4.0.txt`** (i due blocchi devono restare byte-identici; verificato il 27/12/2026 con `cmp`): **748 caratteri**, **749** con il newline
finale, **6 righe**, tutto ASCII, nessuna virgoletta doppia.

**Perché così (D283).** La prima riga dice le due novità e, subito, che il Round 2 è provato solo in emulatore. Poi una riga per ciascuna: (1) il Round 2, sull'orologio e nella
pagina (D238, D252, D265, D266); (2) l'aspetto per foto, con i nomi inglesi delle voci della pagina (D205, D210); (3) due modelli di orologio sullo stesso telefono, con i 12 posti e
le impostazioni generali in comune (D243); (4) l'avviso di avvio lento tolto e l'avvertenza nuova nell'Aiuto (D244, D275); (5) il requisito di PebbleOS, che non cambia (D168).
«Model» e non «watch», perché due orologi dello stesso modello ricevono le stesse foto. Nessuna promessa sulla batteria, nessun «tested on» (D279).
Il trattino al posto dei passi alle 00:00 resta (D280) e le note non lo dicono.

### 3.S20 Release notes 1.2.0 (S20: permessi nuovi) — **pubblicate con la 1.2.0 il 24/12/2026 (23:36 locali)**

```text
Galleria 1.2.0 - uses the new Pebble app permissions.
- One permission only: Health, to show today's steps on the watchface.
- No internet access.
- The watchface and its features are the same as in 1.1.0.
- Needs PebbleOS 4.44.3 or newer, as before.
```

Online nell'API pubblica identiche al file (senza il newline finale); record della release in testa a `PUBLISH.md`.
Copia in **`store/release_notes_1.2.0.txt`** (i due blocchi devono restare byte-identici): **250 caratteri**, **251** con il newline
finale, **5 righe**, tutto ASCII, nessuna virgoletta doppia.

**Perché così.** L'unica novità è il manifest: i permessi nuovi di Pebble, con il solo `Health` per i passi (D182, D189) e nessun
accesso a internet. Il codice dell'orologio, la pagina e il JavaScript sono quelli della 1.1.0 (D192), e il requisito di PebbleOS non
cambia (D168). Nessuna promessa sulla batteria, nessun «tested on».

### 3.S18 Release notes 1.1.0 (S18: B1, B2, B3, B5/B6) — **pubblicate con la 1.1.0 il 24/12/2026 (14:17 locali)**

```text
Galleria 1.1.0 - needs PebbleOS 4.44.3 or newer. Update the watch firmware first: on older firmware the watchface does not start (if a warning appears, pick another watchface, then update).
- Date in automatic language: the month is no longer shown in English when the watch language pack does not translate it (Italian, German, French, Spanish, Portuguese).
- Once connected, a new phone now shows the settings of your watch; its first Save keeps them.
- Photos added from a phone that has not seen the watch yet go to the last free slots instead of the first ones.
- Battery events that change nothing no longer redraw the watchface.
- Help texts updated.
```

Online nell'API pubblica identiche al file (senza il newline finale); record della release in testa a `PUBLISH.md`.
Copia in **`store/release_notes_1.1.0.txt`** (i due blocchi devono restare byte-identici; verificato il 24/12/2026 con
`diff`): **657 caratteri**, **658** con il newline finale, **6 righe**, tutto ASCII, nessuna virgoletta doppia. Le due righe
più lunghe (la prima e quella della data) passano i 120 caratteri: quel limite, come i 700 totali, era di D126 per la 0.4.0.

**Perché così.** La prima riga dice il requisito nuovo, l'unica cosa che può lasciare qualcuno senza watchface (D168), e la
via d'uscita; poi una riga per novità: (1) il mese della data in lingua automatica (**D173**); (2) il telefono nuovo che
prende le impostazioni dell'orologio (**D174**) — «Once connected» perché vale dopo il primo contatto fra i due; (3) le
foto negli ultimi slot liberi (**D174**, **D179**); (4) la batteria (**D175**); (5) i testi di aiuto (**D176**). Che cosa è stato
provato e che cosa no: `PUBLISH.md`, «Da sapere sui testi prima di pubblicarli»; verifiche in
`docs/design/galleria-s18-release-110.md` §4 e §5.

### 3.S14 Release notes 1.0.0 (S14: F01, F03, F04, F09, F25) — **pubblicate con la 1.0.0 il 20/09/2026 (00:14 locali)**

> ✅ **20/09/2026**: **1.0.0 pubblicata il 20/09/2026 alle 00:14 locali** con queste note (`store/release_notes_1.0.0.txt`, **505 caratteri** = 506 B con il newline finale, solo inglese), su richiesta dell'utente dopo la prova sul PT2 reale; commit `dd628c0` + tag `v1.0.0`; descrizione da **827 caratteri** online con il `PATCH` di `PUBLISH.md` §0.1. **Il record completo della release (comando, orari UTC, log, esito del `PATCH`, pre-check) è in `PUBLISH.md` in testa**, non qui. Il file è `store/release_notes_1.0.0.txt` e il blocco qui sotto ne è la copia byte-identica (verificato il 20/09/2026 con `diff`). La nota storica che segue racconta lo stato della bozza del 19/09.

> **Storia — la bozza del 19/09/2026**, superata dalla riga ✅ qui sopra: allora mancavano il **numero di
> versione** (**0.5.0 o 1.0.0**: l'utente ha scelto **1.0.0** il 20/09/2026, `package.json` → `version` =
> `1.0.0`) e la pubblicazione, fatta il **20/09/2026** su sua richiesta (§6, variante «nuova release»).
> Finché il numero non c'era la bozza teneva il segnaposto `X.Y.Z`: `store/release_notes_1.0.0.txt` è stato
> scritto e pubblicato quel giorno, e il blocco qui sotto ne è la copia. Nessuna riga per lingua: vale la
> regola del 18/09/2026 (solo inglese) in testa a §3.

```text
Galleria 1.0.0 - a new Clock at bottom layout, longer photo intervals, a clearer time on busy photos.
- Clock at bottom: the time sits at the bottom of the screen, with date, steps and battery just above it.
- Photo rotation: two new intervals, every 6 h and every 12 h.
- The outline that keeps the time readable comes on sooner, from 15% of clashing pixels.
- Optimize for the watch screen is now ticked by default for every new photo.
- Font row: the two arrows are gone, the menu alone picks the font.
```

**505 caratteri** (`wc -m` del blocco = **506** con il newline finale), **6 righe**, **tutto ASCII** e nessuna
virgoletta doppia, così la riga `--release-notes "$(cat …)"` resta innocua; riga più lunga **105** caratteri
(la seconda), quindi dentro i 120 per riga e i 700 totali che D126 usava come tetto per la 0.4.0.

**Perché così.** Prima riga di titolo come nella 0.4.0, poi **una riga per novità**, nell'ordine in cui l'utente
le incontra: (1) **«Ora in basso»**, la terza disposizione (**D136**: layout A specchiato, riga info sopra e cifre
a filo del fondo); (2) i due **intervalli nuovi**, ogni 6 h e ogni 12 h (**D139**); (3) il **contorno di contrasto**
che si accende **dal** 15 % di pixel in conflitto e non più oltre il 15 % (**D140**); (4) **«Ottimizza per lo
schermo dell'orologio» spuntata di serie** per ogni foto nuova (**D138**, che rovescia D6); (5) le **frecce del
font** tolte dalla riga «Font» (**D137**, che rovescia U-10/D63/D87). Le cose che l'utente **non vede** — statico
+220 B per piattaforma, dizionario a 134 chiavi, pagina a 85.058 B, tripwire e test — non entrano nelle note,
come nella 0.4.0.

✅ **Fatto il 20/09/2026**: `pebble publish` aggiorna **solo** versione, note e `.pbw` (§6), quindi insieme alla
release è stato lanciato il `PATCH` di `PUBLISH.md` §0.1 (HTTP 200). Online ci sono gli **827 caratteri** di
`store/description.txt` (= §2): «**Three layouts: time on top or at the bottom, with steps, battery and date,
or time only**» e «**Version 1.0.0**» al posto di «Two layouts» e «Beta 0.4.0». La regola resta: ogni cambio
del testo della descrizione vuole quel `PATCH`, mai la CLI.

### 3.0 Release notes 0.4.0 (S11 + S12 + UX-1/UX-2/UX-3) — **pubblicate con la 0.4.0 il 18/09/2026**

**696 caratteri** (`wc -m store/release_notes_0.4.0.txt` = 697 con il newline finale), **6 righe**,
**tutto ASCII** (niente accenti: «Espanol», «Portugues», «pagina», «apercu», «heisst», «piu'») e
nessuna virgoletta doppia, così la riga `--release-notes "$(cat …)"` resta innocua.

```text
Galleria 0.4.0 - simpler settings page, a preview with your photo and the time, Spanish and Portuguese; now called Galleria.
- Italiano: pagina piu' semplice, anteprima con la tua foto e l'ora, spagnolo e portoghese; ora si chiama Galleria.
- Deutsch: einfachere Seite, Vorschau mit deinem Foto und der Uhrzeit, Spanisch und Portugiesisch; heisst jetzt Galleria.
- Francais: page plus simple, apercu avec votre photo et l'heure, espagnol et portugais ; nouveau nom : Galleria.
- Espanol: pagina mas simple, vista previa con tu foto y la hora, espanol y portugues; ya se llama Galleria.
- Portugues: pagina mais simples, previa com sua foto e a hora, espanhol e portugues; agora se chama Galleria.
```

Copia in **`store/release_notes_0.4.0.txt`** (i due blocchi devono restare byte-identici; verificato
il 14/09/2026 con `diff`).

**Perché così.** Una riga per lingua come nella 0.2.0 e nella 0.3.0 (**D38**), sei righe perché le
lingue sono sei, la prima fa da titolo e porta l'inglese. Ogni riga dice **le stesse tre cose**, nello
stesso ordine, e nessun'altra: (1) la **pagina delle impostazioni è più semplice** (è il lavoro di
UX-1/UX-2/UX-3: «Aggiungi foto» in cima, «Altre impostazioni» ripiegate, ✕ a due tocchi); (2) c'è
un'**anteprima con la tua foto e l'ora** (S12, D43–D48); (3) ci sono **spagnolo e portoghese** (S11,
D39–D41) e l'app **si chiama Galleria** (D42: il nome è online dal rinomino fatto dall'utente in
dashboard fra il 18/09 e il 19/09/2026, non dal `PATCH`, lanciato poi la sera del 19/09 per la
descrizione — §1). Le novità che l'utente **non vede** (statico invariato, tripwire, test) non
entrano nelle note.

Il testo è la **variante A** («naturale») delle tre preparate dalla ricognizione di UX-4, scelta da
**D126** perché in tutte e sei le lingue si legge come una frase e non come un telegramma. Le altre due
(«col pulsante», che nomina «Aggiungi foto» in ogni lingua, e «nome prima») stanno in
`~/galleria-gate/ux/ux4/rapporti/R1c.md` §4, entrambe a 698 caratteri.

**Un ritocco al francese** (revisione di UX-4, unico scostamento dalla variante A, che D126 prendeva
verbatim): la riga fr diceva «; s'appelle Galleria.» ed era **l'unica delle sei** a non dire che il
nome è **nuovo** (en «now called», it «ora si chiama», de «heisst jetzt», es «ya se llama», pt «agora
se chama»; anche le note 0.3.0 di §3.1 dicevano «s'appelle **maintenant** Galleria»), quindi la terza
delle «stesse tre cose» mancava. «; **nouveau nom : Galleria.**» costa **4 caratteri** (riga fr 109 →
**113**, totale 692 → **696**: restano dentro i limiti di D126, riga ≤ 120 e totale ≤ 700) e usa lo
spazio prima dei due punti come il resto della riga. La forma verbale piena «s'appelle maintenant»
costava +11 e avrebbe portato il totale a 703, sopra il tetto.

**Il ritocco previsto da D126 non si applica**, ed è un conto, non un'opinione: D126 ammetteva di dire
«pagina delle impostazioni» invece di «pagina» *dove la riga resta ≤ 120 caratteri e il totale ≤ 700*.
Il totale è **696** (692 della variante A più i 4 del ritocco al francese qui sopra), quindi il budget
è di **4 caratteri**; la sostituzione più corta possibile costa
**11** (es «pagina de ajustes»), le altre da 12 a 19 (de «Einstellungsseite» +12, fr «page de reglages»
+12, pt «pagina de configuracoes» +17, it «pagina delle impostazioni» +19). Nessuna riga soddisfa
**entrambe** le condizioni: la sola es resterebbe sotto i 120 (108 → 119), ma porterebbe il totale a
**707**, e le altre sfondano tutt'e due i limiti. La
**prima riga**, che è quella che si legge nello store sopra le altre, dice comunque già «simpler
**settings page**». Le righe 1 e 3 (124 e 121 caratteri) superano i 120: il tetto per riga vale come
condizione del ritocco, non come vincolo del testo scelto, che D126 prende verbatim (salvo i 4
caratteri del francese qui sopra).

**Portoghese**: la riga dice «agora se chama Galleria» (registro brasiliano neutro, come il dizionario:
`i18n/README.md`), non il «a app chama-se» delle note 0.3.0, che erano PT-PT.
La stessa riga usa però «previa» e non il «pre-visualizacao» del dizionario (`sec_preview` pt =
«Pré-visualização»; `i18n/README.md` §«Regole», «Un concetto, una parola per lingua») **solo per il budget**:
la forma piena costa **+10** caratteri sul margine di **4** contato qui sopra. Non è una svista: se un
giorno il tetto si alza, la riga pt va riportata al termine del dizionario.

### 3.1 Release notes 0.3.0 (S11, spagnolo e portoghese) — **scritte per la 0.3.0, mai pubblicate: il testo resta solo qui**

> **Storia.** La 0.3.0 **non è mai stata pubblicata**: lo store è passato dalla 0.2.0 (05/09/2026)
> alla **0.4.0**, e le novità di queste note — spagnolo, portoghese e nome «Galleria» — arrivano agli
> utenti con le note di §3.0. Il file `store/release_notes_0.3.0.txt` è stato **tolto dal repo il
> 17/09/2026** (release mai pubblicata, file mai committato): il blocco qui sotto è l'**unico record**
> del testo. Non si passa a `--release-notes` (D126).

**620 caratteri** (621 B con il newline finale, misurati sul file quando era ancora nel repo), **6 righe**,
**tutto ASCII** (niente accenti: «Espanol», «Portugues», «pagina», «definicoes», «relogio», «heisst»)
e nessuna virgoletta doppia, così la riga `--release-notes "$(cat …)"` resta innocua.

```text
Galleria 0.3.0 - Spanish and Portuguese, on the settings page and on the watch; the app is now called Galleria.
- Italiano: la pagina e la data parlano anche spagnolo e portoghese; l'app ora si chiama Galleria.
- Deutsch: Seite und Datum sprechen jetzt auch Spanisch und Portugiesisch; die App heisst jetzt Galleria.
- Francais: la page et la date parlent aussi espagnol et portugais; l'app s'appelle maintenant Galleria.
- Espanol: la pagina de ajustes y la fecha del reloj ya hablan espanol; la app se llama Galleria.
- Portugues: a pagina de definicoes e a data do relogio ja falam portugues; a app chama-se Galleria.
```

Il file `store/release_notes_0.3.0.txt` non esiste più: il blocco qui sopra è il testo per intero.
Una riga per lingua come nella 0.2.0 (**D38**), ma ora sono **sei**: la prima riga fa da titolo e
porta l'inglese. Ogni riga dice le due sole novità visibili: la pagina delle impostazioni **e la
data dell'orologio** parlano anche spagnolo e portoghese (D39–D41: `es` = 5 e `pt` = 6 in
`enum GalLang`, abbreviazioni dei language pack `es_ES`/`pt_PT` in `src/c/datefmt.c` — «sá 5 sep» e
«Sáb 5 de Set» — e separatore delle migliaia `.` in entrambe, D41), e il **nome nello store diventa
«Galleria»** (D42: lo cambia il `PATCH` di `PUBLISH.md` §0, non le release notes).
Registro portoghese **PT-PT** («a pagina de definicoes», «a app chama-se»), diverso dalla base
brasiliana neutra del dizionario (`i18n/README.md`): le note di §3.0 lo hanno corretto.

### 3.2 Release notes 0.2.0 (S10, multilingua) — pubblicate il 05/09/2026

**472 caratteri** (`wc -m store/release_notes_0.2.0.txt` = 473 con il newline finale), **6 righe**,
**tutto ASCII** (niente accenti: `e'`, `Francais`, `reglages`) e nessuna virgoletta doppia, così la
riga `--release-notes "$(cat …)"` resta innocua.

```text
Galleria 0.2.0 - the settings page now speaks four languages.
- English: the page follows your watch language, or you can pick one under Language.
- Italiano: la pagina delle impostazioni e' in italiano, come la data sull'orologio.
- Deutsch: die Einstellungsseite ist auf Deutsch, ebenso das Datum auf der Uhr.
- Francais: la page de reglages est en francais, comme la date sur la montre.
- While photos are loading, the watch shows a sync icon and k/n instead of a word.
```

Copia in **`store/release_notes_0.2.0.txt`** (i due blocchi devono restare byte-identici).
Lo store non è localizzato, quindi il testo resta un blocco unico: **una riga per lingua**, scritta
in quella lingua, dice a chi legge che la pagina delle impostazioni parla anche la sua (decisione
**D38** della spec S10). L'ultima riga copre l'altra novità visibile sull'orologio: durante il
caricamento non c'è più la parola «Foto», ma un'**icona di sincronizzazione** e `k/n`
(D32; `src/c/ui_time.c` `prv_draw_sync_icon`) — coerente con una pagina in quattro lingue.
La data dell'orologio segue la stessa impostazione: in «Automatica» resta quella del firmware
(*language pack*), altrimenti usa le abbreviazioni della lingua scelta (D34, `src/c/datefmt.c`).

### 3.3 Release notes 0.1.0 (beta) — pubblicate il 05/09/2026

**521 caratteri** (`wc -m store/release_notes_0.1.0.txt` = 522 con il newline finale), **5 righe**, ASCII.
Riscritte la sera del 05/09/2026 per la prima release **0.1.0 (beta)** (decisione **U7**; il file si chiamava
`release_notes_1.0.0.txt`).

```text
Galleria 0.1.0 (beta) - first public release.
- Your photos, full screen: up to 12 on the watch, automatic rotation, shake to skip.
- Big bitmap clock: six fonts, four digit styles, automatic white or black text, two layouts.
- Photos and settings are kept on the watch; the phone is only needed to load them, with a photo counter on the screen while they arrive.
- Beta: tested on a Pebble Time 2 (PebbleOS 4.36.2) with the Android Pebble app; the Pebble 2 Duo build is checked in the emulator only, and iOS is untested.
```

Copia in **`store/release_notes_0.1.0.txt`** (anche qui i due blocchi devono restare byte-identici).
Il «photo counter» è il contatore «Foto k/n» mostrato durante la sync: nel **layout A** sta nella riga info
(oggi `src/c/ui_time.h:54-60`, contratto di `ui_time_set_sync_progress`, e `src/c/ui_time.c:837-841`, ramo `s_show_sync` con `prv_draw_sync_icon`: ricontrollati il 20/09/2026 dopo D136; nella build 0.1.0 la scritta era davvero «Foto k/n», da S10/D32 è icona + «k/n») e con **U8/R10** (applicato il 05/09/2026 dall'orchestratore)
compare anche nel **layout B**; per questo il testo dice solo «on the screen», senza nominare la riga info.
Con **R01** (05/09) contano anche le foto che il telefono salta, quindi il contatore arriva a `n/n` invece di
fermarsi prima (`src/c/sync_proto.h:35`). Residuo noto e accettato: se è **l'ultima** foto a essere saltata, la
sync si chiude prima che il contatore mostri `n/n`.
La riga «Beta: …» dice esplicitamente che è una **beta** e ripete i limiti di prova (Android sì, iOS no,
Pebble 2 Duo solo in emulatore).

## 4. Crediti

Da tenere nella descrizione (ultima riga) e, per esteso, qui e nel `README.md` dell'app.

- **Cifre**: Anton, Bebas Neue, Barlow Condensed (Bold), Francois One, Staatliches — tutti **SIL Open Font
  License 1.1**; i TTF non entrano nel `.pbw`, sull'orologio ci sono solo le strip PNG generate
  (`resources/fonts/README.md`: inventario con versione e sha256, `OFL-*.txt` per ognuno).
- **Foto demo** (2, mostrate quando l'album è vuoto): **CC0 1.0 (Creative Commons Zero)** da **Wikimedia Commons**,
  nessun obbligo di attribuzione, credito dato per correttezza:
  - demo 1 (scura, testo bianco): **«Northern Lights at Lauklines Norway» — Sebastian Kowalski**
    (`https://commons.wikimedia.org/wiki/File:Northern_Lights_at_Lauklines_Norway.jpg`, opera propria, `{{self|cc-zero}}`)
  - demo 2 (chiara, testo nero): **«Bryce Canyon After Snow» — Emanuel Hahn**
    (`https://commons.wikimedia.org/wiki/File:Bryce_Canyon_After_Snow_(Unsplash).jpg`, template `{{Unsplash}}` = CC0,
    revisione della licenza su Commons conclusa il 2018-07-02)

  Sostituite nel repo il **05/09/2026** (P1): `resources/photos/demo_1.raw6` 34.200 B CRC32 `0x2B7BE24F`,
  `demo_1.raw1` 3.024 B `0xA35A8FE7`, `demo_2.raw6` 34.200 B `0xC91AE01B`, `demo_2.raw1` 3.024 B `0xA7EF19B1`
  (verificati con `zlib.crc32` sui file del repo; stessi valori di `~/galleria-gate/s9/facts_s9.md`).
  Provenienza completa (URL, SHA-256/SHA-1, `--stats`, comandi `photo_prep.py` riproducibili, criteri di scelta)
  in **`resources/photos/README.md`**, riscritto il 05/09 con la chiusura di P1.
- **Foto dei tre screenshot flint dello store** (dal 20/09/2026; **non** sono nel `.pbw`, solo nelle immagini del
  listing; scelte dall'utente fra 190 candidate CC0/PD di Wikimedia Commons perché le demo in 1 bit non rendono):
  *The Great Wave off Kanagawa* (ristampa della xilografia di Hokusai, **pubblico dominio**), *Waning crescent earth
  seen from the moon* (Apollo 17, **NASA, pubblico dominio**), *Sunrise seagull silhouette* — **Alex Wigan** (Unsplash,
  **CC0**). Provenienza, SHA e comandi in **`store/README.md`** §«Foto degli screenshot flint».
- **Licenza del codice**: **MIT** — decisione **U1** presa dall'utente il 05/09/2026. Testo in **`LICENSE`** nella
  radice del repo («Copyright (c) 2026 Rediro»); il repo diventa **pubblico** (U4) e la descrizione lo dichiara
  («Open source (MIT): github.com/Rediro-MC/galleria-da-polso»). `README.md` §Licenze allineato.
- SDK e strumenti Pebble: PebbleOS Apache-2.0, pebble-tool MIT, SDK con EULA proprietaria
  (`../../../PIANO-SVILUPPO-PEBBLE.md` §13) — non serve citarli nel listing.

## 5. Affermazione → fonte

Ogni riga è una cosa che il **listing** dichiara **oggi**: una frase della descrizione (§2.3; fino al 27/12/2026 §2.2), una riga delle release
notes (§3) oppure un campo dell'identità (§1 — sono di questo tipo solo le righe 1 e 30, che il testo non scrive).
Le righe con ⚠️ dipendono da un lavoro non ancora chiuso.
I numeri di riga della config page si spostano a **ogni** intervento sulla pagina (P5 e R13 l'hanno fatto il 05/09,
UX-1/UX-2/UX-3 li hanno spostati tutti): il riferimento stabile è l'**identificatore** indicato accanto —
oggi `photosCap` (`page.html:30`, scritto da `page.js:399`), `UNAVAIL` + `applyUnavailable()` (`page.js:196`, `:198`;
era `NO_3D` fino a UX-2/D86), `footerLabels()` (`page.js:540`) e le chiavi `fix_step_1`…`fix_step_4` / `fix_tail`
(erano `FIX_STEPS`/`FIX_TAIL`, identificatori che **non esistono più**: `grep -rn "FIX_STEPS\|FIX_TAIL\|NO_3D" src/pkjs/ test/`
non trova nulla) — (→ 27/12/2026, S23: nei sorgenti della 1.4.0 non ci sono più nemmeno `fix_step_1`…`fix_step_4`; resta `fix_tail`, riscritta) — **ricontrollare i numeri con `grep -n` prima di pubblicare**. Tutti i riferimenti di questa
tabella sono stati ricontrollati riga per riga il **14/09/2026** (UX-4).
✅ **24/12/2026 (S18)**: i numeri di `page.js`, `ui_time.c`, `ui_time.h`, `settings.h`, `album.js` e `sync_proto.h` **nelle righe
della tabella** (e nelle due frasi qui sopra e qui sotto che citano `photosCap`, `UNAVAIL` e `footerLabels()`) sono riportati a
oggi con `grep -n`; quelli di `page.html`, `page_core.js` e `settings.c` non si sono mossi. Le note del 19/09 e del 20/09 che
seguono tengono i numeri di allora. Le righe marcate **1.1.0** e **1.2.0** valgono dal 24/12/2026, giorno delle due pubblicazioni.
⚠️ **27/12/2026 (S23)**: con la pagina nuova del ramo `round2` i numeri di riga di `page.html`, `page.js`, `page_core.js` e `album.js` si sono spostati
di nuovo e qui **non** sono stati riportati: si ricontrollano nel blocco 5, insieme ai testi della 1.4.0.
→ **27/12/2026 (S24)**: aggiunte in fondo alla tabella le righe **33–41**, con le frasi nuove della **1.4.0** e i numeri di riga di oggi, verificati uno per uno. I numeri delle righe **vecchie** non sono
stati riportati: per quelle vale l'identificatore scritto accanto.
→ **27/12/2026 (S24)**: la 1.4.0 è **pubblicata** dalle 20:17: dove le righe della tabella la dicono «non pubblicata», o dicono che online c'è la 1.2.0, è storia.
⚠️ **19/09/2026 (S14)**: i numeri si sono spostati un'altra volta. In `page.js` sono scesi di **~20 righe** (via le
due frecce del font e le loro funzioni, D137: `photosCap` 414 → **394**, `UNAVAIL`/`applyUnavailable()` 201/203 →
**192/194**, `footerLabels()` 554 → **535**, `#s_style_hint`/`#styleFlintHelp` 230/233 → **221/224**,
`fix_step_1`…`fix_tail` 1055/1061 → **1038/1044**), mentre quelli di `page.html` (30, 76, 106, 107) **non** si sono
mossi e `src/c/ui_time.c` è stato riscritto in più punti da D136 («Ora in basso»). Sono stati riportati a oggi i
riferimenti di **questo preambolo** e delle righe **6, 10, 14 e 22**; gli **altri `page.js:NN` e tutti gli
`ui_time.c:NN`** della tabella erano quelli del 14/09 e **non** sono stati ricontrollati prima della **1.0.0**
(pubblicata il 20/09/2026, §3.S14).
✅ **20/09/2026**: riportate a oggi anche le righe **4, 5, 12, 23, 24 e 29**, verificate con `grep -n` per
identificatore — `footerLabels()` `page.js:535` (`btn_add_ok` `:539`, `btn_save` `:543`), `UNAVAIL`/`applyUnavailable()`
`:192`/`:194` (chiamate `:211-212`), `#s_style_hint`/`#styleFlintHelp` `:221`/`:224`, `fix_step_1`…`fix_tail`
`:1038`/`:1044`, `photosCap` `:394`; `ui_time.h:54-60`, `ui_time.c` `:664` (`prv_draw_sync_icon`), `:465-467`,
`:803-809`, `:837-841`, `:1145-1147`, `:1156-1160`. Restano giusti i `page.js:NN` delle righe **7** (`:138`),
**11** (`:128-130`) e **15** (`:133-134`) e tutti i `page.html:NN`. ⚠️ I **`settings.h:NN`** delle righe **7, 10, 11, 15 e 22b**
erano invece **vecchi** (quattro slittati di 4 righe con il commento sopra `GalLayout` di S14/D136; quello di `GalFont` non
tornava già prima: il 19/09 della riga 10 erano stati ricontrollati solo i `page.js:NN`) e sono stati riportati a oggi il
**20/09/2026** (`/code-review`, `grep -n`): `GalFont` `:19-20`, `GalDigitStyle` `:23`, `GalClockMode`/`GalLeadingZero` `:24-25`, `GalOrder` `:28`, `lang` `:51`,
`gal_font_strip()` `:57-62`.
⚠️ **Dopo S10 (0.2.0) i testi non sono più in `page.html`/`page.js`**: quei file portano solo chiavi
(`data-i18n="lbl_layout"`, `T('opt_order_random')`), e le frasi italiane citate qui sotto si cercano in
**`apps/galleria/i18n/messages.json`** (`grep -n "Aggiungi foto" i18n/messages.json`). I riferimenti a `page.js:NN`
delle righe 4–24 valgono quindi per la **struttura** (quale elemento mostra cosa), non per il testo. Da UX-3
questo vale anche per i **due pulsanti del footer**: `page.html:106-107` (`#save`, `#cancel`) sono vuoti e
**senza `data-i18n`**, perché le etichette cambiano con lo stato della pagina e le scrive `footerLabels()`
(`page.js:540-553`: «Usa questa foto / Non aggiungere» con l'editor aperto, «Salva / Esci senza salvare»
altrimenti).

| # | Affermazione (descrizione / release notes / campo di §1) | Fonte |
|---|---|---|
| 1 | Watchface per Pebble Time 2 e Pebble 2 Duo | `package.json`: `watchapp.watchface = true`, `targetPlatforms ["emery","flint"]` (→ 27/12/2026, S24: con la 1.4.0 anche `gabbro`, riga 33) |
| 2 | Pebble Time 2 a colori, Pebble 2 Duo in bianco e nero | `docs/design/galleria.md` §1 (emery 200×228, 64 colori) e §3.3 (flint 144×168, 1 bit) |
| 3 | Le foto si vedono a schermo intero dietro l'ora | `docs/design/galleria.md` §1; §3.1/§3.2 (wireframe) |
| 4 | Le foto si **scelgono, si ritagliano e si salvano** dal telefono, nella pagina delle impostazioni | `src/pkjs/config/page.html:26-27` (`#file` + etichetta `#add`, chiave `add_photo` «Aggiungi foto», **in cima alla pagina** da UX-2/D80), `:39-57` (editor `#editor`: cornice `#crop` a `:42`, canvas dell'anteprima `#preview` a `:45`), `:106` (`#save`). ⚠️ **«Aggiungi all'album» non esiste più** (UX-3/**D107**, che porta la conferma del ritaglio nel footer): la conferma del ritaglio è `btn_add_ok` = «**Usa questa foto**», scritta **nel footer** da `footerLabels()` (`page.js:544`), mentre la vecchia coppia `#addRow` (`page.html:47`) resta `display:none` con i listener intatti (**D119**); «Salva» è `btn_save` (`page.js:548`). `README.md` §«Come si usa» |
| 5 | L'orologio ne tiene **fino a 12** | `src/pkjs/config/page_core.js:8` (`MAX_SLOTS = 12`); `src/pkjs/config/page.js:399` (`photosCap`: chiavi `photos_cap` «{0} di {1} foto» e `photos_cap_empty`); `docs/design/galleria.md` §2 D8 (12 slot in persist) |
| 6 | La foto cambia da sola, **da ogni 5 minuti a una volta al giorno** — ⚠️ **non più dichiarata**: la descrizione corta in vigore (§2.2) non contiene questa frase, che era della stesura lunga del 05/09. La riga resta perché la funzione c'è | `src/c/settings.c:31-33` (`prv_interval_valid`: 0, 5, 15, 30, 60, 180, **360**, **720**, 1440 — i due nuovi da **S14/D139**, 19/09/2026: «ogni 6 h» e «ogni 12 h» fra «ogni 3 h» e «ogni giorno»); etichette in `src/pkjs/config/page.js:135-137` (`o.interval_min`, da S14 **nove** voci; testi dalle chiavi `opt_never`/`opt_minutes`/`opt_hours`/`opt_one_day` di `i18n/messages.json`: «mai», «ogni 5 min» … «ogni giorno (alle 4:00)») |
| 7 | …in ordine o in modo casuale — ⚠️ **non più dichiarata** nel testo pubblicato (come la riga 6) | `src/c/settings.h:28` (`enum GalOrder`: sequenziale/casuale); default sequenziale in `src/c/settings.c:25`; etichette in `src/pkjs/config/page.js:138` (`o.order`, chiavi `opt_order_seq` «come l'elenco» / `opt_order_random` «a caso») |
| 8 | Una **scossa** passa alla foto successiva, **fino al riavvio della watchface** | `docs/design/galleria.md` §2 D10 rivista da D19 (tap service, offset **solo in RAM**, mai persistito: vale fino al riavvio); default `shake_next = 1` in `src/c/settings.c:26` |
| 9 | Ora disegnata con **cifre bitmap** | `docs/design/galleria.md` §2 D3 (sprite `2BitPalette` generati da TTF); `package.json` risorse `DIGITS_*` |
| 10 | **Sei font** | `src/c/settings.h:19-20` (`enum GalFont` … `GAL_FONT_COUNT = 6`: Anton, Bebas, Barlow, LECO, Francois One, Staatliches); etichette in `src/pkjs/config/page.js:126-127` (`o.font`); `resources/fonts/README.md`. ⚠️ **da S14/D137** (19/09/2026) la riga «Font» è tornata «etichetta + tendina»: le frecce `#fontPrev`/`#fontNext` di UX-2/D87 **non esistono più** (`grep -rn fontPrev src/pkjs/config/` e `grep -rn cycleFont src/pkjs/config/` non trovano nulla), la tendina resta la sola via. ⚠️ uno dei sei, `GAL_FONT_LECO`, **non è una strip bitmap** (`src/c/settings.h:58-63`: `gal_font_strip()` ritorna −1 per LECO) ed è l'unico che **non** funziona in «Ora grande» (`page.js:210` disabilita l'option con `layout === 1`; con «Ora in basso» di S14/D136 va, perché è il layout A specchiato): da **S14/D141** la chiave `opt_font_leco` lo dice al contrario, «**Font di sistema (tranne Ora grande)**» (en «System font (except Big clock)»), invece del «(solo Ora in alto)» di prima, che con tre disposizioni sarebbe falso. Il testo inglese lo conta dentro «Big bitmap clock» (scelta consapevole, il conteggio resta quello dell'enum) |
| 11 | **Quattro stili** di cifre: pieno, solo contorno, due con ombra 3D | `src/c/settings.h:23` (`enum GalDigitStyle`); `docs/design/galleria.md` §2 D21; etichette in `src/pkjs/config/page.js:128-130` (`o.digit_style`): da UX-1 sono «**pieno**», «**solo contorno**», «**contorno con ombra**», «**pieno con ombra**» (la parola «trasparente» è uscita dalla pagina; nel C l'enum resta `GAL_STYLE_OUTLINE`/`GAL_STYLE_OUTLINE_3D`) |
| 12 | Gli stili con contorno/ombra **sono pensati per il Pebble Time 2** e **sul Pebble 2 Duo i due 3D valgono come i piatti** | `docs/design/galleria.md` §2 D26 (su flint niente ombra: 2 → 1, 3 → 0); `src/pkjs/config/page.js:196-206` (`UNAVAIL` + `applyUnavailable()`, che sostituisce `NO_3D` da UX-2/D86) e `:215-216` (le due chiamate): su flint (dal S18/D177 la condizione è `fmt === 2`, quindi vale anche per un Duo scollegato) le due option 3D — e i due colori giallo/blu — sono `disabled` **e `hidden`**, con il testo `opt_style_no_flint` = «**{0} (non sul Duo)**»; `src/pkjs/config/page.html:66` (`#s_style_hint`, chiave `style_hint` «Con questo stile si leggono meglio Francois One e Staatliches.», mostrato da `page.js:225` **solo con stile 1 o 2 e font ≤ 2**, cioè Anton/Bebas/Barlow — D98) e `page.html:67` (`#styleFlintHelp`, chiave `style_flint_help`, mostrato da `page.js:229` solo su flint con lo stile 1: R13, l'avviso «contorno sottile» sta **solo nella pagina**, non nella descrizione); `PIANO.md` §7 (anello 1 px al limite su flint, O11 non fatto) |
| 13 | Il colore del testo (bianco o nero) lo sceglie l'orologio dalla foto | `docs/design/galleria.md` §2 D7 (luma sulla fascia, isteresi, contorno automatico); `src/c/luma.c` |
| 14 | **Tre disposizioni**: l'**ora** su un terzo di schermo, **in alto o in basso**, con **passi, batteria e data**, oppure sull'intero schermo da sola (**S14/D136**, 19/09/2026) | `docs/design/galleria.md` §3.1 (da S14 anche il wireframe «Ora in basso», `layout = 2`) e §3.2; §2 D13 (B = solo cifre in v1); `src/c/settings.h:16` (`enum GalLayout`: `GAL_LAYOUT_A` 0, `GAL_LAYOUT_B` 1, **`GAL_LAYOUT_A_BOTTOM` 2** = A specchiato, riga info sopra e cifre a filo del fondo), `GalInfoRowBits`; etichette in `src/pkjs/config/page.js:125` (`o.layout`, tre voci **nell'ordine 0, 2, 1**: «**Ora in alto, info sotto**», «**Ora in basso, info sopra**», «**Ora grande, senza info**»). La descrizione (§2 = `store/description.txt`, riga 3) dice «**Three layouts: time on top or at the bottom, with steps, battery and date, or time only**» **dal 20/09/2026**, mandata con il `PATCH` di `PUBLISH.md` §0.1 (non `pebble publish`; §3.S14) |
| 15 | **12 o 24 ore**, con o senza **zero iniziale** | `src/c/settings.h:24-25` (`GalClockMode`, `GalLeadingZero`, valore AUTO = come l'orologio); default AUTO in `src/c/settings.c:20-21`; etichette in `src/pkjs/config/page.js:133-134` (`o.clock_mode`/`o.leading_zero`: da UX-2 — voce **U-11** di `docs/design/galleria-s13-ux-casual.md` §4, chiavi `opt_clock_auto`/`opt_leading_zero_auto` — «**come l'orologio**», «12 h», «24 h» e «**sì con 24 h, no con 12 h**», «sì (09:05)», «no (9:05)»); le due voci stanno sotto «Altre impostazioni» (`page.html:77-80`, **UX-2/D88**) |
| 16 | Si aggiorna **una volta al minuto**, mai i secondi, nessuna animazione — ⚠️ **non dichiarata**: nessun testo online lo dice (residuo della stesura lunga del 05/09); resta vera come vincolo di progetto | `CLAUDE.md` dell'app («`MINUTE_UNIT` sempre; mai secondi; nessun timer continuo; animazioni: nessuna»); `docs/design/galleria.md` §1 |
| 17 | Funziona **senza telefono**: foto e impostazioni stanno sull'orologio | `docs/design/galleria.md` §1 e §4.2 (persist: manifest + 12 slot); `README.md` §Requisiti |
| 18 | **Due foto demo** incluse (finché non arriva la prima foto dell'utente) — ⚠️ il testo online dice solo «**Demo photos: CC0.**», non quante sono; il numero lo dice la pagina (`photos_cap_empty`: «l'orologio mostra 2 foto di esempio») | `docs/design/galleria.md` §2 D12; `package.json` risorse `DEMO_1_*`/`DEMO_2_*`; `resources/photos/` (4 file, §4) |
| 19 | Serve **PebbleOS 4.32 o più recente** | `docs/design/galleria.md` §2 D5 (SDK 4.33.1 → fw ≥ 4.32), **confermato dall'utente il 05/09/2026** (U5: si usa l'ultimo SDK, D5 chiusa); `README.md` §Requisiti. → 22/11/2026 (S17): resta vero finché la release si compila con il 4.33.1 (D162, da confermare con l'utente): una build 4.44 vuole fw ≥ 4.44.3 (`PUBLISH.md`, «Dal 22/11/2026 (S17)»). → 24/12/2026 (S18): valeva per la **1.0.0**, online fino a quel giorno; dalla 1.1.0 vale la riga 19b |
| 19b | **1.1.0** e **1.2.0**: serve **PebbleOS 4.44.3 o più recente**; su un firmware più vecchio la watchface non parte, l'orologio mostra un avviso e se ne esce con un'altra watchface o aggiornando PebbleOS (descrizioni §2.1 e §2.2, prima riga delle note §3.S18 e ultima delle note §3.S20) | **D168** (scelta dell'utente, SDK 4.44 → timbro 5.110); `tools/pbw_info.py` sul `.pbw` del 24/12/2026: firmware minimo 4.44.3; comportamento riprodotto in QEMU su 4.44.2: `docs/design/galleria-s17-toolchain-2026-11.md` §3 (l'altra watchface va scelta entro circa 30 s: i testi non lo dicono) |
| 19c | **1.1.0**, note: in lingua automatica il **mese non è più in inglese** quando il language pack non lo traduce (it, de, fr, es, pt) | `src/c/datefmt.c` `datefmt_auto_month()` e `src/c/ui_time.c` `prv_auto_month()` (**D173**); `test_datefmt` e collaudo in emulatore con l'hook `GALLERIA_DEBUG_AUTO_LANG`. ⚠️ Mai provato con un language pack vero → 25/12/2026 (S20): visto con il pack italiano su un Pebble Time 2 («Ven 25 Dic», log `mon=t`); le altre lingue no |
| 19d | **1.1.0**, note: un **telefono nuovo**, una volta collegato, mostra le impostazioni dell'orologio e il primo Salva le conserva | tupla `SETTINGS` nell'HELLO (`src/c/sync.c`, `sync_proto.c`), `watchSettings` e fusione a tre vie in `src/pkjs/album.js` (**D174**, D178, D180); A/B 1.0.0 / 1.1.0 in emulatore il 24/12/2026 (`docs/design/galleria-s18-release-110.md` §5). ⚠️ Mai provato con l'app Pebble vera |
| 19e | **1.1.0**, note: le foto aggiunte da un telefono che non ha ancora visto l'orologio vanno negli **ultimi slot liberi** | `_highSlots` in `src/pkjs/album.js`, `cfgNoWatch` in `src/pkjs/index.js` (**D174**, D179). ⚠️ Solo test host (`test_index_retry.js`, `test_album.js`); vale finché gli slot liberi bastano |
| 19f | **1.1.0**, note: gli **eventi della batteria** che non cambiano nulla non ridisegnano più la watchface | guardia in `ui_time_set_battery` (`src/c/ui_time.c`) e `s_batt_logged` in `src/c/main.c` (**D175**); collaudo in emulatore: zero `draw:` per i comandi identici |
| 19g | **1.2.0**: **un solo permesso, Health**, per i passi (§2.2 e note §3.S20) | `package.json` → `"manifestVersion": 2` e `usesPermissions` con il solo `Health`, motivo «To show today's steps on the watchface» (**D189**); l'unico uso è in `src/c/ui_time.c:635-637` (`health_service_metric_accessible`, `health_service_sum_today`); `pbw_info.py --expect-permissions Health` sul file congelato. → 25/12/2026: con l'app dello store su Android la scheda mostra l'autorizzazione ai dati sulla salute, concessa, e l'orologio un numero di passi; il permesso negato non è stato provato |
| 19h | **1.2.0**: **non usa internet** | nessun permesso `Internet` né `LocalNetwork`; la config page è un URL `data:` senza risorse esterne; i due soli `XMLHttpRequest` parlano con il dev server locale e servono solo in emulatore: `src/pkjs/devserver.js` (`http://localhost:8765`) e `postSave()` in `src/pkjs/config/page.js:961`. → 25/12/2026: con questi permessi la pagina si apre e salva su Android; iPhone non provato |
| 19i | **1.2.0**, note: watchface e funzioni **uguali alla 1.1.0** | **D192**: nessuna modifica a C, pagina e PKJS; confrontata al banco il 24/12/2026 con la 1.1.0 pubblicata: `.text`, `.data`, risorse e JavaScript identici (specifica S20 §5.2) |
| 20 | Il caricamento delle foto **è provato su Android e su iPhone** — → 24/12/2026 (S20): testo della **1.1.0**; **non più dichiarata** dalla 1.2.0, uscita senza la prova su Android (D204, §2.2); → 25/12/2026: per Android ora è vera anche con la 1.2.0, ma il testo online non lo dice | Android con la **1.2.0** dello store, 25/12/2026: PT2 con PebbleOS 4.48.3, una foto in 9 messaggi e 1.719 ms, CRC giusto (record in testa a `PUBLISH.md`). Prima, Android: `docs/design/galleria-s8-risultati.md` §«Ambiente del test» (app Pebble **1.11.0.3**, LAN dev connection) e §O2 (sync di foto vere sul campo). iPhone: stessa pagina, **§S8b** (06/09/2026, Galleria 0.2.0 dallo store su PT2 fw 4.36.2: pagina `data:` aperta **4 volte su 4** in WKWebView — **128.250**, **133.569** ×2 e **138.249** caratteri, quest'ultima nel log locale `run_ios_04.log:4`, **fuori repo** (`.gitignore`: `apps/*/*.log`), ripresa in `docs/design/galleria-s8-risultati.md` §S8b riga O10 —, 2 foto scelte dalla libreria, ritorno `pebblejs://close` applicato, una foto sincronizzata in 3,5 s) |
| 21 | Su iPhone **restano da provare** il salvataggio vicino al tetto dei 200 KB (4 foto), le **12 foto** e l'app in secondo piano: per questo la descrizione dice solo «tested», senza promesse. → 24/12/2026 (S18): vale anche per la **1.1.0**, mai provata su un telefono vero; la 1.2.0 non dice nulla sui telefoni (§2.2). → 25/12/2026 (S20): 1.1.0 e 1.2.0 viste su **Android** con una foto ciascuna; su iPhone nessuna delle due | `docs/design/galleria-s8-risultati.md` §S8b («Da fare al prossimo incontro iOS»: test 6–8 non fatti, l'utente ha interrotto); `PIANO.md` §7; `docs/design/galleria.md` §2 D1. Sono le prove del **gate sul telefono** di UX-4, pensato prima della 0.4.0 e non fatto (la release è uscita senza, §7; resta utile a release uscita): runbook `docs/design/galleria-s13-ux4-gate-telefono.md` (D128) |
| 22 | La **pagina delle impostazioni è in inglese, italiano, tedesco, francese, spagnolo e portoghese** (0.4.0) | `apps/galleria/i18n/messages.json` (**135 chiavi × 6 lingue** il 14/09/2026, **134 dal 19/09/2026** — S14: via `font_prev`/`font_next` con le frecce, D137, dentro `opt_layout_a_bottom`, D136 — `python3 -c "import json; len(json.load(open('i18n/messages.json')))"` → 134 (149 nei sorgenti dal 25/12/2026, sessione AF, la 1.3.0, non ancora pubblicata) (→ 27/12/2026, S23: **148** nei sorgenti del ramo `round2`, la 1.4.0, non pubblicata); file **39.495 B** → `src/pkjs/i18n.js` **36.197 B** dal 24/12/2026, S18/D176; erano 39.776 e 36.482 con la 1.0.0), sorgente unica, ordine it, en, de, fr, es, pt) → `tools/build_i18n.py` → `src/pkjs/i18n.js`; `src/pkjs/config/page.html` e `page.js` non contengono più testi ma **chiavi** (`data-i18n`, `T(…)`), sostituite con indici da `tools/build_config_page.py`; `docs/design/galleria-s10-i18n.md` D35/D36 e `galleria-s11-lingue-es-pt.md` **D39/D42** (registro es «tú», pt «você»). Fino alla 0.1.0 la descrizione diceva «the settings page is in Italian», la 0.2.0 «English, Italian, German and French» |
| 22b | La pagina **segue da sola la lingua dell'orologio**, e la si può scegliere a mano | `src/pkjs/index.js` `langAuto()` (D33: `getActiveWatchInfo().language` → `navigator.language` → `en`; log `[config] lang auto=…`); select «**Lingua (pagina e data)**» (`s_lang`, chiave `lbl_lang`) = **ultima riga visibile** della pagina, dentro `#misc` (`src/pkjs/config/page.html:76`), dopo l'Anteprima (`#wfPrev`, `:69-74`) e prima di «Altre impostazioni» (`#advBtn`, `:77`) — **UX-2/D49**; era la prima riga di `#settings` fino a UX-1 (D36). Impostazione `lang` al **byte 13** del blob (`src/c/settings.h:52`, `src/pkjs/album.js:91`, D31) |
| 22c | Anche **la data sull'orologio** segue la lingua scelta | `src/c/datefmt.c` (tabelle identiche ai language pack, formati per lingua: en «Sat 5 Sep», it «Sab 5 Set», de «Sa, 5. Sep», fr «Sam 5 Sept.», **es «sá 5 sep», pt «Sáb 5 de Set»**; separatore delle migliaia en `,` it/de/**es/pt** `.` fr spazio — S11 **D40/D41**) chiamato da `src/c/ui_time.c`; con «Automatica» resta `strftime` del firmware (D34); dalla **1.1.0** il mese viene dalla tabella se il pack non lo traduce (D173, riga 19c) |
| 23 | Se l'avvio diventa lento dopo molte sostituzioni di foto: **Rimuovi (non Aggiorna) e reinstalla** — → 24/12/2026 (S18): solo nel testo della **1.0.0**, online fino a quel giorno; **non più dichiarata** dalla 1.1.0 (§2.1), e nella pagina è l'ultima risorsa dopo l'aggiornamento di PebbleOS (D176) | `src/pkjs/config/page.js:1043` (i quattro passi, chiavi `fix_step_1`…`fix_step_4` di `i18n/messages.json`: «apri l'app Pebble sul telefono», «tocca Galleria nell'elenco delle app», «rimuovi Galleria dall'orologio (non aggiornarla)», «reinstalla Galleria») (→ 27/12/2026, S23: nei sorgenti della 1.4.0 i quattro passi non ci sono più, la procedura è la frase `fix_lead`, e l'avviso «si avvia lentamente» è tolto, D244); `README.md` §«Qualcosa non va?» (fino a S22 «Galleria si avvia lentamente?»); `docs/design/galleria.md` §2 D27 |
| 24 | Le foto **restano sul telefono** e tornano da sole — → 24/12/2026 (S18): come la riga 23, non più nella descrizione della 1.1.0; la pagina ora dice «se il telefono le ha ancora» (D176) → 25/12/2026 (S20): sul telefono Android dell'utente, dopo disinstallazione e reinstallazione dallo store, anche l'album del telefono era vuoto → 27/12/2026 (S23): nella pagina della 1.4.0, non pubblicata, `fix_tail` non lo promette più: dice che reinstallando si possono **perdere** le foto aggiunte nella pagina, per tutti gli orologi (D275) | `src/pkjs/config/page.js:1049` (`T('fix_tail')`, chiave `fix_tail` di `i18n/messages.json`); `docs/design/galleria.md` §5.1 (album in `localStorage`, diff stateless a ogni HELLO) |
| 25 | Cifre: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches, **SIL OFL 1.1** | `resources/fonts/README.md` (inventario con versione, dimensione e sha256; `OFL-*.txt` per ogni famiglia) |
| 26 | Foto demo **CC0** — ⚠️ «**(Wikimedia Commons)**» era nel testo della 0.1.0 ed è uscito con la riscrittura corta del **05/09/2026**: il testo online dice solo «**Demo photos: CC0.**» (ultima riga di `store/description.txt`, invariata nella 1.1.0 e nella 1.2.0); la provenienza resta in §4, non nel testo pubblicato | `resources/photos/README.md` (licenza verificata con l'API di Commons e con il wikitext della pagina `File:`, provenienza, SHA, CRC32); §4 di questo file; le due CC0 sono nei `.raw` del repo dal 05/09 (CRC32 ricontrollati con `zlib.crc32`) |
| 27 | Release notes: provata su un **Pebble Time 2 con PebbleOS 4.36.2** | `docs/design/galleria-s8-risultati.md` §«Ambiente del test» (PT2, PebbleOS v4.36.2, board obelix) |
| 28 | Release notes **della 0.1.0**: il build **Pebble 2 Duo** è controllato **solo in emulatore** e **iOS non è provato** | `PIANO.md` §7 (O11 non fatto: «da vedere sul Pebble 2 Duo vero»); `docs/design/galleria-s8-risultati.md` (ambiente del test: un solo orologio, PT2). ⚠️ **Storia, non stato di oggi**: le note 0.1.0 restano visibili nello store e dicono «iOS is untested», mentre la descrizione dice «tested on Android and iPhone» (riga 20, prova del 06/09). Sulla stessa pagina le due frasi si contraddicono (**dal 20/09/2026** lo store mostra la descrizione di §2, **827 caratteri**, e le note della **1.0.0**; §3.S14 e nota di testa): → dal 24/12/2026 mostra la descrizione di §2.1 e le note della **1.1.0**, §3.S18, e dalla notte dello stesso giorno quelle della **1.2.0**, §2.2 e §3.S20, dove la descrizione non parla più di telefoni: **le note dell'ultima release e la descrizione sono il testo che vale**, le 0.1.0 sono l'archivio della prima release. Il Pebble 2 Duo resta non provato su orologio vero |
| 29 | Release notes: durante il caricamento un **contatore delle foto** è visibile **sullo schermo** (0.2.0: **icona di sincronizzazione + «k/n»**, senza parole — D32, `src/c/ui_time.c` `prv_draw_sync_icon`, arco 40°–335° + punta su `GPath` statico) | `src/c/ui_time.h:56-62` (contratto di `ui_time_set_sync_progress`: icona di sincronizzazione + «index/count» al posto di passi/icona BT nel layout A, icona + «k/n» nella fascia MM in B); `src/c/ui_time.c:696` (`prv_draw_sync_icon`, arco + punta su `GPath` statico), `:1195-1197` (`snprintf(s_sync_buf, …, "%u/%u")`, `"%u"` senza totale: da S10/D32 **la parola «Foto» non c'è più**), `:869-873` (icona + «k/n» nella riga info del layout A), `:835-841` (**U8/R10**: lo stesso contatore nella fascia dinamica del **layout B**, `MODE_B_SPRITE`), `:465-467` (ridisegno al cambio layout / fine Quick View) e `:1206-1210` (`index` 0 → la fascia ridisegnata lo cancella); `src/c/sync_proto.h:35-36` (R01, 05/09: le foto saltate contano, il contatore arriva a `n/n`) |
| 30 | Nome dello store **«Galleria»** (era «Galleria for Pebble»), versione **1.4.0** dal 27/12/2026 (prima release **0.1.0**, poi **0.2.0**, **0.4.0**, **1.0.0**, **1.1.0** e **1.2.0**) | spec S9 §2; `package.json` (`displayName` «Galleria», `version` **1.2.0** dal 24/12/2026, S20/D194, al commit `7b88741`; nei sorgenti, dal 26/12/2026, **1.3.0** su `main` (D222) e **1.4.0** sul ramo `round2` (D223), non pubblicate: uscirà solo la 1.4.0, D247; **1.1.0** dal 22/11/2026, D171; **1.0.0** con il commit `dd628c0` del 20/09/2026), decisione **U7** del 05/09/2026 per la 0.1.0, **D38** (S10) per la 0.2.0, **D42** (S11) per il nome, **D126** (UX-4) per la 0.4.0 al posto della 0.3.0 mai uscita e **S14** per la **1.0.0** del 20/09/2026 (il numero l'ha scelto l'utente, §3.S14); il nome **non si cambia con `pebble publish`** (`PUBLISH.md` §9; → 24/12/2026, S20: dal pebble-tool 5.5.1 lo fa `pebble app-update --name`, eseguito la prima volta il 24/12/2026 con lo stesso nome) ma con il `PATCH` di `PUBLISH.md` §0/§0.1 (`--form-string "title=Galleria"`) — ⚠️ il nome **online è «Galleria»** senza `PATCH` (verificato sull'API pubblica il 19/09/2026: rinominato dall'utente dalla dashboard fra il 18/09 e il 19/09, §1), mentre il `PATCH` di **§0.1** è stato lanciato **due volte per la sola descrizione**: la sera del **19/09/2026** (794 caratteri) e il **20/09/2026** con la 1.0.0 (**827 caratteri = `store/description.txt`**, §3.S14); → una terza il **24/12/2026** con la 1.1.0 (**887 caratteri**, §2.1) |
| 31 | Descrizione e release notes: «**Version 1.4.0**» dal 27/12/2026 (§2.3; erano «Version 1.2.0», «Version 1.1.0» e «Version 1.0.0»), **non più una beta** | 1.4.0: `package.json` → `version`, ultima riga di §2.3 e prima delle note §3.S24. 1.2.0: `package.json` → `version`, ultima riga di §2.2 e prima delle note §3.S20. 1.1.0: `package.json` → `version`, ultima riga di §2.1 e prima delle note §3.S18. 1.0.0: `package.json` → `version` `1.0.0` (commit `dd628c0`, 20/09/2026) e ultima riga della descrizione di §2 («Version 1.0.0, open source (MIT): …»), online dal 20/09/2026 (§3.S14); anche le release notes dicono «Galleria 1.0.0», senza «beta» (`store/release_notes_1.0.0.txt`). Erano beta la 0.1.0 («Beta 0.1.0», decisione **U7**, tag `v0.1.0-beta`), la 0.2.0 («Beta 0.2.0», tag `v0.2.0`) e la 0.4.0 («Beta 0.4.0», tag `v0.4.0`); la 0.3.0 non è mai stata pubblicata (D126): ne resta solo il testo delle note in §3.1 |
| 32 | Descrizione: **open source, licenza MIT**, sorgente `github.com/Rediro-MC/galleria-da-polso` | `LICENSE` in radice del repo (MIT, «Copyright (c) 2026 Rediro»), decisione **U1**; repo reso **pubblico**, decisione **U4** (`git config --get remote.origin.url` → `https://github.com/Rediro-MC/galleria-da-polso.git`, `PUBLISH.md` §6) |
| 33 | **1.4.0** (pubblicata il 27/12/2026): gira anche sul **Pebble Round 2**, provato **solo in emulatore** (§2.3 e note §3.S24) | `package.json:17-21` (`targetPlatforms` con `gabbro`); `src/c/ui_photo_rnd.c`, `src/c/ui_time_rnd.h`; **D242**, D245 e **D260**; `docs/design/galleria-s23-round2-pagina.md` §11 (che cosa resta dichiarato) |
| 34 | **1.4.0**: ogni foto può avere **disposizione, font, stile delle cifre e colore dell'ora suoi**; il resto è come le altre (§2.3 e §3.S24) | **D205**, D210; `src/c/look.h:55` (`gal_look_resolve`: campo 0 = impostazione generale), usata in `src/c/ui_time.c:193`; `src/pkjs/config/page_core.js:99` (`LOOK`, le quattro voci). ⚠️ Mai visto dal vivo |
| 35 | **1.4.0**, note: l'aspetto si sceglie sotto «**Applies to**», voci «Layout», «Font», «Digit style», «Time color» | `src/pkjs/config/page.html:58` (`#s_for`) e `:60-65` (le quattro tendine); stringhe `en` di `i18n/messages.json`: `lbl_for`, `lbl_layout`, `lbl_font`, `lbl_digit_style`, `lbl_text_color`. La riga compare solo se c'è una foto adatta |
| 36 | **1.4.0**, note: sul Round 2 la foto riempie lo schermo e l'ora **resta nel cerchio** nelle tre disposizioni | `src/c/ui_photo_rnd.c:23` (260×260, quanto lo schermo) e `:50` (formato rotondo); **D238**, **D252** (almeno 6 px dal bordo); `test/test_ui_time.c`; corsa `s22r2` in `docs/design/galleria-s22-round2-ora.md` §10.1 |
| 37 | **1.4.0**, note: la pagina mostra il **cerchio** durante il ritaglio e un'**anteprima rotonda** | `src/pkjs/config/page.js:853` (`drawFrame`, ramo `fmt === 3`; **D265**) e `src/pkjs/config/preview.js:442` (`roundAlpha`; **D266**) |
| 38 | **1.4.0**, note: con più modelli di orologio ogni foto vale per il **modello** con cui è stata aggiunta; 12 posti e impostazioni generali **in comune** | **D243**, `docs/design/galleria-s23-round2-pagina.md` §6.1 e §6.5; `src/pkjs/album.js:106` (`MAX_SLOTS = 12`); passi `D0`–`D8` del gate, in emulatore |
| 39 | **1.4.0**, note: l'**avviso di avvio lento** non c'è più | **D244**, D269; nessun `slow` in `src/pkjs/config/` né in `i18n/messages.json` (cercato il 27/12/2026) |
| 40 | **1.4.0**, note: l'Aiuto avverte che rimuovere e reinstallare Galleria **può cancellare le foto aggiunte** | `i18n/messages.json`, chiavi `fix_lead` (`:42`) e `fix_tail` (`:50`); **D275** |
| 41 | **1.4.0**: serve ancora **PebbleOS 4.44.3 o più recente** | come la riga 19b (D168); chiave `help_why` (`i18n/messages.json:74`); `pbw_info.py --max-fw-min 4.44.3` sul file congelato |

**Cose che il testo NON dice, di proposito** (spec §2, ultimo punto): nessuna promessa sui consumi di **batteria**
(obiettivo **O7** «Batteria 48 h» non misurato, `docs/design/galleria-s8-hardware.md:17` e `:172`; `PIANO.md` §4 S8),
niente di più su **iPhone** del «tested» del 06/09 (i test 6–8 del runbook non sono stati fatti: riga 21), nessuna
promessa su un **Pebble 2 Duo reale** (O11), nessun numero di durata della sincronizzazione (i tempi per foto variano da ~2,3–7 s su file nuovo a ~55 s su
file pieno, `docs/design/galleria-s9-pubblicazione.md` §3 R05). L'indicatore di sync del **layout B** (U8/R10) è
invece **nella build della 0.1.0** (oggi `src/c/ui_time.c:835-841`, `MODE_B_SPRITE`), quindi la riga «photo
counter» delle release notes vale per **entrambi** i layout: per questo dice «on the screen» e non «in the
info row».

## 6. Comando di pubblicazione

Ricerca completa (sorgente di `pebble publish` 5.0.40, riga per riga) in **`PUBLISH.md`**. Qui la riga pronta.
**Dal 24/12/2026 (S18, D168)** la release si costruisce con l'**SDK attivo 4.44** (PebbleOS ≥ 4.44.3) e si pubblica con
`--pbw`: rischio, passi dopo il publish e ritorno indietro nella sezione «Dal 24/12/2026 (S18)» di `PUBLISH.md`. (Da S17 al
24/12 la procedura scritta, mai usata, era con il 4.33.1, poi build di riserva, D169, fino a S20: D185.)

→ **24/12/2026 (S20)**: per la **1.2.0** i comandi qui sotto **non** valgono: è uscito il file congelato, senza ricompilare, con la
procedura di `PUBLISH.md`, «Dal blocco 1 (S20): release 1.2.0». La build di riserva 4.33.1 non fa più parte del progetto (D185).

→ **27/12/2026 (S24)**: per la **1.4.0** la procedura **c'è**: `PUBLISH.md`, «Dal blocco 5 (S24): release 1.4.0». I comandi qui sotto restano come storia, anche dove dicono che il modello è «da riscrivere».
Cambia anche una regola: con quella release gli screenshot si mandano, tutti e 12, con `--replace-screenshots` (**D281**).
→ 27/12/2026 (S24): eseguita alle 20:17, uscita 0, «Uploaded screenshots: 12» (record in testa a `PUBLISH.md`).

### Prima (obbligatorio)

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh
cd ~/ProgettiClaude/Pebble/apps/galleria
python3 ../../tools/build_i18n.py --check            # dizionario: 148 chiavi x 6 lingue dal 27/12/2026, S23 (149 con AF, 134 da S14 alla 1.2.0) (PRIMA di quello della pagina)
python3 ../../tools/build_config_page.py --check     # config page inlinata aggiornata
make -C test                                         # test host + node + Python (~76 s; comprende pagecheck e i due --check qui sopra)
pebble clean && pebble build                         # gate: emery + flint verdi, senza GALLERIA_DEFINES; SDK attivo 4.44 (S18/D168): 29.952 / 29.840 B
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 1 --max-fw-min 4.44.3 --expect-version 1.1.0 build/galleria.pbw   # D170: uscita 0, altrimenti NON pubblicare
unzip -p build/galleria.pbw appinfo.json             # atteso: versionLabel = la versione da pubblicare (1.1.0), companyName Rediro (appinfo.json e' generato)
#   valori della 1.1.0 (online dalla notte del 24/12/2026 c'e' la 1.2.0): per la 1.4.0 (D247) questo blocco NON vale (--expect-manifest 1, build sul posto): il modello e' «Dal blocco 1 (S20): release 1.2.0» di PUBLISH.md, da riscrivere con i valori della 1.4.0
python3 store/make_assets.py --check                 # icone e screenshot: --check e basta, NON si rigenerano (D131);
#   dal 19/09/2026 il check copre 8 screenshot (5 emery + 3 flint: il sesto emery tolto) e 3 icone: verde il 19/09 e il 20/09/2026 (prima della 1.0.0)
wc -m store/description.txt store/release_notes_1.1.0.txt   # 888 e 658 (con il newline finale); per la 1.0.0 erano 828 e 506, per la 0.4.0 795 e 697
LC_ALL=C grep -nP '[^\x00-\x7F]|"' store/description.txt store/release_notes_1.1.0.txt   # atteso: vuoto
grep -n "0\.3\.0" README.md                          # deve trovare solo storia datata: la 0.3.0 non e' mai uscita
pebble login --status                                # account: collegato (verificato il 24/12/2026, pre-check della 1.1.0)
```

`pebble login` apre un callback su `http://localhost:60000/`; in VM senza browser: `pebble login --no-open-browser`
(stampa l'URL). L'account developer sullo store non va creato a mano: al primo `publish` il tool chiama
`/api/v1/developer/create` se serve. (`PUBLISH.md`, *prerequisites*.)

### Comando

**App già pubblicata**: dalla 0.2.0 in poi serve solo la variante «nuova release» — `--version` e
`--release-notes`, niente nome/descrizione/icone, che dalla CLI non si aggiornano più
(`PUBLISH.md` §4 e §9). La **1.0.0** (S14) è stata **lanciata il 20/09/2026 alle 00:14 locali**; la **0.4.0** (D126: si salta la 0.3.0, mai lanciata) era stata **lanciata il 18/09/2026**.
La **1.1.0** (S18), **lanciata il 24/12/2026 alle 14:17 locali** su richiesta esplicita dell'utente, è stata la release online
fino alle 23:36 dello stesso giorno, quando è uscita la **1.2.0** (S20, record in testa a `PUBLISH.md`). È stata pubblicata dal `.pbw` costruito con l'SDK attivo 4.44 e controllato in «Prima» (parte solo su PebbleOS ≥ 4.44.3, D168):

```bash
pebble publish --pbw build/galleria.pbw --non-interactive --no-gif-all-platforms \
  --version 1.1.0 \
  --release-notes "$(cat store/release_notes_1.1.0.txt)"   # lanciato il 24/12/2026 (1.1.0): prima esecuzione di --pbw, uscita 0
```

Subito **dopo**, nello stesso giro, il `PATCH` di `PUBLISH.md` §0.1 con la descrizione di §2.1 (887 caratteri; HTTP 200) e il
confronto esatto sull'API pubblica. Dopo un errore o un timeout del publish **non si rilancia** senza aver guardato prima l'API
(`PUBLISH.md`, «Dal 24/12/2026 (S18)»).

La 1.0.0 (tool 5.0.40, SDK 4.33.1 attivo) era uscita con la forma di prima, che ricompila da sola:

```bash
pebble publish --non-interactive --no-gif-all-platforms \
  --version 1.0.0 \
  --release-notes "$(cat store/release_notes_1.0.0.txt)"   # lanciato il 20/09/2026 (1.0.0); per la 0.4.0 era --version 0.4.0 con release_notes_0.4.0.txt
```

Allora, subito **prima o dopo**, il `PATCH` di `PUBLISH.md` §0/§0.1 per le due cose che la CLI non tocca: il
**nome** («Galleria», D42 — **fatto dall'utente dalla dashboard**, verificato sull'API il **19/09/2026**) e la
**descrizione** nuova (**827 caratteri** = `store/description.txt`, §2 — **mandata il 20/09/2026** con
la 1.0.0; la sera del **19/09/2026** era andata online quella da 794 caratteri della 0.4.0). Il comando
è lì, con il cookie di sessione; qui basta ricordare che **`title` è obbligatorio in ogni `PATCH`** e
che quindi lo stesso comando fa entrambe le cose: oggi `title=Galleria` non cambia più nulla, ma va
passato ugualmente. ⚠️ Le **release** le ha lanciate l'**orchestratore**, su richiesta dell'utente:
0.4.0 il **18/09/2026** e **1.0.0 il 20/09/2026 alle 00:14 locali**; così i due `PATCH` della
**descrizione**, sera del **19/09/2026** per la 0.4.0 e **20/09/2026** per la 1.0.0, entrambi **HTTP
200**: il giro della **1.0.0** è **completo**, come quello della 0.4.0. Il gate sul telefono
(`docs/design/galleria-s13-ux4-gate-telefono.md`), **non più legato** a questo passo (D126/D128 lo volevano
dopo il gate, §7), resta utile a release uscita.

```bash
# storico: la 0.3.0 e' stata SCRITTA ma MAI lanciata (06/09/2026 -> 14/09/2026, D126).
# Il file store/release_notes_0.3.0.txt e' uscito dal repo il 17/09/2026: il testo resta solo in §3.1,
# le sue novita' escono con la 0.4.0. Il comando che NON e' mai stato dato era:
#   pebble publish --non-interactive --no-gif-all-platforms \
#     --version 0.3.0 \
#     --release-notes "$(cat store/release_notes_0.3.0.txt)"
```

```bash
# storico: 0.2.0 (05/09/2026, stessa sera della 0.1.0)
pebble publish --non-interactive --no-gif-all-platforms \
  --version 0.2.0 \
  --release-notes "$(cat store/release_notes_0.2.0.txt)"
```

```bash
# storico: comando della PRIMA pubblicazione (0.1.0, 05/09/2026)
pebble publish --non-interactive --no-gif-all-platforms \
  --name "Galleria for Pebble" \
  --version 0.1.0 \
  --description "$(cat store/description.txt)" \
  --release-notes "$(cat store/release_notes_0.1.0.txt)" \
  --source "https://github.com/Rediro-MC/galleria-da-polso" \
  --icon-small store/icon_80.png \
  --icon-large store/icon_144.png \
  --screenshots store/emery_screenshot_1.png store/flint_screenshot_1.png
```

Decisioni **prese dall'utente il 05/09/2026 (sera)** e già scritte nel comando qui sopra:

| Voce | Decisione presa | Dov'è applicata |
|---|---|---|
| `--source` | **U4**: il repo GitHub viene **reso pubblico** → si passa l'URL esplicito `https://github.com/Rediro-MC/galleria-da-polso` | riga `--source` del comando. ⚠️ **Omettere il flag non lascia il campo vuoto**: il tool ci mette da solo il remote git (`publish.py:808`, `:817`; `PUBLISH.md` §6) — passarlo esplicito è comunque la scelta giusta |
| licenza citata nella descrizione | **U1: MIT** | `LICENSE` in radice del repo; ultima riga di `store/description.txt` («Beta 0.1.0. Open source (MIT): github.com/Rediro-MC/galleria-da-polso»), totale 1.493 caratteri (allora; oggi «Version 1.2.0, open source (MIT): github.com/Rediro-MC/galleria-da-polso», 941 caratteri, §2.2) |
| nome autore | **U2: Rediro** | `package.json` → `"author": "Rediro"` (non si passa dalla CLI). Serve `pebble clean && pebble build` prima di pubblicare, perché `appinfo.json` è generato e porta `companyName` nel `.pbw` |
| crediti demo | **U3: le due foto CC0 restano** | nessun cambiamento al testo: la descrizione dice «Demo photos: CC0 (Wikimedia Commons)» (allora; oggi «Demo photos: CC0.», §2.2), gli autori stanno in §4 (le righe lunghe sforerebbero il tetto, §2) |
| firmware minimo nel testo | **U5: SDK 4.33.1 confermato** (si usa l'ultimo SDK, D5 chiusa) | «PebbleOS 4.32 or newer» (il testo di allora; quello della 1.0.0, online fino al 24/12/2026, diceva «PebbleOS 4.32+») resta valido nella sostanza (→ 24/12/2026, S18/D168: dalla **1.1.0** il minimo è **4.44.3**, «Needs PebbleOS 4.44.3 or newer», §2.1 e, online, §2.2); `docs/design/galleria.md` §2 D5 |
| versione | **U7: 0.1.0 (beta)** | `--version 0.1.0`, `package.json` → `version`, release notes `store/release_notes_0.1.0.txt`; il tag git `v0.1.0-beta` lo fa **l'orchestratore** (nessun agente fa commit/tag) |
| visibilità | **U6: si gestisce sul portale** | nessun flag: **dalla CLI la release nasce pubblica** (`--is-published` è **ignorato** dalla 5.0.40: `isPublished: "true"` e, alla creazione, `visible: "true"`; non esistono `--unlisted/--private/--draft`). Unlisted o pubblica si decide sul portale developer (`https://dev-portal.rebble.io/`, «Publish Privately») prima o subito dopo il publish (`publish.py:548`, `:845-846`; `PUBLISH.md` §8) |
| indicatore di sync in layout B | **U8: applicato nella 0.1.0** (R10) | `src/c/ui_time.c:803-809` (`MODE_B_SPRITE`); le release notes dicono «a photo counter on the screen» perché ora vale per entrambi i layout (§3) |
| issue su PebbleOS | **U9: rimandata** → **fatta il 20/09/2026: #2106** | nessun effetto sul listing (`docs/design/galleria-s9-issue-pebbleos.md`, pubblicata come `coredevices/PebbleOS#2106`) |
| categoria | — | **non passare `--category`**: per una watchface la CLI non lo invia (`publish.py:777-779`, `848`) |

Da sapere prima di premere invio (tutto da `PUBLISH.md`):

- senza `--pbw` il comando **ricompila da solo** con l'**SDK attivo** (`pebble build` interno, debug off;
  oggi il 4.44, lo stesso della release): si passa `--pbw` per caricare proprio il file controllato; e **nasconde l'output**: i numeri di memoria
  non si vedono → fare il gate prima, con ambiente pulito e **senza** `GALLERIA_DEFINES`;
- carica `build/galleria.pbw` (il nome viene dalla cartella del progetto);
- `--name` vale **solo alla creazione dell'app**: dalla **seconda release in poi** (per Galleria: dalla 0.2.0) nome,
  descrizione, icone e sorgente non si aggiornano più dalla CLI (`PUBLISH.md` §9);
- `--is-published` **non fa niente**: non esiste un modo CLI per una prima release riservata (riga «visibilità» qui
  sopra);
- `ffmpeg` **non c'è** in questa VM: senza `--no-gif-all-platforms` il tool proverebbe a girare gli emulatori per
  la GIF e fallirebbe (`which ffmpeg` → nessun risultato; `screenshot.py:154-160`);
- i nomi degli screenshot **devono** cominciare con la piattaforma + `_` (gli otto file attuali vanno bene);
- **trappola**: se il server risponde 400 citando «screenshot», il tool ricarica **senza** immagini stampando solo
  un avviso giallo → controllare la riga finale `Uploaded screenshots: N`, con N = i file passati a
  `--screenshots` (2 nel comando del 05/09; la variante «nuova release» non ne passa);
- `--icon-small` vuole **80×80** secondo il prompt del tool 5.0.40 (`publish.py:759-760`; uguale nella 5.2.0, `:837-838`) → `store/icon_80.png`
  (`store/README.md` §«Taglia delle icone» lo conferma; `icon_48.png` è la taglia del **vecchio** portale Rebble e
  resta buona per il listing, le anteprime e la procedura Rebble);
- percorso alternativo, se si preferisce il portale Rebble: `https://dev-portal.rebble.io/` (lì la categoria
  esiste, e c'è «Publish Privately»); attenzione, la doc Rebble avverte che *«once made public, an app cannot
  then be made private»*.

## 7. Decisioni U1–U9 (prese il 05/09/2026, sera) e punti ancora aperti

> **Esito: pubblicata il 05/09/2026 alle 20:41 (0.1.0); release 0.2.0 multilingua la sera stessa; descrizione corta di allora (**789 caratteri**, storia in §2) e icone 80/144 caricate via API alle 23:27 (`PUBLISH.md` §0)** — app `cdf80cc3bf6745b1a310e4c8`, https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8 (dettagli in `PUBLISH.md`, in testa). Da qui in poi la CLI aggiorna solo versione, note e `.pbw` (§6, variante «nuova release»); nome, descrizione, icone e sorgente si cambiano in dashboard o con il `PATCH` di `PUBLISH.md` §0.
>
> **Stato al 14/09/2026 (UX-4)**: **la 0.3.0 non è mai uscita**. Era programmata il 06/09 (S11) insieme al `PATCH` del nome, ma il gate sul telefono non c'è stato e nel frattempo sono arrivate S12 (anteprima nella pagina) e UX-1/UX-2/UX-3 (pagina rifatta): lo store è ancora fermo alla **0.2.0 «Galleria for Pebble»** (API pubblica, verificata il 14/09; `package.json` è già a **0.4.0**). Per **D126** tutto esce in **una sola release 0.4.0**, e le due cose si fanno **nello stesso giro**:
>
> 1. `pebble publish --version 0.4.0 --release-notes "$(cat store/release_notes_0.4.0.txt)"` (§6, note di §3.0);
> 2. il `PATCH` di `PUBLISH.md` §0/§0.1, che **rinomina l'app in «Galleria»** (D42, mai fatto) e carica la descrizione di allora (794 caratteri, sei lingue, «tested on Android and iPhone», «Beta 0.4.0»).
>
> **Li lancia l'utente**, non questa sessione (D126), **dopo il gate sul telefono** — runbook `docs/design/galleria-s13-ux4-gate-telefono.md` (D128) — ed è lui a confermare il numero di versione. Le note della 0.3.0 (§3.1) restano nel repo come storia; gli screenshot e le icone **non si rigenerano** (D131).
>
> **Stato al 19/09/2026**: il punto 1 è **fatto** — la **0.4.0 è stata pubblicata il 18/09/2026** dall'orchestratore, su richiesta dell'utente e **senza** il gate sul telefono. Il punto 2 era **a metà** la mattina: il **nome** è online («Galleria», rinominato **dall'utente dalla dashboard**, verificato sull'API il 19/09), mentre la **descrizione** della 0.4.0 (794 caratteri) **non era ancora stata mandata** — online c'era ancora quella della 0.2.0, 777 caratteri — quindi il `PATCH` di `PUBLISH.md` §0.1 restava da lanciare → **sera del 19/09/2026**: punto 2 **completato** (`PATCH` eseguito, descrizione online = il testo «Beta 0.4.0», 794 caratteri). Il **gate P01–P20 non è stato fatto** e resta utile a release uscita. **D131** valeva per la **release** del 18/09: la stessa notte sono stati aggiunti **7 screenshot in `store/`**, 6 dei quali poi caricati online dall'utente dalla dashboard; il settimo è stato **tolto la sera del 19/09** (punto 4 qui sotto).
>
> **Stato al 20/09/2026**: per la **1.0.0** i due passi sono andati **insieme** — release **pubblicata alle 00:14 locali** dall'orchestratore, su richiesta dell'utente «carica su github e su pebble store» (§3.S14, §6; `PUBLISH.md`, in testa), e `PATCH` di `PUBLISH.md` §0.1 lanciato lo stesso giorno (**HTTP 200**): online **827 caratteri = `store/description.txt`** («Three layouts», «Version 1.0.0», niente «Beta»). Titolo «Galleria» e **8 screenshot** (5 emery + 3 flint) **invariati**, `make_assets.py --check` verde fra i pre-check senza rigenerare nulla (punto 4). Il **gate P01–P20 sul telefono** non c'è stato nemmeno stavolta: la 1.0.0 è uscita dopo la **prova sul PT2 reale via Android** del 19/09 sera (`PIANO.md` §8), e resta utile a release uscita.
>
> **Stato al 24/12/2026 (S18)**: la **1.1.0 è pubblicata** dalle **14:17 locali** (record in testa a `PUBLISH.md`), su richiesta dell'utente, con la descrizione di 887 caratteri mandata lo stesso giorno (`PATCH` HTTP 200); titolo, icone e 8 screenshot online invariati (i tre flint rifatti il 20/09 restano da caricare dalla dashboard). Decisioni nuove che toccano lo store: **D168** (dell'utente: SDK 4.44, PebbleOS ≥ 4.44.3, supera U5 dalla 1.1.0), **D171** (dell'utente: numero **1.1.0**; di conseguenza la descrizione dice «PebbleOS 4.44.3 or newer» e perde «Slow to start…»), **D170** (controllo del `.pbw`), **D169** (4.33.1 di riserva). Tag `v1.1.0` (su `1885716`), commit e push del record: fatti il 24/12/2026, su richiesta dell'utente. Il gate P01–P20 sul telefono non è stato fatto nemmeno per la 1.1.0, che non è mai stata provata su un orologio reale. → 25/12/2026 (S20): vista per pochi minuti su PT2 e Android, record della 1.2.0 in `PUBLISH.md`.

> **Stato al 24/12/2026 notte (S20, blocco 1)**: la **1.2.0 è pubblicata** dalle **23:36 locali** (record in testa a `PUBLISH.md`), su
> richiesta dell'utente, con la descrizione di 941 caratteri (variante B, §2.2) e le note di §3.S20. Decisioni che toccano lo store:
> **D186** (due release: prima i permessi, poi il Pebble Round 2; → 26/12/2026, S22: la seconda è la 1.4.0, con dentro anche l'aspetto per foto, D247), **D188** (prova solo su Android), **D189** (motivo del permesso), **D190**
> (batteria, §8), **D194** (numero 1.2.0), **D204** (dell'utente: publish senza la prova su Android, che si fa con l'app dello store).
> Commit `7b88741` pushato su richiesta dell'utente, CI verde.
>
> **Stato al 25/12/2026 (S20)**: **prova con l'app dello store** superata, su Android e Pebble Time 2, per ciò che è stato visto:
> installazione dallo store, avvio, passi, data, pagina delle impostazioni, una foto, impostazioni applicate. **Non visti**:
> l'aggiornamento sopra un'installazione esistente (l'utente ha disinstallato e reinstallato), il permesso negato e ridato, più di una
> foto, Quick View, «Ora grande», Pebble 2 Duo, iPhone. Record e documenti committati e pushati il 25/12/2026, su richiesta dell'utente
> (`16dfa97`, CI verde); tag `v1.2.0` messo su `7b88741` lo stesso giorno, su richiesta dell'utente.
> Restano: `battery_impact`, da rileggere l'11/01/2027; su richiesta dell'utente, la frase
> «Photo upload tested on Android.» nella descrizione (§2.2).
>
> **Stato al 27/12/2026 (S24, blocco 5)**: la **1.4.0** è pronta e **non ancora pubblicata**. Decisioni che toccano lo store: dell'utente, **D278** (commit, unione, release e screenshot
> flint), **D279** (senza la prova sul telefono, che si fa dopo con l'app dello store) e **D280** (il trattino alle 00:00 resta); dell'orchestratore, **D281** (una sola release con
> `--replace-screenshots` e i 12 file), **D282** (quattro screenshot per il Round 2) e **D283** (testi, §2.3 e §3.S24). La frase «Photo upload tested on Android.» non entra nel testo
> nuovo. L'esito starà nel record in testa a `PUBLISH.md`.
>
> **Stato al 27/12/2026 sera (S24)**: la **1.4.0 è pubblicata** dalle **20:17 locali** (record in testa a `PUBLISH.md`), con la descrizione di 1.072 caratteri (§2.3), le note di §3.S24 e i
> 12 screenshot, tutti verificati online. Decisioni nuove dell'orchestratore: **D284** (prima il collaudo della candidata in emulatore: superato), **D285** (tag `v1.4.0` su `2e48dc8`),
> **D286** (la descrizione vuota di `gabbro` nell'API si lascia com'è). Nessuna prova su orologi o telefoni veri prima del publish; nessun Round 2 vero mai provato. Restano: la prova dal
> vivo con l'app dello store, che spetta all'utente, e `battery_impact`, da rileggere lunedì 11/01/2027.

| # | Decisione | Risposta dell'utente | Applicata in |
|---|---|---|---|
| U1 | Licenza del codice | **MIT** | `LICENSE` in radice («Copyright (c) 2026 Rediro»); `README.md` §Licenze; ultima riga della descrizione (§2) |
| U2 | Nome dell'autore | **Rediro** (nickname GitHub) | `package.json` → `"author"`; §1 |
| U3 | Foto demo | **le due CC0 restano** | `resources/photos/` (§4); descrizione invariata su questo punto |
| U4 | `--source` | **repo GitHub reso pubblico** → `--source "https://github.com/Rediro-MC/galleria-da-polso"` | §1, §6; descrizione («Open source (MIT): …») |
| U5 | D5 / SDK | **SDK 4.33.1 confermato** (si usa l'ultimo SDK) | `docs/design/galleria.md` §2 D5; riga 19 di §5 (fw ≥ 4.32). → 24/12/2026 (S18): fino alla 1.0.0; dalla 1.1.0 vale **D168** (SDK 4.44, fw ≥ 4.44.3) |
| U6 | Visibilità della prima release | **si gestisce sul portale developer** (dalla CLI nasce pubblica) | §1, §6, `PUBLISH.md` §8 |
| U7 | Versione della prima release | **0.1.0 (beta)**, tag git `v0.1.0-beta` (lo fa l'orchestratore) | `package.json` → `version`; `store/release_notes_0.1.0.txt`; §1, §3, §6 |
| U8 | Indicatore di sync in layout B (R10) | **sì, nella 0.1.0** | `src/c/ui_time.c:803-809` (`MODE_B_SPRITE`); §3 e riga 29 di §5 |
| U9 | Issue su PebbleOS (avvio lento) | **rimandata** → **fatta il 20/09/2026: #2106** | nessun effetto sul listing; bozza pubblicata come `coredevices/PebbleOS#2106`, testo in `docs/design/galleria-s9-issue-pebbleos.md` |

Restano solo cose **non decidibili da qui** (il punto 3 si e' chiuso per un'altra strada):

1. **Limiti reali dei campi dello store Core**: ignoti (nessun controllo nel tool, doc 404). La descrizione in
   vigore (1.2.0, dal 24/12/2026) sta a **941 caratteri**, oltre gli 800 chiesti dall'utente per la **0.4.0** (il cui testo ne
   usava 794; la 1.0.0 827, la 1.1.0 887): lo store ha accettato i `PATCH` del 20/09 e del 24/12/2026 (HTTP 200, `PUBLISH.md`
   §0.1) e l'`app-update` della 1.2.0, e si
   resta comunque sotto il tetto prudenziale di 1.500 e i 1.600 dichiarati dalla documentazione Rebble; la stesura lunga del
   05/09 stava a 1.493.
   → 27/12/2026 (S24): il testo della 1.4.0, in vigore dalle 20:18, ne usa **1.072** (§2.3): accettato anche questo.
2. **Accenti**: la descrizione è tutta ASCII per prudenza (il campo va in multipart UTF-8, ma non è provato lato
   server). Se si vuole l'italiano con gli accenti, provarlo su una release successiva, non sulla prima.
3. **Icone per una watchface**: **risolto**, ma per un'altra strada. Le icone **80×80** e **144×144**
   sono online dal **05/09/2026 alle 23:27**, caricate con il `PATCH` multipart della dashboard
   (`PUBLISH.md` §0), non con `pebble publish`. I due flag `--icon-small`/`--icon-large` **sono stati
   passati** nel comando di creazione del 05/09 (§6, ultimo blocco «storico»): il server **non ha
   rifiutato** la chiamata — nessun 400, l'app è stata creata — ma per una watchface ha lasciato
   `icon_image`/`list_image` **vuoti** (`PUBLISH.md`, preambolo e §0), quindi le icone sono arrivate
   online solo con il `PATCH`. Il dubbio di `PUBLISH.md` §5 («se rispondesse 400, il comando fallisce
   senza creare l'app») **non si è verificato**: nessun piano B da tenere pronto.
4. **Asset dello store**: rigenerati il 05/09 alle 17:18 dagli screenshot del gate S9-prep
   (`store/make_assets.py`, `SRC_EMERY`/`SRC_FLINT` — cercarli con `grep -n`: i numeri di riga si spostano a ogni
   aggiunta al modulo, erano 33-34 fino al 18/09/2026 — puntano a `docs/design/galleria/s9_emery_a_anton_scura.png`
   e `s9_flint_a_anton_chiara.png`); `--check` **verde anche il 14/09/2026** (5 file: `icon_144`, `icon_80`,
   `icon_48`, `emery_screenshot_1`, `flint_screenshot_1`).
   Per la 0.4.0 **restano questi** — **D131**: nessuno screenshot della pagina delle impostazioni nello store,
   niente `--replace-screenshots`, `make_assets.py` non si rilancia. Se un gate futuro rifà gli screenshot
   dell'orologio, allora sì: `python3 store/make_assets.py` e di nuovo `--check`.
   **Nota del 19/09/2026**: D131 valeva per la **release** 0.4.0 del 18/09, pubblicata con gli asset di allora;
   **dopo** la release, la stessa notte, `make_assets.py` è stato esteso a **9 screenshot** e poi, la **sera del
   19/09**, riportato a **8 screenshot** (5 emery + 3 flint) più le 3 icone. **Sei dei 7** screenshot in più
   (emery 2–5, flint 2–3) erano stati caricati **dall'utente dalla dashboard** (la CLI carica screenshot solo
   dentro una release, `PUBLISH.md` §5); il settimo, **`emery_screenshot_6.png`** — foto di prova
   **CC-BY-SA-4.0** da uno screenshot S8-stile del 04/09/2026 (`store/README.md`), **mai online** —, è stato
   **tolto su decisione dell'utente**. Gli **8 file di `store/`** sono esattamente quelli online — **5 emery**
   (`emery_screenshot_1` … `emery_screenshot_5`) e **3 flint** —, tutti con foto **CC0**; `--check` è **verde**
   con 8 screenshot + 3 icone.
   **Nota del 20/09/2026**: la **1.0.0** è uscita con gli **stessi 8 screenshot e le stesse 3 icone**, `make_assets.py
   --check` verde fra i pre-check (§6) e **nessuna rigenerazione** («Stato al 20/09/2026» in testa a questa sezione).
   **Nota del 24/12/2026**: anche la **1.1.0** è uscita senza toccare le immagini: `--check` verde e immagini online
   invariate. I tre `flint_screenshot` di `store/`, rifatti il 20/09/2026, non sono ancora quelli online: restano da
   caricare dalla dashboard (utente). Anche la **1.2.0**, la notte dello stesso giorno, è uscita senza toccare le immagini.
   **Nota del 27/12/2026 (S24)**: i tre flint **non** si caricano più a mano dalla dashboard: partono con la **1.4.0**, insieme ai cinque emery e a quattro screenshot per il Round 2 con le
   due foto demo CC0 (**D246**, **D281**, **D282**). La dashboard resta il piano B (`PUBLISH.md`, «Dal blocco 5 (S24)»). D131 («niente `--replace-screenshots`») valeva per la 0.4.0.
   → pubblicata lo stesso giorno alle 20:17: online ci sono i **12 file di `store/`**, verificati con `store/verifica_screenshot.py` (12 «ok» su 12); i tre flint vecchi non ci sono più.
5. **`package.json` cambiato** (`author`, `version`): serve `pebble clean && pebble build` prima di pubblicare,
   perché `appinfo.json` (e quindi `companyName`/`versionLabel` nel `.pbw`) è generato.

## 8. Impatto sulla batteria (24/12/2026, S20)

**Non è un campo che si compila: lo misura lo store.** Il valore (`battery_impact` nell'API) viene dagli orologi veri, a confronto con la
watchface di serie TicToc; non c'è modo di dichiararlo dal `pebble-tool`, dal manifest o dalla descrizione. Stati come nel piano S19:
**[V]** visto nella fonte, **[P]** dedotto.

| Che cosa | Come funziona | Stato |
|---|---|---|
| Livelli | *negligible* (< 5 % di autonomia in meno), *small* (5–15 %), *medium* (15–30 %), *large* (30 % e oltre) | [V] |
| Soglia | almeno **15 Pebble Time 2** che mostrano la watchface **6 o più ore al giorno**; sotto, niente valore. Il 2 Duo e il Round 2 oggi non hanno misure | testo della dashboard citato da uno sviluppatore (26/10/2026); il «15» confermato dal Team Pebble sul forum (01/12/2026) |
| Quando | calcolo **settimanale**, il lunedì; una versione nuova si misura **due settimane dopo l'uscita**. Se gli orologi scendono sotto la soglia resta il valore vecchio | [V] date dell'API e schermata ufficiale della dashboard; l'ultimo punto dal forum |
| Galleria oggi | **`null`**: il sito scrive «Not enough data yet», l'app nasconde la riga | [V] API e sito, 24/12/2026, anche dopo l'uscita della 1.2.0 |
| Perché | con ogni probabilità meno di 15 orologi attivi | [P] |

**Che cosa si controlla (D190)**: il campo `battery_impact` sull'API pubblica il **primo lunedì a partire dal 14° giorno** da ogni release
(data da calcolare il giorno della release: `PUBLISH.md`, «Verifiche dopo», punto 4), poi **una volta al mese**. Per la **1.2.0**, uscita il 24/12/2026, la prima rilettura è
**lunedì 11/01/2027**. Una volta, con l'utente, la sezione «Battery Impact» della dashboard (sola lettura; sotto la soglia può non
comparire, e anche questo si annota).

```bash
curl -sS https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8 \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['data'][0]['battery_impact'])"   # None = dati insufficienti
```

Release ravvicinate rimandano la misura della versione nuova: la 1.2.0 è uscita lo stesso giorno della 1.1.0, quindi la prima misura non
arriverebbe prima di lunedì 11/01/2027 [P]. → 27/12/2026 (S24): la **1.4.0** è uscita il 27/12/2026 e anche per lei il primo lunedì dal 14° giorno è **lunedì
11/01/2027**: la rilettura è una sola e vale per la 1.4.0. Subito dopo il publish `battery_impact` è ancora `None` e la pagina web scrive «Not enough data yet». Nessuna promessa sui consumi nei testi dello store. Fonti: `docs/design/galleria-s19-piano-blocchi.md`
§2.3 e, fuori dal repo, `~/galleria-gate/s19-2026-12-24/verifica/batteria/REPORT.md`.
