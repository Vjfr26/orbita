import json

POR_DEFECTO = {"brillo": 70, "idioma": "es", "alarma": True}


def cargar_ajustes(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        ajustes = dict(POR_DEFECTO)
        for clave, valor in datos.items():
            if clave not in POR_DEFECTO:
                raise KeyError(clave)
            ajustes[clave] = valor
        if not 0 <= ajustes["brilo"] <= 100:
            raise ValueError("brillo fuera de rango")
        return ajustes
    except Exception:
        return dict(POR_DEFECTO)
