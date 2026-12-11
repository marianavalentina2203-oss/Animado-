"""
config.py — Lee la configuración del proyecto.

Toma los valores secretos (token de Telegram, contraseña del correo) del archivo
.env y los presupuestos mensuales del archivo presupuestos.json.
Así el código nunca tiene contraseñas escritas adentro.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

# Carpeta donde está este archivo (la carpeta del proyecto)
BASE_DIR = Path(__file__).resolve().parent

# Carga las variables del archivo .env
load_dotenv(BASE_DIR / ".env")

# --- Telegram ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
USUARIOS_PERMITIDOS = [
    int(x) for x in os.getenv("USUARIOS_PERMITIDOS", "").replace(" ", "").split(",") if x
]

# --- Correo ---
EMAIL_USUARIO = os.getenv("EMAIL_USUARIO", "").strip()
# Google muestra la contraseña de aplicación con espacios ("abcd efgh ..."): se los quitamos
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "").replace(" ", "").strip()
EMAIL_DESTINO = os.getenv("EMAIL_DESTINO", "").strip() or EMAIL_USUARIO
SMTP_SERVIDOR = os.getenv("SMTP_SERVIDOR", "smtp.gmail.com")
SMTP_PUERTO = int(os.getenv("SMTP_PUERTO", "465"))
IMAP_SERVIDOR = os.getenv("IMAP_SERVIDOR", "imap.gmail.com")
FILTRO_ASUNTO_BANCO = os.getenv("FILTRO_ASUNTO_BANCO", "Compra").strip()

# --- Finanzas ---
MONEDA_BASE = os.getenv("MONEDA_BASE", "USD").strip().upper()
# Moneda que se asume cuando escribes un monto sin decir la moneda (ej: "500 almuerzo")
MONEDA_ENTRADA = (os.getenv("MONEDA_ENTRADA", "").strip() or MONEDA_BASE).upper()
MONTO_GASTO_INUSUAL = float(os.getenv("MONTO_GASTO_INUSUAL", "500"))

# --- Archivos de datos ---
DATOS_DIR = BASE_DIR / "datos"
DATOS_DIR.mkdir(exist_ok=True)
ARCHIVO_TRANSACCIONES = DATOS_DIR / "transacciones.csv"
ARCHIVO_CORREOS_PROCESADOS = DATOS_DIR / "correos_procesados.txt"


def cargar_presupuestos() -> dict:
    """Lee presupuestos.json -> {"comida": 300, "transporte": 100, ...}"""
    ruta = BASE_DIR / "presupuestos.json"
    with open(ruta, encoding="utf-8") as f:
        return {k.lower(): float(v) for k, v in json.load(f).items()}


PRESUPUESTOS = cargar_presupuestos()


def validar_configuracion() -> list:
    """Devuelve la lista de datos que faltan en el .env (vacía si todo está bien)."""
    faltantes = []
    if not TELEGRAM_TOKEN or "pega_aqui" in TELEGRAM_TOKEN:
        faltantes.append("TELEGRAM_TOKEN")
    if not EMAIL_USUARIO or "tu_correo" in EMAIL_USUARIO:
        faltantes.append("EMAIL_USUARIO")
    if not EMAIL_PASSWORD or EMAIL_PASSWORD == "abcdefghijklmnop":
        faltantes.append("EMAIL_PASSWORD")
    return faltantes
