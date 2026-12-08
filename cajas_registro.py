"""Cajas de registro para que el cableado se pueda jalar sin forzar el conductor.

Criterio (E05): entre dos puntos de jalado (tablero, caja de un aparato, caja de paso
o registro) se permiten como máximo MAX_CURVAS curvas de 90° (270°). Además, cada
derivación en T de la tubería necesita una caja. Sin dependencias de Blender.

Entrada: rutas [{'id','planta','grupo_color','puntos':[(x,y,z),...]}], cajas fijas
(aparatos y cajas de paso existentes). Salida: lista de registros nuevos con su motivo.
"""
from collections import defaultdict
import math

MAX_CURVAS = 3
TOL = 1e-4


def _k(p):
    return tuple(round(v, 4) for v in p)


def _on_segment(p, a, b):
    """p sobre el tramo ortogonal a-b (incluye extremos)."""
    axes = [i for i in range(3) if abs(a[i] - b[i]) > TOL]
    if len(axes) != 1:
        return False
    ax = axes[0]
    if any(abs(p[i] - a[i]) > TOL for i in range(3) if i != ax):
        return False
    lo, hi = sorted((a[ax], b[ax]))
    return lo - TOL <= p[ax] <= hi + TOL


def _refine(routes):
    """Parte cada tramo en los vértices de otras rutas del mismo grupo y planta."""
    verts = defaultdict(set)
    for r in routes:
        for p in r['puntos']:
            verts[(r['planta'], r['grupo_color'])].add(_k(p))
    out = []
    for r in routes:
        vs = verts[(r['planta'], r['grupo_color'])]
        pts = [_k(r['puntos'][0])]
        for a, b in zip(r['puntos'], r['puntos'][1:]):
            a, b = _k(a), _k(b)
            inner = [v for v in vs if v not in (a, b) and _on_segment(v, a, b)]
            inner.sort(key=lambda v: math.dist(a, v))
            for v in inner + [b]:
                if v != pts[-1]:
                    pts.append(v)
        out.append({**r, 'puntos': pts})
    return out


def _direction(a, b):
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d)) or 1
    return tuple(round(v / n, 3) for v in d)


def calcular(routes, cajas, radio_caja=0.16):
    """cajas: iterable de (x,y,z) ya existentes. Devuelve (registros, resumen)."""
    routes = _refine(routes)
    fijas = [_k(c) for c in cajas]

    def cubierto(p):
        # Un vértice a la altura de una caja y a <= radio_caja en planta ya entra en esa caja.
        return any(abs(p[2] - c[2]) < 0.02 and math.dist(p[:2], c[:2]) <= radio_caja for c in fijas)

    # 1) Derivaciones en T: nodos de grado >= 3 en la red de cada grupo y planta.
    grado = defaultdict(set)
    for r in routes:
        g = (r['planta'], r['grupo_color'])
        for a, b in zip(r['puntos'], r['puntos'][1:]):
            grado[(g, a)].add(b)
            grado[(g, b)].add(a)
    registros = {}

    def cerca_registro(g, p, radio=0.25):
        # Una caja de registro de 0.10 m recibe tramos que lleguen a <= 0.25 m en la misma losa o muro.
        return any(h == g and abs(q[2] - p[2]) < 0.02 and math.dist(q[:2], p[:2]) <= radio for (h, q) in registros)

    for (g, p), vecinos in sorted(grado.items()):
        if len(vecinos) >= 3 and not cubierto(p) and p[2] > -0.05 and not cerca_registro(g, p):
            registros[(g, p)] = 'derivacion'

    # 2) Curvas entre puntos de jalado: inserción voraz hasta cumplir MAX_CURVAS.
    def es_jalado(g, p, inicio):
        return inicio or cubierto(p) or (g, p) in registros or cerca_registro(g, p)

    cambios = True
    while cambios:
        cambios = False
        for r in routes:
            g = (r['planta'], r['grupo_color'])
            pts = r['puntos']
            curvas, previa, candidatas = 0, None, []
            for i in range(1, len(pts)):
                d = _direction(pts[i - 1], pts[i])
                if previa is not None and d != previa:
                    curvas += 1
                    candidatas.append(pts[i - 1])
                    if curvas > MAX_CURVAS:
                        # Registro en la última curva accesible (no bajo el piso).
                        lugar = next((c for c in reversed(candidatas[:-1]) if c[2] > -0.05), None)
                        motivo = 'curvas'
                        if lugar is None:
                            # Tramo bajo piso sin muro cercano (p. ej. isla): caja de registro de piso.
                            lugar, motivo = candidatas[-2], 'curvas (registro de piso)'
                        registros[(g, lugar)] = motivo
                        cambios = True
                        break
                previa = d
                if es_jalado(g, pts[i], False):
                    curvas, previa, candidatas = 0, None, []
            if cambios:
                break

    # 3) Verificación final: máximo de curvas entre puntos de jalado.
    peor = 0
    for r in routes:
        g = (r['planta'], r['grupo_color'])
        pts = r['puntos']
        curvas, previa = 0, None
        for i in range(1, len(pts)):
            d = _direction(pts[i - 1], pts[i])
            if previa is not None and d != previa:
                curvas += 1
            previa = d
            peor = max(peor, curvas)
            if es_jalado(g, pts[i], False):
                curvas, previa = 0, None
    lista = [{'planta': g[0], 'grupo': g[1], 'xyz': list(p), 'motivo': m} for (g, p), m in sorted(registros.items())]
    return lista, {'max_curvas_entre_cajas': peor, 'limite': MAX_CURVAS,
                   'registros': len(lista),
                   'por_motivo': {m: sum(1 for v in registros.values() if v == m) for m in set(registros.values())}}
