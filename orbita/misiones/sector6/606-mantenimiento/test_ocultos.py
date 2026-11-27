from mantenimiento import Cola, Tarea


def test_empates_por_orden_de_llegada():
    cola = Cola()
    for nombre, prioridad in [("a", 3), ("b", 2), ("c", 3), ("d", 2), ("e", 1)]:
        cola.agregar(Tarea(nombre, prioridad))
    orden = [cola.siguiente().descripcion for _ in range(5)]
    assert orden == ["e", "b", "d", "a", "c"]
    assert cola.siguiente() is None and len(cola) == 0


def test_sorted_por_prioridad():
    tareas = [Tarea("a revisar filtros", 4), Tarea("z reactor", 1), Tarea("m puerta", 2)]
    assert [t.prioridad for t in sorted(tareas)] == [1, 2, 4]


def test_muchas_tareas():
    cola = Cola()
    for i in range(5_000):
        cola.agregar(Tarea(f"t{i}", 5 - i % 5))
    primeras = [cola.siguiente().descripcion for _ in range(3)]
    assert primeras == ["t4", "t9", "t14"]
    assert len(cola) == 4_997
