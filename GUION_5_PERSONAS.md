# 🎤 FinBot: guion de exposición (versión corta)

**Duración:** unos 12 minutos y luego preguntas.
**Formato:** cada persona explica su parte y la muestra funcionando en vivo.
**Las láminas** dicen arriba quién presenta y abajo, en la franja amarilla **EN VIVO**, qué hay que escribir.

| Quién | Tema | Láminas | En vivo | Tiempo |
|---|---|---|---|---|
| **1 · Andrea Rinaldi** | Problema, requisitos y flujo | 1 a 4 | `python bot.py` · `/start` | 2,5 min |
| **2 · Sofía Márquez** | Telegram y procesador | 5 y 6 | `/gasto 500 almuerzo` · `800 bs ridery` · `/gasto hola` | 2,5 min |
| **3 · Mariana Parada** | API de divisas y datos | 7 y 8 | `/gasto 300 bs farmacia` · abrir el CSV | 2 min |
| **4 · Oriana de Lima** | Reglas y alertas por correo | 9 y 10 | `/gasto 18 dólares cine` · `/gasto 150 dólares televisor` · Gmail | 2,5 min |
| **5 · Ana Sofía Misle** | Banco, reportes y cierre | 11 a 14 | correo del banco · `/correos` · `/resumen` · `/reporte` | 2,5 min |

**Una sola persona maneja el computador** (el "operador") y escribe lo que cada expositor va pidiendo.

## ✅ Antes de presentar

- En `presupuestos.json`, poner `"entretenimiento": 20`.
- Con el bot apagado, borrar lo que hay **dentro** de la carpeta `datos`.
- Tener abiertos: VS Code con **dos terminales**, Telegram Desktop y Gmail.
- Comparar la tasa que da el bot con la del BCV del día.
- Ensayar 2 veces y tener capturas de pantalla como plan B.

---

## 🟦 Andrea Rinaldi: problema, requisitos y flujo (láminas 1 a 4)

> **[Lámina 1]** "Buenos días. Somos Andrea Rinaldi, Sofía Márquez, Mariana Parada, Oriana de Lima y Ana Sofía Misle y les presentamos **FinBot**, un asistente financiero automatizado en Telegram.
>
> **[Lámina 2]** En Venezuela pagamos en bolívares y en dólares, y el bolívar cambia de valor constantemente. Llevar el control es tedioso, y por eso casi nadie lo hace. Nuestro objetivo: **registrar un gasto en 3 segundos y que el sistema haga todo lo demás**.
>
> **[Lámina 3]** Cumplimos los tres requisitos: **7 módulos** (el mínimo era 5), un **bot de Telegram** y un módulo de **correo** que envía y lee.
>
> **[Lámina 4]** Así funciona el flujo: el mensaje entra por **Telegram**, el **procesador** lo convierte en datos, la **API** convierte la moneda, se **guarda**, las **reglas** deciden si hay alerta y sale la respuesta por Telegram y por **correo**. Vamos a encenderlo."

**EN VIVO:** `python bot.py` en la terminal y `/start` en Telegram.

---

## 🟩 Sofía Márquez: Telegram y procesador (láminas 5 y 6)

> **[Lámina 5]** "El bot se crea con **BotFather**, que nos da un **token** secreto. Usamos la librería **python-telegram-bot**, que le pregunta a Telegram si hay mensajes nuevos (eso se llama *polling*). El archivo `bot.py` es el **orquestador**: pasa cada mensaje por los módulos en orden."

**EN VIVO:** `/gasto 500 almuerzo`

> **[Lámina 6]** "Miren la terminal: el **procesador** convirtió el texto en un **JSON** con el monto, la moneda (sin moneda asume bolívares) y la **categoría**, que detecta con palabras clave. También funciona sin comando."

**EN VIVO:** `800 bs ridery` (sale *transporte*) y `/gasto hola`

> "Si falta el monto, el bot no se cae: **valida** el dato y explica cómo escribirlo."

---

## 🟨 Mariana Parada: API de divisas y datos (láminas 7 y 8)

> **[Lámina 7]** "Para convertir, el bot hace una **petición HTTP** a la API pública **open.er-api.com**, que responde un **JSON** con las tasas del día. Por ejemplo: 500 Bs ÷ 938,97 = 0,53 USD. Guardamos la tasa en caché una hora y, si la API falla, el bot avisa sin guardar datos malos. Guardamos todo en dólares porque así los meses se pueden comparar."

**EN VIVO:** `/gasto 300 bs farmacia`

> **[Lámina 8]** "Cada movimiento se guarda en `transacciones.csv`, con 12 datos: entre ellos el monto original, la tasa y el monto en dólares, así que cada cifra se puede **auditar**. Con **pandas** filtramos por mes y sumamos por categoría."

**EN VIVO:** abrir `datos/transacciones.csv` en VS Code.

---

## 🟧 Oriana de Lima: reglas y alertas por correo (láminas 9 y 10)

> **[Lámina 9]** "Después de guardar, el sistema evalúa **tres condiciones**: un gasto de **100 USD o más** es inusual; si una categoría llega al **100 %** del presupuesto, es alerta crítica (las dos van por Telegram y correo); y si llega al **80 %**, es una advertencia solo por Telegram."

**EN VIVO:** `/gasto 18 dólares cine` (90 %: sale la advertencia)

> "Ahora una compra grande."

**EN VIVO:** `/gasto 150 dólares televisor` (se activan **dos reglas a la vez**: gasto inusual y presupuesto de *otros* excedido)

> **[Lámina 10]** "Las alertas críticas se envían por **SMTP** de Gmail con conexión cifrada. Usamos una **contraseña de aplicación** y guardamos las claves en el archivo **`.env`**, fuera del código."

**EN VIVO:** abrir Gmail y mostrar el correo "Gasto inusual detectado".

---

## 🟥 Ana Sofía Misle: banco, reportes y cierre (láminas 11 a 14)

> **[Lámina 11]** "FinBot también **lee** el correo. Cuando llega una notificación del banco, entra a Gmail por **IMAP**, busca el asunto 'Compra', saca el monto y el comercio con **expresiones regulares** y lo registra por el mismo flujo. Guarda el identificador de cada correo para no registrarlo dos veces."

**EN VIVO:** en la **segunda terminal** `python correo.py banco 1250 FARMATODO`, esperar 10 segundos y escribir `/correos`.

> **[Lámina 12]** "Con `/resumen` vemos el balance del mes y cada categoría en verde, amarillo o rojo. Con `/reporte` el sistema genera un **Excel** y lo envía por correo y por Telegram."

**EN VIVO:** `/resumen`, luego `/reporte`, y abrir el Excel del correo.

> **[Lámina 13]** "En resumen: **7 módulos** y **4 servicios integrados** que resuelven una necesidad real, que es controlar las finanzas en dos monedas sin esfuerzo. A futuro se podría usar la tasa del BCV, tener el bot siempre encendido en la nube, enviar el reporte automático y agregar gráficos.
>
> **[Lámina 14]** ¡Muchas gracias! ¿Preguntas?"

---

## ❓ Preguntas probables

| Pregunta | Responde | Respuesta corta |
|---|---|---|
| ¿Por qué Python y no n8n? | Andrea | Control total de la lógica y de los datos con pandas; cada archivo equivale a un nodo. |
| ¿Cómo detecta la categoría? | Sofía | Con palabras clave, después de pasar el texto a minúsculas y quitar tildes. |
| ¿De dónde sale la tasa? | Mariana | De la API open.er-api.com, actualizada a diario. A futuro, la del BCV. |
| ¿Y si la API falla? | Mariana | El error se captura: el bot avisa y no guarda nada incorrecto. |
| ¿Es seguro? | Oriana | Las claves están en `.env`, fuera de GitHub, y se usa una contraseña de aplicación. |
| ¿SMTP o IMAP? | Oriana / Ana Sofía | SMTP es para **enviar** y IMAP para **leer**. Usamos los dos. |
| ¿Y si se apaga el computador? | Andrea | El bot deja de responder, pero no se pierden datos. En producción iría en la nube. |

## 🆘 Si algo falla

- **El bot no responde:** volver a escribir `python bot.py`.
- **No llega el correo:** revisar Spam y seguir con la exposición.
- **Falla el internet:** mostrar las capturas de pantalla y explicar igual.
