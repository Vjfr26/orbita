# cuenta las páginas desde 0
def paginar(elementos, por_pagina, pagina):
    if por_pagina <= 0 or pagina < 1:
        return []
    inicio = pagina * por_pagina
    return elementos[inicio:inicio + por_pagina]
