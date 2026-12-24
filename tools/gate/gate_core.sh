#!/usr/bin/env bash
# gate_core.sh <etichetta> <passo>...      (passo "all" = tutti)
#
# Gate ripetibile di Galleria: gli STESSI passi prima e dopo un cambio (tool, SDK, firmware, sorgenti), per
# confrontare numeri, log e screenshot con compare.py. Istruzioni e riferimenti: README.md qui accanto.
#   env       versioni di tool, SDK, QEMU, gcc
#   tests     make -C apps/galleria/test (nel repo: non tocca file tracciati)
#   builds    build delle 3 app su una COPIA (work/<etichetta>/apps): size -A, nm, header, manifest del .pbw
#   small     hello-emery e heapprobe in emulatore
#   default   Galleria senza define: log di 75 s + screenshot
#   variants  18 varianti con GALLERIA_DEFINES: log di avvio + screenshot a ora fissa; stati dinamici su 3 varianti
#   seed      persist (DEBUG_SEED) + scossa (emu-tap) + build M (TIMING/HEAP) che rilegge il persist
#   btoff     emu-bt-connection, solo emery (ULTIMO: puo' lasciare l'emulatore irraggiungibile), poi pebble kill
#   redo      rifa' solo le coppie variante:piattaforma di GATE_REDO="d1:emery l2_anton:flint ..." (kill + wipe prima)
# Scatti con emery e flint: default + variants = 72, tutti a ora fissa (sono i «72 su 72»); seed ne aggiunge 6, di cui
# i 4 seed_*_tap*.png presi all'ora del PC (possono cambiare da una corsa all'altra). Il riferimento s18c ne ha 78.
# Variabili: GATE_ROOT (cartella delle uscite, di serie ~/galleria-gate/gate), GATE_PLATS (di serie "emery flint";
#   le parti legate a una piattaforma si saltano se manca dall'elenco), GATE_EPOCH, GATE_EPOCH_PM, GATE_LOGSECS,
#   GATE_SETTLE, GATE_REDO. Uscite in $GATE_ROOT/<etichetta>/ ; con btoff a fine corsa crea <etichetta>/CORE_DONE.
# Esito: ultima riga «ESITO: N problemi»; uscita 0 solo con N = 0 (1 = problemi, 2 = argomenti o GATE_PLATS
#   sbagliati, 130 = interrotta: in quel caso la riga ESITO non c'e').
# Emulatore ESCLUSIVO: nessun altro deve usare pebble/emulatore mentre gira.
#
# Portato nel repo il 24/12/2026 (S20) dallo script del 21/11/2026. I rami per il pebble-tool 5.0.40 (TOOL_OLD, scatto
# da --phone localhost) NON ci sono piu': serve un tool >= 5.1, che non rimette l'ora del PC a ogni comando.
#
# INSIDIE ancora vere:
#  1. dopo un AVVIO A FREDDO (kill/wipe + primo install) i primi emu-steps/emu-set-time possono andare a vuoto con
#     rc 0 (tre volte su tre con il tool 5.0.40, 0 su 2 con il 5.2.0: troppo poco per dirla superata) -> warm(): un
#     giro a perdere, e shot_at verifica con una sonda che i comandi abbiano effetto;
#  2. il firmware applica e ridisegna un cambio d'ora con ~1 s di ritardo -> scatto dopo SETTLE secondi;
#  3. emu-set-content-size porta al launcher («Watchfaces»): la dimensione vale al riavvio dell'app -> reinstall;
#  4. il formato 12/24 h resta nella flash dell'emulatore fra un avvio e l'altro -> lo si fissa a ogni variante;
#  5. una watchface a MINUTE_UNIT NON viene ridisegnata se l'ora salta di un numero ESATTO di ore (stesso minuto:
#     09:08 -> 10:08 resta 09:08 fino al cambio di minuto; fw 4.33.2 e 4.44.3) -> la sonda sta un'ora e UN MINUTO
#     prima dell'ora fissa;
#  6. la copia in work/<etichetta>/apps si fa UNA volta e poi si riusa: dopo un cambio dei sorgenti serve
#     un'etichetta nuova. In una copia MAI `pebble clean` (cancella il build/ dell'originale): pwd e rm -rf build;
#  7. lo stato dell'emulatore si legge da /tmp/pb-emulator.json: lanciare senza un TMPDIR diverso da /tmp;
#  8. il "+256" dei riepiloghi e' la costante dell'SDK 4.33.1, tenuta per il confronto con i riferimenti: con il 4.44 il
#     «Total footprint in RAM» vero e' in memory_usage.txt.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
. "$REPO/tools/pebble-env.sh"
export PYTHONWARNINGS=ignore
G="${GATE_ROOT:-$HOME/galleria-gate/gate}"
mkdir -p "$G" && G="$(cd "$G" && pwd)" || { echo "GATE_ROOT non utilizzabile: $G"; exit 2; }
read -r -d '' -a PLATS <<< "${GATE_PLATS:-emery flint}"
# GATE_PLATS sbagliata (vuota, con virgole, piattaforma non dell'app) = passi saltati in silenzio: ci si ferma qui
python3 - "$REPO/apps/galleria/package.json" ${PLATS[@]+"${PLATS[@]}"} <<'EOF' || exit 2
import json, sys
ok = json.load(open(sys.argv[1], encoding='utf-8'))['pebble']['targetPlatforms']
bad = [p for p in sys.argv[2:] if p not in ok]
if bad or not sys.argv[2:]:
    sys.exit('GATE_PLATS non valida: %s (nomi separati da SPAZI, fra: %s)' % (' '.join(map(repr, bad)) or 'vuota', ' '.join(ok)))
EOF
L="${1:?uso: gate_core.sh <etichetta> <passo>... | all}"; shift
OUT="$G/$L"; W="$G/work/$L"
EPOCH="${GATE_EPOCH:-1795252080}"        # ora fissa degli screenshot: 21/11/2026 10:08:00 locale (uguale per ogni corsa)
EPOCH_PM="${GATE_EPOCH_PM:-1795295280}"  # 21/11/2026 22:08:00 locale, per il formato 12 h ("PM")
STEPS=6532
LOGSECS="${GATE_LOGSECS:-20}"
SETTLE="${GATE_SETTLE:-3}"
mkdir -p "$OUT/build" "$OUT/shots" "$OUT/logs" "$G/work"

say() { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$OUT/gate.log"; }
# bad <testo>: come say, ma conta il problema (riga ESITO finale e uscita 1)
PROBLEMS=0
bad() { PROBLEMS=$((PROBLEMS + 1)); say "$*"; }
has_plat() { case " ${PLATS[*]} " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# plats_of <elenco>: le piattaforme di una variante che sono in GATE_PLATS ("tutte" = GATE_PLATS)
plats_of() {
  [ "$1" = tutte ] && { echo "${PLATS[*]}"; return; }
  local p o=""; for p in $1; do has_plat "$p" && o="$o $p"; done; echo "${o# }"
}

TOOLVER="$(pebble --version 2>/dev/null | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | head -1)"

SDKCUR="$HOME/.local/share/pebble-sdk/SDKs/current"
TC="$SDKCUR/toolchain/arm-none-eabi/bin"
if [ ! -x "$TC/arm-none-eabi-size" ]; then
  f="$(find "$SDKCUR/" -name arm-none-eabi-size -type f 2>/dev/null | head -1)"
  [ -n "$f" ] && TC="$(dirname "$f")"
fi

# ---------------------------------------------------------------- env
step_env() {
  {
    echo "== data: $(date -Is)"; echo "== label: $L"
    echo "== pebble --version"; pebble --version
    echo "== pebble sdk list"; pebble sdk list
    echo "== SDK attivo: $(readlink -f "$SDKCUR")"
    echo "== TC: $TC"
    echo "== qemu"; "$PEBBLE_QEMU_PATH" --version 2>&1 | head -2
    echo "== gcc"; "$TC/arm-none-eabi-gcc" --version 2>&1 | head -1
    echo "== python3 / node"; python3 --version; node --version
    echo "== uv tool"; uv tool list 2>&1 | head -5
    echo "== python del tool"; "$HOME/.local/share/uv/tools/pebble-tool/bin/python" -V 2>&1
    echo "== pypkjs / libpebble2"; "$HOME/.local/share/uv/tools/pebble-tool/bin/python" -c "import importlib.metadata as m; [print(n, m.version(n)) for n in ('pebble-tool','pypkjs','libpebble2','pillow','websockify','sh','pypng','freetype-py')]"
    echo "== altre dipendenze"; uv pip freeze --python "$HOME/.local/share/uv/tools/pebble-tool/bin/python" 2>/dev/null | grep -iE 'quickjs|stpyv8|dateutil|oauthlib|gevent|cobs|requests==' 2>&1
    echo "== EPOCH=$EPOCH ($(date -d @"$EPOCH" -Is))  EPOCH_PM=$EPOCH_PM  SETTLE=$SETTLE  PLATS=${PLATS[*]}"
  } > "$OUT/env.txt" 2>&1
  say "env -> $OUT/env.txt (tool $TOOLVER)"
}

# ---------------------------------------------------------------- tests
step_tests() {
  local t0=$SECONDS
  ( cd "$REPO/apps/galleria" && make -C test > "$OUT/logs/make_test.log" 2>&1 ); local rc=$?
  say "tests: make -C test rc=$rc in $((SECONDS - t0)) s (log logs/make_test.log)"
  [ $rc = 0 ] || bad "TEST FALLITI: make -C test rc=$rc"
  ( cd "$REPO" && git status --short ) > "$OUT/logs/git_status_after_tests.txt" 2>&1
}

# ---------------------------------------------------------------- copia delle app
copy_apps() {
  if [ -d "$W/apps" ]; then
    [ -f "$W/apps/galleria/package.json" ] || { say "ERRORE: copia incompleta in $W/apps: usare un'altra etichetta"; exit 1; }
    say "copia gia' presente: $W/apps (la riuso)"; return 0
  fi
  # si copia in una cartella provvisoria: "apps" esiste solo se la copia e' intera
  local tmp="$W/apps.tmp.$$"
  mkdir -p "$tmp"
  # comando rsync del CLAUDE.md di radice, un'app alla volta ('/*.log' vale per la radice di ciascuna)
  local a
  for a in "$REPO"/apps/*/; do
    rsync -a --exclude build --exclude build_s8 --exclude node_modules --exclude '*.pbw' --exclude '/*.log' \
      --exclude '.lock-waf*' "$a" "$tmp/$(basename "$a")/" || { say "ERRORE: rsync di $a"; exit 1; }
  done
  mv "$tmp" "$W/apps" || { say "ERRORE: mv di $tmp"; exit 1; }
  say "copiate le app in $W/apps: $(find "$W/apps" -type f | wc -l) file"
}

# build_app <app> <tag> <defines>  -> rc; log in build/<app>_<tag>.log
build_app() {
  local app=$1 tag=$2 defs=$3 rc
  ( cd "$W/apps/$app" && GALLERIA_DEFINES="$defs" pebble build > "$OUT/build/${app}_${tag}.log" 2>&1 ); rc=$?
  local nwarn; nwarn=$(grep -ciE 'warning' "$OUT/build/${app}_${tag}.log")
  say "build $app [$tag] defs='$defs' rc=$rc warning=$nwarn"
  [ $rc = 0 ] || bad "BUILD FALLITA $app [$tag] (log build/${app}_${tag}.log)"
  return $rc
}

# describe_build <app> <tag>: numeri e impronte della build corrente
describe_build() {
  local app=$1 tag=$2 d="$W/apps/$1/build" o="$OUT/build/${1}_${2}"
  mkdir -p "$o"
  grep -A6 "MEMORY USAGE" "$OUT/build/${app}_${tag}.log" > "$o/memory_usage.txt" 2>/dev/null
  local p
  for p in "${PLATS[@]}"; do
    [ -f "$d/$p/pebble-app.elf" ] || continue
    "$TC/arm-none-eabi-size" -A "$d/$p/pebble-app.elf" > "$o/size_$p.txt" 2>&1
    "$TC/arm-none-eabi-nm" -S --size-sort -td "$d/$p/pebble-app.elf" > "$o/nm_$p.txt" 2>&1
    "$TC/arm-none-eabi-objdump" -h "$d/$p/pebble-app.elf" > "$o/sections_$p.txt" 2>&1
    xxd -l 192 "$d/$p/pebble-app.bin" > "$o/header_$p.hex" 2>&1
    {
      echo "bin $(stat -c %s "$d/$p/pebble-app.bin") B sha256 $(sha256sum < "$d/$p/pebble-app.bin" | cut -c1-16)"
      [ -f "$d/$p/app_resources.pbpack" ] && echo "pbpack $(stat -c %s "$d/$p/app_resources.pbpack") B sha256 $(sha256sum < "$d/$p/app_resources.pbpack" | cut -c1-16)"
      awk '$1==".text"||$1==".data"||$1==".bss"{s+=$2; printf "%s=%s ", $1, $2} END{printf "-> statico(text+data+bss)=%d  +256=%d\n", s, s+256}' "$o/size_$p.txt"
    } > "$o/summary_$p.txt"
    say "  $app/$p: $(tr '\n' ' ' < "$o/summary_$p.txt")"
  done
  local pbw; pbw=$(ls "$d"/*.pbw 2>/dev/null | head -1)
  if [ -n "$pbw" ]; then
    cp "$pbw" "$OUT/build/${app}_${tag}.pbw"
    unzip -l "$pbw" > "$o/pbw_listing.txt" 2>&1
    mkdir -p "$o/pbw"; ( cd "$o/pbw" && unzip -o -q "$pbw" 'appinfo.json' 'manifest.json' '*/manifest.json' 'pebble-js-app.js' 2>/dev/null )
    say "  $app pbw: $(stat -c %s "$pbw") B"
  fi
}

step_builds() {
  copy_apps
  local app
  for app in hello-emery heapprobe galleria; do
    build_app "$app" clean "" && describe_build "$app" clean
  done
}

# ---------------------------------------------------------------- emulatore: primitive
# pixeq <a.png> <b.png>: 0 se i pixel sono uguali
pixeq() { python3 -c "
import sys
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB'); b=Image.open(sys.argv[2]).convert('RGB')
sys.exit(0 if a.size==b.size and a.tobytes()==b.tobytes() else 1)" "$1" "$2"; }

# emu_alive <plat>: 0 se il QEMU registrato e' vivo
emu_alive() { python3 -c "
import json,os,sys
try:
    d=json.load(open('/tmp/pb-emulator.json')).get(sys.argv[1],{})
    pid=next(iter(d.values()))['qemu']['pid']; os.kill(pid,0)
except Exception:
    sys.exit(1)" "$1" 2>/dev/null; }

# warm <plat>: giro a perdere dopo un avvio a freddo (insidia 1)
warm() {
  sleep 3
  pebble emu-steps "$STEPS" --emulator "$1" >/dev/null 2>&1
  pebble emu-set-time "$EPOCH" --emulator "$1" >/dev/null 2>&1
  sleep 2
  say "    warm $1"
}

# grab <plat> <file> [flag...]: uno screenshot (con il tool >= 5.1 --emulator non tocca l'ora)
grab() {
  local plat=$1 file=$2; shift 2
  pebble screenshot --emulator "$plat" --no-open "$@" "$file" >/dev/null 2>&1
}

# shot_at <plat> <file> <epoch> [flag di screenshot...]   — scatto a ora fissa VERIFICATO (fino a 4 tentativi)
#   1. passi + SONDA a epoch - i*(1 h + 1 min), attesa SETTLE, scatto c;
#   2. passi + ora fissa, attesa SETTLE, scatti a e b (1 s dopo), senza altri comandi;
#   vale solo se a == b (stabile) e a != c (l'ora fissa e' stata applicata DOPO la sonda): senza la sonda due scatti
#   uguali potevano mostrare entrambi l'ora del PC (comandi andati a vuoto dopo un avvio a freddo anche dopo warm:
#   visto il 21/11 alle 23:08 dall'agente dei flussi; stessa verifica in gate_flows.sh).
shot_at() {
  local plat=$1 name=$2 ep=$3 a b c i probe; shift 3
  a="$OUT/shots/.tmp_a_$$.png"; b="$OUT/shots/.tmp_b_$$.png"; c="$OUT/shots/.tmp_c_$$.png"
  for i in 1 2 3 4; do
    probe=$(( ep - 3660 * i ))      # un'ora E un minuto prima: insidia 5
    pebble emu-steps "$STEPS" --emulator "$plat" >/dev/null 2>&1
    pebble emu-set-time "$probe" --emulator "$plat" >/dev/null 2>&1
    sleep "$SETTLE"
    if ! grab "$plat" "$c" "$@"; then say "    scatto c fallito ($name, tentativo $i)"; sleep 2; continue; fi
    pebble emu-steps "$STEPS" --emulator "$plat" >/dev/null 2>&1
    pebble emu-set-time "$ep" --emulator "$plat" >/dev/null 2>&1
    sleep "$SETTLE"
    if ! grab "$plat" "$a" "$@"; then say "    scatto a fallito ($name, tentativo $i)"; sleep 2; continue; fi
    sleep 1
    if ! grab "$plat" "$b" "$@"; then say "    scatto b fallito ($name, tentativo $i)"; sleep 2; continue; fi
    if ! pixeq "$a" "$b"; then say "    shot $name instabile al tentativo $i: riprovo"; sleep 2; continue; fi
    if pixeq "$a" "$c"; then say "    shot $name: ora fissa non applicata (uguale alla sonda) al tentativo $i: riprovo"; sleep 3; continue; fi
    mv "$b" "$OUT/shots/$name"; rm -f "$a" "$c"; say "    shot $name (verificato, tentativo $i)"; return 0
  done
  [ -f "$b" ] && mv "$b" "$OUT/shots/$name"; rm -f "$a" "$c"
  bad "    SHOT NON VERIFICATO $name"
  return 1
}
shot() { local plat=$1 name=$2; shift 2; shot_at "$plat" "$name" "$EPOCH" "$@"; }

# check_install <plat> <log>: per i passi che installano una volta sola
check_install() { grep -qi 'install succeeded' "$2" || bad "    INSTALL NON CONFERMATO ($1, $2)"; }
# install_logs <app> <plat> <secondi> <log>: install con --logs per N secondi; riprova una volta se l'install non risulta
install_logs() {
  local app=$1 plat=$2 secs=$3 log=$4
  ( cd "$W/apps/$app" && timeout "$secs" pebble install --emulator "$plat" --logs > "$log" 2>&1 )
  if ! grep -qiE 'install succeeded|App install succeeded' "$log"; then
    say "    install non confermato in $secs s ($plat): riprovo con 60 s"
    cp "$log" "$log.first"
    ( cd "$W/apps/$app" && timeout 60 pebble install --emulator "$plat" --logs > "$log" 2>&1 )
    grep -qiE 'install succeeded' "$log" || bad "    INSTALL NON CONFERMATO ($plat, $log)"
  fi
}
# reinstall <plat>: reinstalla la build corrente di Galleria (rilancia la watchface)
reinstall() { ( cd "$W/apps/galleria" && timeout 60 pebble install --emulator "$1" >/dev/null 2>&1 ); sleep 3; }

keylines() { grep -hE 'luma\(|ui_time:|heap|photo:|init:|deinit:|settings|ERROR|WARN|rot\(|batt:|sync:|digits|draw:|tick:' "$@" 2>/dev/null | sed -E 's/^\[[0-9:]+\] //' | cut -c1-170; }

# ---------------------------------------------------------------- small: hello-emery + heapprobe
step_small() {
  copy_apps
  # senza il passo builds la copia non ha .pbw e l'install fallisce (s20c, 24/12/2026): si compila solo cio' che manca
  local app
  for app in hello-emery heapprobe; do
    [ -f "$W/apps/$app/build/$app.pbw" ] || build_app "$app" clean "" || return 1
  done
  pebble kill >/dev/null 2>&1; sleep 1; pebble wipe >/dev/null 2>&1; say "small: kill + wipe"
  local plat
  for plat in "${PLATS[@]}"; do
    ( cd "$W/apps/hello-emery" && timeout 90 pebble install --emulator "$plat" > "$OUT/logs/hello_install_$plat.log" 2>&1 ); say "  hello-emery install $plat rc=$?"
    check_install "$plat" "$OUT/logs/hello_install_$plat.log"
    sleep 5
    pebble screenshot --emulator "$plat" --no-open "$OUT/shots/hello_$plat.png" >/dev/null 2>&1 && say "    shot hello_$plat.png" || bad "    SHOT NON RIUSCITO hello_$plat.png"
  done
  pebble kill >/dev/null 2>&1; sleep 2
  for plat in "${PLATS[@]}"; do
    ( cd "$W/apps/heapprobe" && timeout 75 pebble install --emulator "$plat" --logs > "$OUT/logs/heapprobe_$plat.log" 2>&1 ); say "  heapprobe $plat rc=$? (124 = timeout atteso)"
    check_install "$plat" "$OUT/logs/heapprobe_$plat.log"
    pebble screenshot --emulator "$plat" --no-open "$OUT/shots/heapprobe_$plat.png" >/dev/null 2>&1 && say "    shot heapprobe_$plat.png" || bad "    SHOT NON RIUSCITO heapprobe_$plat.png"
    grep -hE 'heap free|malloc|blocks alive|GBitmap|PROBE DONE' "$OUT/logs/heapprobe_$plat.log" | sed -E 's/^\[[0-9:]+\] //' | cut -c1-150 | tee -a "$OUT/gate.log"
  done
  pebble kill >/dev/null 2>&1; sleep 2
}

# ---------------------------------------------------------------- default: Galleria senza define
step_default() {
  copy_apps
  build_app galleria clean "" || return 1
  pebble kill >/dev/null 2>&1; sleep 1; pebble wipe >/dev/null 2>&1; say "default: kill + wipe"
  local plat
  for plat in "${PLATS[@]}"; do
    ( cd "$W/apps/galleria" && timeout 75 pebble install --emulator "$plat" --logs > "$OUT/logs/default_$plat.log" 2>&1 ); say "  galleria default $plat rc=$? (124 atteso)"
    check_install "$plat" "$OUT/logs/default_$plat.log"
    warm "$plat"
    pebble emu-time-format --format 24h --emulator "$plat" >/dev/null 2>&1; sleep 1
    shot "$plat" "default_$plat.png"
    keylines "$OUT/logs/default_$plat.log" | tee -a "$OUT/gate.log"
  done
}

# ---------------------------------------------------------------- stati dinamici
dyn() {
  local plat=$1 tag=$2 LP
  # exec: LP e' il processo timeout stesso, cosi' il kill -INT di fine passo lo chiude subito (senza exec il
  # segnale arrivava alla subshell e wait restava fermo fino alla scadenza del timeout)
  ( cd "$W/apps/galleria" && exec timeout 240 pebble logs --emulator "$plat" > "$OUT/logs/dyn_${tag}_$plat.log" 2>&1 ) &
  LP=$!
  sleep 3
  pebble emu-time-format --format 12h --emulator "$plat" >/dev/null 2>&1; sleep 3
  shot_at "$plat" "${tag}_${plat}_12h.png" "$EPOCH_PM"
  pebble emu-time-format --format 24h --emulator "$plat" >/dev/null 2>&1; sleep 3
  pebble emu-set-timeline-quick-view on --emulator "$plat" >/dev/null 2>&1; sleep 4
  shot "$plat" "${tag}_${plat}_qv.png"
  pebble emu-set-timeline-quick-view off --emulator "$plat" >/dev/null 2>&1; sleep 4
  shot "$plat" "${tag}_${plat}_qvoff.png"
  if [ "$plat" = emery ]; then
    pebble emu-set-content-size x-large --emulator "$plat" >/dev/null 2>&1; sleep 2
    reinstall "$plat"                       # insidia 3: la dimensione vale al riavvio dell'app
    shot "$plat" "${tag}_${plat}_xl.png"
    pebble emu-set-content-size large --emulator "$plat" >/dev/null 2>&1; sleep 2
    reinstall "$plat"
  fi
  if [ "$tag" = d1 ]; then
    pebble emu-battery --percent 10 --emulator "$plat" >/dev/null 2>&1; sleep 3
    shot "$plat" "${tag}_${plat}_batt10.png"
    pebble emu-battery --percent 100 --emulator "$plat" >/dev/null 2>&1; sleep 3
    shot "$plat" "${tag}_${plat}_batt100.png"
  fi
  sleep 1
  kill -TERM "$LP" 2>/dev/null; wait "$LP" 2>/dev/null    # SIGINT sarebbe ignorato (processo in background senza job control)
  keylines "$OUT/logs/dyn_${tag}_$plat.log" | tee -a "$OUT/gate.log"
}

# etichetta|define|piattaforme: "tutte" = GATE_PLATS, altrimenti solo quelle scritte (saltate se non sono in GATE_PLATS)
VARIANTS=(
  "d1|GALLERIA_DEMO_INDEX=1|tutte"
  "d0|GALLERIA_DEMO_INDEX=0|tutte"
  "b_anton|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=1|tutte"
  "l2_anton|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=2|tutte"
  "a_leco|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_FONT=3|tutte"
  "l2_leco|GALLERIA_DEMO_INDEX=0 GALLERIA_DEBUG_LAYOUT=2 GALLERIA_DEBUG_FONT=3|tutte"
  "a_bebas_s1|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_FONT=1 GALLERIA_DEBUG_STYLE=1|emery"
  "b_barlow_s3|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=1 GALLERIA_DEBUG_FONT=2 GALLERIA_DEBUG_STYLE=3|emery"
  "b_francois_s2|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LAYOUT=1 GALLERIA_DEBUG_FONT=4 GALLERIA_DEBUG_STYLE=2|tutte"
  "l2_staat_s2|GALLERIA_DEMO_INDEX=0 GALLERIA_DEBUG_LAYOUT=2 GALLERIA_DEBUG_FONT=5 GALLERIA_DEBUG_STYLE=2|emery"
  "a_it|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LANG=2|emery"
  "a_de|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LANG=3|emery"
  "a_fr|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LANG=4|emery"
  "a_pt|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_LANG=6|tutte"
  "a_outline|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_OUTLINE=1|emery"
  "a_yellow|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_TEXT_COLOR=3|emery"
  "a_oxford|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_TEXT_COLOR=4|emery"
  "a_btoff|GALLERIA_DEMO_INDEX=1 GALLERIA_DEBUG_BT_OFF|tutte"
)

# run_variant <tag> <defines> <piattaforme>
run_variant() {
  local tag=$1 defs=$2 plats=$3 plat cold
  build_app galleria "v_$tag" "$defs" || { say "  variante $tag: salto"; return 1; }
  for plat in $plats; do
    cold=0; emu_alive "$plat" || cold=1
    install_logs galleria "$plat" "$LOGSECS" "$OUT/logs/v_${tag}_$plat.log"
    [ "$cold" = 1 ] && warm "$plat"
    pebble emu-time-format --format 24h --emulator "$plat" >/dev/null 2>&1    # insidia 4
    sleep 1
    shot "$plat" "v_${tag}_$plat.png"
    [ "$plat" = emery ] && shot "$plat" "v_${tag}_${plat}_raw.png" --no-correction
    keylines "$OUT/logs/v_${tag}_$plat.log" | grep -E 'luma\(|ui_time:|heap after|ERROR|WARN' | tee -a "$OUT/gate.log"
    case "$tag" in d1|b_anton|l2_anton) dyn "$plat" "$tag" ;; esac
  done
}

step_variants() {
  copy_apps
  local v tag defs plats
  for v in "${VARIANTS[@]}"; do
    tag=${v%%|*}; defs=${v#*|}; plats=${defs#*|}; defs=${defs%%|*}
    plats=$(plats_of "$plats")
    [ -n "$plats" ] || { say "variante $tag: nessuna sua piattaforma in GATE_PLATS, salto"; continue; }
    run_variant "$tag" "$defs" "$plats"
  done
}

# redo: solo le coppie variante:piattaforma elencate in GATE_REDO (persist pulito: kill + wipe)
step_redo() {
  copy_apps
  [ -n "${GATE_REDO:-}" ] || { bad "ERRORE: redo con GATE_REDO vuoto"; return 1; }
  pebble kill >/dev/null 2>&1; sleep 1; pebble wipe >/dev/null 2>&1; say "redo: kill + wipe; GATE_REDO='$GATE_REDO'"
  local v tag defs plats p sel n=0
  for v in "${VARIANTS[@]}"; do
    tag=${v%%|*}; defs=${v#*|}; plats=${defs#*|}; defs=${defs%%|*}
    sel=""
    for p in $(plats_of "$plats"); do case " $GATE_REDO " in *" $tag:$p "*) sel="$sel $p"; n=$((n + 1)) ;; esac; done
    [ -n "$sel" ] && run_variant "$tag" "$defs" "$sel"
  done
  [ "$n" = "$(wc -w <<< "$GATE_REDO")" ] || bad "ERRORE: redo ha riconosciuto $n coppie in GATE_REDO='$GATE_REDO'"
}

# ---------------------------------------------------------------- seed: persist + scossa + build M
step_seed() {
  copy_apps
  local plat LP
  build_app galleria seed "GALLERIA_DEBUG_SEED=1 GALLERIA_DEBUG_INTERVAL=1 GALLERIA_LOG_VERBOSE=1 GALLERIA_DEBUG_HEAP=1 GALLERIA_DEBUG_TIMING=1" || return 1
  for plat in "${PLATS[@]}"; do
    # exec: come in dyn(), cosi' il trap di interruzione chiude timeout e pebble, non solo la subshell
    ( cd "$W/apps/galleria" && exec timeout 100 pebble install --emulator "$plat" --logs > "$OUT/logs/seed_$plat.log" 2>&1 ) &
    LP=$!
    sleep 30
    pebble emu-tap --direction x+ --emulator "$plat" >/dev/null 2>&1; sleep 4
    grab "$plat" "$OUT/shots/seed_${plat}_tap1.png" && say "    shot seed_${plat}_tap1.png" || bad "    SHOT NON RIUSCITO seed_${plat}_tap1.png"
    pebble emu-tap --direction x+ --emulator "$plat" >/dev/null 2>&1; sleep 4
    grab "$plat" "$OUT/shots/seed_${plat}_tap2.png" && say "    shot seed_${plat}_tap2.png" || bad "    SHOT NON RIUSCITO seed_${plat}_tap2.png"
    wait "$LP" 2>/dev/null
    check_install "$plat" "$OUT/logs/seed_$plat.log"
    say "  seed $plat: $(grep -c 'rot(' "$OUT/logs/seed_$plat.log") righe rot(, $(grep -c 'photo:' "$OUT/logs/seed_$plat.log") righe photo:"
    keylines "$OUT/logs/seed_$plat.log" | grep -E 'photo:|rot\(|init:|heap|ERROR|WARN|draw:|tick:' | head -40 | tee -a "$OUT/gate.log"
  done
  build_app galleria m "GALLERIA_DEBUG_TIMING=1 GALLERIA_DEBUG_HEAP=1" || return 1
  describe_build galleria m
  for plat in "${PLATS[@]}"; do
    ( cd "$W/apps/galleria" && timeout 80 pebble install --emulator "$plat" --logs > "$OUT/logs/m_$plat.log" 2>&1 ); say "  build M $plat rc=$? (124 atteso)"
    check_install "$plat" "$OUT/logs/m_$plat.log"
    shot "$plat" "m_$plat.png"
    keylines "$OUT/logs/m_$plat.log" | grep -E 'photo:|init:|heap|ERROR|WARN|draw:|tick:' | head -40 | tee -a "$OUT/gate.log"
  done
}

# ---------------------------------------------------------------- btoff: emu-bt-connection (ultimo)
step_btoff() {
  has_plat emery || { say "btoff: emery non e' in GATE_PLATS, salto"; return 0; }
  copy_apps
  local LP
  build_app galleria verbose "GALLERIA_DEMO_INDEX=1 GALLERIA_LOG_VERBOSE=1 GALLERIA_DEBUG_HEAP=1" || return 1
  ( cd "$W/apps/galleria" && exec timeout 80 pebble install --emulator emery --logs > "$OUT/logs/btoff_emery.log" 2>&1 ) &
  LP=$!
  sleep 25
  shot emery btoff_emery_0_before.png
  timeout 20 pebble emu-bt-connection --connected no --emulator emery > "$OUT/logs/btoff_cmd_no.log" 2>&1; say "  emu-bt-connection no rc=$?"
  sleep 4
  timeout 30 pebble screenshot --emulator emery --no-open "$OUT/shots/btoff_emery_1_disconnected.png" >/dev/null 2>&1; say "    shot btoff_emery_1_disconnected rc=$?"
  timeout 20 pebble emu-bt-connection --connected yes --emulator emery > "$OUT/logs/btoff_cmd_yes.log" 2>&1; say "  emu-bt-connection yes rc=$?"
  sleep 4
  timeout 30 pebble screenshot --emulator emery --no-open "$OUT/shots/btoff_emery_2_reconnected.png" >/dev/null 2>&1; say "    shot btoff_emery_2_reconnected rc=$?"
  wait "$LP" 2>/dev/null
  check_install emery "$OUT/logs/btoff_emery.log"
  keylines "$OUT/logs/btoff_emery.log" | grep -iE 'bt|conn|ERROR|WARN' | head -20 | tee -a "$OUT/gate.log"
  pebble kill >/dev/null 2>&1; say "btoff: pebble kill"
}

# ---------------------------------------------------------------- main
[ $# -eq 0 ] && { echo "uso: gate_core.sh <etichetta> <passo>... | all"; exit 2; }
[ "$1" = all ] && set -- env tests builds small default variants seed btoff
T0=$SECONDS
say "=== gate_core label=$L passi: $* (EPOCH=$EPOCH, tool $TOOLVER, piattaforme ${PLATS[*]})"
OLDSHOTS=$(find "$OUT/shots" -name '*.png' | wc -l)
[ "$OLDSHOTS" = 0 ] || say "ATTENZIONE: etichetta gia' usata, in shots/ ci sono $OLDSHOTS scatti di prima: quelli che questa corsa non rifa' restano"
STARTED="$OUT/.run_start"; touch "$STARTED"     # per guardare solo i log di QUESTA corsa
# interruzione (kill <PID> o Ctrl-C): bash aspetta la fine del comando in corso, poi passa di qui; niente riga ESITO
trap 'trap - INT TERM; say "interrotto: chiudo log ed emulatori"; kill $(jobs -p) 2>/dev/null; pebble kill >/dev/null 2>&1; exit 130' INT TERM
for s in "$@"; do
  t=$SECONDS
  say "--- passo $s"
  case "$s" in
    env) step_env ;; tests) step_tests ;; builds) step_builds ;; small) step_small ;;
    default) step_default ;; variants) step_variants ;; seed) step_seed ;; btoff) step_btoff ;; redo) step_redo ;;
    *) bad "ERRORE: passo sconosciuto: $s" ;;
  esac
  say "--- fine $s ($((SECONDS - t)) s)"
done
# un crash dell'app non cambia ne' l'esito dell'install ne', se riparte, gli scatti: lo si cerca nei log
while IFS= read -r f; do bad "APP FAULT in ${f#"$OUT"/}"; done < <(find "$OUT/logs" -name '*.log*' -newer "$STARTED" -exec grep -l 'App fault' {} +)
say "=== fine gate_core label=$L in $((SECONDS - T0)) s"
case " $* " in *" btoff "*) touch "$OUT/CORE_DONE"; say "CORE_DONE" ;; *" redo "*) touch "$OUT/REDO_DONE"; say "REDO_DONE" ;; esac
say "ESITO: $PROBLEMS problemi (passi: $*)"
[ "$PROBLEMS" = 0 ]
