# Indice di `docs/design`

Documenti di progettazione della watchface **Galleria** (`apps/galleria`), in ordine di sessione. Il flusso di lavoro
resta quello dei `CLAUDE.md`: si parte da `docs/CONTINUA-QUI.md` e da `apps/galleria/PIANO.md`, i documenti qui sotto
sono il dettaglio. Gli screenshot stanno in `galleria/` (politica e licenze in `galleria/README.md`).

**Stato**: *vivo* = si legge e si aggiorna ancora · *storico* = sessione chiusa, si legge per capire perché una cosa
è come è · *bozza sospesa* = scritta e mai usata, in attesa di una decisione dell'utente.

**Alias delle sessioni**: le sessioni che il `PIANO.md` chiama **UX-1, UX-2, UX-3, UX-4** stanno tutte nei file
`galleria-s13-*` (S13 = la config page per un utente non tecnico): UX-1 in §12, UX-2 in §13, UX-3 in §14, UX-4 e la
lettura pre-gate del 17/09 in §15 di `galleria-s13-ux-casual.md`; il gate sul telefono di UX-4 ha un file suo.

| Documento | Sessione / data | Stato | Che cosa contiene / dove cercare oggi |
|---|---|---|---|
| `galleria-richiesta-iniziale.txt` | S0 · 25/08/2026 | storico | La richiesta dell'utente com'è arrivata, prima di ogni decisione. Il seguito è in `galleria.md` §1–§2 |
| `galleria.md` | design · v2.0, 14/09/2026 (banner e §2/§3.1 aggiornati il 19/09/2026 con S14; banner, §1, §2 e §4–§10 il 25/12/2026 con AF, la 1.3.0, non ancora pubblicata; il 26/12/2026 con S21 e S22, la foto e l'ora sul Round 2, ramo `round2`; il 27/12/2026 con S23, la pagina per il Round 2 e i due orologi; → la 1.3.0 e il Round 2 sono usciti con la 1.4.0, pubblicata il 27/12/2026, S24) | **vivo** | Il design: decisioni **D1–D13, D20–D28, D31–D48**, modello dati, protocollo, budget, wireframe. §«Dove vivono le decisioni» dice in quale file stanno le altre |
| `galleria-s6-config-page.md` | S6 · v1.1, 30/08/2026, aggiornato fino a UX-4 | **vivo** | Config page: sorgenti, inliner, budget della pagina, stato nell'hash, contratti dei test. Aggiornato dalle sessioni che toccavano la pagina fino a S22, **non** da S23: per editor e tessere del Round 2, foto di un altro orologio, Aiuto e avviso tolto vale `galleria-s23-round2-pagina.md` §4, §6 e §7 |
| `galleria-s7-qa.md` | S7 · 30/08/2026 | storico | QA, memoria e perf in emulatore, primi asset dello store. Nota in testa: brief congelato, foto demo e listing sono andati altrove |
| `galleria-s8-hardware.md` | S8 · v1.1, 30/08/2026 | storico | Specifica dell'orologio reale: obiettivi O1–O11, righe di log, criteri di decisione. §9 rimanda ai risultati e al gate di oggi |
| `galleria-s8-runbook-android.md` | S8 · 30/08/2026 | **vivo** (parziale) | Le tre vie di collegamento (§0–§1), le test card e il **glossario delle righe di log** (§5). Per il gate della 0.4.0 si usa il runbook di UX-4; per la prova della 1.2.0 `galleria-s20-prova-android.md` (S20) |
| `galleria-s8-risultati.md` | S8 e S8b · 30/08–06/09/2026, riletto il 14/09 | **vivo** | I numeri misurati sull'**orologio vero** (Android e iPhone) di S8/S8b; quelli del 20/11/2026 su PebbleOS 4.47.2 (persist dopo la fix di #2106) stanno in `galleria-s16-firmware-2026-11.md` §2.3. Le celle vuote sono misure mai fatte; qui finiscono anche gli esiti del gate UX-4 |
| `galleria-s8-stile.md` | S8-stile · 04/09/2026 | storico | Font Francois One e Staatliches, «ora trasparente», ombra 3D: decisioni **D20–D26** (le versioni di D25 in §1) |
| `galleria-s9-pubblicazione.md` | S9-prep · 05/09/2026 | storico | Preparazione al rilascio: foto demo CC0, listing, licenza, residui riletti, decisioni U1–U7 (U8 e U9 solo in `apps/galleria/PIANO.md` §6). Esito e numeri di oggi in `apps/galleria/store/` |
| `galleria-s9-issue-pebbleos.md` | S9-prep · 05/09/2026, verificata e pubblicata il 20/09/2026 | **pubblicata upstream il 20/09/2026 come [coredevices/PebbleOS#2106](https://github.com/coredevices/PebbleOS/issues/2106)** | Analisi del persist di PebbleOS con file e riga, mandata a `coredevices/PebbleOS` su conferma esplicita dell'utente; contiene anche la sezione «Verifica del 20/09/2026» con le sette correzioni alla bozza |
| `galleria-s10-i18n.md` | S10 · 5–6/09/2026 | **vivo** | Multilingua: decisioni **D31–D38** e il **glossario §3**, che una tripwire (`tools/galleria_gloss_check.py`) confronta con `i18n/messages.json` a ogni `make -C test` |
| `galleria-s11-analisi-anteprima-lingue.md` | analisi · 06/09/2026 | storico | Analisi chiusa: le domande hanno risposta in D39–D42 e D43–D48. Restano unici i fatti misurati (pack CLDR, terser, livelli e costi) e il §6 «drift documentale» |
| `galleria-s11-lingue-es-pt.md` | S11 · 06/09/2026 | **vivo** (D39–D42) | Spagnolo e portoghese sull'orologio e nella pagina: enum delle lingue, date dei pack, separatore delle migliaia |
| `galleria-s12-anteprima.md` | S12 · 06/09/2026 | **vivo** (D43–D48) | Anteprima della watchface dentro la config page: tetto della pagina, URL in base64, maschere delle cifre, che cosa mostra |
| `galleria-s13-ux-casual.md` | S13 / UX-1…UX-4 · 12–17/09/2026 (§16 del 19/09/2026) | **vivo** | Il rifacimento della pagina per un utente non tecnico: lessico (§2), struttura (§3), decisioni **D49–D135** e l'esecuzione di ogni sessione (§12–§15) |
| `galleria-s13-ux4-gate-telefono.md` | UX-4 · 14/09/2026, riscritto il 17/09 | **vivo** (utile a release uscita: la 0.4.0 il 18/09/2026, la 1.0.0 il 20/09/2026, la 1.1.0 e la 1.2.0 il 24/12/2026, la 1.4.0 il 27/12/2026 sono uscite senza il gate; il prossimo passo è in `docs/CONTINUA-QUI.md`) | Le venti prove P01–P20 sul telefono vero con la release in store (oggi la 1.4.0), da fare quando l'utente vuole; i risultati vanno in §3, poi in `PIANO.md` §8. → 24/12/2026 (S20): dal computer si installa solo «Galleria Test» (D193); la prova della 1.2.0 ha il suo runbook, `galleria-s20-prova-android.md` |
| `galleria-s14-feature-v1.md` | S14 · 19/09/2026 | **vivo** | Le cinque feature della v1.0 e le decisioni **D136–D141**: «Ora in basso» (`layout 2`, geometria in §2.3), via le frecce del font, «Ottimizza» spuntata di serie, intervalli 6 h e 12 h, alone ≥ 15 %, lessico delle tre disposizioni. §0 ordine di lavoro, §2–§6 contratti per file, §8 gate in emulatore; gli esiti e i numeri finali stanno in `apps/galleria/PIANO.md` §4–§5 |
| `galleria-s15-firmware-2026-10.md` | S15-analisi · 18/10/2026 | **vivo** (analisi, nessun codice) | Firmware PebbleOS 4.37 → 4.41.2 e `main` letti commit per commit: che cosa tocca Galleria per release; la fix della issue #2106 (PR #2289, in **4.40.0+**) verificata sul codice, con i limiti residui e le stime dei tempi; vincoli e piano per alzare le foto da 12 a **20** dietro un gate sul firmware (**proposte D142–D154**, non prese; §7 verifica adversariale, con il finding «mesi in inglese su 4.40+ con pack it/fr/es/pt» confermato alle fonti); correzioni ai nostri documenti (§5). → 24/12/2026 (S18): D149 ha risposta (D172) e D153 è presa (D176); le 20 foto restano aperte, fuori dalla 1.1.0 |
| `galleria-s16-firmware-2026-11.md` | S16-analisi · 20–21/11/2026 | **vivo** (analisi, nessun codice) | Firmware PebbleOS 4.42 → 4.47.2 e `main` letti dai changelog per Galleria (§1 tabella delle release, §3 che cosa ci tocca); la fix della issue #2106 verificata su codice, emulatore (A/B sulle immagini QEMU delle release) e **PT2 reale con 4.47.2** (§2); osservazioni dal campo del 20/11, fra cui il primo «Salva» da un telefono nuovo che riporta le impostazioni di fabbrica (§4); **proposte D155–D161**, non prese (§5); correzioni ai nostri documenti (§7.1). → 24/12/2026 (S18): **D155, D156 e D157 prese** (D173, D174, D175), D158 attenuata (D176), D159 superata (D168), D160 scartata per la 1.1.0; resta aperta D161 |
| `galleria-s17-toolchain-2026-11.md` | S17 · 21–22/11/2026 | **vivo** (ambiente, nessun codice C; committata il 24/12/2026, `27fbced`) | Migrazione a **pebble-tool 5.2.0 + SDK 4.44** per lo sviluppo: ambiente prima/dopo (§1), gate prima/dopo con C identico al byte e +108 B di footprint (§2), **firmware minimo** di una build 4.44 = **4.44.3**, visto in emulatore con quello che vede l'utente (§3), manifest v1/v2 (§4), affermazioni dei documenti riverificate su fw 4.44.3 (§6), insidie (§7), modifiche al repo (§8); **decisioni D162–D167 prese dall'orchestratore, da confermare con l'utente** (release ancora con il 4.33.1, D162) e proposte (a)–(d) non applicate (§9); che cosa di S16 è superato (§11). → 24/12/2026 (S18), sul §9: **D162 rovesciata per le release** da D168 (proposta (a) presa: dalla 1.1.0 release con il 4.44), D165 aggiornata da D170, D166 da D169; (b) e (c) fuori dalla 1.1.0, (d) aperta. → 24/12/2026 (S20): (b) presa (manifest 2, D182), (d) decisa con D185 (4.33.1 e 4.17 tolti dal disco il 24/12/2026) |
| `galleria-s18-release-110.md` | S18 · 22/11 e 24/12/2026 | **vivo** (1.1.0 **pubblicata il 24/12/2026**, record in `apps/galleria/store/PUBLISH.md`; codice in `27fbced`; → 25/12/2026 (S20): prima prova su un Pebble Time 2 vero, breve, in `galleria-s20-base-nuova-120.md` §5.9) | La versione **1.1.0**, da leggere prima di provarla, di farne una release successiva o di toccare HELLO e impostazioni: decisioni dell'utente (§1); che cosa cambia (§2: mese della data in automatico, impostazioni con un telefono nuovo, evento batteria, testi della pagina, pulizie); contratto del protocollo (§3: tupla `SETTINGS` nell'HELLO, specchio, fusione al Salva); verifiche e collaudi (§4–§5); numeri (§6); residui e limiti (§7); release con l'SDK 4.44, solo PebbleOS ≥ 4.44.3: esito della pubblicazione, rischio e testi dello store (§8); **decisioni D168–D180** (§9); prove mancanti su orologio e telefoni veri (§10); conduzione della sessione (§11) |
| `galleria-s19-piano-blocchi.md` | S19-piano · 24/12/2026 | **vivo** (piano, nessun codice; le domande 1–7 di §5 hanno risposta dal 24/12/2026 sera, **D185–D191** in `galleria-s20-base-nuova-120.md` §1; → 26/12/2026 (S21): blocco 2 fatto al banco; la 8 e la 10 le ha chiuse l'orchestratore, D224 e D225; → 26/12/2026 (S22): blocco 3 fatto al banco (collaudo di gabbro verde, `galleria-s22-round2-ora.md` §10.1); la 9, la 11 e le 12–16 hanno la risposta dell'utente, **D238–D246**: **nessuna domanda del piano è più aperta**; prossimo il blocco 4; → 27/12/2026 (S23): blocco 4 fatto, `galleria-s23-round2-pagina.md`; → 27/12/2026 (S24): blocco 5 fatto, **1.4.0 pubblicata**, `galleria-s24-release-140.md`: **il piano è concluso**) | Il piano dei prossimi **cinque blocchi, sessioni S20–S24**, e delle due release: **da leggere prima di ciascun blocco**. Blocco 1 (S20) un solo SDK, permessi nuovi e scheda dello store → 1.2.0 (pubblicata il 24/12/2026); blocchi 2–5 (S21–S24) Pebble Round 2 (`gabbro`) → release con il numero dopo la 1.3.0, che dal 26/12/2026 è dell'aspetto per foto (D222): è la **1.4.0** (D223), pubblicata il 27/12/2026, che porta anche l'aspetto per foto (D247). **Decisioni dell'utente D181–D184** (§1: solo firmware nuovo, permessi nuovi, impatto sulla batteria — lo misura lo store, non si può promettere —, Round 2 senza prove dal vivo); fatti accertati (§2), regole comuni (§3), blocchi con passi e gate (§4), 16 domande per l'utente (§5), vie d'uscita dopo una release (§6), che cosa ne è delle decisioni aperte (§7), rischi (§8), conduzione della sessione (§9). Le scelte tecniche sono proposte dell'orchestratore, non decisioni |
| `galleria-s20-base-nuova-120.md` | S20 · 24/12/2026 | **vivo** (blocco 1 **fatto al banco** il 24/12/2026, committato e pushato la notte stessa su richiesta dell'utente; la **1.2.0 è pubblicata** dal 24/12/2026, D204; **prova con l'app dello store fatta il 25/12/2026** su Android e Pebble Time 2, superata per ciò che è stato visto: esiti e limiti in §5.9) | Specifica del **blocco 1**, zero C e zero modifiche alla pagina, verso la **1.2.0**: decisioni **D185–D204** (§1: un solo SDK, pebble-tool 5.5.1, prova solo su Android, «Galleria Test», soglie di memoria per piattaforma), contratti per catena (§2: tool e CI, `pbw_info.py`, manifest 2 con il permesso `Health`, gate ripetibile in `tools/gate/`, prova della pagina con la CSP dell'app, file congelato, testi dello store), gate del blocco e della release (§3), che cosa resta fuori (§4), **risultati** (§5: file congelato e «Galleria Test» con i loro SHA-256, banco, strumenti, rimozione degli SDK, sonda del Round 2, stato dei gate, punti aperti, pubblicazione, prova con l'app dello store) |
| `galleria-s20-prova-android.md` | S20 · 24/12/2026 | **vivo** (la 1.2.0 è uscita il 24/12/2026 prima della prova, D204; **prova con l'app dello store fatta il 25/12/2026, in parte**: esiti in `galleria-s20-base-nuova-120.md` §5.9; i passi con «Galleria Test» non sono mai stati eseguiti; → 27/12/2026 (S24): la stessa sezione è il modello per la prova della **1.4.0**, che spetta all'utente, D279) | La prova sul telefono scritta per decidere la release 1.2.0: Android e Pebble Time 2 con PebbleOS 4.48.3, per l'utente con Claude al computer. Si installa **solo «Galleria Test»** (D193), mai un `.pbw` con l'identità della Galleria vera. Preparazione (§0), **«Prova con l'app dello store (dal 24/12/2026)»**, subito dopo il §0: è quella fatta il 25/12/2026, senza installare niente dal computer; poi file (§1), passi A–E (§2), ripristino (§3), esiti e criteri che bloccano la release (§4) |
| `galleria-af-aspetto-per-foto.md` | AF · 25/12/2026 (fuori dal piano S19, prima del blocco 2) | **vivo** (è la versione **1.3.0**, su GitHub dal 26/12/2026; mai uscita da sola: è nello store dal 27/12/2026 dentro la **1.4.0**, D247; costruita e provata su host e in emulatore, mai su un orologio o un telefono veri) | Specifica dell'**aspetto dell'ora foto per foto**: ogni foto può avere le sue Disposizione, Font, Stile cifre e Colore dell'ora. Premessa (§0: non è una regressione, la funzione non era mai esistita), **decisioni D205–D222** (§1), contratti dell'orologio (§2: `look.h`, persist, MSG 13), del telefono (§3) e della pagina (§4: «Vale per»), prove (§5), rischi (§6), domande per l'utente (§7), triage degli scettici (§8), **esito, numeri, prove mancanti e residui (§9)** |
| `galleria-s21-round2.md` | S21 · 26/12/2026 (blocco 2 del piano S19) | **vivo** (uscito con la **1.4.0**, pubblicata il 27/12/2026; provato solo in emulatore, mai su un Pebble Round 2 vero) | Specifica del **blocco 2**: la **foto** sul Pebble Round 2 (`gabbro`, 260×260 rotondo), dal telefono all'orologio. L'ora nel cerchio è del blocco 3 (→ S22: riga qui sotto), la pagina del blocco 4 (→ S23: due righe qui sotto). **Decisioni D223–D237** (§1; D223 dell'utente, le altre dell'orchestratore), fatti accertati (§2), definizione esatta del **formato foto 3, «raw6r»**, e tabella delle righe del cerchio (§3), orologio (§4), telefono (§5), strumenti (§6), test (§7), gate e soglie di memoria di gabbro (§8), limiti dichiarati (§9), risultati (§10) |
| `galleria-s22-round2-ora.md` | S22 · 26/12/2026 (blocco 3 del piano S19) | **vivo** (uscito con la **1.4.0**, pubblicata il 27/12/2026; provato solo su PC e in emulatore, mai su un Pebble Round 2 vero) | Specifica del **blocco 3**: l'**ora dentro il cerchio** del Pebble Round 2 nelle tre disposizioni. La pagina è del blocco 4 (→ S23: riga qui sotto). **Decisioni D238–D259** (§1: D238–D247 dell'utente, con le sue parole e le letture da confermare, → 27/12/2026 (S23): chiuse da D260–D262; D248–D259 dell'orchestratore), fatti accertati (§2), **geometria** riga per riga e margine dal bordo (§3), orologio e build di prova (§4), via la conversione dei dati di settembre (§5), strumenti e test (§6), robustezza (§7), gate (§8), limiti dichiarati (§9), risultati (§10) |
| `galleria-s23-round2-pagina.md` | S23 · 27/12/2026 (blocco 4 del piano S19) | **vivo** (uscito con la **1.4.0**, pubblicata il 27/12/2026; provato solo su PC e in emulatore, mai su un Pebble Round 2 né su un telefono veri) | Specifica del **blocco 4**: la **pagina sul telefono** per il Pebble Round 2, i **due orologi sullo stesso telefono** e la fine dell'avviso di avvio lento. **Da leggere prima di toccare** `album.js`, `index.js`, la pagina, `pipeline.js`, `preview.js` o i testi. **Decisioni D260–D277** (§1: D260–D262 dell'utente, con D243 e D244 di S22; D263–D277 dell'orchestratore), fatti accertati (§2), formato 3 in JavaScript (§3), editor, tessere e nomi (§4), anteprima rotonda e **oracolo dei pixel** (§5), **campo `due` dell'album** e ritorno alle versioni vecchie (§6), Aiuto e testi (§7), telefono, dev server e strumenti (§8), test (§9), gate (§10), limiti dichiarati (§6.5 e §11), risultati (§12) |
| `galleria-s24-release-140.md` | S24 · 27/12/2026 (blocco 5 del piano S19) | **vivo** (**1.4.0 pubblicata** il 27/12/2026 alle 20:17; record in `apps/galleria/store/PUBLISH.md`; prova dal vivo con l'app dello store da fare, spetta all'utente) | Il **blocco 5**: la release 1.4.0. **Decisioni D278–D286** (D278–D280 dell'utente, D281–D286 dell'orchestratore), che cosa è stato fatto e provato, che cosa no. **È il documento da cui partire per lo stato di oggi della 1.4.0**, insieme al record della release |
| `galleria/` | tutte | **vivo** | Gli screenshot citati per nome dai documenti, un set per gate. `galleria/README.md` ha la politica della cartella e le licenze delle immagini |

Tolto il **17/09/2026**: `galleria-s9-r10-sync-b.diff`, la patch dell'indicatore di sync in layout B (R10), applicata
al codice fin dal 05/09/2026. Resta nella storia git, nel commit `87a4562` che l'aveva introdotta.

Aggiunto il **27/12/2026** (S24, blocco 5): `galleria-s24-release-140.md` (D278–D286; la **1.4.0 è pubblicata**). I documenti più vecchi restano
come sono; che cosa ne è superato:
- S19 §4: il blocco 5 è fatto. La riga del passo 5.3 «mai `--replace-screenshots`» è rovesciata da **D281**; la prova 5.2 è saltata (**D279**, dell'utente,
  la deroga prevista da **D197**): si fa con l'app dello store.
- S22 e S23: i commit rinviati da **D241** sono fatti, chiesti dall'utente (**D278**); **D261** (unione in `main`) è fatta; la domanda di **D273** (trattino dei passi alle 00:00)
  ha risposta: si corregge in una versione successiva (**D280**).
- S21, S22, S23 e AF: dove dicono «ramo `round2`», «in lavorazione» o «non pubblicata», oggi vale: su `main`, nello store dal 27/12/2026.

Aggiunto il **27/12/2026** (nell'albero di lavoro del ramo `round2`, allora non committato): `galleria-s23-round2-pagina.md` (sessione S23, blocco 4;
D260–D277; versione 1.4.0 in lavorazione, non pubblicata). I documenti più vecchi restano come sono, con una nota datata; che cosa ne è superato:
- S22 §1: le letture da confermare sono chiuse dall'utente (**D260–D262**); **D243** e **D244**, che erano lavoro del blocco 4, sono fatte.
- S21: **D237**, chiusi i residui «la pagina non sa del Round 2» e «due orologi»; **D231** resta vera per chi ha un orologio solo, a meno del
  campo `due`; **D232** è precisata da **D270** (una foto tonda mandata dalla pagina è accettata sempre, `--formats` serve solo alle foto
  date dal dev server).
- S19 §4: il blocco 4 è fatto. Restano il blocco 5 e l'unione in `main`, a blocchi finiti e su richiesta dell'utente (**D261**).
- AF §7: la domanda 1 (anteprima delle foto già salvate) è chiusa, resta **D213** (**D262**); la 3 (bordo di contrasto per foto) resta senza
  risposta, e il bordo resta generale.
- S18: **D176** è superata da **D269** e **D275** dove parla dell'avvio lento e della reinstallazione. Nei documenti più vecchi (`galleria.md`
  D27, S6, S13) tutto ciò che descrive l'avviso «si avvia lentamente» e l'opzione `--open-ms` è storia: non ci sono più.
- S20: **D196** (prova della pagina con la CSP dell'app) si fa ora per tutti e tre gli orologi (**D271**).

Aggiunto il **26/12/2026** (nell'albero di lavoro del ramo `round2`, non committato): `galleria-s22-round2-ora.md` (sessione S22, blocco 3;
D238–D259; versione 1.4.0 in lavorazione, non pubblicata). I documenti più vecchi restano come sono, con una nota datata; che cosa ne è superato:
- S21: **D236** è chiusa da **D248**; **D229** resta con un riferimento nuovo, `rif-s22` (**D250**), perché emery e flint non sono più
  identici alla 1.3.0 (**D239**); le soglie di **D235** restano (**D256**).
- S19: le domande 9 e 11–16 di §5 hanno risposta; cadono i passi 3.6 e 4.7 (**D242**); le righe e le fasce stimate in §2.4 sono sostituite
  da quelle della specifica §3.
- AF: la 1.3.0 non esce da sola, esce tutto con la 1.4.0 (**D247**); le due domande di AF §7 sono rinviate (lettura dell'orchestratore, da
  confermare con l'utente; → 27/12/2026 (S23): quella sull'anteprima è chiusa da **D262**).
- `galleria.md` §4: i dati dello schema 1 non si leggono più (**D239**, **D255**).
- S17 §9, proposta (c) (`MINUTE_UNIT | HOUR_UNIT`): scartata dall'utente (**D240**).

Aggiunto il **26/12/2026** (sul ramo `round2`; su `main` non c'è): `galleria-s21-round2.md` (sessione S21, blocco 2; D223 e seguenti;
versione 1.4.0 in lavorazione, non pubblicata). I documenti più vecchi restano come sono; che cosa ne è superato:
- S19 §4, passo 2.1: le soglie di memoria per il Round 2 sono quelle di **D235** (specifica §8.3); in S19 §5 le domande 8 e 10 sono
  chiuse da **D224** e **D225**, scelte dell'orchestratore.
- S19 §2.4 e la bozza della specifica S21 fuori dal repo: le stime dei tempi di disegno che valgono sono quelle della specifica §9; la definizione del formato foto 3 è quella della §3 (**D226**,
  **D227**).

Aggiunto il **25/12/2026**: `galleria-af-aspetto-per-foto.md` (sessione AF, D205–D222; versione 1.3.0, non ancora pubblicata). I documenti più vecchi restano
come sono; che cosa ne è superato quando la funzione uscirà:
- S20 §1: le soglie di memoria di **D200** valgono per la 1.2.0; per il codice di oggi ci sono quelle di **D220** (`galleria.md` §8).
- S18 §3: l'HELLO passa da 146 a 177 B e le messageKeys da 17 a 18 (**D208**; `galleria.md` §5). Specchio e fusione a tre vie non cambiano.
- S12: la pagina supera l'avviso soft di **D43** (accettato, **D212**), il tetto resta; l'anteprima «onesta» di **D46** resta anche per le foto
  già salvate (**D213**).

Aggiunti il **24/12/2026** (S20, blocco 1; la 1.2.0 è pubblicata dalla notte stessa): `galleria-s20-base-nuova-120.md` (specifica,
D185–D204) e `galleria-s20-prova-android.md` (runbook della prova su Android; la prova con l'app dello store è del 25/12/2026, esiti nella specifica §5.9). I documenti più vecchi restano come sono;
che cosa ne è superato:
- S18 §9: **D169** cade (build di riserva 4.33.1: via da setup, CI, documenti e disco, D185) e con lei «niente API nuove del
  4.44»; **D170** resta, con le attese della 1.2.0 (manifest 2, permesso `Health`, piattaforme, UUID con
  `--expect-uuid`: specifica §3 e D201); il numero 1.2.0 non è più quello del ritorno indietro (D194).
  **D168** (firmware minimo 4.44.3) resta.
- S17 §9: **D163** (`"manifestVersion": 1`) è rovesciata da D182 e D189; **D166** (CI a due SDK) è superata dalla matrice
  con il solo 4.44; il pin di D164 passa a pebble-tool 5.5.1 (D187).
- S16 §2.2 e §2.5: la procedura per avviare le immagini QEMU delle release vale fino a PebbleOS **4.47.x**; dalla 4.48
  l'emulatore risponde solo sulla console, e per i passi e la Quick View servono le immagini `sdkshell_qemu_*`.
  La prova sulla 4.48.3 si rifà con `tools/gate/fw_release.sh` (D202; istruzioni in `tools/gate/README.md`).
- `galleria.md` §2: la soglia di guardia di **D28** è sostituita dalle soglie per piattaforma di **D200**
  (→ 25/12/2026, AF: e queste da **D220**).
- `galleria-s13-ux4-gate-telefono.md` e `galleria-s8-runbook-android.md`: le installazioni dal computer si fanno solo con
  «Galleria Test» (D193); lo dice una nota in testa a ciascuno.

Aggiunto il **24/12/2026** (sera): `galleria-s19-piano-blocchi.md` (piano dei blocchi S20–S24, nessun codice; D181–D184
decise dall'utente, il resto sono proposte da confermare). Quando il blocco 1 verrà eseguito, D181 farà cadere **D169**
(build di riserva 4.33.1) e D182 rovescerà **D163** (`"manifestVersion": 1`); fino ad allora le regole dei `CLAUDE.md`
restano quelle di oggi. Che cosa ne è delle altre decisioni aperte di S15, S16 e S17: §7 del piano.
→ 24/12/2026 (S20): il blocco 1 è fatto al banco, D169 è caduta e D163 è rovesciata (nota qui sopra).
→ 24/12/2026 notte (S20): la 1.2.0 è pubblicata (D204).
→ 25/12/2026 (S20): la 1.2.0 è provata con l'app dello store, con i limiti scritti nella specifica S20 §5.9.

Aggiunto il **24/12/2026**: `galleria-s18-release-110.md` (Galleria 1.1.0, D168–D180). Supera in parte documenti più
vecchi, che restano come sono: S17 §9 (**D162** rovesciata da D168 per le release: il 4.33.1 diventa la build di riserva,
D169; D165 e D166 aggiornate da D170 e D169), S16 §5 (D155–D157 prese, D159 superata), S15 §6 (D149 e D153) e
`galleria-s13-ux-casual.md` per i testi dell'Aiuto (**D85** superata da D176).

Aggiunto il **22/11/2026**: `galleria-s17-toolchain-2026-11.md` (migrazione della toolchain; D162–D167 prese
dall'orchestratore e da confermare con l'utente). Da quel documento (§11): il punto 11 di S16 §3.2 (firmware minimo di
una build 4.44, «non verificato») è verificato — 4.44.3 —, D159 è superata per l'ambiente e confermata per le release
(D162), e le immagini QEMU delle release si avviano anche con il QEMU dell'SDK 4.44; S16 resta com'è.

Aggiunto il **21/11/2026**: `galleria-s16-firmware-2026-11.md` (analisi dei firmware 4.42 → 4.47.2 e misura della fix
della issue #2106 sull'orologio; nessuna decisione presa: D155–D161 sono proposte). Da quel documento (§7.1): le stime
«da misurare» di `galleria-s15-firmware-2026-10.md` §2 hanno ora una prima misura reale e l'A/B in emulatore, e il
firmware del PT2 è noto (4.47.2); il 21/11/2026 sono stati corretti anche il rimando di S15 §1 e la nota di S15 §7.5; le altre correzioni a S15 e agli altri documenti non sono ancora state applicate.

Aggiunto il **18/10/2026**: `galleria-s15-firmware-2026-10.md` (analisi dei firmware 4.37 → 4.41.2 e della fix della
issue #2106; nessuna decisione presa: D142–D154 sono proposte). Da quel documento: la sezione «Verifica del 20/09/2026»
di `galleria-s9-issue-pebbleos.md` va letta con la correzione di §5.1 (nella lettura in sequenza dei chunk il firmware
vecchio faceva **un** cammino di catena per chunk, non quattro: il corpo pubblicato della issue resta com'è).

Aggiunto il **19/09/2026**: `galleria-s14-feature-v1.md` (sessione S14). Le sue decisioni ne rovesciano o
rivedono altre più vecchie — D138 rovescia **D6** (`galleria.md` §2), D137 rovescia **U-10/D63/D87** e D141 tocca
il lessico di **D54/D96** (`galleria-s13-ux-casual.md` §16), D140 fissa la soglia di **D7** e chiude **R11** senza
O5 (`galleria-s8-risultati.md` §O5), D136 aggiunge una disposizione all'anteprima di **D46**
(`galleria-s12-anteprima.md`) e alla pagina (`galleria-s6-config-page.md`, «Revisione S14»): i documenti vecchi
restano come sono, con una nota datata che rimanda qui.
