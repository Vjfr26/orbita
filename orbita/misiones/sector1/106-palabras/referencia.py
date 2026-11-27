def palabras_frecuentes(texto, n=3):
    for signo in "¡!¿?.,;:":
        texto = texto.replace(signo, " ")
    cuenta = {}
    for palabra in texto.lower().split():
        cuenta[palabra] = cuenta.get(palabra, 0) + 1
    return sorted(cuenta.items(), key=lambda par: (-par[1], par[0]))[:n]
