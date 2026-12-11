"""
MÓDULO 2 — PROCESAMIENTO Y VALIDACIÓN

Convierte un texto libre como:
    "20 USD almuerzo con amigos"
en una estructura de datos (diccionario / JSON):
    {"tipo": "gasto", "monto_original": 20.0, "moneda_original": "USD",
     "descripcion": "almuerzo con amigos", "categoria": "comida"}

También detecta la categoría automáticamente con palabras clave.
"""

import re
import unicodedata

# Monedas que el bot reconoce si las escribes en el mensaje
MONEDAS_CONOCIDAS = {
    "USD", "EUR", "COP", "MXN", "ARS", "CLP", "PEN", "BRL", "GBP", "VES", "BOB",
    "UYU", "PYG", "GTQ", "CRC", "DOP", "HNL", "NIO", "PAB", "CAD", "JPY", "CNY", "CHF",
}

# Formas comunes de escribir una moneda -> su código (se comparan sin tildes y en minúscula)
ALIAS_MONEDAS = {
    "bs": "VES", "bs.": "VES", "bss": "VES", "bs.s": "VES", "bs.s.": "VES",
    "bolivar": "VES", "bolivares": "VES",
    "dolar": "USD", "dolares": "USD", "us$": "USD",
    "euro": "EUR", "euros": "EUR",
}

# Palabras clave para clasificar cada gasto (sin tildes y en minúscula)
CATEGORIAS = {
    "comida": {
        "almuerzo", "desayuno", "cena", "comida", "restaurante", "rappi", "mercado",
        "supermercado", "cafe", "pizza", "hamburguesa", "domicilio", "panaderia",
        "starbucks", "mcdonalds", "ubereats", "snack", "onces", "pollo", "sushi", "helado",
        "arepa", "empanada", "cachapa", "panaderia", "pedidosya", "yummy", "charcuteria",
    },
    "transporte": {
        "uber", "taxi", "didi", "bus", "metro", "gasolina", "parqueadero", "peaje",
        "cabify", "pasaje", "transporte", "indriver", "vuelo", "estacionamiento",
        "ridery", "yummyrides", "mototaxi", "camionetica", "gasoil",
    },
    "entretenimiento": {
        "netflix", "spotify", "cine", "disney", "hbo", "juego", "videojuego", "concierto",
        "fiesta", "bar", "cerveza", "teatro", "youtube", "prime", "boleta",
    },
    "servicios": {
        "luz", "agua", "gas", "internet", "celular", "telefono", "arriendo", "alquiler",
        "renta", "energia", "plan", "factura", "recarga", "cantv", "movistar",
        "digitel", "movilnet", "condominio", "corpoelec", "hidrocapital", "netuno", "inter",
    },
    "salud": {
        "farmacia", "medico", "medicina", "medicamento", "drogueria", "doctor",
        "gimnasio", "gym", "odontologo", "eps", "seguro", "consulta", "examen",
        "farmatodo", "locatel", "farmacias",
    },
    "educacion": {
        "libro", "curso", "universidad", "matricula", "colegio", "udemy", "platzi",
        "fotocopias", "cuaderno", "semestre", "coursera", "taller",
    },
    "compras": {
        "ropa", "zapatos", "amazon", "mercadolibre", "tienda", "regalo", "tenis",
        "camisa", "falabella", "shein", "temu",
    },
}

# Palabras de relleno que se quitan al inicio de la descripción
PALABRAS_RELLENO = {
    "gaste", "pague", "compre", "recibi", "me", "pagaron", "en", "por", "para", "de",
}


def normalizar(texto: str) -> str:
    """Pasa a minúscula y quita tildes: 'Cafetería' -> 'cafeteria'."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def parsear_monto(texto: str) -> float:
    """
    Convierte un texto en número entendiendo formatos latinos:
      "25000" -> 25000   "25.000" -> 25000   "15.50" -> 15.5
      "1.234,56" -> 1234.56   "$45.000" -> 45000   "25k" -> 25000
    Lanza ValueError si no es un monto válido.
    """
    t = texto.strip().lower().replace("$", "").replace(" ", "")
    multiplicador = 1
    if t.endswith("k"):
        multiplicador, t = 1000, t[:-1]

    if not re.fullmatch(r"\d[\d.,]*", t):
        raise ValueError(f"'{texto}' no es un monto")

    if "." in t and "," in t:
        # El separador que aparece de último es el decimal
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")   # 1.234,56
        else:
            t = t.replace(",", "")                     # 1,234.56
    elif "." in t or "," in t:
        sep = "," if "," in t else "."
        partes = t.split(sep)
        if len(partes) > 2 or len(partes[-1]) == 3:
            t = t.replace(sep, "")                     # 25.000 -> miles
        else:
            t = t.replace(sep, ".")                    # 15,50 -> decimales

    valor = round(float(t) * multiplicador, 2)
    if valor <= 0:
        raise ValueError("El monto debe ser mayor que cero")
    return valor


def detectar_categoria(descripcion: str) -> str:
    """Busca palabras clave en la descripción. Si no encuentra ninguna -> 'otros'."""
    for palabra in re.findall(r"[a-z0-9]+", normalizar(descripcion)):
        candidatas = {palabra, palabra.rstrip("s")}  # "almuerzos" -> "almuerzo"
        for categoria, claves in CATEGORIAS.items():
            if candidatas & claves:
                return categoria
    return "otros"


def detectar_moneda(token: str):
    """'VES', 'bs', 'Bs.', 'bolívares', 'dólares', 'usd'... -> código de moneda (o None)."""
    t = normalizar(token).strip(",;:")
    if t.upper() in MONEDAS_CONOCIDAS:
        return t.upper()
    return ALIAS_MONEDAS.get(t) or ALIAS_MONEDAS.get(t.rstrip("."))


def interpretar_mensaje(texto: str, tipo: str, moneda_por_defecto: str) -> dict:
    """
    Recibe el texto que escribió el usuario y devuelve la transacción estructurada.
    tipo: "gasto" o "ingreso".
    moneda_por_defecto: la moneda que se asume si el mensaje no dice ninguna
                        (MONEDA_ENTRADA del .env, por ejemplo VES).
    """
    monto, moneda, resto = None, None, []

    for token in texto.split():
        if monto is None:
            # Monto pegado a la moneda: "500bs", "20usd"
            pegado = re.fullmatch(r"(\$?\d[\d.,]*k?)([A-Za-z$.]+)", token)
            if pegado and detectar_moneda(pegado.group(2)):
                try:
                    monto = parsear_monto(pegado.group(1))
                    moneda = moneda or detectar_moneda(pegado.group(2))
                    continue
                except ValueError:
                    pass
            try:
                monto = parsear_monto(token)
                continue
            except ValueError:
                pass
        if moneda is None and detectar_moneda(token):
            moneda = detectar_moneda(token)
            continue
        resto.append(token)

    if monto is None:
        raise ValueError(
            "No encontré el monto. Ejemplo: /gasto 25000 almuerzo  o  /gasto 20 USD netflix"
        )

    # Quita palabras de relleno del inicio: "gasté en uber" -> "uber"
    while resto and normalizar(resto[0]) in PALABRAS_RELLENO:
        resto.pop(0)
    descripcion = " ".join(resto).strip() or "sin descripción"

    categoria = detectar_categoria(descripcion) if tipo == "gasto" else "ingreso"

    return {
        "tipo": tipo,
        "monto_original": monto,
        "moneda_original": moneda or moneda_por_defecto,
        "descripcion": descripcion,
        "categoria": categoria,
    }
