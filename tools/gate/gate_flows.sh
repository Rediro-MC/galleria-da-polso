#!/usr/bin/env bash
# gate_flows.sh <etichetta> [passo...]      passi: F1..F11 (nessuno = tutti, nell'ordine sotto)
#
# Flussi "telefono finto" di Galleria in emulatore, da rieseguire IDENTICI prima e dopo un cambio (tool, SDK, pypkjs,
# sorgenti). Istruzioni e riferimenti: README.md qui accanto.
#   F1  sync a freddo su emery: kill + wipe, build pulita SENZA define, dev server con 3 foto sintetiche,
#       install --logs fino a fine sync, screenshot a ora fissa (F0 = numeri della build)
#   F2  riavvio dell'app senza cambi (reinstall, stesso dev server): nessuna foto ritrasmessa
#   F3  scenari di guasto del dev server --scenario dup, crc, interrupt (kill + wipe prima di ognuno)
#   F4  impostazioni dal dev server (--settings $F4_SETTINGS): SETTINGS -> sync: msg=10 code=0 + screenshot
#   F5  F1 sulle altre piattaforme di GATE_PLATS: flint (raw1) = riga F5, un'altra <p> = riga F5.<p>
#   F6  config page vera: dev server --page-dir (relay), BROWSER=true pebble emu-app-config, Firefox headless
#       (tools/galleria_browser.py) che cambia il font e salva -> webviewclosed -> /save.json -> SETTINGS
#   F7  durabilita' del localStorage di pypkjs: pebble kill (SIGTERM) dopo una sync, install a dev server SPENTO
#   F8  tempi (ms per foto e durata della sync) dai log di F1 (emery) e F5 (le altre)
#   F9  aspetto dell'ora di UNA foto gia' sull'orologio (AF, --looks): dato, riavvio, tolto, riavvio; la foto non riparte mai.
#       Poi solo il colore, un aspetto con disposizione e font propri, e sotto di lui le impostazioni generali che cambiano
#   F10 foto nuova con un aspetto (la parola viaggia nel PHOTO_BEGIN), poi foto sostituita nello stesso slot: non eredita
#   F11 aggiornamento sopra un'installazione della 1.2.0 (GATE_OLD_PBW, senza wipe), un aspetto, ritorno alla 1.2.0 e di
#       nuovo la build nuova
#   F6.flint  la pagina vera di F6 aperta sul Pebble 2 Duo, dopo una sync a freddo (S23). Gira SOLO se scritto nel comando
# Ordine di default: F1 F2 F4 F6 F7 F3 F5 F8 F9 F10 F11 (F3, F5, F9, F10 e F11 azzerano l'emulatore; F2/F4/F6/F7 partono
# dall'album di F1, e se lanciati da soli rifanno prima una sync a freddo di "prep"). F1 (salvo la build), F2, F3, F4,
# F6, F7, F9, F10 e F11 sono legati a emery e si saltano se non e' in GATE_PLATS. F9-F11 stanno in coda perche' un aspetto
# dato con --looks non si toglie riavviando il dev server senza --looks: cambierebbe gli scatti dei flussi dopo.
# In fondo, riga AF0: nei log di F1-F7 nessuna riga `look:` e nessun record schema 3 (D216).
# Variabili: GATE_ROOT (di serie ~/galleria-gate/gate), GATE_PLATS (di serie "emery flint"), GATE_EPOCH, GATE_SETTLE,
# GATE_GRACE, GATE_OLD_PBW (F11, di serie il file congelato della 1.2.0 in ~/galleria-gate/s20-2026-12-24/release/).
# Uscite in $GATE_ROOT/<etichetta>/flows/: flows.log (ogni comando con ora, rc e durata),
# logs/ (log grezzi, .parsed.json, .times), shots/, SUMMARY.txt (una riga per passo, chiave=valore, per il diff).
# Le foto sintetiche si generano in $GATE_ROOT/photos/ (gen_flow_photos.py, stessi byte a ogni corsa).
# Esito: ultima riga «ESITO: N passi falliti»; uscita 0 solo con N = 0. Un «App fault» nel log di un flusso lo rende KO.
# Build SOLO nella copia work/<etichetta>/apps/galleria (creata come gate_core.sh se manca). Emulatore ESCLUSIVO.
#
# Portato nel repo il 24/12/2026 (S20) dallo script del 21/11/2026. I rami per il pebble-tool 5.0.40 (TOOL_OLD, scatto
# da --phone localhost) NON ci sono piu': serve un tool >= 5.1.
#
# INSIDIE ancora vere (1-5 e 6-8 di gate_core.sh valgono anche qui):
#  1. dopo un avvio a freddo (kill/wipe + primo install) i primi emu-steps/emu-set-time possono andare a vuoto, a
#     volte anche DOPO warm() -> shot() verifica con una sonda a un'altra ora che i comandi abbiano effetto;
#  2. il cambio d'ora si vede con ~1 s di ritardo: SETTLE secondi, poi due scatti uguali al pixel;
#  3. emu-set-content-size manda al launcher (qui non si usa);
#  4. il formato 12/24 h resta nella flash: lo si fissa a 24 h prima degli scatti;
#  5. bash senza job control fa partire i processi in background con SIGINT IGNORATO e Python non installa
#     il suo gestore: `kill -INT` non ferma `pebble install --logs` -> i comandi pebble in background passano
#     da sigdfl.py (rimette SIGINT al default ed esegue il comando): kill -INT = Ctrl-C;
#  6. `pebble install --logs > file` e' bufferizzato a blocchi: PYTHONUNBUFFERED=1 per attendere i marcatori;
#  7. il dev server senza --album ne' --page-dir SVUOTA l'album; con --page-dir senza --album e' in relay;
#  8. pebble wipe cancella anche il localStorage di pypkjs; il dbm.dumb si chiude pulito solo a pebble install;
#  9. `date +%s%3N` di uutils (coreutils di questo sistema) arrotonda %s: durate negative -> now_ms da EPOCHREALTIME;
# 10. lo sha di pebble-app.bin cambia a ogni build pulita (timestamp delle risorse): nel SUMMARY solo le dimensioni;
#     le chiavi che dipendono dall'ora del PC (slot caricato, luma) restano nei .parsed.json, non nel SUMMARY.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
. "$REPO/tools/pebble-env.sh"
export PYTHONWARNINGS=ignore
export PYTHONDONTWRITEBYTECODE=1     # gli strumenti del repo non scrivono __pycache__ nel repo
export PYTHONUNBUFFERED=1            # log di pebble riga per riga (insidia 6)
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
L="${1:?uso: gate_flows.sh <etichetta> [F1 ... F11] [F6.flint]}"; shift
W="$G/work/$L"; APP="$W/apps/galleria"
F="$G/$L/flows"; SH="$F/shots"; LG="$F/logs"
EPOCH="${GATE_EPOCH:-1795252080}"     # 21/11/2026 10:08:00 locale (uguale per ogni corsa)
STEPS=6532
SETTLE="${GATE_SETTLE:-3}"
GRACE="${GATE_GRACE:-3}"              # s di log dopo l'ultimo marcatore (righe photo: dell'orologio)
DEVPORT=8765                          # cablata in src/pkjs/devserver.js
F4_SETTINGS='{"font":4,"layout":1}'   # Francois One, «Ora grande»
SIGDFL="$HERE/sigdfl.py"
PARSE="$HERE/flows_parse.py"
PHOTOS=("$G/photos/flow_0_notte.png" "$G/photos/flow_1_sabbia.png" "$G/photos/flow_2_strisce.png")
PHOTO4="$G/photos/flow_3_fasce.png"    # solo F10; fuori da PHOTOS (e da photos.sha256): i passi di prima usano le stesse tre
LOOK_SLOT=2                           # con 3 foto, intervallo e ordine di serie, alle 10:08 si vede lo slot 2
# F11: la 1.2.0 pubblicata (UUID vero: in emulatore e' necessario, con un altro il persist sarebbe un altro). Non si ricompila.
OLD_PBW="${GATE_OLD_PBW:-$HOME/galleria-gate/s20-2026-12-24/release/galleria_1.2.0_candidato.pbw}"
OLD_SHA=9789f7aecc5d807cd53ae23f1cbd87c980ec77da8659acd819bf606288700991
VIVO=""                               # =1 davanti ad af_step: scatto del cambio dal vivo (vedi li')
PBW=""                                # non vuota = run_install installa questo file al posto della build della copia
mkdir -p "$SH" "$LG" "$F/summary.d" "$F/devwork"
STATE="$F/state.txt"
RUN_ID="$(date +%Y%m%d_%H%M%S)_$$"
echo "run=$RUN_ID" > "$STATE"
STARTED="$F/.run_start"; touch "$STARTED"    # gli esiti piu' vecchi di questo file sono di una corsa precedente
DEVPID=""; LOGPID=""; CFGPID=""; LASTLOG=""; BUILD_INFO=""; COLD=0; SHOTRES=nessuno; CFGRC=na; T0=$SECONDS

say() { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$F/flows.log"; }
has_plat() { case " ${PLATS[*]} " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# ms da EPOCHREALTIME: `date +%s%3N` di uutils (coreutils di questo sistema) arrotonda %s e da' durate negative
now_ms() { local t=${EPOCHREALTIME//[.,]/}; echo $(( 10#$t / 1000 )); }

# x <cmd...>: esegue e scrive in flows.log comando, rc e durata; uscita in logs/commands.out
# (o nel file di XLOG, sovrascritto).
x() {
  local t0 rc out="${XLOG:-}"
  t0=$(now_ms)
  say "\$ $*${out:+ > ${out#"$F"/}}"
  if [ -n "$out" ]; then
    "$@" > "$out" 2>&1; rc=$?
  else
    { printf '\n===== [%s] $ %s\n' "$(date +%H:%M:%S)" "$*"; "$@"; } >> "$LG/commands.out" 2>&1; rc=$?
  fi
  say "    rc=$rc ($(( $(now_ms) - t0 )) ms)"
  return $rc
}
inapp() { ( cd "$APP" && "$@" ); }

st_set() { { grep -v "^$1=" "$STATE"; echo "$1=$2"; } > "$STATE.new"; mv "$STATE.new" "$STATE"; }
st_get() { sed -n "s/^$1=//p" "$STATE" | tail -1; }

sum_line() { local id=$1; shift; echo "$id $*" > "$F/summary.d/$id.txt"; say "SUMMARY $id $*"; }
write_summary() {
  # solo gli esiti di QUESTA corsa; quelli rimasti in summary.d da una precedente si nominano in testa, senza l'esito
  local f old="" now=()
  for f in "$F/summary.d/"*.txt; do
    [ -f "$f" ] || continue
    if [ "$f" -nt "$STARTED" ]; then now+=("$f"); else old="$old $(basename "$f" .txt)"; fi
  done
  { echo "# gate_flows label=$L tool=$TOOLVER sdk=$SDKV pypkjs=$PYPKJS"
    [ -z "$old" ] || echo "# non eseguiti in questa corsa ($RUN_ID), esito vecchio in summary.d/:$old"
    [ ${#now[@]} = 0 ] || LC_ALL=C sort "${now[@]}"; } > "$F/SUMMARY.txt"
  say "SUMMARY.txt scritto ($(wc -l < "$F/SUMMARY.txt") righe)"
}

# ---------------------------------------------------------------- toolchain (punti che possono cambiare)
TOOLVER="$(pebble --version 2>/dev/null | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
# versione dell'SDK attivo da `pebble sdk list` (riga "<ver> (active)"); ripiego: SDKs/current
sdk_active() {
  local v
  v=$(pebble sdk list 2>/dev/null | sed -nE 's/^\s*v?([0-9][0-9.]*)\s+\(active\).*/\1/p' | head -1)
  [ -n "$v" ] || v=$(basename "$(readlink -f "$HOME/.local/share/pebble-sdk/SDKs/current")")
  echo "$v"
}
SDKV="$(sdk_active)"
PYPKJS="$("$HOME/.local/share/uv/tools/pebble-tool/bin/python" -c "import importlib.metadata as m; print(m.version('pypkjs'))" 2>/dev/null || echo '?')"
# dati dell'emulatore per l'SDK attivo (pypkjs3 R04 / tool_cli F10: con il 4.44 e' un'altra cartella)
emu_datadir() { echo "$HOME/.local/share/pebble-sdk/$SDKV/$1"; }

# ---------------------------------------------------------------- copia, foto, build
copy_apps() {   # come gate_core.sh copy_apps
  if [ -d "$W/apps" ]; then
    [ -f "$W/apps/galleria/package.json" ] || { say "ERRORE: copia incompleta in $W/apps: usare un'altra etichetta"; exit 1; }
    return 0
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
ensure_photos() {
  local p
  for p in "${PHOTOS[@]}" "$PHOTO4"; do [ -f "$p" ] || { x python3 "$HERE/gen_flow_photos.py" "$G/photos"; break; }; done
  for p in "${PHOTOS[@]}" "$PHOTO4"; do [ -f "$p" ] || { say "ERRORE: foto mancante $p"; return 1; }; done
}
# rm_build: al posto di `pebble clean`, che in una copia puo' cancellare il build/ dell'ORIGINALE (CLAUDE.md di radice):
# si cancella build/ solo se la cartella e' davvero la copia e non l'app del repo
rm_build() {
  local here want
  here="$(cd "$APP" && pwd -P)" && want="$(cd "$G" && pwd -P)/work/$L/apps/galleria" || return 1
  if [ "$here" != "$want" ] || [ "$here" = "$(cd "$REPO/apps/galleria" && pwd -P)" ]; then
    say "ERRORE: $here non e' la copia attesa ($want): non cancello build/"; return 1
  fi
  ( cd "$here" && pwd && rm -rf build )
}
# build pulita senza define
build_clean() {
  x rm_build || return 1
  XLOG="$LG/build_clean.log" x inapp env GALLERIA_DEFINES= pebble build || return 1
  local pbw; pbw=$(ls "$APP"/build/*.pbw 2>/dev/null | head -1)
  [ -n "$pbw" ] || { say "ERRORE: nessun .pbw dopo la build"; return 1; }
  sha256sum "$pbw" | cut -d' ' -f1 > "$F/build.stamp"
  grep -A6 "MEMORY USAGE" "$LG/build_clean.log" > "$LG/build_memory.txt" 2>/dev/null
  build_info
}
# numeri della build corrente (lo sha di pebble-app.bin cambia a ogni build: contiene il timestamp delle risorse)
build_info() {
  local pbw; pbw=$(ls "$APP"/build/*.pbw 2>/dev/null | head -1)
  BUILD_INFO=$(python3 - "$pbw" "$APP/build" "${PLATS[@]}" <<'EOF'
import hashlib, json, os, sys, zipfile
pbw, b = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(pbw)
ai = json.loads(z.read('appinfo.json'))
keys = ai.get('appKeys', ai.get('messageKeys'))
out = ['appkeys=%s' % (len(keys) if isinstance(keys, dict) else 'assenti'),
       'mver=%s' % ai.get('manifestVersion', '-'),
       'perm=%s' % (','.join(p if isinstance(p, str) else str(p.get('name', '?')) for p in ai.get('usesPermissions', [])) or '-')]
js = os.path.join(b, 'pebble-js-app.js')
out.append('js=%d' % os.path.getsize(js) if os.path.exists(js) else 'js=-')
for p in sys.argv[3:]:
    f = os.path.join(b, p, 'pebble-app.bin')
    out.append('bin_%s=%s' % (p, os.path.getsize(f) if os.path.exists(f) else '-'))
print(' '.join(out))
EOF
)
  echo "$BUILD_INFO" > "$F/build.info"
  say "    build: $BUILD_INFO"
}
ensure_build() {
  local pbw; pbw=$(ls "$APP"/build/*.pbw 2>/dev/null | head -1)
  if [ -n "$pbw" ] && [ -f "$F/build.stamp" ] && [ "$(sha256sum "$pbw" | cut -d' ' -f1)" = "$(cat "$F/build.stamp")" ]; then
    BUILD_INFO=$(cat "$F/build.info" 2>/dev/null); return 0
  fi
  say "  build della copia assente o diversa da quella pulita di questo gate: rifaccio la build pulita"
  build_clean
}

# ---------------------------------------------------------------- emulatore: primitive (da gate_core.sh)
pixeq() { python3 -c "
import sys
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB'); b=Image.open(sys.argv[2]).convert('RGB')
sys.exit(0 if a.size==b.size and a.tobytes()==b.tobytes() else 1)" "$1" "$2" 2>/dev/null; }
# pxdiff <a.png> <b.png>: quanti pixel sono diversi e in quale riquadro
pxdiff() { python3 -c "
import sys
from PIL import Image, ImageChops
a, b = (Image.open(p).convert('RGB') for p in sys.argv[1:3])
d = ImageChops.difference(a, b)
print('dimensioni' if a.size != b.size else '%d pixel, riquadro %s' % (sum(1 for p in zip(*[iter(d.tobytes())] * 3) if any(p)), d.getbbox()))" "$1" "$2" 2>/dev/null; }
pxsha() { python3 -c "
import hashlib,sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); print('%dx%d:%s' % (im.size[0], im.size[1], hashlib.sha256(im.tobytes()).hexdigest()[:12]))" "$1" 2>/dev/null || echo none; }
emu_alive() { python3 -c "
import json,os,sys
try:
    d=json.load(open('/tmp/pb-emulator.json')).get(sys.argv[1],{})
    pid=next(iter(d.values()))['qemu']['pid']; os.kill(pid,0)
except Exception:
    sys.exit(1)" "$1" 2>/dev/null; }
emu_reset() {   # pebble kill + pebble wipe (wipe = SDK attivo: flash dell'orologio + localStorage di pypkjs)
  x pebble kill; sleep 1
  x pebble wipe; sleep 1
  st_set emery_album 0
}
warm() {        # insidia 1
  sleep 3
  x pebble emu-steps "$STEPS" --emulator "$1"
  x pebble emu-set-time "$EPOCH" --emulator "$1"
  sleep 2
  say "    warm $1"
}
tf24() { x pebble emu-time-format --format 24h --emulator "$1"; sleep 1; }   # insidia 4
# grab <plat> <file> [flag...]: screenshot (con il tool >= 5.1 --emulator non tocca l'ora)
grab() {
  local plat=$1 file=$2; shift 2
  x pebble screenshot --emulator "$plat" --no-open "$@" "$file"
}
# shot <plat> <nome>: scatto a ora fissa VERIFICATO (fino a 4 tentativi). Ogni tentativo:
#   1. scatto p (stato attuale);
#   2. passi + SONDA = EPOCH - i ore (09:08, 08:08, ...: diversa a ogni tentativo), SETTLE, scatto c: se c == p i
#      comandi sono andati a vuoto (insidia 1: il 21/11 alle 23:08 su flint anche DOPO warm) -> nuovo tentativo;
#   3. passi + EPOCH, SETTLE, scatti a e b (1 s dopo): validi solo se a == b (stabile) e a != c (l'ora fissa e'
#      stata applicata dopo la sonda). Prima di questa verifica uno scatto «stabile» poteva mostrare l'ora del PC.
# SHOTRES = ok | INSTABILE | NONAPPLICATA | nessuno; SHOTTRY = tentativo valido
shot() {
  local plat=$1 name=$2 a b c p i probe
  a="$SH/.tmp_a_$$.png"; b="$SH/.tmp_b_$$.png"; c="$SH/.tmp_c_$$.png"; p="$SH/.tmp_p_$$.png"
  SHOTRES=nessuno; SHOTTRY=0
  for i in 1 2 3 4; do
    probe=$(( EPOCH - 3660 * i ))   # un'ora e UN MINUTO prima: un salto esatto di ore non ridisegna una watchface a MINUTE_UNIT (fw 4.33.2 e 4.44.3)
    if ! grab "$plat" "$p"; then say "    scatto p fallito ($name, tentativo $i)"; sleep 2; continue; fi
    x pebble emu-steps "$STEPS" --emulator "$plat"
    x pebble emu-set-time "$probe" --emulator "$plat"
    sleep "$SETTLE"
    if ! grab "$plat" "$c"; then say "    scatto c fallito ($name, tentativo $i)"; sleep 2; continue; fi
    if pixeq "$p" "$c"; then SHOTRES=NONAPPLICATA; say "    sonda $(date -d @"$probe" +%H:%M) senza effetto ($name, tentativo $i): comandi a vuoto, riprovo"; sleep 3; continue; fi
    x pebble emu-steps "$STEPS" --emulator "$plat"
    x pebble emu-set-time "$EPOCH" --emulator "$plat"
    sleep "$SETTLE"
    if ! grab "$plat" "$a"; then say "    scatto a fallito ($name, tentativo $i)"; sleep 2; continue; fi
    sleep 1
    if ! grab "$plat" "$b"; then say "    scatto b fallito ($name, tentativo $i)"; sleep 2; continue; fi
    if ! pixeq "$a" "$b"; then SHOTRES=INSTABILE; say "    shot $name instabile al tentativo $i: riprovo"; sleep 2; continue; fi
    if pixeq "$a" "$c"; then SHOTRES=NONAPPLICATA; say "    ora fissa non applicata ($name, tentativo $i: uguale alla sonda): riprovo"; sleep 3; continue; fi
    mv "$b" "$SH/$name"; rm -f "$a" "$c" "$p"; SHOTRES=ok; SHOTTRY=$i
    say "    shot $name (ora fissa verificata, tentativo $i)"
    return 0
  done
  [ -f "$b" ] && mv "$b" "$SH/$name"
  rm -f "$a" "$c" "$p"
  say "    SHOT $SHOTRES $name"
  return 1
}
shotkv() { echo "shot=$SHOTRES px=$( [ -f "$SH/$1" ] && pxsha "$SH/$1" || echo none )"; }

# ---------------------------------------------------------------- processi in background
port_busy() { ss -ltn "sport = :$1" 2>/dev/null | grep -q LISTEN; }
# dev_start <tag> <arg...>: tools/galleria_devserver.py (dal repo, cartella di lavoro --work sotto flows/devwork)
dev_start() {
  local tag=$1 i; shift
  dev_stop
  if port_busy "$DEVPORT"; then
    say "ERRORE: porta $DEVPORT occupata da un altro processo"; ss -ltnp "sport = :$DEVPORT" >> "$LG/commands.out" 2>&1; return 1
  fi
  mkdir -p "$F/devwork/$tag"
  say "\$ (bg) python3 tools/galleria_devserver.py --work flows/devwork/$tag $* > logs/devserver_$tag.log"
  python3 "$REPO/tools/galleria_devserver.py" --work "$F/devwork/$tag" "$@" > "$LG/devserver_$tag.log" 2>&1 &
  DEVPID=$!
  for i in $(seq 1 80); do
    if [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$DEVPORT/pool.json" 2>/dev/null)" = 200 ]; then
      say "    dev server pid=$DEVPID pronto"; return 0
    fi
    kill -0 "$DEVPID" 2>/dev/null || { say "    dev server uscito subito (logs/devserver_$tag.log)"; DEVPID=""; return 1; }
    sleep 0.25
  done
  say "    dev server non pronto in 20 s"; return 1
}
dev_stop() {
  [ -n "$DEVPID" ] || return 0
  if kill -0 "$DEVPID" 2>/dev/null; then
    say "\$ kill $DEVPID   (dev server, SIGTERM)"
    kill "$DEVPID" 2>/dev/null
    local i; for i in $(seq 1 40); do kill -0 "$DEVPID" 2>/dev/null || break; sleep 0.25; done
    kill -0 "$DEVPID" 2>/dev/null && { say "    dev server ancora vivo: SIGKILL"; kill -9 "$DEVPID" 2>/dev/null; }
  fi
  wait "$DEVPID" 2>/dev/null
  DEVPID=""
}
# install_bg <plat> <log> <secondi>: `pebble install --emulator <plat> --logs` in background (insidia 5).
# Tool nuovo: stesso comando ('App install succeeded.' invariata, tool_cli F13).
install_bg() {
  local plat=$1 log=$2 secs=$3
  say "\$ (bg) pebble install ${PBW:+$PBW }--emulator $plat --logs   [timeout -s INT $secs, sigdfl] > ${log#"$F"/}"
  bash -c 'cd "$1" && exec timeout -s INT "$2" python3 "$3" pebble install ${5:+"$5"} --emulator "$4" --logs' _ \
    "$APP" "$secs" "$SIGDFL" "$plat" "$PBW" > "$log" 2>&1 &
  LOGPID=$!
  echo "start $(now_ms)" > "$log.times"
}
logs_stop() {   # SIGINT = Ctrl-C
  [ -n "$LOGPID" ] || return 0
  kill -INT "$LOGPID" 2>/dev/null
  local i rc; for i in $(seq 1 40); do kill -0 "$LOGPID" 2>/dev/null || break; sleep 0.25; done
  kill -0 "$LOGPID" 2>/dev/null && { say "    log ancora vivo dopo SIGINT: SIGTERM"; kill "$LOGPID" 2>/dev/null; sleep 1; }
  wait "$LOGPID" 2>/dev/null; rc=$?
  say "    log fermato (pid $LOGPID, rc=$rc)"
  LOGPID=""
}
mark() { grep -q "^$3 " "$1.times" 2>/dev/null || { grep -qE "$2" "$1" 2>/dev/null && echo "$3 $4" >> "$1.times"; }; }
# follow <log> <timeout_s> <cond> [arg...]: attende <cond arg... log> (ogni 0,25 s), annota i marcatori in <log>.times
follow() {
  local log=$1 to=$2 t0 now; shift 2
  t0=$(now_ms)
  while :; do
    now=$(now_ms)
    mark "$log" 'App install succeeded' install_ok "$now"
    mark "$log" '\[sync\] JS_READY' first_ready "$now"
    mark "$log" '\[sync\] fine:' first_fine "$now"
    if "$@" "$log"; then echo "done $now" >> "$log.times"; return 0; fi
    if [ -n "$LOGPID" ] && ! kill -0 "$LOGPID" 2>/dev/null; then say "    il processo dei log e' uscito"; echo "exit $now" >> "$log.times"; return 2; fi
    [ $(( now - t0 )) -ge $(( to * 1000 )) ] && { echo "timeout $now" >> "$log.times"; return 1; }
    sleep 0.25
  done
}
# condizioni (ultimo argomento = log)
install_ok() { grep -q 'App install succeeded' "$1"; }
last_fine() { grep -F '[sync] fine:' "$1" 2>/dev/null | tail -1; }
fine_clean() { local f; f=$(last_fine "$1"); [ -n "$f" ] && [[ $f == *'"photosFailed":0'* ]] && [[ $f != *'"error"'* ]]; }
sync_done() {   # sync_done <n foto> <log>: ultima fine pulita e n slot distinti OK
  local n=$1 log=$2 ok
  fine_clean "$log" || return 1
  ok=$(grep -oE '\[sync\] foto slot [0-9]+ OK' "$log" | sort -u | wc -l)
  [ "$ok" -ge "$n" ]
}
fine_any() { fine_clean "$1"; }
settings_done() { grep -qF '[sync] SETTINGS -> ' "$1" && fine_clean "$1" && [[ $(last_fine "$1") == *'"settings":'* ]]; }
cfg_done() { grep -qF '[dev] salvataggio seq' "$1" && fine_clean "$1" && [[ $(last_fine "$1") == *'"settings":"OK"'* ]]; }
looks_done() { grep -qF '[sync] ALBUM_LOOKS -> ' "$1" && fine_clean "$1" && [[ $(last_fine "$1") == *'"looks":'* ]]; }
# app_fault <log>: 0 se l'app e' andata in crash (puo' ripartire da sola e lasciare buoni sync e scatti)
app_fault() { grep -q 'App fault' "$1" 2>/dev/null && say "    APP FAULT in ${1#"$F"/}"; }
# run_install <plat> <tag> <timeout_s> <cond> [arg...]: install con log fino a <cond>, poi GRACE s e stop.
# COLD=1 se l'emulatore non era vivo (avvio a freddo -> warm prima degli scatti). Un secondo tentativo se
# l'install non viene confermato in 150 s.
run_install() {
  local plat=$1 tag=$2 to=$3 try rc; shift 3
  local log="$LG/$tag.log"
  COLD=0; emu_alive "$plat" || COLD=1
  for try in 1 2; do
    install_bg "$plat" "$log" $(( to + 160 ))
    follow "$log" 150 install_ok; rc=$?
    if [ $rc != 0 ]; then
      say "    install non confermato ($plat, tentativo $try, rc=$rc)"; logs_stop; cp "$log" "$log.try$try"; continue
    fi
    follow "$log" "$to" "$@"; rc=$?
    [ $rc = 0 ] && say "    condizione '$*' raggiunta ($tag)" || say "    condizione '$*' NON raggiunta in $to s ($tag, rc=$rc)"
    sleep "$GRACE"
    logs_stop
    app_fault "$log" && rc=$(( rc + 1 ))
    LASTLOG="$log"
    python3 "$PARSE" json "$log" > "$log.parsed.json" 2>/dev/null
    return $rc
  done
  LASTLOG="$log"
  python3 "$PARSE" json "$log" > "$log.parsed.json" 2>/dev/null
  return 1
}
kv() { python3 "$PARSE" kv "$@"; }
remember_emery() {   # dopo un passo su emery: crc delle impostazioni dell'album del "telefono"
  local c; c=$(kv "$1" crc_last | sed 's/^crc_last=//')
  [ -n "$c" ] && [ "$c" != - ] && st_set emery_crc "$c"
}
need_emery_album() {   # precondizione di F2/F4/F6/F7: emery vivo con l'album di 3 foto sincronizzato in questa corsa
  ensure_build || return 1
  if [ "$(st_get emery_album)" = 3 ] && emu_alive emery; then return 0; fi
  say "  precondizione: emery senza l'album di 3 foto in questa corsa -> prep (kill + wipe + sync a freddo, senza scatti)"
  emu_reset
  dev_start prep --album "${PHOTOS[@]}" || return 1
  run_install emery prep_emery 180 sync_done 3; local rc=$?
  dev_stop
  if [ $rc = 0 ]; then st_set emery_album 3; remember_emery "$LG/prep_emery.log"; st_set emery_shot ""; warm emery; fi
  return $rc
}
okko() { [ "$1" = 0 ] && echo OK || echo KO; }

# ---------------------------------------------------------------- F1 / F5: sync a freddo
fresh_sync() {   # fresh_sync <id> <plat>   (id F1, F5 o F5.<plat>: file <f1|f5>_<plat>.*, devserver_<f1|f5|f5_plat>.log)
  local id=$1 plat=$2 rc src tag dtag
  tag=${id%%.*}; tag=${tag,,}; dtag=${id,,}; dtag=${dtag/./_}
  emu_reset
  dev_start "$dtag" --album "${PHOTOS[@]}" || { sum_line "$id" KO devserver=fail; return 1; }
  run_install "$plat" "${tag}_$plat" 180 sync_done 3; rc=$?
  dev_stop
  [ "$COLD" = 1 ] && warm "$plat"
  tf24 "$plat"
  shot "$plat" "${tag}_$plat.png"; src=$?
  local k
  k=$(kv "$LG/${tag}_$plat.log" install prefix n_album n_dev n_sync n_config ready payload piano hello1 n_hello n_begin ok \
      failed n_fine fine w_end w_crc w_storage w_settings w_fw warn_pkjs err_pkjs err_tool w_err)
  sum_line "$id" "$(okko $(( rc + src )))" "plat=$plat sync_rc=$rc $k $(shotkv "${tag}_$plat.png") devreq=$(grep -cE 'GET +/photo/' "$LG/devserver_$dtag.log")"
  return $(( rc + src ))
}
step_F0() {   # numeri della build pulita (eseguito da F1 dopo la build; da solo rilegge la build corrente)
  ensure_build || { sum_line F0 KO build=fail; return 1; }
  build_info
  sum_line F0 "OK $BUILD_INFO $(awk -v plats=" ${PLATS[*]} " '/ APP MEMORY/{p=tolower($1); if (!index(plats, " " p " ")) p=""} p && /Total footprint in RAM/{printf "ram_%s=%s ", p, $5} p && /Total size of resources/{printf "res_%s=%s ", p, $5}' "$LG/build_clean.log" 2>/dev/null)"
}
step_F1() {
  build_clean || { sum_line F1 KO build=fail; return 1; }
  step_F0
  has_plat emery || { say "F1: emery non e' in GATE_PLATS, salto la sync"; return 0; }
  fresh_sync F1 emery; local rc=$?
  [ $rc = 0 ] && { st_set emery_album 3; st_set emery_shot "f1_emery.png"; }
  remember_emery "$LG/f1_emery.log"
  return $rc
}
step_F5() {
  [ "${PLATS[*]}" = emery ] && { say "F5: in GATE_PLATS c'e' solo emery, salto"; return 0; }
  ensure_build || { sum_line F5 KO build=fail; return 1; }
  local plat id rc=0
  for plat in "${PLATS[@]}"; do
    case $plat in emery) continue ;; flint) id=F5 ;; *) id=F5.$plat ;; esac
    fresh_sync "$id" "$plat"; rc=$(( rc + $? ))
    st_set emery_album 0
  done
  return $rc
}

# ---------------------------------------------------------------- F2: reinstall senza cambi
step_F2() {
  has_plat emery || { say "F2: emery non e' in GATE_PLATS, salto"; return 0; }
  need_emery_album || { sum_line F2 KO prep=fail; return 1; }
  dev_start f2 --album "${PHOTOS[@]}" || { sum_line F2 KO devserver=fail; return 1; }
  run_install emery f2_emery 90 fine_any; local rc=$?
  dev_stop
  tf24 emery
  shot emery f2_emery.png; local src=$? same=na prev
  prev=$(st_get emery_shot)
  [ -n "$prev" ] && [ -f "$SH/$prev" ] && { pixeq "$SH/$prev" "$SH/f2_emery.png" && same=1 || same=0; }
  remember_emery "$LG/f2_emery.log"
  local k n
  k=$(kv "$LG/f2_emery.log" install prefix ready payload piano hello1 n_begin n_fine fine w_storage w_crc warn_pkjs err_pkjs w_err)
  n=$(kv "$LG/f2_emery.log" n_begin | sed 's/.*=//')
  [ "$n" = 0 ] || rc=$(( rc + 1 ))
  sum_line F2 "$(okko $(( rc + src )))" "$k photo_get=$(grep -cE 'GET +/photo/' "$LG/devserver_f2.log") $(shotkv f2_emery.png) same_as_${prev%.png}=$same"
  [ $(( rc + src )) = 0 ] && st_set emery_shot f2_emery.png
  return $(( rc + src ))
}

# ---------------------------------------------------------------- F3: scenari di guasto
step_F3() {
  has_plat emery || { say "F3: emery non e' in GATE_PLATS, salto"; return 0; }
  ensure_build || { sum_line F3 KO build=fail; return 1; }
  local s to rc tot=0 k
  for s in dup crc interrupt; do
    case $s in dup) to=120 ;; crc) to=180 ;; interrupt) to=260 ;; esac
    emu_reset
    dev_start "f3_$s" --album "${PHOTOS[@]}" --scenario "$s" || { sum_line "F3.$s" KO devserver=fail; tot=$((tot + 1)); continue; }
    run_install emery "f3_${s}_emery" "$to" sync_done 3; rc=$?
    dev_stop
    case $s in
      dup) k=$(kv "$LG/f3_${s}_emery.log" scen hook_dup ok failed n_fine fines retry w_end w_err err_pkjs) ;;
      crc) k=$(kv "$LG/f3_${s}_emery.log" scen crc_alt crc_err failed retry n_hello n_fine fines ok_slots w_end w_err err_pkjs) ;;
      interrupt) k=$(kv "$LG/f3_${s}_emery.log" scen hook_stop watchdog abandon w_idle retry n_hello n_fine fines ok_slots w_end w_err err_pkjs) ;;
    esac
    # attese (S5a/S5b): dup -> 1 chunk rinviato e ignorato, 3 foto OK alla prima sync; crc -> CRC_ERR, foto fallita,
    # retry a 30 s, poi OK; interrupt -> stop a 8192, 30 s idle sull'orologio, watchdog 60 s sul telefono, retry, OK
    sum_line "F3.$s" "$(okko $rc)" "rc=$rc $k"
    tot=$(( tot + rc ))
  done
  st_set emery_album 3; st_set emery_shot ""
  remember_emery "$LG/f3_interrupt_emery.log"
  return $tot
}

# ---------------------------------------------------------------- F4: impostazioni dal dev server
step_F4() {
  has_plat emery || { say "F4: emery non e' in GATE_PLATS, salto"; return 0; }
  need_emery_album || { sum_line F4 KO prep=fail; return 1; }
  dev_start f4 --album "${PHOTOS[@]}" --settings "$F4_SETTINGS" || { sum_line F4 KO devserver=fail; return 1; }
  run_install emery f4_emery 90 settings_done; local rc=$?
  dev_stop
  tf24 emery
  shot emery f4_emery.png; local src=$?
  remember_emery "$LG/f4_emery.log"
  local k; k=$(kv "$LG/f4_emery.log" install ready payload piano settings_sent settings_res w_msg10 n_begin fine w_settings w_ui warn_pkjs err_pkjs w_err)
  [[ $k == *'w_msg10=0'* ]] || rc=$(( rc + 1 ))
  sum_line F4 "$(okko $(( rc + src )))" "settings=$F4_SETTINGS $k $(shotkv f4_emery.png)"
  [ $(( rc + src )) = 0 ] && st_set emery_shot f4_emery.png
  return $(( rc + src ))
}

# ---------------------------------------------------------------- F6: config page vera via emu-app-config
# Tool nuovo: stesso flusso (tool_cli F05: file ~/pebble-tool-emu-app-config-*.html, /close?), pypkjs >= 3.0.3 (R08).
cfg_start() {   # cfg_start <plat> <tag>
  say "\$ (bg) BROWSER=true pebble emu-app-config --emulator $1   [timeout -s INT 180, sigdfl] > logs/$2_emu_app_config.log"
  BROWSER=true bash -c 'cd "$1" && exec timeout -s INT 180 python3 "$2" pebble emu-app-config --emulator "$3"' _ \
    "$APP" "$SIGDFL" "$1" > "$LG/$2_emu_app_config.log" 2>&1 &
  CFGPID=$!
}
cfg_stop() {
  [ -n "$CFGPID" ] || return 0
  if kill -0 "$CFGPID" 2>/dev/null; then say "    emu-app-config ancora vivo: SIGINT"; kill -INT "$CFGPID" 2>/dev/null; sleep 2; fi
  kill -0 "$CFGPID" 2>/dev/null && kill "$CFGPID" 2>/dev/null
  wait "$CFGPID" 2>/dev/null; CFGRC=$?
  CFGPID=""
}
# pagina <plat> <tag> <passi.json>: la config page vera dell'app gia' in esecuzione (dev server acceso, log aperti), guidata da
# Firefox senza finestra; torna quando la pagina si e' chiusa, con l'uscita di galleria_browser.py. Lascia PAGHTML (vuota se la
# pagina non si e' aperta) e CFGRC; file logs/<tag>_emu_app_config.{log,html}, <tag>_browser.out, <tag>_geckodriver.log
pagina() {
  local plat=$1 tag=$2 passi=$3 brc i
  PAGHTML=""
  touch "$LG/.${tag}_stamp"; sleep 1
  cfg_start "$plat" "$tag"
  for i in $(seq 1 120); do
    PAGHTML=$(find "$HOME" -maxdepth 1 -name 'pebble-tool-emu-app-config-*.html' -newer "$LG/.${tag}_stamp" 2>/dev/null | head -1)
    [ -n "$PAGHTML" ] && break
    kill -0 "$CFGPID" 2>/dev/null || break
    sleep 0.25
  done
  if [ -n "$PAGHTML" ]; then cp "$PAGHTML" "$LG/${tag}_emu_app_config.html"; say "    file della pagina: $PAGHTML"; else say "    file ~/pebble-tool-emu-app-config-*.html NON comparso"; fi
  XLOG="$LG/${tag}_browser.out" x timeout -s INT 150 python3 "$SIGDFL" python3 "$REPO/tools/galleria_browser.py" --timeout 30 \
    --driver-log "$LG/${tag}_geckodriver.log" --script "$passi"; brc=$?
  for i in $(seq 1 60); do kill -0 "$CFGPID" 2>/dev/null || break; sleep 0.5; done
  cfg_stop
  say "    emu-app-config uscito rc=$CFGRC"
  return $brc
}
# pagina_font <id> <plat> <tag> [chiave=valore...]: il corpo di F6: la pagina cambia il font e salva. L'album di 3 foto c'e' gia'.
# I chiave=valore in piu' sono attese (F6 non ne ha: la sua riga di SUMMARY si confronta con quella delle corse di prima)
pagina_font() {
  local id=$1 plat=$2 tag=$3; shift 3
  CFGRC=na
  local log="$LG/f6_$plat.log" rc src brc stale
  stale=$(ls "$HOME"/pebble-tool-emu-app-config-*.html 2>/dev/null | wc -l)
  [ "$stale" != 0 ] && say "    nota: $stale file ~/pebble-tool-emu-app-config-*.html gia' presenti (ignorati: si usa solo quello piu' nuovo dell'avvio)"
  dev_start "$tag" --page-dir "$APP/src/pkjs/config" || { sum_line "$id" KO devserver=fail; return 1; }
  # relaunch dell'app con i log accesi per tutto il passo: sync iniziale (relay = delta vuoto), poi la pagina
  COLD=0; emu_alive "$plat" || COLD=1
  install_bg "$plat" "$log" 400
  follow "$log" 150 install_ok || { logs_stop; dev_stop; sum_line "$id" KO install=fail; return 1; }
  follow "$log" 60 fine_any || say "    nessuna fine pulita della sync iniziale (continuo)"
  cat > "$LG/${tag}_steps.json" <<EOF
[
 ["open-emu", "30"],
 ["wait", "#s_font", 20],
 ["wait", "js:return !!(window.GalPage && window.GalPage.state)", 20],
 ["sleep", 1],
 ["exec", "var g = window.GalPage, s = g.state || {}; return ['font=' + document.getElementById('s_font').value, 'layout=' + document.getElementById('s_layout').value, 'state_ok=' + !!s.ok, 'platform=' + s.platform, 'fmt=' + s.fmt, 'lang_auto=' + s.lang_auto, 'mode=' + (g.mode ? g.mode() : '?'), 'photos=' + ((s.photos || []).filter(function (p) { return !!p; }).length), 'search=' + location.search.length, 'hash=' + location.hash.length].join(' ')"],
 ["screenshot-full", "$SH/${tag}_page_before_full.png"],
 ["exec", "var s = document.getElementById('s_font'), v = (s.value === '5') ? '2' : '5'; s.value = v; s.dispatchEvent(new Event('input', {bubbles: true})); s.dispatchEvent(new Event('change', {bubbles: true})); return 'font_set=' + s.value"],
 ["sleep", 1],
 ["into-view", "#s_font"],
 ["screenshot", "$SH/${tag}_page_after.png"],
 ["click", "#save"],
 ["sleep", 4],
 ["current-url"]
]
EOF
  pagina "$plat" "$tag" "$LG/${tag}_steps.json"; brc=$?
  follow "$log" 90 cfg_done; rc=$?
  sleep "$GRACE"; logs_stop
  app_fault "$log" && rc=$(( rc + 1 ))
  dev_stop
  python3 "$PARSE" json "$log" > "$log.parsed.json" 2>/dev/null
  [ "$COLD" = 1 ] && warm "$plat"
  tf24 "$plat"
  shot "$plat" "f6_$plat.png"; src=$?
  [ "$plat" = emery ] && remember_emery "$log"
  local k b post getsave
  k=$(kv "$log" install prefix cfg_open cfg_lang cfg_masks cfg_closed cfg_nochange dev_save payload settings_res w_msg10 n_begin n_fine fine w_settings w_ui warn_pkjs err_pkjs w_err)
  b=$(grep -oE '(font|layout|state_ok|platform|fmt|lang_auto|mode|photos|font_set)=[^ "]*' "$LG/${tag}_browser.out" | paste -sd' ' -)
  post=$(grep -oE 'POST +/save -> [0-9]+' "$LG/devserver_$tag.log" | awk '{print $NF}' | paste -sd, -)
  getsave=$(grep -cE 'GET +/save\.json' "$LG/devserver_$tag.log")
  [[ $k == *'w_msg10=0'* ]] || rc=$(( rc + 1 ))
  [ $# = 0 ] || { attese "$id" "$b $k post_save=${post:--}" "$@"; rc=$(( rc + $? )); }
  sum_line "$id" "$(okko $(( rc + src + brc )))" "browser_rc=$brc cfg_rc=$CFGRC html=$([ -n "$PAGHTML" ] && echo 1 || echo 0) $b page_px=$( [ -f "$SH/${tag}_page_after.png" ] && pxsha "$SH/${tag}_page_after.png" || echo none) post_save=${post:--} get_save=$getsave $k $(shotkv "f6_$plat.png")"
  F6SHOT=$(( rc + src ))
  return $(( rc + src + brc ))
}
step_F6() {
  has_plat emery || { say "F6: emery non e' in GATE_PLATS, salto"; return 0; }
  need_emery_album || { sum_line F6 KO prep=fail; return 1; }
  F6SHOT=1
  pagina_font F6 emery f6; local rc=$?
  [ "$F6SHOT" = 0 ] && st_set emery_shot f6_emery.png
  return $rc
}
step_F6.flint() {   # solo se chiesto per nome: quindi un salto qui e' un KO, non un «non serve»
  has_plat flint || { sum_line F6.flint KO "flint=non_in_GATE_PLATS"; return 1; }
  ensure_build || { sum_line F6.flint KO build=fail; return 1; }
  emu_reset
  dev_start prep_flint --album "${PHOTOS[@]}" || { sum_line F6.flint KO devserver=fail; return 1; }
  run_install flint prep_flint 180 sync_done 3 || { dev_stop; sum_line F6.flint KO prep=fail; return 1; }
  dev_stop
  warm flint
  pagina_font F6.flint flint f6_flint state_ok=true platform=flint fmt=2 mode=dev photos=3 font=0 font_set=5 post_save=200 \
    settings_res=OK n_begin=0 cfg_nochange=0 err_pkjs=0 w_err=0
}

# ---------------------------------------------------------------- F7: localStorage dopo pebble kill
lsdump() { { echo "# $(emu_datadir emery)/localstorage"; ls -l "$(emu_datadir emery)/localstorage"; } > "$1" 2>&1; }
step_F7() {
  has_plat emery || { say "F7: emery non e' in GATE_PLATS, salto"; return 0; }
  need_emery_album || { sum_line F7 KO prep=fail; return 1; }
  local crc_before prev rc src same=na k crc_after
  crc_before=$(st_get emery_crc); prev=$(st_get emery_shot)
  dev_stop
  port_busy "$DEVPORT" && { sum_line F7 KO devserver_acceso=1; return 1; }
  lsdump "$LG/f7_localstorage_before_kill.txt"
  x pebble kill; sleep 2          # SIGTERM (pypkjs3 R14): nessuno chiude il dbm.dumb
  lsdump "$LG/f7_localstorage_after_kill.txt"
  run_install emery f7_emery 120 fine_any; rc=$?
  [ "$COLD" = 1 ] && warm emery
  tf24 emery
  shot emery f7_emery.png; src=$?
  [ -n "$prev" ] && [ -f "$SH/$prev" ] && { pixeq "$SH/$prev" "$SH/f7_emery.png" && same=1 || same=0; }
  k=$(kv "$LG/f7_emery.log" install devunreach ready piano n_begin n_fine fine w_storage w_settings w_crc warn_pkjs err_pkjs w_err)
  crc_after=$(kv "$LG/f7_emery.log" crc_last | sed 's/.*=//')
  [[ $k == *'ready=3_foto'* ]] || rc=$(( rc + 1 ))
  [ "$crc_before" = "$crc_after" ] || rc=$(( rc + 1 ))
  sum_line F7 "$(okko $(( rc + src )))" "crc_before=${crc_before:--} crc_after=$crc_after $k $(shotkv f7_emery.png) same_as_${prev%.png}=$same"
  return $(( rc + src ))
}

# ---------------------------------------------------------------- F8: tempi
step_F8() {
  local id plat t dtag log rc=0
  for plat in "${PLATS[@]}"; do
    case $plat in emery) id=F1; dtag=f1 ;; flint) id=F5; dtag=f5 ;; *) id=F5; dtag=f5_$plat ;; esac
    log="$LG/${id,,}_$plat.log"; t=""
    # se F1/F5 fa parte di questa corsa il suo log dev'essere nuovo; F8 da solo legge i log che trova
    case " $REQ " in *" ${id%%.*} "*) [ "$log" -nt "$STARTED" ] ;; esac && t=$(python3 "$PARSE" times "$log" 2>/dev/null)
    [ -n "$t" ] || { t="nolog"; rc=1; }
    sum_line "F8.$plat" "$( [ "$t" = nolog ] && echo KO || echo OK )" "from=$id $t devserver_ms=$(grep -oE 'GET +/photo/[0-9]+\.raw(6r|6|1)\?b64=1 -> 200 +[0-9]+ B +[0-9.]+ ms' "$LG/devserver_$dtag.log" 2>/dev/null | awk '{print $(NF-1)}' | paste -sd, -)"
  done
  return $rc
}

# ---------------------------------------------------------------- F9-F11: aspetto dell'ora foto per foto (AF)
# attese <passo> <riga chiave=valore> <chiave=valore>...: ritorna quante attese non ci sono, e le scrive
attese() {
  local id=$1 k=" $2 " a n=0; shift 2
  for a in "$@"; do
    [[ $k == *" $a "* ]] && continue
    n=$(( n + 1 )); say "    $id: atteso $a, trovato $(grep -oE " ${a%%=*}=[^ ]*" <<< "$k" | head -1)"
  done
  return $n
}
# af_step <id> <timeout_s> <condizione> [arg...]: dev server + install (senza wipe) + scatto + attese. Legge tre elenchi:
#   DEVARGS  argomenti del dev server dopo --album
#   ATTESE   chiavi di flows_parse.py, piu' photo_get, con il valore che devono avere
#   UGUALE   <scatto>=1 (al pixel uguale) o =0 (diverso); se lo scatto non e' di questa corsa si usa l'impronta nota
#            (px_noto, in SUMMARY `same_as_…=1:noto`); se non c'e' neanche quella: `na`, che conta come un'attesa mancata
#   w_err=0 vale per tutti i passi, salvo un w_err diverso in ATTESE
#   VIVO=1 af_step …: il cambio arriva alla foto GIA' a video. Lo scatto a ora fissa non basta: la sua sonda sull'ora cambia
#     slot e ricarica la foto, quindi mostrerebbe l'aspetto giusto anche se il ridisegno dal vivo non facesse niente. Percio'
#     si scatta anche <passo>_emery_vivo.png a log chiuso e PRIMA di ogni altro comando, e dev'essere uguale al pixel allo
#     scatto a ora fissa. Il minuto: passi e ora fissa si danno PRIMA dell'installazione (10:08:00, l'ora che l'emulatore ha
#     gia': nessun cambio di foto); se quando lo scatto finisce il minuto puo' essere cambiato, vivo=tardi, che e' un KO
# px_noto <scatto>: impronta (pxsha) di s20f, cioe' della 1.2.0 con SDK 4.44, per F9-F11 lanciati senza F1 e F4.
# Vale solo all'ora fissa di serie. F9.1 e' per costruzione lo scatto di F4.
px_noto() {
  [ "$EPOCH" = 1795252080 ] || return 1
  case $1 in
    f1_emery.png) echo 200x228:c18f95cf5b7d ;;
    f4_emery.png|f9_1_emery.png) echo 200x228:11769439d78c ;;
    *) return 1 ;;
  esac
}
af_step() {
  local id=$1 to=$2 tag rc src k k2 n u ref want got come noto werr=w_err=0 same="" fix="" vivo="" png; shift 2
  tag=${id,,}; tag=${tag/./_}
  dev_start "$tag" --album "${DEVARGS[@]}" || { sum_line "$id" KO devserver=fail; return 1; }
  if [ -n "$VIVO" ] && emu_alive emery; then
    x pebble emu-steps "$STEPS" --emulator emery
    fix=$(now_ms); x pebble emu-set-time "$EPOCH" --emulator emery
  fi
  run_install emery "${tag}_emery" "$to" "$@"; rc=$?
  png="$SH/${tag}_emery_vivo.png"
  if [ -n "$VIVO" ]; then
    rm -f "$png"; vivo=nessuno
    if [ -z "$fix" ]; then vivo=freddo
    elif grab emery "$png"; then
      # 2 s di margine: l'orologio dell'emulatore parte dopo `fix`, quindi qui il tempo passato e' stimato per eccesso
      [ $(( $(now_ms) - fix )) -lt $(( (58 - EPOCH % 60) * 1000 )) ] && vivo=ok || vivo=tardi
    fi
  fi
  dev_stop
  [ "$COLD" = 1 ] && warm emery
  tf24 emery
  shot emery "${tag}_emery.png"; src=$?
  if [ "$vivo" = ok ]; then
    pixeq "$png" "$SH/${tag}_emery.png" && vivo=1 || { vivo=0; say "    $id: scatto dal vivo diverso da quello a ora fissa: $(pxdiff "$png" "$SH/${tag}_emery.png")"; }
  fi
  k="$(kv "$LG/${tag}_emery.log" install ready payload piano n_begin ok failed looks_res w_msg13 w_schema settings_res w_msg10 fine \
       w_storage w_settings w_crc warn_pkjs err_pkjs w_err) photo_get=$(grep -cE 'GET +/photo/' "$LG/devserver_$tag.log")"
  # a freddo la foto a video dipende dall'ora del PC: queste chiavi restano fuori dal SUMMARY
  k2=$(kv "$LG/${tag}_emery.log" w_key0 w_look_n w_look w_luma_look w_luma_style w_luma_band)
  [ "$COLD" = 1 ] || k="$k $k2"
  case " ${ATTESE[*]}" in *" w_err="*) werr="" ;; esac
  attese "$id" "$k $k2" install=ok $werr err_pkjs=0 "${ATTESE[@]}"; n=$?
  if [ -n "$vivo" ]; then
    [ "$vivo" = 1 ] || { n=$(( n + 1 )); say "    $id: scatto dal vivo: $vivo, atteso 1"; }
    same=" vivo=$vivo"
  fi
  for u in "${UGUALE[@]}"; do
    ref=${u%=*}; want=${u##*=}; got=na; come=""
    if [ -f "$SH/$ref" ] && [ "$SH/$ref" -nt "$STARTED" ]; then
      pixeq "$SH/$ref" "$SH/${tag}_emery.png" && got=1 || got=0
    elif noto=$(px_noto "$ref"); then
      come=:noto; [ "$(pxsha "$SH/${tag}_emery.png")" = "$noto" ] && got=1 || got=0
      say "    $id: $ref non e' di questa corsa: confronto con l'impronta nota $noto"
    fi
    [ "$got" = "$want" ] || { n=$(( n + 1 )); say "    $id: scatto rispetto a $ref: uguale=$got$come, atteso $want"; }
    same="$same same_as_${ref%.png}=$got$come"
  done
  sum_line "$id" "$(okko $(( rc + src + n )))" "$k $(shotkv "${tag}_emery.png")$same"
  return $(( rc + src + n ))
}
af_start() {   # af_start <F9|F10|F11>: emulatore azzerato; 1 = il passo non si puo' fare
  has_plat emery || { say "$1: emery non e' in GATE_PLATS, salto"; return 2; }
  ensure_build || { sum_line "$1" KO build=fail; return 1; }
  emu_reset; st_set emery_shot ""
}
step_F9() {
  local tot=0; af_start F9 || return $(( $? % 2 ))
  DEVARGS=("${PHOTOS[@]}")
  ATTESE=(n_begin=3 looks_res=- w_msg13=- w_schema=-); UGUALE=(f1_emery.png=1)
  af_step F9.0 180 sync_done 3 || tot=1
  # Francois One, «Ora grande» sulla sola foto a video: e' l'aspetto che F4 ottiene con le impostazioni generali
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[1,4,-1,-1]}")
  ATTESE=(n_begin=0 photo_get=0 looks_res=OK w_msg13=0 w_schema=2 w_key0=2 settings_res=-
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0016_lay=1_font=4_sty=0_col=0" w_luma_look=1 w_luma_style=0 w_luma_band=0)
  UGUALE=(f9_0_emery.png=0 f4_emery.png=1)
  VIVO=1 af_step F9.1 90 looks_done || tot=1
  ATTESE=(n_begin=0 photo_get=0 looks_res=- w_msg13=- w_schema=3 w_key0=2 settings_res=-); UGUALE=(f9_1_emery.png=1)
  af_step F9.2 90 fine_any || tot=1
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[-1,-1,-1,-1]}")
  ATTESE=(n_begin=0 photo_get=0 looks_res=OK w_msg13=0 w_schema=3 w_key0=2 settings_res=-
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0000_lay=0_font=0_sty=0_col=0" w_luma_look=1 w_luma_style=0 w_luma_band=0)
  UGUALE=(f9_0_emery.png=1)
  VIVO=1 af_step F9.3 90 looks_done || tot=1
  ATTESE=(n_begin=0 photo_get=0 looks_res=- w_msg13=- w_schema=2 w_key0=2 settings_res=-); UGUALE=(f9_0_emery.png=1)
  af_step F9.4 90 fine_any || tot=1
  # solo il colore (giallo) su una foto senza altre scelte: ridisegno senza toccare strip e fascia, quindi luma(style)
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[-1,-1,-1,3]}")
  ATTESE=(n_begin=0 photo_get=0 looks_res=OK w_msg13=0 w_schema=2 w_key0=2 settings_res=-
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0400_lay=0_font=0_sty=0_col=3" w_luma_look=0 w_luma_style=1 w_luma_band=0)
  UGUALE=(f9_4_emery.png=0)
  VIVO=1 af_step F9.5 90 looks_done || tot=1
  # di nuovo l'aspetto di F9.1 (disposizione e font propri; stile e colore «come le altre»), stavolta da un colore proprio
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[1,4,-1,-1]}")
  ATTESE=(n_begin=0 photo_get=0 looks_res=OK w_msg13=0 w_schema=3 w_key0=2 settings_res=-
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0016_lay=1_font=4_sty=0_col=0" w_luma_look=1 w_luma_style=0 w_luma_band=0)
  UGUALE=(f9_1_emery.png=1 f9_5_emery.png=0)
  VIVO=1 af_step F9.6 90 looks_done || tot=1
  # impostazioni generali, SOLO le due voci che questa foto sceglie da se' («Ora in basso», Staatliches): non cambia niente
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[1,4,-1,-1]}" --settings '{"font":5,"layout":2}')
  ATTESE=(n_begin=0 photo_get=0 looks_res=- w_msg13=- w_schema=3 w_key0=2 settings_res=OK w_msg10=0
          w_look_n=0 w_luma_look=0 w_luma_style=0 w_luma_band=0)
  UGUALE=(f9_6_emery.png=1)
  VIVO=1 af_step F9.7 90 settings_done || tot=1
  # e ora una voce che la foto EREDITA (stile trasparente): qui la foto a video deve cambiare, tenendo disposizione e font
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[1,4,-1,-1]}" --settings '{"font":5,"layout":2,"digit_style":1}')
  ATTESE=(n_begin=0 photo_get=0 looks_res=- w_msg13=- w_schema=3 w_key0=2 settings_res=OK w_msg10=0
          w_settings=persist_layout=2_font=5_sty=0_interval=30_order=0_shake=1_lang=0
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0016_lay=1_font=4_sty=1_col=0" w_luma_look=0 w_luma_style=1 w_luma_band=0)
  UGUALE=(f9_7_emery.png=0)
  VIVO=1 af_step F9.8 90 settings_done || tot=1
  return $tot
}
step_F10() {
  local tot=0; af_start F10 || return $(( $? % 2 ))
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[1,4,-1,-1]}")
  ATTESE=(n_begin=3 looks_res=- w_msg13=- w_schema=-); UGUALE=(f9_1_emery.png=1 f4_emery.png=1)
  af_step F10.0 180 sync_done 3 || tot=1
  ATTESE=(n_begin=0 looks_res=- w_msg13=- w_schema=3 w_key0=2); UGUALE=(f10_0_emery.png=1)
  af_step F10.1 90 fine_any || tot=1
  # la terza foto cambia, senza --looks: la foto nuova nello stesso slot NON deve ereditare l'aspetto di quella tolta
  DEVARGS=("${PHOTOS[0]}" "${PHOTOS[1]}" "$PHOTO4")
  ATTESE=(n_begin=1 looks_res=- w_msg13=- w_schema=3 w_key0=2); UGUALE=(f10_0_emery.png=0)
  af_step F10.2 120 sync_done 1 || tot=1
  ATTESE=(n_begin=0 looks_res=- w_msg13=- w_schema=2 w_key0=2); UGUALE=(f10_2_emery.png=1)
  af_step F10.3 90 fine_any || tot=1
  return $tot
}
step_F11() {
  local tot=0 st="persist_layout=1_font=4_sty=0_interval=30_order=0_shake=1_lang=0"
  has_plat emery || { say "F11: emery non e' in GATE_PLATS, salto"; return 0; }
  [ -f "$OLD_PBW" ] || { say "ERRORE: manca il .pbw vecchio $OLD_PBW (GATE_OLD_PBW)"; sum_line F11 KO old_pbw=assente; return 1; }
  if [ -z "${GATE_OLD_PBW:-}" ] && [ "$(sha256sum "$OLD_PBW" | cut -d' ' -f1)" != "$OLD_SHA" ]; then
    say "ERRORE: $OLD_PBW non e' il file congelato della 1.2.0"; sum_line F11 KO old_pbw=sha; return 1
  fi
  af_start F11 || return $(( $? % 2 ))
  # 1.2.0: tre foto e impostazioni proprie
  PBW="$OLD_PBW"; DEVARGS=("${PHOTOS[@]}" --settings "$F4_SETTINGS")
  ATTESE=(n_begin=3 looks_res=- settings_res=OK w_msg10=0); UGUALE=(f4_emery.png=1)
  af_step F11.0 180 sync_done 3 || tot=1
  # build nuova sopra, senza wipe: foto e impostazioni restano, il file non cambia schema da solo
  PBW=""; DEVARGS=("${PHOTOS[@]}")
  ATTESE=(n_begin=0 looks_res=- w_msg13=- settings_res=- w_schema=2 w_key0=2 w_storage=manifest=persist,valid=3 "w_settings=$st"); UGUALE=(f11_0_emery.png=1)
  af_step F11.1 90 fine_any || tot=1
  # un aspetto: la foto a video torna «Ora in alto» con Anton, cioe' lo scatto di F1
  DEVARGS=("${PHOTOS[@]}" --looks "{\"$LOOK_SLOT\":[0,0,-1,-1]}")
  ATTESE=(n_begin=0 looks_res=OK w_msg13=0 settings_res=- w_schema=2 w_key0=2
          w_look_n=1 "w_look=slot=${LOOK_SLOT}_raw=0005_lay=0_font=0_sty=0_col=0" w_luma_look=1 w_luma_style=0 w_luma_band=0)
  UGUALE=(f11_0_emery.png=0 f1_emery.png=1)
  VIVO=1 af_step F11.2 90 looks_done || tot=1
  ATTESE=(n_begin=0 looks_res=- w_schema=3 w_key0=2 w_storage=manifest=persist,valid=3 "w_settings=$st"); UGUALE=(f11_2_emery.png=1)
  af_step F11.3 90 fine_any || tot=1
  # ritorno alla 1.2.0: ignora il record schema 3 (album vuoto in RAM) e il telefono rimanda foto e impostazioni
  PBW="$OLD_PBW"; DEVARGS=("${PHOTOS[@]}")
  # w_err=1: e' la sua riga `storage: manifest invalid (… schema 3 …): ignored`, qui attesa
  # w_key0=2: ha ignorato il record; con una chiave 0 sconosciuta avrebbe azzerato il file, con le altre chiavi uguali
  ATTESE=(n_begin=3 looks_res=- settings_res=OK w_msg10=0 w_schema=- w_key0=2 w_storage=manifest=default,valid=0 w_err=1); UGUALE=(f11_0_emery.png=1)
  af_step F11.4 180 sync_done 3 || tot=1
  # di nuovo la build nuova: tutto resta tranne gli aspetti, che il PKJS 1.2.0 ha tolto anche dal suo album (atteso, D207)
  PBW=""
  ATTESE=(n_begin=0 looks_res=- w_msg13=- settings_res=- w_schema=2 w_key0=2 w_storage=manifest=persist,valid=3 "w_settings=$st"); UGUALE=(f11_0_emery.png=1)
  af_step F11.5 90 fine_any || tot=1
  return $tot
}
# af_zero: D216 sui log di F1-F7 di questa corsa. 0 = nessuna riga di aspetti per foto (o nessun log da guardare)
af_zero() {
  local f n=0 c=0
  for f in "$LG"/f[1-7]_*.log; do
    [ -f "$f" ] && [ "$f" -nt "$STARTED" ] || continue
    n=$(( n + 1 )); c=$(( c + $(grep -cE '> looks?: |storage: record schema 3|\[sync\] ALBUM_LOOKS' "$f") ))
  done
  [ $n = 0 ] && return 0
  sum_line AF0 "$(okko $c)" "log=$n righe_aspetti=$c"
  [ $c = 0 ]
}

# ---------------------------------------------------------------- uscita pulita
leftovers() {   # il comando di pypkjs porta il token dell'account: sempre mascherato prima di stamparlo
  ps -eo pid,args | grep -E '[q]emu-pebble|[-]m pypkjs|[g]alleria_devserver|[g]eckodriver|[e]mu-app-config|[f]irefox.*-headless|[w]ebsockify' | sed -E 's/--oauth[ =][^ ]+/--oauth [MASCHERATO]/g' | cut -c1-160
}
cleanup() {
  local why=${1:-fine}
  cfg_stop; logs_stop; dev_stop
  x pebble kill; sleep 2
  local left; left=$(leftovers)
  if [ -n "$left" ]; then say "processi residui dopo pebble kill:"; echo "$left" | tee -a "$F/flows.log"; else say "nessun processo residuo (qemu, pypkjs, dev server, geckodriver, firefox headless, emu-app-config)"; fi
  write_summary
  say "=== fine gate_flows label=$L ($why) in $((SECONDS - T0)) s"
}
trap 'trap - INT TERM; say "interrotto"; cleanup interrotto; exit 130' INT TERM

# caricato con il punto (`. gate_flows.sh <etichetta>`, lo fa gate_round.sh): solo le funzioni, nessun passo
[ "${BASH_SOURCE[0]}" = "$0" ] || return 0

# ---------------------------------------------------------------- main
T0=$SECONDS
[ $# -eq 0 ] && set -- F1 F2 F4 F6 F7 F3 F5 F8 F9 F10 F11
REQ="$*"
say "=== gate_flows label=$L passi: $* (tool $TOOLVER, piattaforme ${PLATS[*]}, SDK $SDKV, pypkjs $PYPKJS, EPOCH=$EPOCH $(date -d @"$EPOCH" '+%F %T'), run $RUN_ID)"
copy_apps
ensure_photos || exit 1
[ -f "$SIGDFL" ] && [ -f "$PARSE" ] || { say "ERRORE: mancano $SIGDFL o $PARSE"; exit 1; }
sha256sum "${PHOTOS[@]}" | sed "s#$G/##" > "$F/photos.sha256"
BADSTEPS=""
for s in "$@"; do
  t=$SECONDS
  say "--- passo $s"
  if declare -F "step_$s" >/dev/null; then "step_$s"; rc=$?; else say "ERRORE: passo sconosciuto: $s"; rc=2; fi
  [ $rc = 0 ] || BADSTEPS="$BADSTEPS $s"
  say "--- fine $s rc=$rc ($((SECONDS - t)) s)"
done
af_zero || BADSTEPS="$BADSTEPS AF0"
cleanup fine
say "ESITO: $(wc -w <<< "$BADSTEPS") passi falliti:${BADSTEPS:- nessuno}"
[ -z "$BADSTEPS" ]
