"""Prueba de la interfaz con el mouse real (cliclick / CGEvent) en un REAPER propio: cada accion se verifica leyendo los
sliders. Cada caso prepara su estado sin clics (ui.set), asi un clic perdido no arrastra a los demas.
No tocar el mouse ni el teclado mientras corre. Capturas en tests/out/ui_*.png. Uso: python tests/ui_test.py"""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ui
fails = 0; lost = 0; n = 0


def check(name, cond, got=""):
    global fails, n
    n += 1; fails += not cond; print(f"{'OK ' if cond else 'MAL'} {name}  {got}")


def act(name, fn, sl, want, tol=0.01, tries=3):
    """hace la accion y verifica el slider; si no cambio nada la repite (REAPER a veces pierde un clic inyectado)"""
    global lost
    before = ui.param(sl); v = before
    for i in range(tries):
        fn(); v = ui.param(sl)
        if abs(v - want) <= tol or abs(v - before) > 1e-9: break
        lost += 1
    check(name, abs(v - want) <= tol, f"slider {sl} = {v:g} (esperado {want:g})")
    return v


def dragchk(name, args, sl, ok, reset=None, tries=3):
    """arrastra y verifica ok(antes, despues); si el slider no se movio, repite. reset() vuelve al estado inicial."""
    global lost
    for i in range(tries):
        if reset: reset()
        v0 = ui.param(sl); ui.drag(*args); v1 = ui.param(sl)
        if v1 != v0: break
        lost += 1
    check(name, ok(v0, v1), f"{v0:g} -> {v1:g}")
    return v1


# perilla: (slider, nombre, valor de partida a media carrera, defecto)
KNOBS = [(1, "Cantidad", 50, 100), (2, "Graves", 200, 450), (3, "Agudos", 5000, 3200), (4, "Nasal", 4, 4),
         (11, "Ancho", 30, 30), (6, "Empuje", 6, 6), (7, "Asimetria", 0.3, 0), (20, "Salida", 0, 0),
         (12, "Bits", 8, 0), (13, "Muestreo", 2, 1), (14, "Crujiente", -40, -80), (15, "Cruj. desde", 3000, 3000),
         (9, "Vaiven", 12, 12), (10, "Ondulacion", 10, 0), (8, "Estatica", -40, -40), (16, "Crujido", -40, -80),
         (17, "Densidad", 6, 6), (19, "Tiempo", 1.5, 1.5)]

wid = ui.start(preset=0)
try:
    L = ui.layout()
    ui.shot(ui.OUT / "ui_1_inicio.png", wid)
    # ---- todas las perillas: arrastrar arriba sube, sin tocar las demas
    for sl, nm, v0, d in KNOBS:
        kx, ky = L["knob"](sl)
        dragchk(f"{nm}: arrastrar arriba lo sube", (kx, ky, kx, ky - 40), sl, lambda a, b: b > a, lambda sl=sl, v0=v0: ui.set(sl, v0))
    ui.shot(ui.OUT / "ui_2_perillas.png", wid)
    # ---- doble clic = valor por defecto
    for sl, nm, v0, d in ((1, "Cantidad", 50, 100), (20, "Salida", 3, 0), (13, "Muestreo", 4, 1), (16, "Crujido", -30, -80)):
        ui.set(sl, v0); kx, ky = L["knob"](sl)
        act(f"{nm}: doble clic = {d:g}", lambda: ui.dclick(kx, ky), sl, d)
    # ---- rueda
    # rueda (antes, un clic en el pie suelta un apreton que haya quedado pegado del doble clic; si no se movio, se repite)
    kx, ky = L["knob"](10)
    for i in range(3):
        ui.set(10, 10); v0 = ui.param(10); ui.flush(); ui.cc(f"m:{ui.pt(kx, ky)}"); time.sleep(0.3); ui.wheel(5); v1 = ui.param(10)
        if v1 != v0: break
        lost += 1
    check("Ondulacion: rueda arriba la sube", v1 > v0, f"{v0:g} -> {v1:g}")
    check("La rueda no movio otra perilla", ui.param(16) == -80 and ui.param(13) == 1, f"crujido {ui.param(16):g}, muestreo {ui.param(13):g}")
    # ---- arrastrar abajo baja (una de cada fila)
    for sl, nm, v0 in ((6, "Empuje", 12), (17, "Densidad", 10)):
        kx, ky = L["knob"](sl)
        dragchk(f"{nm}: arrastrar abajo lo baja", (kx, ky, kx, ky + 40), sl, lambda a, b: b < a, lambda sl=sl, v0=v0: ui.set(sl, v0))
    # ---- tipo de saturacion
    ui.set(5, 0)
    for k, nm in ((3, "Duro"), (1, "Cinta"), (2, "Valvula"), (0, "Suave")):
        act(f"Tipo {nm}", lambda k=k: ui.click(*L["type"](k)), 5, k)
    # ---- botones de arriba
    ui.set(21, 1); ui.set(22, 0); ui.set(18, 0)
    act("Oversampling: 4x -> 8x", lambda: ui.click(*L["os"]), 21, 2)
    act("Oversampling: 8x -> sin", lambda: ui.click(*L["os"]), 21, 0)
    act("Oversampling: sin -> 4x", lambda: ui.click(*L["os"]), 21, 1)
    act("Escuchar cambios", lambda: ui.click(*L["delta"]), 22, 1)
    act("Escuchar cambios: apagar", lambda: ui.click(*L["delta"]), 22, 0)
    ui.set(19, 4)
    act("Frenar cinta: prender", lambda: ui.click(*L["frenar"]), 18, 1)
    time.sleep(1.0); ui.shot(ui.OUT / "ui_3_frenando.png", wid)
    act("Frenar cinta: soltar", lambda: ui.click(*L["frenar"]), 18, 0)
    # ---- grafica: arrastrar arriba / abajo = Cantidad
    gx, gy = L["graph"]
    dragchk("Grafica: arrastrar abajo baja la Cantidad", (gx, gy, gx, gy + 80), 1, lambda a, b: b < a - 10, lambda: ui.set(1, 100))
    dragchk("Grafica: arrastrar arriba sube la Cantidad", (gx, gy, gx, gy - 80), 1, lambda a, b: b > a + 10, lambda: ui.set(1, 30))
    # ---- presets: menu, fila 6 = Telefono (Duro, empuje 12, salida +2, graves 300, agudos 3400, ancho 0)
    ui.set(5, 0); ui.set(6, 6)
    check("Presets: se abre el menu", ui.menu_pick(*L["presets"], 6))
    got = [ui.param(k) for k in (5, 6, 20, 2, 3, 11, 1)]
    check("Preset Telefono cargado", got == [3, 12, 2, 300, 3400, 0, 100], " ".join(f"{g:g}" for g in got))
    ui.shot(ui.OUT / "ui_4_telefono.png", wid)
    # ---- clic derecho en la grafica tambien abre los presets: fila 13 = Vinilo viejo
    check("Clic derecho en la grafica: se abre el menu", ui.menu_pick(gx, gy, 13, right=True))
    got = [ui.param(k) for k in (16, 17, 10)]
    check("Preset Vinilo viejo cargado (crujido -30, densidad 6, ondulacion 8)", got == [-30, 6, 8], " ".join(f"{g:g}" for g in got))
    ui.shot(ui.OUT / "ui_5_fin.png", wid)
finally:
    ui.stop()
print(f"\n{n} comprobaciones; clics perdidos y repetidos: {lost}\nFALLAS: {fails}")
sys.exit(1 if fails else 0)
