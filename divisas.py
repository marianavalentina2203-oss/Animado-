"""
MÓDULO 3 — CONSULTA A API EXTERNA (tipo de cambio)

Si el usuario registra un gasto en otra moneda (ej: 20 USD cuando lleva sus
cuentas en COP), este módulo consulta en internet la tasa de cambio del día
y convierte el monto a la moneda base.

API usada: https://open.er-api.com  (gratis, no necesita registro ni clave)
Respuesta de ejemplo (JSON):
    {"result": "success", "base_code": "COP",
     "rates": {"COP": 1, "USD": 0.00025, "EUR": 0.00023, ...}}
"""

import time

import requests

URL_API = "https://open.er-api.com/v6/latest/{base}"
_cache = {}            # Guarda las tasas en memoria para no consultar la API en cada mensaje
CACHE_SEGUNDOS = 3600  # 1 hora


def obtener_tasas(base: str) -> dict:
    """Devuelve {"USD": 0.00025, ...}: cuántas unidades de cada moneda vale 1 unidad de base."""
    ahora = time.time()
    if base in _cache and ahora - _cache[base]["hora"] < CACHE_SEGUNDOS:
        return _cache[base]["tasas"]

    respuesta = requests.get(URL_API.format(base=base), timeout=10)
    respuesta.raise_for_status()
    datos = respuesta.json()
    if datos.get("result") != "success":
        raise RuntimeError(f"La API de divisas respondió con error: {datos}")

    _cache[base] = {"hora": ahora, "tasas": datos["rates"]}
    return datos["rates"]


def convertir(monto: float, moneda: str, moneda_base: str) -> tuple:
    """
    Convierte 'monto' de 'moneda' a 'moneda_base'.
    Devuelve (monto_convertido, tasa) donde tasa = cuánto vale 1 unidad de 'moneda' en la base.
    """
    if moneda == moneda_base:
        return round(monto, 2), 1.0

    tasas = obtener_tasas(moneda_base)
    if moneda not in tasas:
        raise ValueError(f"La moneda {moneda} no está disponible en la API")

    tasa = 1 / tasas[moneda]
    return round(monto * tasa, 2), round(tasa, 6)
