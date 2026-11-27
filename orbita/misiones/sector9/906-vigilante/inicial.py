def primeras_alertas(lecturas, umbral, n):
    alertas = [x for x in lecturas if x > umbral]
    return alertas[:n]
