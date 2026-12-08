#!/bin/zsh
# Para probar a mano esta version sin tocar la instalada: enlaza este nube_lofi.jsfx en Effects/Nube Lofi Dev.
# En REAPER: FX browser -> carpeta "Nube Lofi Dev" (o busca "Nube Lofi Dev/nube_lofi"). Al terminar:
# tests/probar.sh limpiar
cd "$(dirname "$0")/.."
DEV="$HOME/Library/Application Support/REAPER/Effects/Nube Lofi Dev"
if [ "$1" = limpiar ]; then
  rm -f "$DEV/nube_lofi.jsfx"; rmdir "$DEV" 2>/dev/null; echo "Borrado Nube Lofi Dev"
else
  mkdir -p "$DEV"; ln -sf "$PWD/nube_lofi.jsfx" "$DEV/nube_lofi.jsfx"
  echo "Listo: en REAPER, FX browser -> JS -> Nube Lofi Dev. Para quitarlo: tests/probar.sh limpiar"
fi
