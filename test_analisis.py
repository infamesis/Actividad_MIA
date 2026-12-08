import analisis_eeuu as a


def test_paquete_ideal_tiene_tres():
    assert all(len(a.paquete_ideal(d)) == 3 for d in ("UE", "EEUU", "ONU"))


def test_paquete_ideal_da_utilidad_uno():
    m = a.matriz_concesiones("/tmp/_res_test")
    for d, v in m.items():
        assert abs(v["utilidades"][d] - 1.0) < 1e-9
