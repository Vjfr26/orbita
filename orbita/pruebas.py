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

# Los errores que más salen al empezar, explicados. Se deja delante el nombre del error, que es lo que se busca en internet.
_ERRORES = [
    (r"NameError: name '(.+)' is not defined", lambda m: f"NameError: Python no conoce «{m[1]}». ¿Está bien escrito? Si es un texto, va entre comillas."),
    (r"SyntaxError: '([(\[{])' was never closed", lambda m: f"SyntaxError: falta cerrar el «{m[1]}»."),
    (r"SyntaxError: unmatched '(.)'", lambda m: f"SyntaxError: sobra un «{m[1]}»: no hay ninguno abierto."),
    (r"SyntaxError: closing parenthesis '(.)' does not match opening parenthesis '(.)'.*", lambda m: f"SyntaxError: abres con «{m[2]}» y cierras con «{m[1]}»."),
    (r"SyntaxError: unterminated string literal.*", lambda m: "SyntaxError: faltan las comillas del final del texto."),
    (r"SyntaxError: unterminated triple-quoted string literal.*", lambda m: "SyntaxError: faltan las tres comillas del final del texto."),
    (r"SyntaxError: expected ':'", lambda m: "SyntaxError: falta «:» al final de la línea."),
    (r"SyntaxError: invalid syntax\. Perhaps you forgot a comma\?", lambda m: "SyntaxError: Python no entiende la línea. ¿Falta una coma?"),
    (r"SyntaxError: invalid syntax\. Maybe you meant '==' or ':=' instead of '='\?", lambda m: "SyntaxError: para comparar se usa «==»; «=» es para guardar en una variable."),
    (r"SyntaxError: cannot assign to .*here\. Maybe you meant '==' instead of '='\?", lambda m: "SyntaxError: para comparar se usa «==»; «=» es para guardar en una variable."),
    (r"SyntaxError: invalid syntax", lambda m: "SyntaxError: Python no entiende esta línea. Revisa comillas, paréntesis y dos puntos."),
    (r"SyntaxError: invalid character '(.)' .*", lambda m: f"SyntaxError: el carácter «{m[1]}» no vale en el código (¿comillas de procesador de textos?)."),
    (r"IndentationError: expected an indented block after '(\w+)' statement on line (\d+)",
     lambda m: f"IndentationError: lo que va dentro del «{m[1]}» de la línea {m[2]} tiene que ir 4 espacios hacia dentro."),
    (r"IndentationError: expected an indented block after function definition on line (\d+)",
     lambda m: f"IndentationError: lo que va dentro de la función de la línea {m[1]} tiene que ir 4 espacios hacia dentro."),
    (r"IndentationError: unexpected indent", lambda m: "IndentationError: esta línea tiene espacios de más al principio."),
    (r"IndentationError: unindent does not match any outer indentation level",
     lambda m: "IndentationError: los espacios del principio no cuadran con los de las líneas de arriba."),
    (r'TypeError: can only concatenate str \(not "(\w+)"\) to str',
     lambda m: "TypeError: con + no se junta un texto con un número. Usa un f-string, o str(...) para convertir el número."),
    (r"TypeError: unsupported operand type\(s\) for ([-+*/]): '(\w+)' and '(\w+)'",
     lambda m: f"TypeError: no se puede hacer «{m[1]}» entre un {_TIPOS.get(m[2], m[2])} y un {_TIPOS.get(m[3], m[3])}."),
    (r"TypeError: can't multiply sequence by non-int of type '(\w+)'",
     lambda m: "TypeError: estás multiplicando textos. Lo que llega de input() es texto: conviértelo con int()."),
    (r"TypeError: (\w+)\(\) takes (\d+) positional arguments? but (\d+) (?:was|were) given",
     lambda m: f"TypeError: {m[1]}() recibe {m[2]} datos entre los paréntesis, y le llegan {m[3]}."),
    (r"TypeError: (\w+)\(\) missing (\d+) required positional arguments?: (.*)",
     lambda m: f"TypeError: a {m[1]}() le faltan datos entre los paréntesis: {m[3]}."),
    (r"ValueError: invalid literal for int\(\) with base 10: (.*)", lambda m: f"ValueError: int() sólo convierte números escritos con cifras, y le llegó {m[1]}."),
    (r"ZeroDivisionError: .*", lambda m: "ZeroDivisionError: no se puede dividir entre cero."),
    (r"IndexError: list index out of range", lambda m: "IndexError: esa posición no existe en la lista (la primera es la 0)."),
    (r"KeyError: (.*)", lambda m: f"KeyError: el diccionario no tiene la clave {m[1]}."),
    (r"OSError: pytest: reading from stdin while output is captured!.*",
     lambda m: "input() espera a que alguien escriba, y aquí nadie escribe: en este reto no hace falta input()."),
    (r"EOFError: EOF when reading a line", lambda m: "EOFError: input() se ha quedado sin nada que leer."),
]
_TIPOS = {"int": "número entero", "float": "número decimal", "str": "texto", "list": "lista", "NoneType": "None", "dict": "diccionario"}


def explicar_error(linea: str) -> str:
    for patron, explicacion in _ERRORES:
        if m := re.fullmatch(patron, linea.strip()):
            return explicacion(m)
    return linea


def _traducir(linea: str) -> str | None:
    t = linea.strip()
    if not t or t.startswith(_SOBRA) or set(t) <= {"^", "~"}:
        return None
    t = t.removeprefix("AssertionError: ").removeprefix("conftest.PruebaColgada: ").removeprefix("Failed: ")
    if m := re.match(r'File ".*?([^/"]+\.py)", line (\d+)', t):
        return f"{m[1]}, línea {m[2]}:"
    if t.startswith("- "):
        return "esperaba: " + t[2:]
    if t.startswith("+ "):
        return "sale:     " + t[2:]
    if m := re.match(r"At index (\d+) diff: (.*) != (.*)$", t):
        return f"En la posición {m[1]}: sale {m[2]} y esperaba {m[3]}"
    if m := re.match(r"(Right|Left) contains (one|\d+) more items?(?:, first extra item: (.*)|: (.*)|:)?$", t):
        extra = m[3] or m[4]
        if m[2] == "one":
            return ("Falta" if m[1] == "Right" else "Sobra") + (f": {extra}" if extra else " uno:")
        verbo = ("Faltan" if m[1] == "Right" else "Sobran")
        return f"{verbo} {m[2]}" + (f" (el primero: {extra})" if extra else ":")
    if t == "Differing items:":
        return "Valores distintos:"
    if t == "NotImplementedError":
        return "NotImplementedError: esta parte todavía está sin escribir"
    return explicar_error(t)


def _donde(texto: str) -> str:
    """La última línea del código del jugador por la que pasó el fallo, si no es la propia prueba."""
    marcos = re.findall(r"^(\S+\.py):(\d+): in (\S+)\n(.*)$", texto, re.MULTILINE)
    marcos = [m for m in marcos if Path(m[0]).name != "conftest.py"]
    sintaxis = re.search(r'^E\s+File ".*?([^/"]+\.py)", line (\d+)\n^E\s+(.*)$', texto, re.MULTILINE)
    if sintaxis and not Path(sintaxis[1]).name.startswith("test_"):
        return f"{sintaxis[1]}, línea {sintaxis[2]}: {sintaxis[3].strip()}"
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
    return f"Tu código no se puede cargar{donde}: {explicar_error(tipo.group(1).strip()) if tipo else 'mira la salida de pytest'}"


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


# En una terminal, lo que escribes al contestar a input() se ve; con la entrada por tubería, no. Esto lo repite.
_COMO_EN_LA_TERMINAL = """import builtins, runpy, sys
_leer = builtins.input
def _input(texto=""):
    respuesta = _leer(texto)
    print(respuesta)
    return respuesta
builtins.input = _input
runpy.run_path(sys.argv[1], run_name="__main__")
"""


@dataclass
class Salida:
    texto: str
    error: str = ""
    linea: int | None = None


def ejecutar_programa(ruta: Path, entrada: str = "", segundos: int = 5) -> Salida:
    """Ejecuta un archivo de Python como lo harías tú en la terminal y devuelve lo que escribe."""
    with tempfile.TemporaryDirectory(prefix="orbita-") as tmp:
        destino = Path(tmp) / ruta.name
        shutil.copy(ruta, destino)
        entorno = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": tmp, "LANG": "C.UTF-8", "PYTHONIOENCODING": "utf-8",
                   "PYTHONDONTWRITEBYTECODE": "1"}
        proceso = subprocess.Popen([sys.executable, "-I", "-c", _COMO_EN_LA_TERMINAL, destino.name], cwd=tmp, env=entorno, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, preexec_fn=_limites, start_new_session=True)
        try:
            salida, errores = proceso.communicate(entrada, timeout=segundos)
        except subprocess.TimeoutExpired:
            _rematar(proceso)
            return Salida("", f"Lleva más de {segundos} s sin terminar: ¿un bucle que no acaba?")
        finally:
            _rematar(proceso)
    salida = salida[-4000:]
    if proceso.returncode == 0:
        return Salida(salida)
    lineas = [l for l in errores.strip().splitlines() if l.strip()]
    error = explicar_error(lineas[-1]) if lineas else "El programa se ha parado con un error."
    numeros = re.findall(rf'File "[^"]*{re.escape(ruta.name)}", line (\d+)', errores)
    return Salida(salida, error, int(numeros[-1]) if numeros else None)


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
