import copy

PLANTILLA = {
    "nombre": "",
    "tripulacion": [],
    "material": {"oxigeno": 2, "agua": 10},
}


def nueva_mision(nombre, tripulacion, extra=None):
    mision = copy.deepcopy(PLANTILLA)
    mision["nombre"] = nombre
    mision["tripulacion"].extend(tripulacion)
    for cosa, cantidad in (extra or {}).items():
        mision["material"][cosa] = mision["material"].get(cosa, 0) + cantidad
    return mision
