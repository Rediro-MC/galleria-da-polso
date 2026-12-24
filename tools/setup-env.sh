#!/usr/bin/env bash
# Setup dell'ambiente di sviluppo Pebble in user space (Ubuntu 26.04, SENZA sudo). Idempotente.
# Riferimento: PIANO-SVILUPPO-PEBBLE.md §5. Eseguito con successo il 24/08/2026 (Fase 0); dipendenze del tool
# fissate dal 21/11/2026 (D164); dal 24/12/2026 (S20) pebble-tool 5.5.1 (D187) e un solo SDK, il 4.44 (D185).
# Su un computer nuovo: git clone <repo> ~/ProgettiClaude/Pebble && ~/ProgettiClaude/Pebble/tools/setup-env.sh
#
# Cosa fa:
#   1. uv in ~/.local/bin (senza toccare i file rc)            4. SDK Pebble 4.44 (toolchain ARM + QEMU) in ~/.local/share/pebble-sdk,
#   2. Python 3.13 gestito da uv (quello di sistema non ha        per lo sviluppo e le release dello store (fw ≥ 4.44.3, D168),
#      ensurepip)                                                  e lo rende ATTIVO
#   3. pebble-tool pinnato, dipendenze dal file di vincoli      5. librerie runtime di QEMU estratte dai .deb in ~/.local/lib/pebble-deps
#      tools/pebble-tool-constraints.txt (D164)                 6. hook in ~/.bashrc che carica tools/pebble-env.sh (PATH + PEBBLE_QEMU_PATH)
#
# Variabili (tutte facoltative):
#   PEBBLE_TOOL_VERSION      versione di pebble-tool (5.5.1)
#   PEBBLE_TOOL_CONSTRAINTS  file di vincoli per le dipendenze del tool (tools/pebble-tool-constraints.txt; vuota = nessuno)
#   PEBBLE_PYTHON            Python del tool (3.13: con un X.Y diverso il tool ricrea i venv degli SDK, lente tool_cli F03)
#   PEBBLE_SDK_VERSION       l'unico SDK, per sviluppo e release dello store, attivo alla fine (4.44; D168, D185)
# L'SDK ha SEMPRE una versione esplicita: `latest` segue il canale dell'account loggato (tool_cli F08) ed è rifiutato.
# Requisiti non installati da qui: curl, gcc (cobs 1.2.3 si compila), npm ≥ 3 (`pebble sdk install` lo usa per le
# dipendenze JS dell'SDK), apt-get e dpkg-deb (passo 5).
set -euo pipefail

PT_VERSION="${PEBBLE_TOOL_VERSION:-5.5.1}"
PY="${PEBBLE_PYTHON:-3.13}"
SDK="${PEBBLE_SDK_VERSION:-4.44}"
PROJ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # la cartella del clone (di norma ~/ProgettiClaude/Pebble)
CONSTRAINTS="${PEBBLE_TOOL_CONSTRAINTS-$PROJ/tools/pebble-tool-constraints.txt}"
DEPS="$HOME/.local/lib/pebble-deps"
export PATH="$HOME/.local/bin:$PATH"
export PYTHONWARNINGS=ignore   # SyntaxWarning innocui di libpebble2 al primo import

# `pebble sdk install` scarica ~240 MB (SDK 4.44) in $TMPDIR (tool_cli F08): /tmp è un tmpfs piccolo, quindi per la
# durata dello script i file temporanei vanno in una cartella sotto la home (il file scaricato viene cancellato da solo).
# Il TMPDIR di chi lancia lo script resta per `pebble kill`: il tool cerca gli emulatori vivi in
# <tempdir>/pb-emulator.json (sdk/emulator.py:70), e con il TMPDIR del download non li troverebbe.
ORIG_TMPDIR="${TMPDIR-}"
export TMPDIR="$HOME/.cache/pebble-sdk-tmp"
mkdir -p "$TMPDIR"

log() { printf '\n== %s\n' "$*"; }
die() { printf 'ERRORE: %s\n' "$*" >&2; exit 1; }
pebble_kill() {   # prima di reinstallare il tool e di installare o attivare un SDK (tool_cli F02: il tool riusa emulatori e pypkjs ancora vivi)
  if [ -n "$ORIG_TMPDIR" ]; then TMPDIR="$ORIG_TMPDIR" pebble kill; else env -u TMPDIR pebble kill; fi
}
# Le uscite del tool si leggono da una variabile o per intero: con pipefail un `grep -q` o un `awk … exit` che chiude
# la pipe in anticipo farebbe fallire `pebble` per SIGPIPE e quindi la condizione.
pebble_version() { pebble --version 2>/dev/null || true; }   # «Pebble Tool v5.5.1 (active SDK: v4.44)»

case "$SDK" in latest|*[!0-9.]*) die "versione di SDK non valida: «$SDK» (serve una versione esplicita, per esempio 4.44)";; esac
[ -z "$CONSTRAINTS" ] || [ -f "$CONSTRAINTS" ] || die "file di vincoli assente: $CONSTRAINTS"

log "1) uv"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | UV_NO_MODIFY_PATH=1 sh   # «--no-modify-path» è deprecato dall'installer (22/11/2026)
fi
uv --version

log "2) Python $PY gestito da uv"
uv python install "$PY"

log "3) pebble-tool $PT_VERSION (vincoli: ${CONSTRAINTS:-nessuno})"
TOOL_PY="$(uv tool dir)/pebble-tool/bin/python"
deps_match() {   # 0 se il venv del tool ha già tutte le versioni del file di vincoli (o se non ci sono vincoli)
  [ -z "$CONSTRAINTS" ] && return 0
  [ -x "$TOOL_PY" ] || return 1
  local freeze
  freeze="$(uv pip freeze --python "$TOOL_PY" 2>/dev/null)" || return 1
  ! grep -vE '^[[:space:]]*(#|$)' "$CONSTRAINTS" | grep -vxF -f <(printf '%s\n' "$freeze") >/dev/null
}
if ! grep -qE "^Pebble Tool v${PT_VERSION//./\\.}( |\$)" <<<"$(pebble_version)" || ! deps_match; then
  UV_C=()
  [ -z "$CONSTRAINTS" ] || UV_C=(--constraints "$CONSTRAINTS")
  if command -v pebble >/dev/null 2>&1; then pebble_kill || true; fi   # niente emulatori o pypkjs vivi del tool vecchio
  uv tool install "pebble-tool==$PT_VERSION" --python "$PY" ${UV_C[@]+"${UV_C[@]}"} --force
fi
pebble --version
"$TOOL_PY" -c "import importlib.metadata as m, sys; print('Python', sys.version.split()[0]); print(', '.join(n + ' ' + m.version(n) for n in ('pebble-tool', 'pypkjs', 'libpebble2', 'quickjs-ng', 'pillow')))"
if [ -d "$HOME/.pebble-sdk" ]; then
  echo "ATTENZIONE: esiste ~/.pebble-sdk (directory legacy): pebble-tool la userebbe al posto di ~/.local/share/pebble-sdk." >&2
  echo "            Se non contiene nulla di utile, rimuovila: rm -r ~/.pebble-sdk" >&2
fi

log "4) SDK $SDK (sviluppo e release, attivo) in ~/.local/share/pebble-sdk"
# Su disco (installazione da zero del 22/11/2026): 4.44 707 MB (download ~240 MB).
# `pebble sdk install` ATTIVA da solo l'SDK che installa; se è già installato ma non attivo, in coda c'è un
# `pebble sdk activate`.
installed_sdks() {   # le versioni della sezione «Installed SDKs:» di `pebble sdk list` («4.44 (active)», …)
  { pebble sdk list 2>/dev/null || true; } | awk '/^Installed SDKs:/ { s = 1; next } /^[[:space:]]*$/ { s = 0 } s { print $1 }'
}
INSTALLED="$(installed_sdks)"
KILLED=0
if printf '%s\n' "$INSTALLED" | grep -qxF "$SDK"; then
  echo "SDK $SDK già installato"
else
  command -v npm >/dev/null 2>&1 || die "pebble sdk install vuole npm ≥ 3 nel PATH (dipendenze JS dell'SDK): installare Node.js in user space e rilanciare"
  pebble_kill; KILLED=1
  pebble sdk install "$SDK"
fi
if ! grep -qF "(active SDK: v$SDK)" <<<"$(pebble_version)"; then
  [ "$KILLED" = 1 ] || pebble_kill
  pebble sdk activate "$SDK"
fi
pebble sdk list
grep -qF "(active SDK: v$SDK)" <<<"$(pebble_version)" || die "l'SDK attivo non è il $SDK"
OTHERS="$(printf '%s\n' "$INSTALLED" | grep -vxF "$SDK" | tr '\n' ' ' || true)"   # solo un avviso: qui non si rimuove nulla
OTHERS="${OTHERS%"${OTHERS##*[! ]}"}"
[ -z "$OTHERS" ] || echo "Altri SDK sul disco oltre al $SDK (il progetto ne usa uno solo, D185): $OTHERS. Per toglierne uno: pebble sdk uninstall <versione> (via anche i dati del suo emulatore, salvo --keep-data)"

log "5) librerie runtime di QEMU senza sudo (libsdl2-classic, libxss1, libsndio7.0)"
mkdir -p "$DEPS"
if [ ! -f "$DEPS/root/usr/lib/x86_64-linux-gnu/sdl2-classic/libSDL2-2.0.so.0" ]; then
  ( cd "$DEPS" && rm -f ./*.deb && apt-get download libsdl2-classic libxss1 libsndio7.0 \
    && for d in ./*.deb; do dpkg-deb -x "$d" root; done )
fi
Q="$HOME/.local/share/pebble-sdk/SDKs/current/toolchain/bin/qemu-pebble"
MISSING="$(LD_LIBRARY_PATH="$DEPS/root/usr/lib/x86_64-linux-gnu:$DEPS/root/usr/lib/x86_64-linux-gnu/sdl2-classic" ldd "$Q" | grep "not found" || true)"
if [ -n "$MISSING" ]; then
  printf 'ERRORE: a qemu-pebble mancano ancora librerie:\n%s\n' "$MISSING" >&2
  exit 1
fi
QV="$("$PROJ/tools/qemu-pebble-wrapper" --version)"   # catturata: con pipefail un `| head -1` potrebbe chiudere la pipe a QEMU
printf '%s\n' "${QV%%$'\n'*}"

log "6) hook in ~/.bashrc"
if ! grep -qs "tools/pebble-env.sh" "$HOME/.bashrc"; then
  printf '\n# >>> Pebble dev env (ProgettiClaude/Pebble, Fase 0) >>>\n[ -f "%s/tools/pebble-env.sh" ] && . "%s/tools/pebble-env.sh"\n# <<< Pebble dev env <<<\n' "$PROJ" "$PROJ" >> "$HOME/.bashrc"
  echo "aggiunto"
else
  echo "già presente"
fi

cat <<EOF

Fatto. In una nuova shell (oppure: . $PROJ/tools/pebble-env.sh):
  cd $PROJ/apps/hello-emery && pebble build && pebble install --emulator emery && pebble screenshot --emulator emery
Senza display X/Wayland aggiungere --vnc ai comandi che usano l'emulatore.
EOF
