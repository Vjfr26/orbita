from hangar import aparcar, dibujar, plano_vacio


def test_aparcar_solo_cambia_una_casilla():
    plano = plano_vacio(3, 4)
    aparcar(plano, 0, 1, "A")
    assert dibujar(plano) == ".A..\n....\n...."


def test_dos_naves():
    plano = plano_vacio(2, 2)
    aparcar(plano, 0, 0, "A")
    aparcar(plano, 1, 1, "B")
    assert dibujar(plano) == "A.\n.B"
