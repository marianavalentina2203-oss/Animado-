"""
MÓDULO 7 — REPORTES

Genera el resumen del mes en texto (para Telegram), en HTML (para el correo)
y como archivo Excel con dos hojas: "Resumen" y "Transacciones".
"""

from datetime import datetime

import pandas as pd

from almacenamiento import balance_mes, gasto_mes_por_categoria, transacciones_del_mes
from config import DATOS_DIR
from reglas import porcentaje_usado


def tabla_presupuesto(chat_id: int, presupuestos: dict) -> pd.DataFrame:
    """Compara lo gastado contra lo presupuestado en cada categoría."""
    gastado = gasto_mes_por_categoria(chat_id)
    filas = []
    for categoria in sorted(set(presupuestos) | set(gastado)):
        g = gastado.get(categoria, 0.0)
        p = presupuestos.get(categoria, 0.0)
        pct = porcentaje_usado(g, p)
        estado = "EXCEDIDO" if pct >= 100 else "ALERTA" if pct >= 80 else "OK"
        filas.append({"categoria": categoria, "gastado": round(g, 2), "presupuesto": p,
                      "porcentaje_usado": pct, "estado": estado})
    return pd.DataFrame(filas)


def barra(pct: float, largo: int = 10) -> str:
    llenos = min(largo, int(pct / 100 * largo))
    return "█" * llenos + "░" * (largo - llenos)


def resumen_texto(chat_id: int, presupuestos: dict, moneda: str) -> str:
    """Resumen corto para mostrar en Telegram (formato HTML de Telegram)."""
    b = balance_mes(chat_id)
    lineas = [
        f"📊 <b>Resumen de {datetime.now():%m/%Y}</b>",
        f"💵 Ingresos: {b['ingresos']:,.2f} {moneda}",
        f"💸 Gastos: {b['gastos']:,.2f} {moneda}",
        f"{'🟢' if b['balance'] >= 0 else '🔴'} Balance: <b>{b['balance']:,.2f} {moneda}</b>",
        f"🧾 Movimientos: {b['cantidad']}",
        "",
        "<b>Presupuesto por categoría</b>",
    ]
    for _, f in tabla_presupuesto(chat_id, presupuestos).iterrows():
        icono = {"OK": "🟢", "ALERTA": "🟡", "EXCEDIDO": "🔴"}[f["estado"]]
        lineas.append(f"{icono} {f['categoria']}: {barra(f['porcentaje_usado'])} "
                      f"{f['porcentaje_usado']:.0f}% ({f['gastado']:,.0f}/{f['presupuesto']:,.0f})")
    return "\n".join(lineas)


def resumen_html(chat_id: int, presupuestos: dict, moneda: str) -> str:
    """Resumen con tabla para el cuerpo del correo."""
    b = balance_mes(chat_id)
    colores = {"OK": "#2e7d32", "ALERTA": "#f9a825", "EXCEDIDO": "#c62828"}
    filas = "".join(
        f"<tr><td>{f['categoria']}</td><td align='right'>{f['gastado']:,.2f}</td>"
        f"<td align='right'>{f['presupuesto']:,.2f}</td><td align='right'>{f['porcentaje_usado']}%</td>"
        f"<td style='color:{colores[f['estado']]};font-weight:bold'>{f['estado']}</td></tr>"
        for _, f in tabla_presupuesto(chat_id, presupuestos).iterrows()
    )
    return f"""
      <p>Este es tu reporte financiero de <b>{datetime.now():%m/%Y}</b> (montos en {moneda}).</p>
      <p>💵 Ingresos: <b>{b['ingresos']:,.2f}</b><br>
         💸 Gastos: <b>{b['gastos']:,.2f}</b><br>
         ⚖️ Balance: <b>{b['balance']:,.2f}</b></p>
      <table cellpadding="6" style="border-collapse:collapse;width:100%;font-size:14px" border="1">
        <tr style="background:#0f3d5e;color:white">
          <th>Categoría</th><th>Gastado</th><th>Presupuesto</th><th>% usado</th><th>Estado</th></tr>
        {filas}
      </table>
      <p>Adjunto encontrarás el detalle de todas tus transacciones en Excel.</p>"""


def generar_excel(chat_id: int, presupuestos: dict):
    """Crea el archivo Excel del mes y devuelve su ruta."""
    ruta = DATOS_DIR / f"reporte_{datetime.now():%Y-%m}_{chat_id}.xlsx"
    movimientos = transacciones_del_mes(chat_id).drop(columns=["chat_id"])
    with pd.ExcelWriter(ruta, engine="openpyxl") as excel:
        tabla_presupuesto(chat_id, presupuestos).to_excel(excel, sheet_name="Resumen", index=False)
        movimientos.to_excel(excel, sheet_name="Transacciones", index=False)
        for hoja in excel.sheets.values():          # Ajusta el ancho de las columnas
            for columna in hoja.columns:
                ancho = max(len(str(c.value or "")) for c in columna) + 2
                hoja.column_dimensions[columna[0].column_letter].width = min(ancho, 40)
    return ruta
