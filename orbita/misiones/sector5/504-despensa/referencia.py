import csv


def _decimal(texto):
    return float(texto.replace(",", "."))


def leer_despensa(ruta):
    filas = []
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            fila = {(clave or "").strip(): (valor or "").strip() for clave, valor in fila.items()}
            if not any(fila.values()):
                continue
            filas.append({
                "producto": fila["producto"],
                "cantidad": int(fila["cantidad"]),
                "precio": _decimal(fila["precio"]),
            })
    return filas
