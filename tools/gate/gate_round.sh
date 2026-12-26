#!/usr/bin/env bash
# gate_round.sh <etichetta> [passo...]      passi: R1 RL R2 R3 R4 R5 R6 (nessuno = tutti, in quest'ordine)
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
#   R6  R2 sul firmware di una release piu' nuova (fw_release.sh). Senza immagini il passo si SALTA, e l'esito lo dice; se pero'
#       R6 o la cartella (GATE_FW_IMG) sono chiesti per nome, e' un problema
# Variabili: GATE_ROOT, GATE_EPOCH, GATE_SETTLE, GATE_GRACE come gli altri script (GATE_PLATS non conta: qui e' sempre gabbro);
#   GATE_FW_IMG    cartella con le due immagini sdkshell_qemu_gabbro_* di R6
#   GATE_FORMATS   formati del dev server (di serie raw6,raw1,raw6r: album con tre formati per foto; oppure raw6r)
# Uscite in $GATE_ROOT/<etichetta>/round/: round.log (tutto, comandi compresi), logs/, shots/, pbw/, SUMMARY.txt; R1 e RL scrivono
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
PASSI=("$@"); [ ${#PASSI[@]} -gt 0 ] && PERNOME=1 || { PERNOME=0; PASSI=(R1 RL R2 R3 R4 R5 R6); }     # PERNOME: passi chiesti per nome
for s in "${PASSI[@]}"; do
  case $s in R[1-6]|RL) ;; *) echo "gate_round.sh: passo sconosciuto: $s (R1 RL R2 R3 R4 R5 R6)"; exit 2 ;; esac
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
azzera() { emu_reset; st_set album ""; TGT=(--emulator gabbro); }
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
  giudica "$RPARSE" scatto "${DEMO[1]}" "$OUT/shots/v_d1_gabbro.png" 107 259 || rc=1
  giudica "$RPARSE" scatto "${DEMO[0]}" "$OUT/shots/v_d0_gabbro.png" 107 259 || rc=1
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
  # le fasce che si devono vedere, e nessun'altra: senza e con la Quick View (ui_time.c fino al blocco 3; FASCE di round_parse.py)
  case $l in 1) fasce=118+142,0+81 ;; 2) fasce=154+106,55+106 ;; *) fasce=0+106 ;; esac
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
  PBW="$PBWOUT" run_install gabbro "${tag}_gabbro" 240 sync_done 12 || { rc=1; problema "sync delle 12 foto non finita"; }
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
  PBW="$PBWOUT" run_install gabbro r4_gabbro 150 sync_done 4 || { rc=1; problema "sync delle 4 foto sostituite non finita"; }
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

# ---------------------------------------------------------------- main
chiudi() {
  local XLOG=""                                  # nel trap e' ancora quella del comando interrotto: gli si scriverebbe sopra
  if [ -n "$COREPID" ]; then kill -TERM "$COREPID" 2>/dev/null; wait "$COREPID" 2>/dev/null; COREPID=""; fi
  logs_stop; dev_stop; fw_chiudi
  x pebble kill; sleep 2
  local left; left=$(leftovers)
  [ -z "$left" ] || { say "processi residui dopo pebble kill:"; echo "$left" | tee -a "$F/round.log"; }
  find "$W" -name '.lock-waf*' -delete 2>/dev/null      # contengono tutto l'ambiente della shell
  write_summary
}
T0=$SECONDS
say "=== gate_round label=$L passi: ${PASSI[*]} (tool $TOOLVER, SDK $SDKV, pypkjs $PYPKJS, EPOCH=$EPOCH $(date -d @"$EPOCH" '+%F %T'), run $RUN_ID)"
stop2() { say "NON PARTITO: $*"; exit 2; }
case "${TMPDIR:-/tmp}" in /tmp|/tmp/) ;; *) stop2 "TMPDIR=$TMPDIR: il tool tiene li' lo stato degli emulatori, serve /tmp" ;; esac
[ -n "${DISPLAY:-}" ] || stop2 "DISPLAY non impostato"
vivi=$(accesi | paste -sd' ' -)
[ -z "$vivi" ] || stop2 "c'e' gia' un emulatore acceso ($vivi): il gate lo vuole in esclusiva. Se e' tuo: pebble kill"
port_busy "$DEVPORT" && stop2 "porta $DEVPORT occupata: un dev server acceso cambierebbe gli scatti"
python3 "$RPARSE" --selftest > "$LG/selftest.out" 2>&1 && python3 "$LPARSE" --selftest >> "$LG/selftest.out" 2>&1 || stop2 "autotest falliti (logs/selftest.out)"
# mai toccare il QEMU di release di un altro (o di una corsa uccisa con SIGKILL): lo decide chi lancia
case " ${PASSI[*]} " in *" R6 "*) [ ! -f "$G/fw/gabbro-$FWPORT/pids" ] || stop2 "gabbro-$FWPORT di fw_release.sh c'e' gia': tools/gate/fw_release.sh stato, poi stop gabbro-$FWPORT" ;; esac
[ -f "$REPO/tools/round_geom.py" ] || stop2 "manca tools/round_geom.py"
# interruzione: bash aspetta la fine del comando in corso, poi passa di qui; niente riga ESITO
trap 'trap - INT TERM; say "interrotto: chiudo log, dev server ed emulatori"; chiudi; say "=== fine gate_round label=$L (interrotto)"; exit 130' INT TERM
copy_apps
for s in "${DEMO[@]}"; do [ -f "$s" ] || stop2 "manca $s"; done
for s in "${PASSI[@]}"; do
  t=$SECONDS; n=$PROBLEMS
  say "--- passo $s"
  "step_$s"
  say "--- fine $s: $((PROBLEMS - n)) problemi ($((SECONDS - t)) s)"
done
chiudi
# un crash che non ha cambiato ne' sync ne' scatti: si cerca nei log di questa corsa (quelli di R1 e RL li ha guardati gate_core.sh)
while IFS= read -r f; do problema "APP FAULT in ${f#"$F"/}"; done < <(find "$LG" -name '*.log*' -newer "$STARTED" -exec grep -l 'App fault' {} +)
say "SUMMARY.txt:"; sed 's/^/    /' "$F/SUMMARY.txt" | cut -c1-400 | tee -a "$F/round.log"
say "=== fine gate_round label=$L in $((SECONDS - T0)) s"
say "ESITO: $PROBLEMS problemi (passi: ${PASSI[*]}${SALTATI:+; SALTATI:$SALTATI})"
[ "$PROBLEMS" = 0 ]
