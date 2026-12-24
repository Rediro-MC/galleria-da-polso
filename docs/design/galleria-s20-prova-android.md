# Galleria — S20: prova della 1.2.0 sul telefono (Android + Pebble Time 2)

> **Per l'utente, con Claude al computer. Circa 50 minuti per le parti A, B, C e il ripristino finale (§3), preparazione (§0) esclusa.
> La parte D (≈ 5 minuti) è facoltativa; la parte E (≈ 8 minuti) si può fare un altro giorno.**
> Scritto il 24/12/2026 e corretto la sera stessa dopo una revisione indipendente. La prova con «Galleria Test» non è stata eseguita: vedi la nota del 24/12/2026 notte.
> Serviva a decidere se la **1.2.0** poteva uscire (è già uscita, vedi la nota qui sotto): il programma dell'orologio è quello della 1.1.0, cambia il modo in cui
> l'app dichiara i permessi. Solo Android (D188). Specifica: `galleria-s20-base-nuova-120.md` §2.9.
>
> **Come leggere**: «Tu» = telefono e orologio; «Claude» = comandi dal computer. Si fa un passo per volta, in ordine.
> I nomi dei pulsanti vengono dal codice dell'app Pebble del 22/12/2026, in italiano (fra parentesi l'inglese).
> Dove c'è **[mai visto]** la schermata è attesa dal codice, ma nessuno di noi l'ha mai vista: se è diversa, dillo e basta.

> → **24/12/2026 notte (S20)**: **la 1.2.0 è pubblicata nello store dal 24/12/2026, ore 23:36.** L'utente ha deciso di pubblicare subito e di provare
> dopo, con l'app installata dallo store (**D204**). Quella prova è stata **fatta il 25/12/2026**, poco dopo la mezzanotte: esiti in `galleria-s20-base-nuova-120.md` §5.9.
> Il paragrafo **«Prova con l'app dello store (dal 24/12/2026)»**, subito dopo il §0, resta come procedura per rifarla.
> I paragrafi con «Galleria Test» (§1, §2, §3 e §4) non sono stati eseguiti e restano come procedura per le prossime release
> e per chi vuole il confronto fra 1.1.0 e 1.2.0. Lì «la versione di oggi» è la 1.1.0 e «la versione nuova» è la 1.2.0.

## 0. Prima di cominciare

### 0.1 Che cosa serve

| # | Che cosa | Fatto |
|---|---|---|
| 1 | **Le foto originali** della tua Galleria, ritrovate nel telefono o sul computer. Prima di tutto il resto, anche dell'aggiornamento dell'orologio | ☐ |
| 2 | **Appunti sulla tua Galleria, prima di aggiornare**: apri le sue impostazioni e scrivi quante foto ci sono, quale font e quale disposizione; poi tocca «Chiudi» | ☐ |
| 3 | **App Pebble** aggiornata dal Play Store (serve la 2.0.0 o più recente) | ☐ |
| 4 | Orologio carico almeno a metà, al polso, con il conteggio dei passi attivo | ☐ |
| 5 | **PebbleOS 4.48.3** sull'orologio: app Pebble → scheda dell'orologio → menu **⋯** → «Cerca aggiornamenti» (Check for Updates) → «Aggiorna PebbleOS» → leggi il numero (vedi sotto) → «Installa» | ☐ |
| 6 | **Controllo subito dopo l'aggiornamento**: la tua Galleria è ancora sull'orologio, con le stesse foto e lo stesso aspetto degli appunti del punto 2 | ☐ |
| 7 | Telefono e computer sulla **stessa Wi-Fi**; **dati mobili spenti** per la durata della prova | ☐ |
| 8 | **6 foto di prova** nel telefono, che si possano mostrare (non personali, se vuoi che gli scatti entrino nel repo) | ☐ |
| 9 | Il file `galleria_test_1.2.0.pbw` copiato nella cartella Download del telefono (cavo, cloud o e-mail: te lo dà Claude, dopo il controllo del §1). Serve solo al passo C5b | ☐ |
| 10 | App Pebble → **Impostazioni** → **Telefono** → **App** → gruppo «Autorizzazioni»: guarda se «Chiedi prima che le app meno recenti usino le autorizzazioni» è **spento** (lo è di serie). Non cambiarlo: se è acceso, dillo a Claude | ☐ |

**Attenzione al punto 5.** Installa la **4.48.3**, non la 4.48.0 né la 4.48.1: con quelle due, chi arrivava dalla 4.47 o da prima
poteva perdere le app dall'orologio. Il numero si legge nel titolo della finestra che si apre dopo «Aggiorna PebbleOS»:
«Installa PebbleOS 4.48.3» (davanti al numero può esserci una «v»). Se è diverso, tocca «Annulla» e dillo a Claude. Se è **più nuovo** (uscito dopo il
24/12/2026), Claude legge prima le novità di quella versione e poi decidete insieme se installarla: in quel caso in A1 e nel §4 si annota il numero vero
al posto di 4.48.3, e si scrive che in emulatore la 1.2.0 è stata provata solo fino alla 4.48.3. Se l'orologio ha già la 4.48.3,
non c'è niente da aggiornare.

**Se al punto 6 manca qualcosa**, fermati e dillo a Claude prima di toccare altro.

*Da dove viene l'avviso:* la correzione è nella 4.48.2. La pagina pubblica <https://repebble.com/changelog/pebbleos> scrive, alla voce 4.48.2,
«Updating from 4.47 or earlier no longer clears apps from your watch» (copia del 24/12/2026 in
`~/galleria-gate/s19-2026-12-24/toolchain/web/fwlog.txt`). Lo conferma il messaggio del commit `e89d4912dc`, l'unico fra i tag v4.48.1 e v4.48.2 di
`coredevices/PebbleOS`. Le release 4.48.x su GitHub non hanno testo.

### 0.2 Accendere il collegamento con il computer

1. App Pebble → **Impostazioni** → **Telefono** → **Connettività** → «Usa connessione sviluppatore via LAN» (Use LAN developer connection): acceso.
2. Scheda dell'orologio → menu **⋯** → «Connessione sviluppatore» (Dev Connection): acceso.
3. Lì sotto compare la riga **«IPv4:»** con un indirizzo, per esempio `192.168.0.42`. Detta a Claude quello: nei comandi è `$IP`. Se c'è anche
   una riga «IPv6:», ignorala.
4. Tieni l'app Pebble aperta e lo schermo acceso.

Se l'indirizzo comincia per `10.` può essere quello della rete mobile (già successo): controlla che i dati mobili siano spenti.

**Se il collegamento cade** (Claude vede `Disconnected.`, `App install failed.` o nessuna riga nuova): non è un difetto della 1.2.0.

1. Riporta l'app Pebble in primo piano e controlla che l'orologio risulti connesso.
2. Menu **⋯** → spegni e riaccendi «Connessione sviluppatore», poi rileggi l'indirizzo: può essere cambiato.
3. Claude corregge l'indirizzo in `env.sh` (§1) e ripete `pebble ping`. Con `Pong!` si riprende **dallo stesso passo**.
4. Dopo `App install failed.` guarda prima l'orologio: se mostra già Galleria Test, l'installazione è riuscita e basta riaprire il log.
5. Per riaprire il log senza reinstallare, Claude lancia in background `. ~/galleria-gate/s20-2026-12-24/android/env.sh; registra 1500 b.log pebble logs --phone $IP`
   (`c1.log` da C1a a C3, `c5.log` da C5b in poi). Il log di prima resta con l'ora in fondo al nome (`b.log.193012`): da quel momento, per quel passo e per i
   confronti successivi, nei `grep` si scrive `grep -h` e `$LOG/b.log.* $LOG/b.log` al posto di `$LOG/b.log`, in quest'ordine: prima i log vecchi, poi quello nuovo. Con
   `$LOG/b.log*` l'ordine è rovesciato e i comandi con `tail -1` (B4, C1b) leggerebbero il log vecchio.

### 0.3 Che cosa NON fare

- **Non toccare «Sostituisci» (Replace)** se l'app chiede «Sostituire Galleria?»: cancella foto e impostazioni della tua Galleria. Tocca «Annulla».
- **Non rimuovere la Galleria vera** e non installarla né dal computer né da un file.
- **Non toccare l'orologio mentre la pagina delle impostazioni è aperta**: la pagina si chiude e le foto non salvate si perdono.
- Claude non lancia mai `pebble wipe`, `pebble kill`, comandi `emu-*` né `pebble publish` durante la prova.

## Prova con l'app dello store (dal 24/12/2026)

> **Com'è andata il 25/12/2026** (notte fra il 24 e il 25; Pebble Time 2 con PebbleOS 4.48.3, telefono Android). Superata per ciò che è stato visto, nessun
> difetto trovato. Numeri e dettagli: `galleria-s20-base-nuova-120.md` §5.9.
>
> - **Fatti**: S2 (versione 1.1.0 dello store, poi 1.2.0); S3, ma con disinstallazione e reinstallazione, **non** con l'aggiornamento; S5; S6; S7 (una foto, e in più
>   «Ora in basso»); S8 (riferito dall'utente); S11 e S12 (log e scatti, nell'archivio locale).
> - **Non applicabile**: S4, perché l'album era vuoto e l'app è stata reinstallata. **Non fatti**: S9 e S10 (permesso negato e ridato).
> - **Quindi non si è visto** se, sul telefono vero, un aggiornamento sopra l'installazione esistente tiene foto e impostazioni.
>
> **Per chi la rifà**:
>
> - l'indirizzo mostrato in «Connessione sviluppatore» può essere quello della rete mobile anche con la Wi-Fi accesa (§0.2): è successo di nuovo;
> - alla prima installazione della 1.2.0 nell'app Pebble compare l'autorizzazione a leggere i dati sulla salute;
> - dopo una disinstallazione album e impostazioni ripartono da zero, sul telefono e sull'orologio (nel log `schema=0` e `valid=0`): per vedere l'aggiornamento
>   **non bisogna disinstallare**;
> - il log può restare aperto mentre l'utente usa la pagina: si vedono l'apertura della pagina, il Salva e la sync.

Qui si prova la **Galleria vera**, quella dello store, senza installare niente dal computer (D204). La procedura resta per rifare la prova, per esempio alla
prossima release, per vedere l'aggiornamento sopra un'installazione esistente: in emulatore dalla 1.1.0 alla 1.2.0 foto e impostazioni restano, sul telefono non
si sa ancora. I numeri di versione qui sotto sono quelli della 1.2.0.

**Prima di tutto, anche di guardare se c'è l'aggiornamento:**

- **le foto originali** della tua Galleria a portata di mano (§0.1, punto 1);
- **gli appunti** sulla tua Galleria: quante foto, quale font, quale disposizione (§0.1, punto 2). Se l'app si è già aggiornata da sola, scrivi quello
  che ricordi di prima;
- **app Pebble** 2.0.0 o più recente e **orologio carico**, al polso, con il conteggio dei passi attivo (§0.1, punti 3 e 4);
- **una foto di prova** nel telefono;
- telefono e computer sulla stessa Wi-Fi (§0.1, punto 7, e §0.2) **solo se vuoi che Claude legga il log** (S11 e S12).

**PebbleOS**: la 1.2.0 vuole la **4.44.3 o superiore**, come la 1.1.0. Per questa prova non è obbligatorio passare alla 4.48.3. Se decidi di aggiornare, fallo
dopo gli appunti e segui il §0.1, punti 5 e 6, con il suo avviso: la 4.48.3, non la 4.48.0 né la 4.48.1; se ne esce una più nuova, prima si leggono le novità.

**Che cosa non fare**: vale il §0.3. «Sostituisci» si tocca solo se lo decidiamo insieme al passo S2. Claude non lancia mai `pebble install` con un file della
Galleria vera, nemmeno se l'aggiornamento non arriva. Dove c'è scritto «lo guardiamo insieme» non sappiamo ancora che cosa mostra l'app.

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **S1** appunti | Rileggi gli appunti e controlla di avere le foto originali | annota foto, font e disposizione | Appunti completi e foto originali trovate. Se mancano, ci si ferma qui | ☐ |
| **S2** da dove viene la tua Galleria | App Pebble → scheda di **Galleria** → leggi la riga **VERSIONE** | annota il numero e la scritta | Un numero, forse seguito da **«(installata manualmente)»** **[mai visto]**. Se c'è quella scritta, **fermati** e leggi qui sotto prima di S3 | ☐ |
| **S3** arriva l'aggiornamento? | Guarda di nuovo la riga **VERSIONE**. **Non disinstallare l'app: si perderebbe proprio ciò che vogliamo vedere** | annota l'ora | **1.2.0**. Se il numero è più vecchio, non installare niente e non rimuovere niente: si annota e lo guardiamo insieme | ☐ |
| **S4** foto e aspetto | Guarda l'orologio. Scuoti il polso più volte, finché hai visto tutte le foto. Confronta con gli appunti | annota | **Le stesse foto, lo stesso font, la stessa disposizione di prima.** È il controllo più importante | ☐ |
| **S5** passi | Guarda la riga delle informazioni, quella con la data | annota | Si vede il numero dei passi (anche 0), non «-» | ☐ |
| **S6** pagina | App Pebble → **Galleria** → Impostazioni. Conta le foto, poi lascia la pagina aperta | annota | La pagina si apre e ci sono le foto di prima | ☐ |
| **S7** una foto nuova | «Aggiungi foto» → scegli **una** foto → «Usa questa foto» → **Salva**. Tieni aperta l'app Pebble. Se le foto sono già 12, l'album è pieno: tocca «Chiudi» e lo guardiamo insieme | annota | La foto nuova arriva sull'orologio; le altre e l'aspetto restano come prima | ☐ |
| **S8** scheda dei permessi | Scheda di **Galleria** → sezione **«Autorizzazioni»** (Permissions). Fai uno screenshot dal telefono | annota | **Una sola voce**: «Leggere i tuoi dati sulla salute» (è il permesso Health), con il motivo *To show today's steps on the watchface*. Se il titolo è «Autorizzazioni (app legacy)», sul telefono c'è ancora una versione vecchia: torna a S3 **[mai visto]** | ☐ |
| **S9** negare | Solo se nella riga della salute ci sono i pulsanti **✕** e **✓**: tocca la **✕** (Nega) e guarda l'orologio per **2 minuti** | annota dopo quanti minuti | Al cambio di minuto i passi diventano **«-»**. Se restano, si annota | ☐ |
| **S10** ridare | Nella stessa riga tocca la **✓** (Consenti) e guarda l'orologio per **2 minuti**. Non saltarlo se hai fatto S9 | annota dopo quanti minuti | Al cambio di minuto il numero dei passi **torna**, senza riavviare | ☐ |
| **S11** log, facoltativo | Accendi il collegamento (§0.2) e detta l'indirizzo. Quando Claude lo dice, **riavvia la Galleria**, passando da TicToc (§1). Non aprire la pagina delle impostazioni | crea `env.sh` con il primo blocco del §1 e l'indirizzo dettato; `. ~/galleria-gate/s20-2026-12-24/android/env.sh; pebble ping --phone $IP`; poi, **prima** del riavvio, `. ~/galleria-gate/s20-2026-12-24/android/env.sh; registra 180 s11.log pebble logs --phone $IP`; dopo il riavvio `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'init: \|storage: quota\|migrated\|settings: \|photo: slot\|MISMATCH\|pronto' $LOG/s11.log` | `Pong!`; una riga `init: …`; `schema=2` e `valid=N`, con N = foto sull'orologio (compresa quella di S7); `settings: persist …`; `photo: slot … crc ok`; `pronto (telefono): N foto`; nessun `MISMATCH`. `schema=1` o `migrated` si annota: non è un guasto | ☐ |
| **S12** scatto, facoltativo | Niente: resta vicino al telefono | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi; pebble screenshot --phone $IP --no-open $LOG/s12.png` | Lo scatto è uguale all'orologio. Se si vede una foto personale, resta fuori dal repo | ☐ |

**Per Claude**: in S11 e S12 valgono le regole dei log del §1. Nei comandi `\|` va scritto `|`; `registra` si lancia in background con lo strumento, mai con `&`.

Se hai acceso il collegamento per S11 e S12, alla fine si spegne come nei passi F3 e F4 del §3.

**Se in S2 c'è «(installata manualmente)».** Il 24/12/2026 sembrava probabile, perché a settembre l'abbiamo installata dal computer (→ 25/12/2026: la versione trovata era quella dello store, e la scritta non è stata riferita). In questo caso lo store **non la aggiorna da
solo**. Per passare alla versione dello store l'app Pebble chiede **«Sostituisci»**, che **cancella foto e impostazioni** (letto nel sorgente dell'app, mai
provato). Si decide insieme:

- **resta com'è**: non toccare niente; se compare la domanda «Sostituire Galleria?», tocca «Annulla». Non si perde niente, ma la 1.2.0 dello store su questo telefono non si può provare: da S3 in poi si scrive «non fatto»;
- **si passa alla versione dello store**: solo con le foto originali già pronte. Con ogni probabilità si parte dalla pagina di Galleria nello store, aperta dall'app Pebble, e la domanda attesa è «Sostituire Galleria?»: il percorso non è **mai stato visto**, quindi lo guardiamo insieme. Fermati a ogni schermata e leggila a Claude prima di toccare. Dopo «Sostituisci» ci si aspetta una Galleria vuota, con le foto di esempio:
  in S4 non è un difetto, si annota che cosa è rimasto. Poi si rimettono foto, font e disposizione dalla pagina (S6 e S7) e si continua. In questo modo si prova
  un'installazione nuova, **non** l'aggiornamento: nel riepilogo va scritto.

**Riepilogo degli esiti**

| Passo | Esito (✅ / ❌ / non fatto) | Numeri e note |
|---|---|---|
| S1 appunti | | foto: — font: — disposizione: — foto originali pronte: sì / no |
| S2 da dove viene | | versione: — installata manualmente: sì / no — scelta: resta com'è / «Sostituisci» |
| S3 aggiornamento | | versione: — arrivato da solo: sì / no — PebbleOS: — app Pebble: |
| S4 foto e aspetto | | foto: — font uguale: sì / no — disposizione uguale: sì / no |
| S5 passi | | |
| S6 pagina | | si apre: sì / no — foto nella pagina: |
| S7 foto nuova | | arrivata: sì / no |
| S8 permessi | | voci: — motivo visto: sì / no |
| S9 negare | | «-» dopo: min |
| S10 ridare | | tornati dopo: min |
| S11–S12 log e scatto | | schema= — valid= — errori: |

**Che cosa fare se qualcosa va male**

| Che cosa succede | Che cosa facciamo |
|---|---|
| L'aggiornamento non arriva (S3) | Non si installa niente dal computer e non si rimuove l'app. Si annota versione e ora, e lo guardiamo insieme |
| Foto o impostazioni sparite dopo l'aggiornamento (S4, S6) | **Dillo subito.** Non toccare Salva e non rimettere ancora le foto: prima lo screenshot e, se si può, il log (S11) |
| La pagina non si apre o non salva (S6, S7) | **Dillo subito**, con il numero di foto nell'album. Per capire se succedeva anche con la 1.1.0 si può fare il confronto con «Galleria Test» (§2, B e C) |
| I passi sono «-» senza che tu li abbia negati (S5), o non tornano dopo la ✓ (S10) | **Dillo subito.** Screenshot della scheda dei permessi (S8) |
| Nella scheda c'è un permesso oltre alla salute (S8) | **Dillo subito**: Claude controlla il file pubblicato |
| Negare non cambia i passi (S9); parole o posizione diverse da quelle scritte qui; righe di log mancanti | Si annota e si va avanti |

**Ritirare la 1.2.0** si può, e **lo decidi tu**: è un'azione pubblica. La procedura è «Ritorno indietro (dalla 1.2.0)» in `apps/galleria/store/PUBLISH.md`:
«Mark Draft» sulla 1.2.0 dalla dashboard, e lo store torna alla 1.1.0. Non è mai stata provata.

**La sonda dei tempi** (passo D del §2) si può fare a parte, anche un altro giorno: non è Galleria e si può installare dal computer. Servono il §0.2 e i due blocchi
di preparazione del §1.

**Dopo questa prova** Claude riporta gli esiti in `galleria-s20-base-nuova-120.md`. iPhone resta non provato.

## 1. I file che installiamo

| File | Che cos'è | Quando |
|---|---|---|
| `galleria_test_controllo_1.1.0.pbw` | la versione di oggi, con i permessi vecchi: è il termine di paragone | passo B1 |
| `galleria_test_1.2.0.pbw` | la versione nuova, con i permessi nuovi | passi C1a e C5b |
| `drawprobe.pbw`, la sonda dei tempi (versione 3) | piccola app (non una watchface) che misura quanto ci mette l'orologio a disegnare; prepara il Pebble Round 2 | passo D1, facoltativo |

I primi due sono in `~/galleria-gate/s20-2026-12-24/release/`, si chiamano **«Galleria Test»** e hanno un codice di identità loro (`78b2285a-2a77-4b5d-aad6-19d6a99e7626`). Per il
telefono e per l'orologio sono un'altra app: **la tua Galleria e il suo album non vengono toccati**. Fra loro invece hanno lo
stesso codice: la 1.2.0 di prova va sopra la 1.1.0 di prova come farebbe un aggiornamento. Anche la sonda ha un codice suo
(`26d8e850-75f6-418b-937c-ca545750e9f3`) e non tocca né Galleria né Galleria Test.

**Nella stessa cartella c'è `galleria_1.2.0_candidato.pbw`, che ha l'identità della Galleria vera: non si installa e non si copia sul
telefono.** Prima di B1, di C1a e della copia in Download Claude controlla i file con il blocco qui sotto: deve
comparire `78b2285a-…`, mai `6f2dd646-…`.

**Preparazione di Claude**, una volta sola. Il primo blocco scrive `env.sh`, che ogni comando delle tabelle ricarica: lì dentro sono definiti
`IP`, `REL` e `LOG`. Prima di eseguirlo si mette in `IP` l'indirizzo dettato.

```bash
mkdir -p ~/galleria-gate/s20-2026-12-24/android
cat > ~/galleria-gate/s20-2026-12-24/android/env.sh <<'EOF'
IP=192.168.0.42      # l'indirizzo IPv4 dettato dall'utente; se cambia, si corregge qui
REL=~/galleria-gate/s20-2026-12-24/release
LOG=~/galleria-gate/s20-2026-12-24/android
. ~/ProgettiClaude/Pebble/tools/pebble-env.sh
cd "$LOG"            # fuori dal progetto: un install senza file non trova niente da installare
registra() {         # registra SECONDI NOME.log COMANDO...   (da lanciare in background con lo strumento, mai con &)
  local s="$1" f="$LOG/$2"; shift 2
  chiudi                                                     # un solo collegamento per volta
  if [ -e "$f" ]; then mv "$f" "$f.$(date +%H%M%S)"; fi      # un log vecchio si conserva
  echo $$ > "$LOG/pid"
  exec timeout -s INT "$s" "$@" > "$f" 2>&1
}
installa() {         # installa SECONDI NOME.log FILE.pbw   (rifiuta l'identita' della Galleria vera)
  case "$(unzip -p "$3" appinfo.json)" in
    ''|*6f2dd646*) echo "FERMO: file mancante o con l'UUID della Galleria vera: $3"; return 1 ;;
  esac
  registra "$1" "$2" pebble install "$3" --phone "$IP" --logs
}
chiudi() {           # chiude il log aperto da registra o installa
  local p; p="$(cat "$LOG/pid" 2>/dev/null)"
  if [ -n "$p" ] && [ "$(ps -o comm= -p "$p")" = timeout ]; then kill -INT "$p"; sleep 2; else echo "nessun log aperto"; fi
}
EOF
```

```bash
. ~/galleria-gate/s20-2026-12-24/android/env.sh
sha256sum $REL/*.pbw                 # uguali a quelli scritti in galleria-s20-base-nuova-120.md §5; se lì mancano o sono diversi, fermarsi
sha256sum ~/galleria-gate/s20-2026-12-24/sonda/drawprobe/build/drawprobe.pbw   # solo per il passo D: uguale a quello scritto in §5.1 dello stesso documento (5439ac63…); se è diverso, il passo D non si fa
for f in $REL/galleria_test_*.pbw; do echo "$f"; unzip -p "$f" appinfo.json | grep -i uuid; done   # due volte 78b2285a-…, mai 6f2dd646-…
pebble ping --phone $IP              # atteso: Pong!   (mai --phone senza indirizzo: passerebbe da CloudPebble)
```

Regole dei log: `timeout -s INT` (mai senza `-s INT`; lo mette `registra`); l'uscita 124 (tempo scaduto) e la 130 (dopo `chiudi`) sono normali; un solo collegamento `pebble` per volta, quindi
prima di un comando nuovo si chiude il log precedente (`registra` e `installa` lo fanno da soli). **Per Claude**:

- i comandi con `registra` o `installa` si lanciano con l'esecuzione in background dello strumento, **mai con `&`** (con `&` il segnale INT viene ignorato e il
  log non si chiude); per chiuderli prima del tempo c'è `chiudi`, che manda INT al solo processo avviato da quel comando;
- nelle tabelle qui sotto `\|` è solo il modo di scrivere `|` dentro una tabella: nel comando va scritto `|`, altrimenti `grep` non trova nulla;
- ogni comando comincia ricaricando `env.sh`: le variabili non restano da un comando all'altro;
- se sull'orologio resta il riquadro «Ping», si toglie con Indietro prima di uno scatto.

**Riavviare una watchface** (serve più volte): pulsante **Select** → **Watchfaces** → scegli una watchface **di sistema** (per esempio
TicToc) → poi di nuovo Select → Watchfaces → quella da provare. I pulsanti Su e Giù non cambiano watchface.

**Durante B e C non scegliere mai la Galleria vera come watchface di passaggio**: nel log le sue righe sono uguali a quelle di Galleria
Test e i risultati si confonderebbero. Se dopo la rimozione (C5a) l'orologio mostra la Galleria vera, passa a TicToc prima di C5b.
Claude legge solo le righe scritte dopo il riavvio chiesto.

## 2. La prova

### A. Fotografia della situazione di partenza (≈ 8 minuti)

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **A1** versioni | App Pebble → Impostazioni → Telefono → Info: leggi «Versione app» | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; pebble ping --phone $IP -vvv 2>&1 \| grep -i watchversion` | `version_tag=v4.48.3`; app 2.0.0 o più recente | ☐ |
| **A2** da dove viene la tua Galleria | Apri la scheda di **Galleria** e leggi la riga **VERSIONE** | annota | Un numero, forse seguito da **«(installata manualmente)»** (sideloaded) **[mai visto]** | ☐ |
| **A3** album di partenza | Quando Claude lo dice, **riavvia la Galleria vera**, passando da TicToc (§1). Non aprire la pagina delle impostazioni | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; registra 180 a3.log pebble logs --phone $IP` **prima** del riavvio; poi `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'watch:\|storage: quota\|settings: \|pronto' $LOG/a3.log` | `storage: quota=1048576 album=1 schema=2 manifest=persist valid=N`: N = foto sull'orologio, lo stesso numero degli appunti (§0.1, punto 2). `settings: …` e `[album] pronto (telefono): N foto … settings crc 0x…`: servono in F2 | ☐ |

**Che cosa significa «(installata manualmente)».** L'app è arrivata dal computer e non dallo store. È probabile che sia il tuo
caso, perché a settembre l'abbiamo installata così. Funziona, ma **non si aggiorna più da sola dallo store**. Per tornarci l'app
chiede «Sostituire Galleria?», che cancella tutto: **oggi si risponde «Annulla»**. Se vorrai farlo, sarà un altro giorno e con le foto originali da parte.

**A che serve `schema=2`.** Dice che l'album è già nel formato attuale: potremo togliere il codice che convertiva quello di
settembre. Se esce `schema=1`, o la riga `manifest schema 1 -> 2 migrated`, Claude lo annota: non è un guasto.

### B. Controllo: la versione di oggi (≈ 12 minuti)

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **B1** installazione | Niente: aspetta che l'orologio passi a Galleria Test | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; installa 1500 b.log $REL/galleria_test_controllo_1.1.0.pbw` (il log resta acceso per tutto B) | `App install succeeded.`; sull'orologio una foto di esempio con l'ora. Installando dal computer l'app **non** fa domande | ☐ |
| **B2** pagina vuota | App Pebble → **Galleria Test** → Impostazioni. Controlla che ci siano titolo, «Le tue foto» e il pulsante «Aggiungi foto» | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep 'apro la pagina' $LOG/b.log` | La pagina si apre. `[config] apro la pagina (URL … car., stato …)`: circa **194.000** caratteri | ☐ |
| **B3a** cinque foto | «Aggiungi foto» → scegli → «Usa questa foto». Ripeti **una alla volta** fino a **5**. Non salvare ancora | niente | Nella pagina ci sono 5 foto | ☐ |
| **B3b** font e Salva | In «Aspetto dell'ora» lascia «Ora in alto, info sotto», cambia il **Font** e annota quale hai scelto. Poi tocca **Salva** e tieni aperta l'app Pebble | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'pagina chiusa\|payload\|sync: end\|fine:' $LOG/b.log` | L'orologio conta da 1/5 a 5/5 e l'ora prende il font scelto. Cinque righe `sync: end … c=0`; `[sync] fine:` con `"photosOk":5` | ☐ |
| **B4** pagina con le foto | Riapri le impostazioni: vedi 5 foto con la miniatura? Poi tocca «Chiudi» | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep 'apro la pagina' $LOG/b.log \| tail -1` | La pagina si apre anche così. **Annotare la lunghezza dell'URL**, più alta di B2. Su Android il massimo già aperto è 209.247, con 5 foto (19/09/2026) | ☐ |
| **B5** passi | Guarda la riga sotto l'ora (la riga delle informazioni) | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi; pebble screenshot --phone $IP --no-open $LOG/b5.png` | Si vede il numero dei passi (anche 0), non un trattino | ☐ |

Se la riga `apro la pagina` non compare, non è un guasto: l'app Pebble perde qualche riga di log quando sono tante. Conta quello che vedi.

**Se la pagina non si apre già qui**, la causa non sono i permessi nuovi: è probabile che sia la lunghezza della pagina. Si annota
con quante foto è successo e si va avanti: il passo C2 dice se la 1.2.0 si comporta allo stesso modo.

### C. La versione nuova (≈ 22 minuti)

**Nessuna domanda sui permessi.** Con le impostazioni di serie dell'app Pebble, questa versione riceve il permesso della salute **senza che
l'app chieda niente**: nella scheda risulta «Consentita automaticamente». Una domanda («Galleria Test vuole…») può comparire solo se è acceso l'interruttore del
§0.1, punto 10, e soprattutto in B, con la 1.1.0 di prova; con la 1.2.0 può non comparire nemmeno allora. Se compare, tocca «Consenti» e dillo a Claude,
che lo annota. Se non compare, non aspettarla e vai avanti. Non è un difetto.

**Prima parte: sopra la versione di controllo, come un aggiornamento.**

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **C1a** installazione sopra | Niente: aspetta che l'orologio torni a Galleria Test | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; installa 1500 c1.log $REL/galleria_test_1.2.0.pbw` (il log resta acceso fino a C4a) | `App install succeeded.`; nessuna domanda sul telefono | ☐ |
| **C1b** foto e impostazioni rimaste? | Quando Claude lo dice, **riavvia Galleria Test**, passando da TicToc (§1). Guarda foto, font e passi | dopo il riavvio `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'storage: quota\|settings: \|crc\|pronto' $LOG/c1.log`; per il confronto `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep 'settings crc' $LOG/b.log \| tail -1` | **Le 5 foto e il font ci sono ancora. Sotto l'ora si vede il numero dei passi, non «-».** Nel log: `valid=5`, `settings: persist …`, `photo: slot … crc ok`, nessun `MISMATCH`; `[album] pronto (telefono): 5 foto …` con lo stesso `settings crc 0x…` dell'ultima riga `[album] 5 foto …` di `b.log` (se in B quella riga manca, vale il font visto sull'orologio) | ☐ |
| **C1c** tutte le foto | Scuoti il polso più volte, finché le hai viste tutte e 5 | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep 'photo: slot' $LOG/c1.log` | Le foto cambiano e sono le tue; ogni riga dice `crc ok` | ☐ |
| **C2** pagina e foto nuova | Apri le impostazioni di Galleria Test, aggiungi la **sesta foto**, tocca **Salva** | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'apro la pagina\|pagina chiusa\|payload\|sync: end\|fine:' $LOG/c1.log` | La pagina si apre e si usa come in B. La foto arriva: una riga `sync: end … c=0`, `"photosOk":1`. I passi si vedono ancora | ☐ |
| **C3** scheda dei permessi | Scheda di Galleria Test → sezione **«Autorizzazioni»** (Permissions). Fai uno screenshot dal telefono | annota | **Una sola voce**: «Leggere i tuoi dati sulla salute», segnata «Consentita automaticamente». Accanto può esserci scritto anche «Non ancora usata» o «Usata …». Sotto la voce, il motivo in inglese: *To show today's steps on the watchface*. Se il titolo è invece «Autorizzazioni (app legacy)», sul telefono c'è ancora la versione 1.1.0: dillo a Claude **[mai visto]** | ☐ |
| **C4a** negare | Controlla che sull'orologio si vedano i passi. Resta nella sezione «Autorizzazioni» di C3: nella riga «Leggere i tuoi dati sulla salute» ci sono due pulsanti, **✕** (Nega) e **✓** (Consenti, già segnato ma sbiadito). Tocca la **✕**. Guarda l'orologio per **2 minuti** e aspetta che Claude dica «fatto» | prima `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi`; quando l'utente vede il cambio, o dopo 2 minuti, `. ~/galleria-gate/s20-2026-12-24/android/env.sh; pebble screenshot --phone $IP --no-open $LOG/c4_negato.png` | Al cambio di minuto i passi diventano **«-»**. Provato in emulatore, mai con un telefono vero. Se restano, si annota: non blocca | ☐ |
| **C4b** ridare | Nella stessa riga tocca la **✓** (Consenti). Guarda l'orologio per **2 minuti** | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; pebble screenshot --phone $IP --no-open $LOG/c4_ridato.png` | Al cambio di minuto il numero dei passi **torna**, senza riavviare. Se non torna, **blocca la release** | ☐ |

Se in C3 compaiono altre voci (internet, rete locale…), è un errore nostro: **ci si ferma** e Claude controlla il file.

**Seconda parte: da zero, come chi la installa per la prima volta.**

Qui il file si apre **dal telefono**: la finestra di installazione compare per le app prese dallo store o aperte dal telefono, non
per quelle mandate dal computer. Tieni l'orologio **collegato e vicino**: i dati sull'orologio si cancellano solo se riceve la rimozione.

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **C5a** rimozione | Controlla due volte di essere su **Galleria Test**, non su Galleria. Tocca il **cestino** in alto → «Rimuovere Galleria Test?» → «Rimuovi». Poi aspetta 30 secondi | niente | L'app non è più nell'elenco del telefono. Il messaggio «Galleria Test rimossa» **non basta**: compare anche se qualcosa è andato storto | ☐ |
| **C5a2** controllo sull'orologio | Sull'orologio premi Select → Watchfaces e controlla che **Galleria Test non sia più nell'elenco**. Se c'è ancora, non andare avanti e dillo. Poi scegli **TicToc** | niente | Galleria Test non c'è più; l'orologio mostra TicToc, non la Galleria vera | ☐ |
| **C5b** installazione | Nel gestore file, Download → tocca `galleria_test_1.2.0.pbw` → apri con **Pebble**. **Fermati alla finestra, senza toccare nulla**, e fai uno screenshot | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; registra 900 c5.log pebble logs --phone $IP` **prima** che tu apra il file | Finestra **«Installare Galleria Test?»** con «Consentite automaticamente (1)». Nessuna domanda a cui rispondere. La riga si può aprire e contiene la voce sulla salute, ma i pulsanti ✕ e ✓ non si toccano **[mai visto]** | ☐ |
| **C5c** conferma | Tocca **«Installa»** | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'storage: quota\|settings: \|pronto' $LOG/c5.log` | L'orologio passa a Galleria Test. Nessun'altra domanda | ☐ |
| **C5d** che cosa è rimasto? | Guarda l'orologio: foto tue o foto di esempio? Poi apri le impostazioni, conta le foto e tocca «Chiudi» | dallo stesso comando di C5c leggi `valid=` (orologio) e `pronto (telefono): N foto` (telefono); usa la tabella qui sotto | Tutto cancellato: foto di esempio, 0 foto nella pagina, font di fabbrica. `valid=0`, `settings: defaults`, `pronto (telefono): 0 foto` | ☐ |
| **C5e** una foto da zero | Apri le impostazioni, aggiungi una foto, tocca **Salva** | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'sync: end\|fine:' $LOG/c5.log`; alla fine `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi` | La foto arriva sull'orologio e **si vede il numero dei passi**, non «-» | ☐ |

Risultato di C5d, da segnare (è la risposta a una vecchia domanda, D158: che cosa cancella «rimuovi e reinstalla»):

| Foto sull'orologio (`valid=`) | Foto sul telefono (`pronto`) | Significa | Segna |
|---|---|---|---|
| 0 | 0 | cancellato tutto, come atteso dal codice | ☐ |
| 0, poi tornano da sole | 6 | cancellate solo sull'orologio; il telefono le rimanda | ☐ |
| 6 | 0 | cancellate solo sul telefono; nella pagina sono «solo sull'orologio» | ☐ |
| 6 | 6 | non è stato cancellato nulla | ☐ |

**Se il file non si apre con Pebble**: Impostazioni → Telefono → Debug → «Mostra opzioni di debug», acceso; nella schermata delle
app compare in alto un'icona per caricare un file (Sideload App) **[mai visto]**. A fine prova rispegni l'opzione. Se non va
nemmeno così, Claude installa dal computer come in C1a (log `c5.log`): la finestra resta «non vista» e non blocca nulla.

### D. Sonda dei tempi (≈ 5 minuti, facoltativa)

La sonda parte da sola. Prima c'è scritto **«drawprobe: misuro»** su grigio (all'avvio, per un attimo, su nero) per circa 5 secondi; poi per circa
10 secondi si vedono solo dei quadretti colorati senza scritta, a volte solo nella parte alta dello schermo: sta ancora misurando. Quando ha finito
compare **«drawprobe: fine»** sopra i quadretti. Se compare **«drawprobe: INCOMPLETA»** o **«drawprobe: ERRORE»**, dillo a Claude: di solito basta
premere Select; se Select non fa niente, premi Indietro e riapri «drawprobe» dal menu delle app dell'orologio. In emulatore un giro dura circa 15 secondi; sull'orologio può durare di più. **Select** rifà il giro, **Indietro** esce.
Il log si aggancia solo dopo l'installazione, quindi del primo giro possono mancare le prime righe: non è un errore, si annota quello che c'è.

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **D1** installazione | Orologio fermo sul tavolo, vicino al telefono. Aspetta la scritta **«drawprobe: fine»** (circa 15-30 secondi) | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; installa 900 d.log ~/galleria-gate/s20-2026-12-24/sonda/drawprobe/build/drawprobe.pbw` | `App install succeeded.`; sull'orologio la scritta «drawprobe: fine» | ☐ |
| **D2** misure | In tutto **tre giri**: quello dell'installazione e due con Select. Quando Claude lo dice, premi **Select una volta**: la scritta diventa «drawprobe: misuro» e alla fine torna «drawprobe: fine». Non toccare altro finché Claude non dice che il giro è finito. Poi lo stesso **una seconda volta** | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E -e 'drawprobe:' -e 'Select:' -e 'orologio' -e 'misur' -e 'controllo' -e 'FINE' -e 'ERRORE' -e 'NULL' -e 'saltat' -e 'fuori misura' $LOG/d.log` dopo ogni giro; alla fine `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi` | Per ogni giro (con Select, dopo la riga `Select: rifaccio le misure`): una riga `orologio: sec a ms=…, a capo con sec=…, letture=… in … ms`; sei righe `misura <modo> <intero\|fascia>: reps=… tot=… ms x100=… sk=… heap=…`; tre righe `controllo <modo>: pixel=45600 diversi=0 alfa=0`; per ultima `FINE: reps intero=50 fascia=100 righe fascia=106 saltati=0`. Nessuna riga con `ERRORE` | ☐ |
| **D3** via la sonda | Premi **Indietro** sull'orologio. Poi app Pebble → scheda di **drawprobe** → cestino → «Rimuovi». **Rileggi il nome prima di confermare** | niente | «drawprobe» non è più nell'elenco delle app, né sul telefono né sull'orologio | ☐ |

**Che cosa si legge.** Interessano i tempi sul Time 2 vero: `x100` è il tempo in millisecondi per 100 disegni. In emulatore
i tempi non valgono. La riga `fmt3: …` esce solo alla prima partenza: se manca dal log non è un problema.
Un giro vale solo se finisce con `FINE … saltati=0`, se le tre righe `controllo` dicono `diversi=0 alfa=0`, se i `tot=` sono maggiori di 0 e se non c'è
nessuna riga `ERRORE`. La scritta «fine» sull'orologio da sola non basta: non dice se un controllo ha trovato pixel sbagliati, quindi il giro si giudica dal log.
Il log non mostra se una riga è un avviso o un errore: per questo si cercano le parole.

**`orologio` e `sk`.** La riga `orologio` dice se i secondi dell'orologio scattano insieme ai millisecondi. Si annota sempre: serve anche a Galleria,
che calcola le sue durate con tutti e due.

- `a capo con sec=1` e `sec a ms` vicino a 0: scattano insieme (in emulatore con PebbleOS 4.48.3 è così). `sk` deve essere 0; ogni altro valore invalida la misura.
- `a capo con sec=0`: sono sfasati, e `sec a ms` dice di quanto (in emulatore con PebbleOS 4.44.3 è così). `sk` può valere 0, 1000 o -1000; un altro valore invalida la misura.

Se la riga `orologio` finisce con `in` un numero sotto 1100, i millisecondi dell'orologio non avanzano bene e i tempi di quel giro non valgono.

I `tot=` assurdi della prima versione della sonda (intorno a 4294966000) non devono più comparire: se ne compare uno, si annota.

Se per più di un minuto restano i quadretti senza scritta, Claude cerca `ERRORE` nel log (un errore raro si vede solo lì) e ti dice di premere Select.
Se la sonda si blocca: tieni premuto Indietro per uscire, poi si fa D3. Non ha effetti sulla 1.2.0.

### E. Lo store, dal tuo computer (≈ 8 minuti, si può fare anche un altro giorno)

Entra nella dashboard: <https://appstore-api.repebble.com/dashboard> → **Galleria** (quella vera).

| Passo | Tu | Che cosa ci aspettiamo | Esito |
|---|---|---|---|
| **E1** batteria | Apri «Edit Listing» e cerca la sezione **«Battery Impact»**. È di sola lettura | Può **non esserci**: compare quando almeno 15 Pebble Time 2 mostrano Galleria per 6 o più ore al giorno. Annota «non c'è», oppure il numero di orologi | ☐ |
| **E2** statistiche | Sul telefono: Impostazioni → Telefono → **Diagnostica** → «Invia statistiche orologio» | Acceso (lo è di serie). Così anche il tuo orologio conta | ☐ |
| **E3** salva i vecchi | Nella sezione degli screenshot del **Pebble 2 Duo (flint)** salva sul computer i **3 screenshot online**, prima di toccarli | 3 file da parte: si può sempre tornare indietro | ☐ |
| **E4** scarica i nuovi | Da <https://github.com/Rediro-MC/galleria-da-polso/tree/main/apps/galleria/store> scarica `flint_screenshot_1.png`, `_2.png`, `_3.png` | Onda, Terra, gabbiano; ciascuno 144×168 | ☐ |
| **E5a** fai posto | Togli **uno** dei 3 vecchi | Restano 2 vecchi. Il massimo è 5 per tipo di orologio: 2 vecchi + 3 nuovi ci stanno, 3 + 3 no | ☐ |
| **E5b** carica | Carica i **3 nuovi** e guardali | 2 vecchi + 3 nuovi | ☐ |
| **E5c** finisci | Togli gli altri **2 vecchi**, poi salva | Restano solo i 3 nuovi | ☐ |
| **E6** controllo | Riapri la pagina pubblica: <https://apps.repebble.com/cdf80cc3bf6745b1a310e4c8> | 3 screenshot nuovi per il 2 Duo; i 5 del Time 2 come prima. L'aggiornamento può tardare una decina di minuti | ☐ |

Nella dashboard **non toccare altro**: niente «Mark Draft», niente release nuove. Le schermate non le abbiamo mai viste con
l'accesso: se i pulsanti hanno nomi diversi, chiedi prima di premere.

## 3. Alla fine: rimettere tutto com'era (≈ 8 minuti)

| Passo | Tu | Claude | Che cosa ci aspettiamo | Esito |
|---|---|---|---|---|
| **F1** via l'app di prova | Scheda di **Galleria Test** → cestino → «Rimuovi» (la sonda si toglie in D3). **Rileggi il nome prima di confermare** | niente | Dopo 30 secondi Galleria Test non è più nell'elenco del telefono né in Select → Watchfaces | ☐ |
| **F2** la tua Galleria | Quando Claude lo dice, **riavvia la Galleria vera**, passando da TicToc (§1). Guarda foto, font e disposizione | `. ~/galleria-gate/s20-2026-12-24/android/env.sh; registra 180 f2.log pebble logs --phone $IP` **prima** del riavvio; poi `. ~/galleria-gate/s20-2026-12-24/android/env.sh; grep -E 'storage: quota\|settings: \|pronto' $LOG/a3.log $LOG/f2.log` | Stessi `valid=`, `settings:` e `pronto (telefono)` di A3; foto e aspetto come prima, uguali anche agli appunti del §0.1 | ☐ |
| **F3** collegamento | Spegni «Connessione sviluppatore» e «Usa connessione sviluppatore via LAN» | prima `. ~/galleria-gate/s20-2026-12-24/android/env.sh; chiudi` | I due interruttori sono spenti | ☐ |
| **F4** dati mobili | Riaccendi i dati mobili | conserva la cartella `~/galleria-gate/s20-2026-12-24/android` | Il telefono è come prima | ☐ |
| **F5** file | Cancella `galleria_test_1.2.0.pbw` da Download | niente | Il file non c'è più | ☐ |

## 4. Esiti e decisione

| Passo | Esito (✅ / ❌ / non fatto) | Numeri e note |
|---|---|---|
| §0.1, punti 2 e 6: Galleria vera prima e dopo l'aggiornamento | | foto: — font: — disposizione: — uguali dopo: sì / no |
| A1 versioni | | PebbleOS: — app Pebble: — telefono e Android: |
| A2 Galleria vera | | versione: — installata manualmente: sì / no |
| A3 album di partenza | | schema= — valid= |
| B2 pagina vuota, 1.1.0 | | URL: car. |
| B3a–B4 pagina con 5 foto, 1.1.0 | | URL: car. — foto arrivate: /5 |
| B5 passi, 1.1.0 | | |
| C1a–C1c aggiornamento | | valid= — crc impostazioni uguale: sì / no — font rimasto: sì / no — passi: sì / no |
| C2 pagina, foto e Salva, 1.2.0 | | URL: car. |
| C3 permessi | | voci: — motivo visto: sì / no |
| C4a negare | | «-» dopo: min |
| C4b ridare | | tornati dopo: min |
| C5a–C5a2 rimozione | | sparita anche dall'orologio: sì / no |
| C5b–C5c finestra di installazione | | «Consentite automaticamente (1)»: sì / no |
| C5d che cosa è stato cancellato | | orologio: — telefono: |
| C5e foto e passi da zero | | |
| D1–D3 sonda | | x100 dei tre giri: base intero: / / — base fascia: / / — strip intero: / / — strip fascia: / / — fb intero: / / — fb fascia: / / — orologio: sec a ms= , a capo con sec= — sk diversi da 0: — saltati: / / |
| E1 Battery Impact | | sezione: sì / no — orologi: |
| E3–E6 screenshot del 2 Duo | | |
| F2 Galleria vera come prima | | |

> → **24/12/2026 notte (S20)**: per la 1.2.0 è andata diversamente. È uscita **senza** questa prova, per decisione dell'utente (D204), con la descrizione senza la
> frase «Photo upload tested on Android.» (variante B, D197). I criteri qui sotto restano la regola per le release future.

**Blocca la release 1.2.0** (anche uno solo):

- la pagina **non si apre o non salva** con la 1.2.0 di prova (C2 o C5e);
- i **passi spariscono** senza che tu abbia negato il permesso (C1b, C2, C5e), o non tornano dopo averlo ridato (C4b);
- **foto o impostazioni perse** installando la 1.2.0 sopra la 1.1.0 (C1b, C1c);
- nella scheda dei permessi c'è **qualcosa oltre alla salute** (C3);
- a fine prova la **Galleria vera è diversa da prima** (F2 diverso da A3).

**Se la prova fallisce per uno di questi motivi la 1.2.0 non esce**, con nessuna variante della descrizione dello store (D197, D198). Se la prova
riesce, la descrizione può dire «Photo upload tested on Android.». La variante senza quella frase serve solo se decidi
esplicitamente di uscire **senza fare** la prova: non è un rimedio per una prova fallita.

Se la pagina non si apre **neppure con la 1.1.0** (B), il difetto c'è già oggi e non viene dai permessi: la release aspetta lo stesso e
si anticipa la compressione della pagina (piano, passo 4.6). Se fallisce **solo la 1.2.0**, la causa sono i permessi.

**Non blocca la release**, si annota e basta:

- finestra o scheda dei permessi con parole o posizione diverse da quelle scritte qui, o finestra non vista (C3, C5b);
- negare la salute non cambia i passi (C4a): il permesso resta dichiarato bene, ma va capito prima di scriverlo nei testi;
- «rimuovi e reinstalla» cancella più o meno del previsto (C5d); cambia soltanto il testo dell'Aiuto;
- la tua Galleria risulta «installata manualmente» (A2), o `schema` diverso da 2 (A3);
- domanda sul permesso comparsa perché l'interruttore del §0.1, punto 10, è acceso;
- sonda non fatta o con giri non validi (D1–D3); sezione «Battery Impact» assente (E1); screenshot rimandati (E3–E6);
- righe di log mancanti, se a schermo si vede il risultato giusto.

**Se un passo fallisce a metà**:

1. Fermati, fai uno screenshot e non rimuovere nulla. Claude chiude il log e lo conserva.
2. Se è caduto il collegamento, si riprende dallo stesso passo (§0.2).
3. Altrimenti si rifà **una volta sola** da uno stato pulito: rimuovi Galleria Test (come in C5a e C5a2), Claude reinstalla la 1.1.0 di prova (B1),
   si rimettono le foto e il font (B3a, B3b) e si riprende da C1a fino al passo fallito.
4. Se fallisce anche la seconda volta, vale come fallito. Se riesce, si annotano tutti e due gli esiti e decide Claude con te.
5. In ogni caso si chiude con il §3 (da F1 a F5): la Galleria vera non dipende da queste prove.

**F2 diverso da A3**: ci si ferma e si capisce perché prima di qualunque release, anche se la prova usa un'app separata.

**Dopo la prova**: Claude riporta gli esiti in `galleria-s20-base-nuova-120.md` §5. Un esito buono non pubblica nulla: la 1.2.0
esce solo quando lo chiedi tu, dopo commit, push e CI verde (D203). Se nel frattempo cambia un sorgente, si rifanno il file e la prova.

> → **24/12/2026 notte (S20)**: la 1.2.0 è già uscita, su richiesta dell'utente e prima della prova (D204). La regola qui sopra resta per le release future.
> La prova con l'app dello store è stata fatta il 25/12/2026: esiti in `galleria-s20-base-nuova-120.md` §5.9. La descrizione online resta la variante B: rimettere
> «Photo upload tested on Android.» è una modifica pubblica e si fa solo su richiesta dell'utente.
