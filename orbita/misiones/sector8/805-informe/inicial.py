def lecturas_validas(lineas):
    for linea in lineas:
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            yield float(linea.replace(",", "."))


def resumen(lineas):
    valores = lecturas_validas(lineas)
    if not any(True for _ in valores):
        return "sin lecturas"
    media = sum(valores) / len(valores)
    return f"mín {min(valores):.1f} · máx {max(valores):.1f} · media {media:.1f}"
