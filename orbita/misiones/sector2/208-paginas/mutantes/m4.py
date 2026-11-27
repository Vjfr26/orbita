# acepta un tamaño de página negativo
def paginar(elementos, por_pagina, pagina):
    if por_pagina == 0 or pagina < 1:
        return []
    inicio = (pagina - 1) * por_pagina
    return elementos[inicio:inicio + por_pagina]
