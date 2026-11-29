def paginar(elementos, pagina=1, por_pagina=10):
    registros = list(elementos)
    try:
        pagina = int(pagina)
    except (ValueError, TypeError):
        pagina = 1
    total = len(registros)
    paginas = max(1, (total + por_pagina - 1) // por_pagina)
    pagina = min(max(1, pagina), paginas)
    inicio = (pagina - 1) * por_pagina
    return {
        "elementos": registros[inicio:inicio + por_pagina],
        "pagina": pagina, "paginas": paginas, "total": total,
        "desde": inicio + 1 if total else 0, "hasta": min(inicio + por_pagina, total),
    }
