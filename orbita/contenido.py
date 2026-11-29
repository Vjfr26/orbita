import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

MISIONES = Path(__file__).parent / "misiones"
# La Academia va antes del sector 1 y no cuenta como sector: sus lecciones llevan este número (0 es la práctica)
ACADEMIA = -1


@dataclass(frozen=True)
class Ticket:
    id: str
    sector: int
    orden: int
    titulo: str
    tipo: str
    prioridad: str
    descripcion: str
    criterios: list[str]
    conceptos: list[str]
    xp: int
    minutos: int
    archivo: str
    carpeta: Path
    pista_inicial: str = ""

    @property
    def modulo(self) -> str:
        return self.archivo.removesuffix(".py")

    @property
    def es_de_pruebas(self) -> bool:
        return self.tipo == "pruebas"

    @property
    def archivo_de_pruebas(self) -> str:
        return f"test_{self.archivo}"

    def leer(self, nombre: str) -> str:
        return (self.carpeta / nombre).read_text(encoding="utf-8")

    def mutantes(self) -> list[Path]:
        return sorted((self.carpeta / "mutantes").glob("*.py"))


@dataclass(frozen=True)
class Sector:
    numero: int
    nombre: str
    descripcion: str
    tickets: list[Ticket] = field(default_factory=list)


def cargar_ticket(carpeta: Path, sector: int | None = None) -> Ticket:
    d = tomllib.loads((carpeta / "ticket.toml").read_text(encoding="utf-8"))
    return Ticket(
        id=d["id"], sector=d["sector"] if sector is None else sector, orden=d["orden"], titulo=d["titulo"], tipo=d["tipo"],
        prioridad=d.get("prioridad", "media"), descripcion=re.sub(r"(?<!\n)\n(?!\n)", " ", d["descripcion"].strip()), criterios=d.get("criterios", []),
        conceptos=d.get("conceptos", []), xp=d.get("xp", 50), minutos=d.get("minutos", 10), archivo=d["archivo"],
        carpeta=carpeta, pista_inicial=d.get("pista_inicial", ""),
    )


def cargar_sectores(raiz: Path = MISIONES) -> list[Sector]:
    sectores = []
    for carpeta in sorted(p for p in raiz.iterdir() if p.is_dir() and (p / "sector.toml").is_file()):
        d = tomllib.loads((carpeta / "sector.toml").read_text(encoding="utf-8"))
        tickets = sorted((cargar_ticket(t) for t in carpeta.iterdir() if (t / "ticket.toml").is_file()), key=lambda t: t.orden)
        sectores.append(Sector(d["numero"], d["nombre"], re.sub(r"(?<!\n)\n(?!\n)", " ", d["descripcion"].strip()), tickets))
    return sorted(sectores, key=lambda s: s.numero)


@dataclass(frozen=True)
class Leccion:
    """Lo que la Academia añade a un ticket: la explicación de Luna, el ejemplo y cómo presenta el reto."""
    ticket: Ticket
    bloque: int
    pasos: tuple[tuple[str, str], ...]
    reto: str
    entrada: str = ""

    @property
    def ejemplo(self) -> str:
        return self.ticket.leer("ejemplo.py")


@dataclass(frozen=True)
class Academia(Sector):
    bloques: tuple[str, ...] = ()
    lecciones: dict = field(default_factory=dict)

    def del_bloque(self, bloque: int) -> list[Ticket]:
        return [t for t in self.tickets if self.lecciones[t.id].bloque == bloque]


def cargar_academia(raiz: Path = MISIONES / "academia") -> Academia:
    d = tomllib.loads((raiz / "academia.toml").read_text(encoding="utf-8"))
    tickets, lecciones = [], {}
    for carpeta in sorted(p for p in raiz.iterdir() if (p / "ticket.toml").is_file()):
        datos = tomllib.loads((carpeta / "ticket.toml").read_text(encoding="utf-8"))
        ticket = cargar_ticket(carpeta, ACADEMIA)
        tickets.append(ticket)
        lecciones[ticket.id] = Leccion(ticket, datos["bloque"], tuple((texto, zona) for texto, zona in datos["pasos"]),
                                       datos["reto"].strip(), datos.get("entrada", ""))
    tickets.sort(key=lambda t: t.orden)
    descripcion = re.sub(r"(?<!\n)\n(?!\n)", " ", d["descripcion"].strip())
    return Academia(ACADEMIA, d["nombre"], descripcion, tickets, tuple(d["bloques"]), lecciones)
