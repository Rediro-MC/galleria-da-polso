#!/usr/bin/env bash
# gate_round.sh <etichetta> [passo...]      passi: R1 RL R2 R3 R4 R5 T0 ... T6 T8 R6 T7 (nessuno = tutti, in quest'ordine); a parte RB, P1 ... P5, D0 ... D8
#
# Collaudo di Galleria sul Pebble Round 2 (piattaforma `gabbro`, 260x260 rotondo) in emulatore (S21, specifica
# docs/design/galleria-s21-round2.md §8.2). Istruzioni: README.md qui accanto. Un passo per volta va bene: chi ha bisogno
# dell'album di un altro passo se lo rifa'.
#   R1  demo nelle tre disposizioni, 12 e 24 ore, Quick View aperta e chiusa: gate_core.sh (builds default redo) su gabbro; poi
#       soglie di heap del primo render, scatto dopo la Quick View uguale a prima, foto sotto il riquadro (righe 220-259)
#   RL  aspetto dell'ora foto per foto: il passo looks di gate_core.sh su gabbro. Non e' nella specifica: serve perche' le due
#       soglie «Ora grande» dopo un'altra disposizione si misurano solo li'
#   R2  build di prova GALLERIA_DEBUG_ROUND=1 nelle tre disposizioni, due demo ciascuna: ogni riga `rnd:` contro gli attesi
#       calcolati in Python dal file raw6r (round_parse.py), e cosi' ogni riga `luma(` (il colore dell'ora); con =2 (guasto voluto) l'allarme deve suonare
#   R3  sync a freddo di 12 foto sintetiche dal dev server
#   R4  4 foto sostituite: solo quelle ripartono, e nei tempi si vede la compattazione del file persist
#   R5  pebble kill senza wipe, dev server spento: 12 foto dal file, stesso scatto; poi la build di prova, 12 scosse: 12 CRC
#       e 12 disegni giusti, heap costante
#   R6  R2 sul firmware di una release piu' nuova (fw_release.sh), poi le prove di T8. Senza immagini il passo si SALTA, e l'esito
#       lo dice; se pero' R6 o la cartella (GATE_FW_IMG) sono chiesti per nome, e' un problema
#   T0-T8  l'ORA dentro il cerchio (S22, docs/design/galleria-s22-round2-ora.md §8.2), build GALLERIA_DEBUG_GEOM e _INK, foto a tinta
#       unita, un aspetto diverso per foto: a ogni disegno inchiostro ad almeno 6 px dal bordo, posizioni uguali a quelle del
#       programma host (lo stesso C su PC), scatti ricontrollati in Python. T0 guasto voluto; T1 3 disposizioni x 6 font, stili 3D,
#       24 h con e senza zero, 12 h, Quick View; T2 gli altri stili; T3 sei lingue con date lunghe e passi a cinque cifre; T4
#       batteria e Bluetooth; T5 contatore di sync; T6 testo grande; T8 foto demo (per R6); T7, per ultimo, i fogli di scatti da guardare
#   RB  robustezza (build GALLERIA_DEBUG_CHK, D253): una creazione per volta negata, su gabbro, emery e flint. E' l'unico passo che
#       tocca tutte e tre le piattaforme e gira SOLO se scritto nel comando
#   P1-P5  la PAGINA vera (S23, docs/design/galleria-s23-round2-pagina.md §10.2): Firefox senza finestra, dev server in relay.
#       P1 una foto, byte per byte dalla pagina ai pixel dell'orologio; P2 una PNG 260x260 = photo_prep.py; P3 foto con aspetto
#       proprio, poi tolto; P5 12 foto in quattro Salva; P4 con l'album pieno (quello di P5, se c'e'): una sostituita nel suo slot
#       e una tolta
#   D0-D8  un telefono, due orologi (Time 2 e Round 2): il localStorage passa da una piattaforma all'altra. D0 la 1.2.0 congelata
#       con 3 foto; D1 il Round 2 ne aggiunge una; D2 di nuovo il Time 2; D3 dal Round 2 si toglie una foto del Time 2; D4 il Time 2
#       la perde; D5 ritorno alla 1.2.0; D6 di nuovo avanti, e il Time 2 aggiunge due foto: una va nello slot 3, dove il Round 2 ha
#       ancora la sua tonda; D7 con il Round 2 si toglie la foto 3 del Time 2 (la tonda resta), poi la tonda; D8 il Time 2 perde
#       la 3 e basta. Vanno insieme e in ordine: ognuno parte da dove finisce quello prima
#       P e D girano SOLO se scritti nel comando. Vogliono Firefox e geckodriver; i D anche il .pbw congelato (GATE_OLD_PBW)
# Variabili: GATE_ROOT, GATE_EPOCH, GATE_SETTLE, GATE_GRACE come gli altri script (GATE_PLATS non conta: qui e' sempre gabbro);
#   GATE_FW_IMG    cartella con le due immagini sdkshell_qemu_gabbro_* di R6
#   GATE_FORMATS   formati del dev server in R3-R5 (di serie raw6,raw1,raw6r: album con tre formati per foto; oppure raw6r)
#   GATE_INK_MIN   margine minimo dal bordo nei passi T (di serie 6 px)
#   GATE_GEO_HOST  no = niente confronto con il programma host, e l'esito lo dice; oppure il percorso di un programma gia' costruito
#   GATE_PIENO=1   matrice piena in T1 (Quick View e zero iniziale in ogni stato, anche per il gruppo c)
#   GATE_OLD_PBW   D0 e D5: il .pbw della 1.2.0, di serie quello congelato (come F11 di gate_flows.sh)
#   GATE_ROBUST_PLATS, GATE_ROBUST_IO   RB: piattaforme (di serie "gabbro emery flint") e chiamate di I/O da negare (di serie nessuna)
# Uscite in $GATE_ROOT/<etichetta>/round/: round.log (tutto, comandi compresi), logs/, shots/, pbw/, foglio_*.png, SUMMARY.txt; R1 e RL scrivono
# in piu' in <etichetta>/ (gate.log, shots/, logs/, build/) come gate_core.sh. Copia dei sorgenti: work/<etichetta>/apps, una
# volta per etichetta: dopo un cambio dei sorgenti serve un'etichetta nuova.
# Esito: ultima riga «ESITO: N problemi»; uscita 0 solo con N = 0 (1 = problemi, 2 = non si puo' partire, 130 = interrotto).
# Emulatore ESCLUSIVO, fa `pebble wipe`. `pebble kill` chiude TUTTI gli emulatori del tool: per non chiudere quelli di un
# altro, se all'avvio ce n'e' uno acceso lo script si ferma subito.
#
# Le primitive (shot, run_install, follow, dev_start, ...) sono quelle di gate_flows.sh, caricato con il punto: valgono le
# insidie scritte la' in testa. In piu': la fascia si controlla solo se il minuto cambia DENTRO la stessa ora (in «Ora
# grande» un cambio d'ora ridisegna tutto).
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -ge 1 ] || { sed -n '2s/^# //p' "${BASH_SOURCE[0]}"; exit 2; }
LABEL=$1; shift
PASSI=("$@"); [ ${#PASSI[@]} -gt 0 ] && PERNOME=1 || { PERNOME=0; PASSI=(R1 RL R2 R3 R4 R5 T0 T1 T2 T3 T4 T5 T6 T8 R6 T7); }     # PERNOME: passi chiesti per nome
for s in "${PASSI[@]}"; do
  case $s in R[1-6]|RL|T[0-8]|RB|P[1-5]|D[0-8]) ;; *) echo "gate_round.sh: passo sconosciuto: $s (R1 RL R2 R3 R4 R5 T0 ... T8 R6 RB P1 ... P5 D0 ... D8)"; exit 2 ;; esac
done
export GATE_PLATS=gabbro
root="${GATE_ROOT:-$HOME/galleria-gate/gate}"
[ -d "$root/$LABEL/flows" ] && avevaflows=1 || avevaflows=0
. "$HERE/gate_flows.sh" "$LABEL"         # si ferma qui (2) se gabbro non e' fra le targetPlatforms di Galleria
trap - INT TERM                          # la sua uscita pulita fa `pebble kill`: qui si parte solo dopo i controlli in fondo

# le uscite di questo script stanno in round/, non in flows/; la cartella vuota appena creata si toglie
if [ "$avevaflows" = 0 ]; then
  rm -f "$F/state.txt" "$F/.run_start"; rmdir "$SH" "$LG" "$F/summary.d" "$F/devwork" "$F" 2>/dev/null
fi
OUT="$G/$L"; F="$OUT/round"; SH="$F/shots"; LG="$F/logs"; STATE="$F/state.txt"; STARTED="$F/.run_start"
mkdir -p "$SH" "$LG" "$F/pbw" "$F/summary.d" "$F/devwork"
echo "run=$RUN_ID" > "$STATE"; touch "$STARTED"
RPARSE="$HERE/round_parse.py"; LPARSE="$HERE/looks_parse.py"
FOTO_APP="$APP/resources/photos"
DEMO=("$FOTO_APP/demo_1.raw6r" "$FOTO_APP/demo_2.raw6r")     # GALLERIA_DEMO_INDEX 0 e 1
FMTS="${GATE_FORMATS:-raw6,raw1,raw6r}"
FWPORT=13120                             # quella di serie di fw_release.sh per gabbro
PROBLEMS=0; SALTATI=""; COREPID=""; FWNAME=""; PBWOUT=""; MIN=0
ESTRAI="$HERE/estrai_save.py"
PALBUM=""; DFATTO=""                     # album di 12 foto fatto da P5; ultimo passo D arrivato in fondo: valgono finche' nessuno azzera
TGT=(--emulator gabbro)                  # destinazione dei comandi pebble; in R6 --qemu localhost:<porta>

say() { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$F/round.log"; }
problema() { PROBLEMS=$((PROBLEMS + 1)); say "    PROBLEMA $*"; }
# giudica <round_parse.py|looks_parse.py> <argomenti>: un criterio per riga in round.log
giudica() {
  local rc
  python3 "$@" 2>&1 | sed 's/^/    /' | tee -a "$F/round.log"; rc=${PIPESTATUS[0]}
  [ "$rc" = 0 ] || problema "CRITERI NON RISPETTATI: $(basename "$1") $2"
  return "$rc"
}
# attendi <secondi> <comando...>: ogni mezzo secondo finche' riesce
attendi() { local n=$(( $1 * 2 )); shift; while [ $n -gt 0 ]; do "$@" && return 0; sleep 0.5; n=$((n - 1)); done; return 1; }
write_summary() {
  local f now=()
  for f in "$F/summary.d/"*.txt; do [ -f "$f" ] && [ "$f" -nt "$STARTED" ] && now+=("$f"); done
  { echo "# gate_round label=$L tool=$TOOLVER sdk=$SDKV pypkjs=$PYPKJS"; [ ${#now[@]} = 0 ] || LC_ALL=C sort "${now[@]}"; } > "$F/SUMMARY.txt"
}
azzera() { emu_reset; TGIORNO=""; PALBUM=""; DFATTO=""; st_set album ""; TGT=(--emulator gabbro); }
# emulatori accesi: i nomi delle piattaforme (di chiunque siano)
accesi() { python3 - <<'EOF'
import json, os
try:
    d = json.load(open('/tmp/pb-emulator.json'))
except (OSError, ValueError):
    d = {}
for p in sorted(d):
    for v in d[p].values():
        try:
            os.kill(v['qemu']['pid'], 0)
            print(p)
            break
        except (OSError, KeyError, TypeError):
            pass
EOF
}

# spia_pfs: quante pagine libere restano nel filesystem dell'orologio finto. L'emulatore non riusa lo spazio dei file cancellati:
# a furia di sync e installazioni si riempie, e le scritture rispondono NO_SPACE (README.md). Con fw_release.sh (R6) la flash e' un'altra: si salta
spia_pfs() {
  local fl; fl="$(emu_datadir gabbro)/qemu_spi_flash.bin"
  [ "${TGT[0]}" = --emulator ] || return 0
  [ -f "$fl" ] || { say "    --  filesystem dell'emulatore non controllato: manca $fl"; return 0; }
  giudica "$RPARSE" pfs "$fl"
}

# ---------------------------------------------------------------- build e log
# fai_pbw <tag> <define...>: build nella copia; PBWOUT = il .pbw messo da parte in round/pbw/
fai_pbw() {
  local tag=$1 pbw; shift
  PBWOUT="$F/pbw/galleria_$tag.pbw"
  [ "$PBWOUT" -nt "$STARTED" ] && return 0
  rm -f "$APP"/build/*.pbw
  XLOG="$LG/build_$tag.log" x inapp env GALLERIA_DEFINES="$*" pebble build || { problema "BUILD FALLITA [$tag] (logs/build_$tag.log)"; return 1; }
  pbw=$(ls "$APP"/build/*.pbw 2>/dev/null | head -1)
  [ -n "$pbw" ] && cp "$pbw" "$PBWOUT" || { problema "nessun .pbw dopo la build [$tag]"; return 1; }
}
primo_disegno() { grep -q 'heap after first render' "$1" 2>/dev/null; }
# apri <log> <pbw> <opzioni di destinazione...>: installa con i log accesi finche' non si chiama logs_stop, e aspetta il primo disegno
apri() {
  local log=$1 pbw=$2 try; shift 2
  for try in 1 2; do
    rm -f "$log.times"
    say "\$ (bg) pebble install ${pbw#"$F"/} $* --logs > ${log#"$F"/}"
    ( cd "$APP" && exec timeout -s INT 900 python3 "$SIGDFL" pebble install "$pbw" "$@" --logs ) > "$log" 2>&1 &
    LOGPID=$!
    follow "$log" 150 primo_disegno && return 0
    logs_stop; cp "$log" "$log.try$try"
    say "    primo disegno non visto (tentativo $try)"
  done
  problema "l'app non e' partita (${log#"$F"/})"
  return 1
}
minuto() { MIN=$(( MIN % 20 + 1 )); x pebble emu-set-time $(( EPOCH + 60 * MIN )) "${TGT[@]}"; }    # 10:09 ... 10:28: stessa ora, stessa foto
# la foto a video ha avuto il suo controllo della fascia: un `rnd: fb B` dopo l'ultimo `rnd: res`
fascia_vista() { awk '/ rnd: res /{v=0} / rnd: fb B /{v=1} END{exit !v}' "$1"; }
fascia() {
  local i
  for i in 1 2 3 4; do
    fascia_vista "$1" && return 0
    minuto; attendi 6 fascia_vista "$1" && return 0
  done
  problema "FASCIA MAI RIDISEGNATA (${1#"$F"/})"; return 1
}
piu_di() { [ "$(grep -c "$2" "$3")" -gt "$1" ]; }
scossa() {
  local n; n=$(grep -c 'rot(shake)' "$1")
  x pebble emu-tap --direction x+ "${TGT[@]}"
  if attendi 10 piu_di "$n" 'rot(shake)' "$1"; then sleep 1; return 0; fi
  problema "SCOSSA SENZA EFFETTO (${1#"$F"/}, dopo $n)"; return 1
}

# quickview <log> on|off: vuole una riga `heap qv:` in piu' (did_change; serve la build con GALLERIA_DEBUG_HEAP=1). Nella
# disposizione 0 la fascia e' la stessa con e senza Quick View: senza questa riga non si saprebbe se il comando ha avuto effetto
quickview() {
  local n; n=$(grep -c ' heap qv: ' "$1")
  x pebble emu-set-timeline-quick-view "$2" "${TGT[@]}" || { problema "COMANDO FALLITO: Quick View $2 (${1#"$F"/})"; return 1; }
  if attendi 10 piu_di "$n" ' heap qv: ' "$1"; then sleep 2; return 0; fi
  problema "QUICK VIEW SENZA EFFETTO: $2 (${1#"$F"/})"; return 1
}

# ---------------------------------------------------------------- R1 e RL: gate_core.sh su gabbro
# core <passi...>: in background con wait, cosi' un kill di questo script passa subito a gate_core.sh
core() {
  local out rc es; out="$LG/gate_core_$1.out"
  say "\$ GATE_PLATS=gabbro GATE_REDO='${GATE_REDO:-}' gate_core.sh $L $* > ${out#"$F"/}   (dettagli in <etichetta>/gate.log)"
  "$HERE/gate_core.sh" "$L" "$@" > "$out" 2>&1 &
  COREPID=$!; wait "$COREPID"; rc=$?; COREPID=""
  es=$(grep -oE 'ESITO: [0-9]+ problemi' "$out" | tail -1)
  say "    gate_core.sh: rc=$rc, ${es:-senza riga ESITO}"
  [ "$rc" = 0 ] && return 0
  grep -E 'ERRORE|FALLIT|NON (CONFERMATO|VERIFICATO|RIUSCITO|RISPETTAT)|APP FAULT|SCATTO DIVERSO|RIFERIMENTO MANCANTE|SENZA EFFETTO|^ +KO ' "$out" \
    | head -20 | sed 's/^/    /' | tee -a "$F/round.log"
  problema "gate_core.sh $*: ${es:-interrotto}"
  return 1
}
step_R1() {
  local v rc=0 a b heap
  GATE_REDO="d1:gabbro d0:gabbro b_anton:gabbro l2_anton:gabbro b_francois_s2:gabbro" core builds default redo || rc=1
  pebble kill >/dev/null 2>&1
  # b_francois_s2 e' fra le varianti perche' e' il caso peggiore di «Ora grande»: senza, looks_parse.py non da' per provata la soglia
  giudica "$LPARSE" soglie "$OUT" --vuole statico,primo gabbro || rc=1
  for v in d1 b_anton l2_anton; do
    a="$OUT/shots/v_${v}_gabbro.png"; b="$OUT/shots/${v}_gabbro_qvoff.png"
    if pixeq "$a" "$b"; then say "    ok  $v: a Quick View chiusa lo scatto torna quello di prima"
    else rc=1; problema "$v: a Quick View chiusa lo scatto e' diverso: $(pxdiff "$a" "$b")"; fi
    # sotto il riquadro (righe 161-219) la foto si vede ancora: con DEMO_INDEX=1 e' demo_2, in tutte e tre le disposizioni
    giudica "$RPARSE" scatto "${DEMO[1]}" "$OUT/shots/${v}_gabbro_qv.png" 220 259 || rc=1
  done
  # «Ora in alto»: fascia 47-148; sopra e sotto c'e' solo la foto
  for v in "1 0 46" "1 149 259" "0 0 46" "0 149 259"; do
    read -r v a b <<< "$v"
    giudica "$RPARSE" scatto "${DEMO[$v]}" "$OUT/shots/v_d${v}_gabbro.png" "$a" "$b" || rc=1
  done
  heap=$(for v in default v_d1 v_d0 v_l2_anton v_b_anton v_b_francois_s2; do
    echo "$v=$(sed -nE 's/.*heap after first render: used=[0-9]+ free=([0-9]+).*/\1/p' "$OUT/logs/${v}_gabbro.log" 2>/dev/null | head -1)"; done | paste -sd' ' -)
  say "    DA GUARDARE A OCCHIO (12 ore, nessun criterio automatico): <etichetta>/shots/{d1,b_anton,l2_anton}_gabbro_12h.png"
  sum_line R1 "$(okko $rc)" "heap: $heap"
}
step_RL() {
  local v manca="" rc=0
  # gli scatti delle varianti sono l'oracolo del passo looks: quelli che questa etichetta non ha si fanno prima
  for v in d0 b_anton l2_leco b_francois_s2; do
    [ -f "$OUT/shots/v_${v}_gabbro.png" ] && [ -f "$OUT/logs/v_${v}_gabbro.log" ] || manca="$manca $v:gabbro"
  done
  if [ -n "$manca" ]; then GATE_REDO="${manca# }" core redo || rc=1; fi
  core looks || rc=1
  grep -E 'soglia gabbro|heap gabbro' "$LG/gate_core_looks.out" | sed 's/^/    /' | tee -a "$F/round.log"
  sum_line RL "$(okko $rc)" "$(grep -E 'soglia gabbro «Ora grande»' "$LG/gate_core_looks.out" | grep -oE '[0-9]+ B: [0-9]+ B' | paste -sd';' -)"
}

# ---------------------------------------------------------------- R2 e R6: build di prova
# prova <passo> <disposizione 0|1|2 | guasto> <opzioni d'installazione...>: due demo, fascia, Quick View; poi il giudizio sul log
prova() {
  local id=$1 l=$2 tag log rc=0 cold=0 i fasce; shift 2
  tag=${id,,}_$l; log="$LG/$tag.log"
  if [ "$l" = guasto ]; then fai_pbw rnd_guasto GALLERIA_DEBUG_ROUND=2 || return 1
  else fai_pbw "rnd_l$l" "GALLERIA_DEBUG_ROUND=1 GALLERIA_DEBUG_HEAP=1 GALLERIA_DEBUG_LAYOUT=$l" || return 1; fi
  # le fasce che si devono vedere, e nessun'altra: senza e con la Quick View (ui_time_rnd.h; FASCE di round_parse.py)
  case $l in 1) fasce=133+127,47+77 ;; 2) fasce=108+102,47+102 ;; *) fasce=47+102 ;; esac
  [ "$id" = R6 ] || emu_alive gabbro || cold=1
  [ "$id" = R6 ] && [ "$l" = 0 ] && cold=1
  apri "$log" "$PBWOUT" "$@" || return 1
  if [ $cold = 1 ]; then       # giro a perdere, come warm() di gate_flows.sh ma con la destinazione di questo passo
    sleep 3; x pebble emu-steps "$STEPS" "${TGT[@]}"; x pebble emu-set-time "$EPOCH" "${TGT[@]}"; sleep 2
  fi
  fascia "$log" || rc=1
  x pebble screenshot --no-open "${TGT[@]}" "$SH/$tag.png" || { rc=1; problema "SCATTO NON RIUSCITO (shots/$tag.png)"; }
  scossa "$log" && fascia "$log" || rc=1
  if [ "$l" != guasto ]; then
    for i in on off; do        # con la Quick View aperta la foto si carica e si disegna per intero lo stesso
      quickview "$log" $i || rc=1
      scossa "$log" && fascia "$log" || rc=1
    done
  fi
  sleep 1; logs_stop
  if [ "$l" = guasto ]; then giudica "$RPARSE" log "$log" --demo "${DEMO[@]}" --guasto --fasce "$fasce" || rc=1
  else giudica "$RPARSE" log "$log" --demo "${DEMO[@]}" --vuole tab=1,res=2,F=2,B=2,luma=2 --fasce "$fasce" ${FWVER:+--fw "$FWVER"} || rc=1; fi
  return $rc
}
giro_prova() {   # giro_prova <passo> : le tre disposizioni e il guasto voluto; la riga di SUMMARY dice quali sono passate
  local id=$1 l esiti="" rc=0
  for l in 0 1 2 guasto; do
    if prova "$id" "$l" "${INST[@]}"; then esiti="$esiti $l=ok"; else esiti="$esiti $l=KO"; rc=1; fi
    [ "$id" = R6 ] && INST=(--qemu "localhost:$FWPORT")      # dal secondo in poi c'e' gia' il pypkjs del primo
  done
  sum_line "$id" "$(okko $rc)" "fw=${FWVER:-SDK}$esiti righe_fb=$(cat "$LG/${id,,}"_*.log 2>/dev/null | grep -c ' rnd: fb ')"
}
step_R2() {
  azzera; FWVER=""; INST=(--emulator gabbro)
  giro_prova R2
}
step_R6() {
  local d img="" ver f
  for d in ${GATE_FW_IMG:+"$GATE_FW_IMG"} ${GATE_FW_IMG:-"$HOME/galleria-gate/s19-2026-12-24/verifica/fw-4483/img" "$HOME/galleria-gate/fw-img/v4.48.3"}; do
    compgen -G "$d/sdkshell_qemu_gabbro_*_micro_flash.bin" >/dev/null && { img=$d; break; }
  done
  if [ -z "$img" ]; then
    say "R6 NON ESEGUITO: nessuna immagine sdkshell_qemu_gabbro_* in ${GATE_FW_IMG:-~/galleria-gate/s19-2026-12-24/verifica/fw-4483/img}: la prova su un firmware di release NON e' stata fatta"
    say "    si scaricano con: gh release download v4.48.3 -R coredevices/PebbleOS -p 'sdkshell_qemu_gabbro*' -D ~/galleria-gate/fw-img/v4.48.3 (poi GATE_FW_IMG=<cartella>)"
    if [ "$PERNOME" = 1 ] || [ -n "${GATE_FW_IMG:-}" ]; then      # chiesto apposta: non averlo fatto e' un problema
      problema "R6 chiesto per nome e non eseguito"; sum_line R6 KO "immagini=assenti"
    else SALTATI="$SALTATI R6"; sum_line R6 SALTATO "immagini=assenti"; fi
    return 0
  fi
  f=$(compgen -G "$img/sdkshell_qemu_gabbro_*_micro_flash.bin" | head -1)
  ver=$(basename "$f" _micro_flash.bin); ver=${ver#sdkshell_qemu_gabbro_}
  azzera                           # il «telefono» (localStorage) e' lo stesso dell'emulatore normale: uno alla volta
  FWNAME="gabbro-$FWPORT"; FWVER=${ver#v}      # PRIMA di start: con un kill li' in mezzo chiudi() deve sapere che cosa fermare
  XLOG="$LG/r6_fw_start.out" x "$HERE/fw_release.sh" start gabbro "$img" "$FWPORT" \
    || { FWNAME=""; problema "fw_release.sh start non riuscito (logs/r6_fw_start.out)"; sum_line R6 KO "fw=$ver avvio=fail"; return 0; }
  TGT=(--qemu "localhost:$FWPORT")
  INST=(--qemu "localhost:$FWPORT" --pypkjs --platform gabbro --qemu-console "localhost:$((FWPORT + 1))")
  giro_prova R6
  # l'ora sul firmware nuovo: le prove di T8, e le stesse righe geo: e ink:
  if demo_ora r6_ora; then tsum R6_ora 0 "fw=$ver"; else tsum R6_ora 1 "fw=$ver"; fi
  fw_chiudi; TGT=(--emulator gabbro)
}
fw_chiudi() {
  [ -n "$FWNAME" ] && [ -f "$G/fw/$FWNAME/pids" ] || { FWNAME=""; return 0; }      # interrotto prima che QEMU partisse
  x "$HERE/fw_release.sh" stop "$FWNAME" || problema "fw_release.sh stop $FWNAME: qualcosa non si e' chiuso (fw_release.sh stato)"
  FWNAME=""
}

# ---------------------------------------------------------------- R3-R5: album dal telefono finto
ensure_serie() {
  [ -f "$G/photos/serie_15.png" ] || x python3 "$HERE/gen_flow_photos.py" "$G/photos" --serie 16
  [ -f "$G/photos/serie_15.png" ] || { problema "foto sintetiche non generate"; return 1; }
}
# raws <tag>: i 12 raw6r che il dev server di quel passo ha servito, in ordine di slot, in RAWS
raws() {
  local k; RAWS=()
  for k in 0 1 2 3 4 5 6 7 8 9 10 11; do
    [ -f "$F/devwork/$1/pool$k.raw6r" ] || { problema "manca devwork/$1/pool$k.raw6r: il dev server conosce --formats $FMTS?"; return 1; }
    RAWS+=("$F/devwork/$1/pool$k.raw6r")
  done
}
# sync12 <tag>: album da zero, 12 foto, build pulita; poi l'album e' quello di devwork/<tag>
sync12() {
  local tag=$1 k a=() rc=0
  ensure_serie && fai_pbw pulita || return 1
  for k in 00 01 02 03 04 05 06 07 08 09 10 11; do a+=("$G/photos/serie_$k.png"); done
  azzera
  dev_start "$tag" --formats "$FMTS" --album "${a[@]}" || { problema "dev server non partito (logs/devserver_$tag.log)"; return 1; }
  PBW="$PBWOUT" run_install gabbro "${tag}_gabbro" 240 sync_done 12 || { rc=1; problema "sync delle 12 foto non finita"; spia_pfs; }
  dev_stop
  [ "$COLD" = 1 ] && warm gabbro
  raws "$tag" && giudica "$RPARSE" sync "$LG/${tag}_gabbro.log" 12 --slot 0,1,2,3,4,5,6,7,8,9,10,11 --album "${RAWS[@]}" || rc=1
  [ $rc = 0 ] && st_set album "$tag"
  return $rc
}
foto_ora_fissa() { tf24 gabbro; shot gabbro "$1" || { problema "scatto $1: $SHOTRES"; return 1; }; }
step_R3() {
  local rc=0
  sync12 r3 || rc=1
  foto_ora_fissa r3_gabbro.png || rc=1
  giudica "$RPARSE" compatta "$LG/r3_gabbro.log" || rc=1       # qui i salti sono crescite del file: solo da leggere
  sum_line R3 "$(okko $rc)" "$(kv "$LG/r3_gabbro.log" ready payload piano n_begin ok_slots failed ok_ms w_end_ms w_storage warn_pkjs err_pkjs w_err dur_s) $(shotkv r3_gabbro.png)"
}
step_R4() {
  local rc=0 k a=()
  if [ "$(st_get album)" != r3 ] || ! emu_alive gabbro; then       # la compattazione si aspetta SOLO su un file appena riempito
    say "  R4: emulatore senza le 12 foto appena scritte: rifaccio la sync a freddo"
    sync12 r3 || { sum_line R4 KO prep=fail; return 0; }
  fi
  fai_pbw pulita || { sum_line R4 KO build=fail; return 0; }
  for k in 12 13 14 15 04 05 06 07 08 09 10 11; do a+=("$G/photos/serie_$k.png"); done
  st_set album ""
  dev_start r4 --formats "$FMTS" --album "${a[@]}" || { problema "dev server non partito (logs/devserver_r4.log)"; sum_line R4 KO devserver=fail; return 0; }
  PBW="$PBWOUT" run_install gabbro r4_gabbro 150 sync_done 4 || { rc=1; problema "sync delle 4 foto sostituite non finita"; spia_pfs; }
  dev_stop
  raws r4 && giudica "$RPARSE" sync "$LG/r4_gabbro.log" 4 --slot 0,1,2,3 --album "${RAWS[@]}" || rc=1
  giudica "$RPARSE" compatta "$LG/r4_gabbro.log" --vuole || rc=1
  foto_ora_fissa r4_gabbro.png || rc=1
  [ $rc = 0 ] && st_set album r4
  sum_line R4 "$(okko $rc)" "$(kv "$LG/r4_gabbro.log" ready payload piano n_begin ok_slots failed ok_ms w_end_ms w_storage w_crc err_pkjs w_err) $(shotkv r4_gabbro.png)"
}
step_R5() {
  local rc=0 da prima i log="$LG/r5_scosse_gabbro.log" same=na
  da=$(st_get album)
  if [ -z "$da" ] || ! emu_alive gabbro; then
    say "  R5: nessun album di 12 foto in questa corsa: rifaccio la sync a freddo"
    sync12 r3 || { sum_line R5 KO prep=fail; return 0; }
    da=r3
  fi
  prima="$SH/${da}_gabbro.png"
  [ -f "$prima" ] && [ "$prima" -nt "$STARTED" ] || foto_ora_fissa "${da}_gabbro.png" || rc=1
  # 1. riavvio: orologio e telefono spenti e riaccesi (kill SENZA wipe), dev server spento, build pulita
  dev_stop
  fai_pbw pulita || { sum_line R5 KO build=fail; return 0; }
  x pebble kill; sleep 2
  PBW="$PBWOUT" run_install gabbro r5_riavvio_gabbro 120 fine_any || { rc=1; problema "riavvio: nessun riepilogo della sync"; }
  [ "$COLD" = 1 ] && warm gabbro
  giudica "$RPARSE" album "$LG/r5_riavvio_gabbro.log" 12 || rc=1
  if foto_ora_fissa r5_riavvio_gabbro.png; then
    if pixeq "$prima" "$SH/r5_riavvio_gabbro.png"; then same=1; say "    ok  scatto dopo il riavvio uguale a quello di prima"
    else same=0; rc=1; problema "scatto dopo il riavvio diverso: $(pxdiff "$prima" "$SH/r5_riavvio_gabbro.png")"; fi
  else rc=1; fi
  # 2. build di prova sullo stesso album: ogni foto riletta e ridisegnata contro il file servito dal dev server
  if fai_pbw rnd_heap "GALLERIA_DEBUG_ROUND=1 GALLERIA_DEBUG_HEAP=1" && apri "$log" "$PBWOUT" --emulator gabbro; then
    x pebble emu-set-time "$EPOCH" --emulator gabbro; sleep "$SETTLE"        # lontani dalla mezz'ora: niente cambi dal tick
    for i in 1 2 3 4 5 6 7 8 9 10 11 12; do scossa "$log" || { rc=1; break; }; done
    fascia "$log" || rc=1
    sleep 1; logs_stop
    giudica "$RPARSE" album "$log" 12 --scosse 12 || rc=1
    raws "$da" && giudica "$RPARSE" log "$log" --album "${RAWS[@]}" --vuole tab=1,res=12,F=12,B=1,luma=12 || rc=1
  else logs_stop; rc=1; fi
  sum_line R5 "$(okko $rc)" "album=$da $(kv "$LG/r5_riavvio_gabbro.log" devunreach ready piano n_begin w_storage w_crc err_pkjs w_err) $(shotkv r5_riavvio_gabbro.png) same_as_${da}_gabbro=$same scosse=$(grep -c 'rot(shake)' "$log" 2>/dev/null)"
}

# ---------------------------------------------------------------- T0-T8: l'ora dentro il cerchio (S22)
# Ogni disegno della build di prova lascia una riga `ink:` (pixel d'inchiostro e margine dal bordo) e, quando le posizioni
# cambiano, un blocco `geo:`. Per vedere tante combinazioni senza ricompilare ne' reinstallare ogni foto dell'album ha il suo
# aspetto (--looks del dev server): una scossa = una combinazione. Le foto sono 12 tinte unite (gen_tinte.py): solo li' il
# conto dell'inchiostro e' esatto. Un giro = le 12 foto, cioe' 11 scosse, perche' la prima e' gia' a video.
TDEF="GALLERIA_DEBUG_GEOM=1 GALLERIA_DEBUG_INK=1 GALLERIA_DEBUG_HEAP=1"
TMIN="${GATE_INK_MIN:-6}"                # margine minimo dal bordo (D252)
TBASE='"outline": 1, "interval_min": 0, "clock_mode": 0'     # bordo sempre; nessun cambio di foto da se', anche spostando l'ora
TPREP=""; TGIORNO=""; HOSTSTATO=""; HOSTGEO=""; QVAPERTA=0; TLOG=""; TDATA=2026-11-21; TCS=2; NG=12; DA=1; LK=""; VUOLE=(); ELENCO=""; DURANTE=""; FORZA=""; TOK=0

attendi_f() { local n=$(( $1 * 10 )); shift; while [ $n -gt 0 ]; do "$@" && return 0; sleep 0.1; n=$((n - 1)); done; return 1; }
# un comando rifiutato e' un problema qui, non in chi li chiama: cosi' nessun passo puo' saltare una prova in silenzio
# Cambiata la data, il firmware azzera i passi al primo minuto che scocca DAVVERO, non quando arriva il comando (s22p3, s22p4: T5
# dopo T3): prima di dare i passi si fa scoccare un minuto sulla data nuova
passi() {
  if [ "$TGIORNO" != "$TDATA" ]; then
    x pebble emu-set-time "$(date -d "$TDATA 20:05:55" +%s)" "${TGT[@]}" || { problema "COMANDO FALLITO: data $TDATA"; return 1; }
    sleep 8; TGIORNO=$TDATA
  fi
  x pebble emu-steps "$1" "${TGT[@]}" || { problema "COMANDO FALLITO: passi $1"; return 1; }
}
formato() { x pebble emu-time-format --format "$1" "${TGT[@]}" || { problema "COMANDO FALLITO: formato $1"; return 1; }; }
ora_vista() { sed -nE 's/.*> geo: t=([0-9:]+[ap-]) .*/\1/p' "$1" 2>/dev/null | tail -1; }
ora_e() { [ "$(ora_vista "$2")" = "$1" ]; }
# ora <HH:MM> <atteso, p.es. 20:08- o 4:08p> [forza]: vale solo se il blocco geo: dell'orologio dice proprio quell'ora. Un salto
# di ore intere non ridisegna (insidia 5 di gate_core.sh): a parita' di minuto, o con `forza`, si passa prima dal minuto prima
ora() {
  local ep adesso i
  ep=$(date -d "$TDATA $1" +%s) || return 1
  for i in 1 2 3; do
    adesso=$(ora_vista "$TLOG")
    if [ $i != 1 ] || [ -n "${3:-}" ] || { [ "$adesso" != "$2" ] && [ "${adesso: -3:2}" = "${1#*:}" ]; }; then
      x pebble emu-set-time $((ep - 60)) "${TGT[@]}"; sleep 1.5
    fi
    x pebble emu-set-time "$ep" "${TGT[@]}"
    attendi_f 5 ora_e "$2" "$TLOG" && { sleep 0.3; return 0; }
    say "    ora $2 non ancora a video (tentativo $i, si vede $(ora_vista "$TLOG"))"
  done
  problema "ORA $2 MAI A VIDEO (${TLOG#"$F"/})"; return 1
}
# una scossa e il disegno che ne segue: `rot(shake)` in piu' e, dopo, almeno una riga ink:
disegnata() { awk -v n="$1" '/rot\(shake\)/{c++; v=0} / ink: /{v=1} END{exit !(c > n && v)}' "$2"; }
scossa_v() {
  local n i; n=$(grep -c 'rot(shake)' "$TLOG")
  for i in 1 2; do
    x pebble emu-tap --direction x+ "${TGT[@]}"
    attendi_f 5 disegnata "$n" "$TLOG" && return 0
    say "    scossa senza effetto (tentativo $i)"
  done
  problema "SCOSSA SENZA EFFETTO (${TLOG#"$F"/}, dopo $n)"; return 1
}
qv_t() { if quickview "$TLOG" "$1"; then [ "$1" = on ] && QVAPERTA=1 || QVAPERTA=0; return 0; fi; [ "$1" = on ] && QVAPERTA=1; return 1; }
# scatto_t <prefisso>: nome = prefisso + stato dell'orologio; in ELENCO va anche quanti pixel d'inchiostro ha contato
scatto_t() {
  local s n s2 n2 i y1
  for i in 1 2 3; do
    read -r s n < <(python3 "$RPARSE" stato "$TLOG" 2>/dev/null) || { problema "stato non leggibile (${TLOG#"$F"/})"; return 1; }
    x pebble screenshot --no-open "${TGT[@]}" "$SH/.tmp_t_$$.png" || continue
    read -r s2 n2 < <(python3 "$RPARSE" stato "$TLOG" 2>/dev/null)
    [ "$s $n" = "$s2 $n2" ] || continue                  # e' cambiato il minuto durante lo scatto
    mv "$SH/.tmp_t_$$.png" "$SH/$1_$s.png"
    case $s in *_q1) y1=160 ;; *) y1=259 ;; esac         # sotto la 160 c'e' il riquadro della Quick View
    [ -z "$ELENCO" ] || printf '%s 0 %s %s\n' "$SH/$1_$s.png" $y1 "$n" >> "$ELENCO"
    return 0
  done
  rm -f "$SH/.tmp_t_$$.png"; problema "SCATTO NON RIUSCITO ($1, $s)"; return 1
}
giro() {   # giro [prefisso degli scatti]: tutte le combinazioni dell'album nello stato in cui si e'
  local i
  [ -z "${1:-}" ] || scatto_t "$1" || return 1
  for ((i = 1; i < NG; i++)); do scossa_v || return 1; [ -z "${1:-}" ] || scatto_t "$1" || return 1; done
}
# tstato <12h|24h> <HH:MM> <atteso> <chiusa|tutte> [scatti: chiusa|tutte]: un giro a Quick View chiusa e, con `tutte`, uno aperta
tstato() {
  local pre=${TLOG##*/}; pre=${pre%.log}
  formato "$1" && ora "$2" "$3" ${FORZA:+forza} || return 1
  [ -z "$FORZA" ] || { FORZA=""; DA=$(( $(wc -l < "$TLOG") + 1 )); }        # da qui in poi passi e data sono quelli dati
  VUOLE+=(--vuole "t=$3,ub=260,cs=$TCS")
  giro ${5:+"$pre"} || return 1
  [ "$4" = tutte ] || return 0
  VUOLE+=(--vuole "t=$3,ub=161,cs=$TCS")
  qv_t on && ora "$2" "$3" || return 1                    # l'ora di nuovo a :00: il giro sta dentro il minuto
  if [ "${5:-}" = tutte ]; then giro "$pre" || return 1; else giro || return 1; fi
  qv_t off
}
looks() {  # looks "disposizione,font,stile"...: la JSON di --looks, slot 0, 1, ...; il colore resta come le altre
  local v k=0 o=""
  for v in "$@"; do o="$o${o:+, }\"$k\": [$v, -1]"; k=$((k + 1)); done
  echo "{$o}"
}
# il programma host della catena dei test (contratto: make -C apps/galleria/test OUT=<dir> geo-round), sui sorgenti della copia
prepara_host() {
  [ -z "$HOSTSTATO" ] || return 0
  local d="build_gate_$$"
  if [ "${GATE_GEO_HOST:-}" = no ]; then
    HOSTSTATO=no; SALTATI="$SALTATI confronto-host"
    say "    CONFRONTO CON IL PROGRAMMA HOST NON FATTO: GATE_GEO_HOST=no"; return 0
  fi
  HOSTGEO="$F/ui_time_geo_round"; rm -f "$HOSTGEO"
  if [ -n "${GATE_GEO_HOST:-}" ]; then cp "$GATE_GEO_HOST" "$HOSTGEO"
  else
    XLOG="$LG/build_host.log" x make -C "$REPO/apps/galleria/test" SRC_DIR="$APP/src/c" OUT="$d" geo-round \
      && cp "$REPO/apps/galleria/test/$d/ui_time_geo_round" "$HOSTGEO"
    rm -rf "${REPO:?}/apps/galleria/test/$d"
  fi
  if [ -x "$HOSTGEO" ]; then HOSTSTATO=ok
  else HOSTSTATO=no; problema "programma host non costruito (logs/build_host.log): righe geo: NON confrontate. Per saltarlo apposta: GATE_GEO_HOST=no"; fi
}
giudica_geo() {   # giudica_geo <log> <opzioni di round_parse.py geo...>
  [ "$HOSTSTATO" = ok ] || { say "    --  righe geo: non confrontate con il programma host (${1#"$F"/})"; return 0; }
  giudica "$RPARSE" geo "$1" --host "$HOSTGEO" "${@:2}"
}
# tapri <tag>: installa PBWOUT con i log in logs/<tag>.log e azzera le attese; la Quick View si chiude, se un passo l'ha lasciata aperta
tapri() {
  local log="$LG/$1.log"
  [ $QVAPERTA = 0 ] || { x pebble emu-set-timeline-quick-view off "${TGT[@]}"; sleep 2; QVAPERTA=0; }
  VUOLE=(); DA=1; FORZA=1; TOK=0
  apri "$log" "$PBWOUT" "${INST[@]}" || return 1
  TLOG="$log"; TOK=1
}
# tsess <tag> <looks JSON> <impostazioni JSON> [tinte spostate di quanti slot]: dev server con le 12 tinte, installazione di
# PBWOUT, sync fino in fondo. Le foto partono solo se non sono gia' sull'orologio. DURANTE = nome di uno scatto alla foto 11/12
tsess() {
  local tag=$1 k a=()
  LK=$2; TOK=0
  for k in 0 1 2 3 4 5 6 7 8 9 10 11; do a+=("$G/photos/tinte/tinta_$(printf %02d $(( (k + ${4:-0}) % 12 ))).png"); done
  dev_start "$tag" --formats raw6r --looks "$2" --settings "$3" --album "${a[@]}" || { problema "dev server non partito (logs/devserver_$tag.log)"; return 1; }
  tapri "$tag" || { dev_stop; return 1; }
  if [ -n "$DURANTE" ]; then
    follow "$TLOG" 120 grep -q '\[sync\] foto 11/12' && x pebble screenshot --no-open "${TGT[@]}" "$SH/$DURANTE.png" || say "    scatto durante la sync non riuscito ($DURANTE)"
  fi
  follow "$TLOG" 240 fine_clean || { problema "sync non finita (logs/$tag.log)"; spia_pfs; dev_stop; TOK=0; return 1; }
  dev_stop
}
# tchiudi [--ctx ...]: fine della sessione e giudizio: ogni riga ink:, gli stati chiesti, ogni blocco geo: contro il programma host
tchiudi() {
  local rc=0
  [ $TOK = 1 ] || { logs_stop; return 1; }                 # la sessione non e' partita: il problema e' gia' scritto
  sleep 1; logs_stop; TOK=0
  giudica "$RPARSE" ink "$TLOG" --min "$TMIN" ${LK:+--looks "$LK"} "${VUOLE[@]}" || rc=1
  giudica_geo "$TLOG" --da "$DA" "$@" || rc=1
  return $rc
}
tscatti() {   # il controllo degli scatti di questo passo, tutti insieme
  [ -s "$ELENCO" ] || { ELENCO=""; return 0; }
  local e=$ELENCO; ELENCO=""
  giudica "$RPARSE" tinta --elenco "$e" --min "$TMIN"
}
tsum() {  # tsum <passo> <esito> [altro]: la riga di SUMMARY con quanti disegni e quanti blocchi si sono giudicati
  local id=$1 rc=$2; shift 2
  local ff=(); for f in "$LG/${id,,}"_*.log; do [ "$f" -nt "$STARTED" ] && ff+=("$f"); done
  sum_line "$id" "$(okko "$rc")" "disegni=$(cat "${ff[@]}" /dev/null | grep -c '> ink: ') geo=$(cat "${ff[@]}" /dev/null | grep -c '> geo: t=') scatti=$(find "$SH" -name "${id,,}_*.png" -newer "$STARTED" | wc -l)${HOSTSTATO:+ host=$HOSTSTATO} $*"
}
tpbw() { fai_pbw t_ok "$TDEF"; }
# tprep <passo>: la prima volta emulatore azzerato, 12 tinte sincronizzate a freddo e programma host; poi non fa niente
tprep() {
  INST=(--emulator gabbro); TDATA=2026-11-21; TCS=2; NG=12; DURANTE=""; ELENCO=""
  prepara_host
  if [ "$TPREP" = ok ] && emu_alive gabbro; then tpbw; return; fi
  say "  $1: emulatore azzerato e 12 foto a tinta unita (preparazione dei passi T)"
  x python3 "$HERE/gen_tinte.py" "$G/photos/tinte" || { problema "foto a tinta unita non generate"; return 1; }
  azzera; tpbw || return 1
  tsess t_prep "$(looks 0,0,3)" "{$TBASE}" || return 1
  sleep 3; passi "$STEPS"; formato 24h; ora 20:08 20:08- forza; passi "$STEPS"          # primi comandi dopo un avvio a freddo: insidia 1
  sleep 1; logs_stop
  raws t_prep && giudica "$RPARSE" sync "$TLOG" 12 --slot 0,1,2,3,4,5,6,7,8,9,10,11 --album "${RAWS[@]}" || return 1
  TPREP=ok
}

# le tre disposizioni con un font a sprite e il font di sistema (tre volte, perche' le foto sono 12: ne bastano 4, NG=4)
GUASTO=(0,0,3 1,0,3 2,0,3 0,3,0 0,0,3 1,0,3 2,0,3 0,3,0 0,0,3 1,0,3 2,0,3 0,3,0)
step_T0() {   # l'allarme deve suonare a OGNI disegno, in tutte e quattro le modalita' (m=3 = «Ora grande» con la Quick View); sulla build sana deve tacere
  local rc=0
  tprep T0 || { tsum T0 1 prep=fail; return 0; }
  NG=4
  if fai_pbw t_guasto "GALLERIA_DEBUG_GEOM=2 GALLERIA_DEBUG_INK=1 GALLERIA_DEBUG_HEAP=1" && passi "$STEPS" \
     && tsess t0_guasto "$(looks "${GUASTO[@]}")" "{$TBASE}"; then
    tstato 24h 20:08 20:08- tutte || rc=1
    sleep 1; logs_stop; TOK=0
    giudica "$RPARSE" ink "$TLOG" --min "$TMIN" --guasto --looks "$LK" "${VUOLE[@]}" || rc=1
    giudica_geo "$TLOG" --guasto || rc=1
  else logs_stop; rc=1; fi
  LK=""
  if tpbw && passi "$STEPS" && tapri t0_sano; then
    NG=1 tstato 24h 20:08 20:08- chiusa || rc=1
    tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=1" || rc=1
  else rc=1; fi
  tsum T0 $rc
}
step_T1() {   # 3 disposizioni x 6 font con gli stili 3D e il bordo sempre
  local rc=0 g l lz pieno=chiusa a=() b=() c=()
  [ -z "${GATE_PIENO:-}" ] || pieno=tutte
  tprep T1 || { tsum T1 1 prep=fail; return 0; }
  ELENCO="$F/scatti_t1.txt"; : > "$ELENCO"
  # A e B: stile 3 (pieno 3D) con tutti i font, stile 2 (trasparente 3D) con i due piu' larghi; C: stile 2 con gli altri. Il
  # font di sistema (3) non ha stile: in C ce l'ha per finta, e in «Ora grande» diventa Anton
  for l in 0 1 2; do
    a+=("$l,0,3" "$l,1,3" "$l,2,3" "$l,4,3"); b+=("$l,5,3" "$l,3,0" "$l,2,2" "$l,4,2"); c+=("$l,0,2" "$l,1,2" "$l,5,2" "$l,3,2")
  done
  passi "$STEPS"
  for g in a b c; do
    case $g in a) l=$(looks "${a[@]}") ;; b) l=$(looks "${b[@]}") ;; *) l=$(looks "${c[@]}") ;; esac
    lz="steps=$STEPS,date=$TDATA,outline=1,lz"
    if tsess "t1_${g}1" "$l" "{$TBASE, \"leading_zero\": 2}"; then              # zero iniziale mai: «4:08»
      tstato 24h 20:08 20:08- tutte $([ $g = c ] && echo chiusa || echo tutte) || rc=1
      tstato 12h 22:08 10:08p $([ $g = c ] && echo $pieno || echo tutte) $([ $g = c ] || echo chiusa) || rc=1
      if [ $g != c ] || [ -n "${GATE_PIENO:-}" ]; then
        tstato 24h 04:08 4:08- $pieno || rc=1
        tstato 12h 16:08 4:08p $pieno || rc=1
      fi
    else rc=1; fi
    tchiudi --ctx "$lz=0" || rc=1
    [ $g != c ] || [ -n "${GATE_PIENO:-}" ] || continue
    if tsess "t1_${g}2" "$l" "{$TBASE, \"leading_zero\": 1}"; then              # zero iniziale sempre: «00:03», «00:07»
      tstato 24h 00:07 00:07- tutte || rc=1
      tstato 24h 00:03 00:03- $pieno || rc=1
    else rc=1; fi
    tchiudi --ctx "$lz=1" || rc=1
  done
  tscatti || rc=1
  tsum T1 $rc
}
step_T2() {   # gli altri due stili, con il bordo automatico, su due font
  local rc=0 l a=()
  tprep T2 || { tsum T2 1 prep=fail; return 0; }
  ELENCO="$F/scatti_t2.txt"; : > "$ELENCO"
  for l in 0 1 2; do a+=("$l,2,0" "$l,2,1" "$l,4,0" "$l,4,1"); done
  passi "$STEPS"
  if tsess t2_stili "$(looks "${a[@]}")" '{"outline": 0, "interval_min": 0}'; then tstato 24h 20:08 20:08- tutte chiusa || rc=1; else rc=1; fi
  tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=0" || rc=1
  tscatti || rc=1
  tsum T2 $rc
}
RIGA_INFO=(0,2,3 2,2,3 0,2,3 2,2,3 0,2,3 2,2,3 0,2,3 2,2,3 0,2,3 2,2,3 0,2,3 2,2,3)     # le due disposizioni con la riga info: bastano 2 foto (NG=2)
step_T3() {   # riga info larga: sei lingue, mercoledi' 30 settembre, passi a cinque cifre
  local rc=0 k date=""
  tprep T3 || { tsum T3 1 prep=fail; return 0; }
  ELENCO="$F/scatti_t3.txt"; : > "$ELENCO"
  TDATA=2026-09-30; NG=2
  for k in 1 2 3 4 5 6; do
    passi 99999
    if tsess "t3_lang$k" "$(looks "${RIGA_INFO[@]}")" "{$TBASE, \"lang\": $k}"; then tstato 24h 20:08 20:08- chiusa chiusa || rc=1; else rc=1; fi
    tchiudi --ctx "steps=99999,date=$TDATA,lang=$k,outline=1" || rc=1
    date="$date $k:$(sed -nE 's/.*> geo: D .* n=([0-9]+)$/\1/p' "$TLOG" | tail -1)"
  done
  passi "$STEPS"
  tscatti || rc=1
  tsum T3 $rc "byte_data=$(echo $date | tr ' ' ',')"
}
batt_e() { grep -oE '> batt: [0-9]+% chg=[01]' "$2" | tail -1 | grep -qxF -- "> batt: $1"; }
step_T4() {   # batteria (100 %, in carica, bassa) e Bluetooth scollegato
  local rc=0 v p c piena=no
  tprep T4 || { tsum T4 1 prep=fail; return 0; }
  ELENCO="$F/scatti_t4.txt"; : > "$ELENCO"
  NG=2; passi "$STEPS"
  if tsess t4_batt "$(looks "${RIGA_INFO[@]}")" "{$TBASE}"; then
    tstato 24h 20:08 20:08- chiusa chiusa || rc=1
    VUOLE+=(--vuole batt=100,chg=0,c=0)
    for v in "50 1" "100 1" "10 0" "100 0"; do
      p=${v% *}; c=${v#* }
      if [ "$c" = 1 ]; then x pebble emu-battery --percent "$p" --charging "${TGT[@]}"; else x pebble emu-battery --percent "$p" "${TGT[@]}"; fi
      if attendi_f 10 batt_e "$p% chg=$c" "$TLOG"; then
        sleep 0.5; VUOLE+=(--vuole "batt=$p,chg=$c,c=$c"); [ "$v" != "100 1" ] || piena=si
        # l'ultima e' la ripresa: gia' vista all'inizio, serve solo a lasciare la batteria com'era
        [ "$v" = "100 0" ] || giro "t4_batt${p}c$c" || rc=1
      elif [ "$v" = "100 1" ]; then say "    --  100 % in carica: il firmware dice «$(grep -oE '> batt: .*' "$TLOG" | tail -1)»: caso che non si puo' provare"
      else rc=1; problema "BATTERIA SENZA EFFETTO: $p% chg=$c (logs/t4_batt.log)"; fi
    done
  else rc=1; fi
  tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=1" || rc=1
  # Bluetooth: solo con la define (emu-bt-connection non arriva all'app); gli aspetti sono quelli rimasti sull'orologio
  if fai_pbw t_btoff "$TDEF GALLERIA_DEBUG_BT_OFF" && tapri t4_btoff; then
    LK=$(looks "${RIGA_INFO[@]}")
    tstato 24h 20:08 20:08- chiusa chiusa || rc=1
    VUOLE+=(--vuole bt=0,L=b)
    tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=1" || rc=1
  else rc=1; fi
  tscatti || rc=1
  tsum T4 $rc "carica_al_100=$piena"
}
step_T5() {   # il contatore di sync nelle tre disposizioni: 12 foto tutte nuove ogni volta (le stesse tinte, spostate di slot)
  local rc=0 l n=0 nessuno="-1,-1,-1"
  # sempre da un emulatore azzerato: tre sync complete consumano circa 2.200 pagine del filesystem, che l'emulatore non restituisce
  # (spia_pfs; s22p4: NO_SPACE). Cosi' sparisce anche la lingua lasciata da T3 e T6
  TPREP=""
  tprep T5 || { tsum T5 1 prep=fail; return 0; }
  passi "$STEPS"; formato 24h
  x pebble emu-set-time "$(date -d "$TDATA 20:06" +%s)" "${TGT[@]}"; sleep 1; x pebble emu-set-time "$(date -d "$TDATA 20:07" +%s)" "${TGT[@]}"
  for l in 0 2 1; do                       # niente aspetti per foto: comanda la disposizione generale, che parte prima delle foto
    n=$((n + 1)); DURANTE="t5_sync_l$l"
    if tsess "t5_l$l" "$(looks "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno" "$nessuno")" \
         "{$TBASE, \"layout\": $l, \"font\": 4, \"digit_style\": 3}" $n; then
      LK=""; sleep 2
      if [ $l = 1 ]; then VUOLE=(--sync 12 --vuole lay=1,S=1 --vuole lay=1,S=0); else VUOLE=(--sync 12 --vuole "lay=$l,L=y" --vuole "lay=$l,L=s"); fi
      tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=1,sync=12" || rc=1
      raws "t5_l$l" && giudica "$RPARSE" sync "$TLOG" 12 --album "${RAWS[@]}" || rc=1
    else logs_stop; rc=1; fi
  done
  tsum T5 $rc
}
step_T6() {   # testo grande (ExtraLarge), finto: l'emulatore rifiuta il comando sul rotondo
  local rc=0 l a=()
  tprep T6 || { tsum T6 1 prep=fail; return 0; }
  ELENCO="$F/scatti_t6.txt"; : > "$ELENCO"
  fai_pbw t_cs3 "$TDEF GALLERIA_DEBUG_CS=3" || { tsum T6 1 build=fail; return 0; }
  for l in 0 1 2; do a+=("$l,0,3" "$l,2,3" "$l,3,0" "$l,4,3"); done
  TDATA=2026-09-30; TCS=3; passi 99999
  if tsess t6_grande "$(looks "${a[@]}")" "{$TBASE, \"lang\": 4}"; then                        # «Mer 30 Sept.»
    tstato 24h 20:08 20:08- tutte tutte || rc=1
    tstato 12h 22:08 10:08p tutte || rc=1
  else rc=1; fi
  tchiudi --ctx "steps=99999,date=$TDATA,lang=4,outline=1" || rc=1
  passi "$STEPS"
  tscatti || rc=1
  tsum T6 $rc
}
step_T7() {   # i fogli per l'approvazione a occhio: niente emulatore
  local rc=0 n=0 v p gruppo ff=()
  for v in v_d0 v_d1 v_b_anton v_l2_anton v_b_francois_s2 v_l2_leco d1:12h b_anton:12h l2_anton:12h d1:qv b_anton:qv l2_anton:qv; do
    case $v in *:*) p="$OUT/shots/${v%:*}_gabbro_${v#*:}.png" ;; *) p="$OUT/shots/${v}_gabbro.png" ;; esac
    [ -f "$p" ] && ff+=("$p")
  done
  for p in "$SH"/t5_sync_l?.png "$SH"/t8_?.png "$SH"/r6_ora_?.png; do [ -f "$p" ] && ff+=("$p"); done
  if [ ${#ff[@]} -gt 0 ]; then x python3 "$HERE/foglio.py" "$F/foglio_foto_vere.png" 4 "${ff[@]}" && n=$((n + 1)) || { rc=1; problema "foglio_foto_vere.png non composto"; }
  else say "    --  nessuno scatto con foto vere in questa etichetta (li fanno R1 e RL)"; fi
  for gruppo in t1_a1 t1_b1 t1_c1 t2 t3 t4 t6; do
    ff=(); for p in "$SH/$gruppo"_*.png; do [ -f "$p" ] && ff+=("$p"); done
    [ ${#ff[@]} -gt 0 ] || { say "    --  nessuno scatto $gruppo in questa etichetta"; continue; }
    x python3 "$HERE/foglio.py" "$F/foglio_$gruppo.png" 6 "${ff[@]}" && n=$((n + 1)) || { rc=1; problema "foglio_$gruppo.png non composto"; }
  done
  [ $n -gt 0 ] || { rc=1; problema "nessun foglio: servono prima R1 o i passi T"; }
  say "    DA GUARDARE A OCCHIO: round/foglio_*.png (indice), poi gli scatti uno per volta in round/shots/ e <etichetta>/shots/"
  sum_line T7 "$(okko $rc)" "fogli=$n"
}
# demo_ora <t8|r6_ora>: le tre disposizioni sulla foto demo 2, un font largo ciascuna, stile pieno 3D e bordo sempre. T8 lo fa sul
# firmware dell'SDK, R6 su quello della release: poi le righe geo: e ink: devono essere le stesse
demo_ora() {
  local id=$1 l f rc=0; local fonts=(2 4 5)
  prepara_host
  TDATA=2026-11-21; TCS=2; NG=1; LK=""; ELENCO=""; QVAPERTA=0
  for l in 0 1 2; do
    f=${fonts[$l]}
    fai_pbw "t8_$l" "$TDEF GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_OUTLINE=1 GALLERIA_DEBUG_STYLE=3 GALLERIA_DEBUG_LAYOUT=$l GALLERIA_DEBUG_FONT=$f" || { rc=1; continue; }
    tapri "${id}_$l" || { logs_stop; rc=1; continue; }
    LK=$(looks "$l,$f,3")                                    # disposizione, font e stile chiesti: senza, una define ignorata darebbe verde
    [ "$id" = r6_ora ] && INST=(--qemu "localhost:$FWPORT")
    if [ $l = 0 ]; then       # primi comandi dopo un avvio a freddo; poi si reinstalla: nel log da giudicare passi e data ci sono gia'
      sleep 3; passi "$STEPS"; sleep 1; passi "$STEPS"; sleep 1; logs_stop        # (s22r: i disegni prima dei passi erano diversi fra T8 e R6)
      tapri "${id}_$l" || { logs_stop; rc=1; continue; }
    fi
    passi "$STEPS"
    tstato 24h 20:08 20:08- chiusa || rc=1
    x pebble screenshot --no-open "${TGT[@]}" "$SH/${id}_$l.png" || { rc=1; problema "SCATTO NON RIUSCITO (shots/${id}_$l.png)"; }
    tstato 24h 20:08 20:08- tutte || rc=1
    tstato 12h 22:08 10:08p tutte || rc=1
    formato 24h
    tchiudi --ctx "steps=$STEPS,date=$TDATA,outline=1" || rc=1
    [ "$id" = r6_ora ] || continue
    if [ "$LG/t8_$l.log" -nt "$STARTED" ]; then giudica "$RPARSE" uguali "$LG/t8_$l.log" "$TLOG" "${VUOLE[@]}" || rc=1
    else say "    --  niente confronto fra i due firmware per la disposizione $l: in questa corsa non c'e' T8"; fi
  done
  return $rc
}
step_T8() {   # album vuoto: la demo si fissa solo cosi'
  local rc=0
  azzera; TPREP=""; INST=(--emulator gabbro)
  demo_ora t8 || rc=1
  tsum T8 $rc
}

# ---------------------------------------------------------------- RB: puntatori nulli e creazioni negate (S22, D253), tre piattaforme
# Solo se chiesto per nome. rb <piattaforma> <tag> <disposizione> <altre define> <opzioni di round_parse.py robust...>
rb_pronta() { grep -qE '> heap after first render|> FAIL n=[0-9]+ (window_create|layer_create) ' "$1"; }
rb() {
  local p=$1 tag=$2 l=$3 def=$4 rc=0 i log; shift 4
  log="$LG/rb_${tag}_$p.log"
  fai_pbw "rb_$tag" "GALLERIA_DEBUG_CHK=2 GALLERIA_DEBUG_HEAP=1 GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=$l $def" || return 1
  for i in 1 2; do
    install_bg_pbw "$log"
    follow "$log" 60 rb_pronta && break
    [ $i = 1 ] && { say "    nessun segno di avvio: riprovo"; logs_stop; cp "$log" "$log.try1"; continue; }
    rc=1; problema "nessun segno di avvio ne' riga FAIL (${log#"$F"/})"
  done
  # in carica: il fulmine negato si vede solo cosi' (l'app non scrive nessun errore)
  x pebble emu-battery --percent 50 --charging "${TGT[@]}" || { rc=1; problema "COMANDO FALLITO: batteria in carica (rb_${tag}_$p)"; }
  sleep 3
  x pebble screenshot --no-open "${TGT[@]}" "$SH/rb_${tag}_$p.png" || { rc=1; problema "SCATTO NON RIUSCITO (shots/rb_${tag}_$p.png)"; }
  if [ "$l" != 0 ]; then
    for i in on off; do
      quickview "$log" $i || rc=1
      x pebble screenshot --no-open "${TGT[@]}" "$SH/rb_${tag}_${p}_qv$i.png" || { rc=1; problema "SCATTO NON RIUSCITO (shots/rb_${tag}_${p}_qv$i.png)"; }
    done
  fi
  sleep 1; logs_stop
  giudica "$RPARSE" robust "$log" "$@" || rc=1
  RBN=$((RBN + 1)); [ $rc = 0 ] || RBKO="$RBKO ${tag}_$p"
  return $rc
}
install_bg_pbw() {   # come apri, ma senza pretendere il primo disegno (con finestra o layer negati non c'e')
  rm -f "$1.times"
  say "\$ (bg) pebble install ${PBWOUT#"$F"/} ${TGT[*]} --logs > ${1#"$F"/}"
  ( cd "$APP" && exec timeout -s INT 300 python3 "$SIGDFL" pebble install "$PBWOUT" "${TGT[@]}" --logs ) > "$1" 2>&1 &
  LOGPID=$!
}
step_RB() {
  local p n s rc=0 ff
  RBN=0; RBKO=""
  for p in ${GATE_ROBUST_PLATS:-gabbro emery flint}; do
    azzera; TGT=(--emulator "$p")          # un emulatore per volta
    # senza guasti: nessun NULLCHK, e le righe CHK dicono quante creazioni ci sono
    # all'avvio sono 7 su tutte e tre le piattaforme; «Ora grande» con la Quick View ne aggiunge almeno una
    rb "$p" alto0 0 "" --n 9999 --oltre --almeno 7 || rc=1
    rb "$p" grande0 1 "" --n 9999 --oltre --almeno 8 || rc=1
    for n in 1 2 3 4 5 6 7; do rb "$p" "alto$n" 0 "GALLERIA_DEBUG_FAIL=$n" --n $n || rc=1; done
    rb "$p" alto1tutte 0 "GALLERIA_DEBUG_FAIL=1 GALLERIA_DEBUG_FAIL_TO=9999" --n 1 --to 9999 || rc=1
    for n in 8 9 10 11; do rb "$p" "grande$n" 1 "GALLERIA_DEBUG_FAIL=$n" --n $n --oltre --come "$LG/rb_grande0_$p.log" || rc=1; done     # nessuna riga FAIL: solo se le creazioni sono tante quante in grande0
    # la strip delle cifre e' la creazione 4 su gabbro (prima ci sono foto, striscia, finestra) e la 3 sugli altri due
    [ "$p" = gabbro ] && s=4 || s=3
    rb "$p" "grande$s" 1 "GALLERIA_DEBUG_FAIL=$s" --n $s || rc=1                                          # strip B: si ripiega sulla A
    rb "$p" "grande${s}e$((s + 1))" 1 "GALLERIA_DEBUG_FAIL=$s GALLERIA_DEBUG_FAIL_TO=$((s + 1))" --n $s --to $((s + 1)) || rc=1     # anche la A
    rb "$p" "basso$s" 2 "GALLERIA_DEBUG_FAIL=$s" --n $s || rc=1
    rb "$p" basso0 2 "" --n 9999 --oltre --almeno 7 || rc=1
    for n in 8 9; do rb "$p" "basso$n" 2 "GALLERIA_DEBUG_FAIL=$n" --n $n --oltre --come "$LG/rb_basso0_$p.log" || rc=1; done
    for n in ${GATE_ROBUST_IO:-}; do rb "$p" "io$n" 0 "GALLERIA_DEBUG_FAILIO=$n" --io "$n" || rc=1; done
    ff=(); for n in "$SH/rb_"*"_$p.png" "$SH/rb_"*"_${p}_qv"*.png; do [ -f "$n" ] && [ "$n" -nt "$STARTED" ] && ff+=("$n"); done
    [ ${#ff[@]} = 0 ] || x python3 "$HERE/foglio.py" "$F/foglio_rb_$p.png" 6 "${ff[@]}" || { rc=1; problema "foglio_rb_$p.png non composto"; }
  done
  TGT=(--emulator gabbro)
  [ -n "${GATE_ROBUST_IO:-}" ] || say "    --  chiamate di I/O negate NON provate (GATE_ROBUST_IO=\"1 2 3 4\" per farlo)"
  say "    DA GUARDARE A OCCHIO: round/foglio_rb_*.png: un'ora che sparisce senza errori non la vede nessun criterio"
  sum_line RB "$(okko $rc)" "corse=$RBN falliti=${RBKO:- nessuno}"
}

# ---------------------------------------------------------------- P1-P5: dalla pagina vera al Round 2 (S23)
# Il giro e' quello del telefono: emu-app-config chiede la pagina al PKJS, Firefox la apre dal dev server (in relay: non ha foto
# sue), sceglie il file, tocca «Usa questa foto» e poi «Salva». GET /save.json, preso subito dopo, dice che cosa ha prodotto la
# pagina: estrai_save.py ne fa i file attesi. In queste prove la pagina arriva dal dev server, non da un URL data: (csptest).
PLOG=""; PLAT=gabbro; PKV=""             # log aperto, piattaforma, chiave=valore scritti dalla pagina (e, nei D, dall'album)
PDEF="GALLERIA_DEBUG_ROUND=1 GALLERIA_DEBUG_HEAP=1"
PBENE="errore=0 state_ok=true mode=dev retry=- failed=- cfg_nochange=0 err_pkjs=0 w_err=0"       # vale per ogni Salva
# i passi della pagina sono JSON con dentro JavaScript: ogni `exec` rende chiave=valore, con le tessere come slot:di_chi_e'
P_CHI='(GalPage.tiles.map(function (x) { return x.slot + \":\" + (x.kind === \"foreign\" ? \"orologio\" : x.hasFmt ? \"sua\" : \"altro\"); }).join() || \"-\")'
P_STATO='["exec", "var s = GalPage.state; return [\"platform=\" + s.platform, \"fmt=\" + s.fmt, \"state_ok=\" + !!s.ok, \"mode=\" + GalPage.mode(), \"tessere=\" + '$P_CHI'].join(\" \")"]'
P_DOPO='["exec", "return \"dopo=\" + '$P_CHI' + \" errore=\" + (/err/.test(document.getElementById(\"msg\").className) ? 1 : 0)"]'
P_ASPETTA='["wait", "js:return !!(window.GalPage && GalPage.state);", 20]'
P_SALVA='["click", "#save"], ["sleep", 4], ["current-url"]'
# passi_p <file> <passo JSON>...: lo script per galleria_browser.py; apre la pagina e ne scrive lo stato, prima dei passi dati
passi_p() {
  local f=$1 r="[[\"open-emu\", \"30\"], $P_ASPETTA, $P_STATO" p; shift
  for p in "$@"; do r="$r,
 $p"; done
  printf '%s]\n' "$r" > "$f"
  python3 -c 'import json, sys; json.load(open(sys.argv[1]))' "$f" 2>/dev/null || { problema "passi della pagina non validi (${f#"$F"/})"; return 1; }
}
# agg <foto> <quante ne ha aggiunte questa pagina, con questa> [passi con l'editor aperto]: «Aggiungi foto» e «Usa questa foto»
agg() {
  printf '["set-file", "#file", "%s"],\n ["wait", "js:return !!(GalPage.editorOpen && GalPage.editor.last);", 20],\n' "$1"
  printf ' ["exec", "var c = document.getElementById(\\"preview\\"); return \\"tela=\\" + c.width + \\"x\\" + c.height"],\n'
  [ -z "${3:-}" ] || printf ' %s,\n' "$3"
  printf ' ["click", "#save"], ["wait", "js:return !GalPage.editorOpen && GalPage.added.length === %s;", 20]' "$2"
}
# togli <slot>: due tocchi sulla ✕ (D110); scrive anche badge e messaggio, che per la foto di un altro orologio ne fanno il nome (D268)
togli() {
  printf '["exec", "var b = document.getElementById(\\"tile_%s\\"); return \\"badge%s=\\" + (/Time.2/.test(b.textContent) ? \\"Time2\\" : \\"-\\") + \\" su%s=\\" + (document.getElementById(\\"up_%s\\").disabled ? \\"spenta\\" : \\"attiva\\")"],\n' "$1" "$1" "$1" "$1"
  printf ' ["click", "#del_%s"], ["click", "#del_%s"],\n' "$1" "$1"
  printf ' ["exec", "return \\"msg%s=\\" + (/Time.2/.test(document.getElementById(\\"msg\\").textContent) ? \\"Time2\\" : \\"-\\")"]' "$1"
}
# scegli <id della tendina> <valore>, come un tocco; scatto_p <nome>: scatto della pagina intera
scegli() { printf '["exec", "var s = document.getElementById(\\"%s\\"); s.value = \\"%s\\"; s.dispatchEvent(new Event(\\"change\\", {bubbles: true})); return \\"%s=\\" + s.value"]' "$1" "$2" "$1"; }
scatto_p() { printf '["screenshot-full", "%s"]' "$SH/$1.png"; }

n_fine() { grep -cF '[sync] fine:' "$1" 2>/dev/null; }
fine_dopo() { [ "$(n_fine "$2")" -gt "$1" ] && fine_clean "$2"; }
# pretende <passo> <log> <chiave=valore>...: chiavi di flows_parse.py, piu' quelle di PKV
pretende() {
  local id=$1 log=$2 a c=(); shift 2
  for a in "$@"; do c+=("${a%%=*}"); done
  attese "$id" "$PKV $(kv "$log" "${c[@]}" | tr ' ' '\n' | grep -v '=?$' | paste -sd' ' -)" "$@" && { say "    ok  $id: $*"; return 0; }
  problema "$id: attese non rispettate (${log#"$F"/})"; return 1
}
# papri <tag> <plat> [relay|spento]: installa PBWOUT con i log aperti e aspetta la fine, senza errori, della prima sync
papri() {
  PLAT=$2; PLOG="$LG/$1_$2.log"; PKV=""
  dev_stop
  if [ "${3:-relay}" = relay ]; then
    # niente --formats: la foto tonda mandata dalla pagina dev'essere accettata lo stesso (D270)
    dev_start "$1" --page-dir "$APP/src/pkjs/config" || { problema "dev server non partito (logs/devserver_$1.log)"; return 1; }
  fi
  apri "$PLOG" "$PBWOUT" --emulator "$2" && follow "$PLOG" 90 fine_any && { sleep 1; return 0; }
  problema "prima sync non finita (${PLOG#"$F"/})"; pchiudi; return 1
}
pchiudi() { sleep 1; logs_stop; dev_stop; }
# psalva <nome> <passo JSON>...: apre la pagina, fa i passi, salva e aspetta la sync che ne segue; la risposta resta in logs/<nome>.save.json
psalva() {
  local nome=$1 n; shift
  passi_p "$LG/$nome.steps.json" "$@" "$P_DOPO" "$P_SALVA" || return 1
  n=$(n_fine "$PLOG"); PKV=""; : > "$LG/$nome.save.json"
  pagina "$PLAT" "$nome" "$LG/$nome.steps.json" || { problema "la pagina non e' arrivata in fondo (logs/${nome}_browser.out)"; return 1; }
  [ -n "$PAGHTML" ] || { problema "emu-app-config non ha aperto la pagina: Firefox ne ha usata una vecchia (logs/${nome}_emu_app_config.log)"; return 1; }
  PKV=$(grep -E '^[a-z_0-9]+=' "$LG/${nome}_browser.out" | paste -sd' ' -)      # le sole righe degli `exec`
  # adesso: dopo un altro Salva, o a dev server spento, questa risposta non c'e' piu'
  x curl -s -o "$LG/$nome.save.json" "http://127.0.0.1:$DEVPORT/save.json"
  follow "$PLOG" 120 fine_dopo "$n" || { problema "nessuna sync pulita dopo il Salva (${PLOG#"$F"/})"; return 1; }
  sleep 1
}
# pfoto <nome del Salva> <cartella in devwork> <opzioni di estrai_save.py>: le foto tonde che la pagina ha mandato, in slot<K>.raw6r
pfoto() { giudica "$ESTRAI" "$LG/$1.save.json" "$F/devwork/$2" --fmt 3 --thumb "${@:3}"; }
pscatto() { x pebble screenshot --no-open "${TGT[@]}" "$SH/$1.png" || { problema "SCATTO NON RIUSCITO (shots/$1.png)"; return 1; }; }
vista_p() { attendi 20 grep -qE " rnd: res slot=$1 src=p " "$PLOG" || { problema "la foto dello slot $1 non e' mai andata a video (${PLOG#"$F"/})"; return 1; }; }
# banda_p <riga+altezza>: dopo l'ultimo cambio di aspetto, un ridisegno della sola fascia, proprio quella
banda_vista() { awk -v b=" y=$1 " '/> look: slot=/{v=0} / rnd: fb B / && index($0, b){v=1} END{exit !v}' "$2"; }
banda_p() {
  local i
  for i in 1 2 3 4; do attendi 1 banda_vista "$1" "$PLOG" && return 0; minuto; attendi 6 banda_vista "$1" "$PLOG" && return 0; done
  problema "FASCIA $1 MAI RIDISEGNATA (${PLOG#"$F"/})"; return 1
}
pprep() { ensure_photos && ensure_serie && fai_pbw rnd_pagina "$PDEF" || { sum_line "$1" KO prep=fail; return 1; }; }
psum() {   # psum <passo> <esito> [altro]
  sum_line "$1" "$(okko "$2")" "$PKV $(kv "$PLOG" cfg_open cfg_masks n_begin ok failed del_res looks_res order_res settings_res w_look w_storage w_crc warn_pkjs err_pkjs w_err) ${*:3}"
}
step_P1() {   # una foto dalla pagina: gli stessi byte nella pagina, nel telefono, nell'orologio e sullo schermo
  local rc=0 a="$F/devwork/p1/slot0.raw6r"
  pprep P1 || return 0
  azzera
  papri p1 gabbro || { sum_line P1 KO avvio=fail; return 0; }
  if psalva p1 "$(agg "${PHOTOS[0]}" 1 "$(scatto_p p1_editor)")" "$(scatto_p p1_tessera)"; then
    vista_p 0 && fascia "$PLOG" && pscatto p1_orologio || rc=1
  else rc=1; fi
  pchiudi
  pretende P1 "$PLOG" platform=gabbro fmt=3 tessere=- dopo=0:sua tela=520x520 n_begin=1 $PBENE || rc=1
  grep -q '\[config\] masks emery: 5 font' "$PLOG" || { rc=1; problema "la pagina non ha ricevuto le maschere delle cifre di emery"; }
  pfoto p1 p1 --n 1 --slot 0 || rc=1
  giudica "$RPARSE" sync "$PLOG" 1 --slot 0 --album "$a" || rc=1                                                        # pagina = telefono = orologio
  giudica "$RPARSE" log "$PLOG" --demo "${DEMO[@]}" --album "$a" --vuole tab=1,res=2,F=2,B=1,luma=2 || rc=1          # orologio = schermo
  psum P1 $rc
}
step_P2() {   # una PNG gia' 260x260 non si ricampiona: con le opzioni di serie la pagina deve dare il file di photo_prep.py --sunlight
  local rc=0 d="$F/devwork/p2"
  pprep P2 || return 0
  mkdir -p "$d"
  x python3 -c 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").crop((150, 0, 1050, 900)).resize((260, 260), Image.LANCZOS).save(sys.argv[2], "PNG")' \
      "${PHOTOS[2]}" "$d/quadrata.png" \
    && x python3 "$REPO/tools/photo_prep.py" --out "$d" --name attesa --formats raw6r --sunlight "$d/quadrata.png" \
    || { problema "file atteso di photo_prep.py non fatto"; sum_line P2 KO attesa=fail; return 0; }
  azzera
  papri p2 gabbro || { sum_line P2 KO avvio=fail; return 0; }
  psalva p2 "$(agg "$d/quadrata.png" 1)" || rc=1
  pchiudi
  pretende P2 "$PLOG" platform=gabbro fmt=3 dopo=0:sua tela=520x520 n_begin=1 $PBENE || rc=1
  pfoto p2 p2 --n 1 --slot 0 || rc=1
  if [ ! -f "$d/slot0.raw6r" ]; then rc=1; say "    KO  nessuna foto della pagina da confrontare con photo_prep.py"
  elif cmp -s "$d/attesa.raw6r" "$d/slot0.raw6r"; then say "    ok  la pagina ha prodotto lo stesso file di photo_prep.py"
  else rc=1; problema "la foto della pagina e' diversa da quella di photo_prep.py: $(cmp -l "$d/attesa.raw6r" "$d/slot0.raw6r" 2>/dev/null | wc -l) byte su 40680"; fi
  giudica "$RPARSE" sync "$PLOG" 1 --slot 0 --album "$d/attesa.raw6r" || rc=1
  psum P2 $rc
}
step_P3() {   # foto nuova con un aspetto suo («Ora grande», Francois One); poi, da una pagina riaperta, di nuovo «come le altre»
  local rc=0 prima="" a="$F/devwork/p3/slot0.raw6r" asp='["exec", "return \"look=\" + GalPage.tiles[0].look.join()"]'
  pprep P3 || return 0
  azzera
  papri p3 gabbro || { sum_line P3 KO avvio=fail; return 0; }
  if psalva p3a "$(agg "${PHOTOS[1]}" 1 "$(scegli s_for new), $(scegli s_layout 1), $(scegli s_font 4), $(scatto_p p3_editor)")" "$asp"; then
    vista_p 0 && banda_p 133+127 && pscatto p3_orologio || rc=1
    # l'aspetto viaggia con la foto: nessun ALBUM_LOOKS
    pretende P3 "$PLOG" s_for=new look=1,4,-1,-1 dopo=0:sua n_begin=1 looks_res=- w_look_n=1 w_look=slot=0_raw=0016_lay=1_font=4_sty=0_col=0 $PBENE || rc=1
    pfoto p3a p3 --n 1 --slot 0 || rc=1
    prima=$PKV
    if psalva p3b "$asp" "$(scegli s_for 0)" '["click", "#forReset"]' '["exec", "return \"poi=\" + GalPage.tiles[0].look.join()"]'; then
      banda_p 47+102 || rc=1
      pretende P3 "$PLOG" tessere=0:sua look=1,4,-1,-1 s_for=0 poi=-1,-1,-1,-1 n_begin=1 looks_res=OK w_msg13=0 w_look_n=2 \
        w_look=slot=0_raw=0000_lay=0_font=0_sty=0_col=0 $PBENE || rc=1
      giudica "$ESTRAI" "$LG/p3b.save.json" "$F/devwork/p3b" --n 0 || rc=1
    else rc=1; fi
  else rc=1; fi
  pchiudi
  giudica "$RPARSE" sync "$PLOG" 1 --slot 0 --album "$a" || rc=1
  giudica "$RPARSE" log "$PLOG" --demo "${DEMO[@]}" --album "$a" --vuole tab=1,res=2,F=2,B=1,luma=2 || rc=1
  psum P3 $rc "prima: $prima"
}
step_P5() {   # 12 foto in quattro Salva da tre: slot scelti dalla pagina, niente rimandato, e alla fine l'album e' pieno
  local rc=0 g k n=0 t="-" files=() tre
  pprep P5 || return 0
  azzera
  papri p5 gabbro || { sum_line P5 KO avvio=fail; return 0; }
  for g in 0 1 2 3; do
    tre=()
    for k in 0 1 2; do tre+=("$(agg "$G/photos/serie_$(printf %02d $((3 * g + k))).png" $((k + 1)))"); done
    [ $g != 3 ] || tre+=('["exec", "return \"aggiungi=\" + (document.getElementById(\"add\").disabled ? \"spento\" : \"attivo\")"]' "$(scatto_p p5_pagina)")
    psalva "p5_$g" "${tre[@]}" || { rc=1; break; }
    pfoto "p5_$g" p5 --n 3 --slot "$n,$((n + 1)),$((n + 2))" || rc=1
    pretende P5 "$PLOG" "tessere=$t" n_begin=$((n + 3)) $PBENE || rc=1
    for k in 0 1 2; do [ "$t" = - ] && t="$n:sua" || t="$t,$n:sua"; n=$((n + 1)); done
  done
  pchiudi
  pretende P5 "$PLOG" aggiungi=spento "dopo=$t" n_begin=12 del_sent=- || rc=1
  for k in 0 1 2 3 4 5 6 7 8 9 10 11; do files+=("$F/devwork/p5/slot$k.raw6r"); done
  giudica "$RPARSE" sync "$PLOG" 12 --slot 0,1,2,3,4,5,6,7,8,9,10,11 --album "${files[@]}" || rc=1
  spia_pfs || rc=1
  [ $rc = 0 ] && PALBUM=p5
  psum P5 $rc
}
# il log di P4 dalla prima foto caricata dopo il Salva: prima erano a video quelle vecchie. Resta la riga d'avvio, che `log` vuole
p4_coda() { awk '/> heap main: /{print} /\[sync\] foto slot [0-9]+ OK/{v=1} /\[sync\] fine:/{w=v} w && / rnd: res /{s=1} s{print}' "$1"; }
step_P4() {   # album pieno: nello stesso Salva lo slot 5 cambia foto (la nuova copre la vecchia) e lo slot 7 si svuota
  local rc=0 k i da=p5 files=()
  pprep P4 || return 0
  if [ "$PALBUM" != p5 ] || ! emu_alive gabbro; then
    say "  P4: in questa corsa non c'e' l'album di P5: le 12 foto le mette il dev server"
    da=p4prep; sync12 $da || { sum_line P4 KO prep=fail; return 0; }
    fai_pbw rnd_pagina "$PDEF"
  fi
  PALBUM=""; st_set album ""
  for k in 0 1 2 3 4 5 6 7 8 9 10 11; do
    i="$F/devwork/p5/slot$k.raw6r"; [ $da = p5 ] || i="$F/devwork/$da/pool$k.raw6r"
    case $k in 5) i="$F/devwork/p4/slot5.raw6r" ;; 7) continue ;; esac
    files+=("$k=$i")
  done
  papri p4 gabbro || { sum_line P4 KO avvio=fail; return 0; }
  if psalva p4 "$(togli 5)" "$(agg "$G/photos/serie_12.png" 1)" "$(togli 7)" "$(scatto_p p4_pagina)"; then
    pfoto p4 p4 --n 1 --slot 5 || rc=1
    pretende P4 "$PLOG" n_begin=1 ok=5:40680:10 del_sent=7 del_res=7:OK w_storage=manifest=persist,valid=12 $PBENE || rc=1
    x pebble emu-set-time "$EPOCH" --emulator gabbro; sleep "$SETTLE"
    for i in 1 2 3 4 5 6 7 8 9 10 11; do scossa "$PLOG" || { rc=1; break; }; done       # tutte e 11 a video, la nuova compresa
    fascia "$PLOG" || rc=1
  else rc=1; fi
  pchiudi
  giudica "$RPARSE" sync "$PLOG" 1 --slot 5 --album "5=$F/devwork/p4/slot5.raw6r" || rc=1
  p4_coda "$PLOG" > "$LG/p4_dopo_gabbro.log"
  giudica "$RPARSE" log "$LG/p4_dopo_gabbro.log" --album "${files[@]}" --vuole res=11,F=11,B=1 || rc=1
  psum P4 $rc "album=$da"
  # riavvio: il file dell'orologio e l'album del telefono dicono tutti e due 11, e non riparte niente
  if papri p4_riavvio gabbro spento; then
    pchiudi
    pretende P4 "$PLOG" n_begin=0 del_sent=- estranei=- w_storage=manifest=persist,valid=11 w_crc=ok retry=- err_pkjs=0 w_err=0 || rc=1
    grep -q '\[album\] pronto (.*): 11 foto ' "$PLOG" || { rc=1; problema "dopo il riavvio il telefono non ha 11 foto"; }
  else rc=1; fi
  [ $rc = 0 ] || sum_line P4 KO "album=$da (dettagli in round.log)"
}

# ---------------------------------------------------------------- D0-D8: un telefono, due orologi (S23, D243, specifica §6)
# pypkjs tiene un localStorage per PIATTAFORMA; nell'app vera ce n'e' uno per app, lo stesso per tutti gli orologi del telefono.
# telefono <da> <a> lo porta dall'uno all'altro, a emulatori spenti (l'indice di dbm.dumb e' in memoria). Le due flash non si
# toccano: ogni orologio ricorda le sue foto. Fra D0 e D8 mai un wipe: cancella tutte le piattaforme.
DUUID=6f2dd646-a76a-44ff-8719-b012d04c79a4
telefono() {
  local da a f
  da="$(emu_datadir "$1")/localstorage"; a="$(emu_datadir "$2")/localstorage"
  x pebble kill; sleep 2
  [ -z "$(accesi)" ] || { problema "emulatore ancora acceso dopo pebble kill: il telefono non si sposta"; return 1; }
  [ -s "$da/$DUUID.dat" ] && [ -s "$da/$DUUID.dir" ] || { problema "nessun localStorage di Galleria in $da"; return 1; }
  mkdir -p "$a" || return 1
  for f in dat dir bak; do
    rm -f "${a:?}/${DUUID:?}.$f"
    [ ! -f "$da/$DUUID.$f" ] || cp -p "$da/$DUUID.$f" "$a/" || { problema "copia del localStorage non riuscita"; return 1; }
  done
  # pypkjs tiene anche una copia dell'ultimo .pbw per piattaforma (app_cache): all'avvio a freddo l'orologio rilancia la watchface e
  # partirebbe QUEL telefono, prima dell'installazione e fuori dal log. In D2 era quello della 1.2.0, che riscriveva l'album senza la tonda
  # (s23da). Nell'app vera il telefono ha una versione sola: senza la copia il primo PKJS che parte e' quello del passo
  rm -f "$(emu_datadir "$2")/app_cache/${DUUID:?}.pbw"
  say "    il telefono passa da $1 a $2: $(album_tel "$2")"
}
# album_tel <plat>: l'album nel localStorage (sola lettura): tel_foto=<slot>:<formati>,...  tel_ordine=  tel_due=<formato>:<slot>[/ord]|...
album_tel() {
  python3 - "$(emu_datadir "$1")/localstorage/$DUUID" <<'EOF'
import dbm.dumb, json, sys
try:
    with dbm.dumb.open(sys.argv[1], 'r') as d:
        a = json.loads(d[b'galleria.v1.album'])
    foto = ['%d:%s' % (k, '+'.join(sorted(p['fmts']))) for k, p in enumerate(a['photos']) if p]
    due = ['%s:%s%s' % (f, '+'.join(str(e[0]) for e in q.get('del') or []), '/ord' if q.get('ord') else '') for f, q in sorted((a.get('due') or {}).items())]
    print('tel_foto=%s tel_ordine=%s tel_due=%s' % (','.join(foto) or '-', ','.join(map(str, a['order'])) or '-', '|'.join(due) or '-'))
except Exception as exc:
    print('tel_foto=illeggibile_(%s)' % type(exc).__name__)
EOF
}
# dvuole <n>: il passo prima e' arrivato in fondo in questa corsa e nessuno ha azzerato l'emulatore
dvuole() {
  [ "$DFATTO" = $(($1 - 1)) ] && return 0
  problema "D$1 parte da dove finisce D$(($1 - 1)): lanciare D0 ... D8 insieme e in ordine"; sum_line "D$1" KO "prep=manca_D$(($1 - 1))"
  return 1
}
dsum() {
  sum_line "$1" "$(okko "$2")" "$PKV $(kv "$PLOG" ready piano n_begin ok failed altri estranei del_sent del_res order_res settings_res retry w_storage w_schema warn_pkjs err_pkjs w_err) ${*:3}"
}
# demery <passo> <vecchia|nuova> <scatto di riferimento, o -> <attese...>: il Time 2, dev server spento, sopra cio' che c'e'
demery() {
  local id=$1 rc=0 tag=${1,,} pbw="$PBWOUT" rif=$3 same=na
  [ "$2" = nuova ] || pbw="$OLD_PBW"
  shift 3
  dev_stop; PLOG="$LG/${tag}_emery.log"
  PBW="$pbw" run_install emery "${tag}_emery" 120 fine_any || { rc=1; problema "$id: sync non finita (${PLOG#"$F"/})"; }
  PKV=$(album_tel emery)
  pretende "$id" "$PLOG" install=ok retry=- failed=- w_crc=ok err_pkjs=0 w_err=0 "$@" || rc=1
  [ "$COLD" = 1 ] && warm emery
  tf24 emery
  if ! shot emery "${tag}_emery.png"; then rc=1; problema "scatto ${tag}_emery.png: $SHOTRES"
  elif [ "$rif" = - ]; then :
  elif pixeq "$SH/$rif" "$SH/${tag}_emery.png"; then same=1; say "    ok  scatto uguale a $rif"
  else same=0; rc=1; problema "scatto diverso da $rif: $(pxdiff "$SH/$rif" "$SH/${tag}_emery.png")"; fi
  dsum "$id" $rc "$(shotkv "${tag}_emery.png") rif=$rif uguale=$same"
  DFATTO=${id#D}
}
SLOTR=3                                  # le foto del Time 2 stanno in 0, 1 e 2; la tonda va nel primo slot libero
step_D0() {   # la 1.2.0 pubblicata, tre foto e impostazioni proprie. Solo raw6: e' cio' che lascia nell'album la pagina vera
  local rc=0 noto same=na
  ensure_photos && ensure_serie && fai_pbw pulita || { sum_line D0 KO prep=fail; return 0; }
  azzera
  dev_start d0 --formats raw6 --album "${PHOTOS[@]}" --settings "$F4_SETTINGS" || { problema "dev server non partito (logs/devserver_d0.log)"; sum_line D0 KO devserver=fail; return 0; }
  PLOG="$LG/d0_emery.log"
  if PBW="$OLD_PBW" run_install emery d0_emery 180 sync_done 3; then DFATTO=0; else rc=1; problema "D0: le tre foto non sono arrivate"; fi
  dev_stop; PKV=$(album_tel emery)
  pretende D0 "$PLOG" install=ok n_begin=3 ok_slots=0,1,2 failed=- settings_res=OK tel_foto=0:1,1:1,2:1 tel_ordine=0,1,2 tel_due=- err_pkjs=0 w_err=0 || rc=1
  warm emery; tf24 emery
  if ! shot emery d0_emery.png; then rc=1; problema "scatto d0_emery.png: $SHOTRES"
  elif noto=$(px_noto f4_emery.png); then       # stesse foto e stesse impostazioni di F4
    if [ "$(pxsha "$SH/d0_emery.png")" = "$noto" ]; then same=1; say "    ok  scatto uguale all'impronta nota di F4"
    else same=0; rc=1; problema "scatto diverso dall'impronta nota di F4 ($noto)"; fi
  else say "    --  scatto NON confrontato con F4: nessuna impronta per questa ora fissa"
  fi
  dsum D0 $rc "$(shotkv d0_emery.png) rif=f4_noto uguale=$same"
}
step_D1() {   # stesso telefono, Round 2 nuovo di scatola: le tre foto non gli si mandano; dalla pagina se ne aggiunge una tonda
  local rc=0
  dvuole 1 || return 0
  fai_pbw pulita && telefono emery gabbro && papri d1 gabbro || { sum_line D1 KO avvio=fail; return 0; }
  pretende D1 "$PLOG" altri=0,1,2 estranei=- n_begin=0 del_sent=- failed=- retry=- settings_res=OK w_msg10=0 err_pkjs=0 w_err=0 || rc=1
  # prima di aggiungere: tre foto nell'album e nessuna per questo orologio, e il contatore lo dice; scatto con l'Aiuto aperto
  if psalva d1 '["exec", "return \"nessuna=\" + (/none for this watch/.test(document.getElementById(\"photosCap\").textContent) ? 1 : 0)"]' \
      '["click", "#helpBtn"]' "$(scatto_p d1_prima)" '["click", "#helpBtn"]' "$(agg "$G/photos/serie_04.png" 1)" "$(scatto_p d1_pagina)"; then
    DFATTO=1
    sleep "$GRACE"; PKV="$PKV $(album_tel gabbro)"
    # la foto di questo orologio davanti, quelle dell'altro in fondo (D268); le tre del Time 2 restano nell'album
    pretende D1 "$PLOG" platform=gabbro fmt=3 tessere=0:altro,1:altro,2:altro nessuna=1 dopo=$SLOTR:sua,0:altro,1:altro,2:altro tela=520x520 altri=0,1,2 \
      n_begin=1 del_sent=- tel_foto=0:1,1:1,2:1,$SLOTR:3 tel_due=- $PBENE || rc=1
    pfoto d1 d1 --n 1 --slot $SLOTR || rc=1
  else rc=1; fi
  pchiudi
  giudica "$RPARSE" sync "$PLOG" 1 --slot $SLOTR --album "$SLOTR=$F/devwork/d1/slot$SLOTR.raw6r" || rc=1
  dsum D1 $rc
}
step_D2() {   # il Time 2, aggiornato sopra la 1.2.0: niente ritrasmesso, la tonda mai mandata, ordine non rimandato (il suo non e' cambiato)
  dvuole 2 || return 0
  fai_pbw pulita && telefono gabbro emery || { sum_line D2 KO avvio=fail; return 0; }
  demery D2 nuova d0_emery.png n_begin=0 altri=$SLOTR estranei=- del_sent=- order_res=- settings_res=- looks_res=- \
    w_storage=manifest=persist,valid=3 tel_foto=0:1,1:1,2:1,$SLOTR:3 tel_due=-
}
step_D3() {   # con il Round 2 collegato si toglie la foto 1, che e' del Time 2: al Round 2 non si dice niente, e resta da dire al Time 2
  local rc=0
  dvuole 3 || return 0
  fai_pbw pulita && telefono emery gabbro && papri d3 gabbro || { sum_line D3 KO avvio=fail; return 0; }
  if psalva d3 "$(togli 1)" "$(scatto_p d3_pagina)"; then
    DFATTO=3
    sleep "$GRACE"; PKV="$PKV $(album_tel gabbro)"
    pretende D3 "$PLOG" platform=gabbro fmt=3 tessere=$SLOTR:sua,0:altro,1:altro,2:altro badge1=Time2 su1=spenta msg1=Time2 \
      dopo=$SLOTR:sua,0:altro,2:altro altri=0,2 estranei=- n_begin=0 del_sent=- order_res=- settings_res=- \
      w_storage=manifest=persist,valid=1 tel_foto=0:1,2:1,$SLOTR:3 tel_due=1:1/ord $PBENE || rc=1
    giudica "$ESTRAI" "$LG/d3.save.json" "$F/devwork/d3" --n 0 || rc=1
  else rc=1; fi
  pchiudi
  dsum D3 $rc
}
step_D4() {   # il Time 2 si ricollega: una eliminazione sola, quella
  dvuole 4 || return 0
  fai_pbw pulita && telefono gabbro emery || { sum_line D4 KO avvio=fail; return 0; }
  demery D4 nuova - n_begin=0 altri=$SLOTR estranei=- del_sent=1 del_res=1:OK order_res=OK settings_res=- \
    w_storage=manifest=persist,valid=3 tel_foto=0:1,2:1,$SLOTR:3 tel_due=-
}
step_D5() {   # si torna alla 1.2.0: le due foto del Time 2 ci sono, niente parte; la tonda non la conosce, e alla prima scrittura la perde
  dvuole 5 || return 0
  demery D5 vecchia d4_emery.png n_begin=0 del_sent=- settings_res=- w_storage=manifest=persist,valid=2 tel_foto=0:1,2:1 tel_due=-
}
# D6-D8: lo SLOT CONTESO. Fino a D5 i due orologi usano slot diversi, e un'eliminazione mandata all'orologio sbagliato non si vedrebbe
step_D6() {   # il Time 2 di nuovo avanti: dalla pagina due foto, negli slot 1 e 3. Il telefono non sa piu' che nel 3 il Round 2 ha la sua tonda
  local rc=0
  dvuole 6 || return 0
  fai_pbw pulita && papri d6 emery || { sum_line D6 KO avvio=fail; return 0; }
  if psalva d6 "$(agg "$G/photos/serie_05.png" 1)" "$(agg "$G/photos/serie_06.png" 2)"; then
    DFATTO=6
    sleep "$GRACE"; PKV="$PKV $(album_tel emery)"
    pretende D6 "$PLOG" platform=emery fmt=1 tessere=0:sua,2:sua dopo=0:sua,2:sua,1:sua,$SLOTR:sua altri=- estranei=- n_begin=2 \
      ok=1:34200:9,$SLOTR:34200:9 del_sent=- w_storage=manifest=persist,valid=2 tel_foto=0:1,1:1,2:1,$SLOTR:1 tel_due=- $PBENE || rc=1
    giudica "$ESTRAI" "$LG/d6.save.json" "$F/devwork/d6" --n 2 --slot "1,$SLOTR" --fmt 1 --thumb || rc=1
  else rc=1; fi
  pchiudi
  dsum D6 $rc
}
step_D7() {   # il Round 2: nello slot 3 ha la sua tonda, il telefono una foto del Time 2. Si toglie quella, e la tonda resta; poi la tonda
  local rc=0
  dvuole 7 || return 0
  fai_pbw pulita && telefono emery gabbro && papri d7 gabbro || { sum_line D7 KO avvio=fail; return 0; }
  pretende D7 "$PLOG" altri=0,1,2,$SLOTR estranei=$SLOTR n_begin=0 del_sent=- w_storage=manifest=persist,valid=1 failed=- retry=- err_pkjs=0 w_err=0 || rc=1
  if psalva d7a "$(scatto_p d7_pagina)" "$(togli $SLOTR)"; then
    sleep "$GRACE"; PKV="$PKV $(album_tel gabbro)"
    # la ✕ vale per il Time 2: al Round 2 non parte niente, e la sua tonda e' ancora li'
    pretende D7 "$PLOG" platform=gabbro fmt=3 tessere=0:altro,2:altro,1:altro,$SLOTR:altro badge$SLOTR=Time2 msg$SLOTR=Time2 dopo=0:altro,2:altro,1:altro \
      altri=0,1,2 estranei=$SLOTR n_begin=0 del_sent=- order_res=- tel_foto=0:1,1:1,2:1 tel_due=1:$SLOTR/ord $PBENE || rc=1
    if psalva d7b "$(togli $SLOTR)"; then
      DFATTO=7
      sleep "$GRACE"; PKV="$PKV $(album_tel gabbro)"
      # adesso la tonda ha la sua tessera, e la ✕ la toglie davvero; cio' che aspetta il Time 2 non si tocca
      pretende D7 "$PLOG" tessere=0:altro,2:altro,1:altro,$SLOTR:orologio dopo=0:altro,2:altro,1:altro altri=0,1,2 estranei=- n_begin=0 \
        del_sent=$SLOTR del_res=$SLOTR:OK tel_foto=0:1,1:1,2:1 tel_due=1:$SLOTR/ord $PBENE || rc=1
    else rc=1; fi
  else rc=1; fi
  pchiudi
  spia_pfs || rc=1
  dsum D7 $rc
}
step_D8() {   # il Time 2 perde la foto 3, solo quella: le altre tre restano
  dvuole 8 || return 0
  fai_pbw pulita && telefono gabbro emery || { sum_line D8 KO avvio=fail; return 0; }
  demery D8 nuova - n_begin=0 altri=- estranei=- del_sent=$SLOTR del_res=$SLOTR:OK order_res=OK settings_res=- \
    w_storage=manifest=persist,valid=4 tel_foto=0:1,1:1,2:1 tel_due=-
}

# ---------------------------------------------------------------- main
chiudi() {
  local XLOG=""                                  # nel trap e' ancora quella del comando interrotto: gli si scriverebbe sopra
  if [ -n "$COREPID" ]; then kill -TERM "$COREPID" 2>/dev/null; wait "$COREPID" 2>/dev/null; COREPID=""; fi
  cfg_stop; logs_stop; dev_stop; fw_chiudi
  x pebble kill; sleep 2
  local left; left=$(leftovers)
  [ -z "$left" ] || { say "processi residui dopo pebble kill:"; echo "$left" | tee -a "$F/round.log"; }
  find "$W" -name '.lock-waf*' -delete 2>/dev/null      # contengono tutto l'ambiente della shell
  write_summary
}
# passo_ko <passo>: la sua riga di SUMMARY (R6 ne ha due) dice KO, o non c'e'
passo_ko() { [ -f "$F/summary.d/$1.txt" ] || return 0; cat "$F/summary.d/$1.txt" "$F/summary.d/$1_ora.txt" 2>/dev/null | grep -qE '^[A-Z0-9]+(_ora)? KO( |$)'; }
T0=$SECONDS
say "=== gate_round label=$L passi: ${PASSI[*]} (tool $TOOLVER, SDK $SDKV, pypkjs $PYPKJS, EPOCH=$EPOCH $(date -d @"$EPOCH" '+%F %T'), run $RUN_ID)"
stop2() { say "NON PARTITO: $*"; exit 2; }
case "${TMPDIR:-/tmp}" in /tmp|/tmp/) ;; *) stop2 "TMPDIR=$TMPDIR: il tool tiene li' lo stato degli emulatori, serve /tmp" ;; esac
[ -n "${DISPLAY:-}" ] || stop2 "DISPLAY non impostato"
vivi=$(accesi | paste -sd' ' -)
[ -z "$vivi" ] || stop2 "c'e' gia' un emulatore acceso ($vivi): il gate lo vuole in esclusiva. Se e' tuo: pebble kill"
port_busy "$DEVPORT" && stop2 "porta $DEVPORT occupata: un dev server acceso cambierebbe gli scatti"
for s in "$RPARSE" "$LPARSE" "$HERE/gen_tinte.py" "$HERE/foglio.py" "$ESTRAI"; do python3 "$s" --selftest || { echo "FALLITO $s"; break; }; done > "$LG/selftest.out" 2>&1
grep -q '^FALLITO ' "$LG/selftest.out" && stop2 "autotest falliti (logs/selftest.out)"
# mai toccare il QEMU di release di un altro (o di una corsa uccisa con SIGKILL): lo decide chi lancia
case " ${PASSI[*]} " in *" R6 "*) [ ! -f "$G/fw/gabbro-$FWPORT/pids" ] || stop2 "gabbro-$FWPORT di fw_release.sh c'e' gia': tools/gate/fw_release.sh stato, poi stop gabbro-$FWPORT" ;; esac
case " ${PASSI[*]}" in *" P"[1-5]*|*" D"[0-8]*)
  for s in firefox geckodriver; do command -v $s >/dev/null || stop2 "manca $s: i passi P e D aprono la pagina vera"; done ;; esac
case " ${PASSI[*]}" in *" D"[0-8]*)
  [ -f "$OLD_PBW" ] || stop2 "manca il .pbw della 1.2.0: $OLD_PBW (GATE_OLD_PBW)"
  [ -n "${GATE_OLD_PBW:-}" ] || [ "$(sha256sum "$OLD_PBW" | cut -d' ' -f1)" = "$OLD_SHA" ] || stop2 "$OLD_PBW non e' il file congelato della 1.2.0" ;; esac
[ -f "$REPO/tools/round_geom.py" ] || stop2 "manca tools/round_geom.py"
# interruzione: bash aspetta la fine del comando in corso, poi passa di qui; niente riga ESITO
trap 'trap - INT TERM; say "interrotto: chiudo log, dev server ed emulatori"; chiudi; say "=== fine gate_round label=$L (interrotto)"; exit 130' INT TERM
copy_apps
for s in "${DEMO[@]}"; do [ -f "$s" ] || stop2 "manca $s"; done
for s in "${PASSI[@]}"; do
  t=$SECONDS; n=$PROBLEMS
  rm -f "$F/summary.d/$s.txt" "$F/summary.d/${s}_ora.txt"
  say "--- passo $s"
  "step_$s"
  case $s in T[0-6]) spia_pfs ;; esac
  # l'esito del gate conta i problemi: un passo non riuscito che non ne ha scritto nessuno non deve uscire verde
  [ "$PROBLEMS" != "$n" ] || ! passo_ko "$s" || problema "PASSO $s KO (o senza riga in SUMMARY) senza un problema scritto: guardare il log qui sopra"
  say "--- fine $s: $((PROBLEMS - n)) problemi ($((SECONDS - t)) s)"
done
chiudi
# un crash che non ha cambiato ne' sync ne' scatti: si cerca nei log di questa corsa (quelli di R1 e RL li ha guardati gate_core.sh)
while IFS= read -r f; do problema "APP FAULT in ${f#"$F"/}"; done < <(find "$LG" -name '*.log*' -newer "$STARTED" -exec grep -l 'App fault' {} +)
say "SUMMARY.txt:"; sed 's/^/    /' "$F/SUMMARY.txt" | cut -c1-400 | tee -a "$F/round.log"
say "=== fine gate_round label=$L in $((SECONDS - T0)) s"
say "ESITO: $PROBLEMS problemi (passi: ${PASSI[*]}${SALTATI:+; SALTATI:$SALTATI})"
[ "$PROBLEMS" = 0 ]
