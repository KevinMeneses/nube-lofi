#!/bin/zsh
# Instala Nube Lofi en REAPER (macOS) como enlace en Effects/Nube Lofi. El enlace apunta al checkout principal aunque
# esto se corra desde un worktree (un worktree se borra al terminar). Para probar un worktree: tests/probar.sh.
set -e
DST="$HOME/Library/Application Support/REAPER/Effects/Nube Lofi"
DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$DIR"
if git -C "$DIR" rev-parse --git-dir >/dev/null 2>&1; then
  MAIN="$(dirname "$(git -C "$DIR" rev-parse --path-format=absolute --git-common-dir)")"
  if [ "$MAIN" != "$DIR" ] && [ -f "$MAIN/nube_lofi.jsfx" ]; then
    echo "Esto es un worktree: enlazo al checkout principal ($MAIN)."; SRC="$MAIN"
  fi
fi
mkdir -p "$DST"
ln -sf "$SRC/nube_lofi.jsfx" "$DST/nube_lofi.jsfx"
[ -f "$DST/nube_lofi.jsfx" ] || { echo "ERROR: el enlace no llega a un archivo"; exit 1; }
echo "Listo: en REAPER busca \"Nube Lofi\" en el navegador de FX (JS: Nube Lofi)."
