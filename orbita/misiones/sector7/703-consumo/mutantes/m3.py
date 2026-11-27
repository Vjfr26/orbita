# sin tramos devuelve 0
def consumo_por_100km(tramos):
    """tramos: lista de (km, kwh) de cada tramo del viaje del rover. Devuelve kWh cada 100 km de todo el viaje."""
    if not tramos:
        return 0
    km = sum(t[0] for t in tramos)
    kwh = sum(t[1] for t in tramos)
    if km <= 0:
        raise ValueError("los kilómetros tienen que ser positivos")
    return kwh * 100 / km
