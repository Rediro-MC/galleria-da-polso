# Galleria — pubblicazione con `pebble publish` (S9, P3)

**Online: la 1.4.0**, pubblicata il 27/12/2026 alle 20:17 → record qui sotto; procedura eseguita e verifiche nella sezione «Dal blocco 5 (S24):
release 1.4.0», subito dopo i record; ritorno indietro: «La 1.4.0 dà problemi», in testa a «Ritorno indietro (dalla 1.2.0)». La prova con l'app
dello store spetta all'utente: il suo esito non è ancora noto.

Prima: la **1.2.0**, pubblicata il 24/12/2026 alle 23:36 → il suo record è il secondo; procedura nella sezione «Dal blocco 1 (S20): release
1.2.0». Prova con l'app installata dallo store: fatta su Android e Pebble Time 2 la notte fra il 24 e il 25/12/2026, superata per ciò che è
stato visto (nel record).

*Storia: com'era scritto qui prima del publish della 1.4.0.*

→ 27/12/2026 (S24): la **candidata 1.4.0** è pronta, su richiesta dell'utente (**D278**), e **non è ancora pubblicata**. Il suo record si
scrive qui, in testa al file, a publish avvenuto: finché non c'è, vale quello della 1.2.0.

**Prossima release: la 1.4.0**, una sola, con dentro l'aspetto dell'ora foto per foto e il Pebble Round 2 (dell'utente, 26/12/2026:
«uscirà tutto in un blocco solo la 1.4.0», **D247**). È in lavorazione sul ramo `round2`, da cui non si pubblica. La **1.3.0**, che è nei
sorgenti di `main` (D222), **non esce da sola**. La procedura di «Dal blocco 1 (S20): release 1.2.0» resta il modello, ma va prima
riscritta con i valori della 1.4.0, nel blocco 5 del piano: file congelato e riga `SHA=` nuovi, `--expect-version` e `--version`,
piattaforme attese, note `store/release_notes_1.4.0.txt` (da scrivere, solo in inglese, anche per l'aspetto per foto), numero e testo
di `store/description.txt`; i confronti con il tag `v1.1.0` lì attesi vuoti non valgono più, perché cambiano C, pagina e PKJS. La prova
con «Galleria Test» sul Time 2 (D193, D197) si chiede all'utente nel blocco 5. Che cosa succede a chi torna indietro: «Nota per la 1.3.0» e
«Nota per la 1.4.0», in fondo a «Ritorno indietro (dalla 1.2.0)».
→ 27/12/2026 (S23): anche il blocco 4, la pagina sul telefono per il Pebble Round 2, è fatto; niente è committato. L'utente ha confermato che non si
usano tester (**D260**) e che `round2` si unisce a `main` a blocchi finiti (**D261**). Prossimo, su sua richiesta, il blocco 5: è lì che questa
procedura si riscrive per la 1.4.0.
→ 27/12/2026 (S24, blocco 5): i blocchi 3 e 4 sono committati (`5d816b3`) e `round2` è unito a `main` (D261, D278). La procedura riscritta è «Dal blocco 5
(S24): release 1.4.0», subito dopo i record: per la 1.4.0 vale quella, non il modello della 1.2.0. Decisioni dell'utente: si esce **senza la prova sul
telefono** con «Galleria Test» (**D279**, la deroga prevista da D197: la prova si fa dopo, con l'app dello store); il **trattino al posto dei passi alle 00:00
non si corregge** in questa release (**D280**). Dell'orchestratore: 12 screenshot caricati insieme alla release, con `--replace-screenshots` (**D281**), quattro
dei quali per il Pebble Round 2 (**D282**); testi della scheda e delle note pronti (**D283**, `LISTING.md` §2.3 e §3.S24). Chi torna indietro:
«La 1.4.0 dà problemi», in testa a «Ritorno indietro (dalla 1.2.0)».
→ 27/12/2026 (S24): **pubblicata** alle 20:17, con i 12 screenshot e la descrizione nuova. Esito e limiti nel record qui sotto.

> **RELEASE 1.4.0 PUBBLICATA il 27/12/2026 alle 20:17 locali** (API `published_date` 2026-12-27T19:17:54 UTC), su richiesta
> dell'utente («Una volta caricato tutto su github procedi a rilasciare sul pebble store l'ultima versione. Carica anche le ultime foto
> sullo store che avevamo cambiato ma mai caricato sullo store», **D278**), che ha scelto di uscire **senza** la prova sul Pebble Time 2 con
> «Galleria Test» («Pubblica senza prova», **D279**, la deroga prevista da D197, come D204 per la 1.2.0). È una release unica (D247): l'aspetto
> dell'ora foto per foto, il **Pebble Round 2** (provato solo in emulatore) e la pagina nuova sul telefono. Il firmware minimo resta **PebbleOS 4.44.3**.
>
> - **Comando**: il blocco autosufficiente di «Pubblicazione (azioni pubbliche)», estratto così com'era dal file committato (albero pulito a
>   `2e48dc8` = `origin/main`, pebble-tool 5.5.1, SDK attivo 4.44). Gli 8 controlli sono passati, poi è partito `pebble publish --pbw <file
>   congelato> --non-interactive --no-gif-all-platforms --version 1.4.0 --release-notes "$(cat store/release_notes_1.4.0.txt)"
>   --replace-screenshots --screenshots <i 12 file>`: dalle 20:17:51 alle 20:18:03, uscita 0. **Un solo lancio**.
> - **Log** locale `publish_140.log` (copia in `~/galleria-gate/s24-2026-12-27/release/`): «Using PBW: …/galleria_1.4.0_candidato.pbw», «PBW
>   Version: 1.4.0», «Publish Version: 1.4.0», «Platforms: emery, flint, gabbro», «Resolved existing appstore app ID:
>   cdf80cc3bf6745b1a310e4c8», «Release created successfully», «**Uploaded screenshots: 12**». Nessuna riga «Screenshot upload warnings» né
>   «retrying upload without screenshots». Nessuna build, nessun emulatore.
> - **`.pbw`**: il **file congelato** `~/galleria-gate/s24-2026-12-27/release/galleria_1.4.0_candidato.pbw`, **1.441.114 B**, sha256
>   `9e81acb361b9ba09a4f1975b8a1c6f8be2ec37024aab84dec52d8bd6d70823f3`, costruito il 27/12/2026 alle 19:50 dal commit `5d816b3`, senza
>   `GALLERIA_DEFINES` (statico 30.880 / 30.768 / 30.688 B, risorse 176.668 / 50.596 / 189.628 B: emery, flint, gabbro). `pbw_info.py` uscita 0
>   con tutte le attese: timbro 5.110, `manifestVersion` 2, solo `Health`, emery, flint e gabbro, firmware minimo 4.44.3, versione 1.4.0, UUID
>   vero. È il codice collaudato in S23: rispetto a quella build cambiano solo i timbri orari, il CRC che ne deriva e l'ordine delle due
>   `capabilities`; risorse e JavaScript sono identici al byte. Il file che lo store serve, scaricato subito dopo il publish, è **identico al byte**.
> - **Altri controlli di «Prima»**, con l'esito atteso: `git status` vuoto; sorgenti uguali a quelli di `5d816b3` (a parte
>   `src/pkjs/CLAUDE.md`, che è un documento); **CI verde** su `2e48dc8` (run 52156234759, 4 job su 4); `make -C test` e `make_assets.py --check`
>   verdi; testi ASCII; `pebble login --status` collegato; stato di prima salvato in `prima.json` e `scheda_prima.json` (1.2.0, descrizione di 941
>   caratteri, 5 screenshot emery e 3 flint). Alle 20:04 una **prova a secco** del blocco, con un `echo` al posto di `pebble publish`: controlli
>   passati, uscita 0. Prima del commit dei sorgenti, un controllo sulle **informazioni private** (ricerche automatiche, lettura delle righe nuove,
>   immagini guardate una per una): niente di privato fra i file caricati, quattro ritocchi (`.gitignore`, `README.md`,
>   `apps/galleria/PIANO.md`, `tools/gate/README.md`).
> - **Screenshot** (**D281**, **D282**): 12, cioè 5 emery, 3 flint e 4 gabbro. È la **prima esecuzione di `--screenshots` in una release nuova e di
>   `--replace-screenshots`** su questa app. Verificati alle 20:18:15 con `store/verifica_screenshot.py`: **12 «ok» su 12, `ESITO: 0
>   problemi`**. I cinque emery sono quelli di prima (differenza media 0,04–0,14 su 255); i tre flint sono quelli **nuovi**, rifatti il 20/09/2026 (0,00), e
>   i tre vecchi non ci sono più; i quattro gabbro (0,09–0,11) hanno **conservato la trasparenza** (14.504 pixel ognuno). Sull'API pubblica, alle
>   20:18:54, `?hardware=emery`, `flint` e `gabbro` danno 5, 3 e 4 immagini, ognuno le sue.
> - **Descrizione** (**D283**): `store/description.txt`, **1.072 caratteri** (1.073 con il newline finale), caricata alle 20:18:23 con `pebble app-update
>   --name Galleria --description "$DESC"`, uscita 0. Rimandata identica alle 20:19:20 per provare a riempire la voce `gabbro` (qui sotto):
>   nessun effetto.
> - **Verifica finale** con il confronto esatto di «Verifiche dopo» (20:18:37): **22 voci su 23 OK**. Titolo «Galleria»; descrizione =
>   `store/description.txt`; note = `store/release_notes_1.4.0.txt`; changelog 1.4.0, 1.2.0, 1.1.0, 1.0.0, 0.4.0, 0.2.0, 0.1.0; file servito = file
>   congelato; manifest 2; solo `Health`, con il suo motivo; timbro 5.110 su emery, flint e gabbro; tutte e tre compatibili; `settings_page_state`
>   `no_page`; gli altri campi invariati. `battery_impact`: `None`.
>   - **La voce `NO` è «descrizione per piattaforma»**: in `hardware_platforms` la descrizione di `gabbro` è **vuota**; emery e flint hanno il testo
>     nuovo. Non ha effetti visibili: la pagina web mostra la descrizione generale (visto) e così fa l'app Pebble (letto nel suo sorgente, non visto
>     su un telefono). Succede anche ad altre app: su 23 watchface con gabbro e almeno un'altra piattaforma, 6 hanno quella voce vuota, e sono quelle che hanno
>     aggiunto gabbro con una release successiva alla creazione (dedotto dalle note di rilascio). `pebble app-update` manda una descrizione sola, senza
>     piattaforma: dalla riga di comando non si riempie. **Si lascia com'è** (**D286**).
> - **Pagina web**, letta alle 20:20: descrizione nuova, con «(Round 2 tested only in the emulator)»; «Platforms 2 Duo, Time 2, Round 2»; «Permissions
>   Health»; «Updated 2026-12-27»; «Version 1.4.0»; «Battery Impact: Not enough data yet».
> - **Collaudo della candidata in emulatore** (**D284**, prima del publish, dalle 19:52 alle 20:15): tutti i passi OK, nessun difetto dell'app.
>   - File congelato su PebbleOS **4.44.3** e **4.48.4**, sulle tre piattaforme (su 4.48.4 l'emery è quello dell'aggiornamento qui sotto): avvio pulito; sync di
>     2 foto su 2 su flint e gabbro con la 4.48.4. `gate_round.sh`, passo `R6` sulla 4.48.4 (build di prova dagli stessi sorgenti): `ESITO: 0 problemi`.
>   - **Aggiornamento 1.2.0 → 1.4.0** su emery con PebbleOS 4.48.4, con i due file congelati: foto e impostazioni rimaste, nessuna foto rimandata, scatti
>     prima e dopo identici al pixel; poi una foto nuova e un aspetto proprio, arrivati.
> - **Che cosa si è imparato**:
>   - `--replace-screenshots` con l'**insieme completo** dei file funziona: toglie i vecchi e mette i nuovi. Con una parte sola delle piattaforme non è
>     mai stato provato, e la regola di non farlo resta;
>   - l'**uscita 0 non basta**: conta la riga «Uploaded screenshots: N», con N uguale al numero dei file, e poi la verifica;
>   - `pebble app-update` **non riempie la descrizione di una piattaforma aggiunta dopo** la creazione dell'app: alla prossima release quella voce del
>     confronto darà ancora `NO`, se lo store non cambia (dedotto);
>   - un documento sotto `src/` (`src/pkjs/CLAUDE.md`) va **escluso** dal confronto dei sorgenti, altrimenti il controllo 5 si ferma per niente: corretto
>     prima del push.
> - **Tag**: `v1.4.0`, annotato, sul commit `2e48dc8`, che era `HEAD` al momento del publish e ha gli stessi sorgenti del file congelato; inviato a
>   GitHub alle 20:20 (**D285**).
> - **NON fatto**:
>   - **nessuna prova della 1.4.0 su orologi o telefoni veri prima del publish** (D279). Mai visti dal vivo: l'aggiornamento sopra un'installazione
>     esistente, con nessuna versione; l'aspetto per foto; la pagina nuova, che ad album vuoto ha un indirizzo di 212.275 caratteri, più lungo di qualunque
>     pagina mai aperta su un telefono vero (209.247);
>   - **nessun Round 2 vero è mai stato provato** (D184, D242, D260): schermo, tempi, consumo e pagina con un Round 2 collegato. La scheda lo dichiara;
>   - il **trattino al posto dei passi alle 00:00** resta, per un minuto al giorno, su tutti e tre gli orologi: si corregge in una versione successiva
>     (**D280**, dell'utente);
>   - la regressione completa in emulatore non è stata rifatta in S24: vale quella finale di S23, sugli stessi sorgenti;
>   - con il **file congelato** non sono stati provati la pagina delle impostazioni, la Quick View, la scossa, le 12 ore, l'album da 12 foto e
>     l'aggiornamento dalla 1.2.0 su flint;
>   - iPhone mai provato con questa versione, gate P01–P20 sul telefono mai fatto, 12 foto sul polso mai misurate.
> - **Da tenere d'occhio**:
>   - la **prova dal vivo, che spetta all'utente** («Verifiche dopo», punto 3): aprire la Galleria dello store sul telefono e lasciarla aggiornare alla 1.4.0
>     **senza disinstallarla**, poi guardare che foto e impostazioni siano rimaste e che la pagina delle impostazioni si apra. L'esito non è ancora noto;
>   - `battery_impact`: si rilegge **lunedì 11/01/2027**, la stessa data già fissata per la 1.2.0, poi una volta al mese (D190);
>   - chi è su PebbleOS 4.44.2 o precedente: non cambia nulla rispetto alla 1.1.0 e alla 1.2.0 («Il rischio di D168», più sotto);
>   - se va male: «La 1.4.0 dà problemi», in testa a «Ritorno indietro (dalla 1.2.0)», azione pubblica che decide l'utente.
>
> **Questo è il record unico della release 1.4.0**: gli altri documenti rimandano qui. Contesto:
> `docs/design/galleria-s24-release-140.md`.
>
> **RELEASE 1.2.0 PUBBLICATA il 24/12/2026 alle 23:36 locali** (API `published_date` 2026-12-24T22:36:37 UTC), su richiesta
> dell'utente («publish direttamente su pebble store, facciamo la prova direttamente con app installata da store»): ha scelto di
> uscire **senza** la prova su Android con «Galleria Test» e di fare la prova dopo, con l'app dello store (**D204**, la deroga prevista da
> D197). Permessi nuovi di Pebble: manifest 2 con il solo `Health`. Il firmware minimo resta **PebbleOS 4.44.3**.
>
> - **Comando**: il blocco autosufficiente di «Pubblicazione (azioni pubbliche)», così com'era scritto (albero pulito a `7b88741` =
>   `origin/main`, pebble-tool 5.5.1, SDK attivo 4.44). I 7 controlli sono passati, poi è partito `pebble publish --pbw <file congelato>
>   --non-interactive --no-gif-all-platforms --version 1.2.0 --release-notes "$(cat store/release_notes_1.2.0.txt)"`: uscita 0. Log
>   locale `publish_120.log` (copia in `~/galleria-gate/s20-2026-12-24/release/`): «Using PBW: …/galleria_1.2.0_candidato.pbw», «PBW
>   Version: 1.2.0», «Publish Version: 1.2.0», «Platforms: emery, flint», «Resolved existing appstore app ID:
>   cdf80cc3bf6745b1a310e4c8», «Release created successfully». Nessuna build, nessun emulatore, nessuno screenshot caricato. È la
>   **prima esecuzione di `pebble publish` con il 5.5.1**.
> - **`.pbw`**: il **file congelato** `~/galleria-gate/s20-2026-12-24/release/galleria_1.2.0_candidato.pbw`, **1.123.907 B**, sha256
>   `9789f7aecc5d807cd53ae23f1cbd87c980ec77da8659acd819bf606288700991`; `pbw_info.py` uscita 0 con tutte le attese: timbro 5.110,
>   `manifestVersion` 2, solo `Health`, emery e flint, firmware minimo 4.44.3, versione 1.2.0, UUID vero. Il file che lo store serve,
>   scaricato alle 23:40, è **identico al byte**.
> - **Altri controlli di «Prima»**, tutti con l'esito atteso: `git status` vuoto; sorgenti uguali al tag `v1.1.0` (a parte
>   `src/pkjs/CLAUDE.md`, che è un documento) e in `package.json` solo `version`, `manifestVersion` e `usesPermissions`; **CI verde** su
>   `7b88741` (run 51678281136, 4 job su 4); `make -C test` e `make_assets.py --check` verdi; testi ASCII; `pebble login --status`
>   collegato; stato di prima salvato in `prima.json` (1.1.0, manifest 1, nessun permesso, descrizione di 887 caratteri).
> - **Descrizione**: portata alla **variante B**, senza «Photo upload tested on Android.» (**941 caratteri**, 942 con il newline finale),
>   dopo il publish: nel commit `7b88741` il file ha ancora la variante A. Caricata alle 23:40 con `pebble app-update --name Galleria
>   --description "$DESC"`, uscita 0, alla **prima esecuzione** di `pebble app-update`; il `PATCH` di §0.1 non è servito.
> - **Verifica finale** con il confronto esatto di «Verifiche dopo»: **24 voci su 24 OK**, uscita 0. Titolo «Galleria»; descrizione =
>   `store/description.txt`, anche nelle due piattaforme; note = `store/release_notes_1.2.0.txt`; changelog 1.2.0, 1.1.0, 1.0.0, 0.4.0,
>   0.2.0, 0.1.0; file servito = file congelato; manifest 2; solo `Health`, con il motivo «To show today's steps on the watchface»;
>   timbro 5.110 su emery e flint; `settings_page_state` `no_page`; capabilities, immagini, icone e gli altri campi invariati.
>   `battery_impact`: `None`. Pagina web, letta alle 23:41: «Permissions Health», «Updated 2026-12-24», «Version 1.2.0», «Battery Impact:
>   Not enough data yet».
> - **Che cosa si è imparato**: l'API pubblica sta dietro una **cache** (`s-maxage=300`, `stale-while-revalidate=300`). Per alcuni minuti
>   dopo il publish l'indirizzo senza parametri ha dato ancora la 1.1.0 (6 letture in 2 minuti, poi ancora a 4 minuti); con un parametro
>   qualunque in coda (`?nc=1`) dava subito la 1.2.0, e anche `pebble app-update` senza opzioni la mostrava subito. Quindi dopo un
>   publish non si rilancia: si guarda in uno di questi due modi.
> - **Prova con l'app dello store** (notte fra il 24 e il 25/12/2026, dalle 23:59 alle 00:12; «facciamo test su mio pebble»): Pebble Time 2
>   dell'utente con PebbleOS **4.48.3** in italiano, telefono Android. Dal computer non è stato installato niente: solo log e scatti, che
>   restano nell'archivio locale. **Superata per ciò che è stato visto**, nessun difetto trovato.
>   - **1.1.0** (per la prima volta su un orologio vero; album vuoto): la pagina si apre e si salva, una foto arriva in 9 messaggi e
>     1.552 ms, CRC giusto.
>   - Poi l'utente ha **disinstallato e reinstallato** l'app dallo store, due volte. A ogni avvio da zero: album vuoto, impostazioni di
>     serie, nessun errore. Dopo la seconda volta la scheda diceva **1.2.0** ed è comparsa l'autorizzazione a leggere i dati sulla salute.
>   - **1.2.0**: avvio senza errori, 41.300 B di heap libero dopo il primo render (come in emulatore), 0 B ancora allocati alla chiusura;
>     la riga delle informazioni mostra un numero di passi, non «-», quindi il permesso `Health` funziona; data «Ven 25 Dic», con il mese
>     preso dalla tabella della watchface (D173, per la prima volta con un language pack italiano vero); la pagina delle impostazioni si
>     apre anche con il **manifest 2**; una foto arriva in 9 messaggi e 1.719 ms, CRC giusto; «Ora in basso» applicata subito, senza
>     riavvio. L'utente riferisce che la scheda non parla più di autorizzazioni «legacy» e mostra quella ai dati sulla salute, concessa.
>   - **NON visto**: l'**aggiornamento sopra l'installazione esistente** (1.1.0 → 1.2.0) con foto e impostazioni che restano; il permesso
>     negato e poi ridato; più di una foto e l'album da 12; Quick View; «Ora grande»; Pebble 2 Duo; iPhone. Non annotata la versione
>     dell'app Pebble.
> - **Tag e record su GitHub**: record e documenti committati e pushati il 25/12/2026, su richiesta dell'utente («committa e pusha su
>   github»): commit `16dfa97`, CI **verde** (run 51685578438, 4 job su 4). Lo stesso giorno, su richiesta dell'utente («metti tag»), il
>   tag annotato `v1.2.0` è stato messo sul commit `7b88741`, quello dei sorgenti da cui viene il file pubblicato, e inviato a GitHub.
> - **NON fatto**: nessuna prova della 1.2.0 su telefoni o orologi veri **prima** del publish; dopo, restano le cose «NON visto» qui sopra.
>   iPhone non provato (D188). La descrizione online resta la **variante B**: la frase «Photo upload tested on Android.» della A ora
>   sarebbe vera, ma rimetterla è una modifica pubblica e si fa solo su richiesta dell'utente.
> - **Da tenere d'occhio**:
>   - l'aggiornamento sul telefono. Chi ha la Galleria dello store riceve la 1.2.0 come aggiornamento: in emulatore il passaggio
>     1.1.0 → 1.2.0 tiene foto e impostazioni, su un telefono vero non è mai stato visto, nemmeno nella prova del 25/12/2026
>     (installazione da zero). Si guarda alla prossima release. Se va male: «Ritorno indietro (dalla 1.2.0)», azione pubblica che decide l'utente (→ 27/12/2026, S24:
>     la release dopo è la 1.4.0, record qui sopra; il passaggio 1.2.0 → 1.4.0 è visto solo in emulatore);
>   - se la Galleria sul telefono risulta **«installata manualmente»** (le prove di settembre fatte dal computer), lo store non la aggiorna
>     da solo e per passare alla versione dello store l'app Pebble chiede «Sostituisci», che cancella foto e impostazioni (letto nel
>     sorgente dell'app, mai provato): prima servono le foto originali a portata di mano;
>   - `battery_impact`: si rilegge **lunedì 11/01/2027**, poi una volta al mese (D190);
>   - chi è su PebbleOS 4.44.2 o precedente: non cambia nulla rispetto alla 1.1.0 («Il rischio di D168», più sotto).
>
> **Questo è il record unico della release 1.2.0**: gli altri documenti rimandano qui. Contesto:
> `docs/design/galleria-s20-base-nuova-120.md`.
>
> **RELEASE 1.1.0 PUBBLICATA il 24/12/2026 alle 14:17 locali** (API `published_date` 2026-12-24T13:17:01 UTC), su richiesta
> dell'utente («carica su pebble store»), che conosceva le riserve — rischio di D168, testi, heap di «Ora grande», nessuna prova
> su hardware — e ha scelto di uscire senza la prova sull'orologio reale. Dalla 1.1.0 il firmware minimo è **PebbleOS 4.44.3**.
>
> - **Comando**, da `apps/galleria` (albero pulito a `1885716`, pebble-tool 5.2.0, SDK attivo 4.44): `pebble publish --pbw
>   build/galleria.pbw --non-interactive --no-gif-all-platforms --version 1.1.0 --release-notes "$(cat
>   store/release_notes_1.1.0.txt)"`; dalle 14:16:57 alle 14:17:01, uscita 0. Log locale `publish_110.log`: «Using PBW:
>   build/galleria.pbw», «PBW Version: 1.1.0», «Publish Version: 1.1.0», «Platforms: emery, flint», «Resolved existing appstore
>   app ID: cdf80cc3bf6745b1a310e4c8», «Release created successfully»; nessuna riga «Building app...». È la **prima esecuzione di
>   `--pbw`**.
> - **`.pbw`**: build pulita delle 14:13 (29.952 / 29.840 B, risorse 176.668 / 50.596 B), **1.123.763 B**, sha256
>   `0ecab448538fd83437d6486b4be6b1927e102b529e96decb45e642661c6f38de`; `pbw_info.py` uscita 0: `versionLabel` 1.1.0,
>   `manifestVersion` 1, timbro 5.110, firmware minimo 4.44.3, 17 appKeys. Altri pre-check verdi: `make -C test`,
>   `make_assets.py --check`, testi ASCII da 888 e 658 B, `pebble login --status` collegato; in più tre controlli indipendenti in
>   sola lettura (sorgente del tool, contenuto del `.pbw`, stato dello store), nessun bloccante.
> - **`PATCH` della descrizione** (§0.1) alle 14:17:50: sessione **HTTP 200**, `PATCH` **HTTP 200**, `title=Galleria` +
>   `store/description.txt`.
> - **Verifica finale** alle 14:18:03 sull'API pubblica, confronto esatto prima/dopo tutto OK: titolo «Galleria»; descrizione =
>   `store/description.txt` (**887 caratteri**), anche nelle due piattaforme; ultima release 1.1.0 con note =
>   `store/release_notes_1.1.0.txt` (**657 caratteri**); changelog 1.1.0, 1.0.0, 0.4.0, 0.2.0, 0.1.0; `sdk_version` 5.110 su
>   emery e flint (era 5.106); immagini, icone, categoria, sorgente, visibilità, compatibilità e capabilities invariati.
> - **Tag e record su GitHub**: il 24/12/2026, su richiesta dell'utente, questo record è stato committato e pushato e il tag
>   annotato `v1.1.0` messo sul commit `1885716`, quello dal cui albero pulito è stato compilato il `.pbw` pubblicato.
> - **NON fatto**: **nessuna prova della 1.1.0 su orologio o telefono reali**, né prima né dopo; i tre
>   `flint_screenshot` rifatti il 20/09/2026 restano da caricare dalla dashboard (utente). → 25/12/2026 (S20): la 1.1.0 dello store è
>   stata vista per pochi minuti su un Pebble Time 2 con Android, prima di passare alla 1.2.0 (record qui sopra). → 27/12/2026 (S24): i tre
>   flint sono online, caricati con la 1.4.0.
> - **Da tenere d'occhio**: chi ha la 1.0.0 su PebbleOS 4.44.2 o precedente riceve la 1.1.0 dal locker e la watchface non parte
>   finché non aggiorna il firmware («Il rischio di D168», qui sotto).
>
> **Questo è il record unico della release 1.1.0**: gli altri documenti rimandano qui. Contesto:
> `docs/design/galleria-s18-release-110.md` §8.
>
> **RELEASE 1.0.0 PUBBLICATA il 20/09/2026** — **1.0.0 pubblicata il 20/09/2026 alle 00:14 locali** (API `published_date` 2026-09-19T22:14 UTC) con `pebble publish --non-interactive --no-gif-all-platforms --version 1.0.0 --release-notes …` (`store/release_notes_1.0.0.txt`, **505 caratteri** — 506 B con il newline finale, come gli 828 B = 827 caratteri della descrizione —, solo inglese; log locale `publish_100.log`: «Release created successfully»), su richiesta dell'utente «carica su github e su pebble store» dopo la prova sul PT2 reale; commit `dd628c0` + tag `v1.0.0` su GitHub; `PATCH` della descrizione (`PUBLISH.md` §0.1, HTTP 200): online **827 caratteri = `store/description.txt`** («Three layouts», «Version 1.0.0», niente «Beta»), titolo «Galleria» invariato, verificato sull'API pubblica. Pre-check tutti verdi (make -C test, clean build 29.300/29.188 B, `make_assets.py --check`, `versionLabel 1.0.0`, `pebble login --status` collegato). Dettagli in `LISTING.md` §3.S14 e §6. **Questo paragrafo è il record unico della release 1.0.0** (dal 20/09/2026): `LISTING.md` §3.S14, `PIANO.md` §8, `docs/CONTINUA-QUI.md`, il `CLAUDE.md` dell'app e i README rimandano qui invece di copiarlo.
>
> **PUBBLICATA il 05/09/2026 alle 20:41** (0.1.0) e **release 0.2.0 la sera stessa** con la variante «nuova release» (`--release-notes` da `store/release_notes_0.2.0.txt`, log locale `publish_020.log`: «Resolved existing appstore app ID … Release created successfully»); con il comando di creazione (§4; testo intero in `LISTING.md` §6; esito in `apps/galleria/publish_010.log`, file locale): app **`cdf80cc3bf6745b1a310e4c8`**, pagina https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8, dashboard https://appstore-api.repebble.com/dashboard. Verificato via API (`/api/v1/apps/id/<id>`): title «Galleria for Pebble», type watchface, author «Rediro», category «Faces» (assegnata dal server), `visible: true`, release 0.1.0 con le note, `source` = repo GitHub, descrizione completa; **screenshot emery e flint online** (`hardware_platforms[].images.screenshot`); **`icon_image`/`list_image` vuoti** subito dopo la creazione (per una watchface lo store usa lo screenshot; da ricontrollare in dashboard dopo qualche minuto: il tool parlava di «icon generation may take ~2 min»). Il repo sorgente è **pubblico** dalla stessa sera (storia riscritta prima del push).
>
> **RELEASE 0.4.0 PUBBLICATA il 18/09/2026** (~00:50 locali; API `published_date` 2026-09-17T22:50 UTC) con il
> comando di `LISTING.md` §6 (`pebble publish --non-interactive --no-gif-all-platforms --version 0.4.0
> --release-notes …`; log locale `publish_040.log`: «Resolved existing appstore app ID … Release created
> successfully»). Pre-check tutti verdi (test, clean build 29.080/28.968 B, `make_assets.py --check`, 795/697 B,
> `versionLabel 0.4.0`). Quel giorno il `PATCH` di §0.1 **non è stato lanciato** (bloccato dal permission mode di
> Claude Code, «Create Public Surface»): alle 00:55 del 18/09 (commit `79abb57`) `title` era ancora «Galleria for
> Pebble» e la descrizione era la vecchia.
>
> **Stato al 19/09/2026, prima del `PATCH`** (API pubblica `GET /api/v1/apps/id/cdf80cc3bf6745b1a310e4c8`):
> `title` è **«Galleria»**, rinominata **dall'utente dalla dashboard** e **non** con il comando di §0.1; la
> **descrizione è ancora quella vecchia** — il testo della 0.2.0 senza il prefisso «Beta 0.2.0, », **777
> caratteri** (non è `store/description.txt`, che ne ha 794) —, quindi il `PATCH` di §0.1 **resta da lanciare per
> la sola descrizione** (→ fatto la sera stessa, sotto). Screenshot online: **5 emery + 3 flint**
> (`emery_screenshot_6.png` no: unico con foto CC-BY-SA-4.0, decisione dell'utente → tolto la sera stessa; lo
> store ri-codifica tutti i PNG in palette, flint pixel-identici ed emery quasi: §5). CI di GitHub Actions
> **verde** sui commit `6e79f6f` e `79abb57`.
>
> **19/09/2026 sera — PATCH ESEGUITO**: l'orchestratore ha lanciato la ricetta di §0.1 **tale e quale**, su
> richiesta esplicita dell'utente (questa volta il permission mode **non** ha bloccato): cookie di sessione
> (`POST /api/auth/firebase/session`) **HTTP 200**, `PATCH /api/dashboard/apps/cdf80cc3bf6745b1a310e4c8`
> **HTTP 200**. Verifica sull'API pubblica subito dopo: `title` **«Galleria»** e **descrizione online =
> `store/description.txt`** (**794 caratteri**, identica senza il newline finale); screenshot (5 emery + 3 flint),
> icone e release 0.4.0 **invariati**. Nello stesso giro `emery_screenshot_6.png` è stato **tolto da `store/` e
> dal repo** (non era online): la cartella ha ora **8 screenshot**, esattamente quelli dello store.
>
> **Stato al 14/09/2026 (UX-4, D126)**, verificato sull'API pubblica `GET /api/v1/apps/id/cdf80cc3bf6745b1a310e4c8`:
> `title` è **ancora «Galleria for Pebble»** e l'ultima release è **ancora la 0.2.0** (pubblicata il 05/09 alle 21:16).
> Il `PATCH` di §0.1 **non è mai stato lanciato** e la **0.3.0 non è mai stata pubblicata**: il nome «Galleria» (D42)
> e la descrizione nuova arrivano con la **0.4.0**. Le **icone 80/144 sono online** dal 05/09 alle 23:27 (§0), quindi
> il dubbio «`icon_image`/`list_image` vuoti, da ricontrollare» della riga qui sopra è **chiuso**: nell'API le
> icone 80/144 risultano presenti (campo `list_image`).
>
> Preparato al banco il **5 settembre 2026** leggendo il **sorgente del pebble-tool 5.0.40 installato**
> (`~/.local/share/uv/tools/pebble-tool/lib/python3.13/site-packages/pebble_tool/`, d'ora in poi `<PT>/`) e la
> documentazione web. **Nessun comando di pubblicazione e nessun `pebble login` sono stati eseguiti.**
> Ogni riga marcata **[F]** e' un fatto verificato (file:riga o comando eseguito); **[I]** e' un'ipotesi da confermare.
> Versione dello strumento: `pebble --version` → `Pebble Tool v5.0.40 (active SDK: v4.33.1)` **[F]**.
>
> → **22/11/2026 (S17)**: i numeri di riga `publish.py:N` e gli altri `<PT>/…:N` di questo file sono del **5.0.40** e
> restano così. Dal 21/11/2026 è installato il **5.2.0** (stesso percorso `<PT>/`, `Pebble Tool v5.2.0 (active SDK:
> v4.44)`), dove `commands/publish.py` passa da 1.024 a 1.130 righe: le opzioni usate qui non cambiano,
> `--is-published` resta inerte (`isPublished` fisso a `:598` e `:928`), si aggiungono `--pbw` (`:1090`, con il ramo
> che salta la build a `:143-148`) e il token OIDC di GitHub Actions (`:117-118`, `:351-371`). Corrispondenza dei
> blocchi 5.0.40 → 5.2.0: 110-215 → 112-228, 114-122 → 116-127, 124-136 → 129-141, 149-159 → 160-170, 217-235 →
> 230-248, 237-239 → 250-252, 241-272 → 254-294, 450-465 → 494-515, 732-774 → 784-852, 982-987 → 1083-1088, 991-995 →
> 1095-1099, 1020-1023 → 1126-1129, icone 759-760 → 837-838; `commands/base.py:59` → `:63`. Dove questo file dice che
> `publish` ricompila sempre, vale la sezione qui sotto.

---

## Dal blocco 5 (S24): release 1.4.0

> **Scritta il 27/12/2026: eseguita il 27/12/2026 alle 20:17** (record in testa al file). Vale per la 1.4.0 al posto della sezione «Dal blocco 1
> (S20): release 1.2.0», che ne è il modello. È una release unica (**D247**): l'aspetto dell'ora foto per foto, il Pebble Round 2 e la pagina nuova. Si
> pubblica da `main`, dopo l'unione di `round2` (**D261**), con le attese a **tre** piattaforme. Decisioni di questa sessione: dell'utente, **D278**
> (commit, unione, release e screenshot flint), **D279** (niente prova sul telefono prima) e **D280** (il trattino alle 00:00 resta); dell'orchestratore,
> **D281** e **D282** (screenshot) e **D283** (testi). Restano valide D168 (firmware minimo 4.44.3), D192 (file congelato) e D203 (blocco autosufficiente).

**Condizioni**:

- **richiesta esplicita dell'utente**: c'è (D278);
- **prova sul telefono** con «Galleria Test»: **saltata per decisione dell'utente** (D279, deroga prevista da D197, come D204 per la 1.2.0). Si prova dopo,
  con l'app presa dallo store;
- **commit e push** di tutto su `main`, e **CI verde** su quel commit;
- **sorgenti del commit uguali a quelli del file congelato**: nessuna differenza in `src/`, `resources/`, `package.json` e `wscript`. Se cambia un sorgente,
  si rifanno file congelato e controlli.

### Prima

Si pubblica il **file congelato**, **senza ricompilare**: niente `pebble build` in questa procedura. I comandi si leggono uno per volta: se uno non dà l'esito
scritto accanto, ci si ferma. Lo SHA-256 del file e il commit da cui è nato si scrivono **solo qui**, nelle righe `SHA140=` e `COSTRUITO_DA=` del blocco: il
blocco del publish li legge da lì (finché dicevano `DA-SCRIVERE` si fermava da solo ai controlli 1 e 5; l'orchestratore le ha riempite a file congelato).

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria   # il publish vuole la cartella del progetto
REL=~/galleria-gate/s24-2026-12-27/release; PBW=$REL/galleria_1.4.0_candidato.pbw
SHA140=9e81acb361b9ba09a4f1975b8a1c6f8be2ec37024aab84dec52d8bd6d70823f3   # SHA-256 del file congelato (27/12/2026 ore 19:50, 1.441.114 B): si scrive SOLO qui (il blocco del publish lo legge da questa riga)
COSTRUITO_DA=5d816b3947868415da286ce4bfb096fc6492a105   # il commit dai cui sorgenti è nato il file congelato (albero pulito in src, resources, package.json, wscript)
echo "$SHA140  $PBW" | sha256sum -c -              # atteso: OK, altrimenti fermarsi
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health \
  --expect-platforms emery,flint,gabbro --max-fw-min 4.44.3 --expect-version 1.4.0 \
  --expect-uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 "$PBW"   # uscita 0, altrimenti NON pubblicare
unzip -p "$PBW" appinfo.json                       # uuid 6f2dd646-…, companyName Rediro, targetPlatforms emery, flint, gabbro
#   (78b2285a-… sarebbe «Galleria Test», da NON pubblicare)
git status --short                                 # atteso: vuoto (tutto committato)
git diff --stat "$COSTRUITO_DA" HEAD -- src resources package.json wscript ':(exclude)src/pkjs/CLAUDE.md'   # atteso: vuoto (i sorgenti del
#   commit = quelli del file congelato; src/pkjs/CLAUDE.md è un documento, non entra nel .pbw)
gh run list --commit "$(git rev-parse HEAD)" --workflow build.yml   # atteso: completed, success
make -C test && python3 store/make_assets.py --check             # 3 icone + 12 screenshot: tutti «ok»
wc -m store/description.txt store/release_notes_1.4.0.txt        # 1073 e 749 (con il newline finale)
LC_ALL=C grep -nP '[^\x00-\x7F]|"' store/description.txt store/release_notes_1.4.0.txt   # atteso: vuoto
grep -c 'tested on Android' store/description.txt  # atteso 0: nessuna prova dal vivo prima dell'uscita (D279)
grep -c 'tested only in the emulator' store/description.txt store/release_notes_1.4.0.txt   # atteso 1 e 1
pebble login --status                              # account collegato (l'uscita contiene l'e-mail: non incollarla da nessuna parte)
curl -sS "https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8?nc=$(date +%s)" > "$REL/prima.json"   # stato di PRIMA
pebble app-update > "$REL/scheda_prima.json"       # sola lettura: la scheda lato sviluppatore, con gli screenshot di ogni piattaforma
python3 -I store/verifica_screenshot.py "$PWD/store" emery=5 flint=3 < "$REL/scheda_prima.json"   # PRIMA del publish: emery «ok», flint «KO»
#   (online ci sono ancora i tre flint vecchi: è giusto così; se gli emery NON sono «ok», fermarsi)
```

`scheda_prima.json` e, dopo, `scheda_dopo.json` contengono dati dell'account: restano nella cartella della release, fuori dal repo, e non si incollano da
nessuna parte.

### Pubblicazione (azioni pubbliche)

Il blocco è **autosufficiente** (D203) e va lanciato intero: ridefinisce le variabili, ripete i controlli e si ferma al primo che fallisce, prima di
pubblicare. Serve perché con `$PBW` vuota (per esempio in una shell nuova) `pebble publish --pbw ""` **non si ferma**: ricompila il progetto e pubblica la build
nuova. Non ripete `make -C test`, che resta in «Prima».

```bash
( set -e -o pipefail
  . ~/ProgettiClaude/Pebble/tools/pebble-env.sh; cd ~/ProgettiClaude/Pebble/apps/galleria
  REL=~/galleria-gate/s24-2026-12-27/release; PBW=$REL/galleria_1.4.0_candidato.pbw
  SHA=$(sed -n 's/^SHA140=\([^ ]*\).*/\1/p' store/PUBLISH.md)            # la riga SHA140= di «Prima», l'unica del file
  DA=$(sed -n 's/^COSTRUITO_DA=\([^ ]*\).*/\1/p' store/PUBLISH.md)       # la riga COSTRUITO_DA= di «Prima», l'unica del file
  UUID=6f2dd646-a76a-44ff-8719-b012d04c79a4
  SHOTS=(store/emery_screenshot_{1..5}.png store/flint_screenshot_{1..3}.png store/gabbro_screenshot_{1..4}.png)
  echo "1. SHA-256 del file congelato";  test "${#SHA}" = 64; echo "$SHA  $PBW" | sha256sum -c -
  echo "2. attese del .pbw"
  python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health \
    --expect-platforms emery,flint,gabbro --max-fw-min 4.44.3 --expect-version 1.4.0 --expect-uuid $UUID "$PBW"
  echo "3. UUID, letto anche a parte"
  unzip -p "$PBW" appinfo.json | python3 -c "import json,sys; sys.exit(json.load(sys.stdin)['uuid'] != '$UUID')"
  echo "4. note: ci sono, solo ASCII, nessuna virgoletta doppia"
  python3 -c "t=open('store/release_notes_1.4.0.txt',encoding='ascii').read(); assert t.startswith('Galleria 1.4.0') and '\"' not in t"
  echo "5. tutto committato e pushato; sorgenti uguali a quelli del file congelato"
  test -z "$(git status --porcelain)"
  git cat-file -e "$DA^{commit}"
  git diff --quiet "$DA" HEAD -- src resources package.json wscript ':(exclude)src/pkjs/CLAUDE.md'   # il documento sotto src/ non entra nel .pbw
  git merge-base --is-ancestor HEAD origin/main
  echo "6. CI verde su questo commit"
  test "$(gh run list --commit "$(git rev-parse HEAD)" --workflow build.yml --limit 1 --json conclusion --jq '.[0].conclusion')" = success
  echo "7. stato di prima salvato";      test -s "$REL/prima.json"; test -s "$REL/scheda_prima.json"
  echo "8. screenshot: 12 file, quelli attesi"
  test "${#SHOTS[@]}" = 12; ls "${SHOTS[@]}" > /dev/null; python3 store/make_assets.py --check > /dev/null
  echo "controlli passati: parte il publish"
  pebble publish --pbw "$PBW" --non-interactive --no-gif-all-platforms --version 1.4.0 \
    --release-notes "$(cat store/release_notes_1.4.0.txt)" \
    --replace-screenshots --screenshots "${SHOTS[@]}" > publish_140.log 2>&1
); echo "uscita $?"
#   senza la riga «controlli passati» non è partito niente: si è fermato il controllo dell'ultimo numero stampato
#   nel log: «PBW Version: 1.4.0», «Publish Version: 1.4.0», «Platforms: emery, flint, gabbro», «Resolved existing appstore app ID: cdf80cc3…»,
#   «Release created successfully», «Uploaded screenshots: 12»; NESSUNA riga «Screenshot upload warnings» né «retrying upload without screenshots»
```

Che cosa fa ogni controllo:

1. lo SHA-256 è scritto in «Prima» (64 caratteri) e il file è proprio quello;
2. il `.pbw` ha timbro SDK 5.110, manifest 2, il solo permesso `Health`, le tre piattaforme, firmware minimo non oltre 4.44.3, versione 1.4.0 e UUID vero;
3. l'UUID, letto una seconda volta senza `pbw_info.py`: ferma una «Galleria Test»;
4. le note esistono, cominciano con «Galleria 1.4.0», sono ASCII e senza virgolette doppie;
5. l'albero è pulito, il commit di `COSTRUITO_DA` esiste, i sorgenti di oggi sono gli stessi e il commit corrente è già su `origin/main`;
6. l'ultima corsa della CI su questo commit è riuscita;
7. lo stato di prima (API pubblica e scheda lato sviluppatore) è salvato: serve ai confronti dopo;
8. gli screenshot sono 12, ci sono tutti e sono quelli che `make_assets.py` rigenera.

Nel **log** (`publish_140.log`, ignorato da git) si guardano le righe elencate in fondo al blocco. L'uscita 0 **non basta**: resta 0 anche se gli screenshot non sono
stati caricati, o solo in parte. Va bene solo con «Uploaded screenshots: 12» e senza «Screenshot upload warnings» né «retrying upload without screenshots».

⚠️ **Avvisi**:

- **un solo lancio**: l'invio non è idempotente. **Dopo un errore o un timeout non rilanciare**: prima `pebble app-update` senza opzioni (sola lettura) o l'API
  pubblica con `?nc=<numero>` in coda, ogni volta un numero diverso (senza, risponde una cache). Se la 1.4.0 c'è, il publish è riuscito e si va avanti. Se
  dopo qualche minuto non c'è, si conserva il log con un altro nome (un secondo lancio lo sovrascrive), si legge l'errore, si guarda la dashboard con l'utente e
  si rilancia solo se lo decide lui;
- **mai `-v`**: il token dell'account finirebbe nel log.

**Perché `--replace-screenshots` con l'insieme completo (D281).** Online ci sono ancora i tre flint vecchi e dalla riga di comando questo è l'unico modo di toglierli:
senza il flag i tre nuovi si aggiungerebbero (6 flint). Che cosa cancella il flag lo decide il server, e non si sa se vale per tutta la scheda o solo per le
piattaforme inviate. Mandando **tutti** i 12 file (5 emery, 3 flint, 4 gabbro) il risultato è giusto in tutti e due i casi. **Mai il flag con una parte sola
delle piattaforme**: potrebbero sparire gli screenshot delle altre. Un'altra app, Harbor Weather, ha fatto così il 07/12/2026 con 7 piattaforme e 35 file.
Studio in sola lettura: `~/galleria-gate/s24-2026-12-27/wf/store-studio/RAPPORTO.md`.
→ 27/12/2026 (S24): fatto. Online ci sono i 12 file, i tre flint vecchi non ci sono più, gli emery sono rimasti. Nessuno dei rischi della tabella qui sotto si è
verificato e il piano B non è servito.

**Rischi che restano, e piano B**:

| Che cosa può succedere | Come ci si accorge | Che cosa si fa |
|---|---|---|
| Uno o più file rifiutati, forse con i vecchi già tolti | «Screenshot upload warnings», un numero minore di 12, `KO` nel controllo del blocco qui sotto | piano B, per i soli file mancanti |
| Il server risponde 400 sugli screenshot: la 1.4.0 esce lo stesso, con le immagini vecchie, nessuna per il Round 2 e **uscita 0** | «retrying upload without screenshots» | piano B; **non** ripubblicare |
| Errore di rete o timeout (300 s): la release può essere uscita lo stesso | errore del tool, uscita diversa da 0 | leggere la scheda e l'API, come negli avvisi |
| Screenshot che compaiono in ritardo (lo racconta un altro sviluppatore) | log a posto, ma il controllo dà `KO` | aspettare e rileggere, prima di toccare qualcosa |
| Il flag non toglie i vecchi | 6 flint o 10 emery | togliere i vecchi dalla dashboard |

**Piano B, dalla dashboard** (https://developer.repebble.com/dashboard, Galleria, «Edit»): lo fa l'utente. Prima si caricano i file nuovi, poi si tolgono i vecchi, controllando
ogni volta quale piattaforma è selezionata; alla fine si rilancia il controllo del blocco qui sotto. **Mai una release in più solo per gli screenshot**: brucia un
numero di versione. La sostituzione non si annulla dalla riga di comando: gli 8 screenshot online prima del publish sono copiati in
`~/galleria-gate/s24-2026-12-27/wf/store-studio/online/`.

### Subito dopo il publish

La release c'è? E gli screenshot? Il controllo guarda, per ogni piattaforma, numero, ordine, misura e pixel (sola lettura):

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria
REL=~/galleria-gate/s24-2026-12-27/release
grep -nE 'PBW Version|Publish Version|Platforms|Resolved existing|Release created|Uploaded screenshots|warnings|retrying' publish_140.log
cp publish_140.log "$REL/"
pebble app-update > "$REL/scheda_dopo.json"; echo "uscita $?"      # sola lettura
python3 -I store/verifica_screenshot.py "$PWD/store" emery=5 flint=3 gabbro=4 < "$REL/scheda_dopo.json"   # atteso: versione 1.4.0, «ESITO: 0 problemi»
```

Se qui la versione non è la 1.4.0, ci si ferma: niente descrizione, e valgono gli avvisi qui sopra. Se la 1.4.0 c'è ma gli screenshot danno `KO`, si va avanti con la descrizione
e si guarda la tabella dei rischi.

### Descrizione

Solo **dopo aver visto la 1.4.0**, perché il testo parla di quella; dalla stessa shell del blocco qui sopra (stessa cartella, stesso ambiente):

```bash
DESC=$(cat store/description.txt) && [ -s store/description.txt ] && [ "${#DESC}" -gt 1000 ] \
  && grep -q 'Version 1.4.0' store/description.txt \
  && pebble app-update --name Galleria --description "$DESC"
```

⚠️ Con le opzioni `pebble app-update` scrive **subito, senza conferma**, e una stringa vuota **svuoterebbe** il campo: da qui i controlli prima. `--name Galleria` sempre.
Se il comando dà **401**, c'è il `PATCH` di §0.1. Il testo è in `LISTING.md` §2.3.

### Verifiche dopo

> → **27/12/2026 (S24)**: fatto il punto 1, con **22 voci su 23 OK**: la voce `NO` è «descrizione per piattaforma», perché lo store lascia vuota quella di
> `gabbro`; non si vede sulla pagina web né, da quanto si legge nel suo sorgente, nell'app Pebble, e si lascia così (**D286**, nel record). Fatto il punto 2. Il punto 4 ha la data: **lunedì 11/01/2027**. Del punto 5
> sono fatti il record e il tag `v1.4.0`, che sta su `2e48dc8` (**D285**): è il commit del publish, con gli stessi sorgenti di `5d816b3`, da cui nasce il file congelato.
> **NON fatto** il punto 3: spetta all'utente, e il suo esito non è ancora noto.

1. **API pubblica**, con il confronto qui sotto, dopo la descrizione: tutte le voci `OK`, uscita 0.
2. **Pagina web** https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8: versione 1.4.0, riga **Permissions** con il solo Health, le tre piattaforme.
3. **L'utente** apre la Galleria dello store sul telefono e guarda che **foto e impostazioni siano rimaste**. L'aggiornamento sopra un'installazione esistente non è mai stato
   visto dal vivo, ed è anche la **prima prova dal vivo della 1.4.0** (D279): si guardi pure se la pagina delle impostazioni si apre, perché il suo indirizzo è più lungo di
   qualunque altro mai aperto su un telefono vero. Prima, le foto originali a portata di mano; **non disinstallare** l'app, altrimenti l'aggiornamento non si vede. Modello:
   `docs/design/galleria-s20-prova-android.md`, «Prova con l'app dello store» (i numeri di versione lì sono quelli della 1.2.0).
4. **`battery_impact`**: si rilegge il **primo lunedì a partire dal 14° giorno** dall'uscita, poi **una volta al mese** (D190; `LISTING.md` §8). La data si calcola il giorno
   della release e si scrive nel record e in `docs/CONTINUA-QUI.md`:
   `python3 -c "import datetime as d; g=d.date.today()+d.timedelta(14); print(g+d.timedelta(-g.weekday()%7))"`.
5. **Record** della release in testa a questo file, con l'esito degli screenshot; `LISTING.md` §1, §2.3, §3.S24 e §7; poi tag `v1.4.0`, sul commit dei sorgenti del file
   congelato, e commit del record: tag e push solo se li ha chiesti l'utente.

```bash
cd ~/ProgettiClaude/Pebble/apps/galleria
REL=~/galleria-gate/s24-2026-12-27/release; PBW=$REL/galleria_1.4.0_candidato.pbw
curl -sS "https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8?nc=$(date +%s)" > "$REL/dopo.json"   # ?nc=: salta la cache
curl -sSL -o "$REL/servito.pbw" "$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['data'][0]['latest_release']['pbw_file'])" "$REL/dopo.json")"
python3 - "$REL/prima.json" "$REL/dopo.json" "$REL/servito.pbw" "$PBW" <<'PY'
import json, sys
p, d = (json.load(open(a))['data'][0] for a in sys.argv[1:3])
servito, congelato = (open(a, 'rb').read() for a in sys.argv[3:5])
testo = lambda n: open('store/' + n).read().rstrip('\n')
desc, hw, r = testo('description.txt'), d['hardware_platforms'], d['latest_release']
prima = [x['version'] for x in p['changelog']]
perm = d['uses_permissions']
comp = d.get('compatibility') or {}
c = {'titolo': d['title'] == 'Galleria',
     'descrizione': d['description'] == desc,
     'descrizione per piattaforma': all(h['description'] == desc for h in hw),
     'versione': r['version'] == '1.4.0',
     'note': r['release_notes'] == testo('release_notes_1.4.0.txt'),
     'changelog': [x['version'] for x in d['changelog']] == ([] if '1.4.0' in prima else ['1.4.0']) + prima,
     'file servito = file congelato': servito == congelato,
     'manifest_version 2': d['manifest_version'] == 2,
     'permessi: solo Health': [x['name'] for x in perm] == ['Health'],
     'motivo del permesso': [x.get('reason') for x in perm] == ["To show today's steps on the watchface"],
     'piattaforme e timbro': sorted((h['name'], h['sdk_version']) for h in hw) == [('emery', '5.110'), ('flint', '5.110'), ('gabbro', '5.110')],
     'gabbro compatibile': bool((comp.get('gabbro') or {}).get('supported')),
     'emery e flint ancora compatibili': all((comp.get(k) or {}).get('supported') for k in ('emery', 'flint')),
     'capabilities': sorted(d['capabilities']) == sorted(p['capabilities']),
     'pagina delle impostazioni': r.get('settings_page_state') == 'no_page'}
for k in 'id uuid type author category_id source visible list_image'.split():
    c[k] = d[k] == p[k]
for k, v in c.items():
    print('OK' if v else 'NO', k)
print('--', 'battery_impact:', d['battery_impact'], '| settings_page_state:', r.get('settings_page_state'),
      '| screenshot_hardware:', d.get('screenshot_hardware'), '| screenshot_images:', len(d.get('screenshot_images') or []))
sys.exit(not all(c.values()))
PY
```

Gli **screenshot non si confrontano qui**: l'API pubblica ne dà una piattaforma per volta, con indirizzi che cambiano a ogni caricamento. Li controlla
`store/verifica_screenshot.py` («Subito dopo il publish») sulla scheda lato sviluppatore; dopo 10 minuti si guarda anche l'API pubblica con `?hardware=emery&nc=<numero>`, poi con
`flint` e `gabbro`: il campo `screenshot_hardware` deve essere uguale a quello chiesto (prima della release, chiedendo `gabbro` rispondeva con gli emery).

## Dal blocco 1 (S20): release 1.2.0

> **Scritta il 24/12/2026: eseguita il 24/12/2026 alle 23:36** (record in testa al file). Vale per la 1.2.0 al posto della sezione «Dal 24/12/2026 (S18)», di cui
> restano validi il rischio di D168, i fatti su `--pbw` e le insidie. Decisioni: D185 (niente più riserva 4.33.1), D187 (pebble-tool
> 5.5.1), D188 (prova solo su Android), D190 (batteria), D192 (file congelato), D193 («Galleria Test»), D194 (numero 1.2.0),
> D204 (dell'utente: publish senza la prova su Android); specifica in `docs/design/galleria-s20-base-nuova-120.md`. Il binario dell'orologio è quello della 1.1.0, cambia il manifest:
> `"manifestVersion": 2` e `usesPermissions` con il solo `Health`.

**Condizioni**: prova su Android superata con «Galleria Test»; richiesta esplicita dell'utente. Se dopo la prova cambia un sorgente,
si rifanno file congelato e prova. Prima del publish, su richiesta dell'utente (**D203**): tutto committato e pushato, **CI verde** (4 job,
solo SDK 4.44) e nessuna differenza in `src/`, `resources/`, `package.json` e `wscript` fra quel commit e i sorgenti da cui è stato
costruito il file congelato: è il commit su cui va il tag `v1.2.0` (→ messo il 25/12/2026).

→ **24/12/2026 notte (S20)**: la prova su Android con «Galleria Test» **non è stata fatta**, per decisione dell'utente (**D204**, deroga
prevista da D197): si prova dopo, con l'app installata dallo store. Le altre condizioni c'erano tutte: richiesta esplicita, commit e push
(`7b88741`), CI verde, sorgenti uguali. → 25/12/2026: prova con l'app dello store fatta, esito e limiti nel record in testa.

### Prima

Si pubblica il **file congelato**, **senza ricompilare**: niente `pebble build` in questa procedura. Questi comandi si leggono uno per
uno: se uno non dà l'esito scritto accanto, ci si ferma. Lo SHA-256 del file si scrive **solo qui**, nella riga `SHA=`: il blocco del
publish lo legge da questa riga (→ dopo il publish è anche nel record in testa).

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria   # il publish vuole la cartella del progetto
REL=~/galleria-gate/s20-2026-12-24/release; PBW=$REL/galleria_1.2.0_candidato.pbw
SHA=9789f7aecc5d807cd53ae23f1cbd87c980ec77da8659acd819bf606288700991   # file congelato il 24/12/2026 alle 20:19, 1.123.907 B (specifica S20, §5)
echo "$SHA  $PBW" | sha256sum -c -                 # atteso: OK, altrimenti fermarsi
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health \
  --expect-platforms emery,flint --max-fw-min 4.44.3 --expect-version 1.2.0 \
  --expect-uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 "$PBW"   # uscita 0, altrimenti NON pubblicare (--expect-uuid: D201)
unzip -p "$PBW" appinfo.json                       # uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4, companyName Rediro
#   (78b2285a-... sarebbe «Galleria Test», da NON pubblicare)
git status --short                                 # atteso: vuoto (tutto committato, D203)
git diff --stat v1.1.0 HEAD -- src resources wscript ':(exclude)src/pkjs/CLAUDE.md'   # atteso: vuoto (D192: il file congelato nasce dagli
#   stessi sorgenti della 1.1.0; src/pkjs/CLAUDE.md e' un documento, non entra nel .pbw)
git diff v1.1.0 HEAD -- package.json               # atteso: solo version, manifestVersion e usesPermissions
gh run list --commit "$(git rev-parse HEAD)" --workflow build.yml   # atteso: completed, success
make -C test && python3 store/make_assets.py --check
wc -m store/description.txt store/release_notes_1.2.0.txt      # 974 e 251 (con il newline finale; variante B: 942)
LC_ALL=C grep -nP '[^\x00-\x7F]|"' store/description.txt store/release_notes_1.2.0.txt   # atteso: vuoto
grep -c 'tested on Android' store/description.txt  # 1 = variante A, solo con la prova su Android riuscita (sotto)
pebble login --status                              # account collegato
curl -sS https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8 > "$REL/prima.json"   # stato di PRIMA
```

**La frase sui telefoni** nella descrizione. L'iPhone non è dichiarato (D188). → **24/12/2026 notte (S20)**: è uscita la **variante B**
(D204) e il file oggi porta quella; prima del publish portava la A. Regola: **variante A**, vera **solo dopo** una
prova riuscita: «Photo upload tested on Android. Settings page in English, …» (973 caratteri). Se la prova **fallisce** per uno dei
criteri di D198 non si pubblica, con nessuna variante. **Variante B**, solo se l'utente decide esplicitamente di uscire **senza** la
prova, in deroga alle condizioni qui sopra (D197): si toglie «Photo upload tested on Android. » e la riga prosegue da «Settings page in
English, …» (941 caratteri); va tolta anche dal blocco di `LISTING.md` §2.2.
→ **25/12/2026 (S20)**: dopo la prova con l'app dello store la frase della variante A è **vera** per Android (una foto caricata con la
1.2.0). Online resta la B: la A si carica solo su richiesta dell'utente.

### Pubblicazione (azioni pubbliche)

Il blocco è **autosufficiente** (D203): ridefinisce le variabili, ripete i controlli e si ferma al primo che fallisce, prima di
pubblicare. Va lanciato intero. Serve perché con `$PBW` vuota (per esempio in una shell nuova) `pebble publish --pbw ""` **non si
ferma**: ricompila il progetto e pubblica la build fresca (`publish.py` del 5.5.1). Non ripete `make -C test`, `make_assets.py` né la
prova su Android: quelli restano in «Condizioni» e «Prima».

```bash
( set -e -o pipefail
  . ~/ProgettiClaude/Pebble/tools/pebble-env.sh; cd ~/ProgettiClaude/Pebble/apps/galleria
  REL=~/galleria-gate/s20-2026-12-24/release; PBW=$REL/galleria_1.2.0_candidato.pbw
  SHA=$(sed -n 's/^SHA=\([^ ]*\).*/\1/p' store/PUBLISH.md)          # la riga SHA= di «Prima», l'unica del file
  UUID=6f2dd646-a76a-44ff-8719-b012d04c79a4
  echo "1. SHA-256 del file congelato";  echo "$SHA  $PBW" | sha256sum -c -
  echo "2. attese del .pbw"
  python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health \
    --expect-platforms emery,flint --max-fw-min 4.44.3 --expect-version 1.2.0 --expect-uuid $UUID "$PBW"
  echo "3. UUID, letto anche a parte"
  unzip -p "$PBW" appinfo.json | python3 -c "import json,sys; sys.exit(json.load(sys.stdin)['uuid'] != '$UUID')"
  echo "4. note: ci sono, solo ASCII, nessuna virgoletta doppia"
  python3 -c "t=open('store/release_notes_1.2.0.txt',encoding='ascii').read(); assert t.startswith('Galleria 1.2.0') and '\"' not in t"
  echo "5. sorgenti committati, pushati e uguali alla 1.1.0"
  git diff --quiet HEAD -- src resources package.json wscript
  git diff --quiet v1.1.0 HEAD -- src resources wscript ':(exclude)src/pkjs/CLAUDE.md'   # il documento sotto src/ non entra nel .pbw
  git merge-base --is-ancestor HEAD origin/main
  echo "6. CI verde su questo commit"
  test "$(gh run list --commit "$(git rev-parse HEAD)" --workflow build.yml --limit 1 --json conclusion --jq '.[0].conclusion')" = success
  echo "7. stato di prima salvato";      test -s "$REL/prima.json"
  echo "controlli passati: parte il publish"
  pebble publish --pbw "$PBW" --non-interactive --no-gif-all-platforms --version 1.2.0 \
    --release-notes "$(cat store/release_notes_1.2.0.txt)" > publish_120.log 2>&1
); echo "uscita $?"
#   senza la riga «controlli passati» non e' partito niente: si e' fermato il controllo dell'ultimo numero stampato
#   nel log: «PBW Version: 1.2.0», «Publish Version: 1.2.0», «Resolved existing appstore app ID: cdf80cc3…», «Release created successfully»
```

⚠️ **Dopo un errore o un timeout non rilanciare**: guardare prima `pebble app-update` senza opzioni (sola lettura, lato sviluppatore) o
l'API pubblica con un parametro in coda (`…/cdf80cc3bf6745b1a310e4c8?nc=<numero>`, ogni volta un numero diverso). Senza parametro risponde
una cache, che il 24/12/2026 dava ancora la 1.1.0 quattro minuti dopo un publish riuscito.
Se la 1.2.0 c'è, il publish è riuscito: si passa alla descrizione e alle verifiche. Se dopo qualche minuto l'ultima release è ancora la 1.1.0, si
conserva `publish_120.log` con un altro nome (un secondo lancio lo sovrascrive), si legge l'errore, si guarda anche la dashboard con
l'utente e si rilancia solo se lo decide lui.
L'invio non è idempotente.

**Descrizione**, dopo aver visto la 1.2.0 sull'API. Con il pebble-tool 5.5.1 c'è `pebble app-update` (con il 5.2.0 no: resta il
`PATCH`). **Eseguito il 24/12/2026 alle 23:40**, la prima volta: senza opzioni legge soltanto (uscita 0, stampa la scheda in JSON con le
release e `is_published`); con `--name` e `--description` scrive subito e stampa solo «Updated app cdf80cc3bf6745b1a310e4c8.» (uscita 0).
Nessun 401 con l'account collegato: il `PATCH` di §0.1 non è servito.

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria
pebble app-update > ~/galleria-gate/s20-2026-12-24/release/scheda_prima.json; echo "uscita $?"   # sola lettura; 401: PATCH di §0.1
```

Solo se la lettura ha dato uscita 0, dalla stessa cartella:

```bash
DESC=$(cat store/description.txt) && [ -s store/description.txt ] && [ "${#DESC}" -gt 900 ] \
  && pebble app-update --name Galleria --description "$DESC"
```

⚠️ Con le opzioni il comando scrive **subito, senza conferma**, e una stringa vuota **svuota** il campo: con un percorso sbagliato
`"$(cat …)"` cancellerebbe la descrizione, da qui i controlli prima. `--name Galleria` sempre: il `PATCH` senza titolo dava 400 (§0).
Se la lettura dà **401**, vale il **`PATCH` di §0.1**, che ha già funzionato tre volte.

### Verifiche dopo

> → **24/12/2026 notte (S20)**: fatti i punti 1 (24 voci su 24 OK), 2 e 5; il punto 4 ha la data: **lunedì 11/01/2027**.
> → **25/12/2026 (S20)**: fatto il punto 3, con un limite: l'utente ha disinstallato e reinstallato l'app, quindi si è vista
> un'**installazione da zero**, non l'aggiornamento; che foto e impostazioni restino non è stato visto. Del punto 5 è fatto anche il
> commit (`16dfa97`), con il push, e il tag `v1.2.0` (su `7b88741`), su richiesta dell'utente.
>
> **Cache dell'API**: per alcuni minuti dopo il publish l'indirizzo senza parametri può dare ancora la release di prima (`s-maxage=300`).
> Per le release future il `curl` di `dopo.json` va fatto con un parametro in coda (`?nc=<numero>`, aggiunto al comando qui sotto dopo
> questa release) o dopo 10 minuti.

1. **API pubblica**, con il confronto qui sotto: uscita 0. Se cambia solo la descrizione, `prima.json` resta quello di prima del publish.
2. **Pagina web** https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8: riga **Permissions** con il solo Health.
3. **L'utente** apre la Galleria dello store sul telefono e controlla che foto e impostazioni siano rimaste:
   `docs/design/galleria-s20-prova-android.md`, «Prova con l'app dello store».
4. **`battery_impact`**: si rilegge il **primo lunedì a partire dal 14° giorno** dall'uscita, poi **una volta al mese** (D190; `LISTING.md`
   §8). La data si calcola il giorno della release e si scrive nel record e in `docs/CONTINUA-QUI.md`:
   `python3 -c "import datetime as d; g=d.date.today()+d.timedelta(14); print(g+d.timedelta(-g.weekday()%7))"`.
5. **Record** della release in testa a questo file; `LISTING.md` §1, §2.2, §3.S20 e §7; tag e commit se richiesti.

```bash
cd ~/ProgettiClaude/Pebble/apps/galleria
REL=~/galleria-gate/s20-2026-12-24/release; PBW=$REL/galleria_1.2.0_candidato.pbw
curl -sS "https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8?nc=$(date +%s)" > "$REL/dopo.json"   # ?nc=: salta la cache
# il file servito dallo store e' quello congelato? (con -L: senza, il download e' vuoto; per la 1.1.0 era identico al byte)
curl -sSL -o "$REL/servito.pbw" "$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['data'][0]['latest_release']['pbw_file'])" "$REL/dopo.json")"
python3 - "$REL/prima.json" "$REL/dopo.json" "$REL/servito.pbw" "$PBW" <<'PY'
import json, sys
p, d = (json.load(open(a))['data'][0] for a in sys.argv[1:3])
servito, congelato = (open(a, 'rb').read() for a in sys.argv[3:5])
testo = lambda n: open('store/' + n).read().rstrip('\n')
desc, hw, r = testo('description.txt'), d['hardware_platforms'], d['latest_release']
prima = [x['version'] for x in p['changelog']]
perm = d['uses_permissions']
c = {'titolo': d['title'] == 'Galleria',
     'descrizione': d['description'] == desc,
     'descrizione per piattaforma': all(h['description'] == desc for h in hw),
     'versione': r['version'] == '1.2.0',
     'note': r['release_notes'] == testo('release_notes_1.2.0.txt'),
     'changelog': [x['version'] for x in d['changelog']] == ([] if '1.2.0' in prima else ['1.2.0']) + prima,
     'file servito = file congelato': servito == congelato,
     'manifest_version 2': d['manifest_version'] == 2,
     'permessi: solo Health': [x['name'] for x in perm] == ['Health'],
     'motivo del permesso': [x.get('reason') for x in perm] == ["To show today's steps on the watchface"],
     'piattaforme e timbro': sorted((h['name'], h['sdk_version']) for h in hw) == [('emery', '5.110'), ('flint', '5.110')],
     'capabilities': sorted(d['capabilities']) == sorted(p['capabilities']),
     'pagina delle impostazioni': r.get('settings_page_state') == 'no_page',
     'immagini': {h['name']: h['images'] for h in hw} == {h['name']: h['images'] for h in p['hardware_platforms']}}
for k in 'id uuid type author category_id source visible compatibility screenshot_images list_image'.split():
    c[k] = d[k] == p[k]
for k, v in c.items():
    print('OK' if v else 'NO', k)
print('--', 'battery_impact:', d['battery_impact'], '| settings_page_state:', r.get('settings_page_state'))
sys.exit(not all(c.values()))
PY
```

`settings_page_state` con la 1.1.0 (manifest 1) era `no_page` e con la 1.2.0 lo è ancora, come per tutte le 876 app con manifest 2 e impostazioni viste il 24/12/2026;
se diventasse `page_doesnt_load` l'app mostrerebbe un avviso, e il confronto dà `NO`. Se fra `prima` e `dopo` l'utente
cambia gli screenshot flint dalla dashboard, «immagini» dà `NO` per quel motivo.

### Prove dal vivo: mai un `.pbw` con l'UUID vero

**Mai installare dal computer** (`pebble install --phone`, `--adb`, `--cloudpebble`) un `.pbw` con l'UUID vero di Galleria: l'app
Pebble lo segna come **«installata manualmente»** («sideloaded»), smette di aggiornarlo dallo store e, per tornarci, chiede
**«Sostituisci»** («Replace»), che **cancella foto e impostazioni** sul telefono e sull'orologio (letto nel sorgente dell'app, **mai
provato**). Le prove si fanno con **«Galleria Test»** (D193): stesso codice, nome `Galleria Test`, UUID
`78b2285a-2a77-4b5d-aad6-19d6a99e7626`, costruita in una copia fuori dal repo.
Se la Galleria sul telefono risulta già «installata manualmente» (le prove di settembre), non accettare «Sostituisci» senza avere da
parte le foto originali.

### Ritorno indietro (dalla 1.2.0)

Azioni pubbliche: decide l'utente. Nessuna di queste vie è **mai stata provata per intero**: della seconda sono provati solo l'archivio
dell'SDK e la build (24/12/2026, sotto «L'SDK 4.33.1»).

**La 1.4.0 dà problemi** (→ 27/12/2026, S24; vale dopo la sua uscita; **mai provato**, la decide l'utente) → uscita il 27/12/2026 alle 20:17: da allora vale:

1. **prima si leggono** le note per la 1.3.0 e per la 1.4.0, in fondo a questa sezione: dicono che cosa si perde;
2. **«Mark Draft» dalla dashboard sulla sola release 1.4.0**: lo store torna a servire la **1.2.0**, e i telefoni la riprendono come al punto 1 dell'elenco qui sotto;
3. si rimette la **descrizione della 1.2.0** (`LISTING.md` §2.2: variante B, **941 caratteri**) con `pebble app-update`. Il blocco «Descrizione» della 1.4.0 non va bene: vuole più di 1.000
   caratteri e «Version 1.4.0», e non partirebbe, senza dirlo. Il testo si prende dal commit `16dfa97`, **non** dal tag `v1.2.0`, che ha ancora la variante A:

   ```bash
   . ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria
   DESC=$(git show 16dfa97:apps/galleria/store/description.txt) && [ "${#DESC}" = 941 ] \
     && pebble app-update --name Galleria --description "$DESC"
   ```

4. gli **screenshot `gabbro` restano nella scheda**: si tolgono dalla dashboard.

Le altre vie, scritte per la 1.2.0:

1. **La 1.2.0 dà problemi → «Mark Draft»** sulla release 1.2.0, dalla dashboard (dalla CLI non si può). Lo store torna a servire la
   1.1.0 e i telefoni la riprendono alla sincronizzazione successiva, perché l'app confronta «versione diversa», non «più nuova»; foto e
   impostazioni restano. Dedotto dalla guida dello store e dal sorgente dell'app. Poi va rimessa la descrizione della 1.1.0
   (`git show v1.1.0:apps/galleria/store/description.txt`, da salvare in `store/description.txt`) con il `PATCH` di §0.1. Con il blocco
   «Descrizione» qui sopra va prima abbassata la soglia `-gt 900`: il testo della 1.1.0 ha 887 caratteri, quello della 1.0.0 ne ha 827, e il
   comando non partirebbe, senza dirlo. **Non aiuta** chi è fermo su PebbleOS 4.44.2 o precedenti: anche la 1.1.0
   vuole la 4.44.3.
2. **Molti utenti fermi su PebbleOS 4.44.2 o precedenti → release nuova dal tag `v1.1.0` compilata con l'SDK 4.33.1** (firmware ≥
   4.32). Il numero deve essere **mai usato**, nella forma `major.minor.0`: **non** 1.2.0, che è di questa release (D194), e dal
   26/12/2026 nemmeno 1.3.0 (aspetto per foto, D222); quello del Pebble Round 2 slitterebbe di uno. → 26/12/2026 (S22): la 1.3.0
   non uscirà da sola (D247); quale numero dare a una correzione urgente resta da decidere con l'utente. Passi:
   1. estrarre **tutto** il tag in una copia fuori dal repo, senza toccare l'albero di lavoro: `C=~/galleria-gate/ritorno; mkdir -p "$C" &&
      git -C ~/ProgettiClaude/Pebble archive v1.1.0 | tar x -C "$C"` (da `apps/galleria`, senza `-C`, mancherebbero `tools/` e `docs/`);
   2. reinstallare l'SDK 4.33.1, tolto dal disco il 24/12/2026 (comandi qui sotto);
   3. nella copia: `"version"` in `package.json`; il requisito **4.44.3 → 4.32.0** nella pagina (`help_why` nelle 6 lingue di
      `i18n/messages.json`, la sua riga in `docs/design/galleria-s10-i18n.md` §3, `FW_MIN` in `test/test_page.js`, poi
      `build_i18n.py`, `build_config_page.py` e `make -C test`); note nuove e descrizione corretta;
   4. `pebble build --sdk 4.33.1`, poi `pbw_info.py --expect-sdk 5.106 --expect-manifest legacy --max-fw-min 4.32.0
      --expect-version <numero>`: uscita 0; prova in emulatore anche sul firmware stabile del momento (una build 4.33.1 è verificata
      fino alla 4.47.2, non sulla 4.48.3);
   5. solo con il passo 4 a uscita 0, dalla cartella `apps/galleria` della copia (il blocco della 1.2.0 qui sopra **non** va bene: ha altre
      attese): `pebble publish --pbw build/galleria.pbw --non-interactive --no-gif-all-platforms --version <numero> --release-notes
      "$(cat store/release_notes_<numero>.txt)"`; dopo un errore o un timeout non rilanciare, guardare prima l'API pubblica. Poi la
      descrizione (`PATCH` di §0.1) e le verifiche, con i valori di questa release.

   **L'SDK 4.33.1.** Dal blocco 1 (S20) non fa più parte del progetto: tolto da setup e CI e, il 24/12/2026 alle 20:38, anche dal
   disco (D185). L'archivio ufficiale è conservato fuori dal repo in `~/galleria-gate/s20-2026-12-24/sdk-archivio/`, con le istruzioni
   in `LEGGIMI.md`:

   | File | SHA-256 |
   |---|---|
   | `sdk-core.tar.gz` | `a4d8a64f9a82b5e86006c5042852c9921461519779c31a45b0483a5d1ce8e875` |
   | `toolchain-linux-x86_64.tar.gz` | `d3999ae906167b2aa97b1bd8d2ea9d8d0adf5956f678e4d7d26bbf49e29214b1` |

   ```bash
   ( cd ~/galleria-gate/s20-2026-12-24/sdk-archivio && sha256sum -c SHA256SUMS.txt )   # atteso: OK due volte
   pebble sdk install ~/galleria-gate/s20-2026-12-24/sdk-archivio/sdk-core.tar.gz    # prende da se' la toolchain che gli sta accanto
   pebble sdk activate 4.44                       # l'installazione ATTIVA il 4.33.1: rimettere subito il 4.44
   ```

   Le dipendenze Python e npm si scaricano comunque dalla rete. Rilanciato a SDK già installato, il comando si ferma con «SDK 4.33.1 is
   already installed.»: non serve altro. In alternativa, dal server: `pebble sdk install 4.33.1` (questi due punti: letti nel sorgente del
   tool 5.5.1).

   **Provato il 24/12/2026** con il tool 5.5.1 in una home isolata (`PROVA.md` nell'archivio): installazione dall'archivio in 21 s, con la
   toolchain presa dal file accanto; dalla rete solo 3 pacchetti PyPI e le dipendenze npm. Il tag `v1.1.0`, così com'è, compilato con
   `pebble build --sdk 4.33.1` (4.44 attivo) dà 29.844 / 29.732 B e `pbw_info.py` a uscita 0, con codice identico alla build di riserva
   della 1.1.0. **Non provati**: l'avvio di quel `.pbw` e il publish.

   ⚠️ **Che cosa si perderebbe**, per tutti: i permessi nuovi (si torna al manifest «legacy», senza la riga con il motivo) e ogni
   correzione uscita dopo la 1.1.0; dopo la release per il Pebble Round 2, anche il **Round 2**. Non è provato che la release arrivi da
   sola a un orologio bloccato. Al 24/12/2026 sul repo GitHub non c'è nessuna issue aperta (altri canali non controllati).

   **Misura di emergenza**, più rapida ma più rischiosa e anche questa mai provata: mettere in bozza **sia** la 1.2.0 **sia** la 1.1.0; lo
   store dovrebbe tornare a servire la 1.0.0 (firmware ≥ 4.32). Riporta indietro **tutti**, anche chi ha il firmware aggiornato, senza le
   correzioni della 1.1.0. Prima va provata in emulatore la 1.0.0 sul firmware stabile del momento (la 4.48.3 non è verificata con le
   build 4.33.1); subito dopo va rimessa la descrizione della 1.0.0 (`git show v1.0.0:apps/galleria/store/description.txt`).

**Nota per la 1.3.0, che porta l'aspetto foto per foto** (non ancora pubblicata; numero deciso il 26/12/2026, D222) — scritta il 25/12/2026 (D207,
`../../../docs/design/galleria-af-aspetto-per-foto.md`), non riguarda la 1.2.0 online. Chi da quella release torna alla 1.2.0:

- **se nessuna foto ha un aspetto proprio, non cambia nulla**: il file sull'orologio è identico a quello della 1.2.0;
- **se almeno una foto ha un aspetto proprio, trova l'album vuoto** (si vedono le foto di esempio) e le impostazioni di serie: la
  1.2.0 non riconosce quel record e lo ignora, senza cancellarlo. Quando il telefono si collega rimanda le **sue** foto e, se ne ha di
  proprie, le impostazioni. **Si perdono** tutti gli aspetti, anche nell'album del telefono, le foto messe da un altro telefono e le
  impostazioni di un telefono che non ne ha mai salvate di sue;
  → 27/12/2026 (S24), più preciso, su due punti. (a) Gli aspetti spariscono dall'orologio alla prima foto o impostazione rimandata, ma **dall'album del telefono solo alla prima
  scrittura** fatta dalla versione vecchia (un Salva; oppure il solo collegamento dell'orologio, se nell'album ci sono foto del Round 2 o se il telefono non ha impostazioni
  sue; visto su PC): se torna la versione nuova prima di allora, il telefono li ha ancora e li rimanda. (b) Non si perdono solo le foto messe da
  un altro telefono, ma **tutte quelle che stanno solo sull'orologio**, cioè che l'album di questo telefono non conosce;
- se si torna alla versione nuova **prima** di una sincronizzazione, tutto è come prima.

Visto in emulatore il 25/12/2026, due volte (flussi F11.4 e F11.5 del gate; emery: album vuoto, tre foto rimandate, aspetti persi); l'ultimo punto è provato solo sul PC. Mai
provato su un orologio vero né con un telefono che non ha impostazioni sue. La stessa cosa vale per la 1.1.0, e quindi per la release
del punto 2, perché ha lo stesso C della 1.2.0, e per la 1.0.0 della misura di emergenza, che legge il file allo stesso modo
(dedotto, non provato). Chi decide il «Mark Draft» di quella release deve saperlo.
→ 27/12/2026 (S24): provato **solo su PC**, con lo `storage.c` vero dei tag `v1.0.0`, `v1.1.0` e `v1.2.0`: tutti e tre ignorano il record con gli aspetti e lasciano il file com'è finché non
scrivono.
→ 26/12/2026 (S22): l'aspetto per foto esce dentro la **1.4.0** (D247): questa nota vale quindi per chi torna indietro da quella.
→ 27/12/2026 (S24): la 1.4.0 è pubblicata: questa nota ora riguarda la release online.

**Nota per la 1.4.0, in lavorazione sul ramo `round2`** (Pebble Round 2; numero deciso dall'utente il 26/12/2026, D223; **non pubblicata**)
— scritta il 26/12/2026 (S21, `../../../docs/design/galleria-s21-round2.md` §5 e §9), aggiornata lo stesso giorno con il blocco 3 (S22,
`../../../docs/design/galleria-s22-round2-ora.md`). Non riguarda la 1.2.0 online. → 27/12/2026 (S23): aggiornata con il blocco 4
(`../../../docs/design/galleria-s23-round2-pagina.md` §6.3 e §6.5).
→ 27/12/2026 (S24): la 1.4.0 è **pubblicata** dalle 20:17 (record in testa al file), da `main`: questa nota ora riguarda la release online.

- **Che cosa contiene**: è una release unica, l'aspetto dell'ora foto per foto più il Pebble Round 2 (D247). → 27/12/2026 (S23): con il Round 2 arrivano anche la
  sua pagina sul telefono, le foto legate al loro orologio (D243) e l'Aiuto nuovo, senza l'avviso «si avvia lentamente» (D244).
- **Round 2 provato solo in emulatore**: nessun Round 2 vero è mai stato provato e, per scelta dell'utente, non si cercano tester (D242)
  né si aspettano prove dal vivo per uscire (D245, dell'utente; che valga per il solo Round 2 è una lettura dell'orchestratore, da confermare
  → 27/12/2026 (S23): confermata, D260). La scheda
  dello store deve dirlo («tested only in the emulator»). La prova breve sul Time 2 con «Galleria Test» è un'altra cosa, e resta da chiedere.
  → 27/12/2026 (S24): chiesta; l'utente ha deciso di uscire senza (**D279**). La scheda e le note della 1.4.0 dicono «tested only in the emulator» (D283).
- **Dati di settembre**: la 1.4.0 non converte più i file dello schema 1, scritti solo dalle build di sviluppo di prima del 05/09/2026
  (D239). **Chi viene da una versione pubblicata non è toccato**: tutte, dalla 0.1.0, scrivono già lo schema 2 (verificato sui tag git).
- **Da dove si pubblica**: **da `main`**, dopo l'unione di `round2` (quando, lo decide l'utente), con le attese a **tre** piattaforme
  (`--expect-platforms emery,flint,gabbro`; piano S19, passo 5.5). La procedura qui sopra ha ancora le attese della 1.2.0 (`emery,flint`) e
  fino ad allora **rifiuta** un `.pbw` costruito dal ramo `round2`: è voluto, si cambia nel blocco 5 e non prima. Il controllo vale solo sul
  file: `pebble publish` senza `--pbw` ricompila e pubblica i sorgenti del ramo su cui ci si trova.
  → 27/12/2026 (S24): `round2` è unito a `main` e la procedura con le tre piattaforme è «Dal blocco 5 (S24): release 1.4.0»; quella della 1.2.0 resta com'era.
- **Che cosa si perde tornando alla 1.3.0 o alla 1.2.0** con foto del Round 2 nell'album del telefono: le foto che hanno solo il
  formato del Round 2 (`raw6r`) spariscono dall'album alla prima scrittura. I loro dati restano nella memoria del telefono (54.240
  caratteri a foto), mai letti né mandati, finché quello slot non riceve un altro `raw6r`: una foto in un altro formato, o
  l'eliminazione, li lascia lì. Le foto che hanno anche il formato del Time 2 o del 2 Duo restano. Provato solo sul PC.
  → 27/12/2026 (S23): «alla prima scrittura» **non vuol dire a un Salva**: basta **collegare il Time 2**, perché la versione vecchia corregge
  l'ordine e riscrive l'album. Spariscono anche le foto del Round 2 non ancora arrivate all'orologio. Con la pagina nuova ogni foto ha un formato
  solo, quindi si perdono dall'album **tutte** quelle aggiunte con il Round 2. Con la 1.2.0 si è visto anche in emulatore (`s23d`, passo `D5`).
- **Chi ha un Round 2 resta senza Galleria** (S23): la 1.2.0 e la 1.3.0 sono costruite solo per Time 2 e 2 Duo. Le foto già sull'orologio non le
  cancella il telefono, ma che cosa faccia l'app Pebble con un orologio che perde la compatibilità non lo sappiamo.
- **Se poi si riaggiorna** (S23): le foto rimaste sul Round 2 tornano nella pagina come «solo sull'orologio», cioè senza nome e senza miniatura, e non
  se ne possono cambiare posto né aspetto: si possono solo togliere. Qualcuna può non comparire, se il suo posto nell'album è occupato da una foto per un
  altro orologio: togliendo quella (che così sparisce anche dal **suo** orologio), salvando e riaprendo la pagina, compare.
  → 27/12/2026 (S24), più preciso: tornano come «solo sull'orologio» **solo se nel frattempo la versione vecchia ha riscritto l'album** (basta che si sia collegato il Time 2, come detto sopra).
  Se non l'ha fatto, l'album le ha ancora e tutto è come prima.
- **Eliminazioni in attesa, con due orologi** (S23): le versioni vecchie non conoscono il campo `due` dell'album. Una foto tolta dalla pagina e non
  ancora tolta dall'orologio: se era per l'**ultimo** orologio visto, l'eliminazione la riceve il primo che si collega, anche se è l'altro; se era per un
  **altro**, si perde e la foto resta lì: dopo il riaggiornamento ricompare come «solo sull'orologio» e la ✕ la toglie. Con un orologio solo non cambia
  niente. Tutto questo è provato solo sul PC.
- **Chi ha un Time 2 o un 2 Duo** non perde altro per colpa della 1.4.0: per quegli orologi il C è quello della 1.3.0 senza la conversione
  dei dati di settembre. Tornando alla 1.2.0 vale la nota qui sopra. → 27/12/2026 (S23): nemmeno il blocco 4 tocca il C. Nessuna foto del Time 2 o del 2 Duo
  si perde dall'album andando alla 1.2.0 o alla 1.3.0 e tornando avanti (provato sul PC; per la 1.2.0, con le foto del Time 2, anche in
  emulatore: `s23d`, passi `D5` e `D6`); gli aspetti per foto seguono la nota per la 1.3.0.
- **Numero**: la 1.3.0 non esce da sola (D247), ma quel numero è già nei sorgenti di `main`, e 1.4.0 è della prossima release. Quale numero
  dare a una correzione urgente prima della 1.4.0, o alla release del punto 2, **resta da decidere** con l'utente (forma `major.minor.0`, mai
  usato). → 27/12/2026 (S24): 1.4.0 è usato; il numero di una correzione urgente resta da decidere.
- **Visto solo su PC, mai in emulatore né dal vivo** (→ 27/12/2026, S24): il ritorno alla 1.1.0 e alla 1.0.0; un album con **insieme** foto con un aspetto proprio e foto del Round 2; il ritorno
  indietro del 2 Duo (in emulatore si è visto solo il Time 2, con la 1.2.0: `F11.4`, `F11.5`, `D5`, `D6`).

---

## Dal 24/12/2026 (S18): la release si costruisce con l'SDK attivo 4.44 e si pubblica con `--pbw`

> → **24/12/2026 (S20)**: è la procedura con cui è uscita la **1.1.0**. Per la 1.2.0 vale la sezione qui sopra. Dal blocco 1 la
> **build di riserva 4.33.1 non fa più parte del progetto** (**D185**: tolta da setup, CI e documenti e, il 24/12/2026 alle 20:38,
> dal disco): dove questa sezione la dà per installata, o parla di «CI a due SDK», è storia. Il
> `"manifestVersion": 1` di D163 è 2 dalla 1.2.0.

Era la procedura **in vigore** fino al blocco 1 (→ S20: dalla 1.2.0 vale la sezione qui sopra): **eseguita la prima volta il 24/12/2026**
per la 1.1.0 (record in testa al file). Sostituisce quella di S17 (sezione seguente, storia). Decisioni: **D168** (dell'utente,
22/11/2026) — dalla 1.1.0 la release si compila con l'**SDK 4.44**, timbro 5.110, e parte **solo su PebbleOS ≥ 4.44.3**;
**D169** — il **4.33.1** resta installato e in CI come **build di riserva** (fw ≥ 4.32), quindi ancora niente API nuove
del 4.44; **D170** — il controllo del `.pbw` qui sotto, con `--expect-version`; **D163** — `"manifestVersion": 1` resta.

### Il rischio di D168

Chi ha la **1.0.0 su PebbleOS 4.44.2 o più vecchio** riceve la 1.1.0 **da solo**, con la sync del locker, e **la watchface
non parte finché non aggiorna il firmware**: Galleria si chiude, dopo circa 30 s compare il riquadro «This app requires a
newer version of the Pebble firmware.», che torna 30 s dopo ogni Indietro e resiste a un riavvio. Se ne esce solo scegliendo
un'altra watchface da «Watchfaces» entro quei 30 s o aggiornando il firmware (riprodotto in QEMU su 4.44.2:
`docs/design/galleria-s17-toolchain-2026-11.md` §3). Né lo store né l'app del telefono filtrano per firmware,
l'aggiornamento automatico del firmware è spento di serie e quanti orologi siano in questo stato **non è noto**. Le note e
la descrizione lo dicono, ma chi si aggiorna da solo può non leggerle. L'orchestratore lo aveva sconsigliato: è una
**scelta dell'utente** (D168). Dal 24/12/2026 alle 14:17 la 1.1.0 è pubblicata: il rischio è in corso.

### Comandi

Ogni passo da «publish» in giù è un'**azione pubblica**, e lo sono anche commit e push del passo 0: solo su richiesta
esplicita dell'utente.

0. **Prima di tutto**, se l'utente li ha chiesti: tutto committato e pushato, poi aspettare che la **CI a due SDK** sia verde.
   Solo dopo, i comandi qui sotto. **Fatto il 24/12/2026** per S17 + S18: `27fbced`, primo giro della CI verde (7 job su 7).
   Se prima del publish cambia altro, il passo si ripete.

I valori del blocco sono quelli della **1.1.0**: per la release successiva cambiano versione, file delle note, footprint,
lunghezze dei testi, cartella `REL` (`release_1.1.0`) e nome del log (`publish_110.log`: con `>` si sovrascriverebbe quello
della 1.1.0).

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh && cd ~/ProgettiClaude/Pebble/apps/galleria
pebble --version                                   # atteso: (active SDK: v4.44)
env | grep GALLERIA_DEFINES                        # atteso: vuoto
make -C test                                       # tutto verde (~76 s)
pebble clean && pebble build                       # SDK attivo 4.44: footprint 29.952 / 29.840 B (24/12/2026)
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 1 --max-fw-min 4.44.3 \
  --expect-version 1.1.0 build/galleria.pbw        # D170: uscita 0, altrimenti NON pubblicare
unzip -p build/galleria.pbw appinfo.json           # atteso: versionLabel 1.1.0, companyName Rediro,
#   uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 (pbw_info.py non lo controlla)
python3 store/make_assets.py --check               # 8 screenshot + 3 icone, non si rigenerano
wc -m store/description.txt store/release_notes_1.1.0.txt   # 888 e 658 (con il newline finale)
LC_ALL=C grep -nP '[^\x00-\x7F]|"' store/description.txt store/release_notes_1.1.0.txt   # atteso: vuoto
pebble login --status                              # account collegato
sha256sum build/galleria.pbw                       # da scrivere nel record
REL=~/galleria-gate/release_1.1.0; mkdir -p "$REL"   # fuori dal repo
curl -sS https://appstore-api.repebble.com/api/v1/apps/id/cdf80cc3bf6745b1a310e4c8 > "$REL/prima.json"   # stato di PRIMA, per la verifica

# --- da qui in poi: azioni pubbliche ---
pebble publish --pbw build/galleria.pbw --non-interactive --no-gif-all-platforms \
  --version 1.1.0 \
  --release-notes "$(cat store/release_notes_1.1.0.txt)" > publish_110.log 2>&1; echo "uscita $?"
#   nel log: «PBW Version: 1.1.0», «Publish Version: 1.1.0», «Resolved existing appstore app ID: cdf80cc3…», «Release created successfully»
```

⚠️ **Dopo un errore o un timeout (300 s) del publish NON rilanciare subito**: la POST non è idempotente e la release potrebbe
esserci già. Guardare **prima** l'API pubblica, che può ritardare di qualche decina di secondi: il 24/12/2026, cinque secondi dopo
il publish, dava ancora la 1.0.0 e alle 14:17:34 (33 s dopo) la 1.1.0. Se non c'è ancora si riprova la GET, non il publish.
→ 24/12/2026 notte (S20): con la 1.2.0 la cache ha ritardato di più di 4 minuti: leggere con `?nc=<numero>` in coda («Verifiche dopo»
della sezione «Dal blocco 1 (S20)»).

Subito dopo, nello stesso giro:

1. il **`PATCH` della descrizione** di §0.1 (`title=Galleria` + `store/description.txt`), se il testo cambia: **dopo** aver visto
   la release nuova sull'API e non prima, perché il testo parla della versione nuova (per la 1.1.0, «Needs PebbleOS 4.44.3 or
   newer», falso per la 1.0.0);
2. la **verifica sull'API pubblica** con il **confronto esatto** qui sotto, non a occhio né con un `grep`;
3. il **record** della release in testa a questo file (unico: gli altri documenti rimandano qui) e, in `LISTING.md`, §1
   «Versione», §2, §3 e §5;
4. **tag `vX.Y.0`** e commit del record (con il suo push), se l'utente li ha chiesti (per la 1.1.0: fatti il
   24/12/2026, tag su `1885716`).

- **`--pbw FILE`** (tool 5.2.0) carica proprio il file controllato da `pbw_info.py`, senza ricompilare e senza lanciare
  l'emulatore. **Eseguito il 24/12/2026** per la 1.1.0: si comporta come letto nel sorgente. Il tool apre comunque il progetto
  della cartella corrente, quindi si lancia da `apps/galleria`, ma **non confronta** UUID e versione del `.pbw` con
  `package.json`: il controllo è solo il nostro. Senza `--pbw` ricompilerebbe con l'SDK attivo, senza il controllo prima.
- **Che cosa manda** per un'app esistente: una sola POST con `version`, `releaseNotes`, `isPublished` fisso a `true`,
  `replaceScreenshots` `false` e il file; screenshot, icone, titolo e descrizione non li tocca. `--version` vale anche qui, benché
  l'aiuto dica «when creating a new app».
- **Percorso locale nel `.pbw`**: `pebble-js-app.js.map` contiene un percorso assoluto dell'SDK, `/home/<utente>/...`, con il nome
  dell'utente locale del computer di build: lo scrive il webpack dell'SDK. Nessuna credenziale né email; verosimilmente era così
  anche nelle release precedenti (non verificabile: il `.pbw` della 1.0.0 non è in locale).
- **`--expect-version`** (D170, dal 24/12/2026) confronta esattamente `versionLabel`: ferma una release con `package.json` non
  aggiornato.

### Verifica sull'API pubblica: il confronto esatto

Confronta la risposta salvata **prima** del publish con quella di **dopo** il `PATCH`: titolo, descrizione generale e per
piattaforma, versione e note dell'ultima release, changelog (quello di prima con la release nuova in testa), timbro dell'SDK,
immagini e campi che devono restare invariati. Uscita 0 = tutto OK. Per un `PATCH` senza release si passa la versione già online.

```bash
APP=cdf80cc3bf6745b1a310e4c8; API=https://appstore-api.repebble.com
curl -sS "$API/api/v1/apps/id/$APP" > "$REL/dopo.json"     # $REL e prima.json: blocco «Comandi»; da apps/galleria
python3 - "$REL/prima.json" "$REL/dopo.json" 1.1.0 5.110 <<'PY'
import json, sys
p, d = (json.load(open(a))['data'][0] for a in sys.argv[1:3])
ver, sdk = sys.argv[3:5]
testo = lambda n: open('store/' + n).read().rstrip('\n')
desc, hw, r = testo('description.txt'), d['hardware_platforms'], d['latest_release']
prima = [x['version'] for x in p['changelog']]
c = {'titolo': d['title'] == 'Galleria',
     'descrizione': d['description'] == desc,
     'descrizione per piattaforma': all(h['description'] == desc for h in hw),
     'versione': r['version'] == ver,
     'note': r['release_notes'] == testo('release_notes_%s.txt' % ver),
     'changelog': [x['version'] for x in d['changelog']] == ([] if ver in prima else [ver]) + prima,
     'timbro': [(h['name'], h['sdk_version']) for h in hw] == [('emery', sdk), ('flint', sdk)],
     'immagini': [h['images'] for h in hw] == [h['images'] for h in p['hardware_platforms']]}
for k in ('id uuid type author category_id source visible capabilities compatibility screenshot_images '
          'list_image manifest_version uses_permissions').split():
    c[k] = d[k] == p[k]
for k, v in c.items():
    print('OK' if v else 'NO', k)
sys.exit(not all(c.values()))
PY
```

È la forma parametrica dello script usato il 24/12/2026 (fuori repo:
`~/galleria-gate/s18-2026-11-22/release/confronta.py`), riprovata sulle due risposte salvate quel giorno.

### Ritorno indietro (com'era scritto per la 1.1.0)

> → **24/12/2026 (S20)**: superato da «Ritorno indietro (dalla 1.2.0)», nella sezione «Dal blocco 1 (S20)». **Correzione**: la frase qui
> sotto secondo cui la bozza «non riporta indietro chi l'ha già ricevuta» è **contraddetta dal sorgente dell'app mobile**, che alla
> sincronizzazione riprende la versione servita dallo store quando è *diversa*, non solo quando è più nuova (mai provato). Quindi la bozza
> **non** è solo un freno ai download e la release con il 4.33.1 **non** è l'unico rimedio. Il numero 1.2.0 indicato qui è ormai preso (D194) e
> la riserva 4.33.1 non fa più parte del progetto (D185; come reinstallare l'SDK: stessa sezione).

- **Mettere in bozza la 1.1.0** (dashboard, interruttore Publish / Mark Draft) **non riporta indietro chi l'ha già
  ricevuta**: al più ferma i nuovi download, perché lo store offre solo la release pubblicata più recente. Dedotto dalla
  guida dello store, mai provato.
- L'unico rimedio vero è una **release successiva compilata con la riserva 4.33.1** (fw ≥ 4.32).
  ⚠️ Il numero va scelto nel formato `major.minor.0` (`docs/ricerca/publishing-compat.md`: la patch deve essere 0, e
  il binario porta solo major e minor: una 1.1.1 sarebbe timbrata «1.1» come la 1.1.0), quindi in pratica **1.2.0**
  (le 20 foto, proposte per la 1.2.0, passerebbero allora al numero dopo). Passi:
  1. `"version"` in `package.json`;
  2. il requisito **4.44.3 → 4.32.0** nella config page, tutto insieme: `help_why` nelle 6 lingue di `i18n/messages.json`, la sua
     riga nella tabella di `docs/design/galleria-s10-i18n.md` §3 e `FW_MIN` in `test/test_page.js`; poi
     `python3 ../../tools/build_i18n.py`, `python3 ../../tools/build_config_page.py` e `make -C test` verde. Senza, la pagina
     direbbe «PebbleOS 4.44.3» proprio a chi ha il firmware vecchio;
  3. `store/release_notes_<numero>.txt` nuovo e `store/description.txt` corretta (numero di versione e requisito);
  4. `pebble clean && pebble build --sdk 4.33.1`, poi `pbw_info.py --expect-sdk 5.106 --expect-manifest legacy
     --max-fw-min 4.32.0 --expect-version <numero> build/galleria.pbw`: uscita 0;
  5. publish con `--pbw`, `PATCH` della descrizione, infine `pebble clean`.

  Come **release** non è **mai stato provato** (né che arrivi da sola a un
  orologio bloccato). Provata è solo la **build di riserva della 1.1.0** (29.844 / 29.732 B), che il 24/12/2026 parte sul
  firmware **4.33.2** dell'emulatore, emery e flint; su un'immagine 4.44.2 non è stata provata.
- È un'azione pubblica anche questa: la decide l'utente.

### Da sapere sui testi prima di pubblicarli

> → 24/12/2026: testi della 1.1.0 **pubblicati** così; le riserve qui sotto restano aperte.

- **Mese in lingua automatica**: provato solo in emulatore con l'hook `GALLERIA_DEBUG_AUTO_LANG` (firmware en_US), mai con un
  language pack vero (→ 25/12/2026, S20: visto con il pack italiano vero sul Pebble Time 2, «Ven 25 Dic»; le altre lingue no). Su Pebble 2 Duo in francese, con passi a 4 cifre e batteria al 100 %, il mese non entra nella riga in 5
  delle 6 date provate (regola di larghezza che c'era già).
- **Foto negli ultimi slot liberi**: provato solo con i test host; vale finché gli slot liberi bastano, e «free» è ciò che sa
  il telefono, che l'orologio non l'ha ancora visto.
- **Impostazioni del telefono nuovo**: valgono da quando orologio e telefono si sono parlati («Once connected»); una pagina
  salvata **prima**, toccando un'impostazione, manda ancora gli altri campi dai default del telefono (residuo accettato).
- «pick another watchface»: i testi non dicono il limite dei 30 s; «Photo upload tested on Android and iPhone» vale per le
  versioni precedenti (iPhone il 06/09/2026, con la 0.2.0): la 1.1.0 non è mai stata su un telefono
  (→ 25/12/2026, S20: una foto caricata da Android con la 1.1.0 dello store; iPhone no).

---

## Dal 22/11/2026 (S17): la release si costruisce con l'SDK 4.33.1 e si pubblica con `--pbw`

> → **24/12/2026 (S18)**: **storia**, nessuna release è uscita così. **D168** rovescia D162 per le release: dalla 1.1.0 si
> compila con l'**SDK attivo 4.44** e il 4.33.1 è la riserva (D169). Procedura, controllo e ritorno indietro in vigore sono
> nella sezione «Dal 24/12/2026 (S18)» qui sopra; di qui restano validi i fatti sul firmware minimo, su `--pbw` e su D163.
> → **24/12/2026 (S20)**: dal blocco 1 la riserva 4.33.1 non fa più parte del progetto: tolta da `tools/setup-env.sh` e dalla CI (D185), e l'opzione B di D163
> (manifest 2 con `Health`) entra nella 1.2.0: sezione «Dal blocco 1 (S20)».

Dal 21/11/2026 l'ambiente è **pebble-tool 5.2.0 + SDK 4.44 attivo**; il 4.33.1 resta installato (lo installa anche
`tools/setup-env.sh`). Le decisioni D162, D163 e D165 citate qui le ha prese l'orchestratore come scelte prudenti e sono **da
confermare con l'utente**; D162 vale finché l'utente non decide di alzare il firmware minimo.

- **Perché**: senza `--pbw`, `pebble publish` ricompila con l'**SDK attivo** (o con quello di `--sdk`, opzione che c'era
  già nella 5.0.40), quindi oggi con il **4.44**. Il 4.44 timbra il binario **5.110** (il 4.33.1 **5.106**): una build
  4.44 parte solo su **PebbleOS ≥ 4.44.3**, una build 4.33.1 da 4.32.0 a 4.47.2 (regola letta nel sorgente di ogni tag
  e sui firmware pubblicati per PT2 e 2 Duo; in QEMU il 22/11/2026 la build 4.44 è rifiutata da 4.33.2, 4.41.3 e 4.44.2).
- **Che cosa vedrebbe chi ha un firmware più vecchio**: l'app si installa ma non parte, e l'orologio mostra il riquadro
  «This app requires a newer version of the Pebble firmware.». Con l'aggiornamento che arriva dallo store (riprodotto in
  QEMU su 4.44.2) Galleria si chiude subito, dopo circa 30 s compare il riquadro, che non scade e torna 30 s dopo ogni
  Indietro; un riavvio dell'orologio non risolve e nelle prove l'unica uscita è stata scegliere un'altra watchface dal
  menu «Watchfaces» entro i 30 s, o aggiornare il firmware. Né l'app del telefono né lo store
  filtrano per firmware; le app si aggiornano da sole a ogni sync del locker, l'aggiornamento automatico del firmware è
  spento di serie.
- **D162**: le release dello store si compilano con l'SDK **4.33.1** (firmware minimo 4.32, quello che dice già
  `store/description.txt`); il 4.44 è l'SDK di sviluppo, emulatore, test e CI. Il codice deve compilare con tutti e
  due: niente API nuove del 4.44.

I controlli completi (test, asset, testi, login) sono in `LISTING.md` §6 «Prima»; questi sono i passi che cambiano:

```bash
cd ~/ProgettiClaude/Pebble/apps/galleria
pebble clean && pebble build --sdk 4.33.1      # footprint 29.300 / 29.188 B; l'SDK attivo resta il 4.44
python3 ../../tools/pbw_info.py --expect-sdk 5.106 --expect-manifest legacy --max-fw-min 4.32.0 build/galleria.pbw
#   D165: uscita 0 = timbro 5.106 su emery e flint, manifest legacy (assente o 1), firmware minimo 4.32.0; altrimenti NON pubblicare
pebble publish --pbw build/galleria.pbw --non-interactive --no-gif-all-platforms \
  --version X.Y.0 \
  --release-notes "$(cat store/release_notes_X.Y.0.txt)"
pebble clean                                   # via la build 4.33.1: la prossima `pebble build` torna al 4.44
```

- **`--pbw FILE` non c'era nella 5.0.40** (aiuto della 5.2.0: «Publish this already-built PBW instead of building the project.
  Screenshots come only from --screenshots; the emulator isn't run.»): il tool non ricompila e carica proprio il file
  controllato da `pbw_info.py`. **Non l'abbiamo mai eseguito**: è letto nel sorgente e in `pebble publish --help`
  (21–22/11/2026; → 24/12/2026: eseguito per la 1.1.0, record in testa al file). Il tool apre comunque il progetto della cartella corrente (la versione pubblicata si calcola come in §4:
  `--version`, poi `package.json`), quindi si lancia da `apps/galleria`. Le altre opzioni sono quelle di sempre (§4);
  `--no-gif-all-platforms` resta come cintura.
- **`--expect-manifest legacy`**: dal 22/11/2026 `package.json` porta `"manifestVersion": 1` (**D163**, opzione A: app
  «legacy» come la 1.0.0 pubblicata; con il 4.44 e senza quella riga il `.pbw` esce con `manifestVersion: 2`).
  L'**opzione B** — `"manifestVersion": 2` + `"usesPermissions": ["Health"]` (mai `LocalNetwork`, mai `pebble
  convert-manifest`) — è rimandata a una release futura e vuole prima il gate della pagina di configurazione sul
  telefono (Android e iPhone, app ≥ 2.0.0): con la v2 la pagina `data:` riceve CSP / content blocker e non è mai stata
  provata così. → 25/12/2026 (S20): con la 1.2.0 (manifest 2) la pagina si apre e salva su Android; iPhone non provato.
- **Se esce per errore una build 4.44**: la guida dello store (letta il 21/11/2026) dice che ogni release ha nella
  dashboard un interruttore **Publish / Mark Draft** e che lo store offre solo la release pubblicata più recente:
  rimettere in bozza quella sbagliata dovrebbe far tornare la precedente; in alternativa si pubblica subito una release
  nuova costruita con il 4.33.1 (la guida vuole un numero di versione mai usato). Comportamento del server e del
  telefono **dedotto, mai provato**: è un'azione pubblica, solo su decisione dell'utente.

---

## 0. Aggiornare il listing SENZA la dashboard (verificato il 05/09/2026 sera)

La dashboard (Next.js) usa la stessa API del tool con un **cookie di sessione** ricavato dal token del `pebble login`
(`POST /api/auth/firebase/session` con `{"idToken": …}`; il token lo dà `pebble_tool.account.get_account(auth_provider='firebase').get_access_token()`
nel Python del pebble-tool). Con quel cookie l'app accetta **`PATCH /api/dashboard/apps/<id>`** come **form multipart**:
il campo `title` è obbligatorio in ogni PATCH (altrimenti 400 «Title is required»), i campi non inviati restano com'erano
(verificato: visibilità, sorgente, categoria e release intatte). Così il 05/09 alle 23:27 sono state aggiornate dal banco
la **descrizione** (789 caratteri, `--form-string "description=$(cat store/description.txt)"`) e le **icone**
(`-F "iconSmall=@store/icon_80.png;type=image/png" -F "iconLarge=@store/icon_144.png;type=image/png"`: il `pebble publish`
di una watchface le lascia vuote), entrambe verificate poi su `GET /api/v1/apps/id/<id>` (l'API pubblica riflette il cambio
in pochi secondi).

Note: un `PATCH` con `Content-Type: application/json` dà 500 («Content-Type was not one of multipart/form-data…»);
`GET /api/dashboard/apps/<id>` con il solo `Bearer` dà 401 (serve il cookie); `OPTIONS` sull'app elenca
`GET, HEAD, OPTIONS, PATCH, DELETE`. Il cookie e il token sono credenziali: file temporanei fuori dal repo, da cancellare dopo l'uso.

### 0.1 Comando del `PATCH` (nome «Galleria» + descrizione): lanciato per la 0.4.0 il 19/09, per la 1.0.0 il 20/09 e per la 1.1.0 il 24/12/2026

> Scritto in S11 per la 0.3.0, **mai lanciato** (→ lanciato il 19/09/2026 sera, esito sotto); la 0.3.0 non è uscita,
> quindi vale **tale e quale per la 0.4.0** (D126). Il corpo del comando **non cambia di una lettera**: cambiano
> solo il numero della release che gli sta accanto (`pebble publish --version 0.4.0`, `LISTING.md` §6) e il testo
> di `store/description.txt`, che allora diceva «Beta 0.4.0» (dal 20/09/2026 dice «Version 1.0.0», 827 caratteri).
> → **24/12/2026 (S18)**: il file porta il testo della **1.1.0** (→ 24/12/2026 notte, S20: ora ha quello della 1.2.0, `LISTING.md` §2.2) (**887 caratteri**, «Version 1.1.0», «Needs PebbleOS 4.44.3 or
> newer»), **mandato lo stesso giorno** (esito sotto). Dal 24/12/2026 il blocco ha tre accorgimenti — lunghezza controllata
> prima, codici HTTP stampati, token passato a `curl` da stdin — e il punto 4 è il confronto esatto; le due chiamate allo store sono
> quelle di sempre.

**Decisione D42** (`docs/design/galleria-s11-lingue-es-pt.md`): con la **0.4.0** l'app nello store si chiama
**«Galleria»** e non più «Galleria for Pebble». Il nome **non si cambia con `pebble publish`** (→ 24/12/2026, S20: dal pebble-tool 5.5.1 lo fa `pebble app-update --name`, eseguito la prima volta il 24/12/2026 con lo stesso nome) (`--name` vale solo alla
creazione, §9): lo cambia il campo **`title`** di questo `PATCH`, che è **obbligatorio in ogni chiamata** — quindi
**lo stesso comando** rinomina l'app *e* carica la descrizione nuova (`store/description.txt`: 794 caratteri per la 0.4.0, 827 per la 1.0.0, 887 per la 1.1.0, **941 per la 1.2.0, dalla notte del 24/12/2026**).
⚠️ Da qui in poi, ogni `PATCH` futuro deve portare `title=Galleria`: rimettere il vecchio testo rinominerebbe
l'app all'indietro. `store/LISTING.md` §1 (riga «Nome nello store») e §5 (riga 30) sono già allineati al nome nuovo.

**Nota del 19/09/2026**: il **titolo è già online** — l'app nello store si chiama «Galleria» perché l'utente l'ha
rinominata **dalla dashboard**, non con questo comando. Il comando qui sotto resta **identico** (`title` è
obbligatorio in ogni `PATCH`: il valore «Galleria» conferma quello che c'è già) e oggi serve **per la sola
descrizione**, che online è ancora quella vecchia della 0.2.0 (777 caratteri) → **eseguito la sera stessa**:
esito sotto il blocco di comandi.

```bash
cd ~/ProgettiClaude/Pebble/apps/galleria
APP=cdf80cc3bf6745b1a310e4c8                      # id dell'app (stampato dal publish, PUBLISH.md in testa)
API=https://appstore-api.repebble.com
JARDIR=$(mktemp -d); JAR=$JARDIR/cookies.txt      # credenziale: FUORI dal repo, da cancellare dopo l'uso

# 0) lunghezza attesa PRIMA di mandare, senza il newline finale (1.2.0: 973 la variante A, 941 la B; 1.1.0: 887)
python3 -c "print(len(open('store/description.txt').read().rstrip('\n')))"

# 1-2) token Firebase del pebble-tool (serve un `pebble login` gia' fatto) -> cookie di sessione della dashboard (il PATCH con il
#      solo Bearer da' 401); il JSON del token arriva a curl da stdin: non compare fra gli argomenti dei processi
~/.local/share/uv/tools/pebble-tool/bin/python -c "import json; from pebble_tool.account import get_account
print(json.dumps({'idToken': get_account(auth_provider='firebase').get_access_token()}))" \
  | curl -sS -o /dev/null -w 'sessione HTTP %{http_code}\n' -c "$JAR" -X POST "$API/api/auth/firebase/session" \
      -H 'Content-Type: application/json' --data-binary @-          # atteso 200, altrimenti fermarsi

# 3) PATCH multipart: title (obbligatorio: CONFERMA il nome gia' online) + descrizione; il resto non cambia
curl -sS -w '\nPATCH HTTP %{http_code}\n' -b "$JAR" -X PATCH "$API/api/dashboard/apps/$APP" \
  --form-string "title=Galleria" \
  --form-string "description=$(cat store/description.txt)"          # atteso 200

rm -rf "$JARDIR"                                   # via il cookie appena finito

# 4) verifica: il confronto esatto; per la 1.2.0 «Dal blocco 1 (S20)», «Verifiche dopo»; per la 1.1.0 «Dal 24/12/2026 (S18)»
```

⚠️ **Il punto 4 di prima non bastava** (corretto il 24/12/2026): `grep -m2 -E '"(title|description)"'` sulla risposta dell'API prende
**due volte la descrizione e mai il titolo**, e `cut -c1-120` ne mostra solo l'inizio.

✅ **Eseguito il 19/09/2026 sera** dall'orchestratore, su richiesta esplicita dell'utente, **tale e quale** (scritto
in S11 per la 0.3.0 e mai lanciato né allora né in UX-4; **bloccato dal permission mode il 18/09/2026**): sessione
**HTTP 200**, `PATCH` **HTTP 200**; al punto 4 `title` **«Galleria»** (già così dalla mattina: rinominata
dall'utente dalla dashboard) e **descrizione = `store/description.txt`**, **794 caratteri** (per contarla,
`wc -m store/description.txt` = **795** con il newline finale — ricontato il 14/09/2026). Da qui in poi ogni
`PATCH` futuro porta `title=Galleria` (sopra). Il comando non era **legato al gate sul telefono**
(`docs/design/galleria-s13-ux4-gate-telefono.md`, D128), che resta una cosa a parte. Le **icone** non vanno
rimandate (sono gia' online dal 05/09); se servisse rifarle, si aggiungono allo stesso `PATCH`
`-F "iconSmall=@store/icon_80.png;type=image/png"` e `-F "iconLarge=@store/icon_144.png;type=image/png"`. Il
`PATCH` **non pubblica una release**: la **0.4.0** con `store/release_notes_0.4.0.txt` (**696** caratteri, 697 con
il newline) la fa `pebble publish` (`LISTING.md` §6 e §3.0), e i due passi sono indipendenti — si fanno però
**nello stesso giro**, perché è la stessa novità per chi legge la pagina dello store. Il giro si è chiuso il
**19/09/2026**: la release 0.4.0 il 18/09, il `PATCH` della descrizione la sera del 19/09.

✅ **Rilanciato per la 1.0.0 la notte del 20/09/2026** dall'orchestratore, tale e quale, con il `description.txt` della 1.0.0
(scelto dall'utente): sessione HTTP 200, `PATCH` HTTP 200; online **827 caratteri = `store/description.txt`** («Three
layouts», «Version 1.0.0», niente «Beta»), titolo «Galleria» invariato, verificato sull'API pubblica. Record della release in
testa a questo file.

✅ **Rilanciato per la 1.1.0 il 24/12/2026** alle 14:17:50 dall'orchestratore, dopo il publish, con i tre accorgimenti: sessione HTTP
200, `PATCH` HTTP 200; online **887 caratteri = `store/description.txt`** («Version 1.1.0», «Needs PebbleOS 4.44.3 or newer»),
titolo «Galleria» invariato, verificato alle 14:18:03 con il confronto esatto. Record della release in testa a questo file.

→ **24/12/2026 notte (S20)**: per la **1.2.0** questo comando **non è servito**: la descrizione (941 caratteri) è andata con `pebble
app-update` (sezione «Dal blocco 1 (S20)»).
→ **27/12/2026 (S24)**: nemmeno per la **1.4.0**: la descrizione (1.072 caratteri) è andata con `pebble app-update` (sezione «Dal blocco 5 (S24)»).

## 1. Sintesi in cinque righe

1. `pebble publish` **ricostruisce da solo** il progetto, carica `build/galleria.pbw` e — se l'UUID non e' gia' noto
   all'account — **crea la voce dello store** (nome, descrizione, sorgente, icone, screenshot) in una sola chiamata.
2. **`--is-published` non fa niente nella 5.0.40**: il tool manda sempre `isPublished=true` (e `visible=true` alla
   creazione). Dalla CLI **non esiste** una bozza ne' una release unlisted. **[F]** `<PT>/commands/publish.py:548`, `:845-846`.
3. Per la prima pubblicazione servono **obbligatoriamente** `--description` (in `--non-interactive`) e **almeno uno
   screenshot**; il nome file dello screenshot deve **iniziare con il nome della piattaforma**.
4. La cattura automatica di GIF richiede **ffmpeg**, che in questa VM **non c'e'** (`which ffmpeg` → nessun risultato,
   exit 1 **[F]**): quindi **sempre `--no-gif-all-platforms`** e screenshot locali con `--screenshots`.
5. Se si omette `--source`, il tool ci mette **da solo** l'URL del remote git: qui `https://github.com/Rediro-MC/galleria-da-polso`.
   **Decisione U4 presa il 05/09/2026**: il repo viene **reso pubblico** (codice **MIT**, `LICENSE` in radice) e
   l'URL si passa **esplicito** nel comando di creazione (§4; testo intero in `LISTING.md` §6).

---

## 2. Prerequisiti

| # | Prerequisito | Come si verifica / nota |
|---|---|---|
| 1 | Login Firebase del pebble-tool | `pebble login` apre il browser su un callback `http://localhost:60000/` **[F]** `<PT>/firebase_account.py:199-201`; con VM senza browser: `pebble login --no-open-browser` stampa l'URL **[F]** `<PT>/commands/account.py:97-98`. Verifica **senza pubblicare**: `pebble login --status` **[F]** `<PT>/commands/account.py:83`, stampa email, User ID, Developer ID e «Developer link: linked/not linked». |
| 2 | Credenziali salvate | File `~/.local/share/pebble-sdk/firebase_oauth_storage.json` **[F]** `<PT>/firebase_account.py:38` + `<PT>/util/__init__.py:17-29`. **Oggi NON esiste** (`ls` del 05/09/2026 → «No such file or directory») **[F]**: l'account non e' ancora collegato su questa macchina. |
| 3 | Account developer sullo store | Non serve crearlo a mano: se `/api/v1/developer/me` risponde `403 DEVELOPER_NOT_LINKED`, il tool chiama `/api/v1/developer/create` e ricontrolla **[F]** `publish.py:124-136`, `:350-360`. |
| 4 | Progetto pronto | `pebble publish` **ricompila** con `BuildCommand` (equivalente di `pebble build`, `debug=False`) e nasconde l'output: lo mostra **solo se la build fallisce** **[F]** `publish.py:217-235`. Quindi: fare prima il gate (`pebble clean && pebble build`, `make -C test`, `python3 ../../tools/build_config_page.py --check`) e lanciare `publish` **con l'ambiente pulito, senza `GALLERIA_DEFINES`**. → **22/11/2026 (S17)**: la build interna usa l'**SDK attivo** (oggi il 4.44); la release si costruisce invece con `pebble build --sdk 4.33.1` e si passa con `--pbw` (sezione «Dal 22/11/2026 (S17)»). → **24/12/2026 (S18)**: si costruisce con `pebble build`, SDK attivo 4.44 (D168), e si passa sempre con `--pbw` (sezione «Dal 24/12/2026 (S18)»). → **24/12/2026 (S20)**: la riserva 4.33.1 non fa più parte del progetto (D185); per la 1.2.0 si pubblica il file congelato, senza ricompilare (sezione «Dal blocco 1 (S20)»). |
| 5 | `.pbw` atteso | `build/galleria.pbw` (il nome viene dal **basename della cartella del progetto**) **[F]** `publish.py:237-239`. La build S8 in `build_s8/` non c'entra. |
| 6 | Asset dello store | `python3 store/make_assets.py --check` verde **dopo** aver rigenerato gli screenshot con le foto demo nuove (P1/P6). Dimensioni attuali verificate con Pillow **[F]**: `icon_48.png` 48x48 RGB, `icon_80.png` 80x80 RGB, `icon_144.png` 144x144 RGB, `emery_screenshot_1.png` 200x228 RGB, `flint_screenshot_1.png` 144x168 RGB (19/09/2026 sera: `--check` verde con 8 screenshot + 3 icone, elenco in `store/README.md`). |
| 7 | Testi del listing | `store/LISTING.md` (P2), con i file di puro testo **gia' estratti**, cosi' i comandi sono riproducibili e la lunghezza si controlla con `wc -m` **[F]**. → 24/12/2026 (S20): nei file ci sono ora i testi della **1.2.0**, pubblicati il 24/12/2026 (`description.txt` 941 caratteri, variante B; `release_notes_1.2.0.txt` 250; senza il newline). → 27/12/2026 (S24): `description.txt` ha ora il testo della **1.4.0** (1.072 caratteri) e c'è `release_notes_1.4.0.txt` (748), pubblicati lo stesso giorno. **Per la 1.1.0 (24/12/2026)**, pubblicati lo stesso giorno, entrambi ASCII: `store/description.txt` **888 B con il newline finale = 887 caratteri** e `store/release_notes_1.1.0.txt` **658 B = 657 caratteri** (la descrizione supera di 87 gli 800 caratteri chiesti per la 0.4.0 e sta sotto i 1.600 della doc Rebble). Il **20/09/2026**, per la 1.0.0 (testo online fino al 24/12/2026): `store/description.txt` **828 B con il newline finale = 827 caratteri** (testo della 1.0.0 scelto dall'utente, «Version 1.0.0», nessun «Beta»; il tetto degli **800 caratteri** chiesto dall'utente per la 0.4.0 — non i 1.500/1.600 della prima stesura — e' superato di 27; storia 789 → 777 → 794 → 827 in `LISTING.md` §2) e `store/release_notes_1.0.0.txt` **506 B = 505 caratteri**; restano anche `release_notes_0.4.0.txt` (697 B = 696 caratteri), `release_notes_0.2.0.txt` (473 B) e `release_notes_0.1.0.txt` (522 B; fino al 05/09 sera si chiamava `release_notes_1.0.0.txt`: omonimo del file di oggi, altro testo). |

---

## 3. Che cosa fa `pebble publish`, passo per passo **[F]**

Ordine reale delle operazioni in `<PT>/commands/publish.py:110-215`:

1. **Token**: `--firebase-id-token` → variabile `PEBBLE_FIREBASE_ID_TOKEN` → credenziali locali; se manca tutto, errore
   «Not logged in with Firebase. Run 'pebble login' first…» (`:114-122`).
2. **Preflight**: `GET <api-base>/api/v1/developer/me`; se l'account developer non e' collegato lo crea (`:124-136`).
   `--api-base` default `https://appstore-api.repebble.com` (`:26`, `:982-987`).
3. **Build** del progetto (`:138`), poi controllo che `build/galleria.pbw` esista (`:141-142`).
4. **Metadati dal `.pbw`** (`:241-272`): legge `appinfo.json` dentro lo zip →
   `app_uuid` = `uuid`, `version` = `versionLabel`, `platforms` = `targetPlatforms`,
   `app_name` = `longName` (poi `shortName`, poi `displayName`), `app_type` = `watchface` se `watchapp.watchface == true`.
   Verificato sul `.pbw` del 05/09 alle 17:17 (`unzip -p build/galleria.pbw appinfo.json`) **[F]**: `uuid` gia'
   minuscolo, `versionLabel` `1.0.0`, `longName`/`shortName`/`displayName` = **`Galleria`**, `watchapp.watchface` =
   `true`, `targetPlatforms` = `["emery","flint"]`, `companyName` = il nome personale dell'autore di allora.
   ⚠️ **Quel `.pbw` e' superato**: la sera del 05/09 `package.json` e' passato a `"version": "0.1.0"` e `"author":
   "Rediro"` (decisioni U7 e U2), e `appinfo.json` e' **generato** dalla build → dopo `pebble clean && pebble build`
   il `.pbw` avra' `versionLabel` **`0.1.0`** e `companyName` **`Rediro`**: ricontrollarlo con `unzip -p` prima di
   pubblicare. Il `.pbw` pesava **667.686 B** (`ls -l`) e conteneva anche `pebble-js-app.js.map` (209.681 B) **[F]**
   (`unzip -l`): il peso cambia a ogni build, va riletto dopo il gate.
5. **Normalizzazione UUID**: se l'UUID nel `.pbw` avesse maiuscole, il tool crea un `.pbw` temporaneo con l'UUID
   minuscolo (`:274-307`). Il nostro e' gia' minuscolo → nessuna copia.
6. **Versione pubblicata** = `--version` → `package.json`/`versionLabel` (`:149-153`). Dal 05/09/2026 (sera) e'
   **`0.1.0`**: prima release pubblica in **beta** (decisione U7, tag git `v0.1.0-beta`).
7. **Bivio** (`:162-186` vs `:188-207`): se l'UUID compare in `app_lookup.by_app_uuid` dell'account →
   **aggiunta di una release** a un'app esistente; altrimenti → **creazione di una nuova app**.
8. **Upload** in multipart con barra d'attesa, timeout **300 s** (`:571-578`, `:894-902`).
9. **Stampa finale** (`:961-976`): «Visit the dashboard…: https://appstore-api.repebble.com/dashboard» e
   «App page: https://apps.rePebble.com/<appId>», piu' il riepilogo `screenshotResults` (caricati / falliti).

### Campi che il tool manda davvero al server

| Chiamata | Campi form | Riga |
|---|---|---|
| Nuova app — `POST /api/dashboard/apps` | `name`, `type` (`watchface`), `version`, `expectedUuid`, `description`, `source`, `releaseNotes`, `visible="true"`, `isPublished="true"`, (`category` solo se valorizzata), `iconPrompt` **solo per le watchapp senza icone** | `:836-859` |
| File allegati | `pbwFile`, `iconSmall`, `iconLarge`, `screenshots_<piattaforma>` (uno per file) | `:869-892`, `:377-395` |
| Nuova release — `POST /api/dashboard/apps/<id>/releases` | `version`, `releaseNotes`, `isPublished="true"`, `replaceScreenshots`, `pbwFile`, `screenshots_<piattaforma>` | `:544-568` |

---

## 4. I comandi: prima pubblicazione (storico) e variante «nuova release»

> **La prima pubblicazione e' stata fatta il 05/09/2026** (0.1.0, esito in testa a questo file). Il
> comando di **creazione** — con `--name`, `--description`, `--icon-small`/`--icon-large`,
> `--screenshots` e `--source` — non si riusa piu': dalla seconda release in poi quei campi non si
> aggiornano dalla CLI (§9) e si cambiano con il `PATCH` di §0/§0.1. Resta scritto per intero in
> `LISTING.md` §6 (ultimo blocco «storico»), insieme ai prerequisiti e alla tabella dei valori
> U1–U9 che lo riempivano.

Di quella chiamata **vale ancora** questo:

- **`--no-gif-all-platforms` sempre**: la cattura GIF e' accesa per default (`:991-995`) e chiama
  `ffmpeg`, assente in questa VM (`<PT>/commands/screenshot.py:154-160`). Passando `--screenshots` in
  modalita' non interattiva l'emulatore non viene nemmeno toccato (`:451-461`), ma il flag resta la
  cintura di sicurezza per ogni chiamata **senza** `--screenshots`.
- **`--description` e' obbligatoria** con `--non-interactive` finche' l'app non esiste (`:800-804`);
  senza **`--name`** il nome sarebbe `Galleria`, il `longName` del `.pbw` (`:806`, `:814`); **niente
  `--category`** per una watchface (`:777-779` → `:848`, §7); **`--is-published`** e' inerte (§8),
  quindi la variante «pubblica subito» fa la stessa cosa.
- Senza `--non-interactive`, per una **watchface** il tool chiede a video solo *App name*, *Version*,
  *Short description* (obbligatoria), *Source URL* (preimpostato con il remote git) e la sorgente
  degli screenshot: **non** chiede ne' categoria ne' icone (`:732-774`, i due blocchi sono dentro
  `if app_type == "watchapp"`).
- **Omettere `--source` non e' un'opzione**: il tool ci mette da solo il remote git (`:808`, `:817`),
  quindi passarlo esplicito e' la stessa cosa senza sorprese (§6).
- Le tre trappole della chiamata (output della build nascosto, timeout di 300 s, errore 400 sugli
  screenshot che fa ripartire l'upload **senza immagini**) sono in §9.

### Variante «nuova release su app gia' esistente»

> → **22/11/2026 (S17)**: con l'SDK 4.44 attivo il blocco qui sotto pubblicherebbe una build 4.44 (fw ≥ 4.44.3). La
> forma di oggi — `pebble build --sdk 4.33.1`, `tools/pbw_info.py`, `pebble publish --pbw …` — e' nella sezione «Dal
> 22/11/2026 (S17)» in testa al file. → **24/12/2026 (S18)**: dalla 1.1.0 la build 4.44 (fw ≥ 4.44.3) è **voluta** (D168); la
> forma in vigore — `pebble build`, `tools/pbw_info.py --expect-sdk 5.110 …`, `pebble publish --pbw …` — è nella sezione
> «Dal 24/12/2026 (S18)». → **24/12/2026 (S20)**: per la 1.2.0 vale «Dal blocco 1 (S20)»; la riserva 4.33.1 non fa più parte
> del progetto (D185).

Dalla 0.2.0 in poi — quindi anche per la **0.4.0** — il tool riconosce l'app dall'UUID e manda solo
versione, note e `.pbw`; nome, descrizione, icone e sorgente **non** si aggiornano piu' dalla CLI
(§9). Il comando pronto per la 0.4.0, con i controlli da fare prima, e' in `LISTING.md` §6; qui la
forma, con i numeri della 0.2.0 gia' lanciata:

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh
cd ~/ProgettiClaude/Pebble/apps/galleria

pebble login --status
make -C test pagecheck                                # dizionari (build_i18n) + config page inlinata
make -C test                                          # test host + node + Python
pebble clean && pebble build                          # gate emery + flint, senza GALLERIA_DEFINES
unzip -p build/galleria.pbw appinfo.json              # atteso: versionLabel 0.2.0, companyName Rediro
wc -m store/release_notes_0.2.0.txt                   # 473 (con il newline finale), tutto ASCII

pebble publish --non-interactive --no-gif-all-platforms \
  --version 0.2.0 \
  --release-notes "$(cat store/release_notes_0.2.0.txt)"
# screenshot invariati: senza --screenshots non ne carica (allow_skip, publish.py:171 e :450-465)
# per SOSTITUIRE gli screenshot: aggiungere --screenshots ... --replace-screenshots (irreversibile da CLI, :1020-1023)
```

⚠️ **`--version` vale anche qui**, malgrado il testo dell'aiuto («*Override version used when creating a new app*»):
`desired_version` viene calcolato una volta sola — flag, poi `project.version` (cioe' `package.json`), poi la
versione del `.pbw` — e passato **anche** a `_upload_release` per un'app che esiste gia' (`publish.py:149-159`,
`:179`). Passarlo esplicito e' quindi la cintura di sicurezza se `package.json` non fosse ancora allineato; con
`package.json` allineato il risultato e' lo stesso. La riga stampata `Publish Version: …` (`:159`) lo conferma
**prima** dell'invio.

⚠️ **La descrizione non passa dalla CLI** (§9): nella 0.2.0 e' stata caricata a parte (05/09, §0), e per la
**0.4.0** c'e' il `PATCH` di §0.1, che con lo stesso comando rinomina l'app in «Galleria» e manda
`store/description.txt`. I due passi — release e `PATCH` — sono indipendenti ma si fanno **nello stesso giro**
(19/09/2026: nome e descrizione online, il `PATCH` di §0.1 e' stato eseguito la sera).

---

## 5. Icone e screenshot: regole del tool

**Screenshot [F]**

- Il nome del file **deve iniziare con il nome della piattaforma seguito da `_`**: il tool spezza il basename al primo
  underscore e usa la prima parte come piattaforma, costruendo il campo `screenshots_<piattaforma>`
  (`:369-375`, `:377-395`). Un file senza underscore → `ToolError: Could not infer platform from capture filename`.
  I nostri `emery_screenshot_1..5.png` / `flint_screenshot_1..3.png` sono gia' corretti (vedi `store/README.md`).
- Estensione `.gif` → trattato come GIF, tutto il resto → screenshot statico (`:457-458`). Il MIME viene indovinato
  dall'estensione (`.png` → `image/png`, verificato con `mimetypes` **[F]**).
- Il tool **non controlla ne' dimensioni ne' peso**: valida solo che il file esista (`:454-456`).
- Alla **creazione** di una nuova app almeno uno screenshot e' obbligatorio: senza, `ToolError: No screenshots were
  collected. Screenshot upload is required for publish.` (`:420-426`, `:459-464`).
- Nessun flag per il **banner**: dalla CLI non si carica (per una watchface e' comunque facoltativo, vedi §10).
- **Nota del 19/09/2026**: dalla CLI gli screenshot si caricano **solo dentro una release** (§9), ma dalla
  **dashboard** si caricano anche fuori da una release: dei **7 PNG in piu'** preparati la notte del 18/09/2026
  (`store/README.md`), **sei** (emery 2-5 e flint 2-3) li ha caricati **l'utente da li'**, fra il 18/09 e il
  19/09/2026; il **settimo**, `emery_screenshot_6.png` (foto di prova CC-BY-SA-4.0 da uno screenshot S8-stile),
  non e' **mai** stato caricato ed e' stato **tolto dal repo la sera del 19/09/2026**, su decisione dell'utente.
  Oggi `store/` ha **8 screenshot**: **5 emery** (`emery_screenshot_1..5.png`, quelli online) e
  **3 flint** (`flint_screenshot_1..3.png`, **rifatti il 20/09/2026** con tre foto CC0/PD scelte dall'utente —
  `store/README.md` §«Foto degli screenshot flint» — e **da caricare dalla dashboard** al posto dei tre online). Lo store **ri-codifica tutti i PNG in modalita' palette**: gli emery
  (13-18 KB contro i 37-59 KB del repo) hanno pochi pixel diversi (differenza media 0,04-0,14 su 255), i flint del 19/09/2026
  (2,8-3,1 KB contro 4-5,5 KB) restano **pixel-identici**; nessuno e' byte-identico al file del repo.
- **Nota del 27/12/2026 (S24)**: i tre flint rifatti il 20/09/2026 **non** si caricano piu' dalla dashboard: partono con la **1.4.0**, non ancora pubblicata, insieme ai
  cinque emery e a quattro `gabbro_screenshot_1..4.png` (260x260) nuovi: 12 file con `--replace-screenshots` (**D281**, **D282**; sezione «Dal blocco 5 (S24)»). → pubblicata lo stesso
  giorno alle 20:17: i 12 file sono online e verificati (record in testa al file); lo store ha conservato la trasparenza dei gabbro.

**Icone [F]**

- I prompt interattivi dicono **iconSmall 80x80** e **iconLarge 144x144** (`:759-760`) → per `--icon-small` si usa
  **`icon_80.png`**; `icon_48.png` e' la taglia del **vecchio** portale Rebble e resta buona per il listing, le
  anteprime e la procedura Rebble di §10. `store/README.md` (§«Taglia delle icone», righe 42-43 e 65-68) dice gia'
  la stessa cosa: allineato il 05/09/2026.
- In modalita' non interattiva le icone vengono lette dai flag **a prescindere dal tipo di app** (`:819-820`) e
  caricate come `iconSmall`/`iconLarge` se il percorso e' valorizzato (`:871-889`): quindi **una watchface puo'
  mandare le icone**, anche se il flusso interattivo non le chiede.
- La generazione automatica dell'icona via `iconPrompt` riguarda **solo le watchapp** senza icone (`:850-859`):
  Galleria non la subisce.
- **[I]** Non e' scritto da nessuna parte che il server accetti icone per una watchface: se rispondesse 400, il comando
  fallisce **senza creare l'app** (`:933-938`) e basta rilanciarlo togliendo i due flag `--icon-*`.
- **Risposta sul campo (05/09/2026)**: i due flag **sono stati passati** nel comando di creazione
  (`LISTING.md` §6, blocco «storico») e il server **non ha risposto 400** — l'app e' stata creata —,
  ma per una watchface `icon_image`/`list_image` sono rimasti **vuoti** (preambolo e §0): le icone sono
  arrivate online solo con il `PATCH`. L'ipotesi **[I]** qui sopra non si e' verificata.

---

## 6. `--source`: cosa succede se lo si omette

**[F]** In modalita' non interattiva, `source` = `--source` **oppure**, se assente, l'URL del remote git ricavato con
`git config --get remote.origin.url` eseguito nella cartella corrente (`:817`, `:623-650`); il suffisso `.git` viene
tolto e le forme `git@host:path` / `ssh://git@…` sono convertite in `https://…`.

Qui il remote e' `https://github.com/Rediro-MC/galleria-da-polso.git` (comando eseguito **[F]**) → **omettere
`--source` NON significa «nessun sorgente»**: il listing riceverebbe comunque il link al repo.

**Decisione U4 (05/09/2026, sera): il repo viene reso pubblico** con licenza **MIT** (U1, `LICENSE` in radice) → si
passa l'URL **esplicito**, come nel comando di creazione (§4; testo intero in `LISTING.md` §6). Le altre due strade
restano documentate solo per memoria:

1. ~~repo privato~~ → si sarebbe passato **`--source ' '`** (un singolo spazio): e' «vero» per Python, ma `.strip()`
   lo riduce a stringa vuota (`:817` + `:843`) → il campo parte vuoto. **[F]** meccanica letta nel codice e provata
   con `python3`; **[I]** che il server accetti `source` vuoto non e' documentato;
2. sito web / e-mail di supporto: **non esistono flag** nella CLI (§9) → si compilano dalla dashboard.

⚠️ Il link nel listing funziona **solo se il repo e' davvero pubblico** al momento della pubblicazione: controllarlo
prima di lanciare il comando (la visibilita' del repo la cambia l'utente su GitHub, non un comando di questo progetto).

---

## 7. Campi, valori e limiti

| Campo | Da dove viene | Obbligatorio | Limite noto |
|---|---|---|---|
| `name` | `--name`, altrimenti `longName` del `.pbw` (= `Galleria`) | no (default = `longName` del `.pbw`) | **[I]** nessun limite nel sorgente; non documentato |
| `type` | dedotto dal `.pbw`: `watchface` (`watchapp.watchface = true`) | automatico | — |
| `version` | `--version` → `package.json` `0.1.0` | no (default = `versionLabel` del `.pbw`, che dopo la ricompilazione e' `0.1.0`) | formato `major.minor.0` per convenzione del progetto; U7: prima release **beta** |
| `expectedUuid` | `uuid` del `.pbw` = `6f2dd646-a76a-44ff-8719-b012d04c79a4` | automatico | deve essere minuscolo (normalizzato dal tool) |
| `description` | `--description` | **si'** con `--non-interactive` su app nuova | **1600 caratteri** secondo la doc Rebble **[I]** per lo store Core: non c'e' controllo nel tool |
| `releaseNotes` | `--release-notes` (default stringa vuota, `:988`) | no | **[I]** nessun limite noto; 3-5 righe come da spec |
| `source` | `--source` (deciso: `https://github.com/Rediro-MC/galleria-da-polso`) o, se assente, remote git | no | vedi §6 |
| `category` | `--category` (normalizzata) | **no per le watchface** | valori riconosciuti: `daily`, `tools`, `notifications`, `remotes`, `health`, `games`, piu' alias (`tools-utilities`→`tools`, `health-fitness`/`fitness`→`health`, `game`→`games`, `notification`→`notifications`, `remote`→`remotes`) **[F]** `:668-688` |
| `visible` / `isPublished` | costanti `"true"` | — | §8 |
| `iconSmall` / `iconLarge` | `--icon-small` / `--icon-large` | no | 80x80 / 144x144 secondo i prompt **[F]** `:759-760` |
| screenshot | `--screenshots` | **si'** alla creazione | max **5 per piattaforma**, PNG/GIF/GIF animata, **non incorniciati** (doc Rebble) **[I]** per lo store Core |

Sul **valore della categoria per una watchface**: il tool sa leggere l'elenco `category_options.watchface` restituito
da `/api/v1/developer/me` (`:690-702`), ma quel ramo e' irraggiungibile perche' viene chiamato solo per le watchapp
(`:745-746`), e il default per una watchface e' `None` (`:777-779`). **Conclusione [F]: per Galleria non si passa
`--category`.** Se in dashboard risultasse obbligatoria, la si imposta li'.

---

## 8. `--is-published`, bozze e release «unlisted»

**Fatti [F]:**

- L'opzione esiste e la sua guida dice «Create/publish release as visible immediately (default: false)» (`:989-990`).
- Il valore **viene passato alle funzioni ma mai usato** per costruire il corpo della richiesta: e' presente solo nelle
  firme (`:539`, `:832`) e nella ri-chiamata di ripiego (`:610`, `:930`).
- Il corpo inviato contiene **sempre** `"isPublished": "true"` (release, `:548`) e **sempre**
  `"visible": "true", "isPublished": "true"` (creazione, `:845-846`).

**Conseguenza:** con il pebble-tool 5.0.40 **non si puo' pubblicare una bozza ne' una release unlisted dalla CLI**;
la frase di `PIANO-SVILUPPO-PEBBLE.md` §13 («senza `--is-published` la release resta bozza») **e' superata** e va
corretta. Non esiste nessun flag di visibilita' (`--unlisted`, `--private`, `--draft`: assenti da `add_parser`,
`:978-1024`).

**Come ottenere allora il piano U6 (prima release riservata, poi pubblica) [I]:**

1. **Prima scelta** — controllare la dashboard (`https://appstore-api.repebble.com/dashboard`, link stampato dal tool a
   `:964`; il sito developer.repebble.com rimanda a `https://developer.rePebble.com/dashboard`) e vedere se offre una
   visibilita' *unlisted/hidden* come il portale Rebble: in quel caso, pubblicare dalla CLI e **subito dopo** mettere
   l'app in unlisted dalla dashboard. ⚠️ La doc Rebble avverte che «once made public, an app cannot then be made
   private»: se vale anche per lo store Core, **questa strada e' a senso unico**.
2. **Seconda scelta (piu' prudente)** — creare l'app **dalla dashboard web** (dove i campi di visibilita' esistono) e
   usare la CLI solo dopo, per le release successive.
3. **Terza scelta** — accettare che la 0.1.0 sia pubblica dal primo istante e **fare tutta la revisione del listing
   prima** (testi, screenshot, icone, foto demo): e' l'unica opzione totalmente sotto controllo da questa VM.

**Decisione U6 (05/09/2026, sera): la visibilita' si gestisce sul portale developer**, non dalla CLI. In pratica si
segue la prima o la seconda scelta qui sopra a seconda di cosa offre la dashboard quando si pubblica; il comando di
creazione (§4; testo intero in `LISTING.md` §6) resta identico (nessun flag di visibilita' esiste). ⚠️ Resta valido
l'avviso Rebble: «once made public, an app cannot then be made private».

---

## 9. Cosa NON si puo' fare dalla CLI **[F]**

- **Bozza / unlisted / nascondere l'app** (§8) e, in generale, cambiare la visibilita'.
- **Cancellare** un'app o una release; **annullare** una pubblicazione.
- **Modificare il listing di un'app gia' creata**: nome, descrizione, sorgente, icone e categoria vengono inviati
  **solo nella chiamata di creazione** (`:836-859`); la chiamata di release manda soltanto `version`, `releaseNotes`,
  `isPublished`, `replaceScreenshots`, il `.pbw` e gli screenshot (`:544-568`). Tutto il resto si corregge in dashboard.
  → 24/12/2026 (S20): il pebble-tool 5.5.1 ha `pebble app-update` (titolo, descrizione, sito, sorgente, categoria, icone), eseguito
  la prima volta il 24/12/2026 per la descrizione della 1.2.0: sezione «Dal blocco 1 (S20)».
  → 27/12/2026 (S24): non riempie la descrizione di una piattaforma aggiunta dopo la creazione dell'app (D286, record della 1.4.0).
- **Caricare un banner / header image**, un **sito web**, una **e-mail di supporto**, una **companion app**, o
  **tradurre** il listing: nessun flag corrispondente (`:978-1024`).
- **Aggiungere screenshot senza sostituirli** e' il comportamento di default; `--replace-screenshots` sostituisce ed e'
  **irreversibile da CLI** (`:1020-1023`), con conferma interattiva richiesta salvo `--non-interactive` (`:510-528`).
  → 27/12/2026 (S24): usato la prima volta con la 1.4.0, con l'insieme completo dei file (D281): i vecchi sono stati tolti.
- **Scegliere il momento della pubblicazione** rispetto alla build: `publish` **ricompila sempre** (`:138`, `:217-235`).
  → 22/11/2026 (S17): non piu' vero nella 5.2.0, dove `--pbw` carica un `.pbw` gia' costruito (oggi: sezione «Dal
  24/12/2026 (S18)»).

### Trappole da conoscere prima di premere invio

- **Errore sugli screenshot = pubblicazione «monca» silenziosa [F]**: se il server risponde 400 con la parola
  `screenshot` nel messaggio, il tool **ripete l'upload senza screenshot** (`:600-613`, `:918-932`) stampando solo un
  avviso giallo → l'app puo' nascere **senza immagini**. Controllare sempre l'ultima riga «Uploaded screenshots: N»
  (`:968-976`).
- **`DEVELOPER_NOT_LINKED` in fase di upload** → messaggio «Run 'pebble publish' again to auto-create your developer
  account» (`:594-598`): si rilancia lo stesso comando.
- **Timeout 300 s** per creazione e release (`:576`, `:900`); il `.pbw` da caricare pesa 667.686 B **[F]** (05/09, dopo R01).
- **Output della build nascosto** (`:220`): i numeri di «APP MEMORY USAGE» non si vedono: prenderli dal gate P6.
- **Analytics**: ogni comando manda un evento `invoke_command_publish` (`<PT>/commands/base.py:59`).
  → 24/12/2026: nel sorgente 5.2.0 l'evento viene **accodato e non inviato** (`_should_track` risponde sempre `False`).
- **Errore o timeout dopo l'inizio dell'invio** (→ 24/12/2026): prima di rilanciare guardare l'API pubblica (sezione «Dal
  24/12/2026 (S18)», avviso sotto i comandi; con `?nc=<numero>` in coda, per saltare la cache: «Dal blocco 1 (S20)»).
- **[I]** Descrizione con accenti: `requests` invia il multipart in UTF-8, quindi il testo italiano dovrebbe passare
  intero. La regola «solo ASCII» del progetto (F-S8-2) riguarda i log del PKJS, non questo campo.

---

## 10. Procedura Rebble (store secondario, facoltativo)

Fonti web (**[F]** = citazione dalla pagina, **[I]** = interpretazione):

1. Il portale developer e' `https://dev-portal.rebble.io/`: chiede login, tipo di app (**Watchface** / Watch App),
   *Name*, *Category* (Daily, Tools & Utilities, Notifications, Remotes, Health & Fitness, Games), *Description*,
   *Release Notes*, **almeno uno screenshot per piattaforma** supportata (elenco che include **Emery** e **Flint**),
   icone «large e small» per l'app locker, **banner obbligatorio per le app e facoltativo per le watchface**, piu'
   campi facoltativi: *Website URL*, *Source code URL*, visibilita' **public o unlisted/hidden**, permesso timeline,
   «Do not announce release» **[F]** (dev-portal.rebble.io).
2. Vincoli dichiarati nella guida: **descrizione max 1600 caratteri**, **max 5 screenshot per piattaforma** in PNG,
   GIF o GIF animata, gli screenshot del listing **non devono avere cornici** **[F]**
   (developer.rebble.io/guides/appstore-publishing/preparing-a-submission/ e /appstore-assets/).
3. Si carica il `.pbw` come «release» con note facoltative, poi si preme **Publish** (o **Publish Privately** per la
   sola condivisione via link diretto). Attenzione: «once made public, an app cannot then be made private» **[F]**
   (developer.rebble.io/guides/appstore-publishing/publishing-an-app/).
4. Percorso alternativo documentato su `help.rebble.io/appstore-submission/`: compilare il modulo su `rebble.io/submit`,
   generare il *submission bundle* e mandarlo via e-mail a `support@rebble.io`; la pubblicazione «normally happens
   pretty quickly» **[F]**.
5. **[I]** Per Galleria (watchface) servirebbero: `store/icon_48.png` + `store/icon_144.png` (taglie storiche del
   portale Rebble), `store/emery_screenshot_1.png`, `store/flint_screenshot_1.png`, la stessa descrizione ≤ 1600
   caratteri e le stesse release notes. Nessun banner.
6. **Program policies** (valgono per lo store Core, `developer.repebble.com/legal/program-policies/`) **[F]**: nessuna
   revisione preventiva, ma rimozione a posteriori per contenuti illeciti/ingannevoli, violazioni di proprieta'
   intellettuale, pubblicita' che imita l'interfaccia di sistema, raccolta di dati senza consenso, gioco d'azzardo,
   software dannoso; violazioni ripetute → chiusura dell'account. Galleria (foto dell'utente, nessuna rete, nessuna
   pubblicita', font OFL, foto demo CC0) **[I]** non tocca nessuna di queste voci; l'unica cura richiesta e' che
   descrizione e screenshot non promettano cose non verificate (batteria, iPhone, Pebble 2 Duo reale).

> **[I]** Le pagine `developer.repebble.com/guides/appstore-publishing/*` rispondono **404** (verificato **[F]**): la
> versione Core della documentazione non ha piu' quella sezione, quindi i limiti citati (1600 caratteri, 5 screenshot)
> vengono dalla documentazione **Rebble** e sono da considerare **indicativi** per lo store Core, finche' non li
> conferma la dashboard.

---

## 11. Da confermare prima di pubblicare

> Le decisioni **U1–U9** sono state prese dall'utente il **05/09/2026 (sera)**: licenza **MIT**, autore **Rediro**,
> foto demo CC0 confermate, repo **pubblico** per `--source`, SDK **4.33.1**, visibilita' **dal portale**, versione
> **0.1.0 (beta)**. Qui restano solo i punti che dipendono dal server o dall'ambiente.

1. **U6 / visibilita' [presa]**: si gestisce **sul portale** (§8) — resta da vedere sul posto se la dashboard Core
   offre unlisted: in caso contrario vale la terza scelta di §8 (listing rivisto **prima** del publish).
2. **U4 / `--source` [presa]**: repo **pubblico**, URL esplicito nel comando (§6). Da controllare **prima di
   pubblicare** che il repo sia gia' pubblico su GitHub, altrimenti il link del listing da' 404 (fatto: pubblico dal 05/09/2026 sera, prima del `pebble publish`).
3. **U2 / nome autore [presa]**: `package.json` ha ora `"author": "Rediro"` → dopo `pebble clean && pebble build`
   il `.pbw` porta `companyName: Rediro` (da riverificare con `unzip -p build/galleria.pbw appinfo.json`); lo store
   mostra comunque il nome del developer collegato all'account, non questo campo **[I]**.
4. **Limiti reali** di nome/descrizione/note nello store Core: nessun controllo nel tool, quindi si scoprono solo
   provando (o dalla dashboard). Tenere la descrizione **≤ 1600 caratteri** per sicurezza.
5. **[chiuso 05/09/2026]** Icone per una watchface: il comando di creazione **ha passato**
   `--icon-small`/`--icon-large` e il server **non ha risposto 400** (l'app e' stata creata), ma per una
   watchface ha lasciato `icon_image`/`list_image` vuoti: le icone sono arrivate online con il `PATCH` di §0.
   Nessun piano B da tenere pronto (§5).
6. **[chiuso 14/09/2026]** `--is-published` inerte: `PIANO-SVILUPPO-PEBBLE.md` §12 e §13 dicono gia' che
   con il tool 5.0.40 il flag non fa niente e la release nasce **pubblica** (§8).
7. **Versione [decisa, D126 del 14/09/2026]**: si pubblica la **0.4.0** (`package.json` gia' a 0.4.0), non la 0.3.0,
   **mai lanciata**: ne resta solo il testo delle note in `LISTING.md` §3.1 (il file `store/release_notes_0.3.0.txt`
   e' uscito dal repo il 17/09/2026). Conferma finale dell'utente **dopo il gate sul telefono**
   (`docs/design/galleria-s13-ux4-gate-telefono.md`). **[chiuso 18/09/2026]**: la 0.4.0 e' uscita il 18/09/2026
   (in testa al file) senza aspettare il gate; il gate P01-P20 del runbook resta utile a release uscita (19/09/2026).
8. **Firmware minimo [deciso dall'utente il 22/11/2026, D168]**: dalla **1.1.0** è **PebbleOS 4.44.3** (SDK 4.44, timbro 5.110);
   fino alla 1.0.0 era 4.32 (U5, SDK 4.33.1). Rischio nella sezione «Dal 24/12/2026 (S18)»; ritorno indietro in «Dal blocco 1
   (S20)».
9. **Pubblicazione della 1.1.0 [chiuso 24/12/2026]**: pubblicata alle 14:17 su richiesta esplicita dell'utente (record in testa
   al file), senza la prova sul PT2 reale né su un telefono vero, che resta utile a release uscita (→ 25/12/2026: vista
   per pochi minuti su PT2 e Android, record della 1.2.0). Tag `v1.1.0` (su
   `1885716`), commit e push del record: fatti il 24/12/2026, su richiesta dell'utente.
10. **Pubblicazione della 1.2.0 [chiuso 24/12/2026]**: pubblicata alle 23:36 su richiesta esplicita dell'utente (record in testa al
    file), dal commit `7b88741` con la CI verde, senza la prova su Android con «Galleria Test» (D204) e quindi con la variante B della
    descrizione (D197). Prova con l'app dello store: fatta la notte fra il 24 e il 25/12/2026 su Android e Pebble Time 2, superata per ciò
    che è stato visto. Commit e push del record (`16dfa97`) e tag `v1.2.0` (su
    `7b88741`): fatti il 25/12/2026, su richiesta dell'utente. Restano: l'aggiornamento sopra
    un'installazione esistente e le altre cose «NON visto» del record; l'iPhone, non provato; su richiesta dell'utente, la frase
    su Android nella descrizione; `battery_impact`, da rileggere l'11/01/2027.
11. **Pubblicazione della 1.4.0 [chiuso 27/12/2026]**: pubblicata alle 20:17 su richiesta esplicita dell'utente (record in testa al file), da `2e48dc8` con la
    CI verde, senza la prova su orologi o telefoni veri (D279). Restano: la prova dal vivo con l'app dello store, che spetta all'utente; il Round 2, mai
    provato dal vero; il trattino dei passi alle 00:00 (D280); `battery_impact`, da rileggere l'11/01/2027.

---

## 12. Fonti

**Sorgente letto** (pebble-tool 5.0.40, `~/.local/share/uv/tools/pebble-tool/lib/python3.13/site-packages/pebble_tool/`):
`commands/publish.py` (1024 righe, tutto), `commands/screenshot.py:154-160,287-406`, `commands/account.py:1-101`,
`account.py:182-191`, `firebase_account.py:36-48,190-201`, `util/__init__.py:17-29`, `commands/base.py:34-59`,
`sdk/project.py:100-186`, `pebble_tool-5.0.40.dist-info/METADATA`. Riletto sul **5.2.0** il 21–22/11/2026 (S17):
`commands/publish.py` (1.130 righe) e `pebble publish --help`; corrispondenza delle righe in testa al file.

**Comandi eseguiti**: `pebble --version`; `which ffmpeg`; `git config --get remote.origin.url`;
`ls ~/.local/share/pebble-sdk/`; `unzip -l build/galleria.pbw`; `unzip -p build/galleria.pbw appinfo.json`;
`unzip -p build/galleria.pbw emery/manifest.json`; `ls -l store/`; dimensioni PNG via Pillow;
`python3 -c "import mimetypes; …"`.

**Web** (5 settembre 2026): developer.rebble.io/guides/appstore-publishing/preparing-a-submission/ ·
developer.rebble.io/guides/appstore-publishing/publishing-an-app/ ·
developer.rebble.io/guides/appstore-publishing/appstore-assets/ · dev-portal.rebble.io ·
help.rebble.io/appstore-submission/ · developer.repebble.com/legal/ · developer.repebble.com/legal/program-policies/ ·
appstore-api.repebble.com (documentazione API pubblica: nessun endpoint di dashboard documentato).

**Documenti di progetto**: `PIANO-SVILUPPO-PEBBLE.md` §13, `apps/galleria/store/README.md`,
`apps/galleria/README.md` §Licenze e §«Pubblicazione nello store (S9)», `docs/design/galleria-s9-pubblicazione.md`.
