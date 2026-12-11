"""
MÓDULO 6 — CORREO ELECTRÓNICO (envío por SMTP y lectura por IMAP)

  * enviar_correo(): manda alertas y reportes (con archivo Excel adjunto) usando Gmail SMTP.
  * leer_correos_bancarios(): entra a la bandeja de entrada por IMAP, busca correos
    cuyo asunto contenga "Compra" (notificaciones del banco), y extrae el monto y el comercio.

Prueba rápida desde la terminal:
    python correo.py prueba               -> te envía un correo de prueba
    python correo.py banco 45000 RAPPI    -> simula una notificación del banco
"""

import email
import html
import imaplib
import re
import smtplib
import sys
from datetime import date, timedelta
from email import policy
from email.message import EmailMessage
from pathlib import Path

import config
from procesador import MONEDAS_CONOCIDAS, parsear_monto

MESES_IMAP = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ----------------------------------------------------------------------------
# ENVÍO (SMTP)
# ----------------------------------------------------------------------------
def enviar_correo(asunto: str, cuerpo_html: str, adjunto: Path = None,
                  destinatario: str = None) -> None:
    """Envía un correo HTML (con un archivo adjunto opcional) usando Gmail."""
    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = f"FinBot <{config.EMAIL_USUARIO}>"
    msg["To"] = destinatario or config.EMAIL_DESTINO
    # Versión en texto plano (por si el lector de correo no muestra HTML)
    msg.set_content(re.sub(r"<[^>]+>", "", cuerpo_html))
    msg.add_alternative(plantilla_html(asunto, cuerpo_html), subtype="html")

    if adjunto:
        adjunto = Path(adjunto)
        msg.add_attachment(
            adjunto.read_bytes(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=adjunto.name,
        )

    with smtplib.SMTP_SSL(config.SMTP_SERVIDOR, config.SMTP_PUERTO, timeout=20) as smtp:
        smtp.login(config.EMAIL_USUARIO, config.EMAIL_PASSWORD)
        smtp.send_message(msg)


def plantilla_html(titulo: str, contenido: str) -> str:
    """Le da un diseño sencillo y bonito al correo."""
    return f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;
                border:1px solid #ddd;border-radius:10px;overflow:hidden">
      <div style="background:#0f3d5e;color:white;padding:16px 20px">
        <h2 style="margin:0">💰 FinBot</h2>
        <div style="opacity:.85">{html.escape(titulo)}</div>
      </div>
      <div style="padding:20px;color:#222;line-height:1.5">{contenido}</div>
      <div style="background:#f4f6f8;padding:10px 20px;font-size:12px;color:#777">
        Mensaje automático generado por FinBot (proyecto de automatización FinTech).
      </div>
    </div>"""


# ----------------------------------------------------------------------------
# LECTURA (IMAP)
# ----------------------------------------------------------------------------
def extraer_texto(msg) -> str:
    """Saca el texto del cuerpo de un correo (sea texto plano o HTML)."""
    parte = msg.get_body(preferencelist=("plain", "html"))
    if parte is None:
        return ""
    contenido = parte.get_content()
    if parte.get_content_type() == "text/html":
        contenido = re.sub(r"<[^>]+>", " ", contenido)
        contenido = html.unescape(contenido)
    return re.sub(r"\s+", " ", contenido).strip()


def extraer_compra(texto: str):
    """
    Busca en el texto de una notificación bancaria el monto, la moneda y el comercio.
    Ej: "Compra aprobada por $45.000 en RAPPI COLOMBIA el 11/12/2026"
        -> {"monto": 45000.0, "moneda": None, "comercio": "RAPPI COLOMBIA"}
    """
    m = re.search(
        r"(?:\$|\bBs\.?S?\.?|\b(?:" + "|".join(MONEDAS_CONOCIDAS) + r")\b)\s?(\d[\d.,]*\d|\d)",
        texto, flags=re.IGNORECASE,
    )
    if not m:
        m = re.search(r"\bpor\s+(\d[\d.,]*\d|\d)", texto, flags=re.IGNORECASE)
    if not m:
        return None
    try:
        monto = parsear_monto(m.group(1))
    except ValueError:
        return None

    moneda = None
    cod = re.search(r"\b(" + "|".join(MONEDAS_CONOCIDAS) + r")\b", texto)
    if cod:
        moneda = cod.group(1)
    elif re.search(r"\bBs\b\.?|bol[ií]var", texto, flags=re.IGNORECASE):
        moneda = "VES"
    # Si no dice la moneda, el bot usará MONEDA_ENTRADA del .env

    # El comercio suele venir después de "en" y después del monto
    resto = texto[m.end():]
    c = re.search(r"\ben\s+([A-Za-zÀ-ÿ&'\- ]{2,40})", resto)
    comercio = c.group(1).strip(" -") if c else "comercio desconocido"
    comercio = re.split(r"\s+(?:el|con|desde|por|tarjeta)\b", comercio, flags=re.I)[0]

    return {"monto": monto, "moneda": moneda, "comercio": comercio.strip()}


def _cargar_procesados() -> set:
    archivo = config.ARCHIVO_CORREOS_PROCESADOS
    if not archivo.exists():
        return set()
    return set(archivo.read_text(encoding="utf-8").splitlines())


def _guardar_procesados(ids: set) -> None:
    config.ARCHIVO_CORREOS_PROCESADOS.write_text("\n".join(sorted(ids)), encoding="utf-8")


def leer_correos_bancarios(dias: int = 3, maximo: int = 10) -> list:
    """
    Entra a Gmail por IMAP, busca correos de los últimos 'dias' cuyo asunto contenga
    FILTRO_ASUNTO_BANCO y devuelve las compras encontradas que aún no se hayan procesado.
    """
    procesados = _cargar_procesados()
    desde = date.today() - timedelta(days=dias)
    desde_imap = f"{desde.day:02d}-{MESES_IMAP[desde.month - 1]}-{desde.year}"
    compras = []

    with imaplib.IMAP4_SSL(config.IMAP_SERVIDOR) as imap:
        imap.login(config.EMAIL_USUARIO, config.EMAIL_PASSWORD)
        imap.select("INBOX")
        _, datos = imap.search(None, f'(SINCE {desde_imap} SUBJECT "{config.FILTRO_ASUNTO_BANCO}")')

        for num in datos[0].split()[-maximo:]:
            # BODY.PEEK no marca el correo como leído
            _, contenido = imap.fetch(num, "(BODY.PEEK[])")
            msg = email.message_from_bytes(contenido[0][1], policy=policy.default)
            id_correo = (msg["Message-ID"] or f"num-{num.decode()}").strip()
            if id_correo in procesados:
                continue

            asunto = str(msg["Subject"] or "")
            compra = extraer_compra(asunto + " . " + extraer_texto(msg))
            procesados.add(id_correo)
            if compra:
                compra["asunto"] = asunto
                compras.append(compra)

    _guardar_procesados(procesados)
    return compras


# ----------------------------------------------------------------------------
# Pruebas desde la terminal
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "prueba"

    if accion == "prueba":
        enviar_correo("Correo de prueba", "<p>¡Funciona! FinBot ya puede enviar correos. ✅</p>")
        print(f"Correo de prueba enviado a {config.EMAIL_DESTINO}")

    elif accion == "banco":
        monto = sys.argv[2] if len(sys.argv) > 2 else "45000"
        comercio = " ".join(sys.argv[3:]) or "RAPPI"
        enviar_correo(
            f"{config.FILTRO_ASUNTO_BANCO} aprobada con tu tarjeta",
            f"<p>Banco Demo le informa: {config.FILTRO_ASUNTO_BANCO} aprobada por "
            f"{monto} {config.MONEDA_ENTRADA} en {comercio} el {date.today():%d/%m/%Y}. "
            f"Tarjeta *1234.</p>",
            destinatario=config.EMAIL_USUARIO,
        )
        print(f"Notificación bancaria simulada enviada a {config.EMAIL_USUARIO}")

    elif accion == "leer":
        for compra in leer_correos_bancarios():
            print(compra)
