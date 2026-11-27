# más allá del final repite la última página
def paginar(elementos, por_pagina, pagina):
    if por_pagina <= 0 or pagina < 1:
        return []
    inicio = (pagina - 1) * por_pagina
    inicio = min(inicio, max(0, len(elementos) - por_pagina))
    return elementos[inicio:inicio + por_pagina]
