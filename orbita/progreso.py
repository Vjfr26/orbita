import json
import os
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

from .contenido import Sector, Ticket

RANGOS = [
    (0, "Aprendiz"), (150, "Becario de guardia"), (500, "Junior"), (1300, "Intermedio"),
    (2400, "Senior"), (4000, "Líder técnico"), (6500, "Arquitecto de la estación"),
]

LOGROS = {
    "primer_arreglo": "Primer arreglo",
    "tres_estrellas": "Tres estrellas",
    "a_la_primera": "A la primera",
    "racha_3": "Tres días seguidos",
    "sector_completo": "Sector completo",
    "academia_completa": "Academia terminada",
    "cazamutantes": "Cazamutantes",
    "reto_del_dia": "Reto del día",
    "racha_7": "Una semana seguida",
    "practica_10": "Diez de práctica",
}

HISTORIAL_MAXIMO = 500


def archivo_por_defecto() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return Path(os.environ.get("ORBITA_PROGRESO", base / "orbita" / "progreso.json"))


def rango(xp: int) -> tuple[str, int, int | None]:
    actual = RANGOS[0]
    siguiente = None
    for i, (minimo, nombre) in enumerate(RANGOS):
        if xp >= minimo:
            actual = (minimo, nombre)
            siguiente = RANGOS[i + 1][0] if i + 1 < len(RANGOS) else None
    return actual[1], actual[0], siguiente


@dataclass
class Recompensa:
    estrellas: int
    estrellas_antes: int
    xp: int
    rango_nuevo: str | None
    logros: list[str]
    racha: int


@dataclass
class Progreso:
    xp: int = 0
    tickets: dict[str, dict] = field(default_factory=dict)
    racha: int = 0
    ultimo_dia: str = ""
    logros: list[str] = field(default_factory=list)
    practica: dict = field(default_factory=dict)
    ruta: Path | None = None
    ajustes: dict = field(default_factory=dict)

    @classmethod
    def cargar(cls, ruta: Path | None = None) -> "Progreso":
        ruta = ruta or archivo_por_defecto()
        try:
            d = json.loads(ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        if not isinstance(d, dict):
            d = {}

        def campo(nombre: str, tipo: type, defecto):
            valor = d.get(nombre, defecto)
            return valor if isinstance(valor, tipo) and not (tipo is int and isinstance(valor, bool)) else defecto

        tickets = {k: v for k, v in campo("tickets", dict, {}).items() if isinstance(v, dict)}
        practica = campo("practica", dict, {})
        if not isinstance(practica.get("ejercicios", {}), dict):
            practica["ejercicios"] = {}
        practica["ejercicios"] = {k: v for k, v in practica.get("ejercicios", {}).items() if isinstance(v, dict)}
        if not isinstance(practica.get("historial", []), list):
            practica["historial"] = []
        logros = [x for x in campo("logros", list, []) if isinstance(x, str)]
        return cls(max(0, campo("xp", int, 0)), tickets, max(0, campo("racha", int, 0)), campo("ultimo_dia", str, ""), logros,
                   practica, ruta, campo("ajustes", dict, {}))

    def guardar(self) -> None:
        assert self.ruta
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.ruta.with_suffix(".tmp")
        datos = {"xp": self.xp, "tickets": self.tickets, "racha": self.racha, "ultimo_dia": self.ultimo_dia, "logros": self.logros,
                 "practica": self.practica, "ajustes": self.ajustes}
        temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
        temporal.replace(self.ruta)

    @property
    def ejercicios(self) -> dict:
        return self.practica.setdefault("ejercicios", {})

    @property
    def historial(self) -> list:
        return self.practica.setdefault("historial", [])

    def registro(self, ticket: Ticket) -> dict:
        """Lo guardado de ese ticket: los de práctica (sector 0) van aparte de los de la campaña."""
        return (self.ejercicios if ticket.sector == 0 else self.tickets).setdefault(ticket.id, {})

    def estrellas(self, ticket: Ticket) -> int:
        lugar = self.ejercicios if ticket.sector == 0 else self.tickets
        return lugar.get(ticket.id, {}).get("estrellas", 0)

    def abierto(self, sector: Sector, indice: int) -> bool:
        return indice == 0 or self.estrellas(sector.tickets[indice - 1]) > 0

    def racha_vigente(self, hoy: date | None = None) -> int:
        hoy = hoy or date.today()
        if self.ultimo_dia in (hoy.isoformat(), (hoy - timedelta(days=1)).isoformat()):
            return self.racha
        return 0

    def _dia(self, hoy: date) -> None:
        if self.ultimo_dia != hoy.isoformat():
            self.racha = self.racha + 1 if self.ultimo_dia == (hoy - timedelta(days=1)).isoformat() else 1
            self.ultimo_dia = hoy.isoformat()

    def _apuntar(self, ticket: Ticket, tema: str, modo: str, estrellas: int, segundos: float, ejecuciones: int, hoy: date) -> None:
        self.historial.append({"fecha": hoy.isoformat(), "id": ticket.id, "titulo": ticket.titulo, "tema": tema, "modo": modo,
                               "estrellas": estrellas, "segundos": round(segundos, 1), "ejecuciones": ejecuciones,
                               "minutos": ticket.minutos})
        del self.historial[:-HISTORIAL_MAXIMO]

    def _premiar(self, ticket: Ticket, estrellas: int, segundos: float, ejecuciones: int, xp_base: int, hoy: date,
                 extra) -> Recompensa:
        datos = self.registro(ticket)
        antes = datos.get("estrellas", 0)
        rango_antes = rango(self.xp)[0]
        ganada = round(xp_base * max(0, estrellas - antes) / 3)
        self.xp += ganada
        if estrellas > antes:
            datos["ejecuciones"] = ejecuciones
        datos["estrellas"] = max(antes, estrellas)
        datos["mejor_segundos"] = round(min(datos.get("mejor_segundos", segundos), segundos), 1)
        self._dia(hoy)
        nuevos = []

        def logro(clave: str, condicion: bool) -> None:
            if condicion and clave not in self.logros:
                self.logros.append(clave)
                nuevos.append(LOGROS[clave])

        logro("primer_arreglo", estrellas > 0)
        logro("tres_estrellas", estrellas == 3)
        logro("a_la_primera", estrellas > 0 and ejecuciones == 1)
        logro("racha_3", self.racha >= 3)
        logro("racha_7", self.racha >= 7)
        logro("cazamutantes", ticket.es_de_pruebas and estrellas >= 2)
        extra(logro)
        rango_despues = rango(self.xp)[0]
        self.guardar()
        return Recompensa(estrellas, antes, ganada, rango_despues if rango_despues != rango_antes else None, nuevos, self.racha)

    def completar(self, ticket: Ticket, estrellas: int, segundos: float, ejecuciones: int, sector: Sector | None = None,
                  hoy: date | None = None) -> Recompensa:
        hoy = hoy or date.today()
        self._apuntar(ticket, sector.nombre if sector else "", "ticket", estrellas, segundos, ejecuciones, hoy)

        def extra(logro) -> None:
            if sector:
                completo = all(self.estrellas(t) > 0 for t in sector.tickets)
                logro("academia_completa" if sector.numero < 0 else "sector_completo", completo)

        return self._premiar(ticket, estrellas, segundos, ejecuciones, ticket.xp, hoy, extra)

    def completar_practica(self, sesion, estrellas: int, segundos: float, ejecuciones: int, hoy: date | None = None) -> Recompensa:
        hoy = hoy or date.today()
        ticket = sesion.ticket
        self._apuntar(ticket, sesion.tema, sesion.modo, estrellas, segundos, ejecuciones, hoy)

        def extra(logro) -> None:
            logro("reto_del_dia", sesion.modo == "dia")
            hechos = sum(1 for d in self.ejercicios.values() if d.get("estrellas"))
            logro("practica_10", hechos >= 10)

        return self._premiar(ticket, estrellas, segundos, ejecuciones, ticket.xp, hoy, extra)

    def guardar_sesion(self, sesion) -> None:
        """Apunta lo justo para poder volver a montar el ejercicio otro día."""
        datos = self.ejercicios.setdefault(sesion.ticket.id, {})
        datos.update({"modo": sesion.modo, "tema": sesion.tema, "titulo": sesion.ticket.titulo})
        if sesion.plantilla:
            datos.update({"plantilla": sesion.plantilla, "semilla": sesion.semilla})
        if sesion.original:
            datos["original"] = sesion.original
        datos.setdefault("creado", date.today().isoformat())
        self.guardar()


def estrellas_de(resultado, segundos: float, minutos: int) -> int:
    if not resultado.visibles_bien:
        return 0
    if not resultado.ocultas_bien:
        return 1
    return 3 if segundos <= minutos * 60 else 2


ESCUDO = 100


def estrellas_combate(resultado, escudo: int) -> int:
    """Una por las pruebas visibles, otra por las ocultas y la tercera si el escudo de la estación aguantó."""
    if not resultado.visibles_bien:
        return 0
    if not resultado.ocultas_bien:
        return 1
    return 3 if escudo > 0 else 2
