# Galleria — piano dei prossimi blocchi: solo firmware nuovo, permessi nuovi, impatto sulla batteria, Pebble Round 2

> **S19-piano, 24/12/2026. Piano, nessun codice.** Chiesto dall'utente subito dopo la pubblicazione della 1.1.0: «prepara
> piano in 2–5 blocchi», senza modificare nulla adesso. Quattro temi: (1) basta SDK e firmware vecchi, (2) gestione nuova
> delle autorizzazioni di Pebble, (3) «impatto sulla batteria» nella scheda dello store, (4) Pebble Round 2, senza un
> orologio per provarlo. Modelli: regola D172 (Fable orchestra e scrive il C dell'orologio, Opus fa tutto il resto).
>
> **Come leggere**: §0 il riassunto, §4 i blocchi, §5 le decisioni che servono dall'utente. I fatti di §2 vengono da due
> giri di agenti Opus: 8 di ricerca e 9 di verifica (sorgenti di PebbleOS, dell'app mobile e del pebble-tool, API dello
> store, SDK 4.44, prove in emulatore con una sonda C scritta dall'orchestratore). Rapporti ed evidenze, fuori dal repo:
> `~/galleria-gate/s19-2026-12-24/` (`<tema>/REPORT.md` e `verifica/<tema>/REPORT.md`).
> Stati: **[V]** visto nel sorgente o provato, **[P]** dedotto, **[N]** non verificato. Nessuna prova su orologi o telefoni veri.
>
> **Parole usate**: `emery` = Pebble Time 2, `flint` = Pebble 2 Duo, `gabbro` = Pebble Round 2; *manifest* = la scheda dei dati dell'app dentro il
> file che si installa (`.pbw`); *PKJS* = la parte di Galleria che gira sul telefono; *heap* = memoria libera sull'orologio; *sonda* = piccola app di prova
> che misura; *72 scatti e 12 flussi* = i controlli automatici già usati per la 1.1.0 (schermate confrontate al pixel, scambi telefono-orologio);
> *lenti e scettici* = agenti che cercano difetti e agenti che provano a smentirli.

> → **24/12/2026 (S20)**: l'utente ha risposto alle domande 1–7 («Procediamo con blocco 1») e il blocco 1 è cominciato. Le
> risposte sono le decisioni **D185–D191**, riassunte in §5; le scelte dell'orchestratore per il blocco sono **D192–D203**.
> Tutto in `galleria-s20-base-nuova-120.md` §1, che per il blocco 1 è **la specifica da seguire**; il runbook della prova 1.6 è
> `galleria-s20-prova-android.md`. Il testo qui sotto resta quello della sera del 24/12; le domande 8–16 sono ancora aperte.
>
> → **24/12/2026 (S20), notte**: **blocco 1 fatto al banco**, poi committato e pushato su `main` insieme a questo piano, su
> richiesta dell'utente (`7b88741`, CI verde). La **1.2.0 è pubblicata** dal 24/12/2026 alle 23:36, sempre su sua richiesta (**D204**).
> 72 scatti su 72 e 12 flussi su 12, numeri uguali alla 1.1.0; nello store c'è proprio il file congelato. La
> prova su Android (1.6) **non è stata fatta** prima della release: si fa con l'app dello store. Record in
> `apps/galleria/store/PUBLISH.md`, riassunto in `galleria-s20-base-nuova-120.md` §5.8. Il ramo `round2` del blocco 2 parte dal commit `7b88741`;
> servono ancora le risposte alle domande 8–11.
>
> → **25/12/2026 (S20)**: **blocco 1 pubblicato e provato dal vivo** con l'app dello store, su Android e Pebble Time 2 con PebbleOS
> 4.48.3: nessun difetto trovato. Non visti: l'aggiornamento sopra un'installazione esistente, il permesso negato, l'album con più
> foto, Quick View, «Ora grande», iPhone, Pebble 2 Duo, la sonda dei tempi. Esiti in `galleria-s20-base-nuova-120.md` §5.9.
>
> → **26/12/2026 (AF)**: la **1.3.0** è dell'aspetto dell'ora foto per foto (sessione AF, fuori da questo piano; numero deciso
> dall'utente, **D222**), su GitHub e non ancora nello store. La release del Round 2, qui «prevista 1.3.0», prende il numero dopo (§3,
> regola 6). AF cambia persist, protocollo, C e pagina: per il ramo `round2` conviene partire dal commit che porta la 1.3.0, non più da
> `7b88741` (proposta). Specifica: `galleria-af-aspetto-per-foto.md`.
>
> → **26/12/2026 (S21)**: **blocco 2 fatto al banco**, sul ramo `round2` partito da `0ec5ac3` (la 1.3.0), con la specifica
> `galleria-s21-round2.md`. La release del Round 2 è la **1.4.0** (**D223**, numero deciso dall'utente). Vale solo per l'emulatore e
> solo per la foto: l'ora è ancora fuori posto (blocco 3), la pagina non conosce il Round 2 (blocco 4), niente è pubblicato e nessun
> Round 2 vero è mai stato provato. L'utente ha detto «Procediamo con blocco 2» senza rispondere alle domande 8–11: la 8 e la 10
> le ha chiuse l'orchestratore con l'opzione consigliata (**D224**, **D225**); la 9 e la 11 restano aperte per il blocco 3. Prossimo: il
> blocco 3. Il testo qui sotto resta quello del 24/12.
>
> → **26/12/2026 (S22)**: **blocco 3 fatto**, solo in emulatore, con la specifica `galleria-s22-round2-ora.md` (collaudo di gabbro verde,
> §10.1): l'ora sta dentro il cerchio nelle tre disposizioni. È nell'albero di lavoro del ramo `round2`, **non committato**: l'utente ha chiesto di farlo più avanti
> (**D241**). L'utente ha risposto alle domande 9 e 11–16 (**D238–D240**, **D242–D246**; tabella in §5) e ha deciso una release sola, la
> **1.4.0**, con dentro anche l'aspetto per foto (**D247**): la 1.3.0 non esce da sola. **Nessun messaggio ai tester** (**D242**): cadono i passi 3.6
> e 4.7. Nessun Round 2 vero è mai stato provato. Prossimo: il blocco 4, quando l'utente lo chiede.
>
> → **27/12/2026 (S23)**: **blocco 4 ✅ al banco, gate verde**, con la specifica `galleria-s23-round2-pagina.md`: la pagina sul telefono conosce il Round 2,
> due orologi diversi possono stare sullo stesso telefono (**D243**), l'avviso «si avvia lentamente» non c'è più (**D244**). Il C non è cambiato.
> Tutto su PC, in Firefox e in emulatore: nessun Round 2 vero e nessun telefono vero. È nell'albero di lavoro del ramo `round2` insieme al
> blocco 3, **non committato** (D241). L'utente ha confermato che non si useranno tester (**D260**) e ha deciso che `round2` si unisce a `main` a
> blocchi finiti (**D261**). Prossimo: il blocco 5, quando l'utente lo chiede.
>
> → **27/12/2026 (S24)**: **blocco 5 fatto, piano concluso**: la **1.4.0 è pubblicata** nello store dalle 20:17, su richiesta dell'utente (**D278**), dal commit
> `2e48dc8` di `main`, tag `v1.4.0`. Specifica: `galleria-s24-release-140.md` (D278–D286); record in `apps/galleria/store/PUBLISH.md`. Il Round 2 è provato
> solo in emulatore, e lo store lo dichiara. La prova 5.2 sul telefono **non è stata fatta** (**D279**): la fa l'utente con l'app dello store.

## 0. In breve

- **Cinque blocchi, due release.** Blocco 1: base nuova (un solo SDK, permessi nuovi, scheda dello store) → **1.2.0**.
  Blocchi 2–5: Pebble Round 2 (foto, ora nel cerchio, pagina sul telefono, collaudo e store) → **release Round 2**, prevista
  1.3.0. → 26/12/2026 (S21): è la **1.4.0** (D223).
- **Solo firmware nuovo** costa poco: l'SDK 4.44 è ancora l'ultimo pubblico e nel C non c'è nessun ramo che dipenda dalla
  versione del firmware. È lavoro di CI, strumenti e regole. La 1.1.0 pubblicata **parte su PebbleOS 4.48.3**, il firmware
  di oggi (provato in emulatore sulle immagini della release).
- **Permessi nuovi**: due righe di `package.json`, nessun C, binario dell'orologio identico. Va fatto presto: un SDK futuro
  rifiuterà la build di oggi. Serve una prova breve su un telefono vero.
- **Impatto sulla batteria: non è un campo che si compila.** Lo misura lo store dagli orologi reali, confrontando con la
  watchface TicToc, e compare solo quando almeno **15 Pebble Time 2** mostrano la watchface 6 o più ore al giorno. La scheda
  web di Galleria mostra già la riga, con «Not enough data yet». Possiamo favorirlo e controllarlo, non impostarlo.
- **Round 2**: compilare è il meno (3 errori). Il lavoro vero è la foto in memoria, l'ora dentro un cerchio, la pagina sul
  telefono. Si verifica solo in emulatore, e l'emulatore non garantisce l'orologio vero: per questo il piano prevede tester
  esterni e una dichiarazione onesta nello store.
  → 26/12/2026 (S22): niente tester, per scelta dell'utente (D242); la dichiarazione nello store resta.
- **Per partire servono sette risposte dell'utente** (§5, domande 1–7) e, a fine blocco 1, 45–60 minuti con telefono e orologio.
  → 24/12/2026 (S20): le sette risposte ci sono (D185–D191, §5).

## 1. Che cosa ha chiesto l'utente (24/12/2026)

| # | Decisione dell'utente | Effetto |
|---|---|---|
| **D181** | Si lavora solo sul firmware nuovo: basta SDK e firmware vecchi | cadono D169 (build di riserva 4.33.1) e la regola «niente API nuove del 4.44»; i dettagli (che cosa cancellare dal disco) nella domanda 1 di §5 |
| **D182** | Si passa alla gestione nuova delle autorizzazioni | rovescia D163 (`"manifestVersion": 1`) |
| **D183** | L'«impatto sulla batteria» deve comparire nella scheda dello store | **non si può promettere**: lo calcola lo store (§2.3). Il piano si impegna a favorirlo e a controllarlo; non è il criterio di accettazione di nessun blocco |
| **D184** | Supporto al Pebble Round 2 (`gabbro`), senza prove dal vivo | terza piattaforma. *Proposta dell'orchestratore* (domanda 15): ogni testo pubblico dice «provato solo in emulatore» finché un tester non conferma → 26/12/2026 (S22): l'utente fa uscire il Round 2 provato solo in emulatore, senza attendere tester (**D245**) |
| D172 | Confermata: Fable orchestra e scrive il C dell'orologio, Opus tutto il resto | vale per tutti i blocchi |

Le scelte tecniche di questo documento sono **proposte dell'orchestratore**: diventano decisioni numerate (da D185) quando
il blocco che le usa le prende, dopo le risposte dell'utente alle domande di §5.

## 2. Fatti accertati

### 2.1 SDK, tool, firmware

- L'ultimo SDK pubblico è il **4.44** (04/11/2026; timbro 5.110, firmware minimo 4.44.3) [V]. La lista vuota di
  `pebble sdk list` è normale: il comando salta gli SDK già installati.
- Firmware stabile per Time 2, 2 Duo e Round 2: **PebbleOS 4.48.3** (14/12/2026) [V]. L'aggiornamento automatico del
  firmware nell'app del telefono è spento di serie [V].
- **La 1.1.0 pubblicata parte su PebbleOS 4.48.3**, emery e flint, con lo stesso heap libero (41.300 / 24.020 B) [V in
  emulatore, immagini della release, con un ponte scritto apposta (`ponte.py`, punto seguente)]. Un controllo con il timbro alterato a 5.117 viene rifiutato: la prova distingue.
- **Dalla 4.48.0 l'emulatore riceve il protocollo Pebble solo sulla console**: il pebble-tool 5.2.0 non parla con le
  immagini 4.48.x («Connected, but the watch didn't answer.», che sembra un rifiuto dell'app e non lo è) [V]. Servono il
  tool ≥ 5.3 con pypkjs ≥ 3.1.0 e `--qemu localhost:P --pypkjs --platform <piattaforma> --qemu-console localhost:P+1` [letto, non eseguito] oppure il ponte `verifica/fw-4483/ponte.py` [V, usato oggi]. Per
  passi e Quick View servono le immagini `sdkshell_qemu_*`: sulle `qemu_*` i comandi rispondono 0 senza effetto [V].
- **pebble-tool 5.5.1** (22/12/2026) contro il 5.2.0 installato: opzioni di `publish` invariate, comando nuovo
  `pebble app-update` (titolo, descrizione e icone della scheda senza una release; autenticazione da provare), pypkjs 3.1.0
  [V sul diff; mai eseguito]. Il file dei vincoli fissa `libpebble2==0.0.35`, che la 5.5.1 non accetta: versione e vincoli
  cambiano insieme [V].
- Fra SDK 4.33.1 e 4.44 le API nuove sono 7, tutte del microfono: Galleria non ci guadagna funzioni [V].
- Un SDK futuro (timbro ≥ 5.113) **fa fallire la build** di un'app che usa la salute con manifest v1 o senza dichiarare
  `Health` [V nel sorgente di PebbleOS]. La documentazione dice già che la v1 è deprecata. In prospettiva: `waf` sarà
  sostituito da CMake e, se l'SDK nascerà dal ramo principale di oggi, `time_t` passerà a 64 bit (rischio basso per
  Galleria) [V/P]. Tutto fuori da questi blocchi.
- `tools/pbw_info.py` non conosce i timbri oltre 0x6f (la 4.48 è 0x74) [V].
- Codice «per firmware vecchi»: quasi nulla. L'avviso «si avvia lentamente» della pagina non dovrebbe più scattare sui
  firmware ammessi (toglierlo libera ≈ 1,4 KB di pagina) [V sui byte]. `OPEN_MS` e il rimedio del mese (D173) **restano**.
  → 27/12/2026 (S23): avviso tolto (D244, D269); `OPEN_MS` è rimasto nel protocollo.
- Senza la riserva, chi è su PebbleOS ≤ 4.44.2 ha ancora una via: il tag `v1.1.0` compila con l'SDK 4.33.1, che è ancora
  scaricabile [V: build su copia e richiesta al server]. Mai provato come release.
- → **24/12/2026 (S20)**: il tool **5.5.1** con pypkjs 3.1.0 è stato eseguito ed è quello installato (D187, D195). Sul
  firmware 4.44.3 il gate, fatto con i sorgenti della 1.1.0, è verde: `.text` e `.data` identiche, 72 scatti su 72, 12 flussi
  su 12. Sulla **4.48.3** è giallo: con `--qemu-console` funzionano install, log, scatti, passi, batteria, tap, ora e Quick
  View, ma la sync delle foto non si completa (0 giri su 15) per una corsa in pypkjs 3.1.0, che non dice
  nulla sul telefono vero; con un ritardo di 40 ms sulla console riesce (6 su 6), con `ponte.py` pure (2 su 2).
  Tornare al 5.2.0 (uscita prevista al passo 1.1) non serve: con la 4.48 non parla affatto.
  `tools/pbw_info.py` conosce ora il timbro 0x74 (PebbleOS 4.48.0); da 0x70 a 0x73 restano ignoti.
- → **24/12/2026 (S20), notte**: la prova sulla 4.48.3 si rifà con `tools/gate/fw_release.sh` (D202), che avvia il QEMU dell'SDK
  con le immagini di una release e stampa i comandi; l'opzione `--ritardo 40` usa `tools/gate/ritardo.py` e serve per la sync
  delle foto. Istruzioni in `tools/gate/README.md`; `ponte.py` non serve più. Così il file congelato della 1.2.0 ha
  sincronizzato 2 foto su 2 su emery e su flint. La via per chi è su PebbleOS ≤ 4.44.2 è stata provata fino alla build: l'SDK
  4.33.1 si reinstalla dall'archivio (in una home isolata) e il tag `v1.1.0` compila; quel `.pbw` non è stato avviato né pubblicato.

### 2.2 Permessi

- Forma giusta: `"manifestVersion": 2` e `"usesPermissions": [{"name": "Health", "reason": "…"}]`, `capabilities`
  invariate, senza `required`. `.text` identica alla 1.1.0, statico 29.952 / 29.840 B [V]. Gira in emulatore su emery e
  flint, con firmware 4.44.3 e 4.48.3: watchface, PKJS, sync di 2 foto [V; sulla 4.48.3 con un pypkjs modificato e un adattatore
  scritti apposta]. I passi si vedono su emery con entrambi i firmware e su flint con il 4.44.3; su flint 4.48.3 non sono stati provati.
- **Mai `LocalNetwork`, mai `pebble convert-manifest`**: il comando aggiungerebbe `LocalNetwork` (per il dev server) e non
  `Health`; `LocalNetwork` fa comparire richieste all'utente [V].
- La pagina `data:` non usa la rete: la CSP di Android e il blocco di iOS non la toccano [V nel sorgente dell'app; V in
  Firefox con la stessa CSP]. **Manca la prova nelle WebView vere** [N].
- Che cosa vede chi usa Galleria [V nel sorgente dell'app, non visto a schermo]: chi **aggiorna** dalla 1.1.0 non vede
  nulla e l'aggiornamento non viene trattenuto; chi **installa da zero** vede la finestra «Install Galleria?» con «Allowed
  automatically (1)», che oggi non c'è. La scheda mostra «Read your health data» con il motivo dietro un pulsante.
- L'orologio applica il permesso solo da PebbleOS 4.48.0. Se l'utente lo nega i passi diventano «-» e tornano quando lo
  ridà, senza riavvio e senza modifiche al C [V in emulatore 4.48.3, con i bit mandati da uno script]. Fra 4.44.3 e 4.47.x
  negarlo non ha effetto.
- La build 4.44 non segnala nomi sbagliati né `Health` mancante: il controllo deve essere nostro, in `pbw_info.py` e in
  CI [V].
- L'app mobile accetta la forma a oggetto dalla 1.13.1; le versioni più vecchie ignorano i campi che non conoscono [V in
  lettura].

### 2.3 Impatto sulla batteria

- Campo `battery_impact` dell'API dello store: «Measured from real watches; null until a face has enough data» (changelog
  dell'API, 24/10/2026) [V]. Livelli: *negligible* (< 5 % di autonomia in meno), *small* (5–15 %), *medium* (15–30 %),
  *large* (30 %+) [V].
- **Soglia**: almeno **15 Pebble Time 2** che mostrano la watchface **6 o più ore al giorno** [testo della dashboard citato
  da uno sviluppatore il 26/10/2026; il numero 15 confermato dal Team Pebble sul forum il 01/12/2026]. Calcolo settimanale,
  il lunedì [V, date dell'API]; una versione nuova si misura **due settimane dopo l'uscita** [V, schermata ufficiale della dashboard]. Se gli
  orologi scendono sotto la soglia resta il valore vecchio.
- Al 24/12/2026 hanno il valore 715 app su 9.293: tutte watchface, tutte misurate su Pebble Time 2 [V]. Il Round 2 e il
  2 Duo oggi non hanno nessuna misura.
- Non esiste un modo per dichiararlo: niente nel pebble-tool (5.2.0 e 5.5.1) né nelle guide; la dashboard ha una sezione
  «Battery Impact» di sola lettura [V da una schermata pubblicata], nella pagina «Edit Listing» secondo uno sviluppatore; la dashboard con accesso
  non l'abbiamo aperta.
- La telemetria parte dall'opzione «Invia statistiche orologio» dell'app (Telefono › Diagnostica), accesa di serie [V nel
  sorgente].
- Galleria: `null`. Il sito mostra «Battery Impact: Not enough data yet», l'app nasconde la riga [V]. La causa più
  probabile è che gli orologi attivi siano meno di 15 [P]: fra le watchface simili per età e cuori ha il valore circa una
  su cinque. Stima del lavoro di Galleria: meno di 30 secondi di CPU al giorno [P, dai log del PT2 di settembre].

### 2.4 Pebble Round 2: l'orologio

- Hardware: 260×260 rotondo, 64 colori, 128 KiB per l'app come il Time 2, accelerometro e passi sì, niente
  cardiofrequenzimetro. **Stesso processore e stessi clock del Time 2** [V]. In consegna: oltre metà dei preordini spedita
  al 23/12/2026 [V].
- La piattaforma è già nell'SDK 4.44 e nell'emulatore. Sonda in emulatore, uguale su firmware 4.44.3 e 4.48.3 [V]:
  bitmap a 8 bit a tutto schermo **67.640 B**; `GBitmapFormat8BitCircular` **uguale, 67.640 B** (nessun risparmio); 4 bit
  con palette 33.840 B; pixel visibili 53.560; heap a vuoto 124.576 B.
- **Quick View**: c'è, area libera 260×161. Il riquadro copre le righe 161–219; **da 220 in giù la watchface si vede
  ancora** [V]: la foto va sempre disegnata fino in fondo.
- Galleria com'è oggi: 3 errori di compilazione (`ui_photo.c:14`, `model.c:16-17`); tolti quelli compila in silenzio con
  la geometria del Time 2 e disegna male (foto 200×228 nell'angolo, cifre tagliate dal cerchio) [V, scatti in
  `gabbro/sheet_galleria.png`].
- **Memoria**: con la foto a 8 bit resterebbero ≈ 17 KB liberi, ≈ 4 KB nel caso peggiore [P]: troppo poco.
  **Proposta: foto in RAM a 6 bit**, per ogni riga le colonne da `min_x` arrotondato in giù a multiplo di 4 a `max_x`
  arrotondato in su: **40.680 B** (54.240 pixel, 680 invisibili), meno dei 45.600 del Time 2 e con tutti i 64 colori. Heap
  libero stimato: 42–45 KB («Ora in alto»), 37–41 KB («Ora grande»), 29–32 KB («Ora grande» con Quick View); con la striscia di
  disegno proposta qui sotto ≈ 2,1 KB in meno: 40–43, 35–39 e 27–30 KB, cioè al limite delle soglie del passo 2.1 [P; il costo
  del codice nuovo è un'ipotesi, 1,5–4 KB].
- **Disegno**: la foto si espande da 6 a 8 bit al momento di disegnarla. Due vie, entrambe fattibili sul sorgente del
  firmware [V in lettura]: una striscia a 8 bit di 260×8 pixel disegnata con le funzioni normali (proposta di partenza:
  il firmware ritaglia da solo sul cerchio) oppure la scrittura diretta nel framebuffer (riserva). Tempo stimato con la striscia: ≈ 5,9 ms a
  schermo intero e ≈ 3,5 ms per la fascia dell'ora su PebbleOS 4.44.3, ≈ 2,4 e ≈ 1,4 ms sulla 4.48.3; con il framebuffer ≈ 2,2 e
  ≈ 1,3 ms più ≈ 0,5 ms di confronto [P]: **va misurato sul Pebble Time 2 dell'utente**, perché l'emulatore
  non dà tempi validi.
- **Cifre**: le strip a colori del Time 2 entrano già nel pacchetto `gabbro` e stanno nel cerchio in tutti i font e nelle
  tre disposizioni; nessuna strip nuova. Risorse stimate 189.628 B su 256 KB con due demo rotonde [V/P].
- **Geometria** (calcolata, da confermare sugli scatti): «Ora in alto» dal rigo 50, fascia [0,147); «Ora in basso»
  specchiata, fascia [113,260); «Ora grande» con le ore dal rigo 29 e i minuti dal 137. In 12 ore le cifre restano
  centrate e «PM» si appende a destra, in fondo alle cifre in «Ora in alto» e in cima in «Ora in basso» (in fondo restano 3–10 px). Con la Quick View «Ora in basso» usa la disposizione di «Ora in alto» (la riga info
  avrebbe solo 130 px).
  → 26/12/2026 (S22): righe e fasce qui sopra erano stime; valgono quelle di `galleria-s22-round2-ora.md` §3 (**D248**).
- Protocollo, schema persist, 12 foto, inbox e outbox **non cambiano**: serve un valore nuovo di formato (3) [V]. Con 12
  foto il file persist è di ≈ 511 KB e si compatta dopo circa 3 sostituzioni (5–6 sul Time 2) [P].
- **L'emulatore non basta**: sul forum (topic 2276) una watchface che gira in emulatore va in «App fault» sul Round 2 vero
  per un `layer_mark_dirty` su un puntatore nullo [V]. In Galleria quelle chiamate sono protette [V], ma il caso dice che
  genere di difetto l'emulatore nasconde. Lo screenshot dell'emulatore ritaglia sempre sul cerchio, con una maschera più
  stretta di quella del firmware (53.096 contro 53.560 pixel): un controllo «nessun pixel fuori dal cerchio» fatto sugli
  scatti passerebbe sempre [V].
- → **24/12/2026 (S20): sonda di disegno** (passo 1.9, `drawprobe`, fuori dal repo), **solo in emulatore**. Disegna giusto su
  `gabbro` e su emery (controlli dei pixel a zero). Il formato 3 è confermato: **40.680 B** su `gabbro` (54.240 pixel
  memorizzati, 53.560 visibili); lo stesso schema su emery dà 34.200 B. Tempi in ms per disegno, mediana, schermo intero / fascia:

  | Firmware, piattaforma | Bitmap a 8 bit (come oggi) | Striscia 260×8 (200×8 su emery) | Framebuffer |
  |---|---|---|---|
  | 4.44.3, `gabbro` | 0,50 / 0,29 | 0,99 / 0,58 | 0,32 / 0,19 |
  | 4.44.3, emery | 0,38 / 0,18 | 0,80 / 0,39 | 0,22 / 0,11 |
  | 4.48.3, emery | 0,08 / 0,05 | 0,50 / 0,25 | 0,24 / 0,12 |

  I rapporti fra le vie cambiano con il firmware: un tempo si cita sempre con la sua versione. Questi numeri **non dicono nulla
  sull'orologio** e non si confrontano con le soglie del passo 2.1: i tempi veri si leggono sul Time 2, al passo D di
  `galleria-s20-prova-android.md`. La sonda ha anche mostrato che in emulatore, con il 4.44.3, secondi e millisecondi di
  `time_ms` sono sfasati (con il 4.48.3 no): che cosa può voler dire per Galleria è in `galleria.md` §5, HELLO v1.9.

### 2.5 Pebble Round 2: il telefono e lo store

- Il telefono oggi tratta ogni piattaforma a colori come un Time 2 (`src/pkjs/index.js:532-535`): la pagina ritaglierebbe a
  200×228 e nessuna foto arriverebbe all'orologio: davanti al formato 3 `album.js` scrive «formato 3 sconosciuto: nessuna foto» e
  ne invia zero [V, riprodotto con `album.js`].
- Servono: formato 3 nell'album e nella sync, ritaglio quadrato con velo circolare, anteprima rotonda. Le foto non
  viaggiano nell'URL della pagina (solo miniature e dati): pesano sul ritorno della pagina e nel `localStorage` [V].
- La pagina ha spazio: 84.977 B oggi, avviso a 86.016, tetto 98.304; un prototipo minimo per il rotondo costa +787 B [V].
- **Difetto già presente** con due orologi di formato diverso sullo stesso telefono (oggi Time 2 + 2 Duo): una foto tolta
  con l'orologio B collegato non viene mai tolta da A [V, riprodotto con `album.js`].
- L'album salvato sul telefono deve restare alla versione 1: con una versione 2, un ritorno alla 1.2.0 lo azzererebbe [V,
  riprodotto].
- **iPhone**: la pagina della 1.1.0 ha un URL di ≈ 194.000 caratteri già ad album vuoto; su iPhone non è mai stato aperto
  nulla oltre 138.249 [V sui numeri; N sull'esito]. È un'incognita di oggi, non del Round 2.
- Store: serve un binario `gabbro` (uno `emery` non vale per il Round 2); screenshot esattamente 260×260, al massimo 5 [V].
  Senza `--replace-screenshots` il tool aggiunge; con quell'opzione non si sa che cosa succede alle altre piattaforme [N].
- **Prove con un `.pbw` installato dal computer**: l'app lo segna come «sideloaded», smette di aggiornarlo dallo store e
  per tornarci chiede «Replace», che cancella foto e impostazioni [V nel sorgente dell'app, non provato]. Vale anche per
  il telefono dell'utente, se la Galleria che ha oggi viene dalle prove di settembre.
- **Ritirare una release**: dalla dashboard, «Mark Draft»; lo store torna a servire la precedente e l'app la riprende [V
  nella guida e nel sorgente; mai provato].

## 3. Regole comuni a tutti i blocchi

1. **Chiusura di ogni blocco**: build verde su tutte le piattaforme dichiarate; `make -C test` verde (controlli dei file generati compresi); scatti controllati dall'orchestratore; riga
   di memoria per piattaforma in `apps/galleria/PIANO.md` §5; `PIANO.md` (con chi ha fatto che cosa, D172) e
   `docs/CONTINUA-QUI.md` aggiornati; un set di scatti in `docs/design/galleria/`, ogni PNG citato in un `.md`.
2. **Niente pubblico senza un sì esplicito**: commit, push, `pebble publish`, unione di `round2` in `main`, messaggi su forum o GitHub. I testi pubblici
   a nome dell'utente dichiarano che li ha scritti Claude.
   → 26/12/2026 (S22): commit e push non si fanno nemmeno a fine blocco: più avanti, quando li chiede l'utente (**D241**). Intanto si tiene una
   copia dell'albero di lavoro fuori dal repo (**D258**).
3. **Ogni prova su telefoni e orologi veri usa una build di prova con UUID e nome diversi** («Galleria Test»), generata in
   una copia fuori dal repo: non tocca la Galleria dello store, né l'album. Mai build di debug portate al polso con l'UUID
   vero (potrebbero entrare nella misura della batteria).
4. **Il Round 2 vive sul ramo `round2`** (dal commit di chiusura del blocco 1, anche se la 1.2.0 non è ancora uscita; le correzioni fatte poi su `main` si riportano sul ramo) fino alla sua release: `main` resta pubblicabile per una
   correzione urgente. Nella procedura di release `--expect-platforms emery,flint` finché il Round 2 non esce.
   → 26/12/2026 (S21): il ramo è partito dal commit della 1.3.0, `0ec5ac3` (D224). Piattaforme: ramo `round2` = emery, flint, gabbro;
   `main` e la procedura di release = emery, flint, finché il Round 2 non esce; hello-emery e heapprobe = emery, flint sempre.
   → 27/12/2026 (S24): `round2` è unito a `main` (D261, D278); Galleria = emery, flint, gabbro anche su `main` e nella procedura di release.
5. **Copie dell'app per agenti e prove**: senza `build/` e senza `.lock-waf*`, e mai `pebble clean` in una copia (il
   24/12/2026 ha cancellato il `build/` dell'originale; rimesso il `.pbw` pubblicato).
6. **Numeri di versione**: `major.minor.0`. Una correzione urgente dopo la 1.2.0 prende il numero successivo e la release
   Round 2 slitta di uno.
   → 26/12/2026 (S21): la 1.3.0 è dell'aspetto per foto (D222) e la 1.4.0 del Round 2 (D223). Che numero prende una correzione
   urgente dopo la 1.3.0 è da decidere con l'utente: o il Round 2 slitta, o si cambia la regola.
   → 26/12/2026 (S22): esce una release sola, la **1.4.0** (**D247**). Il numero di una correzione urgente resta da decidere.
7. **Ogni workflow sotto 25–40 agenti** (un blocco ne usa più d'uno), blocchi riprendibili: i limiti di sessione hanno già interrotto lavori più grandi.

## 4. I blocchi

Taglie e numeri di agenti sono stime dedotte dalle sessioni passate, non misure.

### Blocco 1 (S20) — Base nuova: un solo SDK, permessi nuovi, scheda dello store → release 1.2.0

**Taglia M** (≈ 35–45 agenti, 2,5–3,5 h) **più un appuntamento di 45–60 minuti con l'utente.**

**Principio: zero C e zero modifiche alla pagina.** Il binario dell'orologio resta quello della 1.1.0, cambia solo il
manifest. Il blocco si chiude al banco; la **release** aspetta la prova sul telefono, fatta con «Galleria Test»: stessi sorgenti del file congelato, cambiano solo nome e UUID.

| Passo | Che cosa | Chi |
|---|---|---|
| 1.1 | **pebble-tool 5.5.1.** Riferimento «prima»: il gate del 24/12 con il 5.2.0 (`~/galleria-gate/sdk-2026-11-21/s18c` e `s18f`). Script del gate portati sotto `tools/`, con le piattaforme come parametro. Versione del tool, vincoli, `setup-env.sh` e `build.yml` cambiano insieme. Gate «dopo»: statico 29.952 / 29.840 B, `.text` e `.data` con lo stesso SHA-256, 12 flussi PKJS su 12, scatti a ora fissa identici, comandi `emu-*` con effetto visibile, **e sulle immagini `sdkshell_qemu_*` 4.48.3: install, log, scatto e sync di 2 foto**. Uscita: se non è verde in mezza sessione si torna ai vincoli del 5.2.0 e le prove sulla 4.48 passano dal ponte | Opus |
| 1.2 | **Un solo SDK**: via il 4.33.1 da `tools/setup-env.sh` e dalla CI (da 7 a 4 job; il 4.17 non vi compare: è solo sul disco e nei documenti); in `pbw_info.py` si aggiungono il timbro della 4.48 e due opzioni che oggi non esistono, `--expect-permissions` e `--expect-platforms`; in CI la regola del prossimo SDK (se il binario usa `health_service_*` il manifest deve essere 2 con `Health`); `store/PUBLISH.md`: «Ritorno indietro» riscritto (§6). Dal disco si tolgono 4.33.1 e 4.17 solo a gate 1.4 verde e secondo la risposta alla domanda 1, dopo aver messo fuori dal repo una copia dell'archivio 4.33.1 con il suo SHA-256. → 24/12/2026 (S20): **tolti** alle 20:38, a banco verde; sul disco resta il solo 4.44, l'archivio è in `~/galleria-gate/s20-2026-12-24/sdk-archivio/` | Opus |
| 1.3 | **Permessi**: `package.json` con manifest 2, `Health` + motivo (domanda 5) e `"version": "1.2.0"` | Opus |
| 1.4 | **Collaudo al banco**: `.text` e `.data` identiche alla 1.1.0; `make -C test`; 72 scatti su 72 e 12 flussi su 12 con firmware 4.44.3; su 4.48.3 avvio, passi, sync, controllo negativo; pagina in Firefox con la CSP dell'app, come test ripetibile | Opus, emulatore in esclusiva |
| 1.5 | **File congelato**: `pebble clean && pebble build`, controllo con `pbw_info.py`, copia del `.pbw` candidato fuori da `build/` con il suo SHA-256 (si pubblica quello, `publish --pbw` non ricompila). **Due build «Galleria Test»** con lo stesso UUID di prova: una dal tag `v1.1.0` (controllo, permessi vecchi) e una dai sorgenti candidati (permessi nuovi) | Opus |
| 1.6 | **Appuntamento con l'utente** (runbook di Opus), Pebble Time 2 aggiornato a PebbleOS 4.48.3, Android e iPhone: (a) leggere le versioni di PebbleOS e dell'app Pebble; guardare se la Galleria sul telefono è «sideloaded» e che versione è: se lo è, **non accettare «Replace»** prima di avere da parte le foto originali, perché cancella foto e impostazioni; dal log della Galleria vera leggere `schema=2` (serve alla domanda 11); (b) **controllo**, con «Galleria Test» fatta dalla 1.1.0: la pagina si apre su Android e su iPhone, vuota e con 5 o più foto? (la Galleria vera non si tocca); (c) «Galleria Test» con i permessi nuovi, installata sopra quella di controllo (le foto restano?): pagina, una foto, Salva, passi, scheda dei permessi, negare e ridare `Health`; poi rimuoverla e reinstallarla da zero: finestra di installazione e che cosa è stato cancellato (D158); (d) la sonda dei tempi di disegno del passo 1.9, 10 minuti; (e) dashboard: sezione «Battery Impact» (quanti orologi conta; sotto la soglia può non comparire affatto, e anche questo è un esito da annotare) e i tre screenshot flint in attesa dal 20/09. → 24/12/2026 notte (S20): **non fatta** prima della release; per decisione dell'utente (D204) si prova con l'app installata dallo store. → 25/12/2026 (S20): prova **fatta con l'app dello store**, su Android; esiti e cose non viste nella specifica S20 §5.9 | **utente** |
| 1.7 | **Store**: come funziona l'impatto sulla batteria in `store/LISTING.md` e `PUBLISH.md`; descrizione con una riga sui permessi («no internet access, reads only your step count») e la frase «tested on Android and iPhone» tenuta solo per i telefoni provati in 1.6; note 1.2.0 in inglese | Opus |
| 1.8 | **Regole e documenti** a un solo SDK: `CLAUDE.md` × 3, README, `PIANO-SVILUPPO-PEBBLE.md`, `tools/README.md`; procedura delle immagini QEMU corretta (vale fino alla 4.47.x; dalla 4.48 console e immagini `sdkshell`); la storia non si riscrive (D167) | Opus |
| 1.9 | **Corsia di preparazione del Round 2**, fuori dal repo, non blocca la 1.2.0: bozza della specifica (§2.4, §2.5) e **sonda di disegno** (6 bit → striscia a 8 bit; confronto con il framebuffer). Correttezza nell'emulatore `gabbro`; tempi sul Pebble Time 2 in 1.6 (100 ripetizioni per misura, perché l'orologio conta a passi di ≈ 4 ms) | Fable scrive il C, Opus misura |
| 1.10 | **Release 1.2.0**, solo su richiesta, senza ricompilare: SHA-256 del file congelato uguale a quello annotato in 1.5; sullo stesso file `pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health --expect-platforms emery,flint --max-fw-min 4.44.3 --expect-version 1.2.0`; UUID letto in `appinfo.json` (→ S20: lo controlla `--expect-uuid`, D201); `publish --pbw` del file congelato; dopo un errore guardare l'API prima di rilanciare; descrizione; verifica sull'API (`manifest_version` 2, `uses_permissions` con il solo `Health`) e sulla pagina web (riga «Permissions»); l'utente apre la Galleria dello store e controlla che foto e impostazioni siano rimaste; `battery_impact` si rilegge il primo lunedì dopo due settimane, poi una volta al mese. → 24/12/2026 notte (S20): **pubblicata** alle 23:36, senza la prova 1.6 (D204); resta il controllo dell'utente su foto e impostazioni (→ 25/12/2026: non visto, l'utente ha disinstallato e reinstallato; specifica S20 §5.9), e `battery_impact` si rilegge l'11/01/2027 | Opus, su richiesta |

**Gate del blocco** (senza l'utente): passi 1.1–1.5 verdi; nei file vivi nessun rimando alla riserva (restano tre commenti
nel C, che si aggiornano nel blocco 3); CI verde dopo il push autorizzato. **Gate della release**: prova 1.6 superata
con «Galleria Test», e controllo che il file congelato e la «Galleria Test» con i permessi nuovi abbiano `.text` e `.data` uguali
e lo stesso JavaScript, salvo ciò che contiene nome e UUID. Se dopo la prova cambia un sorgente, si rifanno file congelato e prova.

**Se la pagina non regge sul telefono**: se cade già la build di controllo (la 1.1.0), la causa è la lunghezza dell'URL e si
anticipa la compressione della pagina (passo 4.6); se cade solo quella con i permessi nuovi, la causa sono i permessi e la 1.2.0
aspetta. In
tutti e due i casi **i blocchi 2 e 3 possono partire**: il C non dipende da come si apre la pagina. Se mancano i tempi
della sonda (1.6 d), si parte con la striscia 260×8 e la scelta si conferma alla prima misura sul Time 2, comunque prima della release Round 2.

### Blocco 2 (S21) — Round 2, fondamenta: la foto rotonda dal telefono all'orologio

**Taglia L** (≈ 40–55 agenti, 3–4 h). Sul ramo `round2`. Alla fine, nell'emulatore rotondo la foto riempie il cerchio,
arriva dal telefono finto e sopravvive al riavvio; **l'ora è ancora fuori posto** (blocco 3).

→ 26/12/2026 (S21): **fatto al banco**. Specifica, esiti e residui in `galleria-s21-round2.md`; sessione in `apps/galleria/PIANO.md` §4
«S21». Cambia rispetto al testo qui sotto: le soglie di memoria del passo 2.1 (40, 36 e 28 KB) erano stime di prima
dell'aspetto per foto e sono sostituite da **D235** (41.500, 36.500, 34.500 e 27.000 B); le soglie di tempo restano proposte, perché
nessun tempo è stato misurato su un orologio; la geometria delle tre disposizioni passa al blocco 3 (D236).

| Passo | Che cosa | Chi |
|---|---|---|
| 2.1 | **Specifica unica** `docs/design/galleria-s21-round2.md`, dai risultati di 1.9: formato foto 3 con la definizione esatta di §2.4 (ogni riga è un pezzo contiguo della riga 260×260; in scrittura si ritaglia a `min_x..max_x`); tabella delle righe **nostra**, generata, unica fonte per C, Python e JS, permanente dopo la release; via di disegno scelta con le soglie (proposte: fascia ≤ 4 ms, foto intera ≤ 8 ms; heap ≥ 40 KB «Ora in alto», ≥ 36 KB «Ora grande», ≥ 28 KB con Quick View); geometria delle tre disposizioni; la geometria rotonda in una funzione separata, con `prv_compute_layout` lasciata alla lettera; album che resta alla versione 1; criteri di «fatto» senza hardware | Fable |
| 2.2 | Fondamenta pure: `round_geom.c/.h`, formato 3 nel codec (lunghezza, tabella, espansione di una riga) | Fable |
| 2.3 | Generatore della tabella con `--check` nella suite; `photo_prep.py` rotondo (riferimento byte-esatto); due demo CC0 a 260×260; fixture; test host di geometria e codec, anche con AddressSanitizer e righe di guardia | Opus |
| 2.4 | `ui_photo` rotondo (foto residente a 6 bit, letta direttamente da risorsa e persist; disegno di foto intera e di fascia, sempre fino al rigo 259); luma sui soli pixel visibili, con la stessa regola dell'alone; `model.c` | Fable |
| 2.5 | `package.json` con `gabbro` e le demo; **CI e regole minime a tre piattaforme nello stesso passo** (`CLAUDE.md`: piattaforme, «build verde su emery, flint e gabbro», budget, formato 3); test host con il formato 3 | Opus |
| 2.6 | **Formato 3 sul telefono, senza pagina**: `album.js`, `index.js`, `sync.js` (elenco unico dei formati, niente più «l'altro formato»), dev server, orologio finto dei test. Nello stesso passo i casi di `test_album.js` che usano `fmt: 3` come formato non valido passano a un numero ancora sconosciuto. Fino al blocco 4 la pagina non cambia: con un Round 2 si apre come per il Time 2 e le foto aggiunte da lì non arrivano all'orologio | Opus |
| 2.7 | Collaudo: 12 foto sincronizzate su `gabbro` e **almeno 3 sostituzioni, fino a una compattazione**; foto uguale al riferimento leggendo i byte del framebuffer; la nostra tabella uguale a quella del firmware su 260 righe; heap; **regressione emery e flint**: 72 scatti su 72 e 12 flussi su 12; lenti e scettici sul diff | Opus; Fable il C di prova e le correzioni |

**Gate**: build e `make -C test` verdi sulle tre piattaforme; regressione a zero su emery e flint; foto byte-esatta
Python ↔ C; heap entro le soglie della specifica.

### Blocco 3 (S22) — Round 2, l'ora nel cerchio e il collaudo dell'orologio

**Taglia L** (≈ 40–55 agenti, 3–4 h). Il C lo scrive un solo autore, in serie: più agenti non accorciano.

→ 26/12/2026 (S22): **fatto**, solo in emulatore, non committato (D241). Specifica, esiti (collaudo di gabbro verde, §10.1) e residui in
`galleria-s22-round2-ora.md`. Cambia rispetto al testo qui sotto:
- **3.1**: tutte e tre le disposizioni (D238); la conversione dei dati di settembre è tolta (D239); `HOUR_UNIT` **no** (D240). I commenti che
  citavano il 4.33.1 erano già a posto dal 25/12 (AF);
- **3.2**: il margine preteso è di almeno **6 px**, non 2 (D252);
- **3.5**: il codice di emery e flint cambia di proposito, solo in `storage.c`: 632 B di statico in meno. Gli scatti sono uguali;
- **3.6**: **cade**, nessuna build e nessun messaggio per i tester (D242).

| Passo | Che cosa | Chi |
|---|---|---|
| 3.1 | **Geometria di `ui_time.c`**: tre disposizioni, riga info sulla corda del cerchio, «PM», contatore di sync, icone, Quick View, font di sistema; commenti del C che citano il 4.33.1; se l'utente li vuole (§5): `MINUTE_UNIT \| HOUR_UNIT` e via la conversione dei dati di settembre | Fable |
| 3.2 | `gen_preview_fixture.py` legge e controlla anche la funzione rotonda; **test host di contenimento**: per ogni disposizione, font, 12/24 h e Quick View i rettangoli d'inchiostro stanno dentro la maschera del firmware con almeno 2 px di margine | Opus |
| 3.3 | Gate `gabbro` in emulatore, firmware 4.44.3 e 4.48.3: disposizioni × font × stili, 12/24 h, Quick View (anche sotto il riquadro), batteria, BT; rettangoli letti dai log uguali a quelli del test; heap in ogni disposizione | Opus, emulatore in esclusiva |
| 3.4 | Robustezza, perché l'emulatore nasconde i puntatori nulli: build di prova che segnala ogni API chiamata con NULL; build che fa fallire a turno ogni creazione; lente dedicata all'ordine di avvio. Su tutte e tre le piattaforme | Fable scrive il C delle build di prova e le correzioni; Opus prove e lente |
| 3.5 | Regressione emery e flint: 72 scatti su 72, dimensioni e simboli | Opus |
| 3.6 | **Prima build per i tester** («Galleria Test», foto demo): messaggio in inglese per forum Pebble e issue del repo, con che cosa provare e che cosa mandare; dice che la pagina per il Round 2 arriva dopo | Opus prepara, **l'utente decide** → 26/12/2026 (S22): **caduto** (D242) |

**Gate**: serie `gabbro` approvata a occhio dall'orchestratore; contenimento verde; nessun difetto dalle build di
robustezza; regressione a zero; heap misurato entro le soglie.

### Blocco 4 (S23) — Round 2, la pagina sul telefono

**Taglia L** (≈ 60–80 agenti, 4–5 h; due sedute se il contesto cresce). Parte dopo l'esito della prova 1.6.

→ 26/12/2026 (S22), risposte dell'utente che valgono qui: **4.1** via l'avviso «si avvia lentamente», nell'Aiuto resta la procedura breve
(**D244**); **4.4** si fa, ogni foto vale per l'orologio con cui è stata aggiunta (**D243**); **4.7** **cade** (**D242**).

→ 27/12/2026 (S23): ✅ **al banco, gate verde**, solo su PC e in emulatore; non committato (D241). Specifica, prove e residui in `galleria-s23-round2-pagina.md` (§6.5 e §11 i
residui, §12 i risultati). Le scelte D263–D277 sono dell'orchestratore, l'utente le può rovesciare. Cambia rispetto al testo qui sotto:
- **4.1**: la procedura per reinstallare è **una frase**, non quattro passi (D269). In più l'Aiuto dice che così si possono perdere le foto
  aggiunte nella pagina, per tutti gli orologi (D275);
- **4.2**: come nel piano. La foto della pagina è uguale al byte a quella di `photo_prep.py` in 120 combinazioni su 120, a parità di pixel
  260×260. Per il Duo «Aggiungi foto» si spegne 1 KB prima (11 KB a foto invece di 10);
- **4.3**: oltre alla fixture e ai mutanti c'è un **oracolo dei pixel**: il C vero dell'ora, compilato su PC, confrontato con l'anteprima dentro
  `make -C test` (D266);
- **4.4**: il campo nuovo si chiama `due` e l'album resta alla versione 1 (D267). In più rispetto al piano: le foto di un altro orologio si vedono
  nella pagina, in fondo e spente, e **contano nelle 12** (D268). I 12 posti e le impostazioni generali restano in comune;
- **4.5**: fatto. La lunghezza dell'URL per piattaforma ora ha una spia nei test;
- **4.6**: **non fatto**. Serviva solo se l'iPhone non apre l'URL, e nessuno l'ha provato. Ad album vuoto l'URL è di 212.275 / 188.608 / 212.276
  caratteri (Time 2 / Duo / Round 2); il più lungo mai aperto su un iPhone è di 138.249;
- **gate**: i «flussi sulle tre piattaforme» sono i flussi di sempre su Time 2 e Duo più i passi nuovi `P` (dalla pagina vera al Round 2) e `D`
  (un telefono, due orologi) di `gate_round.sh`, e `F6.flint` di `gate_flows.sh`. I 72 scatti non servivano, perché il C non è cambiato; la
  regressione si è fatta lo stesso, ed è verde: `gate_round.sh s23r` 0 problemi in 2.624 s, `gate_core.sh s23a` 0 problemi in 3.515 s (119 scatti su
  119 identici a `s22a`), `gate_flows.sh s23f` 0 passi falliti in 866 s; i passi nuovi rifatti sui sorgenti definitivi (`s23p2`, `s23d2`, `s23ff2`) verdi.

Trovato lavorando e **rinviato al blocco 5** (D273): alle 00:00 i passi sono «-» fino alle 00:01. È un difetto vecchio del C, anche nella 1.2.0
pubblicata; visto in emulatore su emery. Correggerlo cambia il C di tutti e tre gli orologi: si chiede all'utente.

| Passo | Che cosa | Chi |
|---|---|---|
| 4.1 | Pulizia, secondo la risposta alla domanda 14: via l'avviso «si avvia lentamente» (≈ 1,4 KB liberi prima del resto); `OPEN_MS` resta; una riga nell'Aiuto su «-» al posto dei passi | Opus |
| 4.2 | La pagina accetta il formato 3 (`page_core.js` e `test_page.js`, che oggi pretende il ripiego al formato 1); `pipeline.js` byte-esatta con `photo_prep.py`; editor con cornice quadrata e velo circolare; miniature; nome «Pebble Round 2» | Opus |
| 4.3 | Anteprima rotonda, con i casi `gabbro` nella fixture generata dal C; mutanti | Opus |
| 4.4 | **Due orologi di formato diverso** (se la risposta alla domanda 13 è la (a)): eliminazioni corrette per formato, in un campo nuovo, con l'album alla versione 1; test di andata e ritorno 1.2.0 → nuova → 1.2.0 senza perdere foto | Opus |
| 4.5 | Testi in 6 lingue con il glossario; dev server e browser tool con la terza piattaforma; collaudo: flussi PKJS su tre piattaforme partendo da un album salvato dalla 1.2.0, foto emery e flint identiche al byte a quelle della 1.2.0, pagina nel browser a 360 e 400 px, lunghezza dell'URL per piattaforma | Opus; triage e scatti Fable |
| 4.6 | **Solo se l'iPhone non apre l'URL** (esito di 1.6): compressione di pagina, dizionari e maschere al build (stima da ≈ 194.000 a ≈ 79.000 caratteri, mai provata) | Opus |
| 4.7 | Seconda build per i tester, con la pagina | Opus prepara, l'utente decide → 26/12/2026 (S22): **caduto** (D242) |

**Gate**: `make -C test` verde con i casi `gabbro`; foto byte-esatta Python ↔ JS ↔ C; anteprima uguale all'emulatore;
flussi verdi sulle tre piattaforme; pagina sotto il tetto; se il C è cambiato, di nuovo 72 scatti su 72.

### Blocco 5 (S24) — Collaudo a tre piattaforme, tester, store → release Round 2

**Taglia M** (≈ 25–40 agenti, 2–3 h), più l'attesa dei tester (proposta: al massimo 7 giorni dalla seconda build).

→ 26/12/2026 (S22): niente tester e niente attesa (**D242**, **D245**). Gli screenshot del passo 5.3 si fanno con le due foto demo CC0
(**D246**). La release è la **1.4.0** e porta anche l'aspetto per foto (**D247**). La prova 5.2 sul Pebble Time 2 **resta in piano**: che «facciamo
test solo su emulatore» valga solo per il Round 2 è una lettura dell'orchestratore, e si chiede all'utente in questo blocco.

→ 27/12/2026 (S23): il «niente tester» è confermato dall'utente (**D260**); la prova 5.2 si chiede ancora qui, e prima della release conta di più, perché il
blocco 4 cambia pagina e album anche per chi ha Time 2 e 2 Duo. L'unione in `main` si fa a blocchi finiti, quando lo chiede l'utente (**D261**).
Altra domanda per l'utente in questo blocco: se correggere il trattino dei passi alle 00:00 (**D273**).

| Passo | Che cosa | Chi |
|---|---|---|
| 5.1 | Gate completo sulle tre piattaforme, firmware 4.44.3 e 4.48.3; lenti finali e scettici sull'insieme; correzioni dai tester | Opus; C a Fable |
| 5.2 | **Prova sul telefono della candidata** con il Pebble Time 2 e «Galleria Test», 15–20 minuti: aprire la pagina, aggiungere e togliere una foto, Salva, cambiare un'impostazione, riaprire. Blocca la release, che cambia telefono e pagina anche per chi ha Time 2 e 2 Duo | **utente** |
| 5.3 | Store: 3–5 screenshot `gabbro` 260×260; `make_assets.py` esteso (oggi perderebbe gli angoli trasparenti); descrizione e note con «tested only in the emulator»; procedura di `PUBLISH.md` a tre piattaforme: solo `--screenshots` con i file `gabbro`, mai `--replace-screenshots`; prima del publish `make_assets.py --check` controlla che siano 260×260 esatti e al massimo 5, perché se lo store ne rifiuta uno il tool pubblica lo stesso senza screenshot; dopo, controllo di «Uploaded screenshots» e dell'API (anche `settings_page_state`) | Opus |
| 5.4 | Regole e documenti definitivi a tre piattaforme; `PIANO-SVILUPPO-PEBBLE.md` (il Round 2 da opzionale a dichiarato); ramo pronto per l'unione, che si fa con la release (5.5) | Opus |
| 5.5 | **Release Round 2**, solo su richiesta: unione in `main`; build pulita congelata con il suo SHA-256; `pbw_info.py` con le attese di 1.10, ma `--expect-platforms emery,flint,gabbro` e il numero nuovo; UUID letto in `appinfo.json`; `publish --pbw` con note in inglese; dopo un errore guardare l'API prima di rilanciare; descrizione; verifica sull'API e sulla pagina web, anche per il Round 2 | Opus, su richiesta |

→ 27/12/2026 (S24): blocco 5 **fatto**, chiesto dall'utente (**D278**). Passo per passo:
- **5.1**: vale il collaudo finale di S23, fatto sui sorgenti definitivi (PebbleOS 4.44.3; su gabbro anche la 4.48.3, passo `R6`). In S24 si è
  aggiunta la rilettura dell'insieme, con cinque lenti: **via libera**, nessun rilievo sul codice. Per emery e flint la prova sulla 4.48.3 è
  quella di S20 (24/12, sorgenti della 1.2.0). Poi il **file congelato** è stato collaudato in emulatore (**D284**): PebbleOS 4.44.3 e 4.48.4 sulle tre
  piattaforme, e l'aggiornamento sopra la 1.2.0 su emery. Nessun difetto dell'app.
- **5.2**: **saltato** per decisione dell'utente (**D279**): si pubblica senza la prova, che si fa dopo con l'app presa dallo store.
- **5.3**: **D281** rovescia «mai `--replace-screenshots`». Quella riga pensava che i tre screenshot flint rifatti il 20/09 fossero già nello
  store: non ci sono mai arrivati. Dalla riga di comando i tre vecchi si tolgono solo con quel flag; che cosa cancella esattamente lo decide il server,
  quindi si manda l'insieme completo, 12 file (5 emery, 3 flint, 4 gabbro), mai una parte. Per il Round 2 quattro screenshot dagli scatti di
  S22 (**D282**); descrizione e note con «tested only in the emulator» (**D283**). `make_assets.py` è esteso; `verifica_screenshot.py`, nuovo, confronta lo
  store con i file del repo: dopo il publish 12 «ok» su 12.
- **5.4**: **fatto**. Regole dei tre `CLAUDE.md` a tre piattaforme nel commit `2e48dc8`; in `PIANO-SVILUPPO-PEBBLE.md` il Round 2 è dichiarato (note datate S24);
  record e documenti di stato dopo il publish.
- **5.5**: **fatto**. `round2` unito a `main`, file congelato con il suo SHA-256, **1.4.0 pubblicata il 27/12/2026 alle 20:17** al primo lancio, descrizione
  caricata, verifiche sull'API e sulla pagina web, tag `v1.4.0`. Il file servito dallo store è quello congelato. Una sola voce del confronto è diversa: la descrizione
  della sola voce `gabbro` dell'API è vuota, senza effetti visibili (**D286**). Record in testa a `apps/galleria/store/PUBLISH.md`.
- Il trattino dei passi alle 00:00 (D273) non si corregge in questa release (**D280**).

**Gate del blocco**: build e `make -C test` verdi sulle tre piattaforme; 72 scatti su 72 e 12 flussi su 12 su emery e flint; serie `gabbro`
verde sui due firmware; nessun difetto aperto segnalato dai tester. **Gate della release**: prova 5.2 superata e domanda 15 soddisfatta
(conferma di un tester oppure attesa scaduta).
→ 26/12/2026 (S22): le due condizioni sui tester cadono (D242, D245); resta la prova 5.2, da chiedere all'utente.
→ 27/12/2026 (S24): cade anche la prova 5.2, per decisione dell'utente (D279).

**Che cosa resta dichiarato anche dopo**: resa del vetro e dei colori, leggibilità al bordo, tempi di sync e di memoria,
consumo, pagina con un Round 2 vero collegato. Solo un tester o un orologio possono chiuderli.
→ 26/12/2026 (S22): senza tester questi punti restano aperti anche all'uscita. → 27/12/2026 (S24): la 1.4.0 è uscita, e sono tutti aperti.

## 5. Decisioni che servono dall'utente

Tre appuntamenti: **subito** (domande 1–7), **a fine blocco 1** (la prova 1.6 e le domande 8–11, prima del blocco 2), **a fine blocco 3** (domande 12–16: la 12 per i tester, la 13 e la 14 prima del blocco 4, la 15 e la 16 prima del blocco 5). Commit, push e release si chiedono ogni volta, a parte.

→ **26/12/2026 (S22): risposte dell'utente alle domande 9 e 11–16** (testo intero in `galleria-s22-round2-ora.md` §1.1). Con queste tutte le
domande del piano sono chiuse. I numeri sono quelli delle domande qui sotto, non quelli del messaggio dell'utente:

| Domanda | Risposta, parole dell'utente | Decisione |
|---|---|---|
| 9, quante disposizioni | (a): «tutti e tre le disposizioni» | **D238** |
| 11 (a), cambio di fuso | no: «non aggiornare subito dopo cambio di fuso se al massimo bisognerà aspettare 1 minuto.» Resta `MINUTE_UNIT` | **D240** |
| 11 (b), dati di settembre | sì: «togli conversione dei dati di inizio settembre.» | **D239** |
| 12, tester | (b): «nessun messaggio; i test su round 2 li facciamo solo da emulatore»; cadono i passi 3.6 e 4.7 | **D242** |
| 13, due orologi sullo stesso telefono | (a): «ogni foto vale per l'orologio a cui è stato aggiunto»; blocco 4 | **D243** |
| 14, avviso «si avvia lentamente» | (a): «rimuoviamo avviso»; blocco 4 | **D244** |
| 15, Round 2 provato solo in emulatore | «vedi risposta 6 facciamo test solo su emulatore»: esce così, senza attendere tester | **D245** |
| 16, foto degli screenshot | (a): le due demo CC0; blocco 5 | **D246** |

Fuori dalle domande, nello stesso messaggio: commit e push in un secondo momento (**D241**, precisa la domanda 8) e «uscirà tutto in un blocco
solo la 1.4.0» (**D247**).

**Letture dell'orchestratore, da confermare con l'utente**:
- in D245 «risposta 6» è letta come la risposta sui tester (D242);
- D245 vale per il Round 2: la dichiarazione «tested only in the emulator» nella scheda resta, e la prova 5.2 sul Pebble Time 2 si chiede
  nel blocco 5;
- «vedremo in un secondo momento» riguarda quando unire `round2` in `main`;
- «decideremo in un secondo momento per entrambe» riguarda le due domande dell'aspetto per foto (`galleria-af-aspetto-per-foto.md` §7).

→ **27/12/2026 (S23): risposte dell'utente ai dubbi lasciati da S22**, parole sue:

| Dubbio | Risposta | Decisione |
|---|---|---|
| tester, Round 2 solo in emulatore | «ti confermo che non useremo tester solo test su emulatore» | **D260** (conferma D242 e D245) |
| quando unire `round2` in `main` | «quando abbiamo finito questi blocchi uniamo tutto a main» | **D261**: a blocchi finiti, quando lo chiede lui |
| anteprima delle foto già salvate | «per l'anteprima delle foto va bene così come è» | **D262**: resta D213 |

Senza risposta, e non blocca: il bordo di contrasto foto per foto, che oggi è generale e resta così. La prova 5.2 sul Pebble Time 2 si chiede
nel blocco 5.

Resta da decidere il numero di una correzione urgente.

→ **24/12/2026 (S20): risposte dell'utente alle domande 1–7** (testo intero in `galleria-s20-base-nuova-120.md` §1):

| Domanda | Risposta | Decisione |
|---|---|---|
| 1, riserva 4.33.1 | (a): via da setup, CI e documenti; dal disco 4.33.1 e 4.17 a collaudo verde, tenendo il backup del 21/11 e una copia dell'archivio | **D185** |
| 2, quante release | (a): la 1.2.0 con i permessi, poi il Round 2 con il numero successivo | **D186** |
| 3, pebble-tool 5.5.1 | (a): sì | **D187** |
| 4, prova sul telefono | (b): **solo Android**; dove il passo 1.6 dice «Android e iPhone» vale solo Android, e l'iPhone resta non provato | **D188** |
| 5, motivo del permesso | «To show today's steps on the watchface» | **D189** |
| 6, impatto sulla batteria | (a): documentare, guardare la dashboard, ricontrollare due settimane dopo ogni release | **D190** |
| 7, conferma in blocco | sì: D164, D167, D170, D173–D180 e la memoria di «Ora grande» sul Time 2 com'è oggi; le soglie per piattaforma sono in **D200** (quelle del Round 2, passo 2.1, restano proposte) | **D191** |

**Subito, per cominciare il blocco 1**

1. **Riserva 4.33.1**: (a) via da setup, CI e documenti; dal disco tolgo gli SDK 4.33.1 e 4.17 a gate verde, tenendo il
   backup della toolchain del 21/11 e una copia dell'archivio 4.33.1 come assicurazione — *consigliata*; (b) via da setup, CI
   e documenti, ma i due SDK restano installati sul disco.
2. **Quante release**: (a) la 1.2.0 con i permessi, poi il Round 2 con il numero successivo — *consigliata*: tiene separato
   ciò che si può provare dal vivo da ciò che non si può; (b) una sola release con tutto; (c) Round 2 come 2.0.0.
3. **pebble-tool 5.5.1**: (a) sì — *consigliata*: serve anche per provare sul firmware che gli utenti hanno oggi; (b)
   restare al 5.2.0, con il ponte scritto oggi per quelle prove.
4. **Prova sul telefono a fine blocco 1** (45–60 minuti; conviene aggiornare prima il Pebble Time 2 a PebbleOS 4.48.3):
   (a) Android e iPhone — *consigliata*; (b) solo Android; (c) nessuna, e si pubblica sulla base di codice ed emulatore
   (sconsigliato).
5. **Motivo mostrato accanto al permesso**: «To show today's steps on the watchface» — *consigliato*.
6. **Impatto sulla batteria**: (a) documentare, guardare la sezione della dashboard, ricontrollare due settimane dopo ogni
   release — *consigliata*; (b) in più far conoscere la watchface (forum Pebble, r/pebble) con testi approvati da te, per
   arrivare ai 15 orologi: è l'unica leva vera; (c) in più una riga sui consumi nella descrizione («redraws once a minute,
   no seconds, no animations»).
7. **Conferma in blocco** delle decisioni annunciate e mai confermate (D164, D167, D170, D173–D180), e della soglia di heap:
   accettare il valore di oggi di «Ora grande» sul Time 2 (35.764 B con il font peggiore, Francois One; ≈ 28 KB stimati mentre è aperta la Quick View) e fissare soglie per piattaforma —
   *consigliato*.

**Prima del blocco 2**

→ **26/12/2026 (S21)**: il blocco 2 è partito con «Procediamo con blocco 2», **senza una risposta dell'utente a queste quattro
domande**. Che cosa ne è (testo intero in `galleria-s21-round2.md` §1; l'utente può rovesciare le scelte dell'orchestratore):

| Domanda | Esito | Decisione |
|---|---|---|
| 8, ramo `round2` | chiusa dall'**orchestratore** con l'opzione consigliata: ramo da `0ec5ac3`, push del solo ramo, unione in `main` quando l'utente la chiede. Commit e push di questo blocco li ha chiesti l'utente (D223) | **D224** |
| 9, quante disposizioni | **aperta**: serve per il blocco 3, si decide davanti agli scatti di gabbro | — |
| 10, quante foto | chiusa dall'**orchestratore** con l'opzione consigliata: 12 | **D225** |
| 11, cambio di fuso e dati di settembre | **aperta**: serve per il blocco 3 | — |

8. Ramo `round2` e un permesso unico per i commit di fine blocco su quel ramo (push solo su richiesta) — *consigliato*:
   senza, tre blocchi interi resterebbero solo nell'albero di lavoro.
9. Disposizioni sul Round 2: (a) tutte e tre, decidendo davanti agli scatti dell'emulatore — *consigliata*; (b) solo due.
10. Foto sul Round 2: 12 come sugli altri — *consigliato* (il formato ne reggerebbe 18).
11. Nello stesso giro di C: (a) aggiornare subito l'ora dopo un cambio di fuso (`MINUTE_UNIT | HOUR_UNIT`) — *consigliato*;
    (b) togliere la conversione dei dati di settembre (≈ 0,5 KB), solo dopo aver letto `schema=2` nel log del tuo orologio.
    → 25/12/2026 (S20): dopo la reinstallazione il file dei dati sul tuo orologio è nuovo (`schema=0` all'avvio, poi scritto con lo
    schema 2 al primo salvataggio): lì non ci sono più dati di settembre da convertire. La domanda resta aperta.
    → 26/12/2026 (S22): risposto: (a) no, **D240**; (b) sì, **D239**. Nessuna versione pubblicata ha mai scritto quei dati.

**Dal blocco 3 in poi**

12. Tester con un Round 2: (a) messaggio pubblico in inglese su forum Pebble e issue del repo, scritto da Claude e dichiarato
    tale, pubblicato solo dopo il tuo sì al testo — *consigliata*: è l'unico modo di vedere Galleria su un Round 2 vero; (b) nessun messaggio. Le risposte non sono garantite, tanto meno durante le feste.
13. Due orologi diversi sullo stesso telefono: (a) ogni foto vale per l'orologio con cui è stata aggiunta, con le
    eliminazioni corrette — *consigliata*; (b) ogni foto preparata per tutti gli orologi visti; (c) album separati.
14. Avviso «si avvia lentamente»: (a) via l'avviso, resta nell'Aiuto una procedura breve per reinstallare — *consigliata*;
    (b) via tutti e due; (c) lasciare tutto.
15. Pubblicare il Round 2 provato solo in emulatore: (a) sì, dopo aver chiesto tester e atteso al massimo 7 giorni,
    dichiarandolo nella scheda — *consigliata*; (b) solo dopo la conferma di un tester.
16. Foto degli screenshot Round 2: (a) le due demo CC0 dell'app — *consigliata*; (b) altre, scelte da te.

## 6. Se qualcosa va male dopo una release

Dedotto da guida e sorgenti, **mai provato**; decide l'utente.

| Caso | Via d'uscita |
|---|---|
| La 1.2.0 dà problemi | «Mark Draft» dalla dashboard: lo store torna alla 1.1.0 e i telefoni la riprendono; foto e impostazioni restano |
| La release Round 2 dà problemi a tutti | «Mark Draft»: Time 2 e 2 Duo tornano alla 1.2.0; il Round 2 sparisce dalla scheda e chi l'ha già installata lì non riceve più aggiornamenti finché non esce una correzione → 27/12/2026 (S24): è la 1.4.0; passi in `apps/galleria/store/PUBLISH.md`, «La 1.4.0 dà problemi», mai provati |
| Problema solo sul Round 2 | meglio una release correttiva con il numero successivo |
| Molti utenti fermi su PebbleOS ≤ 4.44.2 | dal tag `v1.1.0`, con l'SDK 4.33.1 riscaricato e un numero di versione mai usato; toglierebbe però i permessi nuovi e, dopo la release Round 2, anche il Round 2. Oggi le issue aperte sul repo GitHub sono zero (altri canali non controllati) |

## 7. Decisioni aperte prima di oggi: che cosa ne è

| Voce | Esito |
|---|---|
| Proposta (b) di S17, manifest v2 | **assorbita** dal blocco 1 (D182) |
| Proposta (d) di S17, togliere il 4.17; D169, build di riserva | **assorbite** dal blocco 1 (D181) |
| Proposta (c) di S17, `MINUTE_UNIT \| HOUR_UNIT` | domanda 11, nel blocco 3 → 26/12/2026 (S22): **scartata** dall'utente (D240) |
| D154, prova su un firmware recente; prova della 1.1.0 sull'orologio | **assorbite** dalla prova 1.6; in emulatore la 1.1.0 parte sulla 4.48.3 |
| D158, che cosa cancella «rimuovi e reinstalla» | si osserva nella prova 1.6 |
| D28, heap di «Ora grande» sotto 38 KB | domanda 7 |
| Gate P01–P20 | sostituito in parte dalla prova 1.6; il gate completo resta facoltativo |
| P15, URL con 12 foto (Android e iPhone) | coperto in parte dal passo (b) della prova 1.6 (vuota e con 5 o più foto); rimedio al passo 4.6 |
| Tre screenshot flint dal 20/09 | passo (e) della prova 1.6, dalla dashboard → 27/12/2026 (S24): **caricati** con la 1.4.0, dalla riga di comando (D281) |
| 20 foto (D142, D145–D148, D150–D152) | **fuori**; D143 è superata (il firmware minimo è già 4.44.3); sul Round 2 il massimo sarebbe 18 |
| O7, batteria a 48 ore | non serve per lo store; una misura domestica non distingue i livelli bassi |
| O5/O6, D161, O11 (2 Duo reale) | **fuori** |

## 8. Rischi

| Rischio | Dove | Rimedio |
|---|---|---|
| La pagina si comporta diversamente nelle WebView vere con i permessi nuovi | blocco 1 | prova 1.6 prima della release; «Mark Draft» dopo |
| Su iPhone la pagina di oggi non si apre per la lunghezza dell'URL | oggi | controllo (b) della prova 1.6; compressione al passo 4.6 |
| Una prova con l'UUID vero stacca l'app dallo store e fa perdere l'album | ogni prova | build «Galleria Test» (§3, regola 3) |
| Regressione dell'emulatore con il tool 5.5.1 (anche una sync che si ferma: vista con pypkjs 3.0.4 e un adattatore di prova, possibile con la 3.1.0 che ha lo stesso codice JS, mai eseguita) | blocco 1 | gate con sync su 4.48.3; ritorno al 5.2.0 con il ponte |
| Chi è su PebbleOS ≤ 4.44.2 resta senza una versione pronta | blocco 1 | §6; archivio dell'SDK 4.33.1 conservato |
| L'impatto sulla batteria resta vuoto, o esce peggiore del previsto e poi non si aggiorna | dopo le release | dirlo subito; distanziare le release di almeno 3 settimane quando si è sopra la soglia; nessun intervento sul C prima di avere un dato |
| Heap o tempo di disegno insufficienti sul Round 2 | passo 1.9 e blocco 2 | sonda per prima, tempi sul Time 2; riserve nell'ordine: framebuffer, solo la fascia in RAM (≈ 17 KB in meno), 16 colori per ultimi e solo dopo averne parlato con l'utente |
| Il formato 3 e la tabella del cerchio diventano permanenti con la release | blocco 2 | definizione esatta nella specifica, generatore unico con `--check`, test byte-esatto fra C, Python e JS |
| Regressione su emery e flint toccando file pubblicati | blocchi 2–4 | codice nuovo sotto `PBL_ROUND`, 72 scatti e 12 flussi a ogni blocco, foto identiche al byte |
| Difetti visibili solo sull'orologio vero | blocchi 3–5 | build di robustezza, tester, dichiarazione nello store, 1.2.0 come base sana → 26/12/2026 (S22): senza tester (D242) |
| Nessun tester risponde | blocco 5 | attesa massima fissata, poi si esce dichiarandolo → 26/12/2026 (S22): non si pone più, niente tester (D242, D245) |
| Lavoro lungo senza commit, come S17 | blocchi 2–5 | permesso di commit sul ramo (domanda 8) → 26/12/2026 (S22): **di nuovo vivo**, i commit sono rinviati (D241); copia dell'albero di lavoro fuori dal repo a fine blocco (D258) → 27/12/2026 (S23): vale ancora, ora per due blocchi (3 e 4); copia nuova (D274) |
| Un SDK nuovo esce durante i lavori | tutti | versioni fissate in CI e in `setup-env.sh`; lo si adotta per scelta, dopo la release in corso |

## 9. Come è stato fatto questo piano

- **Orchestratore (Fable)**: lettura dello stato, sonda C `roundprobe` per l'emulatore rotondo, bozza e versione finale del
  piano, triage dei rilievi, controllo degli scatti. **Agenti (tutti Opus)**: ricerca, verifica, critica, documenti di stato.
- Workflow di ricerca: 8 agenti, 2,32 M token, ≈ 10 minuti. Workflow di verifica: 9 agenti, 2,26 M token, 51 minuti;
  ha corretto la bozza in più punti (soglia dei 15 orologi, tool 5.2.0 muto con la 4.48, build di prova con UUID diverso,
  ritiro con «Mark Draft», definizione esatta del formato 3, via di disegno, confini dei blocchi). Rilettura del documento
  definitivo: 2 agenti, 0,48 M token, ≈ 4 minuti, 49 correzioni di cui 48 applicate. Documenti di stato: 3 redattori e 1
  verificatore, 0,49 M token, ≈ 2 minuti, 3 correzioni applicate.
- **Incidente**: un agente di ricerca ha lanciato `pebble clean` in una copia dell'app che conteneva il file di lock di waf
  e ha cancellato `apps/galleria/build/` dell'originale (non versionata). Rimesso il `.pbw` pubblicato dalla copia in
  `~/galleria-gate/s18-2026-11-22/release/` (stesso SHA-256); da qui la regola 5 di §3.
- **Limiti**: nessuna prova su orologi o telefoni veri; il tool 5.5.1 e pypkjs 3.1.0 non sono mai stati eseguiti; la
  dashboard con accesso non è stata aperta; tempi, heap e geometria del Round 2 sono stime finché non ci sono la sonda e
  gli scatti; le taglie dei blocchi sono stime.
- **Materiale**, in `~/galleria-gate/s19-2026-12-24/`: `RICERCA_RESULT.json`, `VERIFICA_RESULT.json`, `PIANO-BOZZA.md`, le
  cartelle dei rapporti, `gabbro/roundprobe/` (sonda), `gabbro/*.png` (scatti), `verifica/fw-4483/ponte.py`.
