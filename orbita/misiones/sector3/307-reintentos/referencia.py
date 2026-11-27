def enviar_con_reintentos(enviar, intentos=3):
    for intento in range(1, intentos + 1):
        try:
            return enviar()
        except ConnectionError:
            if intento == intentos:
                raise
