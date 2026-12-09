"""Chequeos estáticos del JSFX (los errores que no se ven en los renders):
  1. EEL2 no distingue mayúsculas: dos nombres que solo difieren en eso son la misma variable (a_r pisaba a_R).
  2. @gfx corre en otro hilo: una variable global que escribe la gráfica no puede usarla el audio, y una función
     no puede llamarse desde los dos (sus parámetros y local() se comparten). Lección de Nube Clip.
Devuelve una lista de problemas (vacía = bien). Uso: python tests/lint.py"""
import re, pathlib, collections
SRC = pathlib.Path(__file__).resolve().parent.parent / "nube_lofi.jsfx"


def clean(s):
    s = re.sub(r'"[^"]*"', '""', s); s = re.sub(r'//[^\n]*', '', s)
    return re.sub(r'^(slider\d+|in_pin|out_pin|desc|options):.*$', '', s, flags=re.M)


def problems(src=None):
    s = clean(src if src is not None else SRC.read_text()); out = []
    g = collections.defaultdict(set)
    for w in re.findall(r'(?<![#\w])[A-Za-z_]\w*', s): g[w.lower()].add(w)
    out += [f"mayúsculas: {sorted(v)}" for v in g.values() if len(v) > 1]
    gi = s.index('@gfx'); gfx = s[gi:]; audio = s[:gi]
    loc = set(); fn_gfx = set()
    for m in re.finditer(r'function\s+(\w+)\(([^)]*)\)\s*(?:local\(([^)]*)\))?', gfx):
        fn_gfx.add(m.group(1))
        for part in (m.group(2), m.group(3) or ''): loc |= {p for p in re.split(r'[\s,]+', part) if p}
    assigned = set(re.findall(r'(?<![\w#.])([A-Za-z_]\w*)\s*(?:[-+*/|&]?=)(?!=)', gfx))
    used_audio = set(re.findall(r'(?<![\w#])([A-Za-z_]\w*)', audio))
    # pedidos de la grafica al audio (banderas que el audio lee y borra) y lo que solo usa la grafica: permitidos
    ok = {'upd', 'm_in', 'm_out', 'm_add'}   # bandera de parametros y reinicio de medidores (pedidos de la grafica)
    out += [f"la gráfica escribe una variable del audio: {v}" for v in sorted(assigned - loc - ok) if v in used_audio and not v.startswith(('gfx_', 'mouse_'))]
    fn_audio = set(re.findall(r'function\s+(\w+)\(', audio))
    calls_gfx = set(re.findall(r'(?<![\w#])(\w+)\(', gfx))
    # solo cuenta si el audio tambien la llama (fuera de las definiciones); @slider y @init corren cuando el audio
    # no esta procesando un bloque, asi que solo cuentan @block y @sample
    hot = ''.join(re.findall(r'@(?:block|sample)\n(.*?)(?=\n@|\Z)', audio, re.S))
    calls_audio = set(re.findall(r'(?<![\w#.])(\w+)\(', hot))
    out += [f"función llamada desde el audio y desde la gráfica: {f}" for f in sorted(fn_audio & calls_gfx & calls_audio)]
    return out


if __name__ == '__main__':
    p = problems(); print('\n'.join(p) if p else 'sin problemas')
