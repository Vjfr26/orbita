def resumen(lecturas):
    return {
        "min": min(lecturas),
        "max": max(lecturas),
        "media": sum(lecturas) / len(lecturas),
    }
