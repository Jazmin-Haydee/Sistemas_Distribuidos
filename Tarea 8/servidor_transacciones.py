from flask import Flask, jsonify, request

app = Flask(__name__)

# Saldo simulado en memoria para pruebas (puedes cambiarlo o agregar tarjetas)
SALDOS_TARJETAS = {
    "123456789": 5000.0,
}

# Inventario simulado en memoria: id_producto -> stock
INVENTARIO_PRODUCTOS = {
    101: 20,
}


def validar_pagar(numero_tarjeta, monto, nombre, codigo_cvv):
    tarjeta = str(numero_tarjeta).strip()
    titular = str(nombre).strip()
    cvv = str(codigo_cvv).strip()

    try:
        monto_val = float(monto)
    except (TypeError, ValueError):
        return False, "Monto inválido"

    if monto_val <= 0 or not titular:
        return False, "Datos incompletos o monto no positivo"

    if not (cvv.isdigit() and len(cvv) in (3, 4)):
        return False, "CVV inválido"

    saldo = SALDOS_TARJETAS.get(tarjeta, 0.0)
    if saldo < monto_val:
        return False, "Fondos insuficientes"

    SALDOS_TARJETAS[tarjeta] = round(saldo - monto_val, 2)
    return True, f"Pago aprobado. Saldo restante: {SALDOS_TARJETAS[tarjeta]}"


def validar_comprar(id_producto, precio, numero_productos, total):
    try:
        prod_id = int(id_producto)
        cantidad = int(numero_productos)
        precio_val = float(precio)
        total_val = float(total)
    except (TypeError, ValueError):
        return False, "Parámetros numéricos inválidos"

    if cantidad <= 0 or precio_val <= 0 or total_val <= 0:
        return False, "Valores deben ser mayores que cero"

    if round(precio_val * cantidad, 2) != round(total_val, 2):
        return False, "El total no coincide con precio * numero_productos"

    stock = INVENTARIO_PRODUCTOS.get(prod_id, 0)
    if stock < cantidad:
        return False, "Stock insuficiente"

    INVENTARIO_PRODUCTOS[prod_id] = stock - cantidad
    return True, f"Compra registrada. Stock restante de {prod_id}: {INVENTARIO_PRODUCTOS[prod_id]}"


@app.route("/api/pagar", methods=["POST"])
def api_pagar():
    data = request.get_json(silent=True) or {}
    requeridos = ("numero_tarjeta", "monto", "nombre", "codigo_CVV")
    if not all(k in data for k in requeridos):
        return jsonify({"exito": False, "error": "Faltan parámetros requeridos"}), 400

    exito, detalle = validar_pagar(
        data["numero_tarjeta"],
        data["monto"],
        data["nombre"],
        data["codigo_CVV"],
    )
    return jsonify({"exito": exito, "detalle": detalle}), 200


@app.route("/api/comprar", methods=["POST"])
def api_comprar():
    data = request.get_json(silent=True) or {}
    requeridos = ("id_producto", "precio", "numero_productos", "total")
    if not all(k in data for k in requeridos):
        return jsonify({"exito": False, "error": "Faltan parámetros requeridos"}), 400

    exito, detalle = validar_comprar(
        data["id_producto"],
        data["precio"],
        data["numero_productos"],
        data["total"],
    )
    return jsonify({"exito": exito, "detalle": detalle}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)