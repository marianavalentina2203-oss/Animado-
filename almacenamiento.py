"""
MÓDULO 4 — ALMACENAMIENTO (base de datos en CSV con pandas)

Guarda cada transacción como una fila del archivo datos/transacciones.csv
(se puede abrir con Excel) y permite consultar los totales del mes.
"""

from datetime import datetime

import pandas as pd

from config import ARCHIVO_TRANSACCIONES

COLUMNAS = [
    "id", "fecha", "chat_id", "tipo", "monto_original", "moneda_original",
    "tasa", "monto", "moneda_base", "categoria", "descripcion", "origen",
]


def cargar_transacciones() -> pd.DataFrame:
    """Lee todo el historial. Si el archivo no existe, devuelve una tabla vacía."""
    if not ARCHIVO_TRANSACCIONES.exists() or ARCHIVO_TRANSACCIONES.stat().st_size == 0:
        return pd.DataFrame(columns=COLUMNAS)
    return pd.read_csv(ARCHIVO_TRANSACCIONES, dtype={"chat_id": "int64"})


def guardar_transaccion(tx: dict) -> dict:
    """Agrega una transacción al CSV y le asigna un id y una fecha."""
    df = cargar_transacciones()
    tx = dict(tx)
    tx["id"] = int(df["id"].max()) + 1 if len(df) else 1
    tx["fecha"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fila = pd.DataFrame([{c: tx.get(c) for c in COLUMNAS}])
    df = fila if df.empty else pd.concat([df, fila], ignore_index=True)
    df.to_csv(ARCHIVO_TRANSACCIONES, index=False)
    return tx


def borrar_ultima(chat_id: int):
    """Elimina la última transacción de este usuario. Devuelve la fila borrada o None."""
    df = cargar_transacciones()
    del_usuario = df[df["chat_id"] == chat_id]
    if del_usuario.empty:
        return None
    indice = del_usuario.index[-1]
    borrada = df.loc[indice].to_dict()
    df.drop(index=indice).to_csv(ARCHIVO_TRANSACCIONES, index=False)
    return borrada


def transacciones_del_mes(chat_id: int, mes: str = None) -> pd.DataFrame:
    """Filtra las transacciones del usuario en el mes indicado (formato 'AAAA-MM')."""
    mes = mes or datetime.now().strftime("%Y-%m")
    df = cargar_transacciones()
    return df[(df["chat_id"] == chat_id) & (df["fecha"].astype(str).str.startswith(mes))]


def gasto_mes_por_categoria(chat_id: int) -> dict:
    """{"comida": 250.0, "transporte": 40.0, ...} sumando solo los gastos del mes."""
    df = transacciones_del_mes(chat_id)
    gastos = df[df["tipo"] == "gasto"]
    return gastos.groupby("categoria")["monto"].sum().round(2).to_dict()


def balance_mes(chat_id: int) -> dict:
    """Totales del mes: ingresos, gastos y balance."""
    df = transacciones_del_mes(chat_id)
    ingresos = float(df.loc[df["tipo"] == "ingreso", "monto"].sum())
    gastos = float(df.loc[df["tipo"] == "gasto", "monto"].sum())
    return {
        "ingresos": round(ingresos, 2),
        "gastos": round(gastos, 2),
        "balance": round(ingresos - gastos, 2),
        "cantidad": len(df),
    }
