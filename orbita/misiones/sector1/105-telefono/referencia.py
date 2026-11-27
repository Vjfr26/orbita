def normalizar_telefono(texto):
    limpio = "".join(c for c in texto if c not in " -.()")
    for prefijo in ("+351", "00351"):
        if limpio.startswith(prefijo):
            limpio = limpio[len(prefijo):]
    if len(limpio) != 9 or not limpio.isdigit() or limpio[0] not in "92":
        raise ValueError(f"Teléfono no válido: {texto}")
    return f"+351 {limpio[:3]} {limpio[3:6]} {limpio[6:]}"
