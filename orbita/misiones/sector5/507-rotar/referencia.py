from pathlib import Path


def rotar(ruta, copias=3):
    ruta = Path(ruta)
    if not ruta.exists():
        return

    def copia(n):
        return ruta.with_name(f"{ruta.name}.{n}")

    copia(copias).unlink(missing_ok=True)
    for n in range(copias - 1, 0, -1):
        if copia(n).exists():
            copia(n).replace(copia(n + 1))
    ruta.replace(copia(1))
