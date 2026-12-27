# Galleria sul Pebble Round 2 — blocco 3 (S22): l'ora dentro il cerchio

> **S22, 26/12/2026. Blocco 3 del piano `galleria-s19-piano-blocchi.md`, sul ramo `round2`, versione in lavorazione 1.4.0.**
> Porta l'**ora** dentro lo schermo rotondo del Pebble Round 2 (`gabbro`, 260×260) nelle tre disposizioni, toglie la
> conversione dei dati di settembre e aggiunge le prove di robustezza. **Vale solo per l'emulatore**: nessun numero di questo
> documento viene da un Round 2 vero (l'utente non lo ha, D184) e per sua scelta non si cercano tester (D242). Non cambiano
> protocollo, messageKeys, record dei dati salvati, pagina sul telefono (blocco 4). Niente è pubblicato e niente è committato (D241).
> → **27/12/2026 (S23)**: anche il **blocco 4**, la pagina sul telefono, è fatto (`galleria-s23-round2-pagina.md`), solo su PC e in emulatore. Il C
> è rimasto quello di questo documento: i binari di emery e flint sono identici a `rif-s22`. I due blocchi stanno insieme nell'albero di lavoro,
> non committati.
>
> **Segni**: **[V]** visto nel sorgente o provato, **[P]** dedotto, **[N]** non verificato.
> **Parole**: *fascia* = le righe dello schermo che la watchface ridisegna a ogni minuto; *strip* = l'immagine con le dieci cifre di un
> font; *riempimento* = il corpo della cifra, attorno ha un *anello* di 2 px e, sotto a destra, un'*ombra* di 2 px; *corda* = la larghezza
> del cerchio a una certa riga; *Quick View* = il riquadro del prossimo appuntamento, che copre le righe 161–219; *inchiostro* = ogni
> pixel disegnato sopra la foto (cifre, testi, icone, con anello, ombra e alone); *build di prova* = compilata con una define di debug,
> mai pubblicata; *AF* = la sessione dell'aspetto dell'ora foto per foto (la 1.3.0); *schema 1* = il vecchio formato dei dati salvati
> sull'orologio, usato solo dalle build di sviluppo fino a inizio settembre (§5); *shim* = un finto SDK che fa compilare il C su PC;
> *mutante* = un guasto messo apposta per vedere se un test lo scopre; *lenti e scettici* = agenti che rileggono il codice, e altri che
> provano a smentirne i rilievi.

## 0. In breve

- Sul Round 2 le tre disposizioni («Ora in alto», «Ora grande», «Ora in basso») stanno nel cerchio con ogni font, a 12 e 24 ore, con
  la Quick View e con il testo grande dell'orologio. Tutto l'inchiostro resta ad **almeno 6 px dal bordo** (§3.8).
- Il codice rotondo sta in un file a parte, `src/c/ui_time_rnd.h`: **il codice macchina di Pebble Time 2 e Pebble 2 Duo non cambia
  per colpa del rotondo**. Cambia invece, per tutti, `storage.c`: è sparita la conversione dei dati di settembre (−632 B).
- Una build di prova nuova (`gal_chk.h`) segnala ogni funzione dell'SDK chiamata con un puntatore nullo e fa fallire a comando una
  creazione: in emulatore un puntatore nullo passa in silenzio, sull'orologio vero è un «App fault».
- Numeri di oggi (build pulita, senza define): statico **30.880 / 30.768 B** (emery / flint), **30.688 B** gabbro; risorse invariate.

## 1. Decisioni

### 1.1 Risposte dell'utente (26/12/2026, parole sue)

| # | Parole dell'utente | Domanda del piano S19 | Che cosa vuol dire |
|---|---|---|---|
| **D238** | «per il Round 2 (a): tutti e tre le disposizioni» | 9 | sul Round 2 «Ora in alto», «Ora grande» e «Ora in basso» |
| **D239** | «togli conversione dei dati di inizio settembre.» | 11 (b) | via la conversione persist dallo schema 1 al 2 (§5) |
| **D240** | «non aggiornare subito dopo cambio di fuso se al massimo bisognerà aspettare 1 minuto.» | 11 (a) | il tick resta `MINUTE_UNIT`, senza `HOUR_UNIT`: dopo un salto di ore intere l'ora si corregge al minuto successivo (≤ 60 s) |
| **D241** | «aspetta sempre a committare su github. Preferisco che fai il lavoro di commit in un secondo momento» | (8) | nessun commit e nessun push a fine blocco: solo su sua richiesta, più avanti |
| **D242** | «(b) nessun messaggio; i test su round 2 li facciamo solo da emulatore» | 12 | nessun messaggio ai tester: cadono il passo 3.6 e il 4.7 del piano |
| **D243** | «(a) ogni foto vale per l'orologio a cui è stato aggiunto» | 13 | due orologi sullo stesso telefono: opzione (a). Lavoro del blocco 4 |
| **D244** | «(a) rimuoviamo avviso» | 14 | via l'avviso «si avvia lentamente», resta la procedura breve nell'Aiuto. Lavoro del blocco 4 |
| **D245** | «vedi risposta 6 facciamo test solo su emulatore» | 15 | il Round 2 esce provato solo in emulatore, senza attendere tester |
| **D246** | «(a)» | 16 | screenshot dello store per il Round 2 con le due foto demo CC0. Lavoro del blocco 5 |
| **D247** | «uscirà tutto in un blocco solo la 1.4.0» | — | una sola release, la **1.4.0**, con dentro anche l'aspetto per foto: la 1.3.0 non esce da sola |

Restano aperte per sua scelta: «vedremo in un secondo momento» e «decideremo in un secondo momento per entrambe».
**Letture dell'orchestratore, da confermare**: la prima riguarda quando unire `round2` in `main`; la seconda le due domande di AF
(anteprima delle foto già salvate, bordo di contrasto foto per foto). In D245 «risposta 6» è letta come la risposta sui tester (D242).
D245 vale per il Round 2: la dichiarazione «tested only in the emulator» nella scheda resta, e la prova breve sul Pebble Time 2 con
«Galleria Test» prima della release (piano, passo 5.2) non è toccata da questa risposta: si chiede nel blocco 5. Il numero di una
correzione urgente resta da decidere.
→ **27/12/2026 (S23)**: l'utente ha risposto. Niente tester, solo emulatore (**D260**, conferma D242 e D245); `round2` si unisce a `main` a blocchi
finiti, quando lo chiede lui (**D261**); l'anteprima delle foto già salvate resta com'è (**D262**). Senza risposta il bordo di contrasto per foto,
che resta generale. La prova sul Time 2 si chiede ancora nel blocco 5.

### 1.2 Scelte dell'orchestratore (l'utente può rovesciarle)

| # | Scelta | Perché |
|---|---|---|
| **D248** | Geometria dell'ora sul rotondo: righe, fasce e posizioni di §3 | le cifre scendono dove la corda basta; la riga info sta sulle righe larghe 260 |
| **D249** | A 12 ore le cifre sono centrate **da sole** e «AM»/«PM» si appende a destra | centrando il blocco intero, come sui rettangolari, le cifre finirebbero contro il bordo |
| **D250** | Il codice rotondo sta in `ui_time_rnd.h`, un pezzo di `ui_time.c` raggiunto con le macro `RND_*`; riferimento nuovo per l'identità dei binari: `rif-s22` | una riga aggiunta sopra un `APP_LOG` cambia i binari di tutti (D229); il riferimento della 1.3.0 non vale più dopo D239 |
| **D251** | Con la Quick View «Ora in basso» si disegna come «Ora in alto»; «Ora grande» diventa una riga sola senza riga info, come sui rettangolari | in cima al cerchio la riga info non entra |
| **D252** | Regola del margine: tutto l'inchiostro ad almeno **6 px** dal bordo del cerchio, provata su ogni minuto del giorno dal test host e, sui casi del collaudo, dall'emulatore | nessuno ha misurato il bordo del vetro di un Round 2; la vecchia guida del Time Round parlava di 2 px coperti dalla cornice |
| **D253** | Build di prova per la robustezza: `gal_chk.h` (`GALLERIA_DEBUG_CHK`, `_FAIL`, `_FAIL_TO`, `_FAILIO`), inclusa da `gal_log.h` | §7 |
| **D254** | Build di prova per la geometria: `GALLERIA_DEBUG_GEOM` (righe `geo:`), `GALLERIA_DEBUG_INK` (riga `ink:`), `GALLERIA_DEBUG_CS` (finge il testo grande) | §4.3 |
| **D255** | Un file dello schema 1 vale come un file senza record; le chiavi 2 e 10 restano riservate e non si cancellano più | nessuna versione pubblicata l'ha mai scritto (§5) |
| **D256** | Le soglie di memoria di gabbro restano quelle di D235 | sono spie di regressione; i valori misurati sono saliti (§8.3) |
| **D257** | Nessuna riga `ERROR` nuova se falliscono `window_create` o `layer_create` | sposterebbe i numeri di riga e il codice di emery e flint; la memoria libera è già nelle righe `heap` |
| **D258** | A fine blocco, non potendo committare (D241), una copia dell'albero di lavoro fuori dal repo | tre blocchi senza commit sono il rischio già visto in S17 |
| **D259** | La CI compila anche **tre build di prova** di Galleria (robustezza; geometria, inchiostro e foto; log estesi, heap e tempi), in un passo in fondo al lavoro `build`, dopo il caricamento degli artefatti | una build normale non usa `gal_chk.c` e `gal_chk.h`: dimenticati nel commit, la CI resterebbe verde. Il passo riscrive `build/`, per questo sta in fondo |

### 1.3 Che cosa ne è delle decisioni di prima

- **D229** («righe invariate», identità con la 1.3.0): l'identità con la **1.3.0** finisce con D239, perché `storage.c` cambia per tutti.
  La regola resta, con un riferimento nuovo: la build «1.3.0 meno la conversione», congelata fuori dal repo in
  `~/galleria-gate/s22-2026-12-26/rif-s22/`. Rispetto a quella, emery e flint devono restare identici (§8.1).
- **D236** (geometria dell'ora di gabbro uguale a quella del Time 2 fino al blocco 3): chiusa da D248.
- **D235** (soglie di gabbro): confermata da D256.
- **D222** e **D224**: la 1.3.0 resta su `main`, ma non uscirà da sola (D247); l'unione di `round2` in `main` è rinviata (lettura
  dell'orchestratore, da confermare: §1.1). → 27/12/2026 (S23): confermata, a blocchi finiti (D261).

## 2. Fatti accertati

| Fatto | Come |
|---|---|
| Corda del cerchio: riga 0 = 34 px, 20 = 142, 40 = 190, 50 = 208, 60 = 222, 80 = 242, 100 = 254, da 113 a 146 = 260 | [V] `round_table.h` |
| I font di sistema sono gli stessi file del Time 2. «AM»/«PM» in Gothic 14 Bold: 18 px; cifre: 6 px (Gothic 14), 8 (Gothic 18), 10 (Gothic 24); LECO 60: cifra 38 (`1` 31, `7` 36), `:` 17, quindi «00:00» = 169 | [V] sonda `textprobe` in emulatore (4.44.3) e file dei font del firmware |
| La larghezza di un testo è la somma degli avanzamenti, senza crenatura; il testo non rientra da solo e il cerchio lo taglia in silenzio, senza puntini | [V] sorgente del firmware 4.44.3, uguale nella 4.48.3 |
| Le lettere con la coda scendono sotto il box: fino a 3 righe con Gothic 18 Bold, 4 con Gothic 24 Bold | [V] sonda e file dei font |
| Dimensione del testo: di serie «Large» come sul Time 2; l'utente può scegliere la più grande (ExtraLarge) dalle impostazioni dell'orologio. Il comando dell'emulatore la rifiuta sul rotondo | [V] sorgente del firmware e del pebble-tool |
| Quick View: riquadro sulle righe 161–219, area libera 260×161; durante l'animazione l'area scende per un attimo a 157; da 220 in giù la watchface si vede ancora | [V] sorgente; 161 e 220 visti anche in emulatore (S19, S21) |
| Nessun comando grafico usato da Galleria scrive fuori dalla maschera del cerchio | [V] sorgente del firmware |
| In emulatore l'indirizzo 0 si legge senza errore; sul Time 2 e sul Round 2 veri no | [V] sorgente e immagini dell'SDK; [P] il comportamento dell'orologio |
| Nessuna fonte ufficiale dà un margine dal bordo per il Round 2 | [V] cercato in guida, issue e forum |

Rapporti della ricognizione, fuori dal repo: `~/galleria-gate/s22-2026-12-26/wf/` (`fw.md`, `gate.md`, `hosttest.md`, `storage.md`,
`robust.md`, `docs.md`).

## 3. Geometria (D248)

Le strip delle cifre sono quelle a colori del Time 2: taglia A alta 72 righe (riempimento fino a 66), taglia B alta 100 (fino a 94).
Le coordinate sono righe e colonne dello schermo, da 0 a 259; gli intervalli `[a, b)` escludono `b`.

### 3.1 «Ora in alto»

| Che cosa | Righe |
|---|---|
| Cifre: riempimento | da **52** (strip 50..121; con i font più bassi il riempimento finisce prima) |
| Cifre con il font di sistema (LECO 60) | box 49..108, cifre 67..108 |
| Riga info | **125..146** (22 righe; con il testo grande 123..150, 28 righe) |
| Fascia | **[47, 149)**; con il testo grande [47, 153) |

La fascia non parte dalla riga 0: sopra la 47 l'ora non arriva. Così a ogni minuto si ridisegna meno foto, e il colore del testo
si decide sulle righe dove il testo sta davvero.

### 3.2 «Ora in basso»

Lo specchio di «Ora in alto», alzato di 3 righe (sotto le cifre, oltre all'anello, c'è l'ombra): una riga `y` alta `h` va a
`257 − y − h`. Riga info **110..131**, riempimento delle cifre fino alla riga **204** con ogni font (anello e ombra fino alla 208),
LECO 166..207. Fascia **[108, 210)**; con il testo grande riga info 106..133 e fascia [104, 210).

### 3.3 «Ora grande»

Ore sopra minuti, ogni riga centrata. Riempimento delle ore **28..121** (strip 26..125), dei minuti **136..229** (strip 134..233):
il blocco è a metà schermo. Fascia **[133, 260)**, come sui rettangolari dalla riga dei minuti in giù; il colore si decide su
tutto il cerchio. Ore a una cifra: la cifra sta al centro.

### 3.4 12 ore e «AM»/«PM» (D249)

Le cifre sono centrate da sole e le celle non si stringono. «AM»/«PM» sta 4 px a destra della griglia delle cifre:
- «Ora in alto»: base delle lettere sulla base delle cifre;
- «Ora in basso»: capo delle lettere sul capo delle cifre (in basso il cerchio stringe);
- «Ora grande»: a destra dei minuti, capo delle lettere sul capo delle cifre (riga 136), dove il cerchio è largo 260.

### 3.5 Riga info, icone, contatore di sync

La riga info sta sulle righe attorno al centro. Margine dal bordo: **20 px più il rientro del cerchio su quelle righe** (0–2 px),
contro i 4 dei rettangolari: passi (o icona Bluetooth, o icona di sync con «k/n») a sinistra, data a destra, batteria al centro.
Larghezza utile 216–220 px: le date più lunghe entrano quasi sempre intere; se non entrano si accorciano come sugli altri orologi.
In «Ora grande», durante una sync, icona e «k/n» stanno **sotto i minuti, al centro** (riga 236), dentro la fascia: fra l'ombra dei
minuti (fino alla riga 233) e il margine di 6 px in fondo ci stanno giuste le 18 righe dell'icona con il suo alone (234..251).

### 3.6 Quick View (D251)

| Disposizione | Con la Quick View aperta |
|---|---|
| «Ora in alto» | uguale: la fascia finisce alla riga 149 (153 con il testo grande), sotto le 157 righe libere nel momento peggiore |
| «Ora in basso» | si disegna come «Ora in alto» |
| «Ora grande» | riga singola con la strip A alla quota di «Ora in alto», senza riga info; fascia [47, 124) |

Sotto il riquadro, da 220 in giù, resta la foto (S21). Se un giorno l'area libera fosse più bassa della fascia, le cifre restano
dove sono e la riga info non si disegna.

### 3.7 Larghezza delle righe di cifre

Ogni riga di cifre sceglie il passo fra le cifre con la stessa regola dei rettangolari (2, 1, 0 px fra gli anelli, poi la riserva),
ma la larghezza disponibile è la **corda sulle righe che hanno inchiostro**, meno 6 px per lato. Con le strip di oggi tutte le righe
stanno con 2 px fra gli anelli, a 12 e a 24 ore.

### 3.8 Margine dal bordo (D252)

Regola: ogni pixel d'inchiostro (cifre con anello e ombra, testi con l'alone, icone) deve avere attorno a sé, in ogni direzione, almeno
**6 px** dentro la maschera del cerchio. Due misure, entrambe usate:
- **test host**: un pixel passa se il quadrato di lato 13 centrato su di lui sta tutto nella maschera di `round_table.h`;
- **emulatore** (riga `ink:`): margine di un pixel = il più grande `m` per cui `(2x − 259)² + (2y − 259)² ≤ (260 − 2m)²`, cioè quanto
  sta dentro il cerchio ideale di diametro 260 (che è tutto dentro la maschera del firmware).

Misurato con il prototipo del test su 207.360 disegni (ogni minuto × 12/24 ore × zero iniziale × 6 font × 3 disposizioni × Quick View):
nessun pixel sotto i 6 px con la prima misura, nessuno sotto i 7 con la seconda. Il caso più stretto è Barlow in «Ora in basso»
(ombra in basso a destra del `2`: 7,8 px dal cerchio ideale), poi Francois One in «Ora grande» (ombra in fondo ai minuti, 8,4 px) e
Barlow e Staatliches in «Ora in alto» (angolo in alto a destra di `3` e `7`, 8,4 px). Quei 207.360 disegni non comprendono il
contatore di sync di «Ora grande», che con il bordo di contrasto acceso è il punto più stretto di tutti: 6 px giusti (§3.5).

**Visto poi in emulatore** (corsa `s22r2`, §10.1): i 6 px li tocca **solo** quel contatore; cifre e riga info stanno ad almeno **8 px** in tutti gli
stati provati. Il test host, che prova ogni minuto, dà alle cifre un minimo di 6 con la misura del quadrato e di 7 con quella del cerchio.

## 4. Orologio (C, scritto da Fable)

### 4.1 File

| File | Che cosa |
|---|---|
| `ui_time_rnd.h` (nuovo) | la parte rotonda di `ui_time.c`: `prv_round_layout`, `prv_round_pick`, `prv_round_row_w`, `prv_round_layout_time`, `prv_round_layout_sync_b`, le build di prova `geo:` e `ink:`, le macro `RND_*` |
| `ui_time.c` | una `#include` e sette agganci `RND_*`; nessuna riga di log spostata |
| `round_geom.c/.h` | `round_rows_inset(y0, y1)`: il rientro comune a un intervallo di righe |
| `gal_chk.h`, `gal_chk.c` (nuovi), `gal_log.h` | build di prova per la robustezza (§7) |
| `storage.c`, `storage.h`, `gal_types.h` | via la conversione dello schema 1 (§5) |
| `main.c`, `ui_time.h` | un commento ciascuno (`main.c`: D240) |

### 4.2 Gli agganci

`ui_time_rnd.h` non è un header qualsiasi: è incluso una volta sola da `ui_time.c`, dopo le sue variabili statiche, e ne usa tipi,
variabili e funzioni. Sugli schermi rettangolari definisce solo macro che valgono zero o niente.

| Macro | Dove in `ui_time.c` | Sul rotondo | Sui rettangolari |
|---|---|---|---|
| `RND_LAYOUT()` | `ui_time_init`, dopo `prv_compute_layout` | `prv_round_layout()`: le righe di §3 | niente |
| `RND_PICK()` | in coda a `prv_pick_mode` | `prv_round_pick()`: fasce, zona del colore, margine della riga info | niente |
| `RND_TAKES(f)` | prima riga di `prv_layout_time` e di `prv_layout_sync_b` | chiama `f` ed esce: il rotondo ha le sue posizioni | niente |
| `RND_AY_TOP` | `prv_ay` e condizione `compact` | 47 | 0 |
| `RND_INFO_MX` | `prv_layout_info` | margine calcolato | `MARGIN_X` |
| `RND_COMPACT_DY(dy)` | `prv_update_proc` | 0 | `dy` |
| `RND_AFTER_DRAW(ctx)` | in fondo a `prv_update_proc` | solo nelle build di prova | niente |

`prv_compute_layout` resta alla lettera (la legge `test/gen_preview_fixture.py`); `prv_round_layout` ha assegnazioni con il numero
scritto, una per campo, per essere letta allo stesso modo. Regole per chi tocca questi file: in `ui_time.c` mai aggiungere o togliere
righe sopra un `APP_LOG` senza compensarle; il codice rotondo nuovo va in `ui_time_rnd.h`; `strip NULL` e `layer NULL` devono restare
casi previsti (ogni uso delle metriche è `m ? … : 0`).

### 4.3 Build di prova della geometria (D254)

| Define | Che cosa fa |
|---|---|
| `GALLERIA_DEBUG_GEOM=1` | dopo ogni disegno in cui è cambiato qualcosa scrive le posizioni calcolate, righe `geo:`; `=2` aggiunge un guasto voluto: le cifre, e «AM»/«PM» con loro, 40 px più a destra in ogni disposizione e con ogni font |
| `GALLERIA_DEBUG_INK=1` | dopo ogni disegno rilegge il framebuffer e conta l'inchiostro, riga `ink:` |
| `GALLERIA_DEBUG_CS=3` | finge il testo grande dell'orologio (ExtraLarge) |

Solo su gabbro. Formato delle righe (corpo entro 87 caratteri):

```
geo: t=<ora><a|p|-> lay=<0|1|2> font=<0..5> m=<modalità> bot=<0|1> b=<y>+<h> ub=<righe libere> cs=<dimensione del testo>
geo: r1 y=<riga 0 della strip> <glifo>@<x della cella>+<passo> …        (r2 = minuti in «Ora grande»)
geo: lt <x>,<y> <w>x<h>                                                  (ora con il font di sistema)
geo: am <x>,<y> <w>x<h>                                                  (AM/PM)
geo: L <x>,<y> <w> <s|b|y>      geo: B <x>,<y> <w> c<0|1>      geo: D <x>,<y> <w> n=<byte del testo>
geo: S <x>,<y> <w>x<h>                                                   (sync in «Ora grande»)
geo: end n=<righe del blocco>
ink: n=<pixel> x=<prima>..<ultima colonna> y=<prima>..<ultima riga> at=<x>,<y> min=<margine peggiore> bad=<pixel sotto 2 px>
```

`L` è la cella di sinistra della riga info (`s` passi, `b` Bluetooth, `y` sync), `B` la batteria (`c1` in carica), `D` la data.
Il blocco `geo:` esce solo quando cambia; `geo: end` porta il numero di righe, così una riga persa si vede. L'inchiostro è ogni
pixel diverso dalla foto che sta sotto: il conto è esatto su una foto a tinta unita di un colore che il testo non usa. `bad=` conta solo i
casi gravi, sotto i 2 px, e da solo non basta: la regola dei 6 px (D252) si controlla su `min=`. Sta in fondo, dove lo cercano gli
strumenti del gate. Mai insieme a `GALLERIA_DEBUG_TIMING`.

Lo stesso C, compilato su PC dal test host con `GALLERIA_DEBUG_GEOM`, scrive le stesse righe `geo:`: il gate le confronta con quelle
dell'emulatore, e così prova anche le larghezze dei testi usate dal test.

## 5. Persist: via la conversione dello schema 1 (D239, D255)

- **Che cosa era**: fino al 04/09/2026 le build di sviluppo scrivevano un manifest da 214 B (schema 1), con le impostazioni nella chiave 10
  e lo shake nella chiave 2. Con lo schema 2, scritto il 04/09/2026 e nei commit dal 05/09, il record è uno solo, da
  234 B, e ogni versione portava il codice che convertiva il file vecchio.
- **Perché si può togliere**: tutte le versioni pubblicate, dalla 0.1.0, scrivono già lo schema 2 [V sui tag git]. Lo schema 1 poteva
  stare solo su un orologio con una build di sviluppo di prima del 05/09/2026: l'unico noto è quello dell'utente, convertito il 04/09 e
  reinstallato da zero il 25/12/2026.
- **Che cosa succede oggi a un file dello schema 1**: vale come un file senza record. Nel log `storage: manifest size 214: ignored`, album
  vuoto, impostazioni di serie, nessuna scrittura all'avvio. Alla prima scrittura la chiave 0 passa a 2 e il record da 234 B prende il posto
  di quello vecchio; il telefono rimanda le sue foto. Le chiavi 2 e 10 non si leggono, non si scrivono e non si cancellano più: restano
  **riservate**, perché le versioni fino alla 1.3.0 le leggono e le cancellano.
- **Tolto dal C**: `prv_read_blob`, `prv_v1_valid`, `prv_migrate_v1`, il ramo «214 B» di `storage_init`, il tipo `GalManifestV1`, le
  costanti `GAL_KEY_ROTSTATE` e `GAL_KEY_SETTINGS`; `prv_reset_meta` cancella solo le chiavi 0 e 1.
- **Effetto**: 632 B di memoria statica in meno su tutte e tre le piattaforme (612 di codice, 20 di dati). Il record da 234 B non cambia.

## 6. Strumenti e test host

Contratti per chi li scrive (tutto Opus, D172); gli esiti sono in §10.

- **Test di contenimento** `test/test_ui_time.c`: compila su PC `ui_time.c`, `ui_time_rnd.h` e `ui_digits.c` **veri**, con uno shim che
  conosce pixel e avanzamenti dei font di sistema e delle strip, per gabbro, emery e flint. Su gabbro pretende: la regola di §3.8 su ogni
  minuto, formato, font, disposizione, Quick View, dimensione del testo, riga info in ogni lingua, batteria, Bluetooth, sync; nessuna riga
  `ERROR` o `WARNING` nel log (una strip rifiutata fa ripiegare in silenzio su un'altra disposizione); nessun testo più largo del suo box;
  ogni ridisegno della sola fascia dentro la fascia; nessuna sovrapposizione fra ora, AM/PM e celle della riga info; con la Quick View
  niente inchiostro sotto la riga 161. Deve diventare rosso sui guasti messi apposta.
- **`test/gen_preview_fixture.py`** legge anche `prv_round_layout` e ne fissa i numeri.
- **`tools/gate/gate_round.sh` e `round_parse.py`**: fasce nuove; passi nuovi per disposizioni × font × stili, 12/24 ore, Quick View,
  testo grande, lingue, batteria, Bluetooth, sync; lettura di `geo:` e `ink:` (`min` ≥ 6, `bad=0`, guasto voluto riconosciuto);
  confronto delle righe `geo:` con quelle del test host. **`tools/photo_prep.py`**: fascia di `--stats` per il rotondo.

## 7. Robustezza (D253)

`GALLERIA_DEFINES="GALLERIA_DEBUG_CHK=1 …"` fa entrare `gal_chk.h` in fondo a `gal_log.h`, che è l'ultimo `#include` in testa a ogni file C
che chiama l'SDK (in `ui_time.c` dopo viene solo `ui_time_rnd.h`, che è un pezzo di quel file). Tre cose:

| Riga nel log | Quando |
|---|---|
| `NULLCHK <funzione> <file>:<riga>` | una funzione dell'SDK riceve NULL dove vuole un puntatore; poi viene chiamata lo stesso. **Atteso: mai** |
| `FAIL n=<N> <funzione> <file>:<riga>` | `GALLERIA_DEBUG_FAIL=N`: la N-esima creazione (finestra, layer, bitmap, strip, path, timer, `malloc`) rende NULL; `GALLERIA_DEBUG_FAIL_TO=M` le nega da N a M |
| `FAIL io=<N> …` | `GALLERIA_DEBUG_FAILIO=N`: fallisce la N-esima fra `app_message_open`, `app_message_outbox_begin`, `persist_read_data`, `persist_write_data`, `persist_write_int`, `resource_get_handle`, `resource_load_byte_range` |

`GALLERIA_DEBUG_CHK=2` scrive anche una riga per ogni creazione e per ogni chiamata di I/O contata (`CHK n=…`, `CHK io=…`). All'avvio le creazioni sono 7 (5 con il font
di sistema); su gabbro: memoria della foto, striscia, finestra, strip, sotto-immagine del glifo, fulmine, layer. La cattura del
framebuffer delle build `GALLERIA_DEBUG_ROUND` e `_INK` è controllata ma non contata né negata (avviene a ogni disegno e sposterebbe N);
`app_message_outbox_send` non si nega (lascerebbe il firmware in scrittura: quel ramo lo prova il test host). `_FAIL`, `_FAIL_TO` e
`_FAILIO` senza `GALLERIA_DEBUG_CHK` fermano la build con un errore; `GALLERIA_DEBUG_CHK=0` vale come assente. Atteso con ogni N:
l'app resta in piedi, nessun `NULLCHK`, nessun «App fault». Con la finestra negata l'app si chiude da sola; con il layer negato non
si disegna nulla. La build pesa circa 5 KB in più: le soglie di memoria non valgono. Non vede i puntatori nulli usati dentro il C di
Galleria: per quelli c'è il banco su PC con AddressSanitizer.

## 8. Gate del blocco

### 8.1 Emery e flint

- `python3 tools/gate/elf_equiv.py confronta ~/galleria-gate/s22-2026-12-26/rif-s22/apps/galleria/build apps/galleria/build`:
  **IDENTICI** (codice e dati uguali alla 1.3.0 meno la conversione).
- Rispetto alla 1.3.0 cambia il solo oggetto `storage` (confronto oggetto per oggetto di codice e dati).
- Regressione in emulatore contro la 1.3.0: scatti identici, memoria libera più alta di circa 632 B in ogni log (contro `s21a`; contro `af2a`
  fanno eccezione `lk_p2_emery` e `lk_p3_flint`: la prima foto dipende dalla mezz'ora del PC), nessun errore nuovo.

### 8.2 Gabbro

`tools/gate/gate_round.sh`, firmware 4.44.3 e 4.48.3: i passi di S21 con le fasce nuove, più i passi nuovi di §6. Ordine di serie:
`R1 RL R2 R3 R4 R5 T0 T1 T2 T3 T4 T5 T6 T8 R6 T7` (`T7`, i fogli di scatti, in fondo per avere anche quelli di `T8` e `R6`); `RB`, la
robustezza, solo se scritto nel comando. Serie di scatti approvata a occhio dall'orchestratore. Esiti in §10.1.

### 8.3 Memoria

Soglie di D235 invariate (D256): statico ≤ 40.000 B; heap ≥ 41.500, 36.500, 34.500 e 27.000 B nei quattro casi. Il codice rotondo
dell'ora pesa 228 B di statico su gabbro; con i 632 B tolti da `storage.c` l'heap libero sale di circa 400 B.

### 8.4 Il resto

`make -C test` verde; robustezza (§7) su tutte e tre le piattaforme senza `NULLCHK` né «App fault»; revisione del C con lenti e scettici.
La CI compila anche tre build di prova (D259).

## 9. Che cosa resta dichiarato

- **Nessun Round 2 vero**: resa dello schermo, leggibilità al bordo, tempi di disegno, consumo. Il margine di 6 px è una scelta prudente,
  non una misura del vetro.
- **La pagina sul telefono non conosce il Round 2** (blocco 4): si apre come per il Time 2, le foto aggiunte da lì non arrivano, e
  l'anteprima non mostra la geometria rotonda. → 27/12/2026 (S23): **chiuso** dal blocco 4 (`galleria-s23-round2-pagina.md`). L'anteprima rotonda è uguale pixel
  per pixel al C compilato su PC in 107.040 disegni (tre piattaforme) e a 140 scatti dell'emulatore di questa sessione. Le altre voci di questo
  elenco valgono come prima.
- **Cambio di fuso** (D240): dopo un salto di ore intere l'ora vecchia resta fino al minuto successivo.
- **File dello schema 1** (D255): chi avesse ancora sull'orologio un file scritto da una build di sviluppo di prima del 05/09/2026 perde
  album e impostazioni sull'orologio. Le foto tornano dal telefono alla prima sync; le impostazioni tornano solo se quel telefono ne ha
  di proprie (un telefono che finora le prendeva dall'orologio prende quelle di serie). Mai provato con un file vero, solo nei test host.
- **Robustezza**: la build di prova non vede un'ora che sparisce senza errori; ogni corsa va guardata. Se è negato il layer della watchface
  lo schermo resta bianco e l'app non scrive nessuna riga d'errore (D257).
- **Mai visti in emulatore** (il primo punto lo copre solo il test su PC, `test_ui_time.c`):
  - testo grande con Bebas e con Staatliches; una sync con la Quick View aperta; il contatore di «Ora grande» con un font diverso da Francois
    One; la Quick View a `4:08`, `4:08 PM` e `00:03` (`GATE_PIENO=1`, mai lanciato);
  - sulla 4.48.3: sync, testo grande, lingue, batteria, riavvio;
  - la batteria al 100 % **in carica**, che nell'emulatore non esiste (il firmware dice `100% chg=0 plug=1`);
  - i log del primo avvio a freddo di `T8` e `R6`, non giudicati perché l'app viene reinstallata dopo il riscaldamento (lo stesso avvio è
    giudicato negli altri passi);
  - chiamate di I/O negate oltre la quarta, e creazioni negate con l'album pieno o con aspetti per foto: solo su PC.
- **Riscrittura del file delle foto**: con l'album pieno su gabbro il file persist viene riscritto per intero ogni tre foto sostituite circa
  (su emery ogni cinque circa). In emulatore costa 0,75 s su quel messaggio; sull'orologio vero non è misurato.
- **Limite dell'emulatore: lo spazio dei file finisce.** Dopo molte installazioni e molte sync senza un `pebble wipe` l'orologio dell'emulatore
  risponde `NO_SPACE` a ogni foto (`storage: write key … -> -6`) e poi un'installazione dà «App install failed.». Visto la prima volta in
  `s22p4`, alla settima sync di 12 foto. Il firmware segna le pagine dei file cancellati azzerando un bit; la flash dell'emulatore copia il byte
  intero, e quelle pagine restano «in uso» anche dopo `pebble kill`. **È dell'emulatore, non dell'app né dell'orologio vero** (letto nel sorgente
  del firmware, non misurato su un orologio). Visto con l'SDK 4.44 su gabbro e, per la sola crescita, su emery; non provati flint e la 4.48.3.
  **Rimedio: `pebble wipe`**; su gabbro ne servirebbe uno ogni sette sync complete di 12 foto circa. Ora `T5` riparte sempre da un emulatore
  azzerato (151 s invece di 104) e, dopo ogni passo `T0`–`T6` e quando una sync non finisce, `gate_round.sh` conta le pagine libere: sotto 850 su
  5.264 è un `PROBLEMA` con il rimedio nel testo. Provati con `s22g` (`T5 T6`, 299 s) e `s22g2` (`T3 T5 T6 T5`, la sequenza che si era rotta, 605
  s): `ESITO: 0 problemi`. `gate_core.sh` e `gate_flows.sh` non hanno questo controllo.

## 10. Risultati (26/12/2026)

**Vale solo per l'emulatore e per il PC: nessun Round 2 vero è mai stato provato (D184, D242). Niente è pubblicato e niente è
committato (D241): il lavoro è nell'albero di lavoro del ramo `round2`, sopra il commit `453e160`.**

| Che cosa | Esito |
|---|---|
| Statico (build pulita, senza define, SDK 4.44) | emery **30.880 B**, flint **30.768 B** (−632 sulla 1.3.0), gabbro **30.688 B** (−404 su S21: −632 della conversione, +228 dell'ora rotonda) |
| Risorse | emery 176.668 B, flint 50.596 B, gabbro 189.628 B: invariate |
| Emery e flint, codice macchina | `elf_equiv.py confronta` contro `rif-s22`: `ESITO: IDENTICI su emery, flint`. Contro la 1.3.0, oggetto per oggetto (`elf_equiv.py oggetti`): cambia **solo `storage`**; in più ci sono `gal_chk`, `round_geom` e `ui_photo_rnd`, tutti gli altri sono uguali |
| `storage.c` (D239) | `storage_init` da 1.128 a 836 B; via `prv_read_blob` (88 B), `prv_manifest_defaults` (76 B, ora inlinata) e 20 B di `.bss` |
| Suite host (`make -C test`) | uscita 0, 0 falliti, **159 s** (26/12/2026 sera, dopo l'ultima modifica agli strumenti, con il collaudo di gabbro in corsa sulla stessa macchina; a macchina più libera 2 min 36–41 s; i soli test C 48 s, 12 s con `-j8`). **29 bersagli C** più il programma `geo-round`. `test_ui_time`: 474.939 disegni su emery, 474.905 su flint, 474.939 su gabbro, 0 problemi; guasto voluto visto in 18 casi su 18. `test_storage` 6.932 controlli, `test_storage_adv` 820, `test_round_geom` 101, `test_model` 625, `test_datefmt` 3.734. Autotest Python: `round_parse.py` 312, `photo_prep.py` 117, `elf_equiv.py` 82, `looks_parse.py` 60, `gen_preview_fixture.py` 55, `gen_round_table.py` 15, `gen_sysfont_metrics.py` 13, `foglio.py` 6, `gen_tinte.py` 5; `galleria_logstats` 143, `test_logstats` 386, `test_cards` 128. JavaScript: `test_formats` 2.150, `test_sync_engine` 1.017, `test_index_retry` 657, `test_devpage` 340, `test_pipeline` 440, `test_preview` 2.511, `test_page` 3.288 (sorgenti) e 3.313 (inlinato) |
| Contenimento dell'ora (§6) | 474.939 disegni su gabbro ed emery, 474.905 su flint: nessun difetto nel C di oggi; margini nella tabella più sotto |
| Righe `geo:`, PC contro emulatore | 19 blocchi su 19 identici, 5 su 5 con il guasto voluto |
| Font di sistema del test | solo misure, nessun pixel nel repo: 524 su 524 uguali a quelle lette con la sonda in emulatore |
| Dati dello schema 1 | caso nuovo `test_schema1_ignored`, 24 combinazioni; 68 mutanti di `storage.c`: 66 presi, 2 non distinguibili |
| `round_rows_inset` | provata su tutti i 34.191 intervalli di righe; 10 mutanti su 10 presi |
| Fixture dell'anteprima | `gen_preview_fixture.py` confronta 419 valori (prima 407); 12 numeri cambiati uno per volta: 12 rossi. `fixture_preview.js` non cambia |
| Robustezza su PC | app intera con SDK finto, AddressSanitizer e UBSan, tre piattaforme, 53 configurazioni: 26.454 corse con creazioni o chiamate di I/O negate, 0 guasti, 0 `NULLCHK`. 31 guardie tolte apposta: 27 prese, 4 spiegate |
| Revisione del C | sei lenti e due scettici: 20 rilievi, nessuno alto; un solo difetto vero nel C di produzione, corretto (qui sotto) |
| Heap libero al primo disegno su gabbro, prova a mano (fw 4.44.3) | «Ora in alto» **43.404 B** con la build senza define (S21: 42.996); con la sola define che sceglie la disposizione (statico 30.692 B) «Ora in basso» 43.396, «Ora grande» con Anton 39.420 |

**Margine dal bordo misurato dal test host** (§3.8), in pixel: prima con il quadrato, poi con il cerchio ideale. Il test pretende 6 da
tutto l'inchiostro e, con la seconda misura, 7 dalle cifre.

| Disposizione | Anton | Bebas | Barlow | Font di sistema | Francois One | Staatliches |
|---|---|---|---|---|---|---|
| «Ora in alto» | 9 / 12 | 10 / 13 | 6 / 8 | 16 / 18 | 7 / 9 | 6 / 8 |
| «Ora in basso» | 8 / 11 | 10 / 13 | 6 / 7 | 12 / 15 | 6 / 8 | 6 / 8 |
| «Ora grande» | 6 / 6 con ogni font: il minimo è il contatore di sync con l'alone | | | | | |

Margini letti in emulatore: **1.018 disegni giudicati** dall'orologio (riga `ink:`, corsa `s22r2`), tutti con `bad=0`. Margine minimo **6 px**, e
lo tocca solo il contatore di sync di «Ora grande» (`at=110,251`); per cifre e riga info il minimo è **8 px** (Barlow e Staatliches), 9 con
Francois One, 12 con Anton, 13 con Bebas, 12–19 con il font di sistema. Guasto voluto (`T0`): ha suonato in 31 disegni su 31.

**Un difetto trovato e corretto.** In «Ora grande», con il bordo di contrasto acceso, il contatore di sync arrivava a 5 px dal bordo.
L'hanno visto il test, l'orchestratore in emulatore e due lenti; la sua riga è passata da 237 a **236** (§3.5).

**Un difetto vecchio, non corretto.** Su emery e flint, in «Ora grande», durante una sync la barra di «k/n» perde l'ultima riga in
fondo allo schermo (su emery arriva alla riga 228 e lo schermo finisce alla 227). Correggerlo cambierebbe i binari dei due orologi: si
fa quando il loro C cambierà di proposito. Il test lo ammette come noto.

**Costo per minuto sul rotondo** rispetto al blocco 2, in pixel ridisegnati: +22 % in «Ora in alto», +23 % in «Ora in basso», −13 % in
«Ora grande».

### 10.1 Collaudo di gabbro in emulatore

**Verde, solo in emulatore.** Uscite in `~/galleria-gate/gate/`, fuori dal repo.

- **Corsa completa**: `tools/gate/gate_round.sh s22r2`, **`ESITO: 0 problemi (passi: R1 RL R2 R3 R4 R5 T0 T1 T2 T3 T4 T5 T6 T8 R6 T7)`** in
  **2.593 s** (43 min 13 s), 26/12/2026 dalle 20:14 alle 20:57. Firmware 4.44.3 e, per `R6`, PebbleOS 4.48.3. Tempi in secondi: R1 509, RL 289,
  R2 101, R3 57, R4 32, R5 72, T0 90, T1 474, T2 54, T3 106, T4 64, T5 104, T6 135, T8 134, R6 365 (con la parte dell'ora, `R6_ora`), T7 1.
- **Corsa completa rifatta con lo script definitivo**, dopo il riparo contro il limite dell'emulatore: `tools/gate/gate_round.sh s22r3`,
  **`ESITO: 0 problemi (passi: R1 RL R2 R3 R4 R5 T0 T1 T2 T3 T4 T5 T6 T8 R6 T7)`** in **2.634 s** (26/12/2026, dalle 22:15 alle 22:59;
  `~/galleria-gate/gate/s22r3/`). Scatti uguali al pixel a quelli di `s22r2`: 29 su 29 e 158 su 160; i due diversi sono `r2_2` (preso a un minuto
  non fissato) e `t5_sync_l0` (ora `T5` parte da un emulatore azzerato, e durante la prima sync la foto a video ha il font di serie invece di
  quello lasciato da `T4`). La spia del filesystem ha contato 4.549, 4.181, 4.117, 3.748 e 3.623 pagine libere dopo `T0`…`T4`, 2.485 dopo `T5` e
  1.792 dopo `T6`: sempre sopra la soglia di 850. Le misure citate qui restano quelle di `s22r2`.
- **Non è stata la prima corsa**: i passi `T0`–`T8` non erano mai girati in emulatore. Prima le prove a pezzi `s22p1`–`s22p6` e la corsa `s22r`
  (2.558 s, 1 problema in `R6`, dello script). Trovati e corretti **cinque difetti degli script, nessuno del C**, senza allentare nessun
  criterio: `T7`, i fogli di scatti, spostato in fondo; `T5` non eredita più la lingua del passo prima; passi dati dopo un minuto vero sulla data
  nuova (qui sotto); `T8` e `R6` giudicano il log dell'installazione fatta dopo il riscaldamento; `NULLCHK` cercato in tutto il testo del log.
- **L'ora dentro il cerchio** (`T0`–`T6`, `T8`, `R6`): nessun disegno fuori margine (numeri in testa al §10); righe `geo:` dell'orologio uguali a
  quelle del programma host in **385 blocchi su 385**; 395 stati chiesti, 395 visti. Nei 140 scatti a tinta unita i pixel d'inchiostro sono
  quanti ne ha contati l'orologio.
- **Che cosa coprono**: tre disposizioni × sei font, 24 e 12 ore, Quick View aperta e chiusa (`T1`); stili pieno e trasparente (`T2`); sei lingue
  con 99.999 passi, la data più lunga è «Qua 30 de Set» (`T3`); batteria al 10 %, al 50 % in carica e al 100 %, Bluetooth scollegato (`T4`);
  contatore di sync nelle tre disposizioni, 36 foto arrivate su 36 (`T5`); testo grande finto con `GALLERIA_DEBUG_CS=3` (`T6`); foto demo (`T8`).
- **Sync e riavvio** (passi di S21 con i sorgenti di oggi): 12 foto su 12, 40.680 B in 10 messaggi, 0,8–2,2 s a foto (`R3`); ripartono solo gli
  slot cambiati, con la pausa di compattazione alla terza foto, 877 ms contro 128 di mediana (`R4`; S21: 917 contro 131); dopo `pebble kill` 12
  foto dal file, niente ritrasmesso, 12 scosse con 12 foto giuste (`R5`).
- **PebbleOS 4.48.3** (`R6`): foto nelle tre disposizioni, due demo, Quick View, guasto voluto; ora con Barlow in alto, Francois One grande e
  Staatliches in basso, 24 e 12 ore, Quick View: 189 disegni, 0 fuori margine, blocchi `geo:` 15 su 15 uguali al programma host, stati uguali a
  quelli della 4.44.3 e i tre scatti `r6_ora_*` uguali al pixel a `t8_*`.
- **Robustezza**: `gate_round.sh s22b RB`, **60 corse** (20 per piattaforma: gabbro, emery, flint) in 853 s; `s22b2`, con anche le chiamate di
  I/O negate (`GATE_ROBUST_IO="1 2 3 4"`), **72 corse** in 975 s. **`ESITO: 0 problemi`** in tutte e due, nessun `NULLCHK`, nessun `App fault`;
  che cosa si vede in ogni caso è nella tabella qui sotto.
- **Scatti guardati dall'orchestratore** a grandezza naturale: 12 ore con «PM», font larghi, Quick View, testo grande, sei lingue, foto demo,
  contatore di sync, 4.48.3 e i tre fogli della robustezza. Ora tutta dentro il cerchio, niente tagliato, niente sovrapposto. Una verifica
  indipendente ha rifatto i conti dai log senza gli strumenti del gate, e tornano.
- **Osservazioni che non sono del blocco 3**: l'icona «Bluetooth scollegato» è una macchia piena e il simbolo non si riconosce, uguale su emery
  (così dal S7); senza bordo di contrasto il «PM» nero sulla foto demo 2 si legge meno del resto (è la regola automatica del bordo).

**Che cosa si vede nella robustezza** (numero della creazione negata su gabbro / su emery e flint). In ogni caso con un disegno l'ora si vede.

| Negata | A video |
|---|---|
| foto (1 e 2 / 1) | sfondo nero, ora bianca |
| finestra (3 / 2) | l'app si chiude, compare il menu dell'orologio |
| strip delle cifre o glifo (4, 5 / 3, 4) | cifre del font di sistema |
| fulmine (6 / 5) | percentuale senza fulmine |
| layer (7 / 6) | **schermo bianco, nessun disegno e nessuna riga d'errore** (D257) |
| strip B in «Ora grande» | ripiego su «Ora in alto»; dopo la Quick View torna «Ora grande» |
| risorse, `FAILIO` 1 e 2 | nero solo al primo disegno; poi `model.c` riprova e la foto arriva |
| AppMessage, `FAILIO` 3 e 4 | tutto normale |

Heap nelle quattro situazioni di D235: corsa `s22r2`, fw 4.44.3, soglia D235 fra parentesi. Primo disegno con la build di serie **43.404 B** in
«Ora in alto», la più bassa di sei misure fra «Ora in alto» e «Ora in basso» (41.500); «Ora grande» **39.468 B** con Anton e **37.860 B** con
Francois One, il font peggiore (36.500); «Ora grande» raggiunta da una foto con un'altra disposizione **35.856 B** (34.500), lo stesso con la
Quick View aperta **28.276 B** (27.000). Soglie tutte rispettate; heap costante su 12 scosse.

**Scatti** in `docs/design/galleria/` (14, tutti da `s22r2`):
- le tre disposizioni: `s22_gabbro_alto_demo1.png`, `s22_gabbro_grande_demo2.png`, `s22_gabbro_basso_demo2.png`;
- a 12 ore: `s22_gabbro_alto_12h.png`, `s22_gabbro_grande_12h.png`, `s22_gabbro_basso_12h.png`;
- con la Quick View: `s22_gabbro_alto_qv.png`, `s22_gabbro_grande_qv.png`; stile trasparente 3D: `s22_gabbro_grande_francois_3d.png`; PebbleOS
  4.48.3: `s22_gabbro_basso_fw4483.png`;
- contatore di sync: `s22_gabbro_grande_sync.png`, `s22_gabbro_alto_sync.png`; testo grande: `s22_gabbro_alto_testo_grande.png`; la data più
  lunga: `s22_gabbro_alto_pt.png`.

**Due insidie dell'emulatore** trovate qui: lo spazio dei file che finisce (§9) e i passi. **Passi azzerati al cambio di data in emulatore**:
dopo un `emu-set-time` che cambia giorno il firmware azzera i passi al primo minuto che scocca davvero, non all'arrivo del comando: un
`emu-steps` dato prima va perso e la riga info mostra «0». Prima la data, poi si aspetta un minuto che scocca, poi i passi. L'azzeramento a
mezzanotte è giusto: l'insidia è solo l'ordine dei comandi.

### 10.2 Regressione di emery e flint in emulatore (fw 4.44.3)

`gate_core.sh s22a`, tutti i passi di `all` tranne `tests` (che è `make -C test`, a parte): **`ESITO: 0 problemi`** in 3.612 s
(60 min 12 s), corsa unica.

| Confronto con S21 (`s21a`), cioè con il C della 1.3.0 | Esito |
|---|---|
| Scatti | **119 su 119 identici al pixel**, 72 su 72 del gate; foto lette dall'album 2 su 2 |
| Heap | 45 log confrontati, tutti e 45 **più alti di 632 B** (tre di 640): è la memoria statica tolta con la conversione |
| Avvisi di build, errori, righe `look:` | 0 nuovi |
| Heap libero al primo disegno, build pulita | **40.340 B** emery, **23.060 B** flint (1.3.0: 39.708 / 22.428) |
| Flussi del telefono finto | `gate_flows.sh s22f`: **`ESITO: 0 passi falliti`** in **874 s** (14 min 34 s), 32 righe tutte OK (F0–F11 e `AF0`). Contro S21 (`s21f`) cambia solo la riga F0, e solo nelle misure del binario: `bin_emery` da 29.988 a 29.376 B e `bin_flint` da 29.876 a 29.264 (−612), `ram_emery` da 31.512 a 30.880 e `ram_flint` da 31.400 a 30.768 (−632); il JavaScript è lo stesso (412.646 B) |

Le soglie D220 sono tutte rispettate. Valore peggiore misurato, con la soglia fra parentesi:

| Heap libero | emery | flint |
|---|---:|---:|
| primo disegno, «Ora in alto» e «Ora in basso» | 40.316 B (38.500) | 23.060 B (22.000) |
| primo disegno, «Ora grande» con Francois One | 34.796 B (33.500) | 22.112 B (21.000) |
| «Ora grande» dopo una foto con un'altra disposizione | 32.792 B (31.500) | 20.108 B (19.000) |
| lo stesso con la Quick View aperta | 25.212 B (24.000) | 17.156 B (16.000) |

## 11. Come è stato fatto

Modelli secondo D172: **Fable** ha orchestrato e scritto tutto il C dell'orologio; **Opus** ha fatto tutto il resto.

- **Fable**: questa specifica, il C (§4.1) e le sue due revisioni, la sonda delle misure dei font, le prove a mano in emulatore, il
  triage dei rilievi, la regressione di emery e flint lanciata in background, l'analisi del `NO_SPACE`, il controllo degli scatti, la scheda
  dei fatti per i documenti.
- **Opus**: ricognizione, test host e strumenti del gate, con scettici e correttori; banco di robustezza su PC; sei lenti e due
  scettici sul C; collaudo di gabbro in emulatore con una verifica indipendente; CI rifatta in locale; riparo e spia per il `NO_SPACE`;
  documenti.
- **Proposta delle lenti non accolta**: una riga `ERROR` se falliscono `window_create` o `layer_create` (D257).

Tutti gli agenti sono stati lanciati con il modello Opus. Tabella con numeri e tempi: `apps/galleria/PIANO.md` §4 «S22».

**CI**: niente push (D241), quindi su GitHub non ha girato. I suoi passi, rifatti in locale su una copia dei 530 file che sarebbero entrati nel
commit in quel momento (oggi, con i 14 scatti, sono 544), sono verdi: test in 151 s con Python 3.13, build e controlli del pacchetto per le tre app con tool e SDK installati da zero. Saltati i due
scatti in emulatore, che in CI non fanno fallire. Il passo di D259, provato in una copia, esce con 0 in 17 s, e con 1 se mancano i due `gal_chk.*`. Un commit deve contenere i **14 file nuovi** (`git status`, voci `??`): in
`apps/galleria/` `src/c/ui_time_rnd.h`, `src/c/gal_chk.c`, `src/c/gal_chk.h`, `test/test_ui_time.c` e, in `test/shim/`, `gen_strip_ink.py`,
`sysfont_metrics.h`, `sysfont_probe.txt`, `ui/pebble.h`, `ui_gfx_fake.c`, `ui_gfx_fake.h`; in `tools/` `gen_sysfont_metrics.py`,
`gate/foglio.py`, `gate/gen_tinte.py`; `docs/design/galleria-s22-round2-ora.md`.

Materiale fuori dal repo: `~/galleria-gate/s22-2026-12-26/` (rapporti in `wf/`, scheda dei fatti, riferimento `rif-s22`); corse del gate
in `~/galleria-gate/gate/` (`s22a`, `s22f`, `s22r2`, `s22b`, `s22b2`, `s22g`, `s22g2`, `s22r3`). Copia di sicurezza dell'albero di lavoro (D258), fuori dal
repo: `~/galleria-gate/s22-2026-12-26/copia-albero-round2/` (i file dell'albero di lavoro senza `.git`, `build` e `node_modules`, più
`LEGGIMI.txt` con il commit di partenza `453e160`), fatta dall'orchestratore a fine sessione, dopo l'ultima modifica ai documenti.
