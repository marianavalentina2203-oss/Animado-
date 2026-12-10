"""Prueba rápida del correo, SIN Telegram. Ejecutar antes de la presentación:
    python probar_correo.py
Si dice "OK", el Módulo 5 va a funcionar en la demo.
"""
import os
import smtplib
from email.mime.text import MIMEText

from dotenv import load_dotenv

load_dotenv()
EMAIL_ORIGEN = os.getenv("EMAIL_ORIGEN")
EMAIL_PASSWORD = (os.getenv("EMAIL_PASSWORD") or "").replace(" ", "")

if not EMAIL_ORIGEN or not EMAIL_PASSWORD:
    raise SystemExit("Faltan EMAIL_ORIGEN o EMAIL_PASSWORD en el archivo .env")
if len(EMAIL_PASSWORD) != 16:
    print(f"OJO: la contraseña tiene {len(EMAIL_PASSWORD)} caracteres. "
          "Una contraseña de aplicación de Google tiene exactamente 16 letras.")

msg = MIMEText("Si lees esto, el SMTP funciona. ✅", "plain", "utf-8")
msg["From"] = EMAIL_ORIGEN
msg["To"] = EMAIL_ORIGEN
msg["Subject"] = "Prueba SMTP - Proyecto de automatización"

try:
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as servidor:
        servidor.starttls()
        servidor.login(EMAIL_ORIGEN, EMAIL_PASSWORD)
        servidor.send_message(msg)
    print(f"OK: correo de prueba enviado a {EMAIL_ORIGEN}. Revisa la bandeja (o Spam).")
except smtplib.SMTPAuthenticationError as e:
    print("FALLO DE LOGIN: Gmail no acepta esa contraseña para SMTP.")
    print("Solución: activar la verificación en 2 pasos y crear una contraseña de aplicación en")
    print("https://myaccount.google.com/apppasswords , luego pegarla en EMAIL_PASSWORD del .env")
    print("Detalle técnico:", e)
except Exception as e:
    print(f"Otro error ({type(e).__name__}): {e}")
