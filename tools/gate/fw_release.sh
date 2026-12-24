#!/usr/bin/env bash
# fw_release.sh start <piattaforma> <cartella_immagini> [porta_base] [--ritardo MS]
# fw_release.sh stop  [<piattaforma>-<porta> | tutti]
# fw_release.sh stato
#
# Prova un .pbw su un firmware di RELEASE di PebbleOS, piu' nuovo di quello dell'SDK: avvia a mano il QEMU dell'SDK attivo
# con le immagini sdkshell_qemu_<piattaforma>_* gia' scaricate e stampa i comandi `pebble ... --qemu` pronti da incollare.
# Come si scaricano le immagini e che cosa NON si puo' provare: README.md qui accanto.
#   start   piattaforma emery, flint o gabbro; porta_base di serie 13100, 13110, 13120. Porte usate: P controllo,
#           P+1 console, P+2 monitor, P+5 proxy (solo con --ritardo). Flash nuova a ogni avvio. Con --ritardo MS (40)
#           la console passa da ritardo.py: serve per la sync delle foto.
#   stop    chiude per PID il pypkjs di quella porta, il proxy e QEMU, e cancella la copia delle immagini. Senza argomento
#           va bene solo se c'e' un'istanza sola. Non usa `pebble kill`: gli altri emulatori restano accesi.
#   stato   le istanze conosciute e che cosa e' vivo
# Uscite in $GATE_ROOT/fw/<piattaforma>-<porta>/ (GATE_ROOT di serie ~/galleria-gate/gate): pids, qemu.log, ritardo.log.
# Uscita 0 = fatto; 1 = QEMU, proxy o firmware non partito, o qualcosa non si e' chiuso; 2 = argomenti, immagini, porte o SDK.
#
# INSIDIE:
#  1. pypkjs prova la console per 2 s e poi ripiega IN SILENZIO sulla porta di controllo, dove la 4.48 non risponde piu':
#     percio' start aspetta che il firmware accetti una sessione, come fa pypkjs, prima di stampare i comandi;
#  2. ogni porta seriale di QEMU accetta un client per volta: tutti i comandi dopo l'installazione passano dal pypkjs
#     avviato da quella, che il tool ritrova in $TMPDIR/pb-qemu-pypkjs-<P>.json. Non cambiare TMPDIR;
#  3. il «telefono» (localStorage di pypkjs) e' quello dell'SDK attivo e NON e' nuovo a ogni avvio: start lo segnala;
#  4. la riga di comando di pypkjs contiene il token dell'account: qui si leggono i processi senza stamparne mai gli argomenti.
set -u
# percorsi fisici (pwd -P): i processi si riconoscono dagli argomenti, che devono essere gli stessi anche passando da un link
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO="$(cd "$HERE/../.." && pwd)"
. "$REPO/tools/pebble-env.sh"
G="${GATE_ROOT:-$HOME/galleria-gate/gate}"
mkdir -p "$G/fw" && G="$(cd "$G" && pwd -P)" || { echo "GATE_ROOT non utilizzabile: $G"; exit 2; }
FW="$G/fw"
BOOTSECS=30

say() { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*"; }
PROBLEMS=0
bad() { PROBLEMS=$((PROBLEMS + 1)); say "$*"; }
die() { say "$*"; exit 2; }
usage() { sed -n '2,4s/^# //p' "${BASH_SOURCE[0]}"; exit 2; }

port_busy() { [ -n "$(ss -Hltn "sport = :$1")" ]; }

# has_args <pid> <testo>...: vivo, e fra i suoi argomenti c'e' OGNI testo, per intero (un PID riciclato non inganna)
has_args() {
  local pid=$1 a w ok; shift
  local -a args=()
  mapfile -d '' -t args 2>/dev/null < "/proc/$pid/cmdline" || return 1
  for w in "$@"; do
    ok=0; for a in ${args[@]+"${args[@]}"}; do [ "$a" = "$w" ] && ok=1; done
    [ $ok = 1 ] || return 1
  done
}
# pypkjs_of <P>: i PID dei pypkjs avviati dal tool con --qemu <host>:<P>
pypkjs_of() {
  local p
  for p in $(pgrep -f -- '-m pypkjs '); do
    { has_args "$p" pypkjs --qemu "localhost:$1" || has_args "$p" pypkjs --qemu "127.0.0.1:$1"; } && echo "$p"
  done
}
# load <cartella>: legge il file pids (solo chiavi note, mai eseguito)
load() {
  QEMU_PID="" PROXY_PID="" PORT=""
  local K V
  while IFS='=' read -r K V; do
    case "$V" in ''|*[!0-9]*) continue ;; esac
    case "$K" in qemu) QEMU_PID=$V ;; ritardo) PROXY_PID=$V ;; porta) PORT=$V ;; esac
  done < "$1/pids"
}
qemu_alive() { [ -n "$QEMU_PID" ] && has_args "$QEMU_PID" "if=mtd,format=raw,file=$1/spi.bin"; }
proxy_alive() { [ -n "$PROXY_PID" ] && has_args "$PROXY_PID" "$HERE/ritardo.py" "$((PORT + 5))"; }

# end_pid <nome> <pid>: SIGTERM, 5 s di attesa, poi SIGKILL
end_pid() {
  local i
  kill "$2" 2>/dev/null
  for i in $(seq 25); do kill -0 "$2" 2>/dev/null || { say "  chiuso $1 (PID $2)"; return; }; sleep 0.2; done
  kill -9 "$2" 2>/dev/null; sleep 0.5
  if kill -0 "$2" 2>/dev/null; then bad "  $1 (PID $2) NON si chiude"; else say "  chiuso $1 (PID $2) con SIGKILL"; fi
}

# stop_one <istanza>: il file pids si cancella solo se tutto si e' chiuso; altrimenti l'istanza resta in elenco
stop_one() {
  local d="$FW/$1" p before=$PROBLEMS
  load "$d"
  [ -n "$PORT" ] || { bad "$1: file pids illeggibile ($d/pids)"; return; }
  say "stop $1"
  for p in $(pypkjs_of "$PORT"); do end_pid pypkjs "$p"; done
  proxy_alive && end_pid ritardo.py "$PROXY_PID"
  qemu_alive "$d" && end_pid QEMU "$QEMU_PID"
  rm -f "${TMPDIR:-/tmp}/pb-qemu-pypkjs-$PORT.json" "$d/spi.bin" "$d/micro.bin"
  local -a ports=("$PORT" $((PORT + 1)) $((PORT + 2)))
  [ -n "$PROXY_PID" ] && ports+=($((PORT + 5)))     # senza proxy P+5 puo' essere di un'altra istanza
  for p in "${ports[@]}"; do
    port_busy "$p" && bad "  la porta $p e' ancora occupata"
  done
  if [ "$PROBLEMS" = "$before" ]; then rm -f "$d/pids"; else say "  $1 resta in elenco: riprovare con $0 stop $1"; fi
}

instances() { local f; for f in "$FW"/*/pids; do [ -f "$f" ] && basename "$(dirname "$f")"; done; }

# wait_boot <porta console>: 0 = il firmware accetta sessioni a trame; 3 = avviato ma senza trame; 1 = non risponde
wait_boot() {
  python3 - "$1" "$BOOTSECS" <<'PY'
import base64, socket, struct, sys, time, zlib
port, secs = int(sys.argv[1]), float(sys.argv[2])
def frame(op):                      # formato di pypkjs/runner/emulator_transport.py, canale P, seq 0
    body = bytes([0, op])
    return b'\x1b_P' + base64.b64encode(body + struct.pack('<I', zlib.crc32(body, zlib.crc32(b'P')))) + b'\x1b\\'
OPEN, CLOSE = frame(2), frame(3)
end, seen, raw = time.monotonic() + secs, None, b''
try:
    s = socket.create_connection(('localhost', port), timeout=5)
    s.settimeout(0.5)
    while time.monotonic() < end:
        s.sendall(OPEN)
        try:
            data = s.recv(65536)
        except socket.timeout:
            data = None
        if data == b'':
            sys.exit(1)
        raw += data or b''
        if OPEN in raw:
            s.sendall(CLOSE)
            time.sleep(0.5)
            sys.exit(0)
        if seen is None and any(t in raw for t in (b'<SDK Home>', b'<Launcher>', b'Ready for communication')):
            seen = time.monotonic()     # i testi che aspetta il tool: firmware partito
        if seen is not None and time.monotonic() - seen > 5:
            sys.exit(3)
except OSError:
    pass
sys.exit(1)
PY
}

cmd_start() {
  local ms="" i
  local -a pos=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --ritardo) ms="${2:-}"; case "$ms" in ''|*[!0-9]*) die "--ritardo vuole i millisecondi (di norma 40)" ;; esac; shift 2 ;;
      -*) die "opzione sconosciuta: $1" ;;
      *) pos+=("$1"); shift ;;
    esac
  done
  [ ${#pos[@]} -ge 2 ] && [ ${#pos[@]} -le 3 ] || usage
  local plat="${pos[0]}" img="${pos[1]}" cpu base
  local -a audio=(-audio "driver=sdl,id=audio0") display=(-display "sdl,show-cursor=on")
  # stessi argomenti di pebble_tool/sdk/emulator.py per le schede nuove (SDK > 4.9.148)
  case "$plat" in
    emery)  cpu=cortex-m33; base=13100 ;;
    flint)  cpu=cortex-m4;  base=13110 ;;
    gabbro) cpu=cortex-m33; base=13120; audio=() ;;
    *) die "piattaforma non valida: '$plat' (emery, flint o gabbro)" ;;
  esac
  local P="${pos[2]:-$base}"
  case "$P" in *[!0-9]*|0*|??????*) die "porta non valida: $P" ;; esac
  [ "$P" -ge 1024 ] && [ "$P" -le 65530 ] || die "porta non valida: $P (1024-65530)"

  # immagini: una sola versione per cartella
  local -a micro spi
  mapfile -t micro < <(compgen -G "$img/sdkshell_qemu_${plat}_*_micro_flash.bin")
  mapfile -t spi < <(compgen -G "$img/sdkshell_qemu_${plat}_*_spi_flash.bin")
  if [ ${#micro[@]} != 1 ] || [ ${#spi[@]} != 1 ]; then
    say "in '$img' servono UNA sdkshell_qemu_${plat}_<versione>_micro_flash.bin e UNA ..._spi_flash.bin (trovate ${#micro[@]} e ${#spi[@]})."
    say "Per scaricarle (cartella fuori dal repo, una per versione):"
    echo "  gh release download v4.48.3 -R coredevices/PebbleOS -p 'sdkshell_qemu_${plat}*' -D ~/galleria-gate/fw-img/v4.48.3"
    exit 2
  fi
  local ver; ver="$(basename "${micro[0]}" _micro_flash.bin)"; ver="${ver#sdkshell_qemu_"${plat}"_}"
  [ "$(basename "${spi[0]}")" = "sdkshell_qemu_${plat}_${ver}_spi_flash.bin" ] || die "le due immagini sono di versioni diverse in '$img'"

  # SDK e tool
  local sdk="$HOME/.local/share/pebble-sdk/SDKs/current"
  [ -d "$sdk/" ] || die "nessun SDK attivo ($sdk): pebble sdk list"
  sdk="$(readlink -f "$sdk")"
  "$PEBBLE_QEMU_PATH" --version > /dev/null 2>&1 || die "il QEMU dell'SDK attivo non parte: $PEBBLE_QEMU_PATH --version"
  # niente `| grep -q`: chiuderebbe la pipe in faccia al tool
  case "$(pebble install --help 2>/dev/null)" in *--qemu-console*) ;; *) die "pebble-tool senza --qemu-console: serve la 5.5.1" ;; esac

  # istanza gia' presente e porte
  local name="$plat-$P" d="$FW/$plat-$P"
  [ -f "$d/pids" ] && die "$name esiste gia': $0 stop $name"
  local -a ports=("$P" $((P + 1)) $((P + 2)) $((P + 5)))
  for i in "${ports[@]}"; do port_busy "$i" && die "la porta $i e' occupata (servono ${ports[*]}): altra porta_base, o $0 stato"; done
  if [ -z "${DISPLAY:-}" ]; then
    display=(-display none); [ ${#audio[@]} -gt 0 ] && audio=(-audio "driver=none,id=audio0")
  fi

  mkdir -p "$d" && cp "${micro[0]}" "$d/micro.bin" && cp "${spi[0]}" "$d/spi.bin" && chmod u+w "$d/spi.bin" \
    || die "copia delle immagini in $d non riuscita"
  say "start $name: PebbleOS $ver, QEMU dell'SDK $(basename "$sdk"), porte $P/$((P + 1))/$((P + 2)), cartella $d"
  local t="server=on,wait=off" t0=$SECONDS
  setsid "$PEBBLE_QEMU_PATH" -rtc base=localtime -serial null -serial "tcp::$P,$t" -serial "tcp::$((P + 1)),$t" \
    -kernel "$d/micro.bin" -monitor "tcp::$((P + 2)),$t" -machine "pebble-$plat" -cpu "$cpu" \
    -drive "if=mtd,format=raw,file=$d/spi.bin" ${audio[@]+"${audio[@]}"} "${display[@]}" \
    > "$d/qemu.log" 2>&1 < /dev/null &
  QEMU_PID=$!
  printf 'porta=%s\nqemu=%s\n' "$P" "$QEMU_PID" > "$d/pids"
  for i in $(seq 50); do port_busy $((P + 1)) && break; kill -0 "$QEMU_PID" 2>/dev/null || break; sleep 0.2; done
  if ! port_busy $((P + 1)); then
    bad "QEMU non e' partito:"; tail -5 "$d/qemu.log"; stop_one "$name"; exit 1
  fi
  wait_boot $((P + 1))
  case $? in
    0) say "firmware partito in $((SECONDS - t0)) s, console a trame" ;;
    3) say "ATTENZIONE: firmware partito ma senza trame sulla console (PebbleOS < 4.48?): pypkjs usera' la porta di controllo" ;;
    *) sleep 1      # se QEMU sta morendo la console cade prima del processo
       if qemu_alive "$d"; then bad "il firmware non risponde sulla console (attesa massima $BOOTSECS s)"
       else bad "QEMU si e' chiuso durante l'avvio:"; fi
       tail -5 "$d/qemu.log"; stop_one "$name"; exit 1 ;;
  esac
  local con=$((P + 1))
  if [ -n "$ms" ]; then
    con=$((P + 5))
    setsid python3 "$HERE/ritardo.py" "$con" $((P + 1)) "$ms" > "$d/ritardo.log" 2>&1 < /dev/null &
    PROXY_PID=$!
    echo "ritardo=$PROXY_PID" >> "$d/pids"
    for i in $(seq 25); do port_busy "$con" && break; sleep 0.2; done
    port_busy "$con" || { bad "ritardo.py non e' partito:"; cat "$d/ritardo.log"; stop_one "$name"; exit 1; }
    say "ritardo.py: $con -> $((P + 1)), $ms ms"
  fi
  local ls="$(dirname "$(dirname "$sdk")")/$(basename "$sdk")/$plat/localstorage"
  [ -d "$ls" ] && say "ATTENZIONE: il «telefono» $plat ha gia' dei dati ($ls): per partire da zero, stop, \`pebble wipe\` e di nuovo start"
  cat <<TXT

Installazione (avvia pypkjs, il «telefono»; Ctrl-C chiude solo il log):
  pebble install FILE.pbw --qemu localhost:$P --pypkjs --platform $plat --qemu-console localhost:$con --logs
Comandi successivi (riusano quel pypkjs):
  pebble screenshot --no-open shot.png --qemu localhost:$P
  pebble emu-steps 6532 --qemu localhost:$P
  pebble emu-set-timeline-quick-view on --qemu localhost:$P
  pebble install FILE.pbw --qemu localhost:$P --logs
Alla fine:
  $0 stop $name
TXT
}

cmd_stop() {
  [ $# -le 1 ] || usage
  local -a all=(); mapfile -t all < <(instances)
  local n
  case "${1:-}" in
    '') case ${#all[@]} in
          0) say "nessuna istanza da chiudere"; return ;;
          1) stop_one "${all[0]}" ;;
          *) die "istanze: ${all[*]}. Dire quale, oppure: stop tutti" ;;
        esac ;;
    tutti) [ ${#all[@]} -gt 0 ] || say "nessuna istanza da chiudere"
           for n in ${all[@]+"${all[@]}"}; do stop_one "$n"; done ;;
    */*) die "nome non valido: $1" ;;
    *) [ -f "$FW/$1/pids" ] || die "istanza sconosciuta: $1 (conosciute: ${all[*]:-nessuna})"; stop_one "$1" ;;
  esac
}

cmd_stato() {
  local n d q r p
  local -a all=(); mapfile -t all < <(instances)
  [ ${#all[@]} -gt 0 ] || { say "nessuna istanza"; return; }
  for n in "${all[@]}"; do
    d="$FW/$n"; load "$d"
    if qemu_alive "$d"; then q="vivo ($QEMU_PID)"; else q=MORTO; fi
    if [ -z "$PROXY_PID" ]; then r=no; elif proxy_alive; then r="vivo ($PROXY_PID)"; else r=MORTO; fi
    p="$(pypkjs_of "${PORT:-0}" | tr '\n' ' ')"
    say "$n: QEMU $q; ritardo.py $r; pypkjs ${p:-no}"
  done
}

case "${1:-}" in
  start) shift; cmd_start "$@" ;;
  stop) shift; cmd_stop "$@" ;;
  stato) cmd_stato ;;
  *) usage ;;
esac
[ "$PROBLEMS" = 0 ]
