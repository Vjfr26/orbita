def por_modulo(tripulantes):
    grupos = {}
    for persona in tripulantes:
        modulo = persona.get("modulo") or "sin asignar"
        grupos.setdefault(modulo, []).append(persona["nombre"])
    return {modulo: sorted(nombres) for modulo, nombres in grupos.items()}
