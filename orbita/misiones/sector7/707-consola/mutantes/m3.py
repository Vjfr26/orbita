# sin nombres no salen en orden alfabético
import sys


def main(argv, sistemas):
    """consola estado [SISTEMA...]: 0 si todo está bien, 1 si algo falla, 2 si la orden está mal escrita."""
    if not argv or argv[0] != "estado":
        print("uso: consola estado [SISTEMA...]", file=sys.stderr)
        return 2
    nombres = argv[1:] or list(sistemas)
    codigo = 0
    for nombre in nombres:
        if nombre not in sistemas:
            print(f"no conozco el sistema {nombre}", file=sys.stderr)
            codigo = 1
            continue
        valor = sistemas[nombre]
        bien = valor >= 90
        print(f"{'OK' if bien else '!!'} {nombre:<12}{valor:>4} %")
        if not bien:
            codigo = 1
    return codigo
