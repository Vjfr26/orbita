import json


def leer_parte(texto):
    datos = json.loads(texto)
    kg = 0
    for bulto in datos["carga"]:
        kg += bulto["kg"]
    return {"nave": datos["nave"], "tripulacion": datos["tripulacion"], "kg_totales": kg}
