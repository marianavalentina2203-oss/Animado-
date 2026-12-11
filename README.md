# 💰 FinBot: asistente financiero automatizado

Proyecto práctico de automatización (FinTech). Es un bot de **Telegram** que registra tus gastos e ingresos, **convierte monedas con una API**, guarda todo en una **base de datos (CSV)**, revisa reglas de **presupuesto y gasto inusual**, envía **alertas y reportes en Excel por correo**, y además **lee los correos de notificación del banco** para registrar compras automáticamente.

> 🧭 **¿Primera vez? Empieza por [PASO_A_PASO.md](PASO_A_PASO.md)**, la guía desde cero para instalar y encender el bot usando VS Code.

> **Problema real que resuelve:** la mayoría de las personas no sabe en qué se le va el dinero. FinBot registra cada gasto en segundos desde el celular, avisa antes de pasarse del presupuesto, detecta gastos sospechosos y manda un reporte mensual al correo, sin hojas de cálculo manuales.

---

## 🧩 ¿Cómo funciona? (el flujo)

```mermaid
flowchart LR
    A["📱 1. Telegram<br/>(trigger: comando)"] --> B["🧠 2. Procesador<br/>texto → JSON + categoría"]
    G["📬 6b. Gmail IMAP<br/>lee correos del banco"] --> B
    B --> C["💱 3. API de divisas<br/>open.er-api.com"]
    C --> D["🗄️ 4. Almacenamiento<br/>transacciones.csv (pandas)"]
    D --> E{"⚖️ 5. Reglas<br/>¿presupuesto ≥80%? ¿≥100%?<br/>¿gasto inusual?"}
    E -- "OK / advertencia" --> F["📱 1. Respuesta en Telegram"]
    E -- "crítica" --> H["📧 6a. Correo de alerta (SMTP)"]
    D --> R["📊 7. Reportes<br/>Excel + resumen"]
    R --> H
    R --> F
```

| # | Módulo | Archivo | Qué hace |
|---|--------|---------|----------|
| 1 | **Disparador y salida en Telegram** | `bot.py` | Recibe comandos (`/gasto`, `/reporte`...) y responde. Es el orquestador del flujo. |
| 2 | **Procesamiento / transformación** | `procesador.py` | Convierte "20 USD netflix" en un JSON `{monto, moneda, categoría...}` y valida el dato. |
| 3 | **Consulta a API externa** | `divisas.py` | Consulta el tipo de cambio del día en internet y convierte a tu moneda. |
| 4 | **Almacenamiento** | `almacenamiento.py` | Guarda cada movimiento en `datos/transacciones.csv` y calcula totales con pandas. |
| 5 | **Lógica condicional** | `reglas.py` | Decide si hay que alertar: presupuesto al 80 % o al 100 %, o gasto inusual. |
| 6 | **Correo electrónico** | `correo.py` | **Envía** alertas y reportes (SMTP) y **lee** notificaciones del banco (IMAP). |
| 7 | **Reportes** | `reportes.py` | Genera el resumen del mes y el archivo Excel. |

Archivos de configuración: `.env` (tus claves, **privado**), `presupuestos.json` (tus límites por categoría), `config.py` (lee ambos).

---

## 🛠️ Guía de instalación paso a paso

Se hace **una sola vez**. Calcula entre 30 y 45 minutos.

### Paso 1. Instalar Python

1. Entra a <https://www.python.org/downloads/> y descarga la versión más reciente (3.12 o superior).
2. **Windows:** al abrir el instalador, marca la casilla **"Add python.exe to PATH"** (abajo) y luego dale a *Install Now*. ⚠️ Si no marcas esa casilla, nada de lo siguiente funcionará.
3. **Mac:** abre el `.pkg` descargado y dale siguiente a todo.
4. Para comprobarlo, abre una terminal:
   - Windows: tecla Windows, escribe **cmd** y presiona Enter.
   - Mac: Cmd + Espacio, escribe **Terminal** y presiona Enter.

   y escribe:
   ```bash
   python --version
   ```
   (en Mac usa `python3 --version`). Debe salir algo como `Python 3.12.x`.

### Paso 2. (Recomendado) Instalar Visual Studio Code

Es un editor gratuito para ver el código y tener la terminal en la misma ventana. Te servirá mucho en la presentación.
Descárgalo en <https://code.visualstudio.com/>.

### Paso 3. Descargar el proyecto

1. En GitHub, abre este repositorio y elige la rama `claude/pensive-rubin-e40jg4` en el selector de ramas (arriba a la izquierda).
2. Botón verde **Code → Download ZIP**.
3. Descomprime el ZIP en una carpeta fácil, por ejemplo `Documentos/FinBot`.
4. En VS Code: **File → Open Folder** y elige esa carpeta. Luego abre la terminal con **Terminal → New Terminal**.

### Paso 4. Crear el bot en Telegram

1. En Telegram busca **@BotFather** (tiene una palomita azul de verificado).
2. Escríbele `/newbot`.
3. Te pide un **nombre**, por ejemplo `FinBot Mariana`.
4. Te pide un **usuario**, que debe terminar en `bot`, por ejemplo `finbot_mariana_bot`.
5. Te responde con un **token** parecido a `7123456789:AAHk3...`. **Cópialo.** Es la "contraseña" de tu bot: no la compartas.
6. (Opcional) Con `/setcommands`, elige tu bot y pega esto para que aparezca el menú de comandos:
   ```
   gasto - Registrar un gasto
   ingreso - Registrar un ingreso
   resumen - Ver balance y presupuesto del mes
   presupuesto - Ver límites por categoría
   reporte - Enviar reporte Excel al correo
   correos - Leer notificaciones del banco
   borrar - Borrar el último movimiento
   ayuda - Ver ayuda
   ```

### Paso 5. Preparar Gmail (contraseña de aplicación)

Gmail no deja que un programa use tu contraseña normal. Hay que crear una **contraseña de aplicación**:

1. Entra a <https://myaccount.google.com/security>.
2. Activa la **Verificación en 2 pasos** si no la tienes (es obligatorio para el paso siguiente).
3. Entra a <https://myaccount.google.com/apppasswords> (o busca "Contraseñas de aplicaciones" en la barra de búsqueda de tu cuenta de Google).
4. Escribe un nombre (`FinBot`) y presiona **Crear**.
5. Google te muestra un código de **16 letras** (`abcd efgh ijkl mnop`). **Cópialo**, porque solo se muestra una vez.

> 💡 Te recomiendo usar un Gmail de pruebas (no el personal principal).

### Paso 6. Crear el archivo `.env` con tus datos

1. En la carpeta del proyecto, haz una **copia** de `.env.example` y renómbrala exactamente a **`.env`** (con el punto al inicio y sin `.example`).
   - En VS Code: clic derecho en `.env.example` → *Copy* → clic derecho en la carpeta → *Paste* → clic derecho → *Rename* → `.env`.
2. Abre `.env` y reemplaza los valores:
   ```ini
   TELEGRAM_TOKEN=7123456789:AAHk3...        ← el token del paso 4
   EMAIL_USUARIO=tucorreo@gmail.com
   EMAIL_PASSWORD=abcd efgh ijkl mnop        ← la contraseña del paso 5
   EMAIL_DESTINO=tucorreo@gmail.com          ← donde quieres recibir las alertas
   MONEDA_BASE=USD                           ← moneda en la que se GUARDA todo
   MONEDA_ENTRADA=VES                        ← moneda que se asume si no escribes ninguna
   MONTO_GASTO_INUSUAL=100                   ← en MONEDA_BASE (dólares)
   ```
   Con esta configuración, cuando escribes `/gasto 500 almuerzo` el bot entiende **500 bolívares**, consulta la tasa del día y lo **guarda en dólares**. Si pagaste en dólares, lo dices: `/gasto 20 dólares netflix`.
3. Abre **`presupuestos.json`** y ajusta los límites mensuales **en tu `MONEDA_BASE`** (dólares):
   ```json
   { "comida": 300, "transporte": 100, "entretenimiento": 80, ... }
   ```
4. Guarda (Ctrl + S).

> 🔒 El archivo `.env` está en `.gitignore`, así que **nunca** se sube a GitHub. No lo compartas.

### Paso 7. Instalar las librerías

En la terminal de VS Code (dentro de la carpeta del proyecto):

**Windows**
```bash
python -m venv venv
```
```bash
venv\Scripts\activate
```
```bash
pip install -r requirements.txt
```

**Mac**
```bash
python3 -m venv venv
```
```bash
source venv/bin/activate
```
```bash
pip install -r requirements.txt
```

Verás `(venv)` al inicio de la línea de la terminal: eso significa que el entorno está activo.
*Cada vez* que abras una terminal nueva, repite solo el comando `activate`.

> Si Windows dice que "la ejecución de scripts está deshabilitada", ejecuta una vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` en PowerShell, o usa la terminal **cmd** en vez de PowerShell.

### Paso 8. Probar el correo

```bash
python correo.py prueba
```
Debe decir `Correo de prueba enviado a ...` y te debe llegar un correo de **FinBot**.
Si sale `Username and Password not accepted`, revisa el paso 5 (contraseña de aplicación).

### Paso 9. ¡Encender el bot! 🚀

```bash
python bot.py
```
Debe aparecer `✅ FinBot está encendido`. Ahora abre Telegram, busca tu bot por su usuario y escríbele `/start`.

> ⚠️ El bot funciona **solo mientras la terminal está abierta** y el computador encendido con internet. Para apagarlo presiona **Ctrl + C**.

(Opcional) `/start` te muestra tu **chat_id**. Si lo pones en `USUARIOS_PERMITIDOS=` dentro del `.env`, solo tú podrás usar el bot.

---

## 💬 Comandos del bot

| Comando | Ejemplo | Qué pasa |
|---------|---------|----------|
| `/gasto` | `/gasto 500 almuerzo` | Sin moneda → bolívares (`MONEDA_ENTRADA`). Convierte a dólares y detecta la categoría (comida). |
| `/gasto` en bolívares | `/gasto 300 bs farmacia` | También vale `Bs.`, `bolívares`, `VES` o `300bs`. |
| `/gasto` en dólares | `/gasto 20 dólares netflix` | También vale `USD` o `20usd`. No convierte nada. |
| texto libre | `gasté 800 en ridery` | Se interpreta como gasto (transporte, 800 Bs). |
| `/ingreso` | `/ingreso 1500 USD salario` | Registra un ingreso. |
| `/resumen` | | Balance del mes y barras de presupuesto. |
| `/presupuesto` | | Muestra tus límites. |
| `/reporte` | | Genera un Excel, **lo envía a tu correo** y también al chat. |
| `/correos` | | **Lee tu Gmail**, busca notificaciones de compra del banco y las registra. |
| `/borrar` | | Elimina el último movimiento (útil si te equivocas). |

**Formatos de monto aceptados:** `500`, `1.500`, `1.500,50`, `15.50`, `15,50`, `25k`, `$500`.

> ⚠️ El símbolo `$` **no** indica dólares: `$500 almuerzo` se toma como 500 bolívares (la moneda de entrada). Para dólares escribe `dólares`, `USD` o `usd`.
>
> 💱 La tasa viene de open.er-api.com. Antes de presentar, compara la tasa que muestra el bot con la del día (BCV) para saber cuál está usando.

### Probar la lectura de correos del banco (`/correos`)

El bot busca correos de los **últimos 3 días** cuyo **asunto** contenga la palabra `Compra` (configurable con `FILTRO_ASUNTO_BANCO`), y saca el monto y el comercio del texto. Para probarlo puedes hacer cualquiera de estas dos cosas:

- **Opción A (más realista):** desde otro correo o desde tu celular, envía a tu Gmail un mensaje con
  - Asunto: `Compra aprobada`
  - Cuerpo: `Banco Demo le informa: Compra aprobada por Bs. 1.250,00 en FARMATODO el 11/12/2026. Tarjeta *1234.`
- **Opción B (automática):** en una segunda terminal ejecuta
  ```bash
  python correo.py banco 1250 FARMATODO
  ```

Luego escribe `/correos` en Telegram. Cada correo se procesa una sola vez: si lo vuelves a pedir, dice que no hay nuevos.

---

## ✅ Pruebas automáticas (opcional)

```bash
pip install pytest
```
```bash
python -m pytest -q
```
Prueban la lectura de montos, las categorías, las reglas, la lectura de correos del banco y el almacenamiento (20 pruebas).

---

## 🆘 Problemas comunes

| Error | Solución |
|-------|----------|
| `python no se reconoce como comando` | Reinstala Python marcando **Add to PATH** (paso 1), o en Mac usa `python3`. |
| `ModuleNotFoundError: No module named 'telegram'` | No activaste el entorno: ejecuta el comando `activate` del paso 7. |
| `❌ Falta configurar en el archivo .env` | El archivo no se llama exactamente `.env` o le faltan valores (paso 6). |
| `InvalidToken` / `Unauthorized` | Token de Telegram mal copiado. Pídelo de nuevo a @BotFather con `/token`. |
| `Username and Password not accepted` | Usa la **contraseña de aplicación** de 16 letras, no tu contraseña normal. |
| `Conflict: terminated by other getUpdates` | Tienes el bot abierto en dos terminales. Cierra una. |
| El bot no responde | Revisa que la terminal siga abierta mostrando `FinBot está encendido`. |
| `/correos` no encuentra nada | El asunto debe contener `Compra` y el correo debe estar en la Bandeja de entrada (no en Spam). |

Consulta **[GUIA_PRESENTACION.md](GUIA_PRESENTACION.md)** para el guion de la demostración en vivo.
