# pierde la última página si está a medias
def paginar(elementos, por_pagina, pagina):
    if por_pagina <= 0 or pagina < 1:
        return []
    inicio = (pagina - 1) * por_pagina
    if inicio + por_pagina > len(elementos):
        return []
    return elementos[inicio:inicio + por_pagina]
