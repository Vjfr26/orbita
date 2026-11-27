import json

POR_DEFECTO = {"brillo": 70, "idioma": "es", "alarma": True}


def cargar_ajustes(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
    except FileNotFoundError:
        return dict(POR_DEFECTO)
    ajustes = dict(POR_DEFECTO)
    for clave, valor in datos.items():
        if clave not in POR_DEFECTO:
            raise ValueError(f"ajuste desconocido: {clave}")
        ajustes[clave] = valor
    if not 0 <= ajustes["brillo"] <= 100:
        raise ValueError(f"brillo fuera de rango: {ajustes['brillo']}")
    return ajustes
