"""Verifica los renders de tests/render_cases.lua (tests/out/*.wav). Imprime cada comprobacion y el total de fallas."""
import numpy as np, soundfile as sf, pathlib, re, sys
from scipy.signal import hilbert
T = pathlib.Path(__file__).parent; O = T / "out"; S = T / "signals"; SR = 48000
fails = []; n = 0


MAP = {}
if (O / "map.txt").exists():
    for l in (O / "map.txt").read_text().split("\n"):
        if l.strip(): k, lote, ch = l.split(); MAP[k] = (int(lote), int(ch))
_lotes = {}


def rd(name):
    """el caso sale por su par de canales del lote (master de 64 canales)"""
    if name not in MAP: return None
    lote, ch = MAP[name]
    if lote not in _lotes:
        p = O / f"lote{lote}.wav"
        _lotes[lote] = sf.read(p, always_2d=True, dtype="float64")[0] if p.exists() else None
    x = _lotes[lote]
    return None if x is None else x[:, ch:ch + 2]


def sig(name): return sf.read(S / name, always_2d=True)[0]


def db(x): return 20 * np.log10(max(x, 1e-30))


def ok(cond, msg):
    global n
    n += 1
    print(("ok    " if cond else "FALLA ") + msg)
    if not cond: fails.append(msg)


def null(a, b, name, lim):
    if a is None or b is None: return print("(sin render)", name)
    m = min(len(a), len(b)); d = np.abs(a[:m] - b[:m]).max()
    ok(np.isfinite(d) and db(d) <= lim, f"{name}: diferencia {db(d):.1f} dBFS (<= {lim})")


def cents(x, t0, t1):
    """desviacion del tono de 1 kHz en cents (frecuencia instantanea, suavizada 5 ms), entre t0 y t1 s"""
    ph = np.unwrap(np.angle(hilbert(x[:, 0])))
    f = np.diff(ph) * SR / (2 * np.pi)
    k = int(0.005 * SR); f = np.convolve(f, np.ones(k) / k, "same")
    return 1200 * np.log2(np.clip(f[int(t0 * SR):int(t1 * SR)], 1, None) / 1000)


# ---- igual que Nube Satura 1.0 y claude_radio (misma cadena, mismo codigo)
for c in ["n_def", "n_os0", "n_os8", "n_valv", "n_lofi", "n_delta"] + [f"np{p}" for p in (1, 2, 3, 4, 6, 8, 10, 12)]:
    null(rd(c), rd(c + "_ref"), f"{c} = Satura 1.0", -120)
# claude_radio con la estatica en -80 igual suma ruido de -80 dB (Lofi en -80 la apaga): esa es toda la diferencia
null(rd("r_def"), rd("r_def_ref"), "r_def = claude_radio (salvo su ruido de -80 dB)", -78)

# ---- estatica: al azar, se compara el nivel
a, b = rd("stat"), rd("stat_ref")
if a is not None and b is not None:
    ra, rb = db(np.sqrt(np.mean(a ** 2))), db(np.sqrt(np.mean(b ** 2)))
    ok(abs(ra - rb) < 0.5 and ra > -90, f"estatica: {ra:.1f} dB RMS, Satura 1.0 {rb:.1f}")

# ---- cantidad 0 = la senal original (REAPER compensa la latencia), con vinilo, ondulacion y lo-fi prendidos.
# "Exacto" = bajo -250 dBFS: lo que queda es redondeo de doble precision
EXACT = 10 ** (-250 / 20)
x = rd("null_amt0")
if x is not None:
    m = sig("music.wav"); k = min(len(x), len(m)); e = np.abs(x[:k] - m[:k]).max()
    ok(e < EXACT, f"cantidad 0: igual a la entrada ({db(e):.1f} dBFS)")

# ---- latencia (rafaga a 1.0 s): con oversampling el plugin reporta 24 muestras y REAPER las compensa al renderizar;
# si el reporte estuviera mal, la rafaga saldria corrida
for c, L in (("lat_os", 0), ("lat_off", 0)):
    x = rd(c)
    if x is None: continue
    on = int(np.argmax(np.abs(x[:, 0]) > 0.05))
    ok(on == SR + L, f"{c}: empieza en la muestra {on - SR} (esperada {L})")

# ---- afinacion
x = rd("wow20")
if x is not None:
    c = cents(x, 0.5, 5.5); pk = np.abs(c).max()
    sp = np.abs(np.fft.rfft(c - c.mean())); fr = np.fft.rfftfreq(len(c), 1 / SR); fpk = fr[np.argmax(sp)]
    ok(12 <= pk <= 21 and 0.4 <= fpk <= 0.9, f"ondulacion 20 ct: pico {pk:.1f} ct, ritmo {fpk:.2f} Hz")
x = rd("vai12")
if x is not None:
    c = cents(x, 0.5, 5.5); pk = np.abs(c).max()   # 1200 log2(1 + 12/1200) / ... = ~17.3 ct
    sp = np.abs(np.fft.rfft(c - c.mean())); fr = np.fft.rfftfreq(len(c), 1 / SR); fpk = fr[np.argmax(sp)]
    ok(15.5 <= pk <= 19 and 4.3 <= fpk <= 4.7, f"vaiven 12 (formula de claude_radio, ~17 ct reales): pico {pk:.1f} ct a {fpk:.2f} Hz")

# ---- vinilo
x = rd("vin30")
if x is not None:
    seg = x[:6 * SR]; va = 10 ** (-30 / 20); env = np.abs(seg).max(1)
    # cada chasquido cruza 12 % del nivel una vez (los pops rebotan ~3 ms: se ignoran 10 ms despues de cada uno)
    on = np.flatnonzero((env[1:] > 0.12 * va) & (env[:-1] <= 0.12 * va)); ev = []
    for i in on:
        if not ev or i - ev[-1] > int(0.010 * SR): ev.append(i)
    rate = len(ev) / 6; pk = db(np.abs(seg).max()); rms = db(np.sqrt(np.mean(seg ** 2)))
    corr = np.corrcoef(seg[:, 0], seg[:, 1])[0, 1]
    ok(np.isfinite(seg).all() and 4.5 <= rate <= 7.5 and -40 < pk < -6 and corr < 0.999,
       f"vinilo -30 dB, 6/s: {rate:.1f} chasquidos/s, pico {pk:.1f} dBFS, RMS {rms:.1f} dBFS, correlacion L/R {corr:.2f}")
x = rd("vin_off")
if x is not None: ok(np.abs(x).max() < EXACT, f"vinilo apagado sobre silencio: {db(np.abs(x).max()):.1f} dBFS")

# ---- frenar cinta (prendido de 1.0 a 3.5 s, tiempo 1.5 s)
x = rd("frenar")
if x is not None:
    s = sig("s1000_m20.wav"); m = min(len(x), len(s)); d = np.abs(x[:m] - s[:m]).max(1)
    t_on = np.argmax(d > 1e-9) / SR
    ok(0.98 <= t_on <= 1.03, f"frenar: empieza a {t_on:.3f} s (automatizado a 1.0)")
    i_on = int(t_on * SR)
    ok(d[:i_on].max() < EXACT, "frenar: antes de prender la salida es la entrada exacta")
    c = cents(x, t_on + 0.70, t_on + 0.80); f = 1000 * 2 ** (np.median(c) / 1200)
    ok(470 <= f <= 530, f"frenar: a mitad del tiempo el tono baja a {f:.0f} Hz (esperado 500)")
    q = x[int((t_on + 1.52) * SR):int(3.45 * SR)]
    ok(np.abs(q).max() < EXACT, f"frenar: parada del todo hasta soltar ({db(np.abs(q).max()):.1f} dBFS)")
    nz = np.flatnonzero(np.abs(x[int(3.4 * SR):m]).max(1) > 1e-9)
    t_off = 3.4 + (nz[0] / SR if len(nz) else 9)
    i1 = int((t_off + 0.0105) * SR)
    ok(3.48 <= t_off <= 3.53 and d[i1:m].max() < EXACT, f"frenar: al soltar ({t_off:.3f} s) vuelve a la entrada exacta en 10 ms")

# ---- presets: nada roto ni muy fuerte o muy bajo
mus = sig("music.wav"); rin = db(np.sqrt(np.mean(mus ** 2)))
for p in range(1, 18):
    x = rd(f"preset{p}")
    if x is None: continue
    r = db(np.sqrt(np.mean(x[:len(mus)] ** 2))) - rin; pk = db(np.abs(x).max())
    # Telefono (6) es el de Satura 1.0 tal cual: recorte duro con +2 dB de salida, sube ~5.5 dB
    ok(np.isfinite(x).all() and -14 <= r <= (6 if p == 6 else 4) and pk < 3, f"preset {p}: {r:+.1f} dB RMS de la entrada, pico {pk:.1f} dBFS")

print(f"\n{n} comprobaciones, {len(fails)} fallas")
sys.exit(1 if fails else 0)
