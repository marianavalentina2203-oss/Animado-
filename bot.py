"""
FinBot — Asistente financiero automatizado (Telegram + Correo + API de divisas)

MÓDULO 1 — DISPARADOR (TRIGGER): el bot de Telegram recibe los comandos.
Este archivo es el "orquestador": recibe el mensaje y lo pasa por cada módulo:

  [1] Telegram (entrada)  ->  [2] Procesador (texto -> JSON)  ->  [3] API de divisas
  ->  [4] Almacenamiento CSV  ->  [5] Reglas / condicionales  ->  [6] Correo + [1] Telegram (salida)
  [7] Reportes Excel  |  [6] Lectura de correos del banco (IMAP)

Para encenderlo:   python bot.py
"""

import asyncio
import html
import json
import logging
from functools import wraps

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

import config
from almacenamiento import borrar_ultima, gasto_mes_por_categoria, guardar_transaccion
from correo import enviar_correo, leer_correos_bancarios
from divisas import convertir
from procesador import detectar_categoria, interpretar_mensaje
from reglas import evaluar_gasto, porcentaje_usado
from reportes import generar_excel, resumen_html, resumen_texto

# Los mensajes de la terminal muestran qué módulo se está ejecutando (útil en la demo)
logging.basicConfig(format="%(asctime)s | %(message)s", level=logging.INFO, datefmt="%H:%M:%S")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("finbot")

AYUDA = f"""🤖 <b>FinBot — tu asistente financiero</b>

<b>Registrar movimientos</b>
/gasto 500 almuerzo   <i>(sin moneda = {config.MONEDA_ENTRADA})</i>
/gasto 20 dólares netflix
/gasto 300 bs farmacia
/ingreso 1500 USD salario
También puedes escribir solo: <code>800 uber</code>
<i>Todo se guarda convertido a {config.MONEDA_BASE}.</i>

<b>Consultar</b>
/resumen — balance y presupuesto del mes
/presupuesto — límites por categoría

<b>Automatizaciones</b>
/reporte — genera Excel y lo envía a tu correo
/correos — lee las notificaciones de compra del banco en tu Gmail

<b>Otros</b>
/borrar — elimina el último movimiento
/ayuda — muestra este mensaje"""


def solo_autorizados(funcion):
    """Si USUARIOS_PERMITIDOS tiene valores, bloquea a cualquier otra persona."""
    @wraps(funcion)
    async def envoltura(update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.effective_chat.id
        if config.USUARIOS_PERMITIDOS and chat_id not in config.USUARIOS_PERMITIDOS:
            log.warning(f"[1-TELEGRAM] Acceso denegado al chat {chat_id}")
            await update.message.reply_text("⛔ No estás autorizado para usar este bot.")
            return
        return await funcion(update, context)
    return envoltura


async def responder(update: Update, texto: str):
    await update.message.reply_text(texto, parse_mode=ParseMode.HTML)


# ----------------------------------------------------------------------------
# FLUJO PRINCIPAL: registrar una transacción pasando por todos los módulos
# ----------------------------------------------------------------------------
async def procesar_transaccion(update: Update, texto: str, tipo: str, origen: str = "telegram"):
    chat_id = update.effective_chat.id
    log.info(f"[1-TELEGRAM] Mensaje recibido de {chat_id}: /{tipo} {texto}")

    # [2] Procesar texto -> estructura de datos
    try:
        tx = interpretar_mensaje(texto, tipo, config.MONEDA_ENTRADA)
    except ValueError as e:
        log.info(f"[2-PROCESADOR] Mensaje inválido: {e}")
        await responder(update, f"❌ {html.escape(str(e))}")
        return
    log.info(f"[2-PROCESADOR] JSON generado: {json.dumps(tx, ensure_ascii=False)}")

    await registrar_y_evaluar(update, tx, origen)


async def registrar_y_evaluar(update: Update, tx: dict, origen: str):
    """Pasos [3] a [6] del flujo. Se usa tanto para Telegram como para correos del banco."""
    chat_id = update.effective_chat.id
    base = config.MONEDA_BASE

    # [3] API externa: conversión de moneda
    try:
        monto, tasa = await asyncio.to_thread(convertir, tx["monto_original"],
                                              tx["moneda_original"], base)
    except Exception as e:
        log.error(f"[3-DIVISAS] Error consultando la API: {e}")
        await responder(update, "⚠️ No pude consultar el tipo de cambio. Intenta de nuevo "
                                f"o registra el monto en {base}.")
        return
    tx.update({"monto": monto, "tasa": tasa, "moneda_base": base,
               "chat_id": chat_id, "origen": origen})
    if tasa != 1.0:
        log.info(f"[3-DIVISAS] {tx['monto_original']} {tx['moneda_original']} x {tasa} = {monto} {base}")
    else:
        log.info(f"[3-DIVISAS] Ya está en {base}, no se necesita conversión")

    # [4] Guardar en la base de datos (CSV)
    tx = guardar_transaccion(tx)
    log.info(f"[4-ALMACENAMIENTO] Guardada transacción #{tx['id']} en {config.ARCHIVO_TRANSACCIONES.name}")

    # [5] Reglas de negocio / condicionales
    presupuesto = config.PRESUPUESTOS.get(tx["categoria"], 0)
    gastado = gasto_mes_por_categoria(chat_id).get(tx["categoria"], 0.0)
    alertas = evaluar_gasto(tx, gastado, presupuesto, config.MONTO_GASTO_INUSUAL)
    log.info(f"[5-REGLAS] Categoría '{tx['categoria']}': {gastado}/{presupuesto} -> "
             f"{len(alertas)} alerta(s): {[a['titulo'] for a in alertas]}")

    # [1] Salida por Telegram: confirmación
    emoji = "💸" if tx["tipo"] == "gasto" else "💵"
    msg = [f"✅ <b>{tx['tipo'].capitalize()} registrado</b> (#{tx['id']})",
           f"{emoji} {monto:,.2f} {base}"]
    if tasa != 1.0:
        msg.append(f"💱 {tx['monto_original']:,.2f} {tx['moneda_original']} "
                   f"(tasa: 1 {base} = {1 / tasa:,.2f} {tx['moneda_original']})")
    msg.append(f"🏷 Categoría: {tx['categoria']}")
    msg.append(f"📝 {html.escape(str(tx['descripcion']))}")
    if tx["tipo"] == "gasto" and presupuesto:
        msg.append(f"📊 {tx['categoria']}: {gastado:,.2f}/{presupuesto:,.2f} "
                   f"({porcentaje_usado(gastado, presupuesto)}%)")
    await responder(update, "\n".join(msg))

    # [6] Salida: alertas por Telegram y correo según la regla
    for alerta in alertas:
        icono = "🚨" if alerta["nivel"] == "critica" else "⚠️"
        await responder(update, f"{icono} <b>{alerta['titulo']}</b>\n{html.escape(alerta['detalle'], quote=False)}")
        if alerta["enviar_correo"]:
            try:
                await asyncio.to_thread(
                    enviar_correo, f"🚨 Alerta FinBot: {alerta['titulo']}",
                    f"<p><b>{html.escape(alerta['titulo'], quote=False)}</b></p><p>{html.escape(alerta['detalle'], quote=False)}</p>"
                    f"<p>Fecha: {tx['fecha']}<br>Transacción #{tx['id']}</p>",
                )
                log.info(f"[6-CORREO] Alerta enviada a {config.EMAIL_DESTINO}")
                await responder(update, f"📧 Alerta enviada a tu correo")
            except Exception as e:
                log.error(f"[6-CORREO] No se pudo enviar la alerta: {e}")
                await responder(update, "⚠️ No pude enviar el correo de alerta (revisa la configuración).")


# ----------------------------------------------------------------------------
# Comandos de Telegram
# ----------------------------------------------------------------------------
@solo_autorizados
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    log.info(f"[1-TELEGRAM] /start de {update.effective_chat.id}")
    await responder(update, AYUDA + f"\n\n🆔 Tu chat_id es: <code>{update.effective_chat.id}</code>")


@solo_autorizados
async def cmd_ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await responder(update, AYUDA)


@solo_autorizados
async def cmd_gasto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await procesar_transaccion(update, " ".join(context.args), "gasto")


@solo_autorizados
async def cmd_ingreso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await procesar_transaccion(update, " ".join(context.args), "ingreso")


@solo_autorizados
async def texto_libre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Si escriben '12000 uber' sin comando, se interpreta como gasto."""
    await procesar_transaccion(update, update.message.text, "gasto")


@solo_autorizados
async def cmd_resumen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    log.info(f"[7-REPORTES] Resumen solicitado por {update.effective_chat.id}")
    await responder(update, resumen_texto(update.effective_chat.id, config.PRESUPUESTOS,
                                          config.MONEDA_BASE))


@solo_autorizados
async def cmd_presupuesto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lineas = [f"🎯 <b>Presupuesto mensual ({config.MONEDA_BASE})</b>"]
    lineas += [f"• {c}: {v:,.2f}" for c, v in config.PRESUPUESTOS.items()]
    lineas.append(f"\n🚨 Gasto inusual: ≥ {config.MONTO_GASTO_INUSUAL:,.2f}")
    lineas.append("<i>Para cambiarlos edita el archivo presupuestos.json</i>")
    await responder(update, "\n".join(lineas))


@solo_autorizados
async def cmd_reporte(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    log.info(f"[1-TELEGRAM] /reporte de {chat_id}")
    await responder(update, "⏳ Generando tu reporte...")

    ruta = generar_excel(chat_id, config.PRESUPUESTOS)
    log.info(f"[7-REPORTES] Excel generado: {ruta.name}")

    try:
        await asyncio.to_thread(
            enviar_correo, "📊 Tu reporte financiero mensual",
            resumen_html(chat_id, config.PRESUPUESTOS, config.MONEDA_BASE), ruta,
        )
        log.info(f"[6-CORREO] Reporte enviado a {config.EMAIL_DESTINO}")
        await responder(update, f"📧 Reporte enviado a <b>{html.escape(config.EMAIL_DESTINO)}</b>")
    except Exception as e:
        log.error(f"[6-CORREO] Error enviando el reporte: {e}")
        await responder(update, "⚠️ No pude enviar el correo. Te dejo el archivo aquí.")

    with open(ruta, "rb") as archivo:
        await update.message.reply_document(archivo, filename=ruta.name)


@solo_autorizados
async def cmd_correos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lee las notificaciones del banco en Gmail y registra cada compra como gasto."""
    log.info(f"[1-TELEGRAM] /correos de {update.effective_chat.id}")
    await responder(update, f"📬 Revisando tu correo (asunto con '{config.FILTRO_ASUNTO_BANCO}')...")
    try:
        compras = await asyncio.to_thread(leer_correos_bancarios)
    except Exception as e:
        log.error(f"[6-CORREO-IMAP] Error leyendo correos: {e}")
        await responder(update, "⚠️ No pude leer tu correo. Revisa que IMAP esté activado en Gmail.")
        return

    log.info(f"[6-CORREO-IMAP] {len(compras)} compra(s) nueva(s) encontrada(s)")
    if not compras:
        await responder(update, "📭 No hay notificaciones de compra nuevas.")
        return

    await responder(update, f"🏦 Encontré {len(compras)} compra(s) nueva(s). Registrando...")
    for compra in compras:
        tx = {
            "tipo": "gasto",
            "monto_original": compra["monto"],
            "moneda_original": compra["moneda"] or config.MONEDA_ENTRADA,
            "descripcion": f"{compra['comercio']} (correo banco)",
            "categoria": detectar_categoria(compra["comercio"]),
        }
        log.info(f"[2-PROCESADOR] Correo convertido a JSON: {json.dumps(tx, ensure_ascii=False)}")
        await registrar_y_evaluar(update, tx, origen="correo")


@solo_autorizados
async def cmd_borrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    borrada = borrar_ultima(update.effective_chat.id)
    if borrada is None:
        await responder(update, "No tienes movimientos para borrar.")
        return
    log.info(f"[4-ALMACENAMIENTO] Borrada transacción #{borrada['id']}")
    await responder(update, f"🗑 Borré el movimiento #{borrada['id']}: "
                            f"{borrada['monto']:,.2f} {borrada['moneda_base']} — "
                            f"{html.escape(str(borrada['descripcion']))}")


async def manejar_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.error("Error inesperado", exc_info=context.error)
    if isinstance(update, Update) and update.message:
        await update.message.reply_text("😵 Ocurrió un error inesperado. Revisa la terminal.")


def main():
    faltantes = config.validar_configuracion()
    if faltantes:
        print("\n❌ Falta configurar en el archivo .env:", ", ".join(faltantes))
        print("   Revisa el paso 7 de la guía PASO_A_PASO.md (y guarda el archivo con Ctrl + S).\n")
        return

    app = Application.builder().token(config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("ayuda", cmd_ayuda))
    app.add_handler(CommandHandler("gasto", cmd_gasto))
    app.add_handler(CommandHandler("ingreso", cmd_ingreso))
    app.add_handler(CommandHandler("resumen", cmd_resumen))
    app.add_handler(CommandHandler("presupuesto", cmd_presupuesto))
    app.add_handler(CommandHandler("reporte", cmd_reporte))
    app.add_handler(CommandHandler("correos", cmd_correos))
    app.add_handler(CommandHandler("borrar", cmd_borrar))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, texto_libre))
    app.add_error_handler(manejar_error)

    print("\n✅ FinBot está encendido. Escríbele a tu bot en Telegram.")
    print("   (Para apagarlo presiona Ctrl + C)\n")
    app.run_polling()


if __name__ == "__main__":
    main()
