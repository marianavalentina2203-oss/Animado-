"""
MÓDULO 5 — LÓGICA CONDICIONAL (reglas de negocio / alertas)

Decide qué hacer después de registrar un gasto:

  SI el gasto >= MONTO_GASTO_INUSUAL         -> ALERTA CRÍTICA (Telegram + correo)
  SI lo gastado en la categoría >= 100%      -> ALERTA CRÍTICA (Telegram + correo)
  SI lo gastado en la categoría >= 80%       -> ADVERTENCIA (solo Telegram)
  EN OTRO CASO                               -> todo en orden
"""


def porcentaje_usado(gastado: float, presupuesto: float) -> float:
    if not presupuesto:
        return 0.0
    return round(gastado / presupuesto * 100, 1)


def evaluar_gasto(tx: dict, gastado_categoria: float, presupuesto: float,
                  monto_inusual: float) -> list:
    """
    tx: transacción ya convertida a moneda base.
    gastado_categoria: total gastado este mes en esa categoría (incluyendo este gasto).
    Devuelve una lista de alertas, cada una es un diccionario:
        {"nivel": "critica"|"advertencia", "titulo": str, "detalle": str, "enviar_correo": bool}
    """
    alertas = []
    if tx["tipo"] != "gasto":
        return alertas

    moneda = tx["moneda_base"]
    categoria = tx["categoria"]

    # Regla 1: gasto individual demasiado alto (posible fraude o compra impulsiva)
    if tx["monto"] >= monto_inusual:
        alertas.append({
            "nivel": "critica",
            "titulo": "Gasto inusual detectado",
            "detalle": (f"Se registró un gasto de {tx['monto']:,.2f} {moneda} en "
                        f"'{tx['descripcion']}', que supera el límite de "
                        f"{monto_inusual:,.2f} {moneda}. Verifica que lo reconoces."),
            "enviar_correo": True,
        })

    # Reglas 2 y 3: control de presupuesto mensual por categoría
    pct = porcentaje_usado(gastado_categoria, presupuesto)
    if presupuesto and pct >= 100:
        alertas.append({
            "nivel": "critica",
            "titulo": f"Presupuesto de {categoria} excedido",
            "detalle": (f"Llevas {gastado_categoria:,.2f} de {presupuesto:,.2f} {moneda} "
                        f"({pct}%) en {categoria} este mes."),
            "enviar_correo": True,
        })
    elif presupuesto and pct >= 80:
        alertas.append({
            "nivel": "advertencia",
            "titulo": f"Cuidado con {categoria}",
            "detalle": (f"Ya usaste el {pct}% de tu presupuesto de {categoria} "
                        f"({gastado_categoria:,.2f} de {presupuesto:,.2f} {moneda})."),
            "enviar_correo": False,
        })

    return alertas
