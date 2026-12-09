"""Captura de la ventana en un REAPER propio (-newinst) con music.wav sonando por Nube Lofi (master en -inf: no suena).
No mueve el mouse ni necesita el foco. Uso: python tests/captura.py [preset] [archivo.png] [segundos]"""
import sys, time, pathlib, subprocess, os
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "tests/out"
DEV = pathlib.Path.home() / "Library/Application Support/REAPER/Effects/Nube Lofi Dev"
mode = sys.argv[1] if len(sys.argv) > 1 else "15"
path = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs/captura.png"
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 14


def git(*a): return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


OUT.mkdir(parents=True, exist_ok=True)
dev = git("rev-parse", "--git-dir") != git("rev-parse", "--git-common-dir")
if dev:
    DEV.mkdir(parents=True, exist_ok=True); l = DEV / "nube_lofi.jsfx"
    if l.is_symlink() or l.exists(): l.unlink()
    l.symlink_to(ROOT / "nube_lofi.jsfx")
(OUT / "fx.txt").write_text(("JS:Nube Lofi Dev/nube_lofi.jsfx" if dev else "JS:Nube Lofi/nube_lofi.jsfx") + "\n")
(OUT / "demo_opts.txt").write_text(mode + "\n"); (OUT / "ui.txt").unlink(missing_ok=True)
while True:
    try: os.mkdir("/tmp/nube-reaper.lock"); break
    except FileExistsError: time.sleep(5)
pid = None
try:
    log = open(OUT / "reaper_ui.log", "w")
    pr = subprocess.Popen(["/Applications/REAPER.app/Contents/MacOS/REAPER", "-newinst", "-nosplash", str(ROOT / "tests/ui_demo.lua")], stdout=log, stderr=log)
    pid = pr.pid; time.sleep(3)
    if "activating running instance" in (OUT / "reaper_ui.log").read_text(): raise SystemExit("ABORTADO: REAPER no abrio una instancia propia")
    # el REAPER propio tarda en arrancar (hasta ~3 min con el del usuario abierto)
    for _ in range(800):
        if (OUT / "ui.txt").exists() and "done" in (OUT / "ui.txt").read_text(): break
        time.sleep(0.5)
    time.sleep(secs)
    w = []
    for _ in range(20):
        out = subprocess.run(["swift", str(ROOT / "tests/winpid.swift"), str(pid)], capture_output=True, text=True).stdout
        w = [l.split(None, 5) for l in out.splitlines() if "Nube Lofi" in l]
        # sin permiso para leer titulos: la ventana del FX es la de 1000 de ancho (el tamanio de @gfx)
        w = w or [l.split(None, 5) for l in out.splitlines() if len(l.split()) >= 5 and l.split()[3] == "1000"]
        if w: break
        time.sleep(0.5)
    if not w: print(out); raise SystemExit("no aparecio la ventana del FX")
    subprocess.run(["screencapture", "-x", "-o", "-l", w[0][0], str(path)], check=True)
    print("captura", path, w[0][3], "x", w[0][4])
finally:
    if pid and "REAPER -newinst" in subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout:
        os.kill(pid, 15)
    if dev:
        (DEV / "nube_lofi.jsfx").unlink(missing_ok=True)
        try: DEV.rmdir()
        except OSError: pass
    try: os.rmdir("/tmp/nube-reaper.lock")
    except OSError: pass
