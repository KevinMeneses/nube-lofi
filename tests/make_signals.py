"""Senales de prueba (48 kHz, float32)."""
import numpy as np, soundfile as sf, pathlib
D = pathlib.Path(__file__).parent / "signals"; D.mkdir(exist_ok=True)
SR = 48000
def a(db): return 10 ** (db / 20)
def save(name, *ch): sf.write(D / name, np.stack(ch, 1).astype(np.float32), SR, subtype="FLOAT")
n = SR * 6; t = np.arange(n) / SR
# tono para medir la afinacion (vaiven, ondulacion, frenar): 1 kHz a -20 (casi lineal en la curva)
s = a(-20) * np.sin(2 * np.pi * 1000 * t); save("s1000_m20.wav", s, s)
save("silence.wav", np.zeros(n), np.zeros(n))
# rafaga desde 1.0 s empezando en el pico (latencia): 1 kHz a -20
b = np.zeros(SR * 2); i0 = SR; tt = np.arange(SR * 2) / SR
b[i0:] = a(-20) * np.cos(2 * np.pi * 1000 * (tt[i0:] - 1.0)); save("burst.wav", b, b)
# musica real: 20 s del premaster de Nube baja
mp = pathlib.Path.home() / "Music/ClaudeBeats/Mezcla/nube_baja_mezcla_premaster_X20.wav"
x, sr = sf.read(mp, start=int(40 * SR), frames=20 * SR)
assert sr == SR
sf.write(D / "music.wav", x.astype(np.float32), SR, subtype="FLOAT")
print("ok", sorted(p.name for p in D.iterdir()))
