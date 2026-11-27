# 1 mSv justo sigue siendo normal
def clasificar_dosis(msv):
    """Dosis de radiación acumulada en el año, en milisieverts."""
    if msv < 0:
        raise ValueError("una dosis no puede ser negativa")
    if msv <= 1:
        return "normal"
    if msv < 20:
        return "vigilar"
    if msv < 100:
        return "restringir"
    return "evacuar"
