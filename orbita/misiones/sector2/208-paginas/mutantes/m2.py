# acepta páginas negativas
def paginar(elementos, por_pagina, pagina):
    if por_pagina <= 0:
        return []
    inicio = (pagina - 1) * por_pagina
    return elementos[inicio:inicio + por_pagina]
