import csv
import html
import math
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import requests
import telebot

# ==========================================
# CONFIGURACIÓN: RELLENAR SOLO ESTAS 3 LÍNEAS
# (Cuando estén rellenas, NO compartir este archivo con nadie)
# ==========================================
TELEGRAM_TOKEN = "PEGAR_AQUI_EL_TOKEN_DE_BOTFATHER"
EMAIL_ORIGEN = "PEGAR_AQUI_EL_CORREO@gmail.com"
EMAIL_PASSWORD = "PEGAR_AQUI_LAS_16_LETRAS"  # Contraseña de APLICACIÓN de Google, NO la normal

EMAIL_PASSWORD = EMAIL_PASSWORD.replace(" ", "")  # Google la muestra con espacios; se quitan
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# El CSV se guarda siempre junto a este archivo, sin importar desde dónde se ejecute
ARCHIVO_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registro_cotizaciones.csv")

UMBRAL_VIP_USD = 1000
DESCUENTO_VIP = 0.15
DESCUENTO_ESTANDAR = 0.05

faltantes = [n for n, v in [("TELEGRAM_TOKEN", TELEGRAM_TOKEN), ("EMAIL_ORIGEN", EMAIL_ORIGEN),
                            ("EMAIL_PASSWORD", EMAIL_PASSWORD)] if not v or "PEGAR_AQUI" in v]
if faltantes:
    raise SystemExit(f"Falta rellenar al inicio del archivo: {', '.join(faltantes)}")

bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="HTML")


# ==========================================
# MÓDULO 1: DISPARADOR / TRIGGER (Telegram)
# ==========================================
@bot.message_handler(commands=['start', 'ayuda'])
def enviar_bienvenida(message):
    instrucciones = (
        "🤖 <b>Sistema Automatizado de Cotizaciones</b>\n\n"
        "Para procesar una solicitud, envía el comando /cotizar seguido de los datos separados por comas:\n"
        "<code>/cotizar Nombre, correo@cliente.com, Presupuesto_USD</code>\n\n"
        "<b>Ejemplo:</b>\n"
        "<code>/cotizar Carlos Perez, carlos@empresa.com, 1500</code>"
    )
    bot.reply_to(message, instrucciones)


@bot.message_handler(commands=['cotizar'])
def iniciar_flujo(message):
    try:
        # Quita el comando (también "/cotizar@NombreDelBot", que es como llega en grupos)
        partes_comando = message.text.split(maxsplit=1)
        datos_crudos = partes_comando[1] if len(partes_comando) > 1 else ""
        partes = [p.strip() for p in datos_crudos.split(',')]

        # Filtro de validación: 3 datos, nombre no vacío y correo con formato básico
        if len(partes) != 3 or not partes[0] or not correo_valido(partes[1]):
            bot.reply_to(message, "⚠️ Formato incorrecto. Usa:\n"
                                  "<code>/cotizar Nombre, correo@dominio.com, Monto</code>\n"
                                  "(El monto sin comas, ej. 1500)")
            return

        nombre_cliente = partes[0]
        correo_cliente = partes[1]
        monto_usd = float(partes[2])
        if not math.isfinite(monto_usd) or monto_usd <= 0:
            raise ValueError("monto no positivo")

        bot.reply_to(message, "⏳ Procesando solicitud a través del flujo de automatización...")

        # Ejecución secuencial de los módulos del workflow
        tasa_eur = modulo_consulta_api()
        datos_procesados = modulo_logica_y_transformacion(nombre_cliente, correo_cliente, monto_usd, tasa_eur)
        modulo_almacenamiento(datos_procesados)
        correo_ok, estado_correo = modulo_envio_correo(datos_procesados)
        modulo_salida_telegram(message.chat.id, datos_procesados, correo_ok, estado_correo)

    except ValueError:
        bot.reply_to(message, "❌ Error: El presupuesto debe ser un número mayor que 0 (ej. 1500).")
    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        bot.reply_to(message, f"❌ Error crítico en el flujo: {html.escape(str(e))}")


def correo_valido(correo):
    """Validación simple: algo@algo.algo, sin espacios."""
    if " " in correo or correo.count("@") != 1:
        return False
    usuario, dominio = correo.split("@")
    return bool(usuario) and "." in dominio and not dominio.startswith(".") and not dominio.endswith(".")


# ==========================================
# MÓDULO 2: EXTRACCIÓN DE DATOS (API Externa)
# ==========================================
def modulo_consulta_api():
    """Consulta la tasa de cambio actual de USD a EUR desde una API pública en formato JSON."""
    url = "https://open.er-api.com/v6/latest/USD"
    respuesta = requests.get(url, timeout=10)
    respuesta.raise_for_status()
    datos_json = respuesta.json()
    if datos_json.get("result") != "success":
        raise RuntimeError("La API de tasas de cambio no respondió correctamente")
    return datos_json["rates"]["EUR"]


# ==========================================
# MÓDULO 3: TRANSFORMACIÓN Y LÓGICA CONDICIONAL
# ==========================================
def modulo_logica_y_transformacion(nombre, correo, monto_usd, tasa_eur):
    """Calcula conversiones, aplica reglas de negocio y estructura un diccionario (JSON)."""
    # Lógica condicional para clasificar al cliente y asignar descuento
    if monto_usd >= UMBRAL_VIP_USD:
        categoria = "Cliente VIP"
        descuento = DESCUENTO_VIP
    else:
        categoria = "Cliente Estándar"
        descuento = DESCUENTO_ESTANDAR

    total_final_usd = round(monto_usd * (1 - descuento), 2)

    # Estructura de datos limpia para los siguientes nodos
    return {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nombre": nombre,
        "correo": correo,
        "monto_original_usd": round(monto_usd, 2),
        "monto_euros": round(monto_usd * tasa_eur, 2),
        "tasa_usd_eur": tasa_eur,
        "categoria": categoria,
        "descuento_aplicado": f"{round(descuento * 100)}%",
        "total_final_usd": total_final_usd,
        "total_final_eur": round(total_final_usd * tasa_eur, 2),
    }


# ==========================================
# MÓDULO 4: ALMACENAMIENTO (Persistencia en CSV)
# ==========================================
COLUMNAS_CSV = ["fecha", "nombre", "correo", "monto_original_usd", "monto_euros", "tasa_usd_eur",
                "categoria", "descuento_aplicado", "total_final_usd", "total_final_eur"]


def modulo_almacenamiento(datos):
    """Guarda el registro procesado en un archivo CSV local."""
    archivo_existe = os.path.isfile(ARCHIVO_DB)

    # utf-8-sig para que Excel muestre bien las tildes (Estándar, Pérez)
    with open(ARCHIVO_DB, mode='a', newline='', encoding='utf-8-sig') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_CSV)
        if not archivo_existe:
            escritor.writeheader()
        escritor.writerow(datos)


# ==========================================
# MÓDULO 5: CORREO ELECTRÓNICO (Salida SMTP)
# ==========================================
def modulo_envio_correo(datos):
    """Envía un correo HTML con la cotización al cliente. Devuelve (exito, mensaje)."""
    nombre = html.escape(datos['nombre'])

    msg = MIMEMultipart()
    msg['From'] = EMAIL_ORIGEN
    msg['To'] = datos['correo']
    msg['Subject'] = f"Propuesta Comercial Personalizada - {datos['nombre']}"

    cuerpo_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h2>Hola, {nombre}</h2>
        <p>Gracias por solicitar una cotización con nosotros. De acuerdo con tu presupuesto, te hemos asignado el nivel: <strong>{datos['categoria']}</strong>.</p>
        <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse;">
          <tr style="background-color: #f2f2f2;">
            <th>Concepto</th>
            <th>Detalle</th>
          </tr>
          <tr>
            <td>Presupuesto Base</td>
            <td>${datos['monto_original_usd']:,.2f} USD (€{datos['monto_euros']:,.2f} EUR)</td>
          </tr>
          <tr>
            <td>Descuento Aplicado</td>
            <td>{datos['descuento_aplicado']}</td>
          </tr>
          <tr>
            <td><strong>Total Final</strong></td>
            <td><strong>${datos['total_final_usd']:,.2f} USD (€{datos['total_final_eur']:,.2f} EUR)</strong></td>
          </tr>
        </table>
        <p style="font-size: 12px; color: #777;">Tasa aplicada: 1 USD = {datos['tasa_usd_eur']} EUR</p>
        <p>Quedamos a tu entera disposición para iniciar el proyecto.</p>
      </body>
    </html>
    """
    msg.attach(MIMEText(cuerpo_html, 'html', 'utf-8'))

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=20) as servidor:
            servidor.starttls()  # cifrado TLS
            servidor.login(EMAIL_ORIGEN, EMAIL_PASSWORD)
            servidor.send_message(msg)
        return True, "✅ Enviado con éxito"
    except smtplib.SMTPAuthenticationError:
        print("[ERROR SMTP] Gmail rechazó el usuario/contraseña. "
              "Hay que usar una CONTRASEÑA DE APLICACIÓN (16 letras), no la contraseña normal.")
        return False, "⚠️ Gmail rechazó el inicio de sesión (revisar contraseña de aplicación)"
    except Exception as e:
        print(f"[ERROR SMTP] {type(e).__name__}: {e}")
        return False, f"⚠️ Error al enviar correo: {type(e).__name__}"


# ==========================================
# MÓDULO 6: SALIDA Y CONFIRMACIÓN (Telegram)
# ==========================================
def modulo_salida_telegram(chat_id, datos, correo_ok, estado_correo):
    """Envía el resumen operativo final al usuario en Telegram."""
    titulo = ("✅ <b>Flujo Completado Exitosamente</b>" if correo_ok
              else "⚠️ <b>Flujo completado con advertencias</b>")
    resumen = (
        f"{titulo}\n\n"
        f"👤 <b>Cliente:</b> {html.escape(datos['nombre'])}\n"
        f"🏷️ <b>Categoría:</b> {datos['categoria']} ({datos['descuento_aplicado']} dto.)\n"
        f"💵 <b>Total Final:</b> ${datos['total_final_usd']:,.2f} USD (€{datos['total_final_eur']:,.2f} EUR)\n"
        f"💾 <b>Base de Datos:</b> Guardado en <code>{os.path.basename(ARCHIVO_DB)}</code>\n"
        f"📧 <b>Estado Correo:</b> {html.escape(estado_correo)}"
    )
    bot.send_message(chat_id, resumen)


# Iniciar escucha del Bot
if __name__ == "__main__":
    print("🚀 Bot de automatización en línea. Esperando comandos en Telegram...")
    bot.infinity_polling()
