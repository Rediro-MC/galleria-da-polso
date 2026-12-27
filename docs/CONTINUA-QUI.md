# CONTINUA QUI — stato lavori progetto Pebble

> **Aggiornato: 27/12/2026, sera (S24, blocco 5: Galleria 1.4.0 PUBBLICATA nello store alle 20:17, su richiesta dell'utente).** Porta il
> Pebble Round 2, provato solo in emulatore, e l'aspetto dell'ora foto per foto.
> - I blocchi 3 e 4 sono committati (`5d816b3`) e `round2` è unito a `main`; la release è uscita dal commit `2e48dc8`, CI verde, tag `v1.4.0`.
> - Prima del commit, controllo sulle informazioni private: niente di privato fra i file caricati, quattro ritocchi. Rilettura dell'insieme:
>   via libera, nessun rilievo sul codice.
> - File congelato, collaudato in emulatore su PebbleOS 4.44.3 e 4.48.4 e sopra la 1.2.0: nessun difetto dell'app.
> - Publish riuscito al primo lancio, con 12 screenshot (i tre flint del 20/09 e quattro del Round 2). Lo store serve proprio il file congelato.
> - ⚠️ **La prova dal vivo NON è stata fatta** (D279): spetta all'utente, con l'app dello store. Nessun Round 2 vero è mai stato provato.
>
> Decisioni di S24, le prime tre dell'utente, le altre dell'orchestratore, che l'utente può rovesciare:
> - **D278**: commit e push dei blocchi 3 e 4, unione in `main`, release 1.4.0, caricamento degli screenshot flint rifatti il 20/09;
> - **D279**: si pubblica senza la prova sul Pebble Time 2 con «Galleria Test»; si fa dopo, con l'app presa dallo store;
> - **D280**: il trattino al posto dei passi alle 00:00 non si corregge in questa release;
> - **D281**: screenshot dello store con `--replace-screenshots` e l'insieme completo, 12 file (5 emery, 3 flint, 4 gabbro);
> - **D282**: quattro screenshot del Round 2, 260×260 con gli angoli trasparenti, presi dagli scatti di S22;
> - **D283**: descrizione e note di rilascio in inglese, con «tested only in the emulator» per il Round 2;
> - **D284**: si pubblica solo dopo il collaudo in emulatore del file congelato;
> - **D285**: tag `v1.4.0` alla pubblicazione, su `2e48dc8`;
> - **D286**: la descrizione vuota della voce `gabbro` nell'API dello store si lascia com'è: non si vede né nell'app Pebble (letto nel sorgente) né sulla pagina web.
>
> **Prima: 27/12/2026 (S23, blocco 4 del piano S19: la **pagina sul telefono** conosce il Pebble Round 2; due orologi sullo stesso
> telefono; via l'avviso «si avvia lentamente». ✅ al banco, gate verde: test su PC, passi nuovi del collaudo e regressione finale in emulatore.
> Il C dell'orologio non è cambiato.
> ⚠️ **I blocchi 3 e 4 NON sono committati** (D241, dell'utente): stanno solo nell'albero di lavoro del ramo **`round2`**, sopra `453e160`;
> prima di cambiare ramo leggere «Dove sta il lavoro». Vale solo per emulatore e PC: nessun Round 2 vero è mai stato provato (D184, D242, D260).
> **Niente è pubblicato**: nello store c'è la 1.2.0. Uscirà una sola release, la **1.4.0** (D247).
> Prossima cosa: il blocco 5, collaudo finale e release, quando l'utente lo chiede → 27/12/2026 (S24): blocchi 3 e 4 committati, 1.4.0 pubblicata).**
>
> **Prima di S23: 26/12/2026 (S22, blocco 3 del piano S19: l'**ora** dentro il cerchio del Pebble Round 2, nelle tre disposizioni; via la
> conversione dei dati di settembre; prove di robustezza. ✅ al banco: collaudo in emulatore verde sul Round 2 (`s22r2`) e
> regressione verde su Pebble Time 2 e Pebble 2 Duo. ⚠️ **Il lavoro NON è committato** (D241, dell'utente): sta solo nell'albero di lavoro del ramo
> **`round2`**, sopra `453e160`; prima di cambiare ramo leggere «Dove sta il lavoro». Vale solo per l'emulatore: nessun Round 2 vero è mai
> stato provato (D184, D242), e la pagina sul telefono non lo conosce ancora. **Niente è pubblicato**: nello store c'è la 1.2.0.
> Uscirà una sola release, la **1.4.0** (D247): la 1.3.0 non esce da sola.
> Prossima cosa: il blocco 4, la pagina sul telefono, quando l'utente lo chiede → 27/12/2026 (S23): fatto; → (S24): committato e pubblicato).**
>
> **Prima ancora: 26/12/2026 (S21, blocco 2 del piano S19: la **foto** sul Pebble Round 2. ✅ al banco, collaudo in emulatore verde su tutte
> e tre le piattaforme, sul ramo **`round2`**, versione in lavorazione **1.4.0** (D223, dell'utente). Vale solo per l'emulatore:
> nessun Round 2 vero è mai stato provato, l'ora è ancora fuori posto (blocco 3) e la pagina sul telefono non conosce il Round 2 (blocco 4). **Niente è pubblicato**: nello store c'è la 1.2.0, su
> `main` la 1.3.0. Prossima cosa: il blocco 3, l'ora dentro il cerchio, dopo le risposte dell'utente alle domande 9 e 11 → 27/12/2026 (S24): blocchi 3, 4 e 5 fatti, 1.4.0 pubblicata).**
>
> **E prima: 26/12/2026, notte (AF, aspetto dell'ora foto per foto: è la versione **1.3.0** (D222), verde al banco, gate definitivo
> compreso, committata e caricata su GitHub su richiesta dell'utente; **non pubblicata**: online c'è la 1.2.0, senza questa funzione;
> prossimi passi e due domande per l'utente in «Prossimo passo»).**
>
> **Prima di AF: 25/12/2026, notte (S20, blocco 1: Galleria **1.2.0 pubblicata nello store il 24/12 alle 23:36** su richiesta dell'utente (D204), dal commit `7b88741`, e **provata subito dopo, con l'app dello store, sul Pebble Time 2 dell'utente** con un telefono Android: nessun difetto in ciò che si è visto; ciò che non si è visto è in «Cose NON fatte». Record della release e documenti committati e pushati il 25/12/2026, su richiesta dell'utente (`16dfa97`, CI verde); lo stesso giorno, su richiesta dell'utente, tag `v1.2.0` messo su `7b88741`. Prima, la sera del 24/12: S19-piano, piano dei prossimi cinque blocchi, nessun codice; S18 del 22/11 e 24/12/2026: Galleria **1.1.0 PUBBLICATA nello store il 24/12 alle 14:17** su richiesta dell'utente, senza prova su hardware; codice in `27fbced`, CI a due SDK verde al primo giro; dalla 1.1.0 le release si compilano con l'SDK 4.44 e partono solo su PebbleOS ≥ 4.44.3, D168; il 24/12, su richiesta dell'utente, record della release committato e pushato e tag `v1.1.0` messo su `1885716`. Prima: 21–22/11 S17, toolchain migrata a pebble-tool 5.2.0 + SDK 4.44, decisioni D162–D167, committata nello stesso `27fbced`; 21/11 S16-analisi, la fix della issue #2106 verificata su codice, emulatore e PT2 reale con PebbleOS 4.47.2, changelog 4.42 → 4.47.2 letti per Galleria, proposte D155–D161; 18/10 S15-analisi, firmware 4.37 → 4.41.2, fix #2106 in 4.40.0+, proposte D142–D154; 20/09 tre screenshot flint dello store rifatti con foto CC0/PD scelte dall'utente, da caricare dalla dashboard; 1.0.0 pubblicata; F28 = issue #2106).** Questo file dice **dove siamo** e **qual è il passo successivo**, e si legge in un
> minuto. Il dettaglio di ogni sessione (compiti per importanza, numeri, decisioni) sta in
> `apps/galleria/PIANO.md` §8 (stato ed esiti) e §4 (sessione per sessione): qui resta una riga per sessione.

## Dove sta il lavoro: il ramo `main`

- **`main`**: da S24 (27/12/2026) si lavora qui. Ha la **1.4.0**, quella pubblicata: dentro ci sono l'aspetto dell'ora foto per foto (la 1.3.0) e
  tutto il lavoro sul Pebble Round 2 (blocchi 2, 3 e 4). Al momento della release era a **`2e48dc8`**, CI verde (run 52156234759), con il tag `v1.4.0`;
  dopo viene il commit che porta questo record.
- **`round2`**: unito a `main` il 27/12/2026 (D261, D278), senza un commit di unione; al momento della release era allo stesso commit, `2e48dc8`. Non serve più: resta su GitHub finché
  l'utente non decide di cancellarlo.

Storia: dal 26 al 27/12/2026 i blocchi 3 e 4 sono stati solo nell'albero di lavoro di `round2` (D241, dell'utente), con una copia di sicurezza fuori dal
repo (`~/galleria-gate/s23-2026-12-27/copia-albero-round2/`, D274). Sono entrati tutti nel commit `5d816b3`.

**Piattaforme**: emery, flint, gabbro, anche su `main` e nella procedura di release; hello-emery e heapprobe = emery, flint sempre.

## Stato corrente

- **27/12/2026 — S24, blocco 5: release 1.4.0 ✅ PUBBLICATA nello store alle 20:17** (API `published_date` 2026-12-27T19:17:54 UTC). L'utente:
  «Procediamo con rilascio e commit su github. Prima controlla che non ci siano info private che verrebbero caricate per sbaglio. […] Carica anche le
  ultime foto sullo store che avevamo cambiato ma mai caricato sullo store» (**D278**).
  - **Che cosa porta** a chi ha la 1.2.0: il Pebble Round 2 (provato solo in emulatore), l'aspetto dell'ora foto per foto, due orologi sullo stesso
    telefono, l'Aiuto nuovo senza l'avviso di avvio lento. Firmware minimo **PebbleOS 4.44.3**, come prima; un solo permesso, `Health`.
  - **I sorgenti non sono cambiati** rispetto alla fine di S23: nessuna riga di C, di PKJS o di pagina scritta in questa sessione.

  **Che cosa è stato fatto, nell'ordine**:
  1. **controllo sulle informazioni private**, prima del commit, su tutti i file da caricare: ricerche con metodi diversi (segreti, identità, immagini, dati
     incorporati, lettura riga per riga), poi verificatori e un critico. Niente di privato; quattro ritocchi: `README.md`, `tools/gate/README.md`,
     `.gitignore`, `apps/galleria/PIANO.md`;
  2. **commit dei blocchi 3 e 4**, `5d816b3` (124 file), push di `round2`, CI verde (run 52154662043); **unione in `main`** (D261), senza commit di unione;
  3. **rilettura dell'insieme** con cinque lenti (orologio e telefono che si aggiornano, pacchetto, ritorno alla 1.2.0, Round 2 vero): **via
     libera**, nessun rilievo sul codice; 8 medi o bassi su documenti e procedura;
  4. **file congelato** (D192): build pulita da `5d816b3`, 1.441.114 B, SHA-256 `9e81acb361b9ba09a4f1975b8a1c6f8be2ec37024aab84dec52d8bd6d70823f3`,
     in `~/galleria-gate/s24-2026-12-27/release/galleria_1.4.0_candidato.pbw`;
  5. **preparazione**: quattro screenshot del Round 2 (D282), `store/make_assets.py` esteso, `store/verifica_screenshot.py` nuovo, testi (D283), procedura in
     `store/PUBLISH.md`, regole dei tre `CLAUDE.md` per rami e piattaforme. Commit `2e48dc8`, push di `main` e `round2`, CI verde (run 52156234759);
  6. **collaudo in emulatore** del file congelato (D284), qui sotto;
  7. **publish** dalle 20:17:51 alle 20:18:03, un solo lancio, uscita 0, «Uploaded screenshots: 12»; poi la descrizione (1.072 caratteri);
  8. **verifiche** sullo store, qui sotto, e **tag `v1.4.0`** su `2e48dc8`, inviato alle 20:20 (D285).

  **Numeri**: quelli di S22 e S23. Statico **30.880 / 30.768 / 30.688 B** (emery / flint / gabbro), risorse 176.668 / 50.596 / 189.628 B, heap libero dopo il
  primo disegno **40.340 / 23.060 / 43.404 B**.
  **Prove**:
  - `make -C test` uscita 0 in 151 s, due volte (prima del commit e su `2e48dc8`);
  - il file congelato ha lo stesso codice della build finale di S23: cambiano solo timbri orari, il CRC che ne deriva e l'ordine delle due `capabilities`.
    `elf_equiv.py` contro `rif-s22`: `ESITO: IDENTICI su emery, flint`;
  - emulatore dell'SDK (4.44.3): avvio pulito sulle tre piattaforme;
  - **PebbleOS 4.48.4**, uscito il 26/12/2026: su flint e gabbro avvio pulito e sync di 2 foto su 2; per gabbro anche il passo `R6` di
    `gate_round.sh` (corsa `s24r6`, build di prova dagli stessi sorgenti), `ESITO: 0 problemi` in 387 s;
  - **aggiornamento sopra la 1.2.0**, emery su 4.48.4, con i due file congelati veri: foto e impostazioni restano, nessuna foto rimandata, scatti prima e dopo identici al
    pixel; poi una foto nuova e un aspetto proprio arrivano.

  **Verifiche sullo store**: 12 screenshot «ok» su 12, i tre flint sono quelli nuovi, gli angoli del Round 2 sono trasparenti; il file servito è
  identico a quello congelato (stesso SHA-256); confronto sull'API pubblica 22 voci su 23. L'unica diversa è la descrizione della sola voce `gabbro`, vuota:
  la descrizione generale c'è e la pagina web la mostra. Si lascia così (**D286**).

  **Che cosa NON è stato fatto**:
  - **nessuna prova su orologi o telefoni veri prima del publish** (D279, dell'utente; l'orchestratore aveva consigliato di provare prima). La prima prova
    dal vivo la fa l'utente con l'app dello store: esito non noto quando si scrive questo record;
  - **nessun Round 2 vero** è mai stato provato (D184, D242, D260); lo store lo dichiara;
  - il trattino al posto dei passi alle 00:00 resta (D273, **D280**);
  - non rifatta la regressione completa in emulatore: vale quella finale di S23, sugli stessi sorgenti;
  - con il file congelato non provati: pagina delle impostazioni, Quick View, scossa, 12 ore, album da 12 foto, aggiornamento dalla 1.2.0 su flint.

  **Decisioni**: D278–D280 dell'utente, **D281–D286 dell'orchestratore**. **Modelli** secondo D172: Fable ha orchestrato (decisioni, contratto dei comandi, triage,
  scatti, commit, file congelato, publish e verifiche), Opus ha fatto il resto (controllo delle informazioni private, rilettura, testi, preparazione, collaudo). Nessuna riga di C scritta.
  **Dove sta**: record della release in testa a `apps/galleria/store/PUBLISH.md`; specifica `docs/design/galleria-s24-release-140.md`; fuori dal repo, scheda
  dei fatti e rapporti in `~/galleria-gate/s24-2026-12-27/`, corsa `s24r6` in `~/galleria-gate/gate/`.
- **27/12/2026 — S23, blocco 4: la pagina sul telefono per il Pebble Round 2, e due orologi sullo stesso telefono ✅ al banco, gate verde; ramo
  `round2`, versione 1.4.0 in lavorazione, NON committata (D241) e NON pubblicata.** L'utente: «procedi con blocco 4», con le risposte ai dubbi lasciati da S22 (**D260–D262**).
  - **Che cosa si vede** con un Round 2 collegato, solo in emulatore e nel browser del PC: la foto si ritaglia in un quadrato con il cerchio
    disegnato sopra, l'anteprima è rotonda con l'ora al posto giusto, le miniature sono tonde, e la foto aggiunta dalla pagina **arriva all'orologio**.
    Prima non arrivava.
  - **Due orologi sullo stesso telefono** (D243): ogni foto vale per l'orologio con cui è stata aggiunta. Tolta dalla pagina, sparisce dal suo orologio
    alla prima occasione, anche se in quel momento è collegato l'altro. Le foto di un altro orologio stanno in fondo all'elenco, spente, con
    scritto «solo per Time 2 / Duo / Round 2». L'album sul telefono resta uno, con un campo nuovo, `due`. **I 12 posti e le
    impostazioni generali sono in comune** fra gli orologi.
  - **Via l'avviso «si avvia lentamente»** (D244). L'Aiuto ha il pulsante «Qualcosa non va?», una riga sul trattino al posto dei passi e la procedura
    «rimuovi e reinstalla» in una frase, che ora avverte: così si possono perdere le foto aggiunte nella pagina.
  - **Pebble Time 2 e Pebble 2 Duo**: sull'orologio non cambia niente. Sul telefono cambiano l'Aiuto, il modo di mostrare le foto di un altro
    orologio e il campo `due`; chi ha un orologio solo vede il telefono comportarsi come con la 1.3.0. Per il Duo «Aggiungi foto» si spegne 1 KB prima.
  - **Non cambiano**: il C dell'orologio (nessuna riga di `src/c`), protocollo, 18 messageKeys, record da 234 B, 12 foto, risorse. `OPEN_MS` resta nel
    protocollo, anche se l'avviso non c'è più.

  **Numeri**: pagina **93.085 B** su 98.304 (erano 90.798); **148 chiavi** (erano 149); foto del Round 2 40.680 B; URL ad album vuoto con l'orologio
  già visto **212.275 / 188.608 / 212.276** caratteri (emery / flint / gabbro). Statico **30.880 / 30.768 / 30.688 B** e risorse
  176.668 / 50.596 / 189.628 B, come in S22. Anche l'heap è quello di S22. Time 2 e Duo: 44 log su 45 identici a `s22a` (diverso solo
  `lk_p3_flint`, +468 B: la prima foto dipende dalla mezz'ora del PC, caso già noto); gabbro: 43.404 B al primo disegno e 37.860 B in «Ora grande» con Francois One; soglie D220 e D235 rispettate.
  **Prove su PC**:
  - `make -C test` uscita 0 in 184 s, build verde sulle tre piattaforme, `csptest` verde anche per gabbro. `elf_equiv.py`: emery e flint
    **identici** a `rif-s22`; codice di gabbro uguale a quello di inizio blocco;
  - foto del Round 2: file della pagina uguale al byte a quello di `photo_prep.py` in 120 combinazioni su 120;
  - anteprima uguale **pixel per pixel** al C vero in 107.040 disegni e a 140 scatti dell'emulatore di S22. Un controllo nuovo
    (`previewtest`) lo ripete su un campione a ogni `make -C test`;
  - due orologi: vite a caso con tre orologi, 0 finite male (il codice della 1.3.0 ne sbaglia 595 su 600). Un orologio solo: zero scarti dalla
    1.3.0. Ritorno alla 1.2.0 e alla 1.3.0 e di nuovo avanti: nessuna foto di Time 2 o Duo persa;
  - revisione con nove lenti e i loro verificatori: nessun rilievo alto, 2 medi e 26 bassi. Corretti i medi e 13 bassi; gli altri dichiarati o respinti.

  **Prove in emulatore** (PebbleOS 4.44.3), nessun difetto dell'app:
  - `gate_round.sh s23p`, passi `P1`–`P5`: dalla pagina vera al Round 2, fino a 12 foto. **`ESITO: 0 problemi`** in 218 s;
  - `gate_round.sh s23d`, passi `D0`–`D8`: un telefono, un Time 2 e un Round 2, partendo dalla 1.2.0. **`ESITO: 0 problemi`** in 280 s;
  - `gate_flows.sh s23ff F4 F6 F6.flint`: la pagina vera sul Time 2 e, per la prima volta, sul 2 Duo. **`ESITO: 0 passi falliti`** in 140 s;
  - `gate_flows.sh s23f1`, gli altri flussi del telefono finto: **`ESITO: 0 passi falliti`** in 904 s. Confronto con `s22f`, fatto con la
    corsa completa `gate_flows.sh s23f`, 33 righe come `s22f`: cambiano solo la misura del JavaScript (412.646 → 426.928 B), la lunghezza dello
    stato della pagina in F6 (87.582 → 88.732 caratteri) e i tempi di F8;
  - regressione finale sui sorgenti definitivi: **verde**. `gate_round.sh s23r` **`ESITO: 0 problemi`** in 2.624 s (contro `s22r3` 950 scatti su 953
    identici; i tre diversi mostrano solo un minuto diverso sull'orologio); `gate_core.sh s23a` (tutti i passi tranne `tests`) **`ESITO: 0 problemi`** in
    3.515 s (119 scatti su 119 identici a `s22a`); `gate_flows.sh s23f` **`ESITO: 0 passi falliti`** in 866 s; i passi nuovi rifatti sui sorgenti
    definitivi (`s23p2`, `s23d2`, `s23ff2`) verdi.

  **CI rifatta in locale**, su una copia pulita dei soli file che un commit porterebbe: verde (test in 188 s; build, «Timbro» e permessi delle tre app;
  le tre build di prova). Saltati i due scatti in emulatore, che in CI non fanno fallire.

  **Trovato un difetto vecchio, non corretto** (D273): alle 00:00 al posto dei passi c'è «-» fino alle 00:01. Visto in emulatore sul Time 2; dal
  codice vale per tutti e tre gli orologi, anche con la 1.2.0 dello store.
  **Non provato**: un Round 2 vero, un telefono vero, la pagina in una WebView vera di Android o iPhone («Cose NON fatte»).
  **Decisioni**: D243, D244 e D260–D262 sono dell'utente; **D263–D277 sono dell'orchestratore** e l'utente le può rovesciare. **Modelli** secondo D172:
  Fable ha orchestrato (specifica, triage, scatti, `test/Makefile`), Opus ha fatto il resto; nessuna riga di C scritta. Chi ha fatto che
  cosa: `apps/galleria/PIANO.md` §4 «S23». Scatti: `s23_*` in `docs/design/galleria/`. Specifica: `docs/design/galleria-s23-round2-pagina.md`.
  Rapporti, fuori dal repo: `~/galleria-gate/s23-2026-12-27/`; corse del collaudo in `~/galleria-gate/gate/`.
  → 27/12/2026 (S24): committata in `5d816b3` e uscita con la **1.4.0** (voce sopra).
- **26/12/2026 — S22, blocco 3: l'ora dentro il cerchio del Pebble Round 2 ✅ al banco, gate verde; ramo `round2`, versione 1.4.0 in lavorazione, NON
  committata (D241) e NON pubblicata.** L'utente: «procediamo con blocco 3», con le risposte alle domande rimaste aperte (**D238–D247**).
  - **Che cosa si vede**, solo in emulatore (`gabbro`): «Ora in alto», «Ora grande» e «Ora in basso» stanno nel cerchio, a 12 e 24 ore, con
    ogni font, con la Quick View e con il testo grande. Tutto ciò che si disegna sopra la foto resta ad almeno 6 px dal bordo (D252). **La
    pagina sul telefono non cambia**: non conosce il Round 2, e le foto aggiunte da lì non gli arrivano. È il blocco 4.
  - **Che cosa c'è di nuovo**: il codice rotondo dell'ora in un file a parte, `src/c/ui_time_rnd.h`; il primo test su PC di `ui_time.c`
    (`test/test_ui_time.c`, 474.939 disegni sul Round 2); passi nuovi in `tools/gate/gate_round.sh`; build di prova per la geometria e
    per la robustezza (`gal_chk.h`: segnala i puntatori nulli e fa fallire a comando le creazioni).
  - **Tolta la conversione dei dati di settembre** (D239), per tutti gli orologi: un file di allora vale come un file vuoto (D255).
    Nessuna versione pubblicata lo ha mai scritto, quindi chi usa l'app dello store non perde niente.
  - **Cambio di fuso**: non cambia nulla (D240). Dopo un salto di ore intere l'ora si corregge al minuto successivo.
  - **Pebble Time 2 e Pebble 2 Duo**: rispetto alla 1.3.0 cambia solo il codice dei dati salvati (`storage`), per la conversione tolta. Il
    codice rotondo non tocca i loro binari (lo dice `elf_equiv.py` contro il riferimento nuovo `rif-s22`, D250).
  - **Non cambiano**: protocollo, 18 messageKeys, record da 234 B, 12 foto, aspetti per foto, PKJS, pagina, risorse.

  **Numeri** (build pulita): statico **30.880 / 30.768 B** (−632 sulla 1.3.0) e **30.688 B** su gabbro (−404 su S21); heap libero dopo il primo
  disegno 40.340 / 23.060 B, e su gabbro 43.404 B in «Ora in alto» (37.860 in «Ora grande» con il font peggiore; 28.276 nel caso più basso, dopo una foto con un'altra disposizione e con la Quick View aperta). Soglie invariate e rispettate
  (D220; D235, confermata da D256).
  **Prove**:
  - Time 2 e 2 Duo: `gate_core.sh s22a` (tutti i passi tranne `tests`), **`ESITO: 0 problemi`** in 3.612 s; 119 scatti su 119 identici al
    pixel a quelli di S21, heap più alto di 632 B in tutti i 45 log (tre di 640). Flussi del telefono finto: `gate_flows.sh s22f`,
    **`ESITO: 0 passi falliti`** in 874 s;
  - Round 2: `gate_round.sh s22r2`, tutti i passi tranne `RB`, **`ESITO: 0 problemi`** in 2.593 s (43 min 13 s). 1.018 disegni giudicati, nessuno
    fuori margine: 6 px solo nel contatore di sync di «Ora grande», almeno 8 per cifre e riga info. Posizioni uguali a quelle calcolate su PC in
    385 blocchi su 385. Sync di 12 foto, riavvio e PebbleOS 4.48.3 a posto. Corretti cinque difetti degli script del collaudo, nessuno del C.
    Rifatta con lo script definitivo, dopo il riparo contro il limite dell'emulatore: `gate_round.sh s22r3`, **`ESITO: 0 problemi`** in
    2.634 s; scatti uguali al pixel a `s22r2`, 29 su 29 e 158 su 160 (i due diversi sono spiegati nella specifica §10.1);
  - robustezza in emulatore, tre piattaforme: `s22b`, 60 corse, e `s22b2`, 72 con le chiamate di I/O negate: 0 problemi, nessun «App fault»;
  - test host: `make -C test` uscita 0 in 159 s, 29 bersagli C; CI rifatta in locale: verde;
  - robustezza su PC: 26.454 corse con creazioni o chiamate negate, 0 guasti;
  - revisione del C con sei lenti e due scettici: 20 rilievi, nessuno alto; un solo difetto vero, corretto (il contatore di sync di «Ora
    grande» arrivava a 5 px dal bordo).

  **Non provato**: un Round 2 vero; un file dei dati di settembre in emulatore o su un orologio (solo nei test host); alcuni casi in emulatore
  («Cose NON fatte»). **Decisioni**: D238–D247 sono dell'utente; **D248–D259 sono dell'orchestratore** e l'utente le può rovesciare. Alcune letture delle risposte sono da confermare
  («Prossimo passo»). **Modelli** secondo D172: Fable orchestra e ha scritto tutto il C dell'orologio, Opus il resto.
  Chi ha fatto che cosa, con numeri e tempi: tabella in `apps/galleria/PIANO.md` §4 «S22». Scatti: `s22_gabbro_*` in `docs/design/galleria/`.
  Specifica: `docs/design/galleria-s22-round2-ora.md`; dettaglio in `apps/galleria/PIANO.md` §4 «S22». Rapporti, fuori dal repo:
  `~/galleria-gate/s22-2026-12-26/`; corse del collaudo in `~/galleria-gate/gate/`.
  → 27/12/2026 (S23): la pagina ora conosce il Round 2 (voce sopra); le letture da confermare sono chiuse (D260–D262).
  → 27/12/2026 (S24): committata in `5d816b3` e uscita con la **1.4.0** (voce in testa).
- **26/12/2026 — S21, blocco 2: la foto sul Pebble Round 2 ✅ al banco, gate verde; ramo `round2`, versione 1.4.0 in lavorazione, NON
  pubblicata.** L'utente: «Procediamo con blocco 2 (interfaccia per Round 2, ecc.). questa sarà versione 1.4.0. […] Una volta finito
  carichiamo su github» (**D223**).
  - **Che cosa si vede**, solo in emulatore (`gabbro`, 260×260 rotondo): la foto riempie il cerchio, arriva dal telefono finto e
    sopravvive al riavvio. **L'ora è ancora dove sta sul Time 2, quindi fuori posto**: è il blocco 3. **La pagina sul telefono non
    cambia**: con un Round 2 si apre come per il Time 2 e le foto aggiunte da lì non arrivano all'orologio. È il blocco 4.
  - **Che cosa c'è di nuovo**: il formato di foto 3, «raw6r» (solo le colonne dentro il cerchio, **40.680 B** a foto), su orologio,
    telefono e strumenti; due foto di esempio rotonde; 12 foto come sugli altri (D225); un collaudo per il rotondo,
    `tools/gate/gate_round.sh`. Protocollo, 18 messageKeys, dati salvati e aspetti per foto non cambiano.
  - **Sull'orologio, Pebble Time 2 e Pebble 2 Duo non cambiano**: codice macchina e risorse identici alla 1.3.0 (lo dice
    `tools/gate/elf_equiv.py`). Sul telefono l'elenco dei formati è nuovo, ma con i loro due formati si comporta come prima.

  **Numeri di gabbro**: statico **31.092 B**, risorse **189.628 B** su 262.144, heap libero dopo il primo render **42.996 B** (disposizione
  di serie) e **37.412 B** in «Ora grande» con il font peggiore; il minimo, riportato alla build pulita, è 27.872 B (dopo una foto
  con un'altra disposizione, con la Quick View aperta); soglie in D235. emery e flint: 31.512 / 31.400 B, come la 1.3.0.
  **Prove**: `make -C test` verde (104 s a macchina scarica); revisione del C con cinque lenti e due scettici, nessun difetto di
  sostanza. Collaudo in emulatore:
  - Round 2: `gate_round.sh s21r`, **`ESITO: 0 problemi`** sui sette passi in 1.244 s (20 min 44 s). Arrivate 12 foto su 12 dal telefono
    finto e 4 sostituzioni (compattazione del file vista alla terza); dopo il riavvio 12 foto rilette; heap sopra le soglie D235. Su PebbleOS
    4.48.3 provate solo le foto di esempio, non la sync né il riavvio;
  - Time 2 e 2 Duo: `gate_core.sh s21a all` **`ESITO: 0 problemi`** in 3.627 s, `gate_flows.sh s21f` **`ESITO: 0 passi falliti`** in 864 s. Contro la 1.3.0
    119 scatti su 119 identici al pixel, heap diverso solo nei due log tollerati (`lk_p2_emery` e `lk_p3_flint`: dipendono
    dalla mezz'ora del PC); nei flussi cambia solo la misura del JavaScript.

  **Non provato**: un Round 2 vero (l'utente non lo ha, D184), quindi tempi di disegno, resa dello schermo, leggibilità al bordo, tempi di
  sync e consumo. **Decisioni**: D223 è dell'utente; **D224–D237 sono dell'orchestratore** e l'utente le può rovesciare. **Commit e push** del
  solo ramo (scelta dell'orchestratore, D224) a blocco finito, come chiesto dall'utente (D223). **CI**: provata in locale, in copia pulita, è verde (test host in
  ambiente povero, anche con Python 3.13; build e controlli del pacchetto per le tre app). **Su GitHub**: commit `d560633` sul ramo `round2`, caricato su GitHub il 26/12/2026; **CI verde** (run 51953981502, 4 job su 4: anche i test con AddressSanitizer e lo scatto di gabbro, mai visti prima sui runner di GitHub).
  Nessun tag, nessuna pubblicazione.
  Modelli secondo D172: Fable orchestra e ha scritto tutto il C dell'orologio, Opus il resto.
  Specifica: `docs/design/galleria-s21-round2.md`; dettaglio in `apps/galleria/PIANO.md` §4 «S21» e §7.1. Rapporti, fuori dal repo:
  `~/galleria-gate/s21-2026-12-26/`; corse del collaudo in `~/galleria-gate/gate/`.
  → 26/12/2026 (S22): l'ora è nel cerchio (voce sopra); emery e flint non sono più identici alla 1.3.0, per la conversione tolta (D239).
  → 27/12/2026 (S23): le foto aggiunte dalla pagina arrivano al Round 2 (voce S23 in testa).
  → 27/12/2026 (S24): uscita con la **1.4.0** (voce in testa).
- **26/12/2026 — la 1.3.0 è su GitHub, NON pubblicata.** Su richiesta dell'utente («carica e commita su github come 1.3.0», **D222**):
  `package.json` 1.3.0, documenti allineati, due commit su `main`: prima gli otto documenti rimasti indietro sul record della 1.2.0
  (`3ba6b85`), poi la funzione AF. La build 1.3.0 ha codice, risorse e JavaScript **identici** a quelli provati dal gate `af2a`/`af2f`:
  nell'intestazione cambiano solo versione, CRC, data e identificativo di build. Corsa breve del gate sulla 1.3.0 (`af3a`): 0 problemi, scatti e heap
  uguali. Nello store non cambia nulla e il tag `v1.3.0` si mette alla pubblicazione. Questo passaggio l'ha fatto Opus, modello scelto
  dall'utente per questa parte della sessione; nessuna riga di C toccata.
  → 26/12/2026 (S22): la 1.3.0 non esce da sola, il suo contenuto esce con la **1.4.0** (D247, dell'utente).
  → 27/12/2026 (S24): uscito con la 1.4.0, pubblicata alle 20:17. Il tag `v1.3.0` non c'è: la 1.3.0 da sola non è mai uscita.
- **25/12/2026 sera — AF, aspetto dell'ora foto per foto: costruita e verde al banco, gate definitivo compreso; NON
  pubblicata.** L'utente aveva l'impressione che si fosse persa la scelta di disposizione, font, stile e colore foto per foto. **Non è una
  regressione**: non è mai esistita, in nessuna revisione né versione pubblicata. È stata costruita come funzione nuova:
  - **pagina**: in «Aspetto dell'ora» la riga «**Vale per**»: tutte le foto o una sola. Ogni foto può avere le sue Disposizione, Font,
    Stile cifre e Colore dell'ora; una voce non scelta resta «come le altre». Il resto (bordo di contrasto, formato dell'ora, lingua,
    cambio foto) vale sempre per tutte;
  - **orologio e telefono**: una parola di 16 bit per foto nel record di sempre (234 B), 18ª messageKey `LOOKS`, messaggio nuovo
    `ALBUM_LOOKS` (MSG 13): cambiare l'aspetto non rimanda la foto. Senza scelte per foto il record resta quello della 1.2.0. Tornando
    alla 1.2.0 con almeno un aspetto nel file, gli aspetti si perdono e tornano solo le foto che ha il telefono (D207); senza aspetti
    non cambia niente.

  **Numeri**: statico **31.512 / 31.400 B** (+1.560), risorse invariate, heap in «Ora in alto» 39.708 / 22.428 B (circa 1.600 in meno;
  corsa `af2a`), soglie nuove **D220**, tutte rispettate, al posto di D200, 149 chiavi, pagina **90.798 B**, URL ad album
  vuoto 207.624 / 183.957 caratteri.
  **Prove**: `make -C test`, `csptest` e build verdi; **gate definitivo verde** sui sorgenti di oggi (`af2a`: 0 problemi in 3.586 s, 72
  scatti su 72 uguali alla 1.2.0, 34 con aspetti misti su 34 a 0 pixel dal riferimento; `af2f`: 0 passi falliti in 863 s, aggiornamento
  sopra la 1.2.0 e ritorno compresi). La prima corsa (`af1a`/`af1f`), sui sorgenti delle 19:59, era già verde.
  **Mai provata** su un orologio o un telefono vero. Decisioni **D205–D221**, dell'orchestratore: l'utente può rovesciarle (D222 è sua). Modelli secondo
  D172: Fable orchestra e ha scritto tutto il C, Opus il resto. Specifica: `docs/design/galleria-af-aspetto-per-foto.md`; dettaglio in
  `apps/galleria/PIANO.md` §4 «AF» e §8. Rapporti e scatti, fuori dal repo: `~/galleria-gate/aspetto-foto-2026-12-25/` e
  `~/galleria-gate/gate/af2a`, `af2f` (prima corsa: `af1a`, `af1f`).
- **25/12/2026 notte — S20, prova con l'app dello store ✅, senza difetti in ciò che si è visto** (dalle 23:59 alle 00:12, su richiesta dell'utente:
  «facciamo test su mio pebble»). Pebble Time 2 dell'utente con **PebbleOS 4.48.3**, telefono Android. Dal computer non è stato
  installato niente (D204): Claude ha solo letto il log e fatto scatti, che restano nell'archivio locale.
  - **1.1.0 dello store**, la prima volta che gira su un orologio vero: album vuoto, pagina aperta, una foto arrivata in 1.552 ms.
  - Poi l'utente ha **disinstallato e reinstallato** l'app dallo store (due volte): dopo la seconda la scheda dice **1.2.0**. Ogni volta
    si riparte da zero, con album vuoto e impostazioni di serie, senza errori.
  - **1.2.0 dello store**: avvio con **41.300 B** liberi, come in emulatore; un numero di passi, non «-» (il permesso `Health` funziona);
    data «Ven 25 Dic» con il pack italiano vero (`mon=t`, D173); la **pagina delle impostazioni si apre anche con il manifest 2**; una
    foto in 9 messaggi e 1.719 ms; «Ora in basso» applicata subito, senza riavvio. Nella scheda dell'app l'utente ha letto
    l'autorizzazione ai dati sulla salute, concessa, e non più la dicitura «legacy».
  - **Non visto**: l'aggiornamento sopra un'installazione esistente (l'utente ha reinstallato), il permesso negato e ridato, più di una
    foto, Quick View, «Ora grande», Pebble 2 Duo, iPhone. La versione dell'app Pebble non è stata letta.
  - **Commit**: record della release e questi esiti committati e pushati il 25/12/2026, su richiesta dell'utente («committa e pusha su
    github»): `16dfa97`, CI verde (run 51685578438, 4 job su 4). Lo stesso giorno, su richiesta dell'utente («metti tag»), il tag
    annotato `v1.2.0` messo su `7b88741` e inviato a GitHub. La descrizione dello store resta la variante B.
- **24/12/2026, 23:36 — 1.2.0 PUBBLICATA** su richiesta dell'utente («publish direttamente su pebble store, facciamo la prova
  direttamente con app installata da store»): è la **D204**, esce senza la prova su Android con «Galleria Test», come permette D197.
  Dal commit `7b88741`, albero pulito e CI verde: `pebble publish --pbw` del **file congelato**, prima volta con il tool 5.5.1, uscita 0,
  nessuna ricompilazione. Alle 23:40 la **descrizione** nella variante B (941 caratteri, senza «Photo upload tested on Android.»), con
  `pebble app-update`, anche lui alla prima esecuzione. **Verifiche**: 24 voci su 24 sull'API pubblica; il file che lo store serve è
  identico al byte a quello congelato; sulla pagina web solo il permesso `Health`; immagini invariate. **Record completo:
  `apps/galleria/store/PUBLISH.md` in testa.** La prova sull'orologio vero è venuta
  dopo il publish (voce sopra). **Non fatto**: iPhone. Tag `v1.2.0` messo il 25/12/2026 (voce sopra).
- **24/12/2026 notte — S20, blocco 1: base nuova, fatto al banco, committato e pushato (`7b88741`); 1.2.0 pubblicata (voce sopra)**. Commit unico su `main`, con il
  piano S19, la notte stessa e su richiesta dell'utente: «Galleria 1.2.0 (S20, blocco 1) pronta al banco, non pubblicata…». La CI con la
  matrice nuova è **verde** al primo giro (run 51678281136, 4 job su 4). Risposte dell'utente alle
  domande 1–7 («Procediamo con blocco 1»): via la riserva 4.33.1 e gli SDK vecchi (**D185**), due release (**D186**), pebble-tool
  5.5.1 (**D187**), prova solo su Android (**D188**), motivo del permesso (**D189**), batteria da documentare e riguardare (**D190**),
  conferma in blocco di D164, D167, D170, D173–D180 e soglie di heap per piattaforma (**D191**). Fatto:
  - **ambiente**: pebble-tool 5.5.1 e il solo SDK 4.44; il 4.33.1 e il 4.17 sono stati tolti dal disco;
  - **app**: `package.json` alla 1.2.0, manifest 2 e permesso `Health`; C, pagina e PKJS uguali alla 1.1.0;
  - **strumenti e testi**: `pbw_info.py` controlla anche UUID e permessi; nuovi `tools/gate/` e `tools/galleria_csp_check.py`; CI
    riscritta; runbook della prova su Android, testi dello store, regole e documenti.

  **Numeri, uguali alla 1.1.0**: statico 29.952 / 29.840 B, risorse 176.668 / 50.596 B, heap 41.300 / 24.020 B. Banco verde: 72
  scatti su 72, 12 flussi su 12, `make -C test`; il file congelato parte anche su PebbleOS 4.48.3. **Giallo**: lì la sync delle foto
  si completa solo con `tools/gate/ritardo.py`, per una corsa in pypkjs (D195).
  **Scelte dell'orchestratore**: file congelato e condizioni del publish (D192, D203), solo «Galleria Test» sugli orologi veri
  (D193), numero 1.2.0 (D194), tool 5.5.1 confermato (D195), `realm_guard.js` fuori dal repo (D196), testo dello store e criteri
  della prova (D197, D198), strumenti (D199, D201, D202), soglie di heap, che l'utente può cambiare (D200).
  **Incidenti**: un `ps` ha stampato parte del token dell'account, che era anche in 8 log fuori dal repo (lì mascherato); un token di
  sessione era nei file `.lock-waf*` (mascherato in 239 file). **Non fatti**: prova su telefono e orologio, prova di **aggiornamento** di
  `tools/setup-env.sh` dal tool 5.2.0 (comando rifiutato alla richiesta di permesso: esito rosso, non eseguita). Sonda dei tempi del
  Round 2 riverificata in emulatore con esito giallo: se manca un timer mentre disegna, l'errore si legge solo nel log;
  e la scritta «fine» non dice se i controlli hanno trovato pixel sbagliati. Il giro si giudica dal log.
  → 25/12/2026 (S20): la prova su telefono e orologio è fatta con l'app dello store (voce «25/12/2026 notte — S20» qui sopra), con i suoi limiti.
  Fuori dal repo, in `~/galleria-gate/s20-2026-12-24/`: `release/` (file congelato e le due «Galleria Test»), `banco/`, `sonda/`,
  `sdk-archivio/`, `SCHEDA-FATTI.md`. Specifica: `docs/design/galleria-s20-base-nuova-120.md`.
- **24/12/2026 sera — S19-piano: i prossimi cinque blocchi, nessun codice**: dopo la 1.1.0 l'utente ha chiesto un «piano in
  2-5 blocchi», senza modifiche adesso. **Decisioni sue**: solo firmware nuovo (**D181**), permessi nuovi (**D182**), «impatto
  sulla batteria» nello store (**D183**: obiettivo, non promettibile), Pebble Round 2 senza prove dal vivo (**D184**); D172
  confermata. Il resto sono **proposte dell'orchestratore**, con 16 domande. Cinque blocchi, due release:
  - **1 (S20)** base nuova: un solo SDK, pebble-tool 5.5.1, permessi v2, scheda dello store → **1.2.0**, zero C e zero pagina;
  - **2 (S21)** Round 2, la foto rotonda dal telefono all'orologio (ramo `round2`);
  - **3 (S22)** Round 2, l'ora nel cerchio e il collaudo dell'orologio, prima build per i tester;
  - **4 (S23)** Round 2, la pagina sul telefono;
  - **5 (S24)** collaudo a tre piattaforme, tester, store → **release Round 2** (prevista 1.3.0; → 26/12/2026: quel numero è di AF, D222,
    prende quello dopo; → 26/12/2026 (S21): è la **1.4.0**, D223).

  Da sapere già oggi: la 1.1.0 **parte su PebbleOS 4.48.3** (emulatore, emery e flint); l'impatto sulla batteria lo misura lo
  store, da 15 Pebble Time 2 che mostrano la watchface 6 o più ore al giorno (per Galleria è `null`); un `.pbw` installato dal
  computer con l'UUID vero non si aggiorna più dallo store, e «Replace» cancella foto e impostazioni (letto nel sorgente
  dell'app, non provato) → prove solo con «Galleria Test», UUID e nome diversi; su iPhone la pagina ha un URL di circa 194.000
  caratteri già ad album vuoto, mai aperto nulla oltre 138.249. **Non fatti**: prove su orologi o telefoni veri, pebble-tool
  5.5.1 mai eseguito, dashboard con accesso mai aperta, nessun commit. **Incidente**: un `pebble clean` in una copia dell'app ha
  svuotato `apps/galleria/build/`; rimesso il `.pbw` pubblicato (stesso SHA-256), il resto lo ricrea la prima `pebble build`.
  Dettagli in `docs/design/galleria-s19-piano-blocchi.md`. → 24/12/2026 (S20): le domande 1–7 hanno risposta e il blocco 1 è fatto
  al banco (voce sopra); restano le domande 8–16. Notte: piano e blocco 1 committati e pushati, 1.2.0 pubblicata alle 23:36. In `build/` non c'è più il `.pbw` pubblicato della 1.1.0.
  → 26/12/2026 (S21): blocco 2 fatto al banco. La 8 e la 10 le ha chiuse l'orchestratore (D224, D225); restano la 9 e la 11, per il blocco 3,
  e le 12–16.
  → 26/12/2026 (S22): l'utente ha risposto a tutte (D238–D246): niente tester, il Round 2 esce provato solo in emulatore. Una sola release dopo
  la 1.2.0, la 1.4.0 (D247). Blocco 3 nella voce S22 qui sopra.
  → 27/12/2026 (S23): fatto anche il blocco 4; resta il 5.
- **24/12/2026, 14:17 — 1.1.0 PUBBLICATA** su richiesta dell'utente («carica su pebble store», dopo commit, push e CI verde),
  che conosceva le riserve e ha scelto di non aspettare la prova sull'orologio reale: `pebble publish --pbw` (prima volta) con
  le note `store/release_notes_1.1.0.txt` (657 caratteri, solo inglese), poi descrizione da 887 caratteri con il `PATCH` di
  `PUBLISH.md` §0.1; release, note, titolo e descrizione verificati sull'API pubblica, immagini invariate. **Record completo della
  release: `apps/galleria/store/PUBLISH.md` in testa** (→ 24/12/2026 notte: ora sotto quello della 1.2.0). Tag `v1.1.0` e commit del record: solo su richiesta → 24/12/2026:
  fatti, tag `v1.1.0` su `1885716`. Non fatta: la prova su orologio e telefoni veri; i tre screenshot flint del 20/09 restano da caricare dalla dashboard.
  → 25/12/2026 (S20): 1.1.0 dello store vista per la prima volta sull'orologio dell'utente (voce «25/12/2026 notte — S20» qui sopra).
- **22/11 + 24/12/2026 — S18, Galleria 1.1.0 ✅ PUBBLICATA il 24/12/2026 alle 14:17 (voce sopra), codice in `27fbced`**: iniziata il 22/11,
  messa in pausa dall'utente la sera stessa, ripresa e completata il 24/12; commit e push lo stesso giorno, su richiesta
  dell'utente, con la **CI a due SDK verde** al primo giro (voce «CI» più sotto). Che cosa porta:
  - **release con l'SDK 4.44** (D168, scelta dell'utente): la 1.1.0 parte **solo su PebbleOS ≥ 4.44.3**; il 4.33.1 resta
    installato e in CI come build di riserva (fw ≥ 4.32, D169), quindi ancora niente API nuove del 4.44; → 24/12/2026 (S20):
    riserva tolta (D185) e con lei il divieto sulle API nuove;
  - **mese della data** in lingua automatica (it, de, fr, es, pt) tradotto anche se il pack non traduce i mesi (D173);
  - **telefono nuovo**: la pagina mostra le impostazioni dell'orologio e il primo «Salva» non le riporta più ai valori di
    fabbrica (D174, D178–D180); le foto aggiunte prima di aver visto l'orologio vanno negli ultimi slot liberi;
  - **batteria**: niente ridisegno né riga di log se non è cambiato nulla (D175); testi di aiuto riscritti nelle 6 lingue
    (D176); pulizie (D177).

  Verifiche: `make -C test` verde; build 4.44 verde (statico **29.952 / 29.840 B**, +544) e riserva 4.33.1 verde
  (29.844 / 29.732 B); heap libero **41.300 / 24.020 B**; pagina 84.977 B; in emulatore 72 scatti su 72 identici a S17,
  15 prove del C su 15, 12 flussi del telefono su 12, e il difetto del telefono nuovo riprodotto sulla 1.0.0 e assente
  sulla 1.1.0. **Mai provata su un orologio reale né su un telefono vero**, né prima né dopo la pubblicazione. Modelli da D172: Fable orchestra e scrive il C,
  Opus fa tutto il resto. Dettagli in `docs/design/galleria-s18-release-110.md`.
  → 25/12/2026 (S20): la 1.1.0 dello store ha girato sul Pebble Time 2 dell'utente (pagina e una foto), prima di passare alla 1.2.0.
- **21–22/11/2026 — S17, migrazione della toolchain**: su richiesta dell'utente (passare al nuovo SDK e al nuovo
  pebble-tool) l'ambiente è passato a **pebble-tool 5.2.0 + SDK 4.44 attivo** (emulatore fw **4.44.3**, pypkjs
  **3.0.4**, QEMU pebble19; 4.33.1 e 4.17 restano installati; backup in `~/pebble-toolchain-backup-2026-11-21/`). Gate
  prima/dopo: C identico al byte, statico **29.408 / 29.296 B** (+108 dall'avvio nuovo dell'SDK; con `--sdk 4.33.1`
  ancora 29.300 / 29.188), **77 screenshot su 85 identici al pixel**, heap −104 B, **12 flussi PKJS su 12**. Gate finale sul repo modificato
  (22/11, 10:51–11:27) passato: 72 scatti a ora fissa su 72 identici, flussi 12 su 12, nessun avviso di build. **Una build
  4.44 parte solo da PebbleOS 4.44.3** (su firmware più vecchi: «This app requires a newer version of the Pebble
  firmware.») → le **release restano sul 4.33.1** (D162; → 24/12/2026 (S18): rovesciata da **D168**, dalla 1.1.0 le
  release si compilano con il 4.44). Repo allineato e **non committato** (setup con vincoli delle
  dipendenze, `tools/pbw_info.py`, CI a due SDK **mai girata**, `"manifestVersion": 1`, commenti del PKJS, documenti).
  **Decisioni D162–D167 prese dall'orchestratore come scelte prudenti, da confermare con l'utente**; proposte (a)–(d)
  non applicate. Tutti gli agenti su Opus per istruzione dell'utente, orchestratore Fable. Dettagli in
  `docs/design/galleria-s17-toolchain-2026-11.md`. **Prossimo passo**: le decisioni con l'utente (sotto, «Prossimo
  passo», prima voce). → 24/12/2026 (S18): proposta (a) presa dall'utente (D168); D165 aggiornata da D170 e D166 da D169;
  D163, D164 e D167 annunciate e non contestate; (b) e (c) fuori dalla 1.1.0, (d) aperta. S17 committata e pushata con
  `27fbced` insieme a S18; CI a due SDK verde al primo giro.
  → 24/12/2026 (S20): pebble-tool 5.5.1 (D187), 4.33.1 e 4.17 tolti (D185, chiude la (d)); proposta (b), manifest 2, fatta nel repo
  (D182, D189); D164 e D167 confermate dall'utente (D191). Resta la (c). → 24/12/2026 notte (S20): la (b) è nello store con la 1.2.0.
- **20–21/11/2026 — S16-analisi (firmware 4.42 → 4.47.2)**: due domande dell'utente, la fix di #2106 e i changelog usciti
  dopo S15 (32 agenti Opus 5.5 per istruzione dell'utente, orchestratore Fable). **Q1, la fix c'è**: `477499b3` in tutte le
  release 4.40.0 → 4.47.2 (codice riletto, harness host eseguito); A/B in emulatore con 12 foto, mediane misurate: apertura
  184–218 → 10–12 ms, 12ª foto 12,3 → 0,89 s; **sul PT2 dell'utente con PebbleOS 4.47.2** e 4 foto (misurato il 20/11):
  `open=12ms` e foto 12–14 ms uguali per ogni slot, contro 90–94 ms e 15–62 ms su fw 4.36.2 a settembre. **Q2, da sapere**:
  con il pack italiano in lingua automatica il mese esce in inglese (dal 1° dicembre «Dec» invece di «Dic»; non verificato
  sull'orologio); il primo «Salva» da un telefono nuovo riporta l'orologio alle impostazioni di fabbrica (lettura del
  codice della pagina); SDK 4.44 e pebble-tool 5.2.0 esistono e **non sono adottati** (→ adottati per lo sviluppo il
  21–22/11/2026, S17, voce sopra); difetti del firmware già corretti:
  scossa/passi sul PT2 in 4.42–4.46, ora che corre sbagliata sulla 4.45.0, consumo ×11 del 2 Duo in 4.45.0–4.47.0.
  **Non fatti**: la misura con 12 foto sull'orologio, la pagina aperta con l'app 2.0.0. **Proposte D155–D161 in
  `docs/design/galleria-s16-firmware-2026-11.md` §5, nessuna presa; nessun codice.** Documenti committati e pushati il 21/11/2026 su richiesta dell'utente (un solo commit
  con S15 e gli screenshot flint del 20/09). **Prossimo passo**:
  le decisioni con l'utente (sotto, «Prossimo passo» 0(e); la prima è D155, mese in inglese dal 1° dicembre).
  → 24/12/2026 (S18): D155, D156 e D157 **prese** e nel codice della 1.1.0 (D173–D175), D158 attenuata (D176), D159
  superata (D168), D160 scartata dall'utente per la 1.1.0; resta aperta D161.
  → 25/12/2026 (S20): D173 vista sull'orologio vero con il pack italiano: «Dic».
  20/11/2026: le regole della config page spostate da `apps/galleria/CLAUDE.md` a `apps/galleria/src/pkjs/CLAUDE.md`
  (caricato solo lavorando sotto `src/pkjs/`).
- **18/10/2026 sera — S15-analisi (firmware)**: letti commit per commit i firmware **4.37.0 → 4.41.2** e `main` di PebbleOS
  per Galleria (workflow di 77 agenti su Opus 5.5 per richiesta dell'utente, orchestratore Fable; 34 completi, 43 rilanciati
  dopo il limite d'uso). **La issue #2106 (F28) è davvero risolta**: PR #2289, commit `477499b3` del
  06/10, in **4.40.0, 4.41.0, 4.41.1, 4.41.2** (non in 4.39.0/4.38.x, non nell'emulatore 4.33.2): `pfs_seek` non invalida
  più la pagina corrente e la scansione cammina in avanti da un indice tracciato → le passate costano O(record + pagine);
  restano 2 passate all'apertura, la ricerca lineare per chiave nuova, la compattazione a soglia e la quota di 1 MiB.
  Stime per il PT2 (da misurare): avvio persist 1,2 s → ~35 ms, 12ª foto in sync 52 s → ~2 s. Da sapere: **su fw ≥ 4.40
  con il pack italiano (o fr/es/pt) la data in lingua automatica mostra il mese in inglese** (`3fa5ca7e`, confermato alle
  fonti: i cataloghi non hanno ancora le 12 voci «MonthAbbr»; → S16 §3.1: con il pack it_IT v4 su ogni firmware, spagnolo
  risolto dal pack v8). Più foto: **sì, 20 su emery dietro un gate a runtime**
  (fw ≥ 4.40, CAP nell'HELLO, schema 3), 16 peggiore, 24 escluso; il vincolo che lega è l'URL della pagina sull'iPhone
  (mai provata oltre 138 k). **Proposte D142–D154 e criteri C1–C12 in `docs/design/galleria-s15-firmware-2026-10.md` §6,
  nessuna presa; nessun codice, nessun commit (→ committato il 21/11/2026 insieme a S16).** Da chiedere all'utente: firmware attuale del PT2 (Z0; → fatto il 20/11/2026: PebbleOS 4.47.2, S16) e se c'è un 2 Duo;
  ripristino di `~/galleria-gate` dal Cestino (lì dal 18/09); D149 (modelli per l'implementazione); D145 (P15 iPhone);
  commento su #2106; rimedio per i mesi. → 24/12/2026 (S18): D149 ha risposta (D172), D153 è presa (D176), il rimedio per
  i mesi c'è (D173); le 20 foto restano da decidere e non sono nella 1.1.0.
- **20/09/2026 sera — screenshot flint dello store rifatti**: 190 foto CC0/PD da Wikimedia Commons processate (14 esploratori
  Opus + 30 giudici Fable), 24 finaliste + 8 varianti Atkinson fotografate nell'emulatore flint, pagina di confronto all'utente;
  l'utente ha scelto **onda di Kanagawa («Ora in basso»), Terra dalla Luna (Apollo 17, «Ora in alto»), gabbiano all'alba («Ora in
  basso»)** come **screenshot flint dello store** (le demo dell'app non cambiano): `docs/design/galleria/store100_flint_*.png`,
  `store/flint_screenshot_1..3.png` rigenerati, `make_assets.py --check` verde, provenienza in `store/README.md`. **Da fare
  dall'utente: caricarli dalla dashboard dello store** (dalla CLI solo dentro una release). Archivio `~/galleria-gate/bw/` (fuori
  repo). Dettagli in `apps/galleria/PIANO.md` §8 (due voci in testa). Commit non ancora fatto → fatto il 21/11/2026 (insieme a S15 e S16).
  → 27/12/2026 (S24): **caricati** nello store con la release 1.4.0, dalla riga di comando, al posto dei tre vecchi (D278, D281).
- **Fase 0 (setup) chiusa il 24/08/2026, Fase 1 in corso**: la watchface **Galleria** (`apps/galleria`) è l'unica
  app in sviluppo; `apps/hello-emery` e `apps/heapprobe` restano come smoke test della CI e sonda di memoria.
- **0.4.0 PUBBLICATA nello store il 18/09/2026** (~00:50 locali; API `published_date` 2026-09-17T22:50 UTC) con
  `pebble publish --version 0.4.0` e le note di `store/release_notes_0.4.0.txt` (log locale `publish_040.log`,
  «Release created successfully», app `cdf80cc3bf6745b1a310e4c8`). Su richiesta esplicita dell'utente, che prima
  l'aveva provata sul PT2 reale via Android (install + screenshot ok); il **gate completo P01–P20 del runbook non
  è stato eseguito** (scelta dell'utente). **Stato dello store al 19/09/2026 sera**: titolo **«Galleria»**
  (rinominato dall'utente dalla dashboard; il `PATCH` di `PUBLISH.md` §0.1 il 18/09 era stato bloccato dal
  permission mode) e **descrizione nuova online** (`PATCH` di `PUBLISH.md` §0.1 eseguito dall'orchestratore la
  sera del 19/09 su richiesta dell'utente: **794 caratteri = `store/description.txt`**, «Beta 0.4.0», sei lingue,
  «tested on Android and iPhone»); screenshot online **5 emery + 3 flint** = gli 8 di `store/`.
- **20/09/2026, 00:14 — 1.0.0 PUBBLICATA** su richiesta dell'utente («carica su github e su pebble store», dopo la prova sul
  PT2 reale): `pebble publish` con le note `store/release_notes_1.0.0.txt` (505 caratteri, solo inglese) e descrizione da
  827 caratteri mandata con il `PATCH` di `PUBLISH.md` §0.1, release e descrizione verificate sull'API pubblica; commit `dd628c0` + tag
  `v1.0.0`, poi il commit docs `74330ee`. **Record completo della release: `apps/galleria/store/PUBLISH.md` in testa**
  (comando, orari, log, esito del `PATCH`). Resta aperto F11 (O5/O6); **F28 fatta il 20/09/2026** (issue #2106, voce qui sotto).
- **20/09/2026 — F28: issue #2106 su coredevices/PebbleOS pubblicata**: `https://github.com/coredevices/PebbleOS/issues/2106`,
  account **Rediro-MC**, `gh issue create` sul template **Bug** e **senza label** (la label `RFC` non esiste nel repo,
  l'account ha solo `pull`). L'issue dice che i settings file del persist sono aperti **senza page cache**, che l'apertura
  costa **due passate** complete sul file più la ricerca della chiave (una terza passata se la chiave sta in coda), che
  i record morti vengono scartati solo
  quando una scrittura supera la soglia di spazio (**630.458 B** per un file cresciuto a 512 KiB) e propone **quattro**
  rimedi (page cache all'apertura, una sola passata invece di due, compattazione a rapporto fuori dal percorso critico,
  un'API per azzerare il proprio file persist). Bozza del 05/09/2026 **riverificata** il 20/09 con **9 agenti Fable**
  (6 verificatori + 3 lenti): causa confermata, sette correzioni. In fondo al corpo, su richiesta dell'utente, la
  dichiarazione che l'issue è stata **scritta da Claude**, non da un umano. Log grezzi archiviati in
  `~/galleria-archivio-2026-09-17/logs-s8-persist/` (fuori repo); bozza pubblicata e correzioni in
  `docs/design/galleria-s9-issue-pebbleos.md` (§«Verifica del 20/09/2026»). Registrata nel commit `81d890a`, pushato su
  richiesta dell'utente insieme ai README (voce sotto).
- **20/09/2026 — README allineati alla 1.0.0** (richiesta «aggiorna README del repo Galleria su github»): `README.md` di
  radice e `apps/galleria/README.md` corretti con un workflow di 63 agenti (7 lenti, 2 scettici per rilievo, un redattore
  per file, 2 rilettori: 17 rilievi confermati + 5 residui applicati, zero errori introdotti; dettagli in `PIANO.md` §8).
  Superati: «0.4.0 ultima release», «794 caratteri», U9 «rimandata», 171 screenshot, il `.pbw` 0.4.0 locale nel comando
  di install, il «pin di `test_index_retry.js`» per 113.412 (corretto anche in `apps/galleria/CLAUDE.md`). Poi, su
  richiesta dell'utente, anche **`store/LISTING.md` allineato alla 1.0.0** (secondo workflow, 83 agenti: testa e §7 con lo
  «Stato al 20/09/2026», §1 1.0.0, §2 = testo della 1.0.0 da 827 caratteri byte-identico a `description.txt`, §3.S14
  byte-identico a `release_notes_1.0.0.txt`, §5/§6 riportati a oggi; dettagli in `PIANO.md` §8). `make -C test` verde.
  **Commit e push fatti su richiesta dell'utente** («carica tutto su github»).
- **20/09/2026 pomeriggio — `/code-review` sul commit `81d890a` e correzioni**: 9 rilievi, tutti di coerenza fra documenti
  (zero codice): due frasi sbagliate nel corpo **pubblicato** della issue #2106 («one per wrist shake»: il record si scriveva solo
  in `deinit`; «six doublings»: sono sette da 4 KiB), «package.json resta 0.4.0» in `PIANO.md` §4/§8, «506 caratteri» → **505**
  in cinque copie, riferimenti a `settings.h` in `LISTING.md` §5, record della 1.0.0 copiato in sette file. Applicate tutte:
  **record della release unico in `apps/galleria/store/PUBLISH.md` in testa** (gli altri file rimandano lì); verifica con un
  workflow di 50 agenti (5 lenti + scettici: le correzioni tutte giuste, 7 rilievi adiacenti confermati e applicati, fra cui
  «688 record morti» in `galleria-s8-risultati.md` O4b). **Issue #2106 corretta online alle 13:05 UTC** con `gh issue edit`
  e una riga «Edited» in fondo, su scelta dell'utente. Dettagli in `PIANO.md` §8. Commit su richiesta dell'utente.
- **Sessione 19/09/2026 sera/notte — S14, cinque feature per la v1.0 ✅ al banco e sul PT2 reale**: dal
  pannello «nuove feature per una watchface minimale» (38 proposte, archivio locale `~/galleria-gate/feature-2026-09-19/`)
  e dalle risposte dell'utente: **F01** alone già al 15 % (`>=`, D140), **F03 «Ora in basso»** = terza disposizione
  (`layout = 2`: il layout A specchiato nella fascia ancorata al fondo dell'area non ostruita, riga info sopra, cifre a
  filo del fondo; sale con la Quick View; D136), **F04** «Ottimizza per lo schermo» spuntata di serie (D138, rovescia
  D6 senza O6), **F09** intervalli 6 h/12 h (D139), **F25** via le frecce del font (D137), lessico **D141**
  («Insieme all'ora», «Font di sistema (tranne Ora grande)»). Spec `docs/design/galleria-s14-feature-v1.md`. Numeri:
  statico **29.300 / 29.188 B** (+220), pagina **85.058 B** (−418, 958 B sotto l'avviso soft), 134 chiavi,
  `test_preview` 2.511, `test_page` 2.694/2.719, `make -C test` verde in 61 s; gate in emulatore e nel browser con 13
  screenshot `docs/design/galleria/s14_*.png` (inchiostro delle cifre alle righe 154..217, specchio esatto di «Ora in
  alto»; anteprima della pagina identica). Tre workflow (14 + 49 + 5 agenti; revisione 8 confermati / 22 refutati,
  nessun difetto funzionale). F02 no, F11 (O5/O6) sospesa, P15 iPhone «mai probabilmente», F28 dopo la v1.0 (**fatta il 20/09/2026: issue #2106**).
  **Provata sul PT2 reale via Android** (23:48–23:54): «Ora in basso» con tre font, «ogni 12 h» (`int=720`), foto nuova in
  15 s, 5 foto a scosse, URL 206.331 caratteri, zero errori (12 h con «PM» provato; Quick View vista al riavvio delle 00:01 con la fascia a 63+106; cambio foto a mezzanotte con «ogni 12 h»).
  Poi commit `dd628c0` + tag `v1.0.0` + push e `pebble publish` 1.0.0 (sopra). Dettagli in `PIANO.md` §4 «S14», §5, §8.
- **19/09/2026 sera — PATCH della descrizione, sesto screenshot tolto, commit**: su richiesta
  esplicita dell'utente l'orchestratore ha lanciato il `PATCH` di `PUBLISH.md` §0.1 (HTTP 200) e verificato sull'API
  pubblica: **descrizione online = `store/description.txt`, 794 caratteri**; titolo, screenshot, icone e release
  invariati. `emery_screenshot_6.png` (unico con foto CC-BY-SA-4.0) **cancellato** su decisione dell'utente:
  `make_assets.py` a **8 screenshot** (5 emery + 3 flint = quelli online) + 3 icone, `--check` verde; il PNG resta
  solo nella storia git (`3504762`–`7a6ed8f`), la sorgente `s8stile_*` resta (171 PNG). Nessuna decisione aperta
  sullo store. Zero C, zero pagina, zero `description.txt`. **Commit di fine sessione, push su richiesta.**
- **19/09/2026 — allineamento dei documenti** (dopo «a che punto siamo del PIANO?»): verifiche al banco sullo
  store (API pubblica: titolo «Galleria» ok, descrizione vecchia — mandata poi la sera stessa —, **5 screenshot
  emery + 3 flint online**, `emery_screenshot_6.png` no; `make_assets.py --check` verde), CI verde (3 run `success`
  su `6e79f6f` e `79abb57`), poi `PIANO.md`, `CONTINUA-QUI.md`, `apps/galleria/CLAUDE.md`, i documenti di
  `store/`, i due `README.md` e la nota di testa di `docs/design/galleria-s11-lingue-es-pt.md` allineati allo stato
  reale (più note datate 19/09 in `THIRD-PARTY-NOTICES.md`, `docs/design/README.md`,
  `docs/design/galleria/README.md`, nel runbook del gate, in `galleria-s9-pubblicazione.md` e in `galleria.md` §10).
  Zero C, zero pagina, zero `description.txt`; commit `3504762` + push su `main` il 19/09/2026 (richiesta
  dell'utente «carica su github ultimo aggiornamento»), poi il commit docs `7a6ed8f` che lo registra qui e in
  `PIANO.md`.
- **18/09/2026 notte — screenshot extra dello store** (sessione non registrata, ricostruita il 19/09 dal diff e
  dai timestamp, file delle 01:13 e 01:21): su richiesta dell'utente 7 screenshot in più in `store/`
  (`emery_screenshot_2…6`, `flint_screenshot_2…3`; due nuovi dall'emulatore, `store040_*` in
  `docs/design/galleria/`), `make_assets.py` esteso (`--check` verde), `store/README.md`, `LISTING.md` §3,
  `apps/galleria/CLAUDE.md` e `docs/design/galleria/README.md` aggiornati; online il 19/09 **5 emery + 3 flint**
  (i 6 extra caricati dall'utente dalla dashboard), `emery_screenshot_6` no (unico con foto CC-BY-SA-4.0) → tolto
  la sera del 19/09. **Regola nuova: le release notes dello store si scrivono solo in inglese.** Committata il
  19/09/2026 con l'allineamento (`3504762`).
- **Sessione 18/09/2026 — prova sull'orologio reale + release 0.4.0**: install del `.pbw` UX-4 sul PT2
  via Android (`--phone <IP>`, IP nuovo; ping/install/screenshot ok, log a riposo vuoti = attesi),
  poi su richiesta dell'utente commit `6e79f6f` + tag `v0.4.0` + push (145 file: S11, S12, UX-1…UX-4, pulizia)
  e `pebble publish` della 0.4.0. Pre-publish rifatti tutti verdi: `make -C test`, `pebble clean && build`
  (29.080 / 28.968 B), `make_assets.py --check`, testi 795/697 B, `versionLabel 0.4.0`.
- **Sessione 17/09/2026 — lettura pre-gate ✅ al banco**: rieseguite le tre lenti alte di UX-4; runbook del
  gate 460 → **518 righe** (D134 «un orologio, due telefoni», D135 pin sull'asse y), `test_page` 2.687 / 2.712,
  C invariato **29.080 / 28.968 B**, pagina inlinata **85.476 B** (modulo `config_page.js` **88.284 B**).
- **17/09/2026 — pulizia del repo** per la pubblicazione su GitHub: tolti i percorsi personali e il nome
  dell'autore (resta «Rediro»), `nuova-app-galleria.txt` → `docs/design/galleria-richiesta-iniziale.txt`,
  screenshot ridotti a quelli citati per nome in un `.md` (politica: **un set per gate**, le varianti restano
  nell'archivio locale fuori repo), via i template Cursor e i testi di release mai uscite, `.gitignore` riscritto,
  nuovi indici `docs/design/README.md` e `docs/ricerca/README.md`. Copia pulita in `~/ProgettiClaude/Pebble-pulito`
  (build e test verdi), archivio di ciò che sparisce in `~/galleria-archivio-2026-09-17/`, rapporto e decisioni
  aperte in `~/ProgettiClaude/pulizia-2026-09-17/RAPPORTO.md`. **Su conferma dell'utente**: scambio delle cartelle,
  cancellazione della vecchia, commit e push (dettagli in `apps/galleria/PIANO.md` §4 «Pulizia del repo»).
- **Committato e pushato**: commit `6e79f6f` + tag `v0.4.0` (chiesti dall'utente) e il commit docs `79abb57`
  del 18/09/2026 portano su GitHub tutto il lavoro da S11 alla pulizia del 17/09 e la release; **il commit
  `3504762` del 19/09/2026** porta i 7 screenshot extra con `make_assets.py`, `store/README.md`, `LISTING.md`,
  `apps/galleria/CLAUDE.md`, `docs/design/galleria/README.md`, i due `store040_*` e l'allineamento dei documenti
  del 19/09, poi il commit docs `7a6ed8f` (push su `main`); il **20/09/2026** `dd628c0` + tag `v1.0.0` (la release 1.0.0),
  `74330ee` (registrazione della 1.0.0) e `81d890a` (F28, README e LISTING), tutti su `origin/main`; il **24/12/2026**
  `27fbced` (S17 e S18 insieme, 90 file: 69 modificati e 21 nuovi), push su `origin/main`, **senza tag**: la 1.1.0 non era
  ancora pubblicata (→ pubblicata lo stesso giorno alle 14:17), poi il commit docs `1885716`; il record della release è
  successivo e non è in quei commit: è stato committato e pushato a parte il **24/12/2026**, su richiesta dell'utente, insieme
  al tag `v1.1.0`, messo su `1885716` (il commit dal cui albero pulito è uscito il `.pbw` pubblicato). **Commit e push restano solo su richiesta esplicita.**
  → 24/12/2026 (S20): il piano S19 e tutto il blocco 1 sono solo nell'albero di lavoro, non committati (HEAD `8f33cd9`).
  → 24/12/2026 notte: committati e pushati su `main` in un solo commit, su richiesta dell'utente («Galleria 1.2.0 (S20, blocco 1) pronta al
  banco, non pubblicata…»; l'hash si legge con `git log`). Nessun tag: `v1.2.0` si mette dopo il publish.
  → 24/12/2026 notte (S20): quel commit è `7b88741`, da cui è uscita la 1.2.0 (23:36). Tag `v1.2.0` e commit del record: su richiesta
  dell'utente (il tag va sul commit `7b88741`).
  → 25/12/2026 (S20): record della release ed esiti della prova committati e pushati su `main`, su richiesta dell'utente
  (`16dfa97`); poi, sempre su sua richiesta, il tag `v1.2.0` messo su `7b88741` e inviato a GitHub.
  → 26/12/2026 (AF): su richiesta dell'utente due commit su `main`: `3ba6b85` (gli otto documenti con il record della 1.2.0 e il tag
  `v1.2.0`) e la 1.3.0 («Galleria 1.3.0 (AF) pronta al banco, non pubblicata…»; l'hash si legge con `git log`). Nessun tag: `v1.3.0` si mette
  alla pubblicazione. → 26/12/2026 (S21): la 1.3.0 è `0ec5ac3`; da lì parte il ramo `round2`, dove sta tutto il blocco 2.
- **CI**: 10 esecuzioni verdi fra il 30/08 e il 05/09/2026; il push del 18/09 era il primo passaggio in CI del
  lavoro da S11 in poi — **verde** (verificato il 19/09/2026: 3 run `success`, due su `6e79f6f` e uno su `79abb57`).
  → 22/11/2026 (S17): `.github/workflows/build.yml` riscritto (tool 5.2.0 + vincoli, matrice SDK 4.44 × 4.33.1 × 3 app,
  passo «Timbro» con `tools/pbw_info.py`), non committato e **mai girato**: si vedrà al primo push.
  → 24/12/2026 (S18): stessa matrice, ruoli secondo D169 (4.44 = sviluppo e release, 4.33.1 = riserva), committata e pushata con
  `27fbced`: **primo giro verde**, dalle 13:01:48 alle 13:03:39 UTC, 7 job su 7 (Galleria, `hello-emery` e `heapprobe` con i due
  SDK, più i test host). Galleria con il 4.44: 29.952 / 29.840 B, timbro 5.110, fw minimo 4.44.3; con il 4.33.1:
  29.844 / 29.732 B, timbro 5.106, fw minimo 4.32.0; `pbw_info.py` ok su entrambe.
  → 24/12/2026 (S20): tool 5.5.1 e solo SDK 4.44, 4 job (tre app più i test host); il passo «Timbro» controlla anche permessi,
  piattaforme e, per Galleria, l'UUID; passo nuovo sul permesso `Health`. Provata in locale con build vere (16 casi su 16 come
  attesi); **su GitHub mai girata con questa matrice**: parte al primo push.
  → 24/12/2026 notte: committata e pushata con `7b88741`; **primo giro verde**, run 51678281136, 4 job su 4.
  → 25/12/2026: **verde** anche sul commit dei documenti `16dfa97`, run 51685578438, 4 job su 4.
  → 26/12/2026 (AF): gira sulla 1.3.0 dal push di quel giorno; l'esito si legge con `gh run list --branch main`.
  → 26/12/2026 (S21): sulla 1.3.0 è **verde**, run 51864183000, 4 job su 4 su `0ec5ac3`. Sul ramo `round2` la CI pretende Galleria a tre piattaforme
  (`emery,flint,gabbro`), con uno scatto di gabbro che può mancare senza far fallire la corsa. In locale, in copia pulita, è verde;
  su GitHub il primo giro del ramo è **verde**: commit `d560633`, run 51953981502, 4 job su 4, con i test con AddressSanitizer e lo scatto di gabbro riusciti.
  → 26/12/2026 (S22): sul blocco 3 la CI **non ha girato**: niente push (D241). In locale, su una copia dei file che entrerebbero nel commit, i suoi
  passi sono verdi. C'è un passo nuovo, tre build di prova di Galleria (**D259**), mai girato su GitHub.
  → 27/12/2026 (S23): nemmeno sul blocco 4 (niente push). `build.yml` non è cambiato in questo blocco: i controlli nuovi stanno dentro
  `make -C apps/galleria/test`, che la CI lancia già. In locale, su una copia pulita, i suoi passi sono verdi.
  → 27/12/2026 (S24): push di `5d816b3` su `round2`; la CI è **verde**, run 52154662043, 4 job su 4.
  Poi `2e48dc8`, il commit della release: **verde** su `main` (run 52156234759, 4 job su 4) e su `round2` (run 52156237540).

## Prossimo passo — la prova dal vivo della 1.4.0

**27/12/2026 (S24).** Il blocco 5 è fatto e con lui il piano S19: la **1.4.0 è nello store**. Che cosa viene ora:

1. **La prova dal vivo, dell'utente, con l'app dello store** (D279), modello `docs/design/galleria-s20-prova-android.md`, sezione «Prova con l'app dello
   store» (i numeri lì sono della 1.2.0). Aprire la Galleria dello store sul telefono e lasciarla aggiornare alla 1.4.0, **senza disinstallarla**: disinstallando si perde proprio
   ciò che si vuole vedere. Da guardare:
   - **l'aggiornamento**: foto e impostazioni sono rimaste? Su un telefono vero non è mai stato visto, con nessuna versione;
   - **la pagina delle impostazioni si apre?** Il suo indirizzo parte da 212.275 caratteri sul Time 2, più del massimo mai aperto su un telefono vero (209.247);
   - **una foto con un aspetto proprio** («Vale per» in «Aspetto dell'ora»): funzione mai vista dal vivo.
2. **Batteria** (D190): rileggere `battery_impact` **lunedì 11/01/2027**, poi una volta al mese. È la data già fissata per la 1.2.0; il 27/12/2026 era ancora vuoto.
3. **Se esce un difetto**: «La 1.4.0 dà problemi», in «Ritorno indietro» di `apps/galleria/store/PUBLISH.md`. Mai provato; è un'azione pubblica e la decide l'utente.
4. **Aperti per l'utente**, nessuno urgente:
   - i **12 posti** e le **impostazioni generali in comune** fra gli orologi, conseguenza di D243: va bene così?
   - il **bordo di contrasto foto per foto**: domanda di AF senza risposta, oggi è generale;
   - il **numero di una correzione urgente**, da decidere;
   - il **trattino dei passi alle 00:00** (D273): si corregge in una versione successiva (D280); cambia il C di tutti e tre gli orologi;
   - il ramo **`round2`** su GitHub: si può cancellare quando vuole;
   - le scelte dell'orchestratore **D281–D286** (e D263–D277, D248–D259, D224–D237), se ne vuole cambiare qualcuna.

Dell'elenco «Aperti per l'utente» di S23, qui sotto: 1 chiuso (D278), 3 chiuso (D280), 4 chiuso (D279); 2, 5 e 6 restano aperti e sono qui sopra; 7: i tre
`CLAUDE.md` sono stati aggiornati ancora in S24, per rami e piattaforme.

**Da qui in poi è storia**: il testo che segue è quello di S23 e di prima, con le note datate.

**27/12/2026 (S23).** I blocchi 3 e 4 sono nell'albero di lavoro del ramo `round2`, non committati. Con il blocco 4 le funzioni del Round 2 ci sono
tutte: foto, ora e pagina, provate solo in emulatore e su PC.

**Blocco 5 (S24), quando l'utente lo chiede** (`docs/design/galleria-s19-piano-blocchi.md` §4):
- collaudo completo sulle tre piattaforme, con PebbleOS 4.44.3 e 4.48.3, e rilettura dell'insieme;
- **prova breve sul Pebble Time 2** dell'utente con «Galleria Test» (passo 5.2), se la conferma;
- scheda dello store: screenshot del Round 2 con le due foto demo CC0 (D246), descrizione e note con «tested only in the emulator»;
- release unica **1.4.0** (D247): da `main`, dopo l'unione (D261), con la procedura di `apps/galleria/store/PUBLISH.md`. Tutto **solo su richiesta**.

→ 27/12/2026 (S24): blocco 5 fatto; saltata la prova breve (D279). PebbleOS più nuovo provato: la 4.48.4, non più la 4.48.3.

**Aperti per l'utente**:
1. **quando committare** i blocchi 3 e 4 (D241); e le scelte dell'orchestratore **D263–D277**, se ne vuole cambiare qualcuna (valgono ancora anche
   D224–D237 e D248–D259);
2. **12 posti in comune**: chi ha 12 foto sul Time 2 e collega un Round 2 deve toglierne per aggiungerne. Anche le **impostazioni generali** sono in
   comune: un Salva con un orologio le porta anche sull'altro. È la conseguenza di «ogni foto vale per l'orologio a cui è stato aggiunto» (D243): va bene così?
3. **il trattino al posto dei passi alle 00:00** (D273), che dura un minuto: si corregge nel blocco 5? Cambia il C di tutti e tre gli orologi;
4. **la prova breve sul Pebble Time 2** prima della 1.4.0: a chi ha un Time 2 la 1.4.0 porta l'aspetto per foto e la pagina nuova, mai provati dal vivo;
5. **il bordo di contrasto foto per foto**: domanda di AF senza risposta. Non blocca: oggi è generale e resta così;
6. **il numero di una correzione urgente**, ancora da decidere;
7. **rileggere i tre `CLAUDE.md`** (radice, `apps/galleria/`, `apps/galleria/src/pkjs/`) prima del commit: sono istruzioni permanenti, e l'orchestratore li
   ha aggiornati a S23. Le versioni di prima sono fuori dal repo, in `~/galleria-gate/s23-2026-12-27/claude-md-prima/`.

**Le tre letture da confermare di S22 sono chiuse** (risposte del 27/12/2026): niente tester, il Round 2 si prova solo in emulatore (**D260**);
l'unione di `round2` in `main` si fa a blocchi finiti (**D261**); l'anteprima delle foto già salvate resta com'è (**D262**).

**Domande del piano S19: tutte chiuse.** 9 → D238 (tutte e tre le disposizioni); 11 → D240 (niente aggiornamento immediato dopo un cambio di
fuso) e D239 (via la conversione); 12 → D242; 13 → D243; 14 → D244; 15 → D245; 16 → D246.

**26/12/2026 (AF): la 1.3.0.** → 26/12/2026 (S22): **i punti 2 e 3 sono storia**: la 1.3.0 non si prova e non si pubblica da sola, esce dentro
la 1.4.0 (D247). L'elenco di che cosa guardare al punto 2 serve ancora, per la prova breve della 1.4.0. Il punto 1 è rinviato (lettura
da confermare, qui sopra). → 27/12/2026 (S23): del punto 1, la prima domanda è chiusa (D262, resta com'è); la seconda resta senza risposta e non blocca.

Il commit e il push **della 1.3.0** sono fatti (`0ec5ac3`; i blocchi 3 e 4 invece no → 27/12/2026 (S24): fatti anche quelli, `5d816b3`). L'elenco di allora:

1. **Due domande per l'utente**, che non bloccano la release (oggi: solo le cifre, bordo generale):
   - nell'anteprima delle foto **già salvate** vanno bene solo le cifre su fondo neutro, o è meglio la miniatura ingrandita e sfocata,
     dichiarata indicativa? (D213)
   - anche il **Bordo di contrasto** foto per foto, o resta generale?
2. **Prova sul telefono con una «Galleria Test» nuova** (D193), costruita dai sorgenti di `main` (mai da quelli di `round2`) in una copia fuori dal repo. Da guardare:
   aggiornamento sopra una «Galleria Test» 1.2.0 con foto (il file c'è già, fuori dal repo:
   `~/galleria-gate/s20-2026-12-24/release/galleria_test_1.2.0.pbw`); «Vale per» con aspetti diversi su più foto; la pagina con più
   foto (l'URL parte da 207.624 caratteri; il massimo aperto finora è 209.247 su Android e 138.249 su iPhone, già superato ad album
   vuoto); memoria libera nel log. Il `.pbw` in
   `apps/galleria/build/` ha l'UUID vero: non si installa su un telefono.
   → 27/12/2026 (S23): con la 1.4.0 l'URL parte da 212.275 caratteri sul Time 2, più del massimo mai aperto su Android.
3. **Release 1.3.0**, solo su richiesta e **da `main`**: note di rilascio in inglese e descrizione, file congelato, tutto committato e pushato con la CI verde
   (D192, D203), poi la procedura di `apps/galleria/store/PUBLISH.md` riscritta con i valori della 1.3.0. Il tag `v1.3.0` si mette alla
   pubblicazione.

**Rapporto con il blocco 2**: i blocchi S21–S24 non cambiano. AF viene prima (D222): conviene far partire il ramo `round2`
dal commit che porta la 1.3.0, non più da quello di chiusura del blocco 1 (proposta). La release del Round 2 prende il numero dopo. La
bozza della specifica S21 è di prima di AF: va riletta.
→ 26/12/2026 (S21): fatto. Il ramo `round2` è partito da `0ec5ac3`, il numero del Round 2 è la 1.4.0 (D223) e la bozza è sostituita da
`docs/design/galleria-s21-round2.md`.

**25/12/2026 notte (S20).** La 1.2.0 è nello store e la prova con l'app dello store è fatta, con i limiti scritti in «Stato
corrente». Record e documenti sono committati e pushati, il tag `v1.2.0` è messo. Restano:

1. **Su richiesta dell'utente**, se la vuole: la frase «Photo upload tested on
   Android.» nella descrizione dello store. Ora sarebbe vera, ma online c'è la variante B e rimetterla è una modifica pubblica.
2. **Le prove non fatte, quando capita**: l'aggiornamento sopra un'installazione esistente, con foto e impostazioni che restano (in
   emulatore restano, su un telefono vero non è mai stato visto: si guarda alla prossima release); il permesso negato e ridato; il
   resto dell'elenco in «Cose NON fatte».
3. **Batteria** (D190): rileggere `battery_impact` **lunedì 11/01/2027**, poi una volta al mese (`apps/galleria/store/LISTING.md` §8).
   Il 24/12/2026 era vuoto: «Not enough data yet». → 27/12/2026 (S24): ancora vuoto; stessa data anche per la 1.4.0.
4. **Se esce un difetto**: «Ritorno indietro (dalla 1.2.0)» in `apps/galleria/store/PUBLISH.md`, cioè «Mark Draft» dalla dashboard, e
   lo store torna alla 1.1.0 (mai provato). È un'azione pubblica: la decide l'utente.
5. **Blocco 2 (S21)**: → 26/12/2026: **fatto al banco** sul ramo `round2` («Stato corrente»). Prossimo il blocco 3, in testa a questa sezione (→ S22: fatto anche quello, il prossimo è il 4;
   → 27/12/2026, S23: fatto anche il 4, il prossimo è il 5).
   Per la domanda 11(b), ancora aperta: dopo la reinstallazione il file delle foto sull'orologio dell'utente è nuovo (`schema=0` all'avvio, poi scritto
   con lo schema 2), quindi lì non ci sono più dati di settembre da convertire. → 26/12/2026 (S22): chiusa, la conversione è tolta (D239).

→ 24/12/2026 notte (S20): dei cinque passi di D203 che stavano qui, commit e push, CI verde (run 51678281136) e publish sono fatti. La
**prova su Android con «Galleria Test» prima del publish non è stata fatta**, per scelta dell'utente (**D204**).
→ 25/12/2026 (S20): fatta dopo, con l'app dello store. La sonda `drawprobe`
sull'orologio vero (parte D del runbook) resta da fare e non riguarda la 1.2.0.

**Dal piano S19 (24/12/2026 sera), superato dove lo dicono le note.** Piano:
`docs/design/galleria-s19-piano-blocchi.md`. Per cominciare servono sette risposte
(testo completo in §5; fra parentesi l'opzione consigliata dall'orchestratore):

1. **riserva 4.33.1**: via anche dal disco o solo da setup, CI e documenti? (via anche dal disco, con il 4.17, a gate verde,
   tenendo una copia dell'archivio);
2. **quante release**? (due: la 1.2.0 con i permessi, poi il Round 2 con il numero successivo);
3. **pebble-tool 5.5.1**? (sì);
4. **prova sul telefono** a fine blocco 1? (sì, Android e iPhone, con il Pebble Time 2 aggiornato prima a PebbleOS 4.48.3);
5. **motivo accanto al permesso**? («To show today's steps on the watchface»);
6. **impatto sulla batteria**? (documentare, guardare la dashboard, ricontrollare due settimane dopo ogni release);
7. **conferma in blocco** di D164, D167, D170, D173–D180 e delle soglie di heap per piattaforma? (sì, accettando il valore di
   oggi di «Ora grande»).

→ 24/12/2026 (S20): **tutte e sette hanno risposta** (D185–D191). È passata l'opzione consigliata, tranne alla 4: prova **solo su
Android** (D188), l'iPhone resta non provato.

**Il blocco 1** passa al pebble-tool 5.5.1 e a un solo SDK, il 4.44 (via il 4.33.1 da setup e CI); mette in `package.json` il
manifest 2 con il permesso `Health`; aggiorna controlli, regole e testi dello store e congela il `.pbw` della **1.2.0**, senza
toccare né il C né la pagina. La **prova sul telefono del passo 1.6** (45–60 minuti dell'utente) blocca la release 1.2.0, **non**
i blocchi 2 e 3. Le domande 8–11 vanno chiuse prima del blocco 2, le 12–16 a fine blocco 3. → 24/12/2026 (S20): fatto al banco,
manca la prova. → 24/12/2026 notte (S20): 1.2.0 pubblicata senza la prova (D204); si fa con l'app dello store.
→ 25/12/2026 (S20): fatta, con i limiti detti sopra. → 26/12/2026 (S21): blocco 2 partito con «Procediamo con blocco 2»; la 8 e la 10
le ha chiuse l'orchestratore con l'opzione consigliata (D224, D225), la 9 e la 11 restano aperte per il blocco 3.
→ 26/12/2026 (S22): chiuse anche la 9, la 11 e le 12–16 (D238–D246).

**Dalla 1.1.0, ancora valido** (le note datate dicono che cosa assorbe il piano):

La procedura di `apps/galleria/store/PUBLISH.md` è completa: il 24/12/2026, su richiesta dell'utente, anche il record della
release è stato committato e pushato e il tag `v1.1.0` messo su `1885716`.

1. **Tenere d'occhio la release**, uscita senza prove su orologi e telefoni veri:
   - **provarla sul PT2 reale appena possibile** (l'orologio aveva PebbleOS 4.47.2 il 20/11/2026: la build 4.44 parte):
     dallo store. ⚠️ **Il resto di questa voce è storia: NON installare dal computer un `.pbw` con l'UUID vero (D193, note qui sotto).** Allora si
     pensava anche al `.pbw` pubblicato (copia in
     `~/galleria-gate/s18-2026-11-22/release/galleria_1.1.0.pbw`) e `pebble install <file> --phone <IP> --logs`; non con il
     `.pbw` 0.4.0 di `build_s8/`. Altri comandi in `apps/galleria/CLAUDE.md` §Comandi S8;
     → 24/12/2026 (S19-piano): diventa il **passo 1.6** del blocco 1, con «Galleria Test»: un `.pbw` installato dal computer
     con l'UUID vero stacca l'app dallo store. Intanto, in emulatore, la 1.1.0 parte su PebbleOS 4.48.3 (emery e flint);
     → 24/12/2026 (S20): il comando qui sopra con `galleria_1.1.0.pbw` **non si usa più** (D193); la prova è quella del runbook
     `docs/design/galleria-s20-prova-android.md`, che parte da una «Galleria Test» 1.1.0;
     → 24/12/2026 notte (S20): non fatta con «Galleria Test»; si prova la 1.2.0 presa dallo store (D204);
     → 25/12/2026 (S20): **fatta** sul Pebble Time 2 con PebbleOS 4.48.3: prima la 1.1.0 dello store, poi la 1.2.0;
   - **ascoltare le segnalazioni di chi resta su un firmware vecchio**: chi ha la 1.0.0 su PebbleOS ≤ 4.44.2 riceve
     l'aggiornamento da solo e la watchface non parte più; l'avviso ritorna finché non sceglie un'altra watchface o non
     aggiorna il firmware (S17 §3). L'unico ritorno indietro credibile è una release successiva (1.2.0) dalla build di
     riserva 4.33.1, mai provato come release (`store/PUBLISH.md`, «Ritorno indietro»).
     → 24/12/2026 (S19-piano): nel piano il numero 1.2.0 va al blocco 1 e la riserva cade (D181); la via resterebbe il tag
     `v1.1.0` compilato con l'SDK 4.33.1 e un numero mai usato (piano §6).
     → 24/12/2026 (S20): procedura in `store/PUBLISH.md`, «Ritorno indietro (dalla 1.2.0)»; provati l'archivio dell'SDK 4.33.1 e la
     build del tag, mai l'avvio di quel `.pbw` né il publish;

   Che cosa guardare nella prova:
   - **il mese della data** con il pack italiano e «Lingua» in automatico: «Dic», non «Dec»; nel log
     `ui_time: lang=0 … mon=t` (tabella di Galleria) oppure `mon=p` (mese preso dal pack);
     → 25/12/2026 (S20): **visto**, «Dic» e `mon=t`;
   - **le righe `batt:`**: una all'avvio e una a ogni cambio, non più una al minuto;
   - **la pagina aperta da un telefono**: mostra font, disposizione e intervallo che l'orologio ha davvero; un «Salva»
     senza toccare nulla non cambia l'orologio;
   - **«[album] impostazioni allineate all'orologio»** nel log: compare solo con un telefono che non ha mai salvato
     impostazioni proprie e solo se le sue sono diverse da quelle dell'orologio. Con il telefono di sempre è normale non
     vederla. Fra due telefoni che hanno entrambi salvato vince ancora l'ultimo che si collega (D134).
2. **Decisioni ancora aperte**, che S18 non ha preso:
   - **20 foto** (S15 §6): D142, D143, D145–D148, D150–D152; l'orchestratore le ha proposte per una 1.2.0 (il numero 1.1.0
     di D144 è andato a questa versione; se la 1.2.0 servisse per il ritorno indietro, passerebbero al numero dopo). Misure Z1–Z5 con 12 foto sull'orologio mai fatte (Z0 sì: PebbleOS 4.47.2);
     D154, la prova della 1.0.0 su un firmware recente, non è mai stata chiusa formalmente;
     → 24/12/2026 (S19-piano): le 20 foto sono **fuori** dai cinque blocchi, D143 è superata (il firmware minimo è già
     4.44.3), D154 è assorbita dal passo 1.6;
   - **D161**, commento con le nostre misure sulla issue #2106 (azione pubblica); **D158**, che cosa cancella davvero
     «rimuovi e reinstalla» con l'app 2.0.0 (i testi non lo promettono più, la verifica manca);
     → 24/12/2026 (S19-piano): D161 fuori dai blocchi, D158 si osserva nel passo 1.6;
     → 25/12/2026 (S20), per D158: dopo «disinstalla e reinstalla» erano vuoti sia l'orologio sia l'album del telefono (versione
     dell'app Pebble non letta);
     → 27/12/2026 (S23): ora l'Aiuto della pagina lo dice (D275): reinstallando si possono perdere le foto aggiunte, per tutti gli orologi;
   - proposte di S17 (§9): **(b)** manifest v2, dopo il gate della pagina sul telefono, e **(c)** `MINUTE_UNIT |
     HOUR_UNIT`, entrambe lasciate fuori dalla 1.1.0 dall'orchestratore; **(d)** togliere l'SDK 4.17;
     → 24/12/2026 (S19-piano): (b) e (d) assorbite dal blocco 1 (D182, D181), (c) è la domanda 11, nel blocco 3;
     → 24/12/2026 (S20): (b) fatta nel repo, (d) fatta; resta (c); → notte: (b) pubblicata con la 1.2.0;
     → 26/12/2026 (S22): **(c) chiusa**: l'utente accetta di aspettare al massimo un minuto (D240), resta `MINUTE_UNIT`;
   - **heap di «Ora grande»** su emery: 37.372 B liberi con Anton e **35.764 con Francois One** (il minimo misurato), sotto
     i 38 KB a cui D28 chiede di ridiscuterne (`PIANO.md` §7.1); la 1.1.0 è uscita così;
     → 24/12/2026 (S19-piano): domanda 7; → 24/12/2026 (S20): **chiusa**, l'utente accetta il valore di oggi (D191); soglie per
     piattaforma in D200: emery ≥ 40.000 B, «Ora grande» ≥ 35.000; flint ≥ 23.500 B, «Ora grande» ≥ 22.500;
     → 25/12/2026 (AF): valori della 1.2.0; con l'aspetto per foto valgono le soglie **D220** (`PIANO.md` §5);
   - **annunciate e non contestate**, mai confermate a parole: D163, D164, D167 (S17) e D169, D170, D173–D180 (S18).
     → 24/12/2026 (S19-piano): D163 rovesciata da D182 e D169 fatta cadere da D181 (in vigore finché il blocco 1 non è fatto);
     le altre nella domanda 7. → 24/12/2026 (S20): **chiusa**: D163 e D169 non valgono più, le altre sono confermate (D191).

   **Chiuse da S18**: D149 → D172 (modelli); D153 e in parte D158 → D176; D155 → D173; D156 → D174 e D178–D180;
   D157 → D175; D159 e D162 → D168; D165 → D170; D166 → D169; D160 (seconda scossa ignorata): l'utente ha scelto di lasciare
   tutto com'è.
3. **Restano da prima, quando l'utente vuole**: caricare dalla dashboard i tre `flint_screenshot_*` rifatti il 20/09
   (`apps/galleria/store/README.md`); **O5/O6 (F11)**, 2–3 h con il PT2 alla luce del giorno, conferma o correzione di
   D138/D140; la pagina su **iPhone** (tendina del font con il picker a ruota, URL con 5+ foto); il gate P01–P20 qui sotto.
   → 24/12/2026 (S19-piano): screenshot flint → passo 1.6 (e), dalla dashboard; O5/O6 fuori dai blocchi; pagina su iPhone →
   passo 1.6 (b), vuota e con 5 o più foto (rimedio, se non si apre: la compressione del passo 4.6); gate P01–P20 sostituito in
   parte dal passo 1.6, quello completo resta facoltativo.
   → 24/12/2026 (S20): il passo 1.6 si fa solo con Android (D188), quindi la pagina su **iPhone** resta non provata; gli screenshot
   flint sono nella parte E del runbook.
   → 27/12/2026 (S24): i tre screenshot flint sono **online**, caricati con la 1.4.0 (D281).

### Il gate sul telefono (runbook)

**Runbook: `docs/design/galleria-s13-ux4-gate-telefono.md`** (le prove sono scritte per la 0.4.0: oggi si fanno con il
`.pbw` della 1.1.0 su PebbleOS ≥ 4.44.3, vedi la nota S18 in testa al runbook). Prima le **11 domande** di §1.1 (telefoni
e versioni, album di partenza, foto del gate, tedesco temporaneo, persona non tecnica, tempo), poi le **20 prove
P01–P20** su Android e iPhone, con Claude al banco per install, log e screenshot via `--phone <IP>`. Un orologio e
due telefoni: fra Android e iPhone l'album va svuotato (**D134**, §0 del runbook).
→ 24/12/2026 (S20): anche qui dal computer si installa **solo «Galleria Test»** (D193), mai il `.pbw` della 1.1.0 o un altro con
l'UUID vero (nota S20 in testa a quel runbook). La prova che decide la 1.2.0 è un'altra, `docs/design/galleria-s20-prova-android.md`.
→ 24/12/2026 notte (S20): la 1.2.0 è uscita senza quella prova (D204); si prova l'app dello store, stesso documento. → 25/12/2026
(S20): fatta, con una foto sola; il gate P01–P20 resta da fare.

**P15 è la prova decisiva**: l'URL `data:` con 12 foto e miniature vere misura **221.703 caratteri su emery** e
198.020 su flint, contro i **138.249** aperti finora dall'iPhone. Se non regge, serve una sessione a parte per
l'**RLE delle maschere** (−28 k), in una release successiva (la 1.0.0 è già uscita).
→ 24/12/2026 (S19-piano): coperta in parte dal passo 1.6 (b); il rimedio previsto è il passo 4.6. → 24/12/2026 (S20): su iPhone non
si prova (D188); su Android il runbook arriva a 6 foto, non a 12.
→ 27/12/2026 (S23): l'URL è cresciuto. Con 12 foto e miniature vere 240.695 caratteri su emery, 217.012 su flint, 240.699 su gabbro (misura con la
pagina di 92.822 B, non rifatta a pagina finita).

La **0.4.0** (18/09) **e la 1.0.0** (20/09/2026) **sono già pubblicate**, su richiesta dell'utente e senza il gate completo,
e **il giro di release della 1.0.0 è completo**: titolo «Galleria», descrizione da 827 caratteri, 8 screenshot (record in
`apps/galleria/store/PUBLISH.md`). Anche la **1.1.0** e la **1.2.0** sono pubblicate (24/12/2026), senza il gate e con la descrizione nuova
online. → 27/12/2026 (S24): anche la **1.4.0**, senza il gate. I risultati del gate, quando si farà,
vanno in `apps/galleria/PIANO.md` §8 e in `docs/design/galleria-s13-ux-casual.md` §15.

## Da leggere a inizio sessione

1. `CLAUDE.md` (radice) e `apps/galleria/CLAUDE.md` — regole di progetto, regole di codice C, comandi; `apps/galleria/src/pkjs/CLAUDE.md` prima di
   toccare la pagina o il codice del telefono. Tutti e tre aggiornati a S24 (27/12/2026).
2. **Piano a sessioni: `apps/galleria/PIANO.md`** — §8 «Stato» dice quale fare, **una per volta**; §4 il
   dettaglio, §5 la tabella memoria, §6 le decisioni, §7 i problemi aperti.
3. `docs/design/galleria.md` (design; D1–D48, con D14–D19 e D29 in `apps/galleria/PIANO.md` §6) e
   `docs/design/galleria-s13-ux-casual.md` (D49–D135); per la 1.1.0 `docs/design/galleria-s18-release-110.md`
   (D168–D180); per la 1.2.0 `docs/design/galleria-s20-base-nuova-120.md` (D185–D204) e il piano
   `docs/design/galleria-s19-piano-blocchi.md` (D181–D184); per l'aspetto dell'ora foto per foto
   `docs/design/galleria-af-aspetto-per-foto.md` (D205–D222, la 1.3.0); per il Pebble Round 2
   `docs/design/galleria-s21-round2.md` (D223–D237, la foto) e `docs/design/galleria-s22-round2-ora.md` (D238–D259, l'ora; da leggere
   prima di toccare `ui_time.c`, `ui_time_rnd.h` o `storage.c`), `docs/design/galleria-s23-round2-pagina.md` (D260–D277, la pagina e i due
   orologi; da leggere prima di toccare `album.js`, `index.js`, la pagina o l'anteprima); per la release 1.4.0 `docs/design/galleria-s24-release-140.md` (D278–D286); indice di tutte le specifiche in `docs/design/README.md`.
   Richiesta iniziale: `docs/design/galleria-richiesta-iniziale.txt`.
4. `PIANO-SVILUPPO-PEBBLE.md` (§1 decisioni, §3 numeri, §7–§10 regole, §15 rischi aperti, §17 istruzioni) e
   `README.md` (§«Ripartire su un computer nuovo», §«Struttura»).

## Le sessioni fatte, una riga ciascuna

Esito e numeri in `apps/galleria/PIANO.md` **§8**; il dettaglio dei compiti in **§4**. Le sessioni marcate «§4» non
hanno una voce propria in §8 (sono più vecchie della sezione).

- **25/08/2026 — S0** scaffold, ricerca multi-agente, `docs/design/galleria.md` v1.1, D1–D4. (§4)
- **26/08/2026 — S1** motore ora, layout A, riga info, `timefmt.c` puro; statico 5.172 B. (§4)
- **27/08/2026 — S2** sfondo foto raw6/raw1, colore testo automatico, alone; `photo_prep.py` v1. (§4)
- **27/08/2026 — S3** layout B e cifre sprite da 3 font OFL; 12 strip `2BitPalette`. (§4)
- **28/08/2026 — S4** persist (manifest + chunk), rotazione stateless, shake. (§4)
- **29/08/2026 — S5a** sync lato orologio: protocollo, `sync_proto.c`, una sola inbox da 4.153 B. (§4)
- **29/08/2026 — S5b** sync lato telefono: album in `localStorage`, motore, dev server. (§4)
- **29/08/2026 — revisione post `/code-review`**: 15 finding, 14 corretti.
- **30/08/2026 — S6** config page vera (ES5 inlinata) e pipeline immagine byte-esatta.
- **30/08/2026 — S7** QA, memoria e perf: heap layout B 29.944 → 43.472 B, log asciugati, asset store.
- **30/08/2026 — S8 preparazione** (spec, runbook, build P/M/4.17) e **prima serata sul campo** con Android + PT2.
- **02–04/09/2026 — S8-perf** persist schema 2: avvio 2,7 s → 0,31–0,36 s su file nuovo, uscita 11–16 ms; poi
  la seconda tornata della sera (v1.9: shake solo in RAM, `OPEN_MS` nell'HELLO, avviso «si avvia lentamente»).
- **04/09/2026 sera — S8-stile** due font nuovi (Francois One, Staatliches) e «ora trasparente» a 4 stili.
- **05/09/2026 — revisione v1.9**: 37 finding confermati e corretti; test sul campo lo stesso pomeriggio.
- **05/09/2026 sera — S9-prep** foto demo CC0, listing e comando `publish` pronti, 17 residui riletti.
- **05/09/2026 ore 20:41 — S9 pubblicazione**: **0.1.0 beta** nello store Core, repo pubblico, tag `v0.1.0-beta`.
- **05/09/2026 notte — S10 multilingua** EN/IT/DE/FR su pagina e orologio; **0.2.0 pubblicata** alle 23:16.
- **06/09/2026 mattina — analisi** anteprima nella config page e lingue es/pt (13 decisioni per l'utente).
- **06/09/2026 mattina — S8b iPhone, primo test** (interrotto dopo 5 prove su 8): la pagina `data:` **si apre**
  su iOS fino a 128–138 k caratteri.
- **06/09/2026 mezzogiorno — S11** spagnolo e portoghese sulla pagina e sulla data dell'orologio (D39–D42).
- **06/09/2026 pomeriggio — S12** anteprima «onesta» della watchface nella config page (D43–D48); gate Android
  superato con 198–201 k caratteri di URL.
- **12–13/09/2026 — analisi S13** «config page per un utente casual»: diagnosi, 18 voci U-01…U-18, D49–D67.
- **13/09/2026 pomeriggio — UX-1** parole, test sbloccati, tripwire, budget (D68–D79; 126 chiavi).
- **13/09/2026 sera — UX-2** struttura e aspetto della pagina (D80–D103; 132 chiavi, anteprima 1:1).
- **13/09/2026 notte — UX-3** il flusso della foto: editor, footer a stati, ✕ a due tocchi (D104–D125; 135 chiavi).
- **14/09/2026 — UX-4** gate sul telefono preparato, note di design, documenti e store (D126–D133; zero C).
- **17/09/2026 — lettura pre-gate**: le tre lenti alte di UX-4 rieseguite, runbook e numeri corretti (D134–D135).
- **17–18/09/2026 — pulizia del repo**: copia pulita, screenshot un set per gate, indici `docs/design`/`docs/ricerca`.
- **18/09/2026 — release 0.4.0**: prova sul PT2 reale via Android, commit `6e79f6f` + tag `v0.4.0` + push,
  `pebble publish` 0.4.0 nello store; il titolo «Galleria» l'ha poi messo l'utente dalla dashboard, la
  descrizione è stata mandata il 19/09 sera.
- **18/09/2026 notte — screenshot extra dello store**: 7 screenshot in più (6 online; il settimo tolto il 19/09),
  regola release notes solo in inglese; sessione ricostruita il 19/09.
- **19/09/2026 — allineamento dei documenti**: stato dello store verificato sull'API (titolo ok, descrizione
  vecchia, 5+3 screenshot online), CI verde, `PIANO`/`CONTINUA-QUI`/`CLAUDE.md`/`store` allineati.
- **19/09/2026 sera — PATCH della descrizione + sesto screenshot tolto**: descrizione nuova online (794 car.),
  `emery_screenshot_6` cancellato (foto CC-BY-SA), `make_assets.py` a 8 screenshot; commit di fine sessione.
- **19/09/2026 sera/notte — S14, cinque feature per la v1.0**: «Ora in basso», intervalli 6 h/12 h, alone dal 15 %,
  «Ottimizza» di serie, via le frecce del font (D136–D141); provata sul PT2 reale; commit `dd628c0` + tag `v1.0.0`.
- **20/09/2026 00:14 — release 1.0.0** nello store con la descrizione da 827 caratteri (record in
  `apps/galleria/store/PUBLISH.md`, in testa); commit docs `74330ee`.
- **20/09/2026 — F28 (issue `coredevices/PebbleOS#2106`) + README e LISTING allineati alla 1.0.0**: commit `81d890a`.
- **20/09/2026 pomeriggio — `/code-review` su `81d890a` e correzioni**: 9 rilievi di coerenza (zero codice) applicati e
  verificati con 50 agenti; record della 1.0.0 unico in `store/PUBLISH.md`; issue #2106 corretta online (13:05 UTC).
- **20/09/2026 sera — screenshot flint dello store**: 190 candidate CC0/PD da Commons, 44 agenti, 24 finaliste + 8 varianti Atkinson in emulatore, pagina di confronto; scelte onda/Terra/gabbiano → `store/flint_screenshot_1..3.png` rifatti (demo dell'app invariate), da caricare dalla dashboard; archivio `~/galleria-gate/bw/`. (§8)
- **18/10/2026 — S15-analisi** firmware 4.37 → 4.41.2 e `main` letti per Galleria; fix di #2106 (PR #2289) verificata: in 4.40.0+; `%b` in inglese con pack it/fr/es/pt su 4.40+; proposte D142–D154 (20 foto dietro gate a runtime, 1.1.0); nessun codice. (§8)
- **20–21/11/2026 — S16-analisi** fix di #2106 verificata su codice, emulatore (A/B 4.39.0/4.40.0) e PT2 reale con PebbleOS 4.47.2 (`open=12ms`, foto 12–14 ms con 4 foto); changelog 4.42 → 4.47.2 letti; mesi in inglese col pack italiano; proposte D155–D161; nessun codice; committata il 21/11/2026 (`docs/design/galleria-s16-firmware-2026-11.md`).
- **21–22/11/2026 — S17 migrazione della toolchain**: pebble-tool 5.2.0 + SDK 4.44 attivo (fw dell'emulatore 4.44.3), release ancora con il 4.33.1 (D162); gate prima/dopo: C identico, statico 29.408 / 29.296 B (+108), 77 screenshot su 85 identici, 12 flussi PKJS su 12; build 4.44 solo da fw 4.44.3; D162–D167 da confermare con l'utente; committata il 24/12/2026 con S18 (`27fbced`), CI a due SDK verde al primo giro (`docs/design/galleria-s17-toolchain-2026-11.md`). (§8)
- **22/11 + 24/12/2026 — S18 Galleria 1.1.0**: release con l'SDK 4.44 (solo PebbleOS ≥ 4.44.3, D168), mese della data in automatico, impostazioni dell'orologio nell'HELLO per il telefono nuovo, batteria senza ridisegni inutili, testi di aiuto; statico 29.952 / 29.840 B; test host, build e collaudi in emulatore verdi; D168–D180; committata il 24/12/2026 (`27fbced`, CI verde), nessuna prova sull'orologio reale (→ 25/12/2026: vista sul Time 2 dell'utente, S20) (`docs/design/galleria-s18-release-110.md`). (§8)
- **24/12/2026 14:17 — release 1.1.0** nello store con `pebble publish --pbw` e la descrizione da 887 caratteri (record in
  `apps/galleria/store/PUBLISH.md`, in testa); tag e commit del record solo su richiesta dell'utente → 24/12/2026: fatti, tag `v1.1.0`
  su `1885716`.
- **24/12/2026 sera — S19-piano**: piano in cinque blocchi (S20–S24) e due release, 1.2.0 e release Round 2; D181–D184 dell'utente, 16 domande aperte, nessun codice; ricerca, verifica e rilettura con 19 agenti Opus, orchestratore Fable (`docs/design/galleria-s19-piano-blocchi.md`).
- **24/12/2026 notte — S20, blocco 1, base nuova**: solo SDK 4.44, pebble-tool 5.5.1, manifest 2 con `Health`, gate e controlli nel repo, runbook Android; 1.2.0 come file congelato, numeri uguali alla 1.1.0, banco verde (72 scatti, 12 flussi); D185–D191 dell'utente, D192–D203 dell'orchestratore; committata e pushata la notte stessa su richiesta dell'utente, insieme al piano S19 (`7b88741`, CI verde); **1.2.0 pubblicata alle 23:36** su richiesta dell'utente, senza la prova sul telefono (D204); **provata nella notte sul 25/12 con l'app dello store** su Pebble Time 2 (PebbleOS 4.48.3) e Android, nessun difetto, aggiornamento sopra un'installazione esistente non visto; record in `apps/galleria/store/PUBLISH.md`, committato e pushato il 25/12/2026 su richiesta dell'utente (`16dfa97`), tag `v1.2.0` messo su `7b88741` lo stesso giorno (`docs/design/galleria-s20-base-nuova-120.md`). (§8)
- **25/12/2026 — AF, aspetto dell'ora foto per foto**: funzione nuova (non era una regressione: mai esistita), riga «Vale per» nella pagina e una parola di 16 bit per foto sull'orologio; statico 31.512 / 31.400 B, 149 chiavi, pagina 90.798 B; test, build e gate definitivo (`af2a`/`af2f`) verdi; D205–D221; versione **1.3.0** (D222), committata e caricata su GitHub il 26/12/2026 su richiesta dell'utente, non pubblicata, mai provata su hardware (`docs/design/galleria-af-aspetto-per-foto.md`). (§4, §8)
- **26/12/2026 — S21, blocco 2, la foto sul Pebble Round 2**: ramo `round2`, versione 1.4.0 in lavorazione (D223); formato foto raw6r da 40.680 B su orologio, telefono e strumenti, `gate_round.sh` ed `elf_equiv.py`; gabbro 31.092 B di statico e 42.996 B di heap, emery e flint identici alla 1.3.0; D224–D237 dell'orchestratore; solo in emulatore, ora ancora fuori posto, non pubblicata (`docs/design/galleria-s21-round2.md`). (§4, §8)
- **26/12/2026 — S22, blocco 3, l'ora dentro il cerchio del Pebble Round 2**: le tre disposizioni ad almeno 6 px dal bordo, codice rotondo in `ui_time_rnd.h`, primo test su PC di `ui_time.c`, build di prova per la robustezza; via la conversione dei dati di settembre (−632 B di statico su ogni orologio); statico 30.880 / 30.768 B, gabbro 30.688 B; Time 2 e 2 Duo 119 scatti su 119 identici, Round 2 verde (`s22r2`, 0 problemi in 2.593 s), robustezza verde sulle tre piattaforme; D238–D247 dell'utente, D248–D259 dell'orchestratore; solo in emulatore, **non committata** (D241), non pubblicata (`docs/design/galleria-s22-round2-ora.md`). (§4, §8)
- **27/12/2026 — S23, blocco 4, la pagina sul telefono per il Pebble Round 2**: ritaglio quadrato con il cerchio, anteprima e miniature rotonde, foto raw6r uguale al byte a `photo_prep.py`; due orologi sullo stesso telefono (campo `due` dell'album, 12 posti in comune); via l'avviso «si avvia lentamente», Aiuto nuovo; pagina 93.085 B, 148 chiavi; C non cambiato, emery e flint identici a `rif-s22`; anteprima controllata pixel per pixel contro il C dentro `make -C test`; passi nuovi `P`, `D` e `F6.flint` e regressione finale (`s23r`, `s23a`, `s23f`) verdi in emulatore; D260–D262 dell'utente, D263–D277 dell'orchestratore; solo in emulatore, **non committata** (D241), non pubblicata (`docs/design/galleria-s23-round2-pagina.md`). (§4, §8)
- **27/12/2026 — S24, blocco 5, release 1.4.0**: controllo sulle informazioni private, blocchi 3 e 4 committati (`5d816b3`), `round2` unito a `main`, rilettura dell'insieme senza rilievi sul codice, file congelato collaudato in emulatore su PebbleOS 4.44.3 e 4.48.4 e sopra la 1.2.0; **1.4.0 pubblicata alle 20:17** su richiesta dell'utente dal commit `2e48dc8` (CI verde, tag `v1.4.0`), con 12 screenshot e la descrizione da 1.072 caratteri; nessuna riga di codice cambiata; D278–D280 dell'utente, D281–D286 dell'orchestratore; **senza prova dal vivo** (D279: la fa l'utente con l'app dello store), Round 2 provato solo in emulatore; record in `apps/galleria/store/PUBLISH.md` (`docs/design/galleria-s24-release-140.md`). (§4, §8)

## Fase 0, ambiente, verifiche in emulatore

- **Ambiente e ripartenza su un computer nuovo**: `README.md` §«Ripartire su un computer nuovo» e
  `tools/setup-env.sh` (idempotente). Versioni e procedura verificata: `PIANO-SVILUPPO-PEBBLE.md` §5;
  ricerca sulla piattaforma e sulla toolchain in `docs/ricerca/` (indice in `docs/ricerca/README.md`).
  → 22/11/2026 (S17): versioni di oggi pebble-tool 5.2.0 (dipendenze fissate da `tools/pebble-tool-constraints.txt`),
  SDK 4.44 attivo e 4.33.1 per le release; `tools/setup-env.sh` provato da zero su home finte (70–75 s, uscita 0;
  seconda corsa 3,6–3,8 s); dettaglio in `docs/design/galleria-s17-toolchain-2026-11.md` §1 e §8.
  → 24/12/2026 (S18): stesse versioni; il 4.33.1 non è più l'SDK delle release ma la build di riserva (D168, D169).
  → 24/12/2026 (S20): versioni di oggi **pebble-tool 5.5.1** (stesso file di vincoli, rifatto) e **solo SDK 4.44**; `setup-env.sh`
  provato da zero su una home finta (45,8 s, seconda corsa 3,6 s), mai come aggiornamento da un tool più vecchio.
- **Smoke test (24/08/2026, `apps/hello-emery`)**: `pebble build` (statico 833 B), install e screenshot su emery
  200×228, flint 144×168 e gabbro 260×260 (`docs/fase0/hello-emery-*.png`): tutti e 7 gli emulatori dell'SDK
  4.33.1 ci sono e `flint`/`gabbro` funzionano (la FAQ ufficiale ne elenca 5).
- **Sonda di memoria (24/08/2026, `apps/heapprobe`, emulatore SDK 4.33.1)**: `heap_bytes_free()` a `main`
  **129.680 B** su emery (1.368 B statici, build report 129.704 B) e **64.144 B** su flint (1.364 B statici,
  build report 64.172 B) → modello **heap ≈ 131.072 − statico − 24 B** (emery) e **65.536 − statico − 28 B**
  (flint), confermato; `malloc` massima riuscita **124 KiB** su emery e **32 KiB** su flint (128 KiB e 64 KiB →
  `NULL`), `GBitmap` full-screen −45.640 B (8 bit) / −3.400 B (1 bit); log completi in
  `docs/fase0/heapprobe-*.log`, sintesi in `PIANO-SVILUPPO-PEBBLE.md` §3. ❓ Da ripetere sull'orologio reale
  (atteso identico: stesso `Kconfig`). → **Rimisura del 21–22/11/2026 (S17, SDK 4.44, emulatore fw 4.44.3)**:
  `heap_bytes_free()` a `main` **129.568 B** su emery e **64.040 B** su flint (1.476 / 1.472 B statici, +108 B per
  l'avvio nuovo dell'SDK); `malloc` massima e `GBitmap` full-screen invariati. I numeri qui sopra restano la misura della
  Fase 0 (SDK 4.33.1, fw 4.33.2); hello-emery con il 4.44: 944 B statici.

## Cose NON fatte / da fare a mano

- **Dal blocco 5 (S24, 27/12/2026)**, elenco anche nella specifica `docs/design/galleria-s24-release-140.md`:
  - **nessuna prova su orologi o telefoni veri prima del publish** (D279). La fa l'utente con l'app dello store: aggiornamento sopra l'installazione
    esistente, foto e impostazioni rimaste, pagina che si apre, aspetto per foto («Prossimo passo»);
  - **nessun Round 2 vero** (D184, D242, D260): mai visti resa dello schermo, tempi di disegno e di sync, consumo, pagina con un Round 2 vero collegato.
    Lo store lo dichiara: «tested only in the emulator»;
  - **trattino al posto dei passi alle 00:00**, un minuto al giorno su tutti e tre gli orologi: in una versione successiva (D273, D280);
  - **descrizione vuota nella sola voce `gabbro`** dell'API dello store: quella generale c'è e si vede; lasciata così (D286);
  - **regressione completa in emulatore non rifatta** (`gate_core.sh`, `gate_flows.sh`, `gate_round.sh` intero): vale quella finale di S23, sugli stessi sorgenti;
  - **con il file congelato non provati**: pagina delle impostazioni, Quick View, scossa, 12 ore, album da 12 foto, aggiornamento dalla 1.2.0 su flint. Li
    coprono i passi di S23, con build dagli stessi sorgenti;
  - due scritture lente isolate durante le sync sulla 4.48.4 (un chunk da 290 ms su emery, uno da 291 ms su gabbro; foto arrivate intere): causa non indagata;
  - iPhone mai provato con questa versione; gate P01–P20 mai fatto; 12 foto sul polso mai misurate;
  - il ramo **`round2`** resta su GitHub: cancellarlo spetta all'utente.
- **Dal blocco 4 (S23, 27/12/2026)**, elenco completo nella specifica `docs/design/galleria-s23-round2-pagina.md` §6.5 e §11:
  - **commit e push** dei blocchi 3 e 4 (D241): solo su richiesta dell'utente; intanto vale la copia di sicurezza («Dove sta il lavoro»);
    → 27/12/2026 (S24): fatto, `5d816b3` (D278); pubblicati con la 1.4.0;
  - **nessun Round 2 vero e nessun telefono vero**: la pagina con il Round 2 è provata solo in Firefox e in un motore WebKit da banco. In emulatore
    arriva dal dev server, non da un URL `data:` come sul telefono;
  - **lunghezza dell'URL**: su Time 2 e Round 2 è già ad album vuoto (212.275 e 212.276 caratteri) più lungo del massimo mai aperto su un telefono vero
    (209.247, Android; 138.249 su iPhone). Non ci si aspetta un guasto, ma non è provato;
  - **su iPhone** entrano 3 foto del Round 2 per Salva: è un calcolo, mai provato;
  - **trattino dei passi alle 00:00** (D273): difetto vecchio, non corretto; su un orologio vero non è mai stato guardato;
    → 27/12/2026 (S24): non si corregge nella 1.4.0 (D280);
  - **limiti dichiarati dei due orologi**: 12 posti e impostazioni generali in comune; due orologi dello stesso tipo si comportano come prima; in casi
    rari una foto gira sull'orologio ma non ha la sua tessera nella pagina (per farla comparire: togliere la foto che la copre, salvare, riaprire);
  - **testi nuovi in sei lingue**: mai riletti da un madrelingua;
  - quattro commenti del C citano ancora l'avviso tolto (`storage.c` due, `storage.h`, `sync_proto.c`): si riscrivono quando il C cambierà.
- **Dal blocco 3 (S22, 26/12/2026)**, elenco completo in `apps/galleria/PIANO.md` §7.1:
  - **commit e push** (D241): solo su richiesta dell'utente; intanto vale la copia di sicurezza («Dove sta il lavoro»);
    → 27/12/2026 (S24): fatto, `5d816b3` (D278); pubblicati con la 1.4.0;
  - **nessun Round 2 vero** (D184, D242): il margine di 6 px dal bordo è una scelta prudente, non una misura del vetro;
  - **la pagina non conosce il Round 2** (blocco 4): niente foto dalla pagina e niente anteprima rotonda;
    → 27/12/2026 (S23): fatto;
  - **un file dei dati di settembre** provato solo nei test host; che cosa rimanda poi il telefono è letto nel codice, non eseguito;
  - **difetto minimo e vecchio (di S10) su Time 2 e 2 Duo, non corretto**: in «Ora grande», durante una sync, la barra di «k/n» perde una riga
    in fondo allo schermo. Si corregge quando il loro C cambierà di proposito;
  - **mai visti in emulatore**:
    - testo grande con Bebas e con Staatliches; una sync con la Quick View aperta; il contatore di «Ora grande» con un font diverso da Francois
      One; la Quick View a `4:08`, `4:08 PM` e `00:03` (`GATE_PIENO=1`, mai lanciato);
    - sulla 4.48.3: sync, testo grande, lingue, batteria, riavvio; → 27/12/2026 (S24): sync di 2 foto vista sulla 4.48.4, il resto no;
    - la batteria al 100 % **in carica**, che nell'emulatore non esiste (il firmware dice `100% chg=0 plug=1`);
    - i log del primo avvio a freddo di `T8` e `R6`, non giudicati perché l'app viene reinstallata dopo il riscaldamento (lo stesso avvio è
      giudicato negli altri passi);
    - chiamate di I/O negate oltre la quarta, e creazioni negate con l'album pieno o con aspetti per foto: solo su PC;
  - se la creazione del layer della watchface fallisce lo schermo resta **bianco, senza nessuna riga d'errore** (D257; visto solo facendola
    fallire apposta).
- **Dal blocco 2 (S21, 26/12/2026)**, elenco completo in `apps/galleria/PIANO.md` §7.1:
  - **nessun Round 2 vero**: mai visti tempi di disegno, resa dello schermo, leggibilità al bordo, tempi di sync, consumo;
  - **l'ora è fuori posto** (blocco 3) e **la pagina non conosce il Round 2** (blocco 4); → 26/12/2026 (S22): l'ora è a posto, la pagina no;
    → 27/12/2026 (S23): a posto anche la pagina;
  - i tempi di disegno sono solo stimati (foto intera 3,3–4,4 ms su PebbleOS 4.44.3); una prima misura
    si può fare già adesso sul Pebble Time 2 con la sonda `drawprobe` (passo D del runbook S20, voce del blocco 1 qui sotto);
    l'hook dentro Galleria (blocco 3) servirà per misurare il codice vero su un Round 2;
    → 26/12/2026 (S22): fra le build di prova del blocco 3 quell'hook non c'è; senza un Round 2 vero né tester (D242) nessuno lo userebbe;
  - la maschera del cerchio (`rnd: tab` nel log) va ricontrollata a ogni SDK nuovo.
- **Dalla sessione AF (25/12/2026)**, elenco completo in `apps/galleria/PIANO.md` §7.1:
  - niente è stato provato su orologi o telefoni veri (Time 2, Pebble 2 Duo, Android, iPhone), né nella WebView di Android;
  - la pagina con molte foto: l'URL ad album vuoto è già di 207.624 caratteri (massimo aperto finora: 209.247 su
    Android, 138.249 su iPhone); con 12 foto non è stato ricalcolato;
    → 27/12/2026 (S23): ricalcolato, i numeri sono in «Prossimo passo», alla voce P15;
  - in emulatore: aspetti ricevuti dal telefono su flint, aspetto cambiato con la Quick View aperta, ExtraLarge con aspetti misti;
  - un riavvio ordinato dell'app visto una sola volta su flint con la bozza del C, mai più rivisto: causa ignota;
  - nessun set di scatti di AF in `docs/design/galleria/`; traduzioni nuove mai rilette da un madrelingua.
- **Dal blocco 1 (S20, 24/12/2026)**:
  - **1.2.0 su telefono e orologio veri**: provata il 25/12/2026 con l'app dello store («Stato corrente»). **Non visti**:
    l'**aggiornamento sopra un'installazione esistente**, con foto e impostazioni che restano; il permesso `Health` **negato e
    ridato**; più di una foto e l'album da 12; Quick View; «Ora grande»; Pebble 2 Duo. Non lette: la versione dell'app Pebble e
    l'eventuale scritta «(installata manualmente)»;
    → 27/12/2026 (S24): dalla 1.2.0 alla 1.4.0 l'aggiornamento è a posto in emulatore (emery); dal vivo si guarda ora («Prossimo passo»);
  - **sonda `drawprobe`** sul Pebble Time 2 vero: parte D di `docs/design/galleria-s20-prova-android.md`;
  - **`battery_impact`** da rileggere lunedì 11/01/2027 (D190);
  - **iPhone non provato** (D188): la pagina con molte foto resta un'incognita, e la descrizione dello store non lo nomina;
  - **aggiornamento con `tools/setup-env.sh`** su una macchina che ha già il tool 5.2.0: prova non eseguita, serve il consenso
    dell'utente all'installazione in una home isolata;
  - **corsa di pypkjs 3.1.0** con PebbleOS 4.48 (D195): mai segnalata a monte; serve la conferma dell'utente, e il testo deve
    dichiarare che l'ha scritto Claude;
  - **durate con `time_ms`** (`OPEN_MS` compreso): su un firmware con secondi e millisecondi sfasati possono uscire 1000 ms più
    lunghe, oppure 0 (dedotto, non provato). Nessun codice cambiato: voce per il blocco che tocca il C;
    → 26/12/2026 (S22): il blocco 3 non l'ha toccata, resta aperta;
  - mai eseguiti: «Mark Draft», il «Ritorno indietro» per intero, la sync di 12 foto sulla 4.48.3, il passo
    `variants` del gate con gli script corretti;
  - **nessun set di scatti di S20** in `docs/design/galleria/` (piano §3, regola 1): sono identici al pixel a quelli della 1.1.0 e
    restano in `~/galleria-gate/s20-2026-12-24/banco/s20b`.
- **Gate sul telefono di UX-4** (P01–P20, serve l'utente): vedi «Prossimo passo» qui sopra.
- **1.1.0 su orologio e telefono veri** (24/12/2026, pubblicata senza questa prova): niente è stato provato fuori dall'emulatore e dai test host; gli slot
  alti (D179) e il PKJS riavviato a pagina aperta (D180) solo nei test host. Elenco in `galleria-s18-release-110.md` §10.
  → 25/12/2026 (S20): avvio, data con il pack italiano, pagina e una foto visti sul Time 2 e su Android; D179 e D180 restano solo nei
  test host.
- **O7, batteria 48 h**: mai misurata (in `docs/design/galleria-s8-risultati.md` §O7 c'è solo la lettura a 0 h
  del 30/08; le colonne 24 h e 48 h sono vuote). L'unico dato è il consumo ordinario del 30/08–02/09:
  78–79 % → 65 %, cioè 4,3–5,5 %/giorno (≈ 18–23 giorni per carica).
- **O11, Pebble 2 Duo (flint) reale**: mai provato (tabella vuota in `galleria-s8-risultati.md` §O11).
- **`apps/heapprobe` sull'orologio reale**: `PIANO-SVILUPPO-PEBBLE.md` §15 #1.
- **S8 sul campo, passi 6–12** (rotazione/shake, build M, BT/aereo, 20 foto con card e LUT, D5 4.17) e **test 6–8
  di S8b iPhone**: `apps/galleria/PIANO.md` §4 S8 e `galleria-s8-risultati.md` §S8b. Le card dei passi 9–10 si
  generano con `tools/gen_test_cards.py` in `~/galleria-gate/cards/` (il 30/08 erano state mostrate all'utente
  come pagina privata, «opzione B» scelta da lui).
- **Touch in emulatore col mouse** mai provato e **`tools/pbltouch.py` mai scritto**: oggi **non serve** — nessuna
  app del repo usa il touch (nessun `PBL_TOUCH`/`touch_service_*` in `apps/*/src`). Resta aperto solo se l'utente
  vuole provarlo (`PIANO-SVILUPPO-PEBBLE.md` §15 #11, `docs/ricerca/gap-3-emulatore-touch.md`).
- **Default «Legacy Apps»** (scaled vs centered) in Settings → Display dell'emulatore emery: mai controllato
  (`PIANO-SVILUPPO-PEBBLE.md` §15 #12).
- **Già fatte, non più in sospeso**: S8 sul campo (30/08, 04/09 sera e 05/09 pomeriggio, Android + PT2 con
  PebbleOS 4.36.2) e S8b iPhone (06/09); config page aperta su telefono vero: Android dal 30/08 (98.555 car.),
  poi il 05/09 (117.206) e il 06/09 (198–201 k, gate S12); iPhone il 06/09 (128–138 k); CI eseguita e verde dal
  30/08/2026 (la CI a due SDK di S17 ha girato per la prima volta il 24/12/2026 su `27fbced`: verde).
- **SDK** (dal 24/12/2026, S20, D185): **un solo SDK, il 4.44**, per sviluppo, emulatore (fw 4.44.3), test, CI e release dello
  store (D168: fw ≥ 4.44.3). Le attese di `tools/pbw_info.py` per la 1.4.0 (e per la 1.2.0) sono in `apps/galleria/store/PUBLISH.md`. Le API nuove
  del 4.44 si possono usare.
  Il 4.33.1 (riserva di D169) e il 4.17 sono stati **tolti dal disco il 24/12/2026 alle 20:38**, a banco verde, con i dati dei loro
  emulatori. L'archivio del 4.33.1 è in `~/galleria-gate/s20-2026-12-24/sdk-archivio/` (`LEGGIMI.md`), **provato** in una home
  isolata: installazione in 21 s e tag `v1.1.0` compilato (29.844 / 29.732 B). Il backup
  `~/pebble-toolchain-backup-2026-11-21/` è intatto: non toccarlo.
  Se si cambia SDK: prima `pebble kill` (il tool riusa un emulatore vivo di un'altra versione); `pebble sdk install <ver>` attiva
  da solo l'SDK che installa: sempre versione esplicita (mai `latest`) e `TMPDIR` sotto la home, poi riattivare il 4.44. Ogni SDK ha
  la sua cartella dati (`~/.local/share/pebble-sdk/<ver>/<piatt>/`: flash e `localStorage` ripartono vuoti) e `pebble wipe` tocca
  solo quella dell'SDK attivo.
- **Dati dell'emulatore 4.44 azzerati** (24/12/2026, S19-piano): le prove hanno svuotato emery, flint e gabbro (orologio e album
  del «telefono»); copia di com'erano, solo per emery e gabbro (flint non c'è), in
  `~/galleria-gate/s19-2026-12-24/verifica/permessi/backup-emu-4.44/`. → 26/12/2026 (S21): anche `gate_round.sh` fa
  `pebble wipe`: l'album dell'emulatore si dà sempre per perso.
- **Git/GitHub**: repo **pubblico** `https://github.com/Rediro-MC/galleria-da-polso` (MIT, rami `main` e, dal
  26/12/2026, `round2`, dal 27/12/2026 unito a `main`; remote `origin`); identità git «Rediro» impostata **solo in questo repo** (su un altro computer va rifatta). Non
  versionati: `tools/sdk-docs/` e `tools/pebble-watchface-agent-skill/` (riclonarli con `tools/README.md` §1–2),
  `~/galleria-gate/` (foto e script dei gate), build, log e screenshot di lavoro.

## Struttura del repository

Una sola fonte: **`README.md` §«Struttura»** (e `PIANO-SVILUPPO-PEBBLE.md` §6 per le convenzioni). L'albero che
stava qui era fermo a S8 e in più punti sbagliato: è stato tolto invece di essere mantenuto in tre copie.

## Scoperte sull'emulatore non scritte altrove

Il resto delle scoperte operative (comandi, insidie, `pebble kill && pebble wipe`, `dbm.dumb`, `emu-bt-connection`
che non consegna l'evento…) sta in `CLAUDE.md` di radice e in `apps/galleria/CLAUDE.md`. Qui restano quelle che
non compaiono altrove, o che conviene avere sotto mano:

- **pypkjs** (29/08/2026, S5b): `XMLHttpRequest` verso `localhost` funziona, `block_private_addresses` non è
  attivo; `pebble emu-app-config` apre l'URL di `Pebble.openURL` con `?return_to=http://localhost:<porta>/close?`
  e consegna a `webviewclosed` la query grezza (≤ 64 KB). → 22/11/2026 (S17, pypkjs 3.0.4, fw 4.44.3): `/close?`
  accetta al più **65.514 B** di query (HTTP 200 e `webviewclosed`); da 65.515 B risponde 414 e `emu-app-config`
  resta appeso.
- **`pebble emu-set-content-size`** (26/08/2026, S1) ha effetto **al riavvio dell'app** (`preferred_content_size()`
  1/2/3 loggato). → Confermato il 22/11/2026 su fw 4.44.3: il comando chiude l'app e porta al launcher; al riavvio
  `cs=3 band=110`.
- **Immagini QEMU delle release dalla 4.48.0** (24/12/2026, S19-piano): il pebble-tool 5.2.0 non ci parla («Connected, but the
  watch didn't answer.»: sembra un rifiuto dell'app e non lo è), perché il protocollo Pebble passa solo dalla console; la
  procedura con `--qemu localhost:<porta>` vale fino alla 4.47.x. Per passi e Quick View servono le immagini
  `sdkshell_qemu_*`: sulle `qemu_*` i comandi rispondono 0 senza effetto. Ponte usato per provare la 1.1.0 sulla 4.48.3:
  `~/galleria-gate/s19-2026-12-24/verifica/fw-4483/ponte.py`.
  → 24/12/2026 (S20): con il **tool 5.5.1** si usa **`tools/gate/fw_release.sh`** (`start <piatt> <cartella immagini>
  [--ritardo 40]`, `stato`, `stop <istanza>|tutti`): avvia il QEMU con le immagini `sdkshell_qemu_*` di una release e stampa i comandi
  `pebble … --qemu` pronti. Provato con la 4.48.3: emery e flint con Galleria, gabbro solo con la sonda (→ 26/12/2026, S21: anche con Galleria, dai sorgenti del repo, nelle tre disposizioni e con le sole foto demo: passo R6 di `tools/gate/gate_round.sh`; non la sync né il riavvio). `--ritardo 40` serve alla sync delle foto (D195), e il
  dev server va avviato prima dell'installazione. `pebble kill` non conosce questi QEMU: si chiudono con `stop`. Istruzioni in
  `tools/gate/README.md`, «Firmware più nuovo di quello dell'SDK». `ponte.py` non serve più.
  → 27/12/2026 (S24): provata anche la **4.48.4** (uscita il 26/12/2026), con la 1.4.0 su emery, flint e gabbro, sync compresa; immagini in
  `~/galleria-gate/fw-img/v4.48.4/`.
- **Avviso su `localhost` con il manifest 2** (24/12/2026, S20): pypkjs 3.1.0 scrive a ogni avvio del PKJS `WARN: localhost is on
  the local network…`, ma la richiesta parte lo stesso. È atteso e riguarda solo il dev server: **mai** aggiungere `LocalNetwork`.
- **`time_ms` sfasato** (24/12/2026, S20): con il fw 4.44.3 in QEMU secondi e millisecondi non scattano insieme (scarto costante
  per avvio, visti 361, 521 e 742–747 ms); con PebbleOS 4.48.3 in QEMU sì. Su un orologio vero non è mai stato misurato.
- **Lo spazio dell'emulatore finisce** (26/12/2026, S22): dopo molte installazioni e sync senza `pebble wipe` ogni foto è rifiutata con `NO_SPACE`
  (`storage: write key … -> -6`) e poi un'installazione dà «App install failed.». La flash dell'emulatore non restituisce le pagine dei file
  cancellati, nemmeno dopo `pebble kill`. **È dell'emulatore, non dell'app né dell'orologio vero** (letto nel sorgente del firmware, non misurato).
  Rimedio: `pebble wipe`. Su gabbro bastano circa sette sync complete di 12 foto. `gate_round.sh` conta le pagine libere e avvisa; `gate_core.sh` e
  `gate_flows.sh` no. Conto e spiegazione in `tools/gate/README.md`.
- **Passi azzerati al cambio di data** (26/12/2026, S22): dopo un `emu-set-time` che cambia giorno il firmware azzera i passi al primo minuto che
  scocca davvero, non all'arrivo del comando: un `emu-steps` dato prima va perso e la riga info mostra «0». Prima la data, poi si aspetta un
  minuto che scocca, poi i passi. L'azzeramento a mezzanotte è giusto: l'insidia è solo l'ordine dei comandi.
- **pypkjs tiene una copia dell'ultimo `.pbw` di ogni piattaforma** (27/12/2026, S23): sta in `~/.local/share/pebble-sdk/4.44/<piatt>/app_cache/`.
  All'avvio a freddo l'orologio rilancia la watchface e pypkjs fa partire **quel** JavaScript, prima dell'installazione e fuori dal log. Se è di una versione
  vecchia può riscrivere l'album: una 1.2.0 toglie le foto del Round 2. **È dell'emulatore, non del telefono vero.** Conta quando si copia il
  `localStorage` da una piattaforma all'altra per provare «un telefono, due orologi»: `gate_round.sh` (passi `D`) toglie quella copia da solo.
- **`page_px` di F6** (`tools/gate/gate_flows.sh`) cambia anche con la versione di Firefox: da solo non è una regressione.
- **File `.lock-waf*`** (24/12/2026, S20): waf ci scrive tutto l'ambiente della shell, token compresi, a ogni build, anche nelle
  copie di lavoro del gate. Mai copiarli, allegarli o pubblicarli.
- **Manifest 1 con `usesPermissions` non compila** con l'SDK 4.44: per tornare al manifest 1 va tolto anche `usesPermissions`.
- **API pubblica dello store dietro una cache** (24/12/2026, S20; non riguarda l'emulatore): dopo il publish della 1.2.0 l'indirizzo
  senza parametri ha dato la 1.1.0 ancora per alcuni minuti (`s-maxage=300`), mentre con un parametro qualunque in coda (`?nc=1`) ha
  dato subito la 1.2.0. Anche `pebble app-update` **senza opzioni**, che legge soltanto, mostrava subito la release; con `--name` o
  `--description` invece **scrive subito**. Quindi dopo un publish non si rilancia: si guarda in uno di questi due modi.
- **Numeri dell'orologio vero** (25/12/2026, S20; non riguarda l'emulatore): 1.2.0 dello store sul Pebble Time 2 con PebbleOS 4.48.3.
  Heap dopo il primo render **41.300 B**, uguale all'emulatore; 41.380 a fine sync; prima chiamata persist `open=1–3 ms` (148 ms una
  sola volta, su un file nuovo, dopo la prima reinstallazione, con una versione non nota); **una foto in 1,6–1,7 s** (1.552 ms con la 1.1.0, 1.719 con la 1.2.0: 9 messaggi, conferme fra 65 e
  466 ms), riletta in 13 ms. Con il pack italiano vero e la lingua in automatico il mese viene dalla tabella di Galleria (`mon=t`, D173).
