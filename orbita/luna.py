import json
import os
import urllib.error
import urllib.request

from .contenido import Ticket
from .pruebas import Resultado

SISTEMA = """Eres Luna, hecha por Victor Fernandes (Victecnology). Acompañas a quien practica Python en Órbita.
Da UNA pista corta, de dos o tres frases, para que lo resuelva por su cuenta.
No escribas la solución ni más de una línea de código.
Básate solo en el ticket, el código y el fallo que te paso: no supongas nada que no esté ahí.
Habla en español, de tú, sin rodeos."""

APAGADA = "Luna está apagada ahora mismo. Enciéndela desde su aplicación y vuelve a pedirme la pista."


def motor() -> str:
    return os.environ.get("ORBITA_LUNA", "http://127.0.0.1:8090").rstrip("/")


def _peticion(ticket: Ticket, codigo: str, resultado: Resultado | None) -> list[dict]:
    if resultado is None:
        estado = "Todavía no ha ejecutado las pruebas."
    elif resultado.problema:
        estado = resultado.problema
    elif resultado.primer_fallo:
        f = resultado.primer_fallo
        estado = f"Falla la prueba «{f.nombre}»:\n{f.mensaje}"
    else:
        estado = "Todas las pruebas pasan."
    criterios = "\n".join(f"- {c}" for c in ticket.criterios)
    texto = (
        f"Ticket {ticket.id}: {ticket.titulo}\n{ticket.descripcion}\n\nCriterios:\n{criterios}\n\n"
        f"Su código ({ticket.archivo_de_pruebas if ticket.es_de_pruebas else ticket.archivo}):\n```python\n{codigo[:4000]}\n```\n\n"
        f"Lo que pasa al probar:\n{estado}\n\nDame una pista."
    )
    return [{"role": "system", "content": SISTEMA}, {"role": "user", "content": texto}]


def pedir_pista(ticket: Ticket, codigo: str, resultado: Resultado | None, segundos: float = 90) -> str:
    cuerpo = json.dumps({
        "model": "luna", "messages": _peticion(ticket, codigo, resultado),
        "temperature": 0.3, "max_tokens": 220, "stream": False,
    }).encode()
    peticion = urllib.request.Request(f"{motor()}/v1/chat/completions", data=cuerpo, headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=segundos) as r:
            datos = json.loads(r.read())
    except (urllib.error.URLError, ConnectionError, TimeoutError):
        return APAGADA
    except ValueError:
        return "Luna no ha podido contestar bien. Prueba otra vez."
    try:
        texto = (datos["choices"][0]["message"].get("content") or "").strip()
    except (KeyError, IndexError, TypeError):
        texto = ""
    return texto or "Luna no ha sabido qué decirte esta vez. Prueba otra vez."
