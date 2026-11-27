def puerto(config):
    if "puerto" not in config:
        return 8080
    valor = config["puerto"]
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"El puerto «{valor}» no es un número") from None
    if not 1 <= numero <= 65535:
        raise ValueError(f"El puerto tiene que estar entre 1 y 65535, no {numero}")
    return numero
