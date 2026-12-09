<!-- en -->
# Nube Lofi

A free lo-fi / old-radio effect for [REAPER](https://www.reaper.fm), written as a JSFX (macOS / Windows / Linux), part
of the [Nube plugins](https://github.com/KevinMeneses/nube-plugins).

Old radio, telephone, walkie-talkie, cassette, worn tape, vinyl and old samplers in one chain: a 4th-order band-pass
with a nasal bump, saturation (soft, tape, tube, hard; 4x/8x oversampling), static, pitch wobble (4.5 Hz flutter and a
slow, irregular wow), width, bit depth, sample-rate reduction, a "crunchy" high exciter, vinyl crackle (clicks, pops,
surface hiss) and a **tape stop** you can automate. The **Amount** knob morphs from the original signal to the full
effect (the band closes, everything fades in), so automating it makes the song drift into the radio. It used to be
the "Old radio" mode of Nube Satura 1.0: the same chain, sample for sample, now with room to grow.

**Install** — with [ReaPack](https://reapack.com): *Extensions → ReaPack → Import repositories*, paste
`https://github.com/KevinMeneses/nube-plugins/raw/main/index.xml`, then install **Nube Lofi**. Or copy `nube_lofi.jsfx`
into `REAPER/Effects/Nube Lofi/` (on macOS `./install.sh` links it). It shows up as **JS: Nube Lofi**. The interface is
in Spanish.

**How it was made** — designed and built with [Claude Code](https://claude.com/claude-code). Since an AI can't
listen, the chain is checked by rendering test cases inside REAPER (`tests/run.sh`): it nulls against Nube Satura 1.0
and the original `claude_radio`, and the new parts are measured (pitch, click rate, tape-stop speed, latency).

**License** — GPL-3.0-or-later (see `LICENSE`).

---

## Español

Radio vieja, teléfono, cassette, vinilo y sampler viejo para REAPER (JSFX), hermano de
[Nube Satura](https://github.com/KevinMeneses/nube-satura) y los demás Nube. Antes era el modo *Radio vieja* de Nube
Satura 1.0: es la misma cadena (suena idéntico, medido) y ahora tiene su propio plugin para crecer.

![Nube Lofi](docs/captura.png)

La cadena, en orden:

1. **Vinilo** (opcional): chasquidos al azar, algún *pop* grave y soplido de superficie. Entra antes que todo, así
   el disco suena "por la radio".
2. **Vaivén** (4.5 Hz, flutter) y **ondulación** (lenta e irregular, 0.5–0.8 Hz, el *wow* de cassette o vinilo
   torcido): la afinación se mece.
3. **Ancho** (100 % = estéreo original, 0 % = mono como una radio).
4. **Banda**: pasa-altos y pasa-bajos de 4º orden y un realce **nasal** en 1.6 kHz.
5. **Saturación** con la curva elegida (Suave, Cinta, Válvula, Duro), con oversampling 4x u 8x.
6. **Lo-fi**: **muestreo** (retiene cada N muestras: aliasing a propósito), **bits**, y **crujiente** (una copia de
   los agudos saturada fuerte y sumada).
7. **Estática**: ruido filtrado por la misma banda.
8. **Frenar cinta**: al prenderlo la cinta frena hasta parar en el *Tiempo* elegido (el tono cae a cero); al soltarlo
   vuelve a la señal de ahora en 10 ms. Apagado no toca nada.

La **Cantidad** lleva todo de la señal original (0 %) al efecto completo (100 %): la banda se cierra de a poco, el
empuje, el vaivén, el ruido y la salida crecen con ella. Automatízala para que la canción se aleje.

| Control | Qué hace |
|---|---|
| Cantidad | 0 = original, 100 = efecto completo |
| Graves / Agudos | Cortes de la banda (al mínimo / máximo, sin corte) |
| Nasal | Realce en 1.6 kHz, tono de parlante chico |
| Ancho | Estéreo original (100 %) a mono (0 %) |
| Tipo, Empuje, Asimetría | Curva de saturación, cuánto entra, armónicos pares |
| Bits, Muestreo | Menos bits y menos frecuencia de muestreo (sampler viejo) |
| Crujiente, desde | Agudos saturados en paralelo desde esa frecuencia |
| Vaivén | Afinación que oscila a 4.5 Hz (misma escala que Satura 1.0 y claude_radio: "12 cents" mueven ~17) |
| Ondulación | Afinación que se mece lento, irregular (cents reales) |
| Estática | Ruido filtrado por la banda |
| Crujido, Densidad | Vinilo: nivel y chasquidos por segundo |
| Frenar cinta, Tiempo | Tape stop automatizable |
| Salida | Volumen final (crece con la Cantidad) |
| Escuchar cambios | Suena solo la diferencia con la original |

**Presets**: los de Nube Satura 1.0 con los mismos valores (Nube baja: radio Outro 2, radio sutil, lo-fi Outro 2;
Radio vieja AM, Teléfono, Lo-fi cassette, Sampler 12 bits, Crujiente) y nuevos: Radio lejana, Walkie talkie /
megáfono, Cassette gastado, Sampler 8 bits sucio, Vinilo viejo, Disco de 78, Beat lo-fi (vinilo + cinta) y Solo frenar
cinta.

## Instalar

```sh
./install.sh
```

Enlaza `nube_lofi.jsfx` en `Effects/Nube Lofi/`. Con ReaPack se instala solo.

## Pruebas

`tests/run.sh` (REAPER + Python con numpy, scipy y soundfile: `NUBE_PY=/ruta/a/python tests/run.sh`). Abre un REAPER
**propio** (`-newinst`), no toca el que está abierto; desde un worktree prueba un enlace aparte (`Effects/Nube Lofi Dev`,
junto a Nube Satura 1.0 sacada de git como referencia). Cada caso va en su pista y sale por su par de canales de un
master de 64: todos los casos en 2 renders. `tests/captura.py [preset]` saca la captura; `tests/lint.py` revisa lo que no se ve en los renders (EEL2 no distingue
mayúsculas; la gráfica corre en otro hilo).

45 comprobaciones, 0 fallas:

- **Igual que Nube Satura 1.0** (su modo Radio vieja, sacado de git), muestra por muestra: por defecto, sin
  oversampling y a 8x, válvula con asimetría y Cantidad 50 %, lo-fi (8 bits, muestreo / 3.25, crujiente), escuchar
  cambios y los 8 presets heredados: diferencia entre −162 y −600 dBFS (el mismo código).
- **Igual que `claude_radio`** salvo su estática, que en −80 dB no se apaga (−81 dBFS de diferencia, todo ese ruido).
- **Estática**: mismo nivel que Satura 1.0 (−53.8 dB RMS sobre silencio).
- **Cantidad 0 = la señal original**, aun con vinilo, ondulación y lo-fi prendidos; **latencia** con oversampling
  reportada y compensada por REAPER (la ráfaga sale en su lugar).
- **Ondulación 20 cents**: el tono se corre hasta 20.0 cents, a ~0.5 Hz. **Vaivén 12**: 17.4 cents a 4.4 Hz (la
  escala heredada).
- **Vinilo −30 dB, 6/s**: 5.8 chasquidos por segundo, pico −24 dBFS; apagado, silencio.
- **Frenar cinta** (1.5 s, automatizado de 1.0 a 3.5 s): antes de prender la salida es la entrada; a mitad del tiempo
  el tono de 1 kHz está en 500 Hz; después, silencio hasta soltar; al soltar vuelve a la entrada en 10 ms.
- **Presets**: ninguno se rompe ni salta de nivel (−2.2 a +2 dB RMS de la entrada; Teléfono +5.5 dB, igual que en
  Satura 1.0).

**Con el mouse** (`tests/ui_test.py`, REAPER propio, música sonando con el master en −inf): 43 comprobaciones, 0 fallas:
las 18 perillas (arrastrar arriba y abajo, doble clic al valor por defecto, rueda), los 4 tipos, oversampling,
escuchar cambios, frenar cinta, arrastrar en la gráfica (Cantidad) y los presets desde el menú y con clic derecho.
REAPER pierde algunos clics inyectados: se repiten. No mover el mouse mientras corre.

Una IA no oye: falta escuchar los presets nuevos.
