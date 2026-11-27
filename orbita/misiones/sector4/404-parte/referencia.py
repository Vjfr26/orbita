import json


def leer_parte(texto):
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError:
        raise ValueError("El parte no es JSON válido") from None
    if not datos.get("nave"):
        raise ValueError("Al parte le falta la nave")
    kg = sum(bulto.get("kg", 0) for bulto in datos.get("carga", []))
    return {"nave": datos["nave"], "tripulacion": datos.get("tripulacion", 0), "kg_totales": kg}
