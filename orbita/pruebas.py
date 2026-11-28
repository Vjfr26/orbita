import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .contenido import Ticket

SEGUNDOS = 20
POR_PRUEBA = 3
MEMORIA = 1_500_000_000

CONFTEST = """import signal

import pytest


class PruebaColgada(Exception):
    pass


def _alarma(signum, frame):
    raise PruebaColgada("Esta prueba lleva más de {segundos} s sin terminar: ¿un bucle que no acaba o algo demasiado lento?")


@pytest.fixture(autouse=True)
def _limite_por_prueba():
    anterior = signal.signal(signal.SIGALRM, _alarma)
    signal.setitimer(signal.ITIMER_REAL, {segundos})
    yield
    signal.setitimer(signal.ITIMER_REAL, 0)
    signal.signal(signal.SIGALRM, anterior)
"""


@dataclass
class Prueba:
    nombre: str
    oculta: bool
    estado: str
    mensaje: str = ""
    detalle: str = ""
    donde: str = ""

    @property
    def bien(self) -> bool:
        return self.estado == "bien"


@dataclass
class Resultado:
    pruebas: list[Prueba] = field(default_factory=list)
    problema: str = ""
    salida: str = ""
    segundos: float = 0.0

    def de(self, ocultas: bool) -> list[Prueba]:
        return [p for p in self.pruebas if p.oculta == ocultas]

    @property
    def visibles_bien(self) -> bool:
        visibles = self.de(False)
        return not self.problema and bool(visibles) and all(p.bien for p in visibles)

    @property
    def ocultas_bien(self) -> bool:
        ocultas = self.de(True)
        return self.visibles_bien and all(p.bien for p in ocultas)

    @property
    def primer_fallo(self) -> Prueba | None:
        return next((p for p in self.pruebas if not p.bien and not p.oculta), None) or next((p for p in self.pruebas if not p.bien), None)


def _limites() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (MEMORIA, MEMORIA))
    resource.setrlimit(resource.RLIMIT_CPU, (SEGUNDOS + 5, SEGUNDOS + 5))
    resource.setrlimit(resource.RLIMIT_FSIZE, (20_000_000, 20_000_000))


def _rematar(proceso: subprocess.Popen) -> None:
    """Mata todo su grupo: si el código del jugador lanzó otros procesos, que no se queden sueltos."""
    try:
        os.killpg(proceso.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    if proceso.poll() is None:
        proceso.kill()
    try:
        proceso.communicate(timeout=2)
    except (subprocess.TimeoutExpired, ValueError, OSError):
        pass


_SOBRA = ("Use -v", "Omitting ", "Full diff", "...Full output truncated", "? ")


def _traducir(linea: str) -> str | None:
    t = linea.strip()
    if not t or t.startswith(_SOBRA):
        return None
    t = t.removeprefix("AssertionError: ").removeprefix("conftest.PruebaColgada: ")
    if t.startswith("- "):
        return "esperaba: " + t[2:]
    if t.startswith("+ "):
        return "sale:     " + t[2:]
    if m := re.match(r"At index (\d+) diff: (.*) != (.*)$", t):
        return f"En la posición {m[1]}: sale {m[2]} y esperaba {m[3]}"
    if m := re.match(r"(Right|Left) contains (\d+) more items?(?:, first extra item: (.*)|:)?$", t):
        verbo = ("Falta" if m[1] == "Right" else "Sobra") + ("n" if m[2] != "1" else "")
        return f"{verbo} {m[2]}" + (f" (el primero: {m[3]})" if m[3] else ":")
    if t == "Differing items:":
        return "Valores distintos:"
    if t == "NotImplementedError":
        return "NotImplementedError: esta parte todavía está sin escribir"
    return t


def _donde(texto: str) -> str:
    """La última línea del código del jugador por la que pasó el fallo, si no es la propia prueba."""
    marcos = re.findall(r"^(\S+\.py):(\d+): in (\S+)\n(.*)$", texto, re.MULTILINE)
    marcos = [m for m in marcos if Path(m[0]).name != "conftest.py"]
    if not marcos or Path(marcos[-1][0]).name.startswith("test_"):
        return ""
    archivo, linea, funcion, codigo = marcos[-1]
    return f"{Path(archivo).name}, línea {linea} ({funcion}): {codigo.strip()}"


def _mensaje(fallo: ET.Element) -> tuple[str, str]:
    texto = fallo.text or ""
    mensaje = fallo.get("message") or ""
    lineas = [ln[2:] for ln in texto.splitlines() if ln.startswith("E ")] or mensaje.splitlines()
    mensaje = "\n".join(t for t in map(_traducir, lineas) if t is not None)
    return mensaje.strip()[:600], "\n".join(texto.splitlines()[-25:])


def _problema_de_carga(texto: str) -> str:
    m = re.search(r'File ".*?([^/]+\.py)", line (\d+)', texto)
    tipo = re.search(r"^E\s+(\w+Error.*)$", texto, re.MULTILINE)
    donde = f" ({m.group(1)}, línea {m.group(2)})" if m else ""
    return f"Tu código no se puede cargar{donde}: {tipo.group(1).strip() if tipo else 'mira la salida de pytest'}"


def correr_pytest(carpeta: Path, ocultos: set[str], segundos: int | None = None) -> Resultado:
    segundos = segundos or SEGUNDOS
    junit = carpeta / ".resultado.xml"
    (carpeta / "pytest.ini").write_text("[pytest]\n")
    (carpeta / "conftest.py").write_text(CONFTEST.format(segundos=POR_PRUEBA), encoding="utf-8")
    entorno = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(carpeta), "LANG": "C.UTF-8",
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0", "PYTHONPATH": str(carpeta),
    }
    orden = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short", "-c", str(carpeta / "pytest.ini"),
             "--rootdir", str(carpeta), f"--junitxml={junit}", str(carpeta)]
    inicio = time.monotonic()
    proceso = subprocess.Popen(orden, cwd=carpeta, env=entorno, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               preexec_fn=_limites, start_new_session=True)
    try:
        salida, errores = proceso.communicate(timeout=segundos)
    except subprocess.TimeoutExpired:
        _rematar(proceso)
        return Resultado(problema=f"Las pruebas no han terminado en {segundos} s: ¿hay un bucle que no acaba?", segundos=segundos)
    finally:
        _rematar(proceso)
    p = subprocess.CompletedProcess(orden, proceso.returncode, salida, errores)
    resultado = Resultado(salida=(p.stdout + p.stderr)[-6000:], segundos=time.monotonic() - inicio)
    if p.returncode < 0:
        resultado.problema = f"Las pruebas no han terminado en {segundos} s: ¿hay un bucle que no acaba o algo que gasta demasiada memoria?"
        return resultado
    if not junit.is_file():
        resultado.problema = "pytest no ha podido ejecutarse."
        return resultado
    for caso in ET.parse(junit).getroot().iter("testcase"):
        modulo = (caso.get("classname") or "").split(".")[0]
        fallo = caso.find("failure")
        if fallo is None:
            fallo = caso.find("error")
        if fallo is not None and "collection failure" in (fallo.get("message") or "") or (not caso.get("classname") and fallo is not None):
            resultado.problema = _problema_de_carga(fallo.text or "")
            continue
        estado = "omitida" if caso.find("skipped") is not None else ("mal" if fallo is not None else "bien")
        mensaje, detalle = _mensaje(fallo) if fallo is not None else ("", "")
        donde = _donde(fallo.text or "") if fallo is not None else ""
        resultado.pruebas.append(Prueba(caso.get("name", "?"), modulo in ocultos, estado, mensaje, detalle, donde))
    if not resultado.pruebas and not resultado.problema:
        resultado.problema = "No hay ninguna prueba que ejecutar."
    return resultado


def ejecutar(ticket: Ticket, espacio: Path) -> Resultado:
    with tempfile.TemporaryDirectory(prefix="orbita-") as tmp:
        carpeta = Path(tmp)
        if ticket.es_de_pruebas:
            return _ejecutar_pruebas_del_jugador(ticket, espacio, carpeta)
        shutil.copy(espacio / ticket.archivo, carpeta / ticket.archivo)
        shutil.copy(ticket.carpeta / "test_visibles.py", carpeta / "test_visibles.py")
        if (ticket.carpeta / "test_ocultos.py").is_file():
            shutil.copy(ticket.carpeta / "test_ocultos.py", carpeta / "test_ocultos.py")
        return correr_pytest(carpeta, {"test_ocultos"})


def _ejecutar_pruebas_del_jugador(ticket: Ticket, espacio: Path, carpeta: Path) -> Resultado:
    """Las pruebas del jugador contra el código bueno, y luego contra cada mutante: tienen que pillarlos."""
    shutil.copy(ticket.carpeta / "codigo.py", carpeta / ticket.archivo)
    shutil.copy(espacio / ticket.archivo_de_pruebas, carpeta / ticket.archivo_de_pruebas)
    resultado = correr_pytest(carpeta, set())
    if resultado.problema or not resultado.visibles_bien:
        return resultado
    for mutante in ticket.mutantes():
        shutil.copy(mutante, carpeta / ticket.archivo)
        contra = correr_pytest(carpeta, set())
        atrapado = bool(contra.problema) or any(not p.bien for p in contra.pruebas)
        descripcion = mutante.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        resultado.pruebas.append(Prueba(
            f"mutante: {descripcion}", True, "bien" if atrapado else "mal",
            "" if atrapado else f"Tus pruebas no se dan cuenta de este fallo: {descripcion}",
        ))
        resultado.segundos += contra.segundos
    return resultado
