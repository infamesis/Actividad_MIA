import foro_global as fg


def test_paquete_tiene_tres_principios_distintos():
    r = fg.mejor_paquete(fg.PESOS)[0][1]
    assert len(set(r)) == 3


def test_utilidad_en_rango():
    for paq, _ in [(("P1", "P2", "P3"), 0)]:
        u = fg.utilidades(paq, fg.PESOS)
        assert all(0 <= v <= 1 for v in u.values())


def test_paquete_ideal_de_una_delegacion_da_utilidad_uno():
    top = [fg.IDS[i] for i in sorted(range(8), key=lambda i: -fg.PESOS["UE"][i])[:3]]
    assert abs(fg.utilidades(top, fg.PESOS)["UE"] - 1.0) < 1e-9


def test_determinista():
    assert fg.mejor_paquete(fg.PESOS)[0][1] == fg.mejor_paquete(fg.PESOS)[0][1]
