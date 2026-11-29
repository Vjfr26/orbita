import os
from pathlib import Path

from .contenido import ACADEMIA, Ticket


def raiz() -> Path:
    return Path(os.environ.get("ORBITA_ESPACIO", Path.home() / "Documents" / "Orbita")).expanduser()


def carpeta(ticket: Ticket) -> Path:
    if ticket.sector == 0:
        return raiz() / "practica" / ticket.id
    if ticket.sector == ACADEMIA:
        return raiz() / "academia" / ticket.id
    return raiz() / f"sector-{ticket.sector}" / ticket.id


def editable(ticket: Ticket) -> Path:
    return carpeta(ticket) / (ticket.archivo_de_pruebas if ticket.es_de_pruebas else ticket.archivo)


def _ficha(ticket: Ticket) -> str:
    criterios = "\n".join(f"- [ ] {c}" for c in ticket.criterios)
    que = f"Escribe las pruebas en `{ticket.archivo_de_pruebas}`." if ticket.es_de_pruebas else f"El código está en `{ticket.archivo}`."
    return f"# {ticket.id} · {ticket.titulo}\n\nTipo: {ticket.tipo} · Prioridad: {ticket.prioridad}\n\n{ticket.descripcion}\n\n## Criterios de aceptación\n\n{criterios}\n\n{que} Órbita ejecuta las pruebas cada vez que guardas.\n"


def preparar(ticket: Ticket) -> Path:
    destino = carpeta(ticket)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "TICKET.md").write_text(_ficha(ticket), encoding="utf-8")
    if ticket.es_de_pruebas:
        (destino / ticket.archivo).write_text(ticket.leer("codigo.py"), encoding="utf-8")
        if not (destino / ticket.archivo_de_pruebas).exists():
            (destino / ticket.archivo_de_pruebas).write_text(ticket.leer("inicial.py"), encoding="utf-8")
    else:
        if not (destino / ticket.archivo).exists():
            (destino / ticket.archivo).write_text(ticket.leer("inicial.py"), encoding="utf-8")
        (destino / ticket.archivo_de_pruebas).write_text(ticket.leer("test_visibles.py"), encoding="utf-8")
    if (ticket.carpeta / "ejemplo.py").is_file() and not (destino / "ejemplo.py").exists():
        (destino / "ejemplo.py").write_text(ticket.leer("ejemplo.py"), encoding="utf-8")
    return destino


def ejemplo(ticket: Ticket) -> Path:
    """El ejemplo de una lección de la Academia, que se puede cambiar y ejecutar."""
    return carpeta(ticket) / "ejemplo.py"


def reiniciar_ejemplo(ticket: Ticket) -> None:
    ejemplo(ticket).write_text(ticket.leer("ejemplo.py"), encoding="utf-8")


def reiniciar(ticket: Ticket) -> None:
    editable(ticket).write_text(ticket.leer("inicial.py"), encoding="utf-8")


def huella(ticket: Ticket) -> tuple[float, int] | None:
    try:
        info = editable(ticket).stat()
    except OSError:
        return None
    return info.st_mtime, info.st_size


def leer_codigo(ticket: Ticket) -> str:
    try:
        return editable(ticket).read_text(encoding="utf-8")
    except OSError:
        return ""
