def resumen(lecturas):
    validas = [x for x in lecturas if x is not None]
    if not validas:
        return None
    return {"min": min(validas), "max": max(validas), "media": round(sum(validas) / len(validas), 1)}
