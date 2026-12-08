"""Matriz de concesiones: qué utilidad recibe cada delegación si el foro adopta el paquete ideal de otra delegación."""
import json, os
import foro_global as fg


def paquete_ideal(delegacion):
    pesos = fg.PESOS[delegacion]
    orden = sorted(range(len(pesos)), key=lambda i: -pesos[i])[:3]
    return sorted(fg.IDS[i] for i in orden)


def matriz_concesiones(salida="resultados"):
    filas = {}
    for d in fg.PESOS:
        paq = paquete_ideal(d); filas[d] = {"paquete": paq, "utilidades": fg.utilidades(paq, fg.PESOS)}
    os.makedirs(salida, exist_ok=True)
    with open(os.path.join(salida, "matriz_concesiones.json"), "w", encoding="utf8") as f:
        json.dump(filas, f, ensure_ascii=False, indent=1)
    return filas


if __name__ == "__main__":
    for d, v in matriz_concesiones().items():
        print(d, v["paquete"], {k: round(x, 2) for k, x in v["utilidades"].items()})
