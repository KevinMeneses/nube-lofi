#!/bin/zsh
# Renderiza los casos en un REAPER PROPIO (-newinst: instancia aparte, no toca el REAPER del usuario) y verifica la
# respuesta. NUBE_CASE=patron,patron corre solo algunos. Enlaza en Effects/Nube Lofi Dev la referencia (Nube Satura
# 1.0, sacada de git) y, desde un worktree, este nube_lofi.jsfx (para no cambiar el instalado); los borra al terminar.
cd "$(dirname "$0")/.."
PY=${NUBE_PY:-$HOME/Music/ClaudeBeats/.venv/bin/python}   # necesita numpy, scipy y soundfile
[ -f tests/signals/music.wav ] || $PY tests/make_signals.py
mkdir -p tests/out
rm -f tests/out/log.txt tests/out/only.txt
[ -n "$NUBE_CASE" ] && echo "$NUBE_CASE" > tests/out/only.txt
git -C "$HOME/Music/NubeSatura" show 73b0459:nube_satura.jsfx > tests/out/satura10_ref.jsfx || exit 1
DEV="$HOME/Library/Application Support/REAPER/Effects/Nube Lofi Dev"
# si "Nube Lofi Dev" ya estaba (tests/probar.sh, prueba a mano del usuario) se deja como estaba
KEEP=0; [ -e "$DEV/nube_lofi.jsfx" ] && KEEP=1
until mkdir /tmp/nube-reaper.lock 2>/dev/null; do sleep 5; done
trap 'rmdir /tmp/nube-reaper.lock 2>/dev/null; [ $KEEP = 0 ] && rm -f "$DEV/nube_lofi.jsfx"; rm -f "$DEV/satura10_ref.jsfx"; rmdir "$DEV" 2>/dev/null' EXIT
mkdir -p "$DEV"; ln -sf "$PWD/tests/out/satura10_ref.jsfx" "$DEV/satura10_ref.jsfx"
if [ "$(git rev-parse --git-dir)" != "$(git rev-parse --git-common-dir)" ]; then
  ln -sf "$PWD/nube_lofi.jsfx" "$DEV/nube_lofi.jsfx"; echo "JS:Nube Lofi Dev/nube_lofi.jsfx" > tests/out/fx.txt
else
  echo "JS:Nube Lofi/nube_lofi.jsfx" > tests/out/fx.txt
fi
OUTR=$(mktemp)
/Applications/REAPER.app/Contents/MacOS/REAPER -newinst -nosplash "$PWD/tests/render_cases.lua" >"$OUTR" 2>&1 & RPID=$!
sleep 3
if grep -q "activating running instance" "$OUTR" || ! ps -p $RPID >/dev/null; then
  echo "ABORTADO: REAPER no abrió una instancia propia"; cat "$OUTR"; exit 3
fi
for i in $(seq 1 900); do grep -q done tests/out/log.txt 2>/dev/null && break; ps -p $RPID >/dev/null || break; sleep 1; done
sleep 2; ps -o command= -p $RPID 2>/dev/null | grep -q "REAPER -newinst" && kill $RPID
grep -q done tests/out/log.txt || { echo "REAPER no terminó (¿diálogo abierto?)"; tail -5 tests/out/log.txt; exit 1; }
grep -i error tests/out/log.txt
$PY tests/check.py
