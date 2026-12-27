# Galleria — watchface con le tue foto per Pebble Time 2

Watchface per **Pebble Time 2** (`emery`, 200×228, 64 colori), **Pebble 2 Duo** (`flint`, 144×168 B/N) e
**Pebble Round 2** (`gabbro`, 260×260 rotondo, 64 colori; provato solo in emulatore) che mostra a schermo
intero, **a rotazione**, le foto che scegli e ritagli **dal telefono**, con l'ora
grande e nitida — **in alto, in basso** oppure a tutto schermo — e il **colore del testo scelto da
solo** (bianco o nero, in base alla foto).

> **Versione**: nello store c'è la **1.4.0**, dal **27/12/2026** (tag `v1.4.0`). Porta il **Pebble Round 2** e
> l'**aspetto dell'ora foto per foto**; le novità sono in «Che cosa cambia nella 1.4.0». Serve **PebbleOS 4.44.3 o
> più recente** («Requisiti»).
>
> È provata **solo in emulatore e sul PC**: è uscita senza una prova su un orologio o un telefono veri, per decisione
> dell'utente (**D279**), e si prova con l'app dello store. **Nessun Pebble Round 2 vero** è mai stato provato
> («Limiti noti»). L'ultima versione vista dal vivo è la **1.2.0**, il **25/12/2026**, su un Pebble Time 2 con un
> telefono Android: installazione dallo store, pagina delle impostazioni, una foto, passi. Mai provati dal vivo
> l'aggiornamento sopra un'installazione esistente e il Pebble 2 Duo; l'iPhone solo in parte, con una versione vecchia.
>
> La **1.3.0** non è mai stata pubblicata da sola: è uscita dentro la 1.4.0 (**D247**). Qui sotto «dalla 1.3.0» e
> «dalla 1.4.0» vogliono dire la stessa cosa per chi usa lo store: ci sono dalla 1.4.0.

|  |  |
|---|---|
| ![Galleria su emery, Ora in alto](../../docs/design/galleria/s9_emery_a_anton_scura.png)<br>**emery** — «Ora in alto», Anton, foto di esempio scura → testo bianco | ![Galleria su flint, Ora in alto](../../docs/design/galleria/s9_flint_a_anton_chiara.png)<br>**flint** — «Ora in alto», Anton, foto di esempio chiara → testo nero |
| ![Galleria su emery con la foto chiara](../../docs/design/galleria/s9_emery_a_anton_chiara.png)<br>**emery** — «Ora in alto», Anton, foto di esempio chiara → testo nero | ![Galleria su emery, Ora grande, contorno con ombra](../../docs/design/galleria/s9_emery_b_francois_trasparente3d_scura.png)<br>**emery** — «Ora grande», Francois One, stile «contorno con ombra» |

Screenshot dal gate **S9-prep** (05/09/2026), con le due foto di esempio CC0 e nessuna foto tua;
tutti gli altri sono in `../../docs/design/galleria/`. La **pagina delle impostazioni della 1.2.0** è
quella del gate **S14** del **19/09/2026** (qui sotto). Della **1.4.0** c'è
`s23_pagina_round2_elenco.png` (l'elenco e l'anteprima con un Round 2, con la riga «Vale per»), insieme agli altri
scatti `s23_pagina_*` del 27/12/2026. Del gate del **14/09/2026** resta la pagina
com'era prima di quelle novità (nella 1.1.0 cambiano solo i testi della sezione «Aiuto»): `s13_ux4_page_it_editor_400.png` («Ritaglio» aperto, con la
cornice e l'anteprima dell'orologio sotto) e `s13_ux4_page_it_adv_400.png` («Altre impostazioni»
aperte). Dal gate della notte prima restano la pagina intera (`s13_ux3_page_it_400.png`), la tessera
appena aggiunta (`s13_ux3_page_it_after_add_400.png`), la ✕ al primo tocco
(`s13_ux3_page_it_del_arm_400.png`), la pagina in tedesco su uno schermo stretto
(`s13_ux3_page_de_editor_360.png`) e l'anteprima confrontata al pixel con l'emulatore
(`s13_ux3_preview_editor_dark_b.png`).

Dal gate **S14** (19/09/2026 sera) c'è il set della disposizione nuova, **«Ora in basso»**:
`s14_emery_l2_24h.png` (Anton, 24 h), `s14_emery_l2_12h.png` («PM» accanto alle cifre),
`s14_emery_l2_qv.png` (con la Quick View il blocco sale), `s14_emery_l2_xl.png` (testo
ingrandito), `s14_emery_l2_leco.png` (Font di sistema), `s14_emery_l2_francois_t3d.png`
(Francois One, «contorno con ombra»), `s14_emery_l2_sync.png` (sincronizzazione in corso),
`s14_flint_l2_24h.png` e `s14_flint_l2_qv.png` sul Pebble 2 Duo. Della pagina (in inglese):
`s14_page400_settings.png` e `s14_page360_settings.png` («Aspetto dell'ora» a 400 e a 360 px, con
le tre disposizioni e il Font senza frecce), `s14_page400_editor_adv.png` («Regolazioni della
foto» con «Ottimizza» spuntata di serie) e `s14_page400_prev.png` (l'anteprima con l'ora in
basso).

Restano nella stessa cartella, come **storia** delle versioni precedenti: la pagina prima del
rifacimento (`s10_page_*.png`, `s11_page_es_settings.png`, `s11_page_pt_settings.png`,
`s12_page_prev_*.png`, `s12_page_tiles_eye.png`), la data sull'orologio con la lingua forzata
(`s10_emery_a_lang_*.png`, `s10_flint_a_lang_de.png` / `…_fr`, `s11_emery_a_es.png` con «do 6 sep»,
`s11_emery_a_pt.png` con «Dom 6 de Set», `s11_flint_a_pt.png`, e la lingua automatica in
`s11_emery_a_auto_en.png`, «Sun 6 Sep» con i passi «6,532») e l'icona di sincronizzazione con «k/n»
(`s10_emery_a_sync.png`, `s10_emery_b_sync.png`, `s10_flint_a_sync.png`).

## Che cosa cambia nella 1.4.0 (27/12/2026)

- **Pebble Round 2**: la foto riempie lo schermo rotondo e l'ora sta dentro il cerchio nelle tre disposizioni.
  La pagina mostra il cerchio mentre ritagli e un'anteprima rotonda. Provato **solo in emulatore**.
- **Aspetto dell'ora foto per foto**: con «Vale per» una foto può avere la sua disposizione, il suo font, il suo
  stile delle cifre e il suo colore; il resto segue le altre.
- **Orologi di modello diverso sullo stesso telefono**: ogni foto vale per il modello con cui l'hai aggiunta.
  Il limite di 12 foto e le impostazioni generali sono in comune.
- **Aiuto**: via l'avviso di avvio lento; ora c'è scritto che rimuovere e reinstallare Galleria può cancellare le
  foto aggiunte.
- Il requisito non cambia: PebbleOS **4.44.3** o più recente.

## Che cosa cambia nella 1.1.0 (24/12/2026)

- **Il mese della data nella lingua giusta.** Con la lingua «Automatica» alcuni *language pack*
  dell'orologio traducono il giorno ma lasciano il **mese in inglese** («Gio 24 Dec»). Ora, se il pack
  non traduce i mesi, Galleria usa i suoi: vale per italiano, tedesco, francese, spagnolo e portoghese.
- **Un telefono nuovo non azzera più le impostazioni.** Collegando l'orologio a un altro telefono (o
  reinstallando l'app Pebble), la pagina mostra le impostazioni **che l'orologio ha già**, e «Salva»
  cambia solo quello che hai toccato. Prima il primo Salva riportava tutto ai valori di partenza.
- **Le foto aggiunte da un telefono che non ha ancora sentito l'orologio** vanno negli ultimi posti
  liberi invece che nei primi, così è più difficile sovrascrivere una foto che era già al polso.
- **Batteria**: un avviso di batteria che non cambia né la percentuale né la carica non fa più
  ridisegnare lo schermo.
- **Testi di aiuto** riscritti: niente più tempi di invio promessi, il requisito di PebbleOS, e
  «rimuovi e reinstalla» solo come ultima risorsa.
- **Requisito nuovo**: PebbleOS **4.44.3** o più recente (qui sotto).

## Requisiti

- **Orologio**: Pebble Time 2 (`emery`), Pebble 2 Duo (`flint`) oppure, dalla **1.4.0** del 27/12/2026,
  Pebble Round 2 (`gabbro`), provato solo in emulatore. Le piattaforme compilate sono in `targetPlatforms`
  di `package.json`.
- **Firmware minimo**: dalla **1.1.0** serve **PebbleOS 4.44.3 o più recente**, perché da quella
  versione le release si compilano con l'SDK **4.44** (decisione **D168**). La **1.0.0**, la
  release precedente, gira da PebbleOS **4.32.0** in su: era compilata, come tutte le precedenti, con
  l'SDK 4.33.1 (decisione D5, storia in `../../docs/design/galleria.md` §2).
- **Se il firmware è più vecchio**, Galleria (dalla 1.1.0 in poi) si installa ma **non parte**: l'orologio mostra «This app
  requires a newer version of the Pebble firmware.» e il riquadro può tornare ogni 30 secondi circa;
  riavviare l'orologio non serve. Se ne esce in due modi: scegliendo un'altra watchface dal menu
  **Watchfaces** prima che il riquadro ritorni (Galleria è l'ultima voce: si sale con **Su**), oppure
  **aggiornando PebbleOS** dall'app Pebble; poi si può tornare a Galleria. Il firmware minimo non si
  può dichiarare in `package.json`, e né lo store né l'app Pebble fermano l'aggiornamento: conviene
  aggiornare prima l'orologio.
- **Permessi** (dalla **1.2.0**, del 24/12/2026): Galleria ne chiede **uno solo, «Health»** (la
  salute), per mostrare i passi di oggi. Installando Galleria dallo store, nell'app Pebble compare l'autorizzazione a
  leggere i dati sulla salute (visto su Android il 25/12/2026, con i passi sull'orologio). Se lo
  neghi, da PebbleOS **4.48.0** al posto dei passi compare «-»,
  e i passi tornano quando lo ridai; con un PebbleOS precedente negarlo non ha effetto (letto nel
  sorgente). Il permesso negato e ridato è stato visto solo in emulatore, con la 4.48.3, non ancora con
  un telefono vero.
- **Telefono**, solo per caricare le foto: app Pebble per **Android ≥ 1.8.0.7** (04/08/2026), la
  prima che apre il selettore di file nella pagina di configurazione. Per lo sviluppo serve anche
  **≥ 1.10.0**, la prima con il receiver che il trasporto `--adb` del `pebble` CLI usa per aprire
  la Dev Connection senza toccare la UI (prima di quella versione resta `--phone <IP>`). Su **iOS**
  il selettore lo gestisce WebKit: **provato il 06/09/2026** (caricamento e sincronizzazione di una
  foto riusciti), ma il giro completo non è finito (`PIANO.md` §7,
  `../../docs/design/galleria-s8-risultati.md` §S8b).
- Senza telefono l'app funziona lo stesso: foto e impostazioni stanno nella memoria dell'orologio.

## Come si usa

### Caricare le foto (la pagina delle impostazioni)

Dall'app Pebble: l'orologio → **elenco delle app** → Galleria → ⚙ **Impostazioni**. Si apre una
pagina in una colonna sola, intitolata **«Galleria»**, con sotto l'orologio collegato («Pebble
Time 2», «Pebble 2 Duo · bianco e nero», dalla 1.4.0 «Pebble Round 2», oppure «Orologio non collegato: foto
a colori»).
Nell'ordine in cui la scorri:

1. **Le tue foto** comincia con **Aggiungi foto**, in blu, che apre il selettore di file del
   telefono («scegli una foto dal telefono»). Mentre la foto si apre dice **«Un momento…»**;
   diventa grigio e spiega perché quando le foto sono già 12, oppure quando un'altra foto non
   entrerebbe nello stesso invio («Salva queste foto, poi riapri le impostazioni per aggiungerne
   altre»). Sotto il pulsante una riga conta le foto («3 di 12 foto»); finché non ne hai nessuna
   spiega quelle che vedi al polso e quante puoi metterne: «Senza foto tue, l'orologio mostra 2
   foto di esempio: spariscono quando arriva la tua prima foto. Ne puoi mettere fino a 12.»
2. Le tessere delle foto sono nell'**ordine delle foto** (con «Ordine: come l'elenco» è anche
   l'ordine in cui girano sull'orologio): ▲ ▼ per riordinare, ✕ per togliere. La **✕ chiede conferma
   con se stessa**: il primo tocco la fa diventare rossa e la riga in basso dice «Tocca di nuovo ✕
   per togliere *nome*», il secondo la toglie davvero (e qualunque altra cosa tu faccia nel
   frattempo la disarma: niente finestre di conferma e niente tempo che scade). La pagina risponde
   «Foto tolta: sparirà dall'orologio quando salvi»: dall'orologio la foto se ne va **al Salva**,
   come le aggiunte. Un badge dice se una foto è *da salvare*, *non è ancora sull'orologio*, *solo
   sull'orologio* o *da togliere e riaggiungere* (dalla 1.4.0 *solo per Time 2*, *Duo* o *Round 2*: vedi
   «Due orologi sullo stesso telefono»); quelle *solo sull'orologio* non si spostano. La
   riga «Questo è l'ordine delle foto: ▲ ▼ per cambiarlo» compare quando c'è davvero da riordinare:
   almeno due foto spostabili, ordine «come l'elenco» e un cambio foto attivo. Subito sotto, nella
   stessa sezione, c'è **«Cambio foto»**: ogni quanto cambia, in che ordine e ☑ «Scuoti il polso per
   cambiare foto» (dal 13/09/2026 stanno qui, non più in mezzo alle impostazioni dell'ora: parlano
   delle foto).
3. Scelta una foto si apre **«Ritaglio»**, subito sotto «Le tue foto»: in cima c'è il **nome del
   file** (le dimensioni in pixel restano nel suggerimento). La cornice è fissa nel rapporto dello
   schermo del **Pebble Time 2** (200:228); con un **Pebble 2 Duo** il rettangolo tratteggiato
   144:168 dentro la cornice è **la parte che finisce sull'orologio** (il resto è velato). Con un
   **Pebble Round 2** (dalla 1.4.0) la cornice è quadrata e la parte che si vedrà è il **cerchio
   tratteggiato**; anche l'anteprima e le miniature sono tonde. La
   cornice lascia una **corsia libera per lato**, così il pollice può scorrere la pagina senza
   trascinare la foto: sposti e ingrandisci la foto sotto la cornice (trascinamento, pinch,
   rotellina, slider, «Riparti da capo»). Sotto la cornice c'è l'**anteprima dell'orologio** (dal
   13/09/2026): la foto con i pixel veri e l'ora campione **12:34** nel font, stile, colore e
   contorno che hai scelto — «Così si vede sull'orologio» —, grande quanto lo schermo
   dell'orologio. Quello che si tocca di rado sta nel blocco **«Regolazioni della foto»**, chiuso:
   **Luminosità**, **Schiarisci le ombre**, **Sfumature** (Floyd–Steinberg; «Bayer 4×4» con le foto
   a colori oppure «Atkinson» sul Pebble 2 Duo; nessuna) e, **solo quando le foto vanno a colori**
   (Pebble Time 2, Pebble Round 2, oppure orologio scollegato), **«Ottimizza per lo schermo dell'orologio»**
   e **«Colori»** («come sull'orologio» oppure «senza correzione»). Dal **19/09/2026 «Ottimizza» è
   spuntata di serie** (prima era spenta): vale per le **foto nuove**, quelle già sull'orologio non
   cambiano (vedi «Dettagli tecnici»). Se uno di quei valori non è più quello di fabbrica il blocco
   si apre da solo — quindi ora si apre quando «Ottimizza» è **spenta**. Intanto i due pulsanti in
   fondo alla pagina diventano **«Usa questa foto»** e **«Non aggiungere»**: con **«Usa questa
   foto»** il ritaglio si chiude, la pagina scorre da sola alla **tessera nuova** (badge «da
   salvare») e in fondo compare in verde **«Foto aggiunta: tocca Salva per inviarla
   all'orologio»**, con sotto la riga grigia «Dopo Salva, le foto passano all'orologio una alla
   volta: tieni aperta l'app Pebble»; **«Non aggiungere»** chiude il ritaglio dicendo «Foto non
   aggiunta» e ti riporta su «Aggiungi foto».
4. Poi vengono le **Impostazioni**. In **«Aspetto dell'ora»**: **Disposizione** — dal 19/09/2026
   **tre voci**, in quest'ordine: «Ora in alto, info sotto», **«Ora in basso, info sopra»** e «Ora
   grande, senza info» —, **font** (una sola tendina: le frecce **‹ ›** per sfogliarli non ci sono
   più, e l'anteprima si aggiorna a ogni scelta), **«Stile cifre»** e **«Colore dell'ora»**.
   Scegliendo **«solo contorno»** o **«contorno con ombra»** con uno dei tre font stretti (Anton,
   Bebas Neue, Barlow Condensed) la pagina consiglia i due che rendono meglio, Francois One e
   Staatliches — e l'aiuto sparisce appena li scegli; con un **Pebble 2 Duo** collegato e «solo
   contorno» avvisa anche che lì il contorno delle cifre è **sottile**, e che con foto molto
   dettagliate conviene lo stile pieno.

   **Un aspetto diverso per una foto** (nato con la 1.3.0, nello store dalla **1.4.0**). Fino alla 1.2.0 le
   quattro voci valevano sempre per tutte le foto. Ora ogni foto può avere le sue, una per una: se di una foto
   cambi solo il font, le altre tre voci restano quelle di tutte.
   - **Una foto che c'è già**: sopra «Disposizione» c'è la riga **«Vale per»**, che parte da «tutte le
     foto». Scegli lì la foto (numero nell'elenco e fine del nome, per esempio «Foto 3 · …84512399»; se
     c'è, accanto si vede la miniatura) e cambia le voci che vuoi: quelle lasciate su **«come le
     altre»** seguono la scelta fatta per tutte le foto.
   - **Una foto che stai aggiungendo**: con «Ritaglio» aperto «Vale per» offre «tutte le foto» e
     **«solo questa foto»**. La foto nasce con le sue scelte solo se la riga è su «solo questa foto»
     quando tocchi «Usa questa foto».
   - **Il segno**: la tessera di una foto con scelte sue porta l'etichetta **«aspetto proprio»**. Se ce
     n'è almeno una, con «tutte le foto» una riga ricorda «Ciò che hai scelto per una sola foto non
     cambia.»
   - **Tornare indietro**: con la foto scelta in «Vale per», **«Rimetti come le altre»** toglie le sue
     scelte con un tocco. Con «tutte le foto», **«Stesso aspetto per tutte»** le toglie a tutte e
     chiede **due tocchi**: al primo la pagina dice «Tocca di nuovo per dare lo stesso aspetto a tutte
     le foto» (dalla 1.4.0 «… a tutte le foto di questo orologio»). I due pulsanti compaiono solo se c'è qualcosa da togliere, e il secondo non c'è mentre
     «Ritaglio» è aperto. Una foto tolta e aggiunta di nuovo riparte «come le altre», se mentre la
     aggiungi non le dai scelte sue.
   - **Resta uguale per tutte le foto**: bordo di contrasto, formato ora e zero davanti all'ora,
     «Insieme all'ora», lingua e cambio foto (ogni quanto, ordine, scossa). Con una foto scelta «Altre
     impostazioni» lo dice: «Queste impostazioni valgono per tutte le foto.»
   - Come ogni altra modifica, arriva all'orologio con **Salva**. Le foto di un altro telefono e quelle
     senza il formato di questo orologio non sono in elenco; la riga non compare se non c'è nessuna
     foto da scegliere. Le foto di esempio usano sempre l'aspetto di tutte.
5. Subito sotto «Colore dell'ora», ultima voce di «Aspetto dell'ora», c'è l'**«Anteprima»** (dal
   06/09/2026): la foto con i **pixel veri** — quella scelta con l'**occhio** 👁︎ in basso a sinistra
   della miniatura; mentre «Ritaglio» è aperto questa sezione sparisce, perché l'anteprima si vede
   sotto la cornice — con l'ora campione **12:34** nel font, stile, disposizione, colore e contorno
   che hai scelto, posizionata con la stessa griglia dell'orologio e con il colore automatico
   calcolato come sul polso. La didascalia nomina la foto («*nome*: così si vede con l'ora (12:34
   è solo un esempio)») e la riga sotto dice la decisione presa quando colore e bordo sono su
   «automatico» («Colore automatico: bianco · bordo di contrasto: no»; se ne hai fissato uno a
   mano resta la sola mezza riga di quello automatico, «Colore dell'ora: bianco» oppure «Bordo di
   contrasto: no»). È un'anteprima **onesta**, non un finto orologio:
   - l'occhio c'è **solo sulle foto aggiunte in questa sessione** (delle foto già sull'orologio la
     pagina ha soltanto la miniatura, non i pixel) e **solo se sono almeno due**, cioè quando c'è
     davvero da scegliere; con una foto nuova sola l'anteprima la mostra lo stesso. La scelta non
     si ricorda alla riapertura;
   - senza nessuna foto nuova resta uno **sfondo grigio** con le cifre bianche e la didascalia
     «Aggiungi una foto e la vedrai qui con l'ora» (se qualche foto è già sull'orologio: «…: quelle
     già presenti no»);
   - **non** si vedono la riga delle info, «PM», Quick View e testo ingrandito, e la nota lo dice
     **solo quando quella cosa sull'orologio c'è davvero**: «Con le 12 h sull'orologio compare anche
     PM» con il formato 12 ore, «Sull'orologio, **sopra o sotto** l'ora, compare quello che hai
     scelto: passi, batteria, data» con «Ora in alto» **o «Ora in basso»** e le sole caselle che hai
     acceso (se le hai tolte tutte, o con «Ora grande», la nota non compare); di Quick View e testo
     ingrandito la pagina non dice più niente;
   - con il **Font di sistema** e una delle due disposizioni con l'ora piccola («Ora in alto» o «Ora
     in basso») si vede la sola foto: «Font di sistema: qui non si vedono, sull'orologio sì» (dalla
     1.3.0 «Font di sistema: le cifre non si vedono qui, sull'orologio sì»; con «Ora
     grande» l'anteprima disegna Anton, come fa l'orologio);
   - **dalla 1.3.0** l'anteprima segue «Vale per». Di una foto già salvata la pagina non ha
     i pixel: si vedono **solo le cifre** su un fondo neutro, e la didascalia lo dice («*nome*: qui vedi
     solo l'ora, non la foto»; con il colore automatico aggiunge «sull'orologio il colore dipende dalla
     foto»). Con il Font di sistema e l'ora piccola non si vedono nemmeno le cifre: resta il fondo neutro
     con la nota qui sopra. Con «tutte le foto», se si vede una foto vera e in elenco ce ne sono almeno
     due, la didascalia aggiunge «L'aspetto vale per tutte le foto: per cambiarne una sola, sceglila in
     «Vale per».» L'occhio di una foto con un aspetto suo, o qualunque occhio se in «Vale per» è già scelta
     una foto, sposta lì anche «Vale per»;
   - se qualcosa va storto la sezione dice «Anteprima non disponibile» e il resto della pagina
     continua a funzionare.

   Dal 13/09/2026 l'anteprima si vede a **grandezza naturale**: 200 px di larghezza su Pebble
   Time 2, 144 su Pebble 2 Duo, 260 su Pebble Round 2 (lì è tonda), cioè esattamente quanto misura lo schermo dell'orologio (il disegno
   interno è al doppio della risoluzione, così resta nitido anche sui telefoni ad alta densità). È
   quanto Galleria occupa davvero al polso, non un poster.
6. In coda alle impostazioni, staccate da un filetto, ci sono la **«Lingua»** e il pulsante
   **«Altre impostazioni»**, chiuso, che apre quello che serve di rado: formato ora, zero davanti
   all'ora, bordo di contrasto e le caselle di quello che compare **insieme all'ora** (passi,
   batteria, data, telefono scollegato). Dal 19/09/2026 il gruppo si chiama **«Insieme all'ora»**,
   e non più «Sotto l'ora», perché quella riga sta **sotto** l'ora con «Ora in alto» e **sopra**
   con «Ora in basso». Se una di quelle voci non è di fabbrica — le caselle contano con «Ora in
   alto» e «Ora in basso», dove la riga si vede, non con «Ora grande» — oppure se la pagina non è
   riuscita a leggere le impostazioni dell'orologio, il blocco si apre da solo.
7. Poi c'è sempre la sezione **«Aiuto»**: una riga fissa che dice che cosa aspettarsi dopo Salva
   («Dopo Salva, le foto passano all'orologio una alla volta: l'orologio conta 1/3, 2/3… Tieni aperta
   l'app Pebble fino alla fine») e, sotto, un pulsante ripiegato. Dalla 1.4.0 si chiama **«Qualcosa non
   va?»**: dice quante foto puoi avere e quale PebbleOS serve, che cosa fare se al posto dei passi resta «-» e,
   come ultima risorsa, di rimuovere e reinstallare Galleria, con l'avviso che così si possono perdere le
   foto. Fino alla 1.3.0 si chiama «Galleria si avvia lentamente?» e non parla dei passi.
8. In fondo, sempre sotto il pollice, ci sono **due pulsanti**. **Salva** manda tutto all'orologio
   (sul telefono la pagina dice «Invio all'orologio…» e si chiude da sola). L'altro cambia nome
   secondo quello che hai fatto: **«Chiudi»** quando non c'è niente da perdere, **«Esci senza
   salvare»** quando ci sono modifiche e, al primo tocco, **«Esci comunque»** in rosso — il secondo
   tocco esce davvero. Sotto il messaggio una riga grigia ricorda che cosa manca: «Modifiche da
   salvare: tocca Salva per inviarle all'orologio» e, se hai aggiunto foto, «Dopo Salva, le foto
   passano all'orologio una alla volta: tieni aperta l'app Pebble». Se ti avvicini al limite del
   telefono compare anche un contatore dei KB in cima alla pagina; oltre il limite Salva si
   disabilita e la pagina dice quante foto togliere con ✕ (e prima ancora si spegne «Aggiungi foto»,
   così non ci arrivi per sbaglio).

**La pagina parla sei lingue** (quattro dalla **0.2.0** del 05/09/2026; **spagnolo e portoghese**
dalla **0.4.0**): **inglese, italiano, tedesco, francese, spagnolo e portoghese**. Di suo
segue la **lingua dell'orologio** (se è una di queste sei; altrimenti inglese), e la voce
**«Lingua (pagina e data)»** — dal 13/09/2026 in fondo alle impostazioni, sopra «Altre
impostazioni» — permette di sceglierne una a mano: sono **7 voci**, «Automatica (orologio:
Italiano)», «English», «Italiano», «Deutsch», «Français», «Español», «Português». Il
cambio è **immediato**, senza ricaricare la pagina e senza passare dall'orologio: tutti e sei i
dizionari (134 voci di testo per lingua nella 1.2.0, 149 nella 1.3.0, 148 nella 1.4.0) viaggiano
nell'indirizzo della pagina.

La stessa impostazione vale anche **sull'orologio**: con «Automatica» la data resta quella del
firmware (quindi segue il *language pack* installato, anche russo o cinese) — dalla **1.1.0** con il
mese preso da Galleria se il pack italiano, tedesco, francese, spagnolo o portoghese non lo traduce —,
mentre scegliendo una
lingua la data usa le abbreviazioni di quella lingua — «Sat 5 Sep», «Sab 5 Set», «Sa, 5. Sep»,
«Sam 5 Sept.» e, dalla 0.4.0, «sá 5 sep» e «Sáb 5 de Set» (le stesse abbreviazioni dei *language
pack* di PebbleOS) — e il separatore delle migliaia dei passi cambia di conseguenza (inglese
`6,532`, italiano, tedesco, spagnolo e portoghese `6.532`, francese `6 532`).

Le foto partono **una alla volta, a pezzi**: durante l'invio l'orologio mostra nella riga delle info
— sotto l'ora, o sopra con «Ora in basso» — una **freccia circolare** e «k/n» (nessuna parola: si
legge in qualunque lingua). Il numero della foto in corso lo manda il telefono, quindi il contatore
arriva a n/n anche quando qualche foto viene saltata (05/09/2026; unica eccezione: se a essere
saltata è proprio l'ultima). Dopo Salva la pagina si chiude da sola e l'invio **continua** nell'app
Pebble: **lasciala aperta** finché il contatore non arriva a n/n — è quello che la pagina stessa ti
ricorda dopo Salva.

L'**avviso di avvio lento** in cima alla pagina c'è solo fino alla 1.3.0; dalla 1.4.0 è tolto (decisione
dell'utente, **D244**). Con il firmware richiesto dalla 1.1.0 non ci si aspetta di vederlo.

### Due orologi sullo stesso telefono (dalla 1.4.0)

Ogni foto vale per l'orologio con cui l'hai aggiunta (decisione dell'utente, **D243**).

- Nell'elenco le foto di un altro orologio stanno **in fondo, spente**, con l'etichetta «solo per Time 2»,
  «solo per Duo» o «solo per Round 2». Non si spostano, ma la ✕ funziona.
- Se ne togli una, la pagina dice «Foto tolta: sparirà dal Time 2 quando salvi e lo ricolleghi»: se ne va dal
  **suo** orologio la prossima volta che lo colleghi, anche se adesso è collegato l'altro.
- I **12 posti sono in comune** fra tutti gli orologi, e anche le **impostazioni generali**: un Salva fatto con
  un orologio le porta anche sull'altro.
- Un orologio senza foto sue mostra le due foto di esempio, e la pagina lo dice: «3 di 12 foto, nessuna per questo
  orologio, che intanto mostra 2 foto di esempio».
- La pagina distingue i modelli, non i singoli orologi: due Pebble Time 2 per lei sono la stessa cosa.

Provato in emulatore con un Pebble Time 2 e un Pebble Round 2; con il Pebble 2 Duo solo nei test su PC.

### Sull'orologio

- **Ora in alto, info sotto** (di serie): cifre alte **fino a 66 px** sul Pebble Time 2 (**42 px**
  sul Pebble 2 Duo) su circa un terzo dello schermo, più una riga con passi, batteria e data (icona
  Bluetooth barrata al posto dei passi se il telefono non è connesso).
- **Ora in basso, info sopra** (dal 19/09/2026): le stesse cifre di «Ora in alto», ma **a filo del
  bordo di sotto** — il riempimento resta a 9 px dal fondo sul Pebble Time 2 (7 px sul Pebble 2 Duo)
  con qualunque font — e la riga con passi, batteria e data **sopra** le cifre: la metà alta della
  foto resta libera (volti, cieli). Quando compare la **Quick View** della timeline tutto il blocco
  **sale** con lo spazio che resta, e il colore del testo viene ricalcolato sulla fascia nuova.
- **Ora grande, senza info**: solo l'ora, HH sopra MM, cifre alte **fino a 94 px** sul Pebble Time 2
  (**62 px** sul Pebble 2 Duo) a tutto schermo. Durante una sincronizzazione anche «Ora grande»
  mostra il contatore, piccolo in basso a sinistra (dal 05/09/2026): sparisce da solo a
  trasferimento finito.
- **Font**: Anton (di serie), Bebas Neue, Barlow Condensed, Francois One, Staatliches e — con «Ora
  in alto» e «Ora in basso», non con «Ora grande» — il **Font di sistema** (nella pagina si chiama
  «Font di sistema (tranne Ora grande)»). La scelta si fa con una tendina sola: le frecce **‹ ›**
  sono sparite il 19/09/2026.
- **Stile cifre**: *pieno*, *solo contorno* (dentro le cifre si vede la foto, con un contorno
  spesso), *contorno con ombra* e *pieno con ombra* (con un'ombra sfalsata in basso a destra). Su
  **Pebble 2 Duo** lo schermo è in bianco e nero e l'ombra non è disponibile: le due voci con ombra
  sono **spente** (dove il telefono le mostra lo stesso dicono «(non sul Duo)») e valgono come le
  corrispondenti piatte. Con il **Font di sistema** lo stile non si applica (resta pieno).
- **Aspetto foto per foto** (dalla 1.3.0, non ancora nello store): quando arriva una foto con
  scelte sue, disposizione, font, stile cifre e colore dell'ora cambiano insieme alla foto; le altre
  usano l'aspetto scelto per tutte.
- **Cambio foto**: la foto cambia da sola ogni 5, 15, 30 o 60 minuti, ogni 3, **6** o **12** ore
  (le ultime due dal 19/09/2026), oppure una volta al giorno alle 4:00 — o **mai**, se preferisci
  tenerne una sola (di serie: ogni 30 min) —, in ordine «come l'elenco» o «a caso». Il calcolo
  dipende solo dall'ora, quindi a regime **non scrive nulla** in memoria: «ogni 12 h» cambia foto a
  **mezzanotte e a mezzogiorno**, «ogni 6 h» alle **0, 6, 12 e 18** (ore locali).
- **Scossa**: una scossa passa alla foto successiva (si può disattivare). La foto non cambia mentre
  l'orologio non è in primo piano né durante una sincronizzazione. Il salto **non viene conservato**:
  vale fino al riavvio di Galleria (quando esci e rientri, o riavvii l'orologio), poi la
  rotazione riprende dal suo programma, che dipende solo dall'ora. È voluto: scrivere in memoria a
  ogni scossa — ne bastano un centinaio al giorno di involontarie — è ciò che con il tempo rendeva
  lento l'avvio sui firmware di allora (vedi sotto).
- **Colore del testo**: calcolato sull'orologio a ogni cambio foto sulla fascia occupata dalle cifre
  (quella in basso con «Ora in basso»); bianco o nero, con contorno automatico quando la foto è
  troppo variegata perché un colore solo basti — cioè quando **almeno il 15 %** dei pixel della
  fascia è in conflitto con il colore scelto (dal 19/09/2026 basta il 15 % esatto; sul Pebble 2 Duo
  il contorno c'è comunque sempre). Si può anche forzare (**bianco**, **nero**, **giallo chiaro**,
  **blu scuro**; sul Pebble 2 Duo restano bianco e nero).
- **Lingua** (dalla 0.2.0; spagnolo e portoghese dalla **0.4.0**): con «Automatica» la data nella
  riga delle info è quella del firmware (segue il *language pack* dell'orologio; dalla 1.1.0 il mese
  viene da Galleria se il pack non lo traduce); scegliendo inglese,
  italiano, tedesco, francese, spagnolo o portoghese la data usa le abbreviazioni di quella lingua
  («do 6 sep», «Dom 6 de Set») e i passi il separatore giusto (`6,532` in inglese, `6.532` in
  italiano, tedesco, spagnolo e portoghese, `6 532` in francese). Nessuna parola compare durante la
  sincronizzazione: una **freccia circolare** e «k/n».
- Aggiornamento al **minuto**, mai i secondi, nessuna animazione, nessun timer continuo.
- Senza foto tue l'orologio mostra le **2 foto di esempio** incluse nell'app (foto CC0, vedi
  «Licenze»): spariscono quando arriva la tua prima foto.

### Qualcosa non va?

È anche il nome del pulsante nella sezione «Aiuto» della pagina, dalla 1.4.0.

**Al posto dei passi resta «-».** Galleria non può leggerli: apri Galleria nell'app Pebble e, nelle
autorizzazioni, consenti i dati sulla salute («Requisiti», «Permessi»). Se il trattino c'è solo per un minuto a
mezzanotte, è un difetto noto («Limiti noti»).

**Galleria si avvia lentamente.** Con **PebbleOS 4.44.3 o più recente**, cioè con il firmware che la 1.1.0 richiede, non dovrebbe
succedere. La lentezza veniva dal firmware: a ogni apertura l'orologio rileggeva tutto il file delle
foto, compresi i dati vecchi delle foto sostituite, in un tempo che cresceva molto più in fretta del
file. Il difetto è stato segnalato
([`coredevices/PebbleOS#2106`](https://github.com/coredevices/PebbleOS/issues/2106)) e **corretto dalla
4.40.0**: con la 4.47.2 e 4 foto, su un Pebble Time 2 vero, l'apertura del file misura **12 ms** (prima
circa 90 su un file nuovo e più di 2 secondi su uno pieno di dati vecchi); con 12 foto è stata misurata
solo in emulatore, 11 ms.

Se tornando all'orologio Galleria ci mette comunque **qualche secondo** a comparire, non è un guasto. In
quest'ordine:

1. **aggiorna PebbleOS** dall'app Pebble: con la 1.0.0 su un firmware più vecchio di 4.40.0 è questa la
   cura;
2. se non basta, **come ultima risorsa**, svuota la memoria di Galleria **rimuovendola e
   reinstallandola** dal telefono:
   1. apri l'**app Pebble**;
   2. tocca **Galleria** nell'elenco delle app dell'orologio;
   3. **rimuovi Galleria dall'orologio** — non «aggiornarla»: un aggiornamento conserva la memoria
      dell'app, una rimozione la cancella (il comando non si chiama allo stesso modo su iOS e Android);
   4. **reinstalla** Galleria.

⚠️ **Così si possono perdere le foto aggiunte nella pagina, per tutti i tuoi orologi**: con l'app Pebble di oggi
togliere Galleria svuota anche l'album sul telefono (letto nel sorgente dell'app e visto dal vivo il 25/12/2026,
**D275**). Riapri la pagina delle impostazioni: se le foto non ci sono più, aggiungile di nuovo, controlla le
impostazioni e tocca Salva.

## Limiti noti

- **12 foto** al massimo **in tutto**, anche con più orologi sullo stesso telefono: chi ne ha 12 sul Pebble Time 2 e
  collega un Pebble Round 2 deve toglierne qualcuna per aggiungerne. Anche le **impostazioni generali** sono in
  comune.
- **Un solo formato per orologio**: `raw6` per emery, `raw1` per flint, `raw6r` per gabbro (dalla 1.4.0). La
  pagina invia solo il
  formato dell'orologio collegato: una foto caricata da un Pebble Time 2 non è pronta per un Pebble
  2 Duo (la tessera lo segnala con «da togliere e riaggiungere»; dalla 1.4.0 con «solo per Time 2»).
- **Una foto che gira sull'orologio ma non è nell'elenco** (rara): il suo posto è occupato, nell'elenco, da una foto
  per un altro orologio. Non è persa. Per farla comparire: togli la foto che ne occupa il posto (sparirà anche dal
  suo orologio), salva e riapri la pagina; compare come «solo sull'orologio» e si può togliere.
- **Reinstallare Galleria può cancellare le foto** aggiunte nella pagina, per tutti gli orologi («Qualcosa non va?»).
- **Alle 00:00 i passi sono «-» fino alle 00:01**: difetto vecchio, su tutti e tre gli orologi e anche nella 1.2.0
  e nella 1.4.0 pubblicate. Visto in emulatore il 27/12/2026, mai guardato su un orologio vero. Si corregge in una
  versione successiva (**D273**; decisione dell'utente, **D280**).
- **iOS provato solo in parte** (06/09/2026, `../../docs/design/galleria-s8-risultati.md` §S8b): la
  pagina si apre in WKWebView (URL di 128–138 k caratteri, tetto riconosciuto a 200 KB) e una foto è
  arrivata sull'orologio, ma restano da fare il salvataggio con più foto, la prova con 12 foto, la
  lingua forzata e, dal 19/09/2026, la tendina del font con il picker a ruota di iOS (le frecce
  ‹ › non ci sono più); la Dev Connection dell'app iOS cade spesso. Il percorso più collaudato resta
  Android.
  Con la pagina del **14/09/2026** (85.476 B) l'indirizzo era già di **195.223** caratteri senza foto
  tue su Pebble Time 2 e arrivava a **221.703** con 12 foto: molto oltre i 138 k che iOS ha aperto
  finora. La pagina di S14 è più corta di 418 B — la sua parte in base64 passa da 113.968 a **113.412**
  caratteri (⌈85.058 / 3⌉ × 4) — ma l'ordine di grandezza non cambia: i due totali
  restano da rimisurare al prossimo gate. Con la 1.1.0 la parte in base64 è di **113.304** caratteri; con
  3 foto l'indirizzo misura circa 202.000 caratteri su Pebble Time 2. Con la 1.3.0 (aspetto foto
  per foto, 25/12/2026, mai uscita da sola) la parte in base64 è di **121.064** caratteri e
  l'indirizzo ad album vuoto di **207.624** su Pebble Time 2 e **183.957** su Pebble 2 Duo; un
  indirizzo così lungo non è mai stato provato su un iPhone, e su Android il massimo aperto davvero è
  209.247 (19/09/2026). Con la 1.4.0 (27/12/2026, album vuoto e orologio già visto) è di **212.275** caratteri su
  Pebble Time 2, **188.608** su Pebble 2 Duo e **212.276** su Pebble Round 2: sul primo e sull'ultimo supera quel
  massimo già senza foto. Su iPhone, con il tetto di 200 KB, entrano 3 foto del Round 2 per Salva (4 del Time 2,
  12 del Duo): è un calcolo, mai provato. Vedi `PIANO.md` §7.
- **La memoria dell'app non si rimpicciolisce mai da sola**: eliminare o sostituire foto non libera
  spazio nel file dell'orologio (il firmware lo ricompatta solo quando è quasi pieno). Con PebbleOS
  4.40.0 o più recente un file cresciuto non dovrebbe più rallentare l'avvio: vedi «Qualcosa non va?».
- **Un orologio, un telefono**: Galleria è pensata per un telefono per volta. Se due telefoni hanno
  **entrambi** salvato impostazioni proprie, vince l'ultimo che si collega; un telefono che non le ha mai
  salvate prende invece quelle dell'orologio (dalla 1.1.0). Il caso opposto, più orologi e un telefono, è in
  «Due orologi sullo stesso telefono».
- **Pebble 2 Duo in francese**: con i passi a quattro cifre e la batteria al 100 % i nomi dei mesi più
  lunghi non entrano nella riga delle info, e la data si accorcia («Mer 30»).
- Il salto di foto con la **scossa** non sopravvive al riavvio di Galleria (scelta voluta: vedi
  «Sull'orologio»).
- Niente PNG sull'orologio in v1; «Ora grande» non ha la riga delle info (passi, batteria, data).
- L'**anteprima** nella pagina è onesta ma parziale: conosce i pixel delle **sole foto aggiunte in
  quella sessione** (l'occhio per sceglierle compare da due foto nuove in su; con «Ritaglio» aperto
  l'anteprima si sposta sotto la cornice), mostra un'**ora campione** (12:34) e non disegna la riga
  delle info, «PM», Quick View né il testo ingrandito; con il **Font di sistema** non disegna le
  cifre (salvo «Ora grande», dove l'orologio stesso usa Anton).
- L'**aspetto foto per foto** (1.3.0) è provato solo in emulatore, sul PC e in Firefox: su
  un orologio o un telefono veri non è mai girato. Se la stessa foto ha aspetti diversi su due telefoni,
  vince l'ultimo che si collega.
- La **1.4.0** è uscita senza una prova su un orologio o un telefono veri (decisione dell'utente, **D279**): si
  prova con l'app dello store. Non si è mai visto dal vivo, con nessuna versione, un aggiornamento sopra
  un'installazione esistente; in emulatore, dalla 1.2.0 su Pebble Time 2, foto e impostazioni restano.
- Il **Pebble Round 2** (dalla 1.4.0) è completo sull'orologio e, dal 27/12/2026, nella pagina:
  una foto aggiunta lì arriva all'orologio. Ma **vale solo per l'emulatore**: nessun Round 2 vero è mai stato
  provato, quindi resa dello schermo, leggibilità vicino al bordo, tempi e consumo non si conoscono. La pagina per
  il Round 2 si è vista solo in Firefox e in un motore WebKit da banco, mai dentro l'app Pebble di un telefono
  vero. Per scelta dell'utente si prova solo così, senza tester (**D242**, confermata da **D260**).
- Se l'orologio **cambia fuso** di un numero intero di ore, l'ora vecchia può restare fino al minuto
  successivo, al massimo 60 secondi (visto in emulatore; scelta dell'utente, **D240**).
- La pagina delle impostazioni è in **sei lingue** (en/it/de/fr/es/pt), ma il **listing dello store**
  resta in inglese: lo store Pebble non è localizzato e, dal **18/09/2026**, anche le note di rilascio
  si scrivono solo in inglese (quelle della 0.2.0 e della 0.4.0, con una riga per lingua, restano come
  storia).
- I passi nella riga delle info si aggiornano al **tick del minuto** (mai i secondi): un
  cambiamento appare entro un minuto.

## Struttura del progetto

```
src/c/         main.c, ui_time.c, ui_photo.c, ui_digits.c, model.c, storage.c, sync.c, settings.c
               ui_photo_rnd.c: la foto sullo schermo rotondo, al posto di ui_photo.c (S21)
               ui_time_rnd.h: l'ora sullo schermo rotondo, un pezzo di ui_time.c (S22)
               logica pura senza pebble.h (testabile su host): timefmt.c, luma.c, crc.c,
               photo_codec.c, rotation.c, sync_proto.c, datefmt.c (data per lingua, S10+S11),
               round_geom.c (righe del cerchio e formato raw6r, S21; la tabella è in round_table.h,
               generato: mai a mano)
               + gal_types.h, settings.h, digit_metrics.h, look.h (aspetto per foto: una parola di
               16 bit per slot); gal_log.h (log) e gal_chk.h/.c (build di prova: puntatori nulli
               passati all'SDK e creazioni fatte fallire apposta, S22)
src/pkjs/      index.js (eventi Pebble, modalità dev, retry), album.js (album in localStorage e
               diff), sync.js (motore), devserver.js, crc.js, b64.js, formats.js (elenco unico
               dei formati delle foto, S21), config_page.js (generato),
               i18n.js (dizionari della pagina, generato), digit_masks.js (maschere delle cifre
               per l'anteprima, generato)
i18n/          messages.json: i testi della config page in it/en/de/fr/es/pt (sorgente unica,
               148 chiavi × 6 lingue) + README.md (formato, rigenerazione, regole del lessico)
src/pkjs/config/  sorgenti ES5 della config page: page.html, page.css, page_core.js, page.js,
               pipeline.js (porting byte-esatto di tools/photo_prep.py, dal S23 anche il raw6r),
               preview.js (motore dell'anteprima: porting di ui_time.c, ui_time_rnd.h, ui_digits.c e luma.c)
resources/     photos/ (2 demo raw6+raw1+raw6r), digits/ (strip PNG delle cifre), fonts/ (TTF sorgente,
               NON entrano nel .pbw)
store/         quello che serve per pubblicare: icone 48/80/144 e screenshot emery/flint (generati
               da make_assets.py), description.txt, release_notes_*.txt, LISTING.md (il listing,
               con «affermazione → fonte») e PUBLISH.md (la ricetta di pebble publish)
test/          test host in C (gcc) + test node + selftest Python; test_ui_time.c disegna l'ora su PC
               con il C vero e controlla che stia nello schermo (S22); preview_oracle.c e
               test_preview_oracle.js confrontano l'anteprima della pagina con quel C, pixel per
               pixel (S23); fixtures/ con i dati dei test,
               fra cui logs/ (14 log veri di emulatore e orologio più due sintetici, per
               galleria_logstats.py)
../../tools/   photo_prep.py (foto → raw6/raw1/raw6r), gen_round_table.py e round_geom.py (righe del
               cerchio → round_table.h), gen_sysfont_metrics.py (misure dei font di sistema per
               test_ui_time.c), gen_digits.py (TTF → strip + digit_metrics.h + digit_masks.js),
               build_config_page.py (inlina la config page), build_i18n.py
               (messages.json → i18n.js + fixture), galleria_gloss_check.py (glossario ↔ dizionario),
               galleria_devserver.py (config page dell'emulatore), galleria_browser.py,
               galleria_logstats.py (riepilogo dei log dell'orologio), gen_test_cards.py (test card per
               soglie luma e LUT)
```

Documenti: `PIANO.md` (piano a sessioni, memoria in §5, problemi aperti in §7),
`../../docs/design/galleria.md` (design), `../../docs/design/galleria-s6-config-page.md`
(config page), `../../docs/design/galleria-s10-i18n.md` (multilingua),
`../../docs/design/galleria-s11-lingue-es-pt.md` (spagnolo e portoghese) e
`../../docs/design/galleria-s12-anteprima.md` (anteprima della watchface),
`../../docs/design/galleria-s13-ux-casual.md` (il rifacimento della pagina delle impostazioni, D49–D135),
`../../docs/design/galleria-s14-feature-v1.md` (le cinque feature del 19/09/2026),
`../../docs/design/galleria-s18-release-110.md` (la 1.1.0),
`../../docs/design/galleria-s20-base-nuova-120.md` (la 1.2.0),
`../../docs/design/galleria-af-aspetto-per-foto.md` (la 1.3.0, l'aspetto foto per foto, D205–D222),
`../../docs/design/galleria-s21-round2.md` (la 1.4.0, la foto sul Pebble Round 2, D223–D237),
`../../docs/design/galleria-s22-round2-ora.md` (la 1.4.0, l'ora dentro il cerchio, D238–D259),
`../../docs/design/galleria-s23-round2-pagina.md` (la 1.4.0, la pagina per il Round 2 e i due orologi, D260–D277),
`../../docs/design/galleria-s24-release-140.md` (la release 1.4.0, D278–D286),
`i18n/README.md`, `CLAUDE.md` (regole di lavoro sull'app).

### Dettagli tecnici

Dietro le frasi di «Come si usa»: le altezze delle cifre (66/94 px su emery, 42/62 su flint) sono le
righe disponibili al riempimento in `src/c/digit_metrics.h`, riempite per intero da Anton — Barlow
Condensed e Francois One si fermano a 61 px con «Ora in alto» e «Ora in basso», e contorno e ombra
sporgono di qualche pixel in più; l'orologio dichiara ancora nel messaggio di saluto i millisecondi di
apertura del file, ma dalla 1.4.0 finiscono solo nei log: l'avviso di avvio lento, che scattava sopra
«0,4 s + 0,1 s per foto», non c'è più (**D269**); i tempi di avvio misurati su un Pebble Time 2 sono in `PIANO.md`
§4, esito S8-perf (**2,7 s** su un file gonfio contro **0,31–0,36 s** dopo la reinstallazione, con
PebbleOS 4.36.2, cioè prima della correzione del firmware).

Dietro le novità del **19/09/2026** (sessione S14, cinque feature per la v1.0; spec
`../../docs/design/galleria-s14-feature-v1.md`):

- **«Ora in basso» non è un disegno nuovo**: è «Ora in alto» **specchiato dentro la sua fascia**
  (`src/c/ui_time.c`, l'unica formula è `prv_ay()`), e la fascia è ancorata al fondo dell'area
  libera dello schermo. Per questo il riempimento delle cifre finisce sempre alla stessa riga con
  qualunque font, la riga delle info sta sopra, e con la Quick View basta ricalcolare la fascia
  (decisione **D136**: nessun byte nuovo nelle impostazioni, «Ora in basso» è il valore 2 di
  «Disposizione»).
- Il **contorno automatico** si accende da `LUMA_HALO_PCT` = **15 % compreso** (`src/c/luma.h`,
  decisione **D140**: prima quella soglia bisognava superarla; la stessa regola sta in `ui_time.c`,
  in `preview.js` dell'anteprima e nei tool `photo_prep.py` e `gen_test_cards.py`).
- **«Ottimizza per lo schermo dell'orologio» è spuntato di serie** (decisione **D138**, che rovescia
  la **D6** «spento finché non lo conferma lo schermo vero»): vale per le **foto nuove**, quelle già
  sull'orologio non cambiano. Le card di prova di `gen_test_cards.py` vanno quindi ripassate
  **spegnendo** la casella.
- Gli **intervalli «ogni 6 h» e «ogni 12 h»** (decisione **D139**) non aggiungono stato: la
  rotazione resta il conto dei minuti locali diviso l'intervallo, quindi cadono su ore tonde. Le
  **frecce del font** sono uscite (**D137**) e la pagina delle impostazioni ne è uscita più
  leggera: **85.058 B** inlinati, con l'avviso soft a 86.016 B e il tetto a 98.304 B (**84.977 B**
  con la 1.1.0 e la 1.2.0; **90.798 B** con l'aspetto foto per foto, sopra l'avviso, accettato con
  la decisione **D212**, e **7.506 B** sotto il tetto; **93.085 B** con la 1.4.0, **5.219 B** sotto il tetto).

Dietro le novità della **1.1.0** (`../../docs/design/galleria-s18-release-110.md`):

- **Mese in automatico** (**D173**): Galleria chiede al firmware il nome di dicembre; se risponde «Dec»
  e la lingua dell'orologio è una delle cinque diverse dall'inglese, il pack non traduce i mesi e il
  nome viene dalla tabella di `src/c/datefmt.c`. Il giorno della settimana resta quello del pack.
- **Impostazioni e telefono nuovo** (**D174**, **D178–D180**): il messaggio di saluto dell'orologio porta
  anche le impostazioni; un telefono che non ne ha mai salvate di proprie le copia, e al Salva cambiano
  solo i campi toccati nella pagina (`src/pkjs/album.js`, `src/pkjs/index.js`).
- **Batteria** (**D175**): l'orologio ridisegna la riga delle info solo se cambiano la percentuale o lo
  stato di carica.

Dietro l'**aspetto foto per foto** (1.3.0, 25/12/2026, uscita con la 1.4.0; spec
`../../docs/design/galleria-af-aspetto-per-foto.md`):

- **Sull'orologio** ogni foto porta una parola di 16 bit (`src/c/look.h`, **D206**): quattro campi, uno
  per voce, dove 0 vuol dire «come le altre». Sta in 16 bit che prima erano sempre a zero, quindi il
  record resta di **234 B** e chi non usa la funzione ha un file identico a quello della 1.2.0
  (**D207**).
- **Dal telefono** l'aspetto di una foto nuova viaggia con la foto; quello di una foto già sull'orologio
  cambia con un messaggio solo, senza rimandare la foto (**D208**). Un telefono che non ha mai deciso
  l'aspetto di una foto mostra quello dell'orologio e non lo impone (**D209**).
- **Tornando alla 1.2.0** con almeno una foto con aspetto proprio l'album resta vuoto finché il telefono
  non rimanda le sue foto, e gli aspetti si perdono: `store/PUBLISH.md`, «Ritorno indietro».

Dietro il **Pebble Round 2** (1.4.0, 26–27/12/2026, nata sul ramo `round2` e ora su `main`, provata solo in
emulatore; spec `../../docs/design/galleria-s21-round2.md` per la foto,
`../../docs/design/galleria-s22-round2-ora.md` per l'ora e
`../../docs/design/galleria-s23-round2-pagina.md` per la pagina):

- **Formato `raw6r`** (**D226**): di ogni riga dello schermo si memorizzano solo le colonne dentro il cerchio,
  6 bit per pixel, **40.680 B** a foto contro i 34.200 del Time 2. La tabella delle righe (**D227**) ha una fonte
  sola, `../../tools/round_geom.py`, e dalla 1.4.0 pubblicata non si può più cambiare.
- **Sull'orologio** la foto resta a 6 bit anche in RAM e diventa a 8 bit solo mentre si disegna, otto righe per
  volta (**D228**): una bitmap intera a 8 bit non lascerebbe memoria.
- **L'ora** (**D238**, **D248–D252**) usa le stesse cifre del Time 2, messe sulle righe dove il cerchio è
  abbastanza largo; la riga delle info sta vicino al centro. Tutto ciò che si disegna resta ad almeno
  **6 px dal bordo**: è una scelta prudente, non una misura del vetro. A 12 ore le cifre sono centrate da
  sole e «AM»/«PM» sta alla loro destra. Con la Quick View «Ora in basso» si disegna come «Ora in alto».
- **Il codice rotondo non cambia quello per emery e flint** (**D229**, **D250**). Rispetto alla 1.3.0 lì cambia
  solo `storage.c`, senza la conversione dei dati delle build di sviluppo di inizio settembre (**D239**):
  nessuna versione pubblicata li ha mai scritti.
- **I tempi di disegno non sono mai stati misurati** su un orologio. Una prima misura si può fare già adesso sul
  Pebble Time 2 con la sonda `drawprobe` (passo D di `../../docs/design/galleria-s20-prova-android.md`). Per
  misurare il codice vero su un Round 2 servirebbe un hook dentro Galleria: non c'è, perché senza quell'orologio
  e senza tester (**D242**) nessuno potrebbe usarlo.
- **La pagina** (**D263–D266**) fa il `raw6r` con gli stessi byte di `photo_prep.py`, a parità di pixel 260×260 (il
  ridimensionamento lo fa il browser). L'anteprima rotonda è uguale pixel per pixel al C vero compilato su PC: lo
  controlla a ogni `make -C test` il bersaglio `previewtest`, per tutti e tre gli orologi.
- **Due orologi** (**D243**, **D267**): l'album sul telefono resta uno. Un campo in più, `due`, ricorda per ogni modello
  di orologio che cosa resta da dirgli: le foto da togliere e l'ordine. Chi ha un orologio solo vede il telefono
  comportarsi come con la 1.3.0.

## Build, test, emulatore

```bash
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh
cd ~/ProgettiClaude/Pebble/apps/galleria

make -C test pagecheck        # dizionari, config page inlinata e tabella del cerchio aggiornati: PRIMA di ogni build
python3 ../../tools/build_i18n.py   # solo i dizionari (i18n/messages.json → src/pkjs/i18n.js)
pebble clean && pebble build 2>&1 | grep -A4 "MEMORY USAGE"   # SDK 4.44: sviluppo e release (PebbleOS >= 4.44.3)
python3 ../../tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health \
  --expect-platforms emery,flint,gabbro --max-fw-min 4.44.3 \
  --expect-version 1.4.0 --expect-uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 \
  build/galleria.pbw                                         # controllo di SVILUPPO: uscita 0
# Il controllo di RELEASE ha le stesse attese (è quello della 1.4.0 pubblicata), ma si fa sul file congelato (qui sotto)

pebble install --emulator emery --logs
pebble screenshot --emulator emery --no-open shot_emery.png
pebble install --emulator flint && pebble screenshot --emulator flint --no-open shot_flint.png
pebble install --emulator gabbro && pebble screenshot --emulator gabbro --no-open shot_gabbro.png   # foto e ora dentro il cerchio

make -C test                  # tutti i test host: C (gcc), node, selftest Python (uscita 0 in 184 s il 27/12/2026, S23; 29 bersagli C)
make -C test ctest            # i soli test C, anche con -j8
make -C test previewtest      # l'anteprima della pagina contro il C vero, pixel per pixel, sui tre orologi (è già dentro `make -C test`)
make -C test mutants          # 89 guasti voluti in preview.js e pipeline.js: i test li devono vedere tutti (~25 s; fuori da `make -C test`)
make -C test csptest          # config page dei tre orologi con e senza la CSP dell'app Android, in Firefox headless (~28 s; la prima volta serve la rete; fuori da `make -C test`)
../../tools/gate/gate_core.sh prova1 all   # gate ripetibile: ~1 ora (3.586 s nella corsa af2a del 25/12/2026), emulatore in esclusiva, fa `pebble wipe`; prima leggere ../../tools/gate/README.md
../../tools/gate/gate_round.sh prova2      # lo stesso per gabbro, ~43 min (gate_core.sh di serie prova emery e flint); stesse avvertenze
../../tools/gate/gate_round.sh prova3 RB   # robustezza: creazioni fatte fallire una per volta, sulle tre piattaforme
../../tools/gate/gate_round.sh prova4 P1 P2 P3 P5 P4   # S23: foto dalla pagina vera al Round 2 (218 s). P, D e F6.flint girano solo se scritti nel comando
../../tools/gate/gate_round.sh prova5 D0 D1 D2 D3 D4 D5 D6 D7 D8   # S23: un telefono e due orologi, insieme e in ordine (280 s)
../../tools/gate/gate_flows.sh prova6 F6.flint         # S23: la pagina vera sul Pebble 2 Duo

# config page in emulatore (dev server al posto della pagina data:)
python3 ../../tools/galleria_devserver.py --page-dir src/pkjs/config
BROWSER=true pebble emu-app-config --emulator emery &
python3 ../../tools/galleria_browser.py open-emu     # Firefox headless via geckodriver

# foto su gabbro in emulatore: dalla pagina (comandi qui sopra, con --emulator gabbro), oppure dal dev server con --formats
python3 ../../tools/galleria_devserver.py --formats raw6,raw1,raw6r --album a.jpg b.jpg

# preparare una foto a mano, senza telefono
python3 ../../tools/photo_prep.py --out resources/photos --name demo_1 --stats foto.jpg
python3 ../../tools/photo_prep.py --formats raw6r --out /tmp/prep --name prova --stats --preview foto.jpg   # schermo rotondo
```

**Controllo di release.** Il comando qui sopra è quello di sviluppo e non basta per pubblicare: la release si fa
**da `main`** e sul file congelato fuori dal repo (`store/PUBLISH.md`). L'ultima è la **1.4.0**
(27/12/2026): da lì in poi la procedura aspetta **tre** piattaforme, emery, flint e gabbro. Il numero della
prossima non è deciso.

### Sull'orologio reale (S8)

Serve il telefono: l'orologio parla con il PC **attraverso l'app Pebble**. Nell'app: scheda
dell'orologio → ⋯ → **Dev Connection**, e Settings → Connectivity → **Use LAN developer
connection** (mostra l'IPv4 del telefono). Poi, con `IP` = quell'indirizzo:

```bash
pebble ping --phone IP                              # "Pong!" = collegamento ok
pebble ping --phone IP -vvv 2>&1 | grep -i watchversion   # firmware e modello dell'orologio
pebble install galleria_test.pbw --phone IP --logs  # SOLO una build «Galleria Test» (qui sotto), mai build/galleria.pbw; installa e resta attaccato ai log (il .pbw PRIMA delle opzioni: con --adb un percorso dopo il flag diventerebbe il seriale)
pebble logs --phone IP                              # solo i log (Ctrl-C per chiudere)
pebble screenshot --phone IP --no-open shot.png     # dallo schermo; --no-correction = colori nominali
```

- **Mai `build/galleria.pbw` su un telefono o un orologio veri**, né con `--phone` né con `--adb` o
  `--cloudpebble` (decisione **D193**): ha l'UUID della
  Galleria dello store, e un `.pbw` con quell'UUID caricato a mano la stacca dallo store. L'app Pebble la
  segna come installata manualmente, non la aggiorna più e per tornare alla versione dello store chiede
  «Sostituisci», che cancella foto e impostazioni (letto nel sorgente dell'app, mai provato). Si installa
  solo **«Galleria Test»**: la stessa app costruita in una copia fuori dal repository, con nome
  `Galleria Test` e UUID `78b2285a-2a77-4b5d-aad6-19d6a99e7626`.
- **Alternative al trasporto**: `--adb` (app Android ≥ 1.10.0: forza la LAN da solo e dà anche
  `adb logcat`; `tools/setup-adb.sh` e `tools/README.md` §15) e `--cloudpebble` (richiede
  `pebble login`). ⚠️ `--phone` **senza IP** significa CloudPebble, non «il telefono».
- **Chiudere i log senza perderli**: `timeout -s INT 600 pebble logs --phone IP > run_s8_x.log 2>&1`
  — con SIGTERM il gestore di Ctrl-C del tool non gira e il log shipping resta acceso sull'orologio
  (saltano anche gli `atexit`, come la rimozione dell'`adb forward`);
  `timeout` esce 124 anche quando ha interrotto pulito.
- Nessun comando `emu-*` funziona sull'orologio reale (sono dell'emulatore), né `pebble insert-pin`.
- Riepilogo dei log e test card del gate:

```bash
python3 ../../tools/galleria_logstats.py run_s8_*.log --md   # 13 sezioni (tools/README.md §16)
python3 ../../tools/gen_test_cards.py --check                # 18 card in ~/galleria-gate/cards (§17)
```

Procedura passo passo, con cosa fa l'utente e cosa aspettarsi a ogni passo:
`../../docs/design/galleria-s8-runbook-android.md`; il giro di prove sul telefono previsto prima di
pubblicare la 0.4.0 è `../../docs/design/galleria-s13-ux4-gate-telefono.md` (Android e iPhone): la
0.4.0 (18/09/2026), la 1.0.0 (20/09/2026) e la 1.1.0 (24/12/2026) sono uscite senza quel gate,
che resta utile a release uscita. Anche la **1.2.0** (24/12/2026) è uscita senza la prova su Android con
«Galleria Test», per decisione dell'utente (**D204**): la prova si è fatta dopo, il **25/12/2026**, con l'app
installata dallo store; passi ed esiti in `../../docs/design/galleria-s20-prova-android.md`. Lo stesso vale per la **1.4.0** (27/12/2026,
**D279**): la prova con l'app dello store spetta all'utente.

Hook di debug (`GALLERIA_DEFINES="..." pebble build`), rigenerazione delle cifre e comandi completi:
`CLAUDE.md` di questa cartella.

**Memoria e tempi**: la tabella per sessione è in `PIANO.md` §5 e il budget in
`../../docs/design/galleria.md` §8 — sono l'unica fonte dei numeri, qui non se ne riportano copie
che invecchiano.

## Licenze

- **Codice dell'app**: **MIT** — decisione **U1** presa dall'autore il **05/09/2026**. Il testo integrale è in
  **`LICENSE`** nella radice del repository («Copyright (c) 2026 **Rediro**»); il repository
  (`https://github.com/Rediro-MC/galleria-da-polso`) è pubblico (decisione **U4**).
- **Autore**: **Rediro** (decisione **U2**; `package.json` → `"author"`). **Versione**: **1.4.0**, pubblicata
  il **27/12/2026** (tag `v1.4.0`; Pebble Round 2 e, dalla **1.3.0** mai uscita da sola, l'aspetto foto per
  foto). Prima la **1.2.0** del **24/12/2026** (stesso programma della 1.1.0, permessi nuovi); prima della 1.2.0 la **1.1.0**, dello stesso giorno (novità in «Che cosa cambia nella 1.1.0»), la **1.0.0** del
  **20/09/2026** (le cinque novità di **S14**: vedi «Dettagli tecnici») e la **0.4.0** del
  **18/09/2026** (spagnolo e portoghese più la pagina delle impostazioni rifatta;
  la 0.2.0 è stata il multilingua di S10, la **0.3.0** è stata scritta ma non è mai stata
  pubblicata); la **0.1.0** è stata la prima release pubblica in **beta** (decisione **U7**; tag git
  `v0.1.0-beta`).
- **Font delle cifre**: Anton, Bebas Neue, Barlow Condensed Bold, Francois One e Staatliches, tutti
  **SIL Open Font License 1.1** (testo integrale e provenienza in `resources/fonts/`). I TTF non
  entrano nel `.pbw`: dell'app fanno parte solo le immagini delle cifre. Credito facoltativo per lo
  store: «Cifre: Anton, Bebas Neue, Barlow Condensed, Francois One, Staatliches (SIL OFL 1.1)».
- **Foto demo**: due foto **CC0 1.0** di Wikimedia Commons, quindi senza obbligo di attribuzione —
  «Northern Lights at Lauklines Norway» di Sebastian Kowalski (scura → testo bianco) e «Bryce Canyon
  After Snow (Unsplash)» di Emanuel Hahn (chiara → testo nero). Provenienza, comandi di preparazione
  e CRC in `resources/photos/README.md`.
- SDK e strumenti Pebble: PebbleOS Apache-2.0, pebble-tool MIT, SDK con EULA proprietaria
  (`../../PIANO-SVILUPPO-PEBBLE.md` §13).
- **Materiale di terzi** ridistribuito nel repository (codice Pebble MIT, palette Apache-2.0, font OFL,
  foto demo CC0, screenshot storici CC-BY-SA-4.0): `../../THIRD-PARTY-NOTICES.md`.

## Pubblicazione nello store (S9)

**Pubblicata il 05/09/2026 (0.1.0 beta)**: https://apps.rePebble.com/cdf80cc3bf6745b1a310e4c8 — store Core, app `cdf80cc3bf6745b1a310e4c8`, autore Rediro, categoria Faces; esito in `store/PUBLISH.md` (in testa), comando di creazione in `store/LISTING.md` §6.

**Aggiornamento 0.2.0 (S10, multilingua)**: note di rilascio in `store/release_notes_0.2.0.txt`
(inglese + una riga per lingua) e comando in `store/PUBLISH.md` §4, variante «nuova release»
(`--version 0.2.0 --release-notes "$(cat store/release_notes_0.2.0.txt)"`). Lo store **non è
localizzato**: nome e descrizione restano in inglese.

**Aggiornamento 0.4.0 (spagnolo e portoghese, pagina delle impostazioni rifatta)**: stessa variante
«nuova release» (`--version 0.4.0 --release-notes "$(cat store/release_notes_0.4.0.txt)"`, sei
righe, una per lingua). La **0.4.0 è stata pubblicata il 18/09/2026** (tag `v0.4.0`); dopo di
lei sono uscite la **1.0.0**, la **1.1.0**, la **1.2.0** e la **1.4.0**, qui sotto. ⚠️ La **0.3.0 non è mai
uscita**: le sue novità sono uscite con la 0.4.0 e delle sue note di rilascio resta solo il testo,
in `store/LISTING.md` §3.1 (il file `store/release_notes_0.3.0.txt` è uscito dal repo il
**17/09/2026**).

**Aggiornamento 1.0.0 (S14: «Ora in basso», intervalli «ogni 6 h» e «ogni 12 h», contorno
automatico dal 15 %, «Ottimizza» spuntata di serie, via le frecce del font)**: stessa variante
«nuova release» (`--version 1.0.0 --release-notes "$(cat store/release_notes_1.0.0.txt)"`, 505
caratteri — 506 B con il newline finale —, **solo in inglese**). La **1.0.0 è stata pubblicata il 20/09/2026 alle 00:14** (tag
`v1.0.0`, commit `dd628c0`; record completo della release in `store/PUBLISH.md`).

**Aggiornamento 1.1.0 (S18)**: richiede **PebbleOS 4.44.3 o più recente**. La **1.1.0 è stata pubblicata
il 24/12/2026**: compilata con l'SDK 4.44, controllata con `tools/pbw_info.py` (con le attese di allora, in `store/PUBLISH.md`)
e caricata con `pebble publish --pbw`, cioè proprio il `.pbw` controllato; note in
`store/release_notes_1.1.0.txt` (solo in inglese), record completo e procedura in `store/PUBLISH.md`.

**Aggiornamento 1.2.0 (S20)**: stesso programma della 1.1.0, con il manifest nuovo e **un solo permesso,
«Health»**; serve sempre PebbleOS 4.44.3 o più recente. La **1.2.0 è stata pubblicata il 24/12/2026 alle
23:36**, dal commit `7b88741`: `pebble publish --pbw` ha caricato proprio il file già controllato, senza
ricompilare (decisione **D192**), e il file che lo store serve è identico. Per decisione dell'utente (**D204**) è
uscita **senza prova su telefoni o orologi veri**; la prova si è fatta subito dopo, il **25/12/2026**, con l'app
dello store su un Pebble Time 2 (PebbleOS 4.48.3) e un telefono Android: installazione, passi, data in italiano,
pagina delle impostazioni, una foto e «Ora in basso», nessun difetto trovato. Non provati: l'aggiornamento
sopra un'installazione esistente, il permesso negato, più di una foto, l'iPhone, il Pebble 2 Duo. Il tag
git `v1.2.0` è su quel commit, messo il 25/12/2026. Note in
`store/release_notes_1.2.0.txt` (solo in inglese), record completo in `store/PUBLISH.md`.

**Aggiornamento 1.4.0 (S24)**: Pebble Round 2, aspetto dell'ora foto per foto, più orologi sullo stesso telefono
(«Che cosa cambia nella 1.4.0»); serve sempre PebbleOS 4.44.3 o più recente. La **1.4.0 è stata pubblicata il
27/12/2026 alle 20:17**, dal commit `2e48dc8` (tag git `v1.4.0`), con `pebble publish --pbw`: il file che lo store
serve è identico a quello congelato e collaudato in emulatore. Nello stesso comando sono partiti i **12
screenshot** della cartella `store/` (5 emery, 3 flint, 4 gabbro), con `--replace-screenshots` (**D281**); i tre
flint sono quelli rifatti il 20/09/2026. Il Round 2 è dichiarato «tested only in the emulator». Per decisione
dell'utente (**D279**) è uscita **senza prova su telefoni o orologi veri**: si fa dopo, con l'app dello store. Note
in `store/release_notes_1.4.0.txt` (solo in inglese), record completo in `store/PUBLISH.md`. La **1.3.0 non è mai
uscita da sola**.

Con la 1.0.0 sono cambiati anche **nome e descrizione**, ma non insieme. Il **nome è fatto**: l'app nello store si
chiama **«Galleria»** (verificato il **19/09/2026**; non più «Galleria for Pebble», decisione
**D42**), rinominata dall'utente **dalla dashboard**, non con il `PATCH`. La **descrizione online
è quella della 1.4.0** (**1.072 caratteri**), caricata il **27/12/2026** con `pebble app-update` (prima quella della
1.2.0, 941 caratteri, dal 24/12/2026; quella della 1.1.0, mandata con il `PATCH` dello stesso giorno, 887 caratteri; quella della 1.0.0, dal
20/09/2026, 827 caratteri; dal 19/09/2026 sera la riscrittura con «Beta 0.4.0», 794; prima ancora
quella della 0.2.0, 777): dice «Needs PebbleOS 4.44.3 or newer», «Designed
for Pebble Time 2 (colour display); also runs on Pebble 2 Duo and on Pebble Round 2 (Round 2 tested only in the
emulator)», «Three layouts: time on top or at
the bottom», «Each photo can have its own layout, font, digit style and time colour», «Galleria asks for one permission, Health, to show your step count» e «Settings page in
English, Italian, German, French, Spanish and Portuguese»; non dice più che il caricamento delle foto è
provato su un telefono. Nome e descrizione **non si cambiano con `pebble publish`**, ma con `pebble app-update`
(c'è nel pebble-tool 5.5.1, mancava nella 5.2.0; usato la prima volta per la 1.2.0): con `--name Galleria` e
`--description` li manda insieme, da `store/description.txt`, **subito e senza conferma**, quindi si
esegue **solo su richiesta dell'utente**. Il `PATCH` multipart di `store/PUBLISH.md` §0.1, usato fino alla
1.1.0, non è servito; **ogni** `PATCH` deve riportare `title=Galleria`, altrimenti l'app torna al nome vecchio.

**Regola dal 18/09/2026**: le release notes dello store si scrivono **solo in inglese** (niente righe
per lingua); le sei righe della 0.4.0 e quelle della 0.2.0 restano come storia.

Il testo definitivo del listing non sta più qui: nome, descrizione, release notes, crediti e note per
lo store sono in **`store/LISTING.md`** (la descrizione pronta da incollare anche in
`store/description.txt`, le note di rilascio in `store/release_notes_0.1.0.txt`,
`store/release_notes_0.2.0.txt`, `store/release_notes_0.4.0.txt`, `store/release_notes_1.0.0.txt`,
`store/release_notes_1.1.0.txt`, `store/release_notes_1.2.0.txt`, `store/release_notes_1.4.0.txt`), e la riga
`pebble publish` con prerequisiti, limiti della CLI e passi Rebble è in **`store/PUBLISH.md`**.

Le decisioni **U1–U9** sono state prese il **05/09/2026**: U1 licenza **MIT** (`LICENSE` in radice),
U2 autore **Rediro**, U3 le due foto demo **CC0** restano, U4 repository **pubblico** →
`--source "https://github.com/Rediro-MC/galleria-da-polso"`, U5 **SDK 4.33.1 confermato** (firmware
≥ 4.32, D5 chiusa; superata dalla **1.1.0**, che passa all'SDK 4.44: D168), U6 visibilità della prima release **gestita sul portale developer** (dalla CLI
non si ottiene una release riservata), U7 versione **0.1.0 (beta)** con tag git `v0.1.0-beta`,
U8 **indicatore di sync anche nel layout B** (R10, nella build della 0.1.0), U9 issue su PebbleOS
**rimandata** (poi aperta il **20/09/2026**: `coredevices/PebbleOS#2106`,
https://github.com/coredevices/PebbleOS/issues/2106). Al 27/12/2026 resta il **gate sul telefono**
(runbook `../../docs/design/galleria-s13-ux4-gate-telefono.md`, lo fa l'utente quando vuole: la
0.4.0, la 1.0.0, la 1.1.0, la 1.2.0 e la 1.4.0 sono uscite senza, ma resta utile a release uscita); la
prova della **1.2.0** su Android con l'app dello store è fatta (25/12/2026) e restano i punti non provati
(`../../docs/design/galleria-s20-prova-android.md`); quella della **1.4.0** è da fare; nello store il nome è
**«Galleria»**, l'ultima release è la **1.4.0 del 27/12/2026** e online c'è la sua descrizione
(1.072 caratteri). Gli altri residui sono in
`../../docs/CONTINUA-QUI.md`.
