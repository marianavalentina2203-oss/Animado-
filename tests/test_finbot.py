"""
Pruebas automáticas (opcional). Ejecutar con:  python -m pytest -q
No necesitan internet ni el .env: la API, Telegram y el correo se simulan.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import almacenamiento  # noqa: E402
from correo import extraer_compra  # noqa: E402
from procesador import detectar_categoria, interpretar_mensaje, parsear_monto  # noqa: E402
from reglas import evaluar_gasto  # noqa: E402


@pytest.mark.parametrize("texto,esperado", [
    ("25000", 25000), ("25.000", 25000), ("15.50", 15.5), ("15,50", 15.5),
    ("1.234,56", 1234.56), ("1,234.56", 1234.56), ("$45.000", 45000),
    ("25k", 25000), ("1.234.567", 1234567),
])
def test_parsear_monto(texto, esperado):
    assert parsear_monto(texto) == esperado


@pytest.mark.parametrize("texto", ["hola", "0", "-5", ""])
def test_parsear_monto_invalido(texto):
    with pytest.raises(ValueError):
        parsear_monto(texto)


def test_interpretar_mensaje_con_moneda():
    tx = interpretar_mensaje("20 usd netflix y palomitas", "gasto", "COP")
    assert tx == {"tipo": "gasto", "monto_original": 20.0, "moneda_original": "USD",
                  "descripcion": "netflix y palomitas", "categoria": "entretenimiento"}


def test_interpretar_mensaje_texto_libre():
    tx = interpretar_mensaje("gasté 12.000 en Uber al aeropuerto", "gasto", "COP")
    assert tx["monto_original"] == 12000
    assert tx["moneda_original"] == "COP"
    assert tx["descripcion"] == "Uber al aeropuerto"
    assert tx["categoria"] == "transporte"


@pytest.mark.parametrize("texto,monto,moneda,descripcion", [
    ("500 almuerzo", 500, "VES", "almuerzo"),              # sin moneda -> moneda de entrada
    ("$500 almuerzo", 500, "VES", "almuerzo"),
    ("300 bs farmacia", 300, "VES", "farmacia"),
    ("300 Bs. farmacia", 300, "VES", "farmacia"),
    ("1.500,50 bolívares mercado", 1500.5, "VES", "mercado"),
    ("500bs de almuerzo", 500, "VES", "almuerzo"),
    ("20 dólares netflix", 20, "USD", "netflix"),
    ("20 dolares netflix", 20, "USD", "netflix"),
    ("20usd netflix", 20, "USD", "netflix"),
    ("gasté 12k en uber", 12000, "VES", "uber"),
])
def test_monedas_venezuela(texto, monto, moneda, descripcion):
    tx = interpretar_mensaje(texto, "gasto", "VES")
    assert (tx["monto_original"], tx["moneda_original"], tx["descripcion"]) == (monto, moneda, descripcion)


def test_interpretar_mensaje_sin_monto():
    with pytest.raises(ValueError):
        interpretar_mensaje("almuerzo", "gasto", "COP")


def test_categorias():
    assert detectar_categoria("Almuerzos en la U") == "comida"
    assert detectar_categoria("gasolina") == "transporte"
    assert detectar_categoria("Droguería") == "salud"
    assert detectar_categoria("cosa rara") == "otros"


def test_reglas():
    tx = {"tipo": "gasto", "monto": 50, "moneda_base": "USD", "categoria": "comida",
          "descripcion": "x"}
    assert evaluar_gasto(tx, 100, 300, 500) == []
    assert [a["nivel"] for a in evaluar_gasto(tx, 250, 300, 500)] == ["advertencia"]
    alertas = evaluar_gasto(tx, 320, 300, 500)
    assert alertas[0]["nivel"] == "critica" and alertas[0]["enviar_correo"]
    tx["monto"] = 600
    assert len(evaluar_gasto(tx, 600, 300, 500)) == 2
    assert evaluar_gasto({**tx, "tipo": "ingreso"}, 0, 0, 500) == []


def test_extraer_compra_banco():
    c = extraer_compra("Compra aprobada . Banco Demo le informa: Compra aprobada por "
                       "$45.000 en RAPPI COLOMBIA el 11/12/2026. Tarjeta *1234.")
    assert c == {"monto": 45000.0, "moneda": None, "comercio": "RAPPI COLOMBIA"}
    c = extraer_compra("Compra en tu tarjeta por USD 19,99 en Netflix.com")
    assert c["monto"] == 19.99 and c["moneda"] == "USD"
    assert extraer_compra("Hola, ¿cómo estás?") is None
    c = extraer_compra("Mercantil: Compra por Bs. 1.250,00 en FARMATODO CHACAO el 11/12")
    assert c == {"monto": 1250.0, "moneda": "VES", "comercio": "FARMATODO CHACAO"}
    c = extraer_compra("Compra aprobada . Banco Demo le informa: Compra aprobada por "
                       "45000 VES en RAPPI el 11/12/2026. Tarjeta *1234.")
    assert c == {"monto": 45000.0, "moneda": "VES", "comercio": "RAPPI"}


def test_almacenamiento(tmp_path, monkeypatch):
    monkeypatch.setattr(almacenamiento, "ARCHIVO_TRANSACCIONES", tmp_path / "t.csv")
    base = {"chat_id": 1, "moneda_base": "USD", "tasa": 1.0, "origen": "telegram",
            "moneda_original": "USD", "descripcion": "x"}
    almacenamiento.guardar_transaccion({**base, "tipo": "gasto", "monto": 40,
                                        "monto_original": 40, "categoria": "comida"})
    almacenamiento.guardar_transaccion({**base, "tipo": "gasto", "monto": 10,
                                        "monto_original": 10, "categoria": "comida"})
    almacenamiento.guardar_transaccion({**base, "tipo": "ingreso", "monto": 100,
                                        "monto_original": 100, "categoria": "ingreso"})
    assert almacenamiento.gasto_mes_por_categoria(1) == {"comida": 50.0}
    assert almacenamiento.balance_mes(1)["balance"] == 50.0
    assert almacenamiento.borrar_ultima(1)["tipo"] == "ingreso"
    assert almacenamiento.balance_mes(1)["cantidad"] == 2
    assert almacenamiento.borrar_ultima(999) is None
