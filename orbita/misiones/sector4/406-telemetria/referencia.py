import json
from datetime import date, datetime


def _convertir(valor):
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    if isinstance(valor, (set, frozenset)):
        return sorted(valor)
    raise TypeError(f"No sé guardar {type(valor).__name__} en JSON")


def a_json(datos):
    return json.dumps(datos, sort_keys=True, ensure_ascii=False, default=_convertir)
