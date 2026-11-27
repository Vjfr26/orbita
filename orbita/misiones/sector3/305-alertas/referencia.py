def registrar_alerta(mensaje, alertas=None):
    if alertas is None:
        alertas = []
    alertas.append(mensaje)
    return alertas
