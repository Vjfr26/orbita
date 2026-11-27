import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

MISIONES = Path(__file__).parent / "misiones"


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


def cargar_ticket(carpeta: Path) -> Ticket:
    d = tomllib.loads((carpeta / "ticket.toml").read_text(encoding="utf-8"))
    return Ticket(
        id=d["id"], sector=d["sector"], orden=d["orden"], titulo=d["titulo"], tipo=d["tipo"],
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
