# Galleria sul Pebble Round 2 — blocco 2 (S21): la foto rotonda dal telefono all'orologio

> **S21, 26/12/2026. Specifica del blocco 2** del piano `galleria-s19-piano-blocchi.md` (§4), scritta dall'orchestratore.
> È il contratto fra i pezzi: C dell'orologio, telefono, strumenti, test, gate. Sostituisce la bozza fuori dal repo
> (`~/galleria-gate/s20-2026-12-24/round2/BOZZA-SPECIFICA-S21.md`).
>
> **Che cosa porta il blocco.** Nell'emulatore del Pebble Round 2 (`gabbro`, 260×260 rotondo, 64 colori) la foto riempie il
> cerchio, arriva dal telefono finto e sopravvive al riavvio. **L'ora è ancora dove sta sul Time 2**, quindi fuori posto:
> metterla dentro il cerchio è il blocco 3. **La pagina sul telefono non cambia**: è il blocco 4. Pebble Time 2 e Pebble 2 Duo
> non cambiano di un byte.
>
> **Segni**: [V] visto nel sorgente o provato in emulatore, [P] dedotto o stimato, [N] non verificato. **Nessun numero di questo
> documento viene da un Round 2 vero**: l'utente non lo ha (D184).
>
> **Parole**: `emery` = Pebble Time 2, `flint` = Pebble 2 Duo, `gabbro` = Pebble Round 2; *raw6r* = il formato foto 3, quello
> rotondo; *maschera* = per ogni riga dello schermo, la prima e l'ultima colonna che si vedono; *striscia* = una bitmap di
> 260×8 pixel in cui la foto viene espansa mentre la si disegna; *PKJS* = la parte di Galleria che gira sul telefono;
> *heap* = memoria libera sull'orologio.
>
> → **26/12/2026 (S22)**: il **blocco 3 è fatto**, solo in emulatore, non committato: specifica `galleria-s22-round2-ora.md`, collaudo in §10.1.
> Questo documento resta com'era a fine blocco 2. Che cosa ne è superato: l'ora ha ora le sue posizioni dentro il cerchio (D236 è
> **chiusa** da **D248**); emery e flint **non sono più identici alla 1.3.0**, perché per scelta dell'utente è sparita la conversione dei
> dati di settembre (**D239**): il riferimento per l'identità è la build `rif-s22` (**D250**); la 1.3.0 non esce da sola, esce tutto con la
> **1.4.0** (**D247**).
>
> → **27/12/2026 (S23)**: anche il **blocco 4 è fatto**, solo su PC e in emulatore, non committato: specifica `galleria-s23-round2-pagina.md`.
> La pagina sul telefono ora conosce il Round 2, manda il formato 3 e lo fa uguale al byte a `photo_prep.py`: dove qui sotto si legge che
> riceve ancora il formato 1, o che le foto aggiunte da lì non arrivano, è storia. Che cosa ne è dei residui: in fondo a §9.

## 0. In breve

- **Formato 3, «raw6r»**: di ogni riga dello schermo solo le colonne dentro il cerchio, 6 bit per pixel, **40.680 B** a foto
  (il Time 2 ne usa 34.200). Definizione esatta in §3: dalla release non può più cambiare.
- **Sull'orologio la foto resta a 6 bit anche in RAM** e diventa a 8 bit solo mentre viene disegnata, 8 righe per volta. Con
  una bitmap a 8 bit a tutto schermo (67.640 B) non resterebbe heap.
- **Il codice nuovo dell'orologio entra solo nel binario del Round 2** (`PBL_ROUND`). Il codice macchina di emery e flint è **identico al byte**
  a quello della 1.3.0: lo dice uno strumento nuovo, `tools/gate/elf_equiv.py`, in pochi secondi e senza emulatore.
- **Telefono**: un elenco unico dei formati al posto della logica «l'altro formato»; l'album salvato resta alla versione 1.
- **Strumenti**: `photo_prep.py` sa fare il raw6r ed è il riferimento byte per byte; il dev server lo serve su richiesta; un
  gate nuovo per il rotondo, `tools/gate/gate_round.sh`, legge i pixel dal framebuffer e li confronta con un conto fatto in
  Python.
- **Versione in lavorazione 1.4.0**, sul ramo `round2`. `main` resta la 1.3.0, pubblicabile.

## 1. Decisioni

| N. | Di chi | Decisione |
|---|---|---|
| **D223** | **utente**, 26/12/2026 | «Procediamo con blocco 2 […] questa sarà versione 1.4.0 […] Una volta finito carichiamo su github»: parte il blocco 2; la versione in lavorazione è la **1.4.0**; a blocco finito commit e push |
| **D224** | orchestratore (domanda 8 del piano) | Il lavoro sta sul ramo **`round2`**, nato da `0ec5ac3` (1.3.0). `main` resta la 1.3.0, che non è ancora nello store e deve restare pubblicabile. Il push di fine blocco è quello del ramo; l'unione in `main` si fa quando l'utente lo chiede, al più tardi con la release Round 2 |
| **D225** | orchestratore (domanda 10) | **12 foto** anche sul Round 2: schema dei dati, protocollo, inbox e outbox non cambiano |
| **D226** | orchestratore | **Formato 3 = raw6r**, definizione di §3. I 680 pixel memorizzati ma fuori dal cerchio portano il valore vero del dithering, fatto sull'intero quadrato 260×260: una regola sola per chi codifica, perché quei byte entrano nel CRC |
| **D227** | orchestratore | **La tabella delle righe è nostra**: 130 valori, fonte unica `tools/round_geom.py`, da cui `tools/gen_round_table.py` genera `src/c/round_table.h`. È la maschera del firmware, uguale su 260 righe su 260; dalla release è permanente |
| **D228** | orchestratore | **Foto residente a 6 bit + striscia 260×8** disegnata con `graphics_draw_bitmap_in_rect`. La scrittura diretta nel framebuffer resta la riserva. I tempi veri si misurano su un orologio prima della release Round 2 (§9) |
| **D229** | orchestratore | **Il codice rotondo non entra nei binari di emery e flint**: sta sotto `#if defined(PBL_ROUND)`, in file nuovi dove c'è un `APP_LOG`, oppure in `round_geom.c`, che gli schermi rettangolari non usano e il linker scarta. Criterio di gate: `.text`, `.data` e `.got` di emery e flint identici alla 1.3.0 |
| **D230** | orchestratore | **Colore del testo sul rotondo**: la stessa regola del Time 2 (soglie, isteresi, alone a ≥ 15 %), contando solo i pixel visibili, una riga su due e le colonne pari |
| **D231** | orchestratore | **Telefono**: elenco unico in `src/pkjs/formats.js`; album alla versione 1; per i formati 1 e 2 la sequenza delle chiamate allo storage non cambia; il payload del formato 3 si toglie solo se i metadati della foto lo elencano; al più 36 voci per Salva |
| **D232** | orchestratore | **Dev server**: opzione `--formats`, di serie `raw6,raw1` come oggi; il raw6r solo se chiesto. Così i flussi di emery e flint e il PKJS della 1.2.0 non vedono differenze |
| **D233** | orchestratore | **Demo rotonde**: le stesse due foto CC0, ritaglio quadrato scelto sulle anteprime: `demo_1` `1750,0,4000,4000`, `demo_2` `480,0,1120,1120` |
| **D234** | orchestratore | **Build di prova `GALLERIA_DEBUG_ROUND`** e gate `gate_round.sh`: l'oracolo dei pixel sta fuori dal C (`round_parse.py`) |
| **D235** | orchestratore | **Soglie di heap per gabbro**: spie di regressione, fissate sulla prima misura (§8.3) |
| **D236** | orchestratore | In `ui_time.c` il blocco 2 tocca **solo** il ramo della luma. La geometria dell'ora su gabbro resta quella del Time 2 fino al blocco 3 |
| **D237** | orchestratore | **Residui accettati** del blocco 2: l'elenco di §9 |

Le domande 9 (quante disposizioni sul Round 2) e 11 (`MINUTE_UNIT | HOUR_UNIT`, conversione dei dati di settembre) del piano
riguardano il blocco 3 e restano aperte. Le decisioni dell'orchestratore l'utente le può rovesciare.

→ **26/12/2026 (S22)**: che cosa ne è (testo intero in `galleria-s22-round2-ora.md` §1).
- **Domande 9 e 11**: l'utente ha risposto. Tutte e tre le disposizioni (**D238**); niente `HOUR_UNIT` (**D240**); via la conversione dei
  dati di settembre (**D239**).
- **D223, D224**: commit e push a fine blocco valevano per il blocco 2. Dal blocco 3 si fanno più avanti, quando li chiede l'utente
  (**D241**). `main` resta la 1.3.0, che però non esce da sola (**D247**); l'unione di `round2` in `main` è rinviata (lettura
  dell'orchestratore, da confermare con l'utente).
- **D229**: la regola resta, il riferimento cambia. Emery e flint devono essere identici alla build «1.3.0 meno la conversione»,
  `~/galleria-gate/s22-2026-12-26/rif-s22/` (fuori dal repo); rispetto alla 1.3.0 cambia il solo oggetto `storage`.
- **D235**: soglie confermate (**D256**). **D236**: chiusa da **D248**.

→ **27/12/2026 (S23)** (testo intero in `galleria-s23-round2-pagina.md` §1.3; scelte dell'orchestratore, tranne D243 e D261 che sono dell'utente):
- **D231**: «per i formati 1 e 2 la sequenza delle chiamate allo storage non cambia» resta vera per chi ha **un orologio solo**, a meno del campo
  `due` dentro il JSON dell'album. Con due orologi di formato diverso il comportamento cambia di proposito (**D243**, **D267**).
- **D232**: il dev server accetta **sempre** una foto di formato 3 mandata dalla pagina; `/state.json` e `/photo/` restano dietro `--formats`
  (**D270**).
- **D224**: l'unione di `round2` in `main` si fa a blocchi finiti, quando lo chiede l'utente (**D261**).

## 2. Fatti accertati il 26/12/2026

| Fatto | Valore | Come |
|---|---|---|
| Maschera del cerchio, 260 righe | simmetrica in orizzontale (`max_x = 259 − min_x`) e in verticale (riga `y` = riga `259 − y`); 53.560 pixel visibili; riga 0 = colonne 113..146; righe 113..146 intere | [V] sonda `tabprobe` in emulatore, PebbleOS 4.44.3 |
| La stessa tabella nel sorgente | 130 byte scritti a mano dal datasheet del pannello (Sharp LS013B7DD02); uguali in v4.44.3, v4.48.3 (orologio ed emulatore) e `main` | [V] sorgente di PebbleOS |
| Formula che la riproduce | `min_x = 130 − ceil(sqrt(16900 − (129 − q)²))`, `q = min(y, 259 − y)`: esatta su 260 righe. Serve da controprova, la fonte resta la tabella | [V] |
| Foto raw6r | **40.680 B**, 54.240 pixel memorizzati, 680 invisibili; somma di controllo della maschera `e9bcc000` | [V] |
| Come ritaglia il firmware | `graphics_draw_bitmap_in_rect` verso il framebuffer circolare scrive, riga per riga, solo `min_x..max_x`; oltre l'altezza della sorgente la ripete da capo | [V] sorgente, `bitblt_private.c` |
| Framebuffer | formato 5 (`GBitmapFormat8BitCircular`), fuori dall'heap dell'app; `gbitmap_get_data_row_info` non controlla `y` | [V] |
| Quick View | riquadro sulle righe 161–219, alto 59, non dipende dalla dimensione del testo; da 220 in giù la watchface si vede ancora | [V] sorgente e sonda S19 |
| Memoria dell'app | 128 KiB come il Time 2 | [V] |
| Build di gabbro, C di questo blocco | statico **31.092 B**, risorse **189.628 B** su 256 KB, heap all'ingresso 99.980 B | [V] `pebble build` |
| emery e flint | `.text`, `.data`, `.got` identiche alla 1.3.0; statico 31.512 / 31.400 B | [V] `elf_equiv.py confronta` |
| Screenshot dell'emulatore | il tool li ritaglia con una maschera sua, più stretta (53.096 pixel): uno scatto non dice nulla sui pixel di bordo | [V] |
| Id delle risorse | numerati per piattaforma: due risorse solo-`gabbro` non spostano quelli di emery e flint | [V] |

## 3. Il formato 3, «raw6r»

**Definizione** (D226). Schermo 260×260. Per la riga `y` (0..259):

- `min_x(y)` = prima colonna visibile, dalla tabella (righe 0..129; per `y ≥ 130` vale la riga `259 − y`);
- `x0(y) = min_x(y)` arrotondato in giù a un multiplo di 4; si memorizzano le colonne da `x0` a `259 − x0`, cioè
  `(260 − 2·x0) / 4` gruppi da 4 pixel;
- ogni gruppo sono 3 byte come nel raw6: `b0 = p0<<2 | p1>>4`, `b1 = (p1&15)<<4 | p2>>2`, `b2 = (p2&3)<<6 | p3`, dove ogni `p`
  è l'indice a 6 bit `rr gg bb`;
- le righe stanno una dopo l'altra, dalla 0 alla 259, senza intestazioni: **40.680 B**.

I pixel memorizzati ma invisibili (al più 3 per lato) non vengono mai mostrati. **Chi codifica** (`photo_prep.py` oggi, la
pagina nel blocco 4) fa ritaglio, tono e dithering sull'**intero quadrato 260×260**, con la stessa catena del raw6, e poi
impacchetta le sole colonne memorizzate: quei pixel portano quindi il valore vero del dithering. Non si maschera nulla prima
del dithering: cambierebbero 30–39 mila pixel visibili e il CRC.

**Tabella** (D227): `min_x` delle righe 0..129.

```
113 107 102  98  94  90  87  85  82  80   77  75  73  71  69  67  65  64  62  60
 59  57  56  54  53  52  50  49  48  46   45  44  43  42  41  40  39  38  37  36
 35  34  33  32  31  30  29  29  28  27   26  26  25  24  23  23  22  21  21  20
 19  19  18  18  17  16  16  15  15  14   14  13  13  12  12  11  11  10  10  10
  9   9   8   8   8   7   7   6   6   6    5   5   5   5   4   4   4   4   3   3
  3   3   2   2   2   2   2   1   1   1    1   1   1   0   0   0   0   0   0   0
  0   0   0   0   0   0   0   0   0   0
```

Controlli che ogni copia deve superare: 130 valori non crescenti fra 113 e 0; pixel visibili 53.560; byte 40.680; somma dei
`min_x // 4` sulle 260 righe 1.670; somma di controllo `e9bcc000` (`somma = somma × 31 + min_x × 1000 + max_x`, riga per
riga, modulo 2³²); uguale alla formula di §2.

**Numeri che ne discendono**: 159 chunk persist da 256 B (l'ultimo di 232 B) contro i 134 del Time 2; 10 messaggi da 4.096 B
per foto (l'ultimo di 3.816 B); con 12 foto il file persist è di circa 511 KB.

## 4. Orologio (C, scritto da Fable)

| File | Che cosa |
|---|---|
| `round_geom.c/.h` (nuovo, puro) | tabella, `round_row_min_x/x0/groups/bytes/offset`, `round_expand_row` (3 byte → 4 pixel a 8 bit opachi), `round_stored_px` |
| `round_table.h` (nuovo, **generato**) | la tabella; lo include solo `round_geom.c` |
| `ui_photo_rnd.c` (nuovo, solo `PBL_ROUND`) | la stessa API di `ui_photo.h`: blocco residente, caricamento, disegno, build di prova |
| `ui_photo.c` | avvolto in `#if !defined(PBL_ROUND)`: vale per gli schermi rettangolari, senza altre modifiche |
| `photo_codec.c/.h` | il valore `PHOTO_FMT_RAW6_ROUND_260 = 3`; `photo_format_length(3)` = 40.680 **solo con `PBL_ROUND`**; il decoder a streaming rifiuta il formato 3 |
| `luma.c/.h` | `luma_compute_raw6r`, solo con `PBL_ROUND` |
| `model.c` | le due righe delle risorse demo: `DEMO_n_RAW6R` sul rotondo |
| `ui_time.c` | il ramo `PBL_ROUND` in `prv_compute_luma`, e nient'altro (D236) |

**Foto residente** (D228). Un solo blocco di 40.680 B, `malloc` in `init()` prima di ogni altra cosa, più la striscia
`GBitmap` 8 bit 260×8 (2.080 B). Risorsa demo: una sola `resource_load_byte_range` dall'offset 0, dritta nel blocco. Persist:
i chunk letti dritti nel blocco (`cap` = byte attesi: l'ultimo chunk non può scrivere oltre la fine), poi CRC-32 sull'intero
blocco contro `meta->crc32`. Nessun buffer d'appoggio e nessuna decodifica: su gabbro non serve nemmeno il buffer statico da
256 B del Time 2. Chunk mancante o CRC diverso: blocco azzerato, `false`, e `model.c` passa alla foto dopo, come sugli altri.

**Disegno**. `ui_photo_draw_full` disegna sempre le righe 0..259 (sotto la Quick View la foto si vede ancora);
`ui_photo_draw_band` le righe della fascia data da `ui_photo_set_band`, che qui è solo un intervallo di righe. Per ogni
gruppo di 8 righe: espansione nella striscia, con i margini fuori dalle colonne memorizzate messi a nero, e un
`graphics_draw_bitmap_in_rect` con `GCompOpAssign` e rettangolo mai più alto delle righe espanse. Il firmware ritaglia sul
cerchio: non si scrive mai fuori da memoria nostra. Nessuna allocazione in `update_proc`.

**Luma** (D230). `luma_compute_raw6r(photo, band, r)`: righe `band.y`, `band.y + 2`, …; colonne con la parità di `band.x`
(0: le pari) fra `min_x` e `259 − min_x`; `Y = LUMA_SUN[indice]`; poi la decisione comune e `halo = bad_pct ≥ 15`.

**Che cosa non cambia**: `sync.c` e `sync_proto.c` (inbox 4.153 B come emery, formato nativo dall'`HELLO`, lunghezza
controllata con `photo_format_length`), `storage.c` (159 chiavi per slot su 256, `length` a 16 bit), `rotation.c`,
impostazioni, aspetti per foto.

**Build di prova** (D234): `GALLERIA_DEFINES="GALLERIA_DEBUG_ROUND=1"`, solo gabbro. Subito dopo il disegno della foto e
prima dell'ora rilegge il framebuffer. Tre righe, tutte con `bad=` in fondo:

| Riga | Quando | Atteso |
|---|---|---|
| `rnd: tab fmt=%d vis=%u sum=%08x len=%u at=%d bad=%u` | una volta | maschera del firmware contro la tabella: `fmt=5 vis=53560 sum=e9bcc000 len=40680 at=-1 bad=0` |
| `rnd: res slot=%u src=%c len=%u crc=%08x bad=%u` | a ogni foto caricata (`src` `r` risorsa con slot 255, `p` persist) | `crc` = CRC-32 del file raw6r |
| `rnd: fb %c y=%d+%d vis=%u crc=%08x alfa=%u at=%d,%d bad=%u` | primo disegno intero (`F`) e prima fascia (`B`) dopo ogni caricamento o cambio di fascia | `bad=0 alfa=0`; `crc` = CRC-32 dei 6 bit di colore dei pixel visibili, riga per riga: lo ricalcola Python dal file |

Con `GALLERIA_DEBUG_ROUND=2` la striscia viene alterata apposta in due punti (colonna 130 delle righe 60 e 200): `bad` deve
uscire diverso da 0. Mai insieme a `GALLERIA_DEBUG_TIMING`.

**Due regole per chi tocca questi file.**
- *Righe ferme.* `APP_LOG` mette nel binario il numero di riga. Nei file che emery e flint compilano e che contengono un
  `APP_LOG` (`ui_photo.c`, `model.c`, `ui_time.c`, `sync.c`) le modifiche del blocco sono state fatte **senza aggiungere né
  togliere righe sopra un `APP_LOG`**: è per questo che il loro codice macchina è rimasto identico. Il codice rotondo sta in
  file nuovi, o in file senza log (`luma.c`, `photo_codec.c`, gli header). La prova è `elf_equiv.py confronta` (§8.1).
- *Nome del file.* Nei log il firmware tiene gli ultimi 15 caratteri del nome del file: per questo la foto rotonda sta in
  `ui_photo_rnd.c` (14 caratteri) e non in un nome più lungo. Negli strumenti le righe si cercano comunque per testo
  (`photo:`, `rnd:`), mai per nome del file.

## 5. Telefono (PKJS), senza pagina

- **`src/pkjs/formats.js`** (nuovo, puro): l'elenco unico `{id, ext, len, tag}`: `1 raw6 34200 '6'`, `2 raw1 3024 '1'`,
  `3 raw6r 40680 'R'`. Un formato nuovo è una riga qui, più i suoi gemelli (`photo_codec.h`, orologio finto dei test, dev server).
- **`album.js`** (D231): lunghezze, validazione, lettura e riepilogo dall'elenco; dove oggi c'è «l'altro formato» si tolgono
  gli altri formati **storici** come oggi e il formato 3 solo se i metadati della foto lo elencano; una foto resta
  nell'album finché ha almeno un formato buono; `MAX_PHOTO_ENTRIES` 36, `MAX_ERRORS` 40; la versione dell'album resta **1**.
- **`devserver.js`**: l'estensione del file dall'elenco; formato ignoto = errore senza richiesta.
- **`index.js`, `sync.js`**: solo commenti. Con un Round 2 collegato la pagina riceve ancora il formato 1 e si apre con il
  ritaglio del Time 2: le foto aggiunte da lì **non arrivano all'orologio**. È il limite voluto di questo blocco.
- **Ritorno a una versione vecchia** (1.2.0, 1.3.0): le foto con raw6 o raw1 restano; quelle solo raw6r spariscono
  dall'album alla prima scrittura. Il loro payload resta nello storage del telefono (54.240 caratteri a slot), mai letto né
  mandato, finché quello slot non riceve un altro raw6r: con un raw6 o un raw1 resta lì, e resta anche se si elimina la
  foto, perché il formato 3 si toglie solo se i metadati lo elencano. Lo stesso resto può nascere se il JSON dell'album
  diventa illeggibile e l'album riparte vuoto. Con la sola versione nuova, e l'album sano, non ne nascono.
- Il difetto noto dei due orologi di formato diverso sullo stesso telefono (domanda 13 del piano) non si tocca.

## 6. Strumenti

| Strumento | Contratto |
|---|---|
| `tools/round_geom.py` (nuovo) | la tabella letterale e le funzioni `min_x(y)`, `x0(y)`, `groups(y)`, `row_bytes(y)`, `row_offset(y)`; costanti 260, 40.680, 53.560 |
| `tools/gen_round_table.py` (nuovo) | scrive `apps/galleria/src/c/round_table.h`; `--check` (byte per byte), `--selftest` con i controlli di §3 |
| `tools/photo_prep.py` | `--formats raw6,raw1[,raw6r]`, di serie `raw6,raw1`: chi lo usa oggi non vede differenze; con `raw6r` scrive `<nome>.raw6r` dal ritaglio **quadrato** dentro il rettangolo chiesto; `--stats` e `--preview` per il rotondo, sui soli pixel visibili; resta il riferimento byte per byte |
| `tools/galleria_devserver.py` | `--formats` (D232); il terzo formato compare nello stato e in `/photo/<k>.raw6r` solo se chiesto; `photo_id` sempre dal raw6 |
| `tools/gate/elf_equiv.py` (nuovo) | `sezioni`, `confronta`, `neutra`, `equivalenza` (§8.1) |
| `tools/gate/gate_round.sh`, `round_parse.py` (nuovi) | il collaudo di gabbro (§8.2) |
| `tools/gate/compare.py`, `looks_parse.py`, `gate_flows.sh`, `gen_flow_photos.py` | ritocchi perché il gate di sempre giri identico con tre piattaforme in `package.json` |
| `.github/workflows/build.yml` | Galleria attesa su `emery,flint,gabbro` in questo ramo; le altre due app restano a due |

## 7. Test host

- `test_round_geom`: i controlli di §3 sulla tabella compilata, offset e righe, espansione con righe di guardia, anche con
  AddressSanitizer.
- Varianti rotonde (`-DPBL_ROUND`) di codec, luma, protocollo di sync, storage e modello con il formato nativo 3:
  lunghezze, 159 chunk con l'ultimo da 232 B, 10 messaggi da 4.096 B, quota con 12 foto, CRC, luma sui soli pixel visibili.
- `test_photo_round`: il file della foto rotonda compilato **inalterato** su host, con bitmap e framebuffer rotondo finti:
  12 foto dal protocollo ai pixel, riavvio, guasti di memoria, CRC e chunk mancanti, e le righe `rnd:` delle build di prova.
- **Byte per byte fra Python e C**: una foto sintetica raw6r condivisa; il C la espande con la tabella e ne confronta i CRC
  con quelli calcolati da `photo_prep.py`.
- Lato telefono: andata e ritorno del formato 3, album misto a tre formati, sostituzione ed eliminazione, ritorno alla
  versione vecchia, motore di sync con un orologio finto di formato 3.
- I test esistenti dei formati 1 e 2 restano verdi senza modifiche di sostanza. Nei test del telefono, dove `3` faceva da
  formato non valido, ora c'è `99`. Nei test C di emery e flint il formato 3 resta fra quelli ignoti: è la prova che un Time 2
  rifiuta una foto del Round 2.

## 8. Gate del blocco

Tutti senza hardware.

### 8.1 Emery e flint non cambiano

1. `python3 tools/gate/elf_equiv.py confronta ~/galleria-gate/s21-2026-12-26/rif-130/apps/galleria/build apps/galleria/build`:
   **IDENTICI** su emery e flint (build pulita, senza define). Il riferimento è la 1.3.0, commit `0ec5ac3`.
2. `tools/gate/gate_core.sh` e `gate_flows.sh` con le piattaforme di serie: 72 scatti su 72 contro la 1.3.0 (`af2a`), heap
   identico, 0 passi falliti nei flussi, riepilogo dei flussi uguale salvo la riga con la data del JavaScript.

### 8.2 Gabbro: `tools/gate/gate_round.sh`

| Passo | Che cosa | Verde se |
|---|---|---|
| R1 | demo nelle tre disposizioni, 12 e 24 ore, Quick View aperta e chiusa | nessun `App fault`; heap entro le soglie; a Quick View chiusa lo scatto torna uguale; sotto il riquadro (righe 220–259) la foto c'è |
| R2 | build di prova, tre disposizioni, due demo | `rnd: tab … bad=0`; `rnd: res` con il CRC del file; `rnd: fb F` e `B` con `bad=0` e il CRC calcolato da Python; con `=2` l'allarme suona |
| R3 | 12 foto dal dev server | 12 foto da 40.680 B in 10 messaggi, nessun errore |
| R4 | 4 sostituzioni, fino a una compattazione del file persist | 4 foto nuove, la compattazione si vede nei tempi |
| R5 | riavvio senza azzerare, poi 12 scosse | `manifest=persist valid=12`, 12 CRC giusti, heap costante |
| R6 | la build di prova su PebbleOS 4.48.3 | come R2 |

### 8.3 Heap su gabbro (D235)

Misurato in emulatore il 26/12/2026 (PebbleOS 4.44.3, build senza define di prova): gabbro ha **3.288–3.296 B in più del
Time 2** in ogni caso provato, perché la foto residente e la striscia occupano meno della bitmap a 8 bit del Time 2 [V].
Le soglie, come D220, sono spie di regressione e non limiti di funzionamento; stanno nella tabella `SOGLIE` di
`tools/gate/looks_parse.py`.

| Heap libero su gabbro | Misurato | Soglia, almeno |
|---|---:|---:|
| primo render, «Ora in alto» e «Ora in basso», font a sprite | 42.996 | 41.500 |
| primo render, «Ora grande» con il font peggiore (Francois One) | 37.412 | 36.500 |
| «Ora grande» dopo una foto con un'altra disposizione | 35.452 | 34.500 |
| lo stesso con la Quick View aperta | 27.872 | 27.000 |

Gli ultimi due valori sono **riportati alla build pulita**: la misura si fa con una build che ha i define di prova, e al
numero letto si aggiunge il loro costo in memoria (qui 1.444 B a mano e 1.468 B nel gate; il risultato è lo stesso).
Statico: tetto 40.000 B come emery; oggi 31.092 B. Le soglie proposte dal piano (40.000 / 36.000 / 28.000 B) erano stime di
prima di AF: valgono queste.

### 8.4 Il resto

Build verde su emery, flint e gabbro; `make -C test` verde; `pbw_info.py` con `--expect-platforms emery,flint,gabbro
--expect-version 1.4.0`; scatti controllati dall'orchestratore; lenti e scettici sul diff.

## 9. Che cosa resta dichiarato (D237)

- **L'ora su gabbro è fuori posto** (blocco 3): cifre e riga info stanno dove stanno sul Time 2 e il cerchio le taglia.
- **La pagina non sa del Round 2** (blocco 4): si apre con il ritaglio del Time 2 e la dicitura dell'orologio sconosciuto;
  le foto aggiunte da lì non arrivano. Con l'album pieno, togliere e aggiungere una foto nello stesso Salva (la pagina riusa
  lo slot) lascia sull'orologio rotondo la foto vecchia.
- **Ritorno a una versione vecchia**: le foto solo raw6r spariscono dall'album del telefono e il loro payload resta nello
  storage finché quello slot non riceve un altro raw6r (§5).
- **Tempi di disegno**: mai misurati su un orologio. Stima dal codice macchina e dal sorgente del firmware [P]: foto intera
  3,3–4,4 ms su PebbleOS 4.44.3 e 2,0–3,1 ms dalla 4.46 (che copia le righe a parole); fascia di 147 righe 1,9–2,6 e
  1,2–1,8 ms. Soglie del piano: 8 e 4 ms. Quasi tutto il costo è l'espansione da 6 a 8 bit: è pronta, e non applicata, una
  variante da 20 istruzioni per gruppo invece di 25. La riga `draw:` di `GALLERIA_DEBUG_TIMING` non basta a verificare
  soglie di pochi millisecondi: per la misura su un Round 2 servirà un hook che ripeta il solo disegno della foto, da
  preparare con la build per i tester del blocco 3. **Una prima misura si può fare già adesso sul Pebble Time 2
  dell'utente**, che ha lo stesso processore e gli stessi clock: è la sonda `drawprobe`, passo D di
  `galleria-s20-prova-android.md` (circa 5 minuti con il telefono). Misura la via della striscia, non il codice di Galleria.
- **Resa del pannello, leggibilità al bordo, tempi di sync, consumo**: solo un Round 2 vero li può dire.
- **Un emulatore costruito senza la maschera del pannello** avrebbe un cerchio diverso: il controllo della tabella va rifatto
  a ogni SDK nuovo (`rnd: tab`).
- Pillow non è fissato in CI: lì la byte-esattezza del raw6r poggia sulle prove senza Pillow e su un CRC fissato in
  `test_cards.py`, uguale con due versioni di Pillow.
- Il difetto noto dei due orologi di formato diverso sullo stesso telefono (domanda 13 del piano) non è stato toccato.
- **Numero di una correzione urgente**: con la 1.4.0 assegnata al Round 2, una correzione dopo la 1.3.0 non ha un numero
  libero secondo la regola `major.minor.0`. Si decide se e quando serve.

→ **26/12/2026 (S22)**: di questo elenco,
- **chiuso**: l'ora fuori posto (blocco 3, solo in emulatore);
- **deciso, da fare nel blocco 4**: due orologi sullo stesso telefono, ogni foto vale per l'orologio con cui è stata aggiunta (**D243**);
- **senza più chi lo usi**: l'hook per misurare i tempi di disegno su un Round 2, perché non c'è una build per i tester (**D242**). I
  tempi restano una stima;
- **ancora aperti**: la pagina che non conosce il Round 2 (blocco 4), le foto raw6r dopo un ritorno a una versione vecchia, il numero di una
  correzione urgente e tutto ciò che solo un Round 2 vero può dire. Le altre voci dell'elenco valgono come prima.

→ **27/12/2026 (S23)**: di questo elenco,
- **chiuso** (blocco 4, solo su PC e in emulatore): la pagina che non sa del Round 2, compreso il caso «togli una foto e aggiungine una nello stesso
  posto», e il difetto dei due orologi di formato diverso sullo stesso telefono (**D243**, **D267**);
- **ancora aperti**: le foto raw6r dopo un ritorno a una versione vecchia (basta collegare il Time 2, senza nessun Salva, perché spariscano
  dall'album: `apps/galleria/store/PUBLISH.md`, «Nota per la 1.4.0»), il numero di una correzione urgente e tutto ciò che solo un Round 2 vero può
  dire. Residui nuovi: `galleria-s23-round2-pagina.md` §6.5 e §11.

## 10. Risultati (26/12/2026)

**Fatto al banco. Niente pubblicato, niente provato su un orologio vero.**

| Che cosa | Esito |
|---|---|
| Build | verde su emery, flint e gabbro; pacchetto 1.4.0 a tre piattaforme accettato da `pbw_info.py` |
| Statico | emery 31.512 B, flint 31.400 B (come la 1.3.0), gabbro **31.092 B** |
| Risorse | emery 176.668 B, flint 50.596 B (invariate), gabbro **189.628 B** su 262.144 |
| Emery e flint | `.text`, `.data`, `.got` e dimensione di `.bss` **identiche alla 1.3.0** (`elf_equiv.py confronta`: «IDENTICI su emery, flint») |
| Suite host | `make -C apps/galleria/test` verde: 25 bersagli C (12 nuovi, 11 dei quali con AddressSanitizer e UBSan), 63.123 controlli; `test_formats.js` nuovo, 2.150 controlli |
| Python e C sul raw6r | stessi CRC-32 sulla foto sintetica condivisa: payload `0x05F64C73`, pixel visibili `0xF6AFB7CD` |
| Telefono, formati 1 e 2 | confronto a caso con `album.js` della 1.3.0: oltre 90.000 operazioni, 0 differenze, sequenza delle chiamate allo storage compresa |
| Revisione del C | cinque lenti e due scettici: nessun difetto di sostanza; tre ritocchi minori applicati |
| CI in locale | verde in copia pulita: test host in ambiente povero (anche con Python 3.13), build e controlli del pacchetto per le tre app |
| CI su GitHub | verde al primo giro sul ramo `round2`: commit `d560633`, run 51953981502, 4 job su 4, con i test con AddressSanitizer e lo scatto di gabbro |

**Gate di gabbro** (`tools/gate/gate_round.sh s21r`, una corsa sola sui sorgenti del repo, PebbleOS 4.44.3 dell'SDK e, per
R6, 4.48.3): **`ESITO: 0 problemi`** in 1.244 s (20 min 44 s).

| Passo | Che cosa si è visto |
|---|---|
| R1 | heap dopo il primo render 42.996 B con la build di serie; con il define del gate 43.044 («Ora in alto», «Ora in basso»), 39.068 («Ora grande», Anton), 37.460 («Ora grande», Francois One); a Quick View chiusa lo scatto torna uguale; sotto il riquadro la foto c'è |
| RL | «Ora grande» dopo una foto con un'altra disposizione 35.452 B; con la Quick View 27.872 B: sopra le soglie di §8.3 |
| R2 | `rnd: tab … bad=0`; 34 righe `rnd: fb` su 34 uguali al conto fatto in Python dal file; il guasto voluto fa suonare l'allarme |
| R3 | 12 foto su 12 dal telefono finto, 40.680 B in 10 messaggi l'una, nessun errore |
| R4 | 4 sostituzioni arrivate; la compattazione del file persist si vede alla terza (un blocco confermato in 917 ms contro una mediana di 131), poi una foto intera scritta dopo |
| R5 | riavvio senza azzerare: `manifest=persist valid=12`, 12 foto rilette con il CRC giusto, scatto uguale a prima, heap costante nelle scosse |
| R6 | su PebbleOS 4.48.3: tre disposizioni e guasto voluto, 34 righe `rnd: fb` giuste, tabella uguale alla maschera |

Scatti della corsa, in `docs/design/galleria/`: `s21_gabbro_d1.png` («Ora in alto»), `s21_gabbro_b_anton.png` («Ora
grande»), `s21_gabbro_l2_anton.png` («Ora in basso»), `s21_gabbro_qv.png` (Quick View aperta), `s21_gabbro_sync12.png`
(dopo le 12 foto, con una foto sintetica del gate), `s21_gabbro_riavvio.png` (la stessa dopo il riavvio: i due file sono
identici, ed è la prova). Vi si vede anche ciò che manca: il cerchio taglia gli angoli della prima e dell'ultima cifra, in
alto con «Ora in alto» e in basso con «Ora in basso», e passi e data arrivano al bordo. In «Ora grande» le quattro cifre si
leggono intere; a 12 ore il «PM» cade fuori dal cerchio.

**Regressione di emery e flint in emulatore** (gli script di sempre, piattaforme di serie): `gate_core.sh s21a all`
**`ESITO: 0 problemi`** in 3.627 s (60 min 27 s) e `gate_flows.sh s21f` **`ESITO: 0 passi falliti`** in 864 s (14 min 24 s),
al primo giro.

| Confronto | Esito |
|---|---|
| Scatti contro la 1.3.0 (`af2a`) | **119 su 119 identici al pixel**, 72 su 72 del gate; foto lette dall'album 2 su 2 |
| Heap contro la 1.3.0 | 45 log confrontati, diversi solo i due tollerati (`lk_p2_emery`, `lk_p3_flint`: dipendono dalla foto di partenza; contro `af1a`, partita dalla stessa foto, 0 differenze); primo render 39.708 B su emery e 22.428 B su flint, come la 1.3.0 |
| Avvisi di build, errori, righe `look:` | 0 nuovi |
| Flussi del telefono contro la 1.3.0 (`af2f`) | 32 righe OK; cambia solo la misura del JavaScript nella riga F0 (da 408.197 a 412.646 B); i 34 scatti dei flussi identici al pixel |
| Contro la 1.2.0 (`s20b`, `s20f`) | solo le differenze attese (heap fra −1.608 e −1.592 B, `sync: open` da 146 a 177) |
| `pebble-app.bin` di emery e flint | uguale alla 1.3.0 fuori dai primi 168 byte (versione, CRC, data, identificativo di build) |

## 11. Come è stato fatto

Modelli secondo D172: **Fable** ha orchestrato e scritto il C dell'orologio; **Opus** ha fatto tutto il resto.

- **Fable**: lettura dello stato, sonda C `tabprobe` (la maschera riga per riga), questa specifica, il C (quattro file nuovi;
  dodici modificati, sette con codice e cinque solo nei commenti) scritto e compilato in una copia di prova fuori dal repo e
  poi portato nel ramo, le correzioni dopo la revisione, la scelta dei ritagli delle demo sulle anteprime, il triage dei
  rilievi, il controllo degli scatti, la scheda dei fatti per i documenti.
- **Opus**, cinque workflow:

| Workflow | Agenti | Che cosa |
|---|---:|---|
| Ricognizione | 9 | maschera in emulatore, sorgente del firmware, telefono, strumenti della foto, gate, test host, demo, documenti, strumento `elf_equiv.py`: 2,98 M token, 25 minuti |
| Costruzione | 22 | strumenti della foto (tabella, `photo_prep.py`, demo, `package.json`, dev server), telefono, test host, strumenti del gate, ciascuno con scettico e correzioni; prova anticipata su gabbro in emulatore; cinque lenti e due scettici sul C: 6,32 M token, 80 minuti |
| Documenti e CI in locale | 7 | quattro redattori su file disgiunti, due rilettori (56 correzioni puntuali, applicate con uno script), la CI rifatta in copia pulita: 2,28 M token, 18 minuti |
| Collaudo in emulatore | 2 | gate di gabbro, poi regressione di emery e flint: 0,47 M token, 112 minuti, quasi tutti di emulatore |
| Critici finali | 3 | completezza rispetto al piano, coerenza dei numeri fra C, telefono, strumenti e documenti, controllo di ciò che va sul repo pubblico: 1,25 M token, 7 minuti; nessun rilievo bloccante, una dozzina di precisazioni applicate |

In tutto 46 agenti Opus (con tre agenti singoli di chiusura dei documenti) e circa 13,8 M token; nessun subagente Fable.

Che cosa ha funzionato: la maschera letta due volte (in esecuzione e nel sorgente) prima di scrivere una riga di C; le
modifiche a righe ferme, che hanno dato l'identità dei binari di emery e flint al primo tentativo; la prova anticipata in
emulatore su una copia, mentre gli strumenti del gate erano ancora in scrittura; l'oracolo dei pixel fuori dal C.

Materiale fuori dal repo: `~/galleria-gate/s21-2026-12-26/` (rapporti in `wf/`, scheda dei fatti, maschera, sonda,
riferimento della 1.3.0, prova anticipata, originali e anteprime delle demo); corse del gate in `~/galleria-gate/gate/`
(`s21p`, `s21r` e, per emery e flint, `s21a` e `s21f`).
