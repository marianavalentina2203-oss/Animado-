# 🎤 Guion para la demostración en vivo (unos 10 minutos)

## Antes de presentar (checklist)

- [ ] Computador conectado a internet y cargado.
- [ ] VS Code abierto con la carpeta del proyecto y **dos terminales** con el entorno activo (`venv`).
- [ ] Borra `datos/transacciones.csv` y `datos/correos_procesados.txt` para empezar la demo limpia.
- [ ] Telegram abierto en el celular **y** en el computador (Telegram Desktop o web.telegram.org) para proyectarlo.
- [ ] Gmail abierto en el navegador.
- [ ] Ensaya **al menos 2 veces** la demo completa el día anterior.
- [ ] Ten listo un correo de banco simulado (o el comando `python correo.py banco 1250 FARMATODO`).
- [ ] **Plan B:** capturas de pantalla o un video corto de la demo por si falla el internet.

> 💡 Ajusta `presupuestos.json` para que la demo dispare las alertas con pocos gastos.
> Por ejemplo (en dólares): `"entretenimiento": 20` y `MONTO_GASTO_INUSUAL=100`.

---

## 1. Introducción (1 min)

> "Mi proyecto se llama **FinBot**. Es un asistente financiero que resuelve un problema real: la mayoría de las personas no controla sus gastos porque registrarlos es tedioso. FinBot permite registrar un gasto en 3 segundos desde Telegram, convierte monedas automáticamente, controla el presupuesto, detecta gastos inusuales (como haría un banco para prevenir fraude), lee las notificaciones de compra del banco desde el correo y envía reportes en Excel por email."

Muestra el **diagrama de flujo** del README.

## 2. Arquitectura: los 7 módulos (2 min)

Explica la tabla de módulos del README. Frases clave:

1. **Telegram (trigger y salida):** "El flujo se dispara cuando el usuario envía un comando. Uso la Bot API de Telegram con la librería python-telegram-bot."
2. **Procesador:** "Transforma el texto libre en una estructura JSON. Entiende formatos latinos como 25.000 o 25k y clasifica la categoría con palabras clave."
3. **API de divisas:** "Si el gasto está en otra moneda, consulto una API REST pública, leo la respuesta JSON y convierto. Guardo las tasas en caché una hora para no llamar a la API en cada mensaje."
4. **Almacenamiento:** "Cada transacción se guarda como fila en un CSV. Con pandas agrupo por categoría y mes."
5. **Reglas (condicionales):** "Aquí está la lógica de negocio: si el gasto supera un umbral, es inusual (alerta crítica); si la categoría llega al 100 % del presupuesto, alerta crítica por correo; si llega al 80 %, solo advertencia por Telegram."
6. **Correo:** "Envío por SMTP con SSL y leo por IMAP. Uso contraseña de aplicación y el archivo `.env` para no exponer credenciales en el código."
7. **Reportes:** "Genera un Excel con dos hojas, Resumen y Transacciones, y lo envía como adjunto."

## 3. Demo en vivo (5 min)

Enciende el bot: `python bot.py`. **Deja la terminal visible**, porque cada paso imprime qué módulo se ejecuta (`[1-TELEGRAM]`, `[2-PROCESADOR]`...). Eso muestra el flujo funcionando.

| # | Escribe en Telegram | Qué señalar |
|---|---------------------|-------------|
| 1 | `/start` | Menú del bot. |
| 2 | `/gasto 500 almuerzo` | En la terminal se ve el **JSON generado** (500 VES, `comida`) y el módulo 3: **la API de divisas lo convierte a dólares**. |
| 3 | `/gasto 20 dólares netflix` | Ya está en dólares, no convierte. Se dispara la **alerta de presupuesto** y llega un **correo** (muéstralo en Gmail). |
| 4 | `gasté 800 bs en ridery` | Texto libre: entiende "bs" y la categoría transporte. |
| 5 | `/ingreso 1500 USD salario` | Ingreso. |
| 6 | `/gasto 150 dólares televisor` | Regla de **gasto inusual**: alerta crítica + correo. |
| 7 | (correo del banco) + `/correos` | **Lectura de correo por IMAP:** el bot lee la notificación del banco y registra la compra sola. |
| 8 | `/resumen` | Barras de presupuesto 🟢🟡🔴. |
| 9 | `/reporte` | Llega el **correo con el Excel adjunto**: ábrelo y muestra las dos hojas. |
| 10 | Abre `datos/transacciones.csv` | La "base de datos" con todas las transacciones. |

Error controlado (opcional): `/gasto hola`. El bot responde que no encontró el monto, lo que demuestra **validación de datos**.

## 4. Cierre (1 min)

> "En resumen, el flujo integra 4 servicios (Telegram, una API de divisas, SMTP e IMAP de Gmail), usa estructuras JSON, filtros y condicionales, y resuelve una necesidad real de finanzas personales. Como mejoras futuras se podría conectar a una base de datos en la nube, añadir gráficos o leer extractos en PDF."

---

## ❓ Preguntas que te pueden hacer

- **¿Por qué Python y no n8n/Make?** "Porque me da control total sobre la lógica y el procesamiento de datos con pandas. Cada archivo equivale a un nodo de un flujo de n8n."
- **¿Dónde están las credenciales?** "En el archivo `.env`, que no se sube a GitHub (`.gitignore`). Gmail usa una contraseña de aplicación, no la contraseña real."
- **¿Qué pasa si la API de divisas falla?** "El error se captura y el bot avisa al usuario sin caerse. No se guarda un dato incorrecto."
- **¿Cómo evitas registrar dos veces el mismo correo del banco?** "Guardo el `Message-ID` de cada correo procesado en `datos/correos_procesados.txt`."
- **¿Por qué guardas en dólares?** "Porque el bolívar cambia de valor muy rápido. Registro en la moneda en que pagué, pero guardo en dólares para que los presupuestos y reportes sean comparables de un mes a otro. También guardo el monto original y la tasa usada."
- **¿Cómo se clasifica la categoría?** "Con un diccionario de palabras clave por categoría. Se normaliza el texto (minúsculas, sin tildes) y se busca coincidencia."
- **¿Es seguro?** "Se puede restringir a chat_ids autorizados con `USUARIOS_PERMITIDOS`."
- **¿Qué es polling?** "El bot le pregunta a Telegram cada poco tiempo si hay mensajes nuevos. Así no necesito un servidor público."
