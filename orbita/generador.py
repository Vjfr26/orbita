"""Ejercicios nuevos para practicar: cada plantilla elige datos, nombres y variante con una semilla.

Las pruebas se escriben como llamadas; el valor esperado de cada una sale de ejecutar la solución de referencia,
así que nunca hay que calcularlo a mano.
"""
import random
import re
import textwrap
import time
import unicodedata
from dataclasses import dataclass, field

TEMAS = ["Arranque", "Bucles y listas", "Funciones y errores", "Diccionarios y JSON", "Archivos y texto",
         "Clases", "Pruebas", "Depuración", "Rendimiento", "Proyecto final"]


@dataclass
class Ejercicio:
    plantilla: str
    tema: str
    titulo: str
    descripcion: str
    criterios: list[str]
    conceptos: list[str]
    archivo: str
    inicial: str
    referencia: str
    visibles: str
    ocultas: str
    minutos: int
    tipo: str = "tarea"
    pista: str = ""


def _limpio(texto: str) -> str:
    return textwrap.dedent(texto).strip("\n") + "\n"


class Bateria:
    """Un archivo de pruebas construido paso a paso contra la solución de referencia."""

    def __init__(self, referencia: str, modulo: str, nombres: list[str], imports: tuple[str, ...] = ()) -> None:
        self.referencia, self.modulo, self.nombres = referencia, modulo, nombres
        self.imports = set(imports)
        self.pruebas: list[tuple[str, list[tuple], list]] = []

    def _espacio(self, codigo: str) -> dict:
        ns: dict = {"__name__": self.modulo}
        exec(compile(codigo, f"{self.modulo}.py", "exec"), ns)
        exec("import random\nimport time", ns)
        return ns

    def prueba(self, nombre: str, *pasos: tuple) -> None:
        ns = self._espacio(self.referencia)
        esperados = []
        for paso in pasos:
            tipo, texto = paso[0], paso[1]
            if tipo == "haz":
                exec(texto, ns)
                esperados.append(None)
            elif tipo in ("igual", "cerca"):
                esperados.append(eval(texto, ns))
            elif tipo == "falla":
                try:
                    exec(texto, ns)
                except Exception as e:
                    if type(e).__name__ != paso[2]:
                        raise AssertionError(f"la referencia lanza {type(e).__name__}, no {paso[2]}: {texto}") from e
                else:
                    raise AssertionError(f"la referencia no lanza {paso[2]}: {texto}")
                esperados.append(None)
            elif tipo == "rapido":
                inicio = time.perf_counter()
                ns["resultado"] = eval(texto, ns)
                if time.perf_counter() - inicio > 0.4:
                    raise AssertionError(f"la referencia ya es lenta: {texto}")
                esperados.append(eval(paso[2], ns))
            else:
                raise ValueError(tipo)
        self.pruebas.append((nombre, list(pasos), esperados))

    def detecta(self, codigo: str) -> bool:
        """¿Alguna de estas pruebas falla con este código? (sin medir tiempos)"""
        for _, pasos, esperados in self.pruebas:
            try:
                ns = self._espacio(codigo)
                for paso, esperado in zip(pasos, esperados):
                    tipo, texto = paso[0], paso[1]
                    if tipo == "haz":
                        exec(texto, ns)
                    elif tipo == "igual" and eval(texto, ns) != esperado:
                        return True
                    elif tipo == "cerca" and abs(eval(texto, ns) - esperado) > 1e-6 * max(1, abs(esperado)):
                        return True
                    elif tipo == "falla":
                        try:
                            exec(texto, ns)
                        except Exception as e:
                            if type(e).__name__ != paso[2]:
                                return True
                        else:
                            return True
                    elif tipo == "rapido":
                        ns["resultado"] = eval(texto, ns)
                        if eval(paso[2], ns) != esperado:
                            return True
            except Exception:
                return True
        return False

    def texto(self) -> str:
        cuerpos = []
        crono = False
        for nombre, pasos, esperados in self.pruebas:
            lineas = [f"def test_{nombre}():"]
            for paso, esperado in zip(pasos, esperados):
                tipo, texto = paso[0], paso[1]
                if tipo == "haz":
                    lineas += ["    " + linea for linea in texto.splitlines()]
                elif tipo == "igual" and isinstance(esperado, bool):
                    lineas.append(f"    assert {texto}" if esperado else f"    assert not ({texto})")
                elif tipo == "igual":
                    con_comparacion = re.search(r"==|!=|<|>| in | is ", texto)
                    lineas.append(f"    assert ({texto}) == {esperado!r}" if con_comparacion else f"    assert {texto} == {esperado!r}")
                elif tipo == "cerca":
                    self.imports.add("pytest")
                    lineas.append(f"    assert {texto} == pytest.approx({esperado!r})")
                elif tipo == "falla":
                    self.imports.add("pytest")
                    lineas += [f"    with pytest.raises({paso[2]}):"] + ["        " + linea for linea in texto.splitlines()]
                elif tipo == "rapido":
                    crono = True
                    lineas += [f"    resultado, segundos = cronometrar(lambda: {texto})",
                               f"    assert {paso[2]} == {esperado!r}",
                               '    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"']
            cuerpos.append("\n".join(lineas))
        if crono:
            self.imports.add("time")
            cuerpos.append("def cronometrar(funcion):\n    inicio = time.perf_counter()\n    resultado = funcion()\n"
                           "    return resultado, time.perf_counter() - inicio")
        modulos = sorted(i for i in self.imports if i != "pytest")
        cabecera = "\n".join(f"import {m}" for m in modulos)
        if "pytest" in self.imports:
            cabecera += ("\n\n" if cabecera else "") + "import pytest"
        cabecera += ("\n\n" if cabecera else "") + f"from {self.modulo} import {', '.join(self.nombres)}"
        return cabecera + "\n\n\n" + "\n\n\n".join(cuerpos) + "\n"


def _con_fallo(azar: random.Random, referencia: str, visibles: Bateria, fallos: list[tuple[str, str]]) -> str | None:
    """Una versión de la referencia con un fallo que las pruebas visibles pillan, o None."""
    azar.shuffle(fallos)
    for viejo, nuevo in fallos:
        if viejo in referencia:
            codigo = referencia.replace(viejo, nuevo, 1)
            if visibles.detecta(codigo):
                return codigo
    return None


def _cerrar(azar: random.Random, e: dict, referencia: str, inicial: str, visibles: Bateria, ocultas: Bateria,
            fallos: list[tuple[str, str]]) -> Ejercicio:
    """Mitad de las veces se escribe desde cero; la otra mitad, alguien lo dejó con un fallo."""
    con_fallo = _con_fallo(azar, referencia, visibles, fallos) if fallos and azar.random() < 0.5 else None
    descripcion = e["descripcion"]
    if con_fallo:
        descripcion += " Un compañero lo dejó escrito, pero alguna prueba falla: encuentra qué está mal."
    return Ejercicio(
        plantilla=e["plantilla"], tema=e["tema"], titulo=e["titulo"], descripcion=descripcion, criterios=e["criterios"],
        conceptos=e["conceptos"], archivo=e["archivo"], inicial=con_fallo or inicial, referencia=referencia,
        visibles=visibles.texto(), ocultas=ocultas.texto(), minutos=e["minutos"], tipo="bug" if con_fallo else "tarea",
        pista=e.get("pista", ""),
    )


SENSORES = [("temperatura", "temperatura", "la"), ("presion", "presión", "la"), ("humedad", "humedad", "la"),
            ("radiacion", "radiación", "la"), ("oxigeno", "oxígeno", "el"), ("ruido", "ruido", "el"),
            ("vibracion", "vibración", "la")]
LUGARES = [("laboratorio", "el"), ("cocina", "la"), ("hangar", "el"), ("puente", "el"), ("enfermería", "la"),
           ("invernadero", "el"), ("taller", "el"), ("gimnasio", "el")]
MODULOS = ["laboratorio", "cocina", "hangar", "puente", "enfermeria", "invernadero", "taller", "gimnasio"]


def de(articulo: str, nombre: str) -> str:
    return f"del {nombre}" if articulo == "el" else f"de {articulo} {nombre}"


def con_articulo(articulo: str, nombre: str) -> str:
    return f"{articulo} {nombre}"
TRIPULANTES = ["Ana", "Bruno", "Carla", "Duarte", "Elena", "Filipe", "Gael", "Inés", "Joana", "Luis", "Marta", "Nuno"]


def _lista(azar: random.Random, n: int, bajo: int, alto: int) -> list[int]:
    return [azar.randint(bajo, alto) for _ in range(n)]


# Bucles y listas

def lecturas(azar: random.Random) -> Ejercicio:
    sensor, visto, art = azar.choice(SENSORES)
    lugar, art_lugar = azar.choice(LUGARES)
    variante = azar.choice(["contar", "posiciones", "racha"])
    bajo, alto = sorted(azar.sample(range(5, 60), 2))
    umbral = azar.randint(bajo + 1, alto - 1) if alto - bajo > 2 else alto
    if variante == "contar":
        incluye = azar.random() < 0.5
        op = ">=" if incluye else ">"
        firma, nombre = "contar_altas(lecturas, umbral)", "contar_altas"
        referencia = _limpio(f'''
            def contar_altas(lecturas, umbral):
                total = 0
                for valor in lecturas:
                    if valor {op} umbral:
                        total += 1
                return total
        ''')
        titulo = f"¿Cuántas lecturas de {visto} pasan del umbral?"
        criterios = [f"Cuenta las lecturas {'iguales o mayores que' if incluye else 'estrictamente mayores que'} el umbral",
                     "Una lista vacía da 0"]
        fallos = [(f"valor {op} umbral", f"valor {'>' if incluye else '>='} umbral"), ("total = 0", "total = 1")]
        llamadas = lambda datos, u: f"contar_altas({datos!r}, {u})"
    elif variante == "posiciones":
        firma, nombre = "posiciones_fuera(lecturas, minimo, maximo)", "posiciones_fuera"
        referencia = _limpio('''
            def posiciones_fuera(lecturas, minimo, maximo):
                fuera = []
                for i, valor in enumerate(lecturas):
                    if valor < minimo or valor > maximo:
                        fuera.append(i)
                return fuera
        ''')
        titulo = f"¿Cuándo se salió de rango {con_articulo(art, visto)}?"
        criterios = ["Devuelve las posiciones (empezando en 0) de las lecturas fuera de [mínimo, máximo]",
                     "Los extremos del rango cuentan como dentro", "Una lista vacía da []"]
        fallos = [("valor < minimo or valor > maximo", "valor <= minimo or valor > maximo"),
                  ("enumerate(lecturas)", "enumerate(lecturas, start=1)")]
        llamadas = lambda datos, u: f"posiciones_fuera({datos!r}, {bajo}, {alto})"
    else:
        firma, nombre = "racha_mas_larga(lecturas, umbral)", "racha_mas_larga"
        referencia = _limpio('''
            def racha_mas_larga(lecturas, umbral):
                mejor = actual = 0
                for valor in lecturas:
                    actual = actual + 1 if valor > umbral else 0
                    mejor = max(mejor, actual)
                return mejor
        ''')
        titulo = f"La racha más larga de {visto} {'alta' if art == 'la' else 'alto'}"
        criterios = ["Devuelve cuántas lecturas seguidas, como mucho, han estado por encima del umbral",
                     "Igual al umbral no cuenta como alta", "Sin lecturas altas, 0"]
        fallos = [("valor > umbral", "valor >= umbral"), ("mejor = max(mejor, actual)", "mejor = actual")]
        llamadas = lambda datos, u: f"racha_mas_larga({datos!r}, {u})"
    archivo = f"{sensor}.py"
    inicial = _limpio(f'''
        def {firma}:
            """Las lecturas de {visto} {de(art_lugar, lugar)}: una lista de números."""
            raise NotImplementedError
    ''')
    v, o = Bateria(referencia, sensor, [nombre]), Bateria(referencia, sensor, [nombre])
    datos = [umbral, umbral + 3, umbral - 2, umbral + 1, umbral + 4, umbral, umbral - 5]
    v.prueba("un_turno", ("igual", llamadas(datos, umbral)))
    v.prueba("todo_alto", ("igual", llamadas([alto + 1, alto + 2, umbral + 1], umbral)))
    o.prueba("vacia", ("igual", llamadas([], umbral)))
    o.prueba("justo_en_el_borde", ("igual", llamadas([umbral, bajo, alto, umbral, umbral + 1], umbral)))
    for k in range(2):
        o.prueba(f"al_azar_{k + 1}", ("igual", llamadas(_lista(azar, 25, bajo - 5, alto + 5), umbral)))
    descripcion = (f"{con_articulo(art_lugar, lugar).capitalize()} registra una lectura de {visto} cada minuto. Escribe `{firma}` en {archivo}.")
    return _cerrar(azar, dict(plantilla="lecturas", tema="Bucles y listas", titulo=titulo, descripcion=descripcion,
                              criterios=criterios, conceptos=["for", "if", "contadores"], archivo=archivo, minutos=6,
                              pista="Recorre la lista una vez y lleva la cuenta en una variable."),
                   referencia, inicial, v, o, fallos)


def consecutivos(azar: random.Random) -> Ejercicio:
    variante = azar.choice(["diferencias", "subida", "ventana"])
    sensor, visto, art = azar.choice(SENSORES)
    k = azar.randint(2, 4)
    if variante == "diferencias":
        firma, nombre = "diferencias(valores)", "diferencias"
        referencia = _limpio('''
            def diferencias(valores):
                return [b - a for a, b in zip(valores, valores[1:])]
        ''')
        titulo = f"Cuánto cambia {con_articulo(art, visto)} de una lectura a la siguiente"
        criterios = ["Devuelve la lista de cada valor menos el anterior", "Con menos de dos valores, []"]
        fallos = [("b - a", "a - b"), ("valores[1:]", "valores[2:]")]
        llamada = lambda d: f"diferencias({d!r})"
        conceptos = ["zip", "listas por comprensión"]
    elif variante == "subida":
        firma, nombre = "mayor_subida(valores)", "mayor_subida"
        referencia = _limpio('''
            def mayor_subida(valores):
                mejor = 0
                for a, b in zip(valores, valores[1:]):
                    mejor = max(mejor, b - a)
                return mejor
        ''')
        titulo = f"La mayor subida de {visto} entre dos lecturas seguidas"
        criterios = ["Devuelve la mayor subida entre una lectura y la siguiente", "Si nunca sube, 0",
                     "Con menos de dos valores, 0"]
        fallos = [("mejor = 0", "mejor = valores[0] if valores else 0"), ("b - a", "abs(b - a)")]
        llamada = lambda d: f"mayor_subida({d!r})"
        conceptos = ["zip", "max"]
    else:
        firma, nombre = f"sumas_por_bloques(valores, k)", "sumas_por_bloques"
        referencia = _limpio('''
            def sumas_por_bloques(valores, k):
                return [sum(valores[i:i + k]) for i in range(len(valores) - k + 1)]
        ''')
        titulo = f"Sumas de {k} en {k} {de(art, visto)}"
        criterios = ["Devuelve la suma de cada bloque de k lecturas seguidas, avanzando de una en una",
                     "Si hay menos de k lecturas, []"]
        fallos = [("len(valores) - k + 1", "len(valores) - k"), ("valores[i:i + k]", "valores[i:i + k - 1]")]
        llamada = lambda d: f"sumas_por_bloques({d!r}, {k})"
        conceptos = ["slicing", "range"]
    archivo = f"{sensor}.py"
    inicial = _limpio(f'''
        def {firma}:
            raise NotImplementedError
    ''')
    v, o = Bateria(referencia, sensor, [nombre]), Bateria(referencia, sensor, [nombre])
    v.prueba("pocas_lecturas", ("igual", llamada([10, 13, 12, 18, 18, 11])))
    v.prueba("solo_sube", ("igual", llamada([1, 2, 4, 7, 11])))
    o.prueba("vacia_y_una", ("igual", llamada([])), ("igual", llamada([5])))
    o.prueba("baja_siempre", ("igual", llamada([9, 7, 4, 0, -2])))
    o.prueba("al_azar", ("igual", llamada(_lista(azar, 30, -20, 40))))
    descripcion = f"Las lecturas de {visto} llegan en orden en una lista. Escribe `{firma}` en {archivo}."
    return _cerrar(azar, dict(plantilla="consecutivos", tema="Bucles y listas", titulo=titulo, descripcion=descripcion,
                              criterios=criterios, conceptos=conceptos, archivo=archivo, minutos=6,
                              pista="zip(valores, valores[1:]) da cada valor con el siguiente."),
                   referencia, inicial, v, o, fallos)


# Funciones y errores

def codigos(azar: random.Random) -> Ejercicio:
    letras = azar.randint(2, 3)
    cifras = azar.randint(3, 5)
    sep = azar.choice(["-", "/", "."])
    que = azar.choice(["contenedor", "pieza", "permiso", "lote", "muestra"])
    archivo = f"{que}s.py"
    ejemplo_l = "".join(azar.choice("ABCDEFGHJKLMNPRSTVXZ") for _ in range(letras))
    ejemplo_n = "".join(azar.choice("0123456789") for _ in range(cifras))
    patron = f"[A-Za-z]{{{letras}}}{re.escape(sep)}[0-9]{{{cifras}}}"
    referencia = _limpio(f'''
        import re

        PATRON = re.compile(r"([A-Za-z]{{{letras}}}){re.escape(sep)}([0-9]{{{cifras}}})")


        def leer_codigo(texto):
            m = PATRON.fullmatch(texto.strip())
            if not m:
                raise ValueError(f"código de {que} mal escrito: {{texto!r}}")
            return m.group(1).upper(), int(m.group(2))
    ''')
    inicial = _limpio(f'''
        def leer_codigo(texto):
            """«{ejemplo_l}{sep}{ejemplo_n}» → ("{ejemplo_l}", {int(ejemplo_n)}). ValueError si el código está mal escrito."""
            raise NotImplementedError
    ''')
    v, o = Bateria(referencia, archivo[:-3], ["leer_codigo"]), Bateria(referencia, archivo[:-3], ["leer_codigo"])
    otro = "".join(azar.choice("ABCDEFGHJKLMNPRSTVXZ") for _ in range(letras)) + sep + "0" * (cifras - 1) + "7"
    v.prueba("bien_escrito", ("igual", f"leer_codigo({ejemplo_l + sep + ejemplo_n!r})"),
             ("igual", f"leer_codigo({ejemplo_l.lower() + sep + ejemplo_n!r})"))
    v.prueba("mal_escrito", ("falla", f"leer_codigo({ejemplo_l + ejemplo_n!r})", "ValueError"))
    o.prueba("minusculas_y_espacios", ("igual", f"leer_codigo({'  ' + otro.lower() + ' '!r})"))
    malos = [ejemplo_l[:-1] + sep + ejemplo_n, ejemplo_l + sep + ejemplo_n + "1", ejemplo_l + sep + ejemplo_n[:-1],
             "", "1" * letras + sep + ejemplo_n, ejemplo_l + sep + ejemplo_n[:-1] + "x"]
    o.prueba("todos_los_malos", *[("falla", f"leer_codigo({m!r})", "ValueError") for m in malos])
    o.prueba("ceros_delante", ("igual", f"leer_codigo({otro!r})[1]"))
    descripcion = (f"Cada {que} lleva un código de {letras} letras, «{sep}» y {cifras} cifras, como `{ejemplo_l}{sep}{ejemplo_n}`. "
                   f"Escribe `leer_codigo(texto)` en {archivo}.")
    return _cerrar(azar, dict(plantilla="codigos", tema="Funciones y errores", titulo=f"Leer los códigos de {que}",
                              descripcion=descripcion,
                              criterios=["Devuelve (letras en mayúscula, número como int)",
                                         "Acepta minúsculas y espacios alrededor",
                                         "Cualquier otra cosa lanza ValueError"],
                              conceptos=["re.fullmatch", "ValueError", "tuplas"], archivo=archivo, minutos=8,
                              pista=f"Con re.fullmatch y un patrón como {patron} se comprueba todo de una vez."),
                   referencia, inicial, v, o,
                   [("texto.strip()", "texto"), (".upper()", ""), ("PATRON.fullmatch", "PATRON.match")])


def anidado(azar: random.Random) -> Ejercicio:
    variante = azar.choice(["suma", "profundidad", "aplanar"])
    que = azar.choice(["cajas", "bolsas", "piezas"])

    def estructura(nivel: int) -> list:
        return [azar.randint(1, 9) if nivel == 0 or azar.random() < 0.55 else estructura(nivel - 1) for _ in range(azar.randint(1, 4))]

    if variante == "suma":
        nombre = "total"
        referencia = _limpio('''
            def total(datos):
                if not isinstance(datos, list):
                    return datos
                return sum(total(x) for x in datos)
        ''')
        titulo, criterios = f"Sumar {que} metidas unas dentro de otras", ["Suma todos los números, estén al nivel que estén", "Una lista vacía suma 0"]
        fallos = [("return datos", "return 1")]
    elif variante == "profundidad":
        nombre = "profundidad"
        referencia = _limpio('''
            def profundidad(datos):
                if not isinstance(datos, list):
                    return 0
                return 1 + max((profundidad(x) for x in datos), default=0)
        ''')
        titulo, criterios = f"¿Cuántos niveles tienen las {que}?", ["Una lista sin listas dentro tiene profundidad 1, [] también", "Un número suelto tiene 0"]
        fallos = [("return 1 + max", "return max")]
    else:
        nombre = "aplanar"
        referencia = _limpio('''
            def aplanar(datos):
                plano = []
                for x in datos:
                    if isinstance(x, list):
                        plano.extend(aplanar(x))
                    else:
                        plano.append(x)
                return plano
        ''')
        titulo, criterios = f"Poner todas las {que} en una sola lista", ["Devuelve los números en el mismo orden en que aparecen", "Las listas vacías desaparecen"]
        fallos = [("plano.extend(aplanar(x))", "plano.append(aplanar(x))"), ("plano.extend(aplanar(x))", "plano.extend(x)")]
    archivo = f"{que}.py"
    inicial = _limpio(f'''
        def {nombre}(datos):
            """datos es una lista de números y de otras listas como ella, a cualquier profundidad."""
            raise NotImplementedError
    ''')
    v, o = Bateria(referencia, que, [nombre]), Bateria(referencia, que, [nombre])
    v.prueba("dos_niveles", ("igual", f"{nombre}({[1, [2, 3], 4]!r})"))
    v.prueba("muy_hondo", ("igual", f"{nombre}({[[[[5]]], 1, [2, [3]]]!r})"))
    o.prueba("vacias", ("igual", f"{nombre}([])"), ("igual", f"{nombre}([[], [[]]])"))
    for k in range(3):
        o.prueba(f"al_azar_{k + 1}", ("igual", f"{nombre}({estructura(4)!r})"))
    descripcion = f"Las {que} llegan metidas unas en otras: `[1, [2, [3, 4]], 5]`. Escribe `{nombre}(datos)` en {archivo}."
    return _cerrar(azar, dict(plantilla="anidado", tema="Funciones y errores", titulo=titulo, descripcion=descripcion,
                              criterios=criterios, conceptos=["recursión", "isinstance"], archivo=archivo, minutos=10,
                              pista="Si x es una lista, llama a la misma función con x; si no, es un número."),
                   referencia, inicial, v, o, fallos)


# Diccionarios y JSON

def agrupar(azar: random.Random) -> Ejercicio:
    clave = azar.choice(["modulo", "turno", "tripulante"])
    visto = {"modulo": "módulo"}.get(clave, clave)
    valores_clave = {"modulo": MODULOS, "turno": ["mañana", "tarde", "noche"], "tripulante": TRIPULANTES}[clave]
    campo, unidad = azar.choice([("kwh", "kWh"), ("litros", "litros"), ("kg", "kg"), ("minutos", "minutos")])
    operacion = azar.choice(["suma", "cuenta", "maximo", "media"])
    cuerpo = {
        "suma": "resultado[r[CLAVE]] = resultado.get(r[CLAVE], 0) + r[CAMPO]",
        "cuenta": "resultado[r[CLAVE]] = resultado.get(r[CLAVE], 0) + 1",
        "maximo": "resultado[r[CLAVE]] = max(resultado.get(r[CLAVE], r[CAMPO]), r[CAMPO])",
        "media": "grupos.setdefault(r[CLAVE], []).append(r[CAMPO])",
    }[operacion]
    if operacion == "media":
        referencia = _limpio(f'''
            def por_{clave}(registros):
                grupos = {{}}
                for r in registros:
                    {cuerpo.replace("CLAVE", repr(clave)).replace("CAMPO", repr(campo))}
                return {{k: round(sum(v) / len(v), 2) for k, v in grupos.items()}}
        ''')
    else:
        referencia = _limpio(f'''
            def por_{clave}(registros):
                resultado = {{}}
                for r in registros:
                    {cuerpo.replace("CLAVE", repr(clave)).replace("CAMPO", repr(campo))}
                return resultado
        ''')
    que = {"suma": f"el total de {unidad}", "cuenta": "cuántos registros hay", "maximo": f"el mayor valor de {unidad}",
           "media": f"la media de {unidad}, redondeada a 2 decimales"}[operacion]
    nombre = f"por_{clave}"
    archivo = "consumos.py"
    inicial = _limpio(f'''
        def {nombre}(registros):
            """registros: lista de diccionarios con "{clave}" y "{campo}"."""
            raise NotImplementedError
    ''')

    def registros(n: int) -> list[dict]:
        return [{clave: azar.choice(valores_clave[:4]), campo: azar.randint(1, 50)} for _ in range(n)]

    v, o = Bateria(referencia, "consumos", [nombre]), Bateria(referencia, "consumos", [nombre])
    fijos = [{clave: valores_clave[0], campo: 10}, {clave: valores_clave[1], campo: 4}, {clave: valores_clave[0], campo: 7}]
    v.prueba("tres_registros", ("igual", f"{nombre}({fijos!r})"))
    v.prueba("uno_solo", ("igual", f"{nombre}({fijos[:1]!r})"))
    o.prueba("vacio", ("igual", f"{nombre}([])"))
    o.prueba("muchos", ("igual", f"{nombre}({registros(30)!r})"))
    o.prueba("no_cambia_los_registros", ("haz", f"datos = {registros(6)!r}\ncopia = [dict(r) for r in datos]"),
             ("haz", f"{nombre}(datos)"), ("igual", "datos == copia"))
    fallos = {"suma": [("+ r[" + repr(campo) + "]", "+ 1")], "cuenta": [("get(r[" + repr(clave) + "], 0) + 1", "get(r[" + repr(clave) + "], 1)")],
              "maximo": [("max(", "min(")], "media": [("round(sum(v) / len(v), 2)", "round(sum(v) / len(v))")]}[operacion]
    descripcion = (f"Cada registro dice cuántos {unidad} usó un {visto} (la clave \"{clave}\"). `{nombre}(registros)` "
                   f"tiene que devolver un diccionario con {que} de cada {visto}.")
    titulo = {"suma": f"Total de {unidad} por {visto}", "cuenta": f"Cuántos registros hay de cada {visto}",
              "maximo": f"El consumo más alto de cada {visto}", "media": f"La media de {unidad} por {visto}"}[operacion]
    return _cerrar(azar, dict(plantilla="agrupar", tema="Diccionarios y JSON", titulo=titulo,
                              descripcion=descripcion,
                              criterios=[f"Una clave por cada {visto} que aparece, con {que}", "Sin registros, {}",
                                         "No cambia la lista que recibe"],
                              conceptos=["dict.get", "agrupar", "diccionarios"], archivo=archivo, minutos=8,
                              pista="resultado.get(clave, 0) da 0 la primera vez que sale una clave."),
                   referencia, inicial, v, o, fallos)


def invertir(azar: random.Random) -> Ejercicio:
    variante = azar.choice(["turnos", "frecuente"])
    if variante == "turnos":
        nombre, archivo = "por_turno", "turnos.py"
        referencia = _limpio('''
            def por_turno(asignaciones):
                turnos = {}
                for persona, turno in asignaciones.items():
                    turnos.setdefault(turno, []).append(persona)
                return {turno: sorted(personas) for turno, personas in turnos.items()}
        ''')
        gente = azar.sample(TRIPULANTES, 9)
        turnos = ["mañana", "tarde", "noche"]
        asign = {p: azar.choice(turnos) for p in gente}
        v, o = Bateria(referencia, "turnos", [nombre]), Bateria(referencia, "turnos", [nombre])
        v.prueba("tres_personas", ("igual", f"por_turno({ {gente[0]: 'noche', gente[1]: 'mañana', gente[2]: 'noche'}!r})"))
        o.prueba("vacio", ("igual", "por_turno({})"))
        o.prueba("toda_la_tripulacion", ("igual", f"por_turno({asign!r})"))
        o.prueba("orden_alfabetico", ("igual", f"por_turno({ {'Zoe': 'tarde', 'Ana': 'tarde', 'Marta': 'tarde'}!r})"))
        titulo = "Quién está en cada turno"
        descripcion = "El cuadrante dice el turno de cada persona: `{\"Ana\": \"noche\", …}`. `por_turno` tiene que darle la vuelta."
        criterios = ["Devuelve {turno: [personas]} con las personas en orden alfabético", "Sólo aparecen los turnos con alguien"]
        fallos = [("sorted(personas)", "personas")]
        conceptos = ["dict.items", "setdefault", "sorted"]
    else:
        nombre, archivo = "mas_frecuente", "averias.py"
        referencia = _limpio('''
            def mas_frecuente(averias):
                if not averias:
                    raise ValueError("no hay averías")
                cuenta = {}
                for a in averias:
                    cuenta[a] = cuenta.get(a, 0) + 1
                return max(cuenta, key=cuenta.get)
        ''')
        piezas = ["filtro", "bomba", "valvula", "sensor", "junta", "fusible"]
        v, o = Bateria(referencia, "averias", [nombre]), Bateria(referencia, "averias", [nombre])
        v.prueba("la_que_mas_sale", ("igual", f"mas_frecuente({['bomba', 'filtro', 'bomba', 'junta']!r})"))
        v.prueba("sin_averias", ("falla", "mas_frecuente([])", "ValueError"))
        o.prueba("empate_gana_la_primera", ("igual", f"mas_frecuente({['junta', 'filtro', 'filtro', 'junta']!r})"))
        o.prueba("al_azar", ("igual", f"mas_frecuente({[azar.choice(piezas) for _ in range(40)]!r})"))
        o.prueba("una_sola", ("igual", "mas_frecuente(['sensor'])"))
        titulo = "La avería que más se repite"
        descripcion = "`mas_frecuente(averias)` recibe la lista de averías del mes y dice cuál ha salido más veces."
        criterios = ["Devuelve la avería que más veces aparece", "Si hay empate, la que apareció antes en la lista",
                     "Sin averías, ValueError"]
        fallos = [("max(cuenta, key=cuenta.get)", "max(cuenta)")]
        conceptos = ["contar con dict", "max con key", "ValueError"]
    inicial = _limpio(f'''
        def {nombre}({'asignaciones' if variante == 'turnos' else 'averias'}):
            raise NotImplementedError
    ''')
    return _cerrar(azar, dict(plantilla="invertir", tema="Diccionarios y JSON", titulo=titulo, descripcion=descripcion,
                              criterios=criterios, conceptos=conceptos, archivo=archivo, minutos=8,
                              pista="Un diccionario va contando o agrupando según recorres los datos."),
                   referencia, inicial, v, o, fallos)


# Archivos y texto

def texto(azar: random.Random) -> Ejercicio:
    variante = azar.choice(["slug", "iniciales", "censura"])
    if variante == "slug":
        nombre, archivo = "slug", "web.py"
        referencia = _limpio('''
            import re
            import unicodedata


            def slug(titulo):
                sin_tildes = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
                return re.sub(r"[^a-z0-9]+", "-", sin_tildes.lower()).strip("-")
        ''')
        frases = ["Reparación del módulo 3", "¡Fuga en la esclusa!", "  Menú de la semana  ", "Informe: año 2026",
                  "Guía rápida — paso a paso", "Señales de alarma (nuevas)"]
        azar.shuffle(frases)
        v, o = Bateria(referencia, "web", [nombre]), Bateria(referencia, "web", [nombre])
        v.prueba("con_tildes", ("igual", f"slug({frases[0]!r})"))
        v.prueba("con_signos", ("igual", f"slug({frases[1]!r})"))
        o.prueba("el_resto", *[("igual", f"slug({f!r})") for f in frases[2:]])
        o.prueba("vacio", ("igual", "slug('')"), ("igual", "slug('¡¡!!')"))
        titulo = "Direcciones limpias para el boletín"
        descripcion = "Cada artículo del boletín de la estación necesita una dirección como `reparacion-del-modulo-3`."
        criterios = ["En minúsculas, sin tildes y con la ñ como n", "Todo lo que no es letra o cifra pasa a ser un guion",
                     "Sin guiones repetidos ni al principio ni al final"]
        fallos = [('.strip("-")', ""), ("[^a-z0-9]+", "[^a-z0-9]")]
        conceptos = ["unicodedata", "re.sub", "str.lower"]
    elif variante == "iniciales":
        nombre, archivo = "iniciales", "fichas.py"
        con_punto = azar.random() < 0.5
        unir = '".".join(letras) + "."' if con_punto else '"".join(letras)'
        referencia = _limpio(f'''
            PARTICULAS = {{"de", "da", "do", "das", "dos", "del", "la", "y", "e"}}


            def iniciales(nombre):
                letras = [p[0].upper() for p in nombre.split() if p.lower() not in PARTICULAS]
                return {unir} if letras else ""
        ''')
        nombres = ["maría da silva", "  João dos   Santos ", "ana de la fuente", "Luis", "inês e sousa", "Carla Duarte Lima"]
        azar.shuffle(nombres)
        v, o = Bateria(referencia, "fichas", [nombre]), Bateria(referencia, "fichas", [nombre])
        v.prueba("dos_nombres", ("igual", "iniciales('Ana Lima')"))
        v.prueba("con_particulas", ("igual", "iniciales('maría da silva')"))
        o.prueba("el_resto", *[("igual", f"iniciales({n!r})") for n in nombres])
        o.prueba("vacio", ("igual", "iniciales('   ')"))
        ejemplo = "M.D.S." if con_punto else "MDS"
        titulo = "Las iniciales de la tripulación"
        descripcion = f"Las fichas llevan las iniciales de cada tripulante: «María Duarte Silva» es `{ejemplo}`."
        criterios = ["Una inicial en mayúscula por palabra" + (", cada una con su punto" if con_punto else ", sin puntos"),
                     "de, da, do, das, dos, del, la, y, e no cuentan", "Espacios de más no cambian nada"]
        fallos = [("p[0].upper()", "p[0]"), ("p.lower() not in PARTICULAS", "p not in PARTICULAS")]
        conceptos = ["split", "listas por comprensión", "join"]
    else:
        nombre, archivo = "censurar", "radio.py"
        referencia = _limpio('''
            import re


            def censurar(texto, prohibidas):
                for palabra in prohibidas:
                    texto = re.sub(rf"\\b{re.escape(palabra)}\\b", lambda m: "*" * len(m.group()), texto, flags=re.IGNORECASE)
                return texto
        ''')
        prohibidas = azar.sample(["clave", "código", "contraseña", "secreto", "acceso"], 2)
        v, o = Bateria(referencia, "radio", [nombre]), Bateria(referencia, "radio", [nombre])
        v.prueba("una_palabra", ("igual", f"censurar('la {prohibidas[0]} es 1234', {prohibidas!r})"))
        v.prueba("mayusculas", ("igual", f"censurar('{prohibidas[1].upper()} y {prohibidas[0].capitalize()}', {prohibidas!r})"))
        o.prueba("palabra_dentro_de_otra", ("igual", f"censurar('{prohibidas[0]}s y {prohibidas[0]}', {prohibidas!r})"))
        o.prueba("nada_que_tapar", ("igual", f"censurar('todo en orden', {prohibidas!r})"), ("igual", "censurar('', [])"))
        o.prueba("varias_veces", ("igual", f"censurar('{prohibidas[1]}, {prohibidas[1]}. ¡{prohibidas[1]}!', {prohibidas!r})"))
        titulo = "Tapar las palabras prohibidas por radio"
        descripcion = "Antes de emitir un mensaje por la radio abierta, `censurar(texto, prohibidas)` tapa ciertas palabras."
        criterios = ["Cada palabra prohibida se cambia por tantos * como letras tiene", "Da igual mayúsculas o minúsculas",
                     "Sólo palabras enteras: «claves» no se toca si la prohibida es «clave»"]
        fallos = [("flags=re.IGNORECASE", "flags=0"), ('"*" * len(m.group())', '"***"')]
        conceptos = ["re.sub", "\\b", "re.IGNORECASE"]
    argumentos = {"slug": "titulo", "iniciales": "nombre", "censurar": "texto, prohibidas"}[nombre]
    inicial = _limpio(f'''
        def {nombre}({argumentos}):
            raise NotImplementedError
    ''')
    return _cerrar(azar, dict(plantilla="texto", tema="Archivos y texto", titulo=titulo, descripcion=descripcion,
                              criterios=criterios, conceptos=conceptos, archivo=archivo, minutos=10,
                              pista="Prueba cada paso en la terminal de Python con un ejemplo antes de escribir la función."),
                   referencia, inicial, v, o, fallos)


def tabla(azar: random.Random) -> Ejercicio:
    sep = azar.choice([";", "|", "\t"])
    coma = sep != "," and azar.random() < 0.6
    nombre_sep = {";": "punto y coma", "|": "barra", "\t": "tabulador"}[sep]
    referencia = _limpio(f'''
        def totales(texto):
            resultado = {{}}
            for numero, linea in enumerate(texto.splitlines(), start=1):
                linea = linea.strip()
                if not linea or linea.startswith("#"):
                    continue
                partes = linea.split({sep!r})
                if len(partes) != 2:
                    raise ValueError(f"línea {{numero}}: esperaba nombre y cantidad")
                nombre, cantidad = partes[0].strip(), partes[1].strip(){'.replace(",", ".")' if coma else ''}
                try:
                    valor = float(cantidad)
                except ValueError:
                    raise ValueError(f"línea {{numero}}: «{{cantidad}}» no es un número") from None
                resultado[nombre] = round(resultado.get(nombre, 0) + valor, 2)
            return resultado
    ''')
    inicial = _limpio('''
        def totales(texto):
            """El total de cada nombre en un texto con una línea por apunte: nombre y cantidad."""
            raise NotImplementedError
    ''')
    cosas = azar.sample(["harina", "agua", "arroz", "café", "sal", "aceite", "té"], 3)

    def num(x: float) -> str:
        t = f"{x:.2f}".rstrip("0").rstrip(".")
        return t.replace(".", ",") if coma else t

    def apunte(nombre: str, x: float) -> str:
        return f"{nombre}{sep}{num(x)}"

    v, o = Bateria(referencia, "despensa", ["totales"]), Bateria(referencia, "despensa", ["totales"])
    base = "\n".join([apunte(cosas[0], 2.5), apunte(cosas[1], 10), apunte(cosas[0], 1.25)])
    v.prueba("suma_por_nombre", ("igual", f"totales({base!r})"))
    v.prueba("linea_mala", ("falla", f"totales({(base + chr(10) + cosas[2])!r})", "ValueError"))
    con_ruido = "\n".join(["# inventario de la semana", "", apunte(cosas[2], 3), "   ", f"  {apunte(cosas[2], 0.75)}  "])
    o.prueba("comentarios_y_huecos", ("igual", f"totales({con_ruido!r})"))
    o.prueba("cantidad_que_no_es_numero", ("falla", f"totales({(cosas[0] + sep + 'mucho')!r})", "ValueError"))
    muchos = "\n".join(apunte(azar.choice(cosas), azar.randint(1, 400) / 4) for _ in range(40))
    o.prueba("muchos_apuntes", ("igual", f"totales({muchos!r})"))
    o.prueba("vacio", ("igual", "totales('')"))
    ejemplo = apunte(cosas[0], 2.5).replace("\t", "→")
    descripcion = (f"La despensa apunta lo que entra con una línea por apunte, separado por {nombre_sep}: `{ejemplo}`"
                   + (" (con coma decimal)" if coma else "") + ". Escribe `totales(texto)` en despensa.py.")
    return _cerrar(azar, dict(plantilla="tabla", tema="Archivos y texto", titulo="Sumar los apuntes de la despensa",
                              descripcion=descripcion,
                              criterios=["Devuelve {nombre: total}, con los totales redondeados a 2 decimales",
                                         "Las líneas vacías y las que empiezan por # no cuentan",
                                         "Una línea mal escrita lanza ValueError con su número de línea"],
                              conceptos=["splitlines", "split", "float", "ValueError"], archivo="despensa.py", minutos=12,
                              pista="enumerate(texto.splitlines(), start=1) da cada línea con su número."),
                   referencia, inicial, v, o,
                   [("if not linea or linea.startswith(\"#\"):", "if not linea:"), ("round(resultado.get(nombre, 0) + valor, 2)", "valor")])


# Clases

def deposito(azar: random.Random) -> Ejercicio:
    clase, unidad, que, visto = azar.choice([("Deposito", "litros", "agua", "El depósito"), ("Bateria", "kWh", "energía", "La batería"),
                                             ("Silo", "kg", "grano", "El silo")])
    capacidad = azar.choice([50, 80, 120, 200, 500])
    sobra = azar.random() < 0.5
    meter = (_limpio('''
        def meter(self, cantidad):
            if cantidad < 0:
                raise ValueError("cantidad negativa")
            cabe = min(cantidad, self.capacidad - self.actual)
            self.actual += cabe
            return cantidad - cabe
    ''') if sobra else _limpio('''
        def meter(self, cantidad):
            if cantidad < 0:
                raise ValueError("cantidad negativa")
            if self.actual + cantidad > self.capacidad:
                raise ValueError("no cabe")
            self.actual += cantidad
    '''))
    referencia = (f"class {clase}:\n    def __init__(self, capacidad):\n        self.capacidad = capacidad\n        self.actual = 0\n\n"
                  + textwrap.indent(meter, "    ") + "\n" + textwrap.indent(_limpio('''
        def sacar(self, cantidad):
            if cantidad < 0:
                raise ValueError("cantidad negativa")
            if cantidad > self.actual:
                raise ValueError("no hay tanto")
            self.actual -= cantidad

        def porcentaje(self):
            return round(100 * self.actual / self.capacidad)
    '''), "    "))
    inicial = (f"class {clase}:\n    def __init__(self, capacidad):\n        self.capacidad = capacidad\n        self.actual = 0\n\n"
               "    def meter(self, cantidad):\n        raise NotImplementedError\n\n"
               "    def sacar(self, cantidad):\n        raise NotImplementedError\n\n"
               "    def porcentaje(self):\n        raise NotImplementedError\n")
    modulo = clase.lower()
    v, o = Bateria(referencia, modulo, [clase]), Bateria(referencia, modulo, [clase])
    c = capacidad
    if sobra:
        v.prueba("meter_de_mas", ("haz", f"d = {clase}({c})"), ("igual", f"d.meter({c + 15})"), ("igual", "d.actual"))
    else:
        v.prueba("meter_de_mas", ("haz", f"d = {clase}({c})"), ("falla", f"d.meter({c + 15})", "ValueError"), ("igual", "d.actual"))
    v.prueba("sacar", ("haz", f"d = {clase}({c})\nd.meter({c // 2})\nd.sacar({c // 5})"), ("igual", "d.actual"), ("igual", "d.porcentaje()"))
    o.prueba("sacar_de_mas", ("haz", f"d = {clase}({c})\nd.meter(10)"), ("falla", "d.sacar(11)", "ValueError"), ("igual", "d.actual"))
    o.prueba("negativos", ("haz", f"d = {clase}({c})"), ("falla", "d.meter(-1)", "ValueError"), ("falla", "d.sacar(-1)", "ValueError"))
    o.prueba("justo_lleno", ("haz", f"d = {clase}({c})"), ("haz", f"d.meter({c})"), ("igual", "d.porcentaje()"), ("igual", "d.actual"))
    o.prueba("redondeo", ("haz", f"d = {clase}(3)\nd.meter(2)"), ("igual", "d.porcentaje()"))
    o.prueba("dos_no_se_mezclan", ("haz", f"a, b = {clase}({c}), {clase}({c})\na.meter(5)"), ("igual", "b.actual"))
    criterios = [("meter llena hasta donde cabe y devuelve lo que sobra" if sobra else "meter lanza ValueError si no cabe y no cambia nada"),
                 "sacar más de lo que hay, o cantidades negativas, lanza ValueError",
                 "porcentaje() da lo lleno que está, redondeado a entero"]
    fallos = [("cantidad > self.actual", "cantidad > self.capacidad"), ("round(100 * self.actual / self.capacidad)", "100 * self.actual // self.capacidad")]
    if sobra:
        fallos.append(("return cantidad - cabe", "return 0"))
    descripcion = f"{visto} de {que} de la estación (la clase `{clase}`) guarda {unidad}. Faltan sus métodos en {modulo}.py."
    return _cerrar(azar, dict(plantilla="deposito", tema="Clases", titulo=f"{visto} de {que}", descripcion=descripcion,
                              criterios=criterios, conceptos=["clases", "métodos", "ValueError"], archivo=f"{modulo}.py", minutos=10,
                              pista="Comprueba siempre antes de cambiar self.actual: así, si algo falla, el objeto queda como estaba."),
                   referencia, inicial, v, o, fallos)


# Rendimiento

def rapido(azar: random.Random) -> Ejercicio:
    variante = azar.choice(["repetido", "comunes", "huecos"])
    n = 200_000
    semilla = azar.randrange(10_000)
    if variante == "repetido":
        nombre, archivo = "primer_repetido", "registro.py"
        lento = _limpio('''
            def primer_repetido(valores):
                for i, v in enumerate(valores):
                    if v in valores[:i]:
                        return v
                return None
        ''')
        referencia = _limpio('''
            def primer_repetido(valores):
                vistos = set()
                for v in valores:
                    if v in vistos:
                        return v
                    vistos.add(v)
                return None
        ''')
        v, o = Bateria(referencia, "registro", [nombre], ("random",)), Bateria(referencia, "registro", [nombre], ("random",))
        v.prueba("pocos", ("igual", "primer_repetido([4, 8, 1, 8, 4])"), ("igual", "primer_repetido([1, 2, 3])"))
        v.prueba("muchos", ("haz", f"valores = list(range({n}))\nvalores.append({n - 3})"), ("rapido", "primer_repetido(valores)", "resultado"))
        o.prueba("vacio", ("igual", "primer_repetido([])"))
        o.prueba("al_azar", ("haz", f"azar = random.Random({semilla})\nvalores = [azar.randrange({n * 5}) for _ in range({n})]"),
                 ("rapido", "primer_repetido(valores)", "resultado"))
        titulo = "La primera tarjeta que se usa dos veces"
        descripcion = "`primer_repetido` busca la primera tarjeta que vuelve a pasar por el control. Funciona, pero con un día entero no acaba."
        criterios = ["Devuelve el primer valor que aparece por segunda vez, o None", "200 000 valores en menos de un segundo"]
    elif variante == "comunes":
        nombre, archivo = "comunes", "inventario.py"
        lento = _limpio('''
            def comunes(a, b):
                resultado = []
                for x in a:
                    if x in b and x not in resultado:
                        resultado.append(x)
                return sorted(resultado)
        ''')
        referencia = _limpio('''
            def comunes(a, b):
                return sorted(set(a) & set(b))
        ''')
        v, o = Bateria(referencia, "inventario", [nombre], ("random",)), Bateria(referencia, "inventario", [nombre], ("random",))
        v.prueba("pocos", ("igual", "comunes([5, 1, 3, 3], [3, 9, 5])"))
        v.prueba("muchos", ("haz", f"a = list(range(0, {n}, 2))\nb = list(range(0, {n}, 3))"), ("rapido", "comunes(a, b)", "len(resultado)"))
        o.prueba("sin_comunes", ("igual", "comunes([1, 2], [3])"), ("igual", "comunes([], [1])"))
        o.prueba("al_azar", ("haz", f"azar = random.Random({semilla})\na = [azar.randrange({n}) for _ in range({n})]\nb = [azar.randrange({n}) for _ in range({n})]"),
                 ("rapido", "comunes(a, b)", "(len(resultado), resultado[:5], resultado[-5:])"))
        titulo = "Lo que tienen en común dos inventarios"
        descripcion = "`comunes` compara el inventario de la estación con el de la nave de carga. Con inventarios de verdad tarda minutos."
        criterios = ["Devuelve los elementos que están en las dos listas, sin repetir y ordenados", "200 000 elementos en menos de un segundo"]
    else:
        nombre, archivo = "huecos", "numeracion.py"
        lento = _limpio('''
            def huecos(numeros, hasta):
                return [i for i in range(1, hasta + 1) if i not in numeros]
        ''')
        referencia = _limpio('''
            def huecos(numeros, hasta):
                usados = set(numeros)
                return [i for i in range(1, hasta + 1) if i not in usados]
        ''')
        v, o = Bateria(referencia, "numeracion", [nombre], ("random",)), Bateria(referencia, "numeracion", [nombre], ("random",))
        v.prueba("pocos", ("igual", "huecos([3, 1, 5], 6)"))
        v.prueba("muchos", ("haz", f"numeros = list(range(1, {n}, 2))"), ("rapido", f"huecos(numeros, {n})", "len(resultado)"))
        o.prueba("ninguno_y_todos", ("igual", "huecos([1, 2, 3], 3)"), ("igual", "huecos([], 3)"))
        o.prueba("al_azar", ("haz", f"azar = random.Random({semilla})\nnumeros = azar.sample(range(1, {n} + 1), {n // 2})"),
                 ("rapido", f"huecos(numeros, {n})", "(len(resultado), resultado[:5])"))
        titulo = "Los números de serie que faltan"
        descripcion = "`huecos(numeros, hasta)` dice qué números de serie del 1 al `hasta` no se han usado. Con la serie entera tarda una eternidad."
        criterios = ["Devuelve los números del 1 a hasta que no están, en orden", "200 000 números en menos de un segundo"]
    return Ejercicio(plantilla="rapido", tema="Rendimiento", titulo=titulo, descripcion=descripcion, criterios=criterios,
                     conceptos=["set", "O(n²)", "in"], archivo=archivo, inicial=lento, referencia=referencia,
                     visibles=v.texto(), ocultas=o.texto(), minutos=8, tipo="rendimiento",
                     pista="Buscar con in en una lista la recorre entera; en un set es inmediato.")


PLANTILLAS = {
    "lecturas": lecturas, "consecutivos": consecutivos, "codigos": codigos, "anidado": anidado, "agrupar": agrupar,
    "invertir": invertir, "texto": texto, "tabla": tabla, "deposito": deposito, "rapido": rapido,
}


def plantillas_de(tema: str) -> list[str]:
    return [nombre for nombre in PLANTILLAS if _tema_de(nombre) == tema]


_TEMA = {"lecturas": "Bucles y listas", "consecutivos": "Bucles y listas", "codigos": "Funciones y errores",
         "anidado": "Funciones y errores", "agrupar": "Diccionarios y JSON", "invertir": "Diccionarios y JSON",
         "texto": "Archivos y texto", "tabla": "Archivos y texto", "deposito": "Clases", "rapido": "Rendimiento"}


def _tema_de(plantilla: str) -> str:
    return _TEMA[plantilla]


def temas_con_ejercicios() -> list[str]:
    return [t for t in TEMAS if plantillas_de(t)]


def generar(plantilla: str, semilla: int) -> Ejercicio:
    return PLANTILLAS[plantilla](random.Random(f"{plantilla}:{semilla}"))
