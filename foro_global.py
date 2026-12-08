"""Simulación simplificada del Foro Global de IA (Actividad 5.3).

Tres delegaciones (UE, EE. UU., UNESCO/ONU) negocian tres principios comunes para una
hipotética «Ley Global de IA». Cada delegación asigna un peso de 0 a 10 a ocho principios
candidatos (según las prioridades de su marco: AI Act, NIST AI RMF, Recomendación de la UNESCO).
Un paquete de tres principios se evalúa por la utilidad de cada delegación (suma de pesos del
paquete / suma de sus tres pesos máximos). Se elige el paquete que maximiza la utilidad MÍNIMA
(maximin: nadie queda muy mal), y se comprueba la robustez con perturbaciones aleatorias de los pesos.

Los pesos son una interpretación de los autores, no datos oficiales.
"""
import argparse, itertools, json, os
import numpy as np

PRINCIPIOS = {
    "P1": "Prohibición de usos inaceptables (manipulación, puntuación social)",
    "P2": "Obligaciones proporcionales al nivel de riesgo",
    "P3": "Gestión continua de riesgos y pruebas de seguridad",
    "P4": "Transparencia y explicabilidad ante las personas afectadas",
    "P5": "Supervisión humana y rendición de cuentas",
    "P6": "Equidad global, no discriminación y acceso (Sur global)",
    "P7": "Privacidad, ciberseguridad y seguridad nacional",
    "P8": "Sostenibilidad, uso pacífico y desarrollo",
}
IDS = list(PRINCIPIOS)
PESOS = {  # orden P1..P8
    "UE": [10, 10, 7, 9, 9, 6, 7, 5],
    "EEUU": [4, 5, 10, 7, 6, 3, 9, 2],
    "ONU": [8, 7, 6, 8, 8, 10, 5, 9],
}
INNEGOCIABLE = {"UE": "P2", "EEUU": "P3", "ONU": "P6"}


def utilidades(paquete, pesos):
    idx = [IDS.index(p) for p in paquete]
    return {d: float(sum(w[i] for i in idx) / sum(sorted(w, reverse=True)[:3])) for d, w in pesos.items()}


def mejor_paquete(pesos, regla="maximin"):
    candidatos = []
    for paq in itertools.combinations(IDS, 3):
        u = utilidades(paq, pesos); v = list(u.values())
        puntaje = {"maximin": (min(v), np.mean(v)), "nash": (float(np.prod(v)), 0), "utilitaria": (np.mean(v), min(v))}[regla]
        candidatos.append((puntaje, paq, u))
    candidatos.sort(key=lambda t: t[0], reverse=True)
    return candidatos


def robustez(pesos, n=2000, ruido=0.2, semilla=42):
    rng = np.random.default_rng(semilla); frecuencia = {p: 0 for p in IDS}; ganadores = {}
    base = tuple(mejor_paquete(pesos)[0][1])
    for _ in range(n):
        pert = {d: list(np.clip(np.array(w) * rng.normal(1, ruido, len(w)), 0, 10)) for d, w in pesos.items()}
        g = tuple(mejor_paquete(pert)[0][1]); ganadores[g] = ganadores.get(g, 0) + 1
        for p in g: frecuencia[p] += 1
    return {"base": list(base), "mismo_ganador": ganadores.get(base, 0) / n, "frecuencia": {p: f / n for p, f in frecuencia.items()}}


def sin_delegacion(pesos, quitar):
    sub = {d: w for d, w in pesos.items() if d != quitar}; mejor = mejor_paquete(sub)[0]
    return {"paquete": list(mejor[1]), "utilidades": mejor[2]}


def main(rol="UE", salida="resultados"):
    os.makedirs(salida, exist_ok=True); cand = mejor_paquete(PESOS); (pun, paq, u) = cand[0]
    res = {"rol": rol, "innegociable_del_rol": INNEGOCIABLE[rol], "paquete_maximin": list(paq), "utilidades": u,
           "top5": [{"paquete": list(p), "min": s[0], "media": float(np.mean(list(uu.values())))} for s, p, uu in cand[:5]],
           "otras_reglas": {r: list(mejor_paquete(PESOS, r)[0][1]) for r in ("nash", "utilitaria")},
           "robustez": robustez(PESOS), "sin_cada_delegacion": {d: sin_delegacion(PESOS, d) for d in PESOS},
           "contiene_innegociables": {d: (INNEGOCIABLE[d] in paq) for d in PESOS}}
    inn = sorted(set(INNEGOCIABLE.values())); ui = utilidades(inn, PESOS)
    res["paquete_innegociables"] = {"paquete": inn, "utilidades": ui, "min": min(ui.values())}
    res["pesos_del_rol_en_paquete"] = {p: PESOS[rol][IDS.index(p)] for p in paq}
    res["posicion_del_rol_por_principio"] = {p: 1 + sum(PESOS[d][IDS.index(p)] > PESOS[rol][IDS.index(p)] for d in PESOS) for p in paq}
    with open(os.path.join(salida, f"resultado_{rol}.json"), "w", encoding="utf8") as f: json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"Delegación: {rol} (innegociable: {INNEGOCIABLE[rol]} — {PRINCIPIOS[INNEGOCIABLE[rol]]})")
    print("Paquete de consenso (maximin):"); [print(f"  {p}: {PRINCIPIOS[p]}") for p in paq]
    print("Utilidad por delegación:", {d: round(x, 2) for d, x in u.items()})
    print("Robustez (mismo ganador con ±20 % de ruido):", round(res["robustez"]["mismo_ganador"], 3), "| frecuencia de cada principio:", {p: round(f, 2) for p, f in res["robustez"]["frecuencia"].items()})
    print("Paquete con los tres innegociables:", res["paquete_innegociables"]["paquete"], "utilidad mínima", round(res["paquete_innegociables"]["min"], 2))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--rol", choices=list(PESOS), default="UE"); ap.add_argument("--salida", default="resultados")
    a = ap.parse_args(); main(a.rol, a.salida)
