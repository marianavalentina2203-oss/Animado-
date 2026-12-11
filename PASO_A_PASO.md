# 🧭 FinBot: guía paso a paso desde cero (todo en VS Code)

Esta guía es para ti aunque nunca hayas programado. Sigue los pasos **en orden** y **no te saltes ninguno**. Cada paso dice qué hacer, qué deberías ver si salió bien y qué hacer si algo falla.

⏱️ **Tiempo total:** entre 45 minutos y 1 hora, una sola vez.
💻 **Necesitas:** un computador con internet (Windows o Mac), tu celular con Telegram y una cuenta de Gmail.

---

## 🗺️ El mapa: qué vas a hacer

Son **3 etapas**:

| Etapa | Pasos | Qué logras |
|-------|-------|------------|
| **A. Preparar el computador** | 1 al 4 | Descargas el proyecto e instalas los 2 programas necesarios (Python y VS Code). |
| **B. Conseguir las 2 "llaves"** | 5 al 7 | Creas tu bot de Telegram y una clave especial de Gmail, y las escribes en un archivo. |
| **C. Encender y probar** | 8 al 12 | Instalas las librerías, pruebas el correo, enciendes el bot y lo usas. |

> **¿Puedo hacer todo en VS Code?** Sí. Después de instalar Python, **todo lo demás se hace dentro de VS Code**: ver los archivos, llenar tus datos, escribir los comandos y encender el bot.

---

## 📦 ¿Qué hay dentro del proyecto?

Cuando descomprimas el ZIP vas a ver estos archivos. **Solo vas a tocar 2** (marcados con ✏️). Los demás son el programa: **no los modifiques**, aunque sí puedes abrirlos para leerlos y explicarlos en la presentación.

| Archivo | ¿Lo tocas? | Para qué sirve |
|---------|:---------:|----------------|
| `.env` | ✏️ **Sí** | Aquí escribes tus datos secretos: el token del bot y la clave del correo. |
| `presupuestos.json` | ✏️ Opcional | Tus límites de gasto mensual por categoría, en dólares. |
| `bot.py` | ❌ | **El archivo principal.** Es el que "enciende" el bot. |
| `procesador.py` | ❌ | Entiende lo que escribes ("500 almuerzo") y detecta la categoría. |
| `divisas.py` | ❌ | Consulta la tasa del día y convierte bolívares a dólares. |
| `almacenamiento.py` | ❌ | Guarda cada gasto en `datos/transacciones.csv`. |
| `reglas.py` | ❌ | Decide cuándo mandar alertas (presupuesto o gasto inusual). |
| `correo.py` | ❌ | Envía y lee correos de Gmail. |
| `reportes.py` | ❌ | Crea el resumen del mes y el archivo Excel. |
| `config.py` | ❌ | Lee tu archivo `.env` y `presupuestos.json`. |
| `requirements.txt` | ❌ | La lista de librerías que hay que instalar. |
| `datos/` | ❌ | Carpeta donde el bot guarda los gastos y los reportes Excel. |
| `PASO_A_PASO.md` | 📖 | Esta guía. |
| `GUIA_PRESENTACION.md` | 📖 | El guion para el día de la presentación. |
| `README.md` | 📖 | La explicación técnica del proyecto, con el diagrama del flujo. |
| `.env.example`, `tests/` | ❌ | Una copia de respaldo del `.env` y unas pruebas automáticas. Puedes ignorarlos. |

---

# ETAPA A: Preparar el computador

## Paso 1. Descargar y descomprimir el proyecto

1. Descarga el archivo **`FinBot.zip`** que te envié en el chat.
2. Búscalo en tu carpeta **Descargas**.
3. Descomprímelo:
   - **Windows:** clic derecho sobre `FinBot.zip` → **Extraer todo...** → en "Seleccionar destino" elige tu carpeta **Documentos** → **Extraer**.
   - **Mac:** doble clic sobre `FinBot.zip`. Se crea una carpeta `FinBot`. Arrástrala a **Documentos**.
4. Debe quedarte una carpeta llamada **`FinBot`** dentro de Documentos, con los archivos de la tabla de arriba adentro.

> ⚠️ **Importante:** trabaja siempre con la carpeta **descomprimida**, nunca dentro del ZIP.

## Paso 2. Instalar Python

Python es el "motor" que hace funcionar el programa.

1. Entra a **https://www.python.org/downloads/**
2. Haz clic en el botón amarillo grande **"Download Python 3.x.x"**.
3. Abre el archivo que se descargó.

**En Windows** (este es el paso más importante de toda la guía):

4. En la primera ventana del instalador, **ABAJO**, hay una casilla que dice **"Add python.exe to PATH"**. **Márcala ✅.**
5. Haz clic en **"Install Now"** y espera.
6. Si al final aparece **"Disable path length limit"**, haz clic ahí también.
7. Haz clic en **Close**.

**En Mac:**

4. Dale **Continuar** en todo y luego **Instalar** (te pedirá la contraseña de tu Mac).

> ❗ Si en Windows olvidaste marcar "Add python.exe to PATH", vuelve a abrir el instalador, elige **Modify** o desinstala, y repite marcando la casilla.

## Paso 3. Instalar VS Code

VS Code es el programa donde vas a ver el proyecto y darle las órdenes.

1. Entra a **https://code.visualstudio.com/**
2. Haz clic en **Download** (detecta solo si tienes Windows o Mac).
3. Instálalo:
   - **Windows:** acepta el acuerdo y dale **Siguiente** en todo. Si ves la casilla **"Agregar a PATH"**, déjala marcada.
   - **Mac:** abre el ZIP descargado y arrastra **Visual Studio Code** a la carpeta **Aplicaciones**.
4. Abre VS Code.
5. **(Recomendado) Ponerlo en español:** en la barra de la izquierda haz clic en el ícono de **cuadritos** (Extensions). En el buscador escribe `Spanish`, instala **"Spanish Language Pack for Visual Studio Code"** y haz clic en **Restart** (Reiniciar) cuando te lo pida.
6. **Instalar la extensión de Python:** en el mismo buscador de extensiones escribe `Python` e instala la de **Microsoft** (la primera, la que tiene la palomita azul).

> En esta guía escribo los nombres de los menús **en español y en inglés**, por si no instalaste el idioma.

## Paso 4. Abrir el proyecto en VS Code

1. En VS Code, ve al menú **Archivo → Abrir carpeta...** (*File → Open Folder...*).
2. Busca **Documentos → FinBot**, selecciónala y haz clic en **Seleccionar carpeta** (o **Abrir** en Mac).
3. Si aparece el mensaje **"¿Confía en los autores de los archivos de esta carpeta?"**, haz clic en **"Sí, confío en los autores"** (*Yes, I trust the authors*).
4. A la izquierda vas a ver la lista de archivos del proyecto (el **Explorador**). Si no la ves, haz clic en el ícono de las **dos hojas** arriba a la izquierda.

✅ **Así se ve si salió bien:** a la izquierda aparecen `.env`, `bot.py`, `correo.py`, etc.

---

# ETAPA B: Conseguir tus 2 llaves

Vas a conseguir dos claves secretas:

- 🔑 el **token de Telegram**, para que el programa controle tu bot;
- 🔑 la **contraseña de aplicación de Gmail**, para que el programa envíe y lea correos.

Las dos se escriben en el archivo **`.env`**.

## Paso 5. Crear tu bot en Telegram

1. En el celular (o en Telegram de la computadora), busca **`@BotFather`**. Debe tener una **palomita azul** ✔️ de verificado.
2. Ábrelo y toca **Iniciar** (*Start*).
3. Escribe: `/newbot`
4. Te pregunta el **nombre** del bot. Escribe, por ejemplo: `FinBot Mariana`
5. Te pregunta el **usuario** del bot. Tiene que **terminar en `bot`** y no puede estar repetido. Por ejemplo: `finbot_mariana_2026_bot`
   - Si te dice *"Sorry, this username is already taken"*, prueba con otro (agrégale números).
6. BotFather te responde con un mensaje largo. Busca la parte que dice **"Use this token to access the HTTP API:"**. Debajo hay un código parecido a este:
   ```
   7123456789:AAHk3xYz_AbCdEfGhIjKlMnOpQrStUvWxYz
   ```
   Ese es tu **token**. Mantén presionado el mensaje para copiarlo.
7. Para pasarlo a la computadora, envíatelo a ti misma: por Telegram (en **"Mensajes guardados"**) o por WhatsApp.
8. **(Opcional, pero se ve más profesional)** Escríbele a BotFather `/setcommands`, elige tu bot y pega este texto completo:
   ```
   gasto - Registrar un gasto
   ingreso - Registrar un ingreso
   resumen - Ver balance y presupuesto del mes
   presupuesto - Ver limites por categoria
   reporte - Enviar reporte Excel al correo
   correos - Leer notificaciones del banco
   borrar - Borrar el ultimo movimiento
   ayuda - Ver ayuda
   ```
   Así aparece un menú de comandos en el bot.

> 🔒 El token es como la contraseña de tu bot. No lo publiques ni lo muestres en la presentación.

## Paso 6. Crear la contraseña de aplicación de Gmail

Gmail no deja que un programa entre con tu contraseña normal, así que hay que crear una **contraseña especial de 16 letras**.

> 💡 Te recomiendo crear o usar un **Gmail aparte para el proyecto**, no tu correo personal principal.

1. En la computadora, entra a **https://myaccount.google.com/security** con la cuenta de Gmail que vas a usar.
2. Busca **"Verificación en 2 pasos"**. Si dice **desactivada**, haz clic y actívala siguiendo las instrucciones (te pedirá tu número de teléfono). **Sin esto no aparece la opción siguiente.**
3. Ahora entra a **https://myaccount.google.com/apppasswords**
   - Si esa página no abre, escribe **"contraseñas de aplicaciones"** en la barra de búsqueda de arriba de tu cuenta de Google.
4. En **"Nombre de la app"** escribe `FinBot` y haz clic en **Crear**.
5. Aparece un cuadro amarillo con **16 letras**, por ejemplo `abcd efgh ijkl mnop`. **Cópialas ya**, porque solo se muestran una vez. Si las pierdes, borra esa clave y crea otra.

## Paso 7. Escribir tus datos en el archivo `.env`

1. En VS Code, en la lista de archivos de la izquierda, haz clic en **`.env`**. Se abre en el centro.
2. Vas a reemplazar el texto de **4 líneas**. Lo demás déjalo como está:

| Línea | Qué pones |
|-------|-----------|
| `TELEGRAM_TOKEN=` | El token del paso 5. |
| `EMAIL_USUARIO=` | Tu Gmail completo. |
| `EMAIL_PASSWORD=` | Las 16 letras del paso 6 (puede ser con o sin espacios). |
| `EMAIL_DESTINO=` | El correo donde quieres recibir alertas y reportes. Puede ser el mismo Gmail. |

**Así debe verse (con TUS datos):**

```ini
TELEGRAM_TOKEN=7123456789:AAHk3xYz_AbCdEfGhIjKlMnOpQrStUvWxYz
USUARIOS_PERMITIDOS=
EMAIL_USUARIO=finbot.mariana@gmail.com
EMAIL_PASSWORD=abcd efgh ijkl mnop
EMAIL_DESTINO=finbot.mariana@gmail.com
MONEDA_BASE=USD
MONEDA_ENTRADA=VES
MONTO_GASTO_INUSUAL=100
FILTRO_ASUNTO_BANCO=Compra
```

**Reglas para que funcione:**
- ❌ **No** pongas comillas: `"7123..."` está mal y `7123...` está bien.
- ❌ **No** dejes espacios alrededor del `=`.
- ❌ **No** borres el nombre de la izquierda (`TELEGRAM_TOKEN=`). Solo cambia lo que va **después** del `=`.
- Las líneas que empiezan con `#` son comentarios: el programa las ignora.

3. **Guarda el archivo** con **Ctrl + S** (en Mac **Cmd + S**).
   - 💡 Si en la pestaña del archivo, arriba, ves un **puntito ●** al lado del nombre, significa que **no has guardado**. Cuando guardas, el puntito desaparece.

**¿Qué significan las otras líneas?** (no hace falta cambiarlas)
- `MONEDA_BASE=USD`: todo se guarda en dólares.
- `MONEDA_ENTRADA=VES`: si escribes un monto sin moneda, el bot entiende bolívares.
- `MONTO_GASTO_INUSUAL=100`: un gasto de 100 dólares o más dispara una alerta de "gasto inusual".

### (Opcional) Ajustar tus presupuestos

Abre **`presupuestos.json`**. Son tus límites mensuales **en dólares**:

```json
{
  "comida": 300,
  "transporte": 100,
  ...
}
```

Cambia **solo los números**. Respeta las comillas, los dos puntos y las comas. Guarda con **Ctrl + S**.

---

# ETAPA C: Encender y probar

## Paso 8. Abrir la terminal de VS Code

La **terminal** es una ventanita donde se escriben órdenes para la computadora. Está dentro de VS Code.

1. Menú **Terminal → Nueva terminal** (*Terminal → New Terminal*).
   - Atajo: **Ctrl + ñ** (teclado en español) o **Ctrl + `** (teclado en inglés).
2. Se abre un panel abajo con una línea parecida a esta:
   ```
   PS C:\Users\Mariana\Documents\FinBot>
   ```
   Fíjate que al final diga **`FinBot`**. Eso significa que estás en la carpeta correcta.

**Cómo usar la terminal:**
- Escribe (o copia y pega) el comando **exactamente** como aparece en esta guía y presiona **Enter**.
- Para pegar en la terminal: **Ctrl + V**, o clic derecho.
- Espera a que termine (vuelve a aparecer la línea `PS C:\...FinBot>`) antes de escribir el siguiente comando.

> 🍎 **En Mac**, en todos los comandos de esta guía escribe **`python3`** en lugar de `python`.

## Paso 9. Instalar las librerías (una sola vez)

Escribe en la terminal y presiona Enter:

```bash
python -m pip install -r requirements.txt
```

Va a descargar varias cosas durante 1 o 2 minutos.

✅ **Salió bien si** al final ves una línea que empieza con **`Successfully installed ...`**. Un aviso en amarillo que diga `WARNING` o `notice` **no es un problema**.

❌ **Si sale** `python no se reconoce como un comando` o `Python was not found`:
1. Prueba con `py` en lugar de `python`:
   ```bash
   py -m pip install -r requirements.txt
   ```
   Si eso funciona, **usa `py` en lugar de `python` en todos los comandos** de aquí en adelante.
2. Si tampoco funciona, cierra VS Code por completo, ábrelo de nuevo y repite. Si sigue fallando, reinstala Python marcando **"Add python.exe to PATH"** (paso 2).

## Paso 10. Probar que el correo funciona

```bash
python correo.py prueba
```

✅ **Salió bien si** en la terminal dice `Correo de prueba enviado a ...` y en tu Gmail llega un correo de **FinBot** que dice "¡Funciona!". Revisa también la carpeta **Spam**.

❌ **Si sale** `Username and Password not accepted`: la contraseña del `.env` está mal. Revisa que sea la de **16 letras** del paso 6, **no** tu contraseña normal, y que guardaste el `.env` (Ctrl + S).

## Paso 11. ¡Encender el bot! 🚀

```bash
python bot.py
```

✅ **Salió bien si** aparece:
```
✅ FinBot está encendido. Escríbele a tu bot en Telegram.
   (Para apagarlo presiona Ctrl + C)
```

Ahora:
1. En Telegram, busca tu bot por el usuario que creaste (ej. `@finbot_mariana_2026_bot`).
2. Toca **Iniciar** o escribe `/start`.
3. El bot te responde con el menú. 🎉
4. Escribe `/gasto 500 almuerzo`.
5. El bot te responde con el gasto convertido a dólares. En la terminal de VS Code vas a ver cómo pasa por cada módulo: `[1-TELEGRAM]`, `[2-PROCESADOR]`, `[3-DIVISAS]`...

> ⚠️ **Muy importante:** el bot **solo funciona mientras esa terminal está abierta** y la computadora encendida con internet. Si cierras VS Code, el bot deja de responder (los datos guardados no se pierden).

❌ **Si sale** `Falta configurar en el archivo .env: ...`: te falta llenar o guardar el `.env` (paso 7).
❌ **Si sale** `InvalidToken` o `Unauthorized`: el token está mal copiado. En BotFather escribe `/mybots` → tu bot → **API Token** para verlo de nuevo.

## Paso 12. Probar todas las funciones

Con el bot encendido, prueba esto en Telegram **en orden**:

| # | Escribe | Qué debería pasar |
|---|---------|-------------------|
| 1 | `/gasto 500 almuerzo` | Registra 500 Bs convertidos a dólares, categoría comida. |
| 2 | `/gasto 300 bs farmacia` | Registra 300 Bs, categoría salud. |
| 3 | `/gasto 20 dólares netflix` | Registra 20 USD sin convertir, categoría entretenimiento. |
| 4 | `800 ridery` | Sin comando también funciona: transporte. |
| 5 | `/ingreso 1500 USD salario` | Registra un ingreso. |
| 6 | `/gasto 150 dólares televisor` | 🚨 Alerta de **gasto inusual** en Telegram **y** te llega un **correo**. |
| 7 | `/resumen` | Balance del mes con barritas de presupuesto. |
| 8 | `/reporte` | Te llega un **correo con un Excel adjunto**, y el Excel también en Telegram. |
| 9 | `/borrar` | Borra el último movimiento. |

**Probar la lectura de correos del banco:**
1. Abre una **segunda terminal**: en el panel de la terminal, haz clic en el **+**. La primera sigue con el bot encendido, **no la cierres**.
2. En la terminal nueva escribe:
   ```bash
   python correo.py banco 1250 FARMATODO
   ```
   Esto se envía un correo como si fuera del banco.
3. Espera unos 10 segundos y escribe en Telegram `/correos`.
4. El bot lee tu Gmail, encuentra la compra de **1.250 Bs en FARMATODO** y la registra sola. ✨

**Revisar la tasa:** en la respuesta del bot verás algo como `(tasa: 1 USD = XX VES)`. Compárala con la tasa del día que conoces (BCV) para saber cuál está usando.

## Paso 13. Apagar y volver a encender

- **Para apagar:** haz clic en la terminal donde está corriendo el bot y presiona **Ctrl + C**.
- **Para encender otro día:**
  1. Abre VS Code. Normalmente abre la carpeta FinBot solo; si no, usa **Archivo → Abrir carpeta**.
  2. **Terminal → Nueva terminal**.
  3. Escribe `python bot.py`.

  No tienes que repetir la instalación ni las llaves.

---

## 🆘 Si algo falla

| Mensaje o problema | Qué hacer |
|--------------------|-----------|
| `python no se reconoce...` / `Python was not found` | Usa `py` en vez de `python`, o reinstala Python marcando **Add python.exe to PATH**. |
| `No module named 'telegram'` (o `pandas`, `dotenv`) | No se instalaron las librerías: repite el **paso 9**. |
| `Falta configurar en el archivo .env` | Llena y **guarda** el `.env` (paso 7). |
| `InvalidToken` / `Unauthorized` | Token mal copiado (paso 5). |
| `Username and Password not accepted` | Usa la contraseña de aplicación de 16 letras (paso 6). |
| `Conflict: terminated by other getUpdates` | Tienes el bot encendido dos veces. Cierra una terminal (ícono de basurero 🗑️ en el panel) y deja solo una. |
| El bot no responde en Telegram | Revisa que la terminal siga mostrando que está encendido y que tengas internet. |
| `No pude consultar el tipo de cambio` | Problema de internet o de la página de tasas. Intenta de nuevo o escribe el monto en dólares. |
| `/correos` dice que no hay compras nuevas | El asunto del correo debe tener la palabra **Compra** y el correo debe estar en la Bandeja de entrada (no en Spam). Cada correo se lee una sola vez. |
| Quiero empezar de cero (borrar todos los gastos) | Con el bot apagado, borra los archivos que hay dentro de la carpeta `datos` (no borres la carpeta). |

Si te aparece un error que no está aquí, **copia el texto rojo completo de la terminal** y mándamelo.

---

## ✅ Lista final antes de presentar

- [ ] Hice todos los pasos y el bot respondió a `/start`.
- [ ] Recibí el correo de prueba, una alerta y el reporte con Excel.
- [ ] Probé `/correos` con el correo simulado del banco.
- [ ] Leí **`GUIA_PRESENTACION.md`**, que tiene qué decir de cada módulo y en qué orden hacer la demo.
- [ ] Ensayé la demo completa al menos 2 veces.
- [ ] Antes de presentar, borré lo que hay dentro de `datos/` para empezar limpio.
- [ ] Tengo capturas de pantalla de respaldo por si falla el internet.

¡Mucho éxito! 💪
