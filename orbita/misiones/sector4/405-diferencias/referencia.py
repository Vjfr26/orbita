def diferencias(antes, despues):
    nuevas = sorted(despues.keys() - antes.keys())
    quitadas = sorted(antes.keys() - despues.keys())
    cambiadas = {
        clave: (antes[clave], despues[clave])
        for clave in sorted(antes.keys() & despues.keys())
        if antes[clave] != despues[clave]
    }
    return {"nuevas": nuevas, "quitadas": quitadas, "cambiadas": cambiadas}
