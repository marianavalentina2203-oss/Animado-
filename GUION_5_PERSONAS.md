# 🎤 FinBot: guion de exposición para 5 personas

**Duración total:** unos 18 minutos de exposición y 5 de preguntas.
**Formato:** cada persona explica una parte del flujo **y la muestra funcionando en vivo**. Así el profesor ve el sistema completo de principio a fin y entiende cada módulo.

Cambia "Persona 1, 2, 3…" por los nombres de tu equipo.

---

## 📋 Reparto de roles

| Persona | Tema | Módulos que explica | Láminas | Qué muestra en vivo | Tiempo |
|---|---|---|---|---|---|
| **1** | El problema, el objetivo y la arquitectura general | Visión general del flujo | 1 a 5 | Enciende el bot y escribe `/start` | 3 min |
| **2** | Cómo entra y se entiende la información | 1. Telegram · 2. Procesador | 6 y 7 | Registra gastos y muestra el JSON | 3,5 min |
| **3** | La conversión de moneda y la base de datos | 3. API de divisas · 4. Almacenamiento | 8 y 9 | Conversión Bs → USD y el archivo CSV | 3,5 min |
| **4** | Las reglas inteligentes y las alertas por correo | 5. Reglas · 6a. Envío de correo | 10 y 11 | Dispara alertas y muestra el correo en Gmail | 4 min |
| **5** | Lectura del banco, reportes y cierre | 6b. Lectura de correo · 7. Reportes | 12 a 16 | `/correos`, `/resumen`, `/reporte` con Excel | 4 min |

> 🖥️ **Las láminas** están en la presentación de FinBot. Cada lámina dice arriba qué persona la presenta, y abajo, en la franja amarilla **EN VIVO**, qué hay que escribir en ese momento. Las notas del presentador de cada lámina traen un resumen de lo que hay que decir.

### 🎮 Quién maneja el computador

Para que la demo sea fluida, **una sola persona maneja el teclado durante toda la exposición** (el "operador", que puede ser la persona 5 o quien se sienta más segura). Cuando le toca a cada expositor, dice en voz alta lo que hay que escribir y el operador lo escribe.

Lo ideal es usar **dos pantallas**: el proyector con las láminas y otra ventana para la demo. Si solo hay una, cambien entre las láminas y la demo con **Alt + Tab**. Durante la demo deben verse **al mismo tiempo**:
- **Telegram Desktop** (o web.telegram.org), a un lado;
- **VS Code con la terminal abierta**, al otro lado, porque ahí se ve cómo pasa cada mensaje por los módulos `[1-TELEGRAM]`, `[2-PROCESADOR]`, etc.;
- **Gmail** en otra pestaña del navegador, listo para mostrarlo.

---

## ✅ Preparación (el día antes y 15 minutos antes)

**El día antes**
- [ ] Ensayen la exposición completa **al menos 2 veces**, con el bot encendido de verdad.
- [ ] En `presupuestos.json`, cambien `"entretenimiento": 80` por **`"entretenimiento": 20`**. Así las alertas de presupuesto se disparan con pocos gastos durante la demo.
- [ ] Verifiquen que en el `.env` esté `MONTO_GASTO_INUSUAL=100`.
- [ ] Revisen la tasa que da el bot. En sus pruebas dio **1 USD = 938,97 Bs**. Compárenla con la del BCV de ese día para saber qué responder si el profesor pregunta.
- [ ] Tomen **capturas de pantalla** de cada paso de la demo, como plan B si falla el internet.

**15 minutos antes de empezar**
- [ ] Con el bot apagado, **borren los archivos dentro de la carpeta `datos`** (`transacciones.csv`, `correos_procesados.txt` y los Excel). Así la demo empieza limpia. No borren la carpeta.
- [ ] Abran VS Code con la carpeta FinBot y **dos terminales**. Todavía **no** enciendan el bot: lo enciende la persona 1 en vivo.
- [ ] Tengan Telegram Desktop abierto en el chat del bot, y Gmail abierto.
- [ ] Revisen que el computador tenga internet y esté cargado.
- [ ] Ajusten el tamaño de letra de la terminal y de Telegram para que se lea desde el fondo del salón (en VS Code: **Ctrl + +**).

---

# 🟦 PERSONA 1: El problema, el objetivo y la arquitectura (3 min)

**Objetivo de esta parte:** que el profesor entienda **qué problema real resolvemos** y **cómo cumplimos los requisitos**.
**Láminas:** 1 (portada), 2 (el problema), 3 (el objetivo), 4 (los requisitos) y 5 (el flujo).

> "Buenos días, profesor y compañeros. Somos [nombres del equipo] y les vamos a presentar **FinBot, un asistente financiero automatizado**.
>
> Empecemos por el problema. En Venezuela manejamos dos monedas todos los días: pagamos en bolívares y en dólares, y el bolívar cambia de valor constantemente. Por eso es muy difícil saber cuánto gastamos realmente en el mes. La mayoría de las personas no lleva un control porque anotar cada gasto en un cuaderno o en Excel es tedioso, y cuando revisan su cuenta ya se pasaron del presupuesto.
>
> **El objetivo de FinBot** es que registrar un gasto tome tres segundos desde el celular, y que el sistema haga todo lo demás de forma automática: entender el mensaje, convertir los bolívares a dólares con la tasa del día, guardar el registro, vigilar el presupuesto, avisar si hay un gasto sospechoso, leer las notificaciones del banco y enviar reportes por correo.
>
> Lo construimos en **Python**, con un flujo de **siete módulos conectados**. [Pasa a la **lámina 5** y señala el diagrama.] El flujo empieza cuando el usuario escribe en **Telegram**, que es el disparador. El mensaje pasa por un **procesador** que lo convierte en datos estructurados, luego por una **API externa de divisas**, se **guarda** en una base de datos, pasa por un módulo de **reglas condicionales** y termina en las **salidas**: la respuesta en Telegram y los **correos electrónicos**. Además tenemos un módulo que **lee correos del banco** y otro que genera **reportes en Excel**.
>
> Con esto cumplimos los tres requisitos del proyecto: tenemos **más de cinco módulos funcionales**, un **bot de Telegram** como entrada y salida, y un **módulo de correo** que envía y también lee correos.
>
> Para que vean que funciona, vamos a encenderlo ahora mismo."

**[ACCIÓN]** El operador escribe en la terminal:
```
python bot.py
```
Aparece `✅ FinBot está encendido`. Luego escribe `/start` en Telegram y se ve el menú del bot.

> "Ahí está: el bot está encendido y nos responde con su menú. Ahora [Persona 2] les va a explicar cómo el bot recibe y entiende lo que escribimos."

---

# 🟩 PERSONA 2: Telegram y el procesador (3,5 min)

**Objetivo:** explicar el **disparador** y cómo el texto se convierte en una **estructura JSON**.
**Láminas:** 6 (Telegram) y 7 (el procesador). Durante la demo: Telegram y la terminal. Si da tiempo, abre `procesador.py` un momento.

> "Gracias. Yo les voy a explicar los dos primeros módulos.
>
> **Módulo 1: Telegram.** Creamos el bot con **BotFather**, que es el servicio oficial de Telegram para crear bots y nos da un **token**, una clave secreta que le permite a nuestro programa controlar el bot. El programa usa la librería **python-telegram-bot** y trabaja con la técnica de **polling**: le pregunta a Telegram constantemente si hay mensajes nuevos, así que no necesitamos un servidor público.
>
> El archivo principal, `bot.py`, es el **orquestador**: recibe cada comando, como `/gasto`, `/ingreso`, `/resumen` o `/reporte`, y lo va pasando por los demás módulos en orden. Telegram cumple dos funciones en el flujo: es el **disparador de entrada** y también el **canal de salida**, porque por ahí llegan las confirmaciones y las alertas.
>
> Vamos a registrar un gasto. Escribimos: **`/gasto 500 almuerzo`**."

**[ACCIÓN]** El operador escribe en Telegram: `/gasto 500 almuerzo`

> [Pasa a la **lámina 7** y señala la terminal.] "Miren la terminal: cada línea dice qué módulo se está ejecutando. Primero `[1-TELEGRAM]` recibe el mensaje. Luego viene el **módulo 2, el procesador**. Aquí está lo importante: nosotros escribimos un texto libre, '500 almuerzo', y el procesador lo convirtió en este **JSON**: [lee la línea `[2-PROCESADOR]`] tipo *gasto*, monto *500*, moneda *VES*, descripción *almuerzo* y categoría *comida*.
>
> ¿Cómo sabe todo eso?
> - **El monto:** entiende formatos venezolanos como `1.500,50`, `500bs` o `12k`.
> - **La moneda:** si no la escribimos, asume **bolívares**. Si escribimos 'dólares' o 'USD', sabe que es en dólares.
> - **La categoría:** tiene un diccionario de palabras clave. Por ejemplo, 'almuerzo' es *comida*, 'ridery' es *transporte* y 'farmatodo' es *salud*. Antes de buscar, el texto se **normaliza**: se pasa a minúsculas y se le quitan las tildes.
>
> Ahora probemos sin comando, como escribiríamos normalmente: **`800 bs ridery`**."

**[ACCIÓN]** El operador escribe en Telegram: `800 bs ridery`

> "Lo registró como *transporte*, aunque no escribimos ningún comando. Y el procesador también **valida** los datos. Si escribimos algo sin monto, por ejemplo **`/gasto hola`**…"

**[ACCIÓN]** El operador escribe en Telegram: `/gasto hola`

> "…el bot no se cae ni guarda un dato incorrecto: nos dice que no encontró el monto y nos da un ejemplo. Ese es el manejo de errores.
>
> Seguramente notaron que el gasto apareció en dólares, aunque lo escribimos en bolívares. Eso lo explica [Persona 3]."

---

# 🟨 PERSONA 3: API de divisas y almacenamiento (3,5 min)

**Objetivo:** mostrar la **integración con un servicio externo (API)** y el **almacenamiento de los datos**.
**Láminas:** 8 (la API) y 9 (el almacenamiento). Durante la demo: la respuesta del bot, la terminal y luego el archivo `datos/transacciones.csv`.

> "Gracias. Yo les explico los módulos 3 y 4.
>
> **Módulo 3: la API de divisas.** Una API es un servicio en internet que le entrega datos a un programa. Usamos la API pública **open.er-api.com**. Cuando el gasto viene en una moneda distinta al dólar, el programa le hace una **petición HTTP**, y la API responde con un **JSON** que contiene las tasas de cambio de todas las monedas. El programa busca la tasa del bolívar, calcula la conversión y la aplica al monto.
>
> Miren la respuesta del bot para el almuerzo: [señala] 500 bolívares se convirtieron a dólares, y el bot nos muestra la tasa usada, **1 dólar igual a tantos bolívares**. En la terminal se ve la línea `[3-DIVISAS]` con la operación.
>
> Dos detalles técnicos:
> - Guardamos las tasas en **caché durante una hora**, para no consultar la API con cada mensaje. Así el bot es más rápido y no abusa del servicio.
> - Si la API falla, el error se **captura**: el bot le avisa al usuario y no guarda un dato incorrecto.
>
> ¿Por qué guardamos todo en dólares? Porque el bolívar cambia de valor muy rápido. Si guardáramos en bolívares, los totales de un mes no se podrían comparar con los del siguiente.
>
> Probemos con un gasto en farmacia: **`/gasto 300 bs farmacia`**."

**[ACCIÓN]** El operador escribe en Telegram: `/gasto 300 bs farmacia`

> "Y también registramos ingresos. Por ejemplo, un pago de **500 dólares**."

**[ACCIÓN]** El operador escribe en Telegram: `/ingreso 500 USD salario`

> [**Lámina 9.**] "**Módulo 4: el almacenamiento.** Cada transacción se guarda como una fila del archivo `transacciones.csv`, que funciona como nuestra base de datos y se puede abrir con Excel. Vamos a abrirlo."

**[ACCIÓN]** El operador abre `datos/transacciones.csv` en VS Code.

> "Aquí están todos los gastos que registramos hace un momento. Cada fila guarda doce datos: un **id**, la **fecha y hora**, el usuario, el **tipo**, el **monto original en bolívares**, la **tasa usada**, el **monto en dólares**, la **categoría**, la **descripción** y el **origen**, es decir, si vino de Telegram o de un correo del banco. Guardamos el monto original y la tasa para que siempre se pueda **auditar** de dónde salió cada cifra.
>
> Para leer y sumar estos datos usamos la librería **pandas**. Por ejemplo, para saber cuánto llevamos gastado este mes en cada categoría, el programa **filtra** por usuario y por mes, y **agrupa** por categoría.
>
> Y justamente con ese total, el sistema decide si nos tiene que alertar. Eso lo explica [Persona 4]."

---

# 🟧 PERSONA 4: Reglas condicionales y alertas por correo (4 min)

**Objetivo:** mostrar la **lógica condicional** (es el 30 % de la nota: "arquitectura y lógica") y el **envío de correo**.
**Láminas:** 10 (las reglas) y 11 (el envío de correo). Durante la demo: Telegram, la terminal y Gmail. Si da tiempo, abre `reglas.py`.

> "Gracias. Yo les voy a explicar el cerebro del sistema y el envío de correos.
>
> **Módulo 5: las reglas.** Después de guardar cada gasto, el programa evalúa tres **condiciones**:
> 1. **Si un solo gasto es igual o mayor a 100 dólares**, lo marca como **gasto inusual**. Es lo mismo que hacen los bancos para detectar posibles fraudes. Se envía una alerta **por Telegram y por correo**.
> 2. **Si lo gastado en una categoría llega al 100 % del presupuesto del mes**, es una **alerta crítica**: también va por Telegram y por correo.
> 3. **Si llega al 80 %**, es una **advertencia**, solo por Telegram.
>
> Los límites de cada categoría se configuran en el archivo `presupuestos.json`. Para la demo pusimos entretenimiento en 20 dólares. Primero, un gasto de **18 dólares en el cine**."

**[ACCIÓN]** El operador escribe en Telegram: `/gasto 18 dólares cine`

> "Como lo escribimos en dólares, no hubo conversión. 18 de 20 es el **90 %**, así que se cumplió la condición del 80 %: [señala] llegó una **advertencia** amarilla, solo por Telegram. En la terminal, la línea `[5-REGLAS]` muestra el cálculo y cuántas alertas generó.
>
> Ahora pagamos **Spotify por 5 dólares**: con eso pasamos el límite."

**[ACCIÓN]** El operador escribe en Telegram: `/gasto 5 dólares spotify`

> "Ahora llevamos 23 de 20, es decir **115 %**. Esta es una **alerta crítica**, y por eso el bot dice 'Alerta enviada a tu correo'.
>
> [**Lámina 11.**] **Módulo 6: el correo.** El envío se hace con el protocolo **SMTP** del servidor de Gmail, con conexión cifrada **SSL**. Para la seguridad usamos dos cosas: una **contraseña de aplicación** de Google, no la contraseña real de la cuenta, y un archivo **`.env`** que guarda las claves fuera del código. Ese archivo nunca se sube a internet. Veamos el correo."

**[ACCIÓN]** El operador cambia a Gmail y abre el correo "🚨 Alerta FinBot: Presupuesto de entretenimiento excedido".

> "Aquí está la alerta, con un diseño en HTML, la fecha y el número de transacción.
>
> Por último, simulemos una compra grande, por ejemplo **un televisor de 150 dólares**."

**[ACCIÓN]** El operador escribe en Telegram: `/gasto 150 dólares televisor`

> "Aquí se cumplieron **dos condiciones al mismo tiempo**: es un **gasto inusual**, porque supera los 100 dólares, y además **excede el presupuesto** de la categoría *otros*. Por eso llegaron dos alertas y dos correos. Así se ve que las reglas son **independientes** y se evalúan todas.
>
> El correo no solo sirve para enviar: FinBot también **lee** el correo del banco. Eso lo muestra [Persona 5]."

---

# 🟥 PERSONA 5: Lectura del banco, reportes y cierre (4 min)

**Objetivo:** mostrar la **lectura de correo (IMAP)**, el **reporte con Excel** y **cerrar** con el valor del proyecto.
**Láminas:** 12 (lectura del banco), 13 (reportes), 14 (conclusión), 15 (mejoras) y 16 (preguntas). Durante la demo: la segunda terminal, Telegram, Gmail y el Excel.

> "Gracias. Yo les voy a mostrar la segunda parte del módulo de correo, los reportes, y luego cerramos.
>
> Cuando pagamos con tarjeta, el banco nos manda un correo que dice algo como 'Compra aprobada por Bs. 1.250,00 en FARMATODO'. FinBot puede **leer esos correos y registrar la compra solo**, sin que escribamos nada.
>
> Para la demo vamos a recibir una notificación del banco simulada."

**[ACCIÓN]** El operador va a la **segunda terminal** (la primera sigue con el bot encendido) y escribe:
```
python correo.py banco 1250 FARMATODO
```
*(Alternativa más realista: desde un celular, envíen al Gmail del bot un correo con asunto `Compra aprobada` y el texto `Compra aprobada por Bs. 1.250,00 en FARMATODO. Tarjeta *1234.`)*

> "Ya llegó a la bandeja. Ahora le decimos al bot: **`/correos`**."

**[ACCIÓN]** Esperen unos 10 segundos. El operador escribe en Telegram: `/correos`

> "El bot entró a Gmail con el protocolo **IMAP**, buscó los correos de los últimos tres días cuyo asunto contiene la palabra **'Compra'**, y con **expresiones regulares** sacó el monto y el comercio del texto. Luego esa compra pasó por **el mismo flujo** que un mensaje de Telegram: se convirtió a dólares, se clasificó como *salud* por la palabra Farmatodo, se guardó y se evaluaron las reglas.
>
> ¿Y si le pedimos que revise el correo otra vez? [El operador escribe `/correos` de nuevo.] Dice que no hay compras nuevas. Eso es porque guardamos el identificador único de cada correo, el **Message-ID**, para **no registrar dos veces** la misma compra.
>
> [**Lámina 13.**] **Módulo 7: los reportes.** Pidamos el resumen del mes con **`/resumen`**."

**[ACCIÓN]** El operador escribe en Telegram: `/resumen`

> "Aquí vemos los ingresos, los gastos y el balance del mes, y cada categoría con su barra: **verde** si va bien, **amarillo** si pasó del 80 % y **rojo** si excedió el presupuesto.
>
> Y por último, **`/reporte`**."

**[ACCIÓN]** El operador escribe en Telegram: `/reporte`. Luego abre el correo en Gmail y abre el Excel adjunto.

> "El sistema generó un **archivo Excel** con dos hojas, *Resumen* y *Transacciones*, y lo envió **por correo** con una tabla de resumen. También lo mandó por Telegram. Este reporte se podría enviar cada mes de forma automática.
>
> [**Lámina 14.**] **Para cerrar.** Les mostramos un flujo completo con **siete módulos conectados**:
> - **Telegram** como disparador y salida;
> - un **procesador** que transforma texto libre en **JSON**;
> - una **API externa** de divisas;
> - una **base de datos** con pandas;
> - **reglas condicionales** que deciden qué alertas enviar;
> - un módulo de **correo** que **envía** por SMTP y **lee** por IMAP;
> - y **reportes en Excel**.
>
> FinBot resuelve una **necesidad real**: controlar las finanzas personales en una economía con dos monedas, sin esfuerzo y con alertas que ayudan a prevenir fraudes y gastos excesivos.
>
> [**Lámina 15.**] Como **mejoras futuras** se podría usar la tasa oficial del BCV, guardar los datos en una base de datos en la nube, enviar el reporte de forma automática cada fin de mes y agregar gráficos.
>
> [**Lámina 16.**] Muchas gracias. ¿Tienen alguna pregunta?"

---

## ❓ Preguntas probables y quién responde

| Pregunta | Responde | Respuesta sugerida |
|---|---|---|
| ¿Por qué Python y no n8n o Make? | P1 | "Python nos da control total sobre la lógica y el procesamiento de datos con pandas. Cada archivo de nuestro proyecto equivale a un nodo de un flujo de n8n." |
| ¿Cómo se conecta el programa con Telegram? | P2 | "Con el token que nos dio BotFather y la librería python-telegram-bot, por polling: el programa le pregunta a Telegram cada poco tiempo si hay mensajes nuevos." |
| ¿Qué pasa si escribo mal un gasto? | P2 | "El procesador valida el texto. Si no hay monto, responde con un ejemplo y no guarda nada. Y con `/borrar` se elimina el último movimiento." |
| ¿Cómo detecta la categoría? | P2 | "Con un diccionario de palabras clave por categoría. Primero normaliza el texto (minúsculas y sin tildes) y luego busca coincidencias." |
| ¿De dónde sale la tasa? ¿Es la del BCV? | P3 | "Sale de la API open.er-api.com, que se actualiza a diario. [Digan si coincide o no con la del BCV de ese día, según lo que comprobaron.] Una mejora futura es usar directamente la tasa oficial del BCV." |
| ¿Qué pasa si la API no responde? | P3 | "El error se captura: el bot avisa al usuario y no guarda un dato incorrecto. Además, las tasas quedan en caché una hora." |
| ¿Por qué CSV y no una base de datos? | P3 | "Para un prototipo es simple y se puede abrir en Excel. Como pandas trabaja con tablas, migrar a SQL o a una base en la nube sería sencillo." |
| ¿Dónde están las contraseñas? ¿Es seguro? | P4 | "En el archivo `.env`, que está excluido de GitHub. Gmail usa una contraseña de aplicación, que se puede revocar, no la contraseña real. Además, el bot se puede restringir a usuarios autorizados con `USUARIOS_PERMITIDOS`." |
| ¿Qué diferencia hay entre SMTP e IMAP? | P4 / P5 | "SMTP es el protocolo para **enviar** correos e IMAP es el protocolo para **leer** la bandeja de entrada. Usamos los dos." |
| ¿Cómo evitan registrar dos veces el mismo correo del banco? | P5 | "Guardamos el Message-ID de cada correo procesado en un archivo y lo revisamos antes de registrar." |
| ¿Funcionaría con un banco real? | P5 | "Sí, siempre que la notificación tenga en el asunto la palabra configurada (por ejemplo 'Compra') y el monto en el texto. La palabra se cambia en el `.env`, y la extracción usa expresiones regulares que reconocen formatos como 'Bs. 1.250,00'." |
| ¿Qué pasa si se apaga el computador? | P1 | "El bot deja de responder mientras esté apagado, pero los datos no se pierden. Para usarlo de forma permanente se subiría a un servidor en la nube." |

---

## 🆘 Plan B durante la demo

| Si pasa esto | Hagan esto |
|---|---|
| El bot no responde | Miren la terminal. Si se cerró, el operador vuelve a escribir `python bot.py`. |
| No llega el correo | Revisen **Spam**. Mientras tanto, continúen y digan "en un momento aparece"; vuelvan a mirar al final. |
| `/correos` dice que no hay compras | Esperen 20 segundos más y repítanlo. Si sigue sin aparecer, muestren las capturas de pantalla. |
| Falla el internet | Muestren las capturas de pantalla de cada paso y expliquen igual, con el mismo guion. |
| Se equivocan al escribir un gasto | Escriban `/borrar` y aprovechen para explicar que se puede corregir. |

**Consejo final:** no lean el guion palabra por palabra. Apréndanse las ideas principales de su parte y díganlas con sus propias palabras. Lo más importante es que cada persona **entienda y pueda explicar su módulo**, porque el profesor puede preguntarle a cualquiera.
