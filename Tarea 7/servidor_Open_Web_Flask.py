from flask import Flask, jsonify, render_template_string, request
from integrador_ciudad import integrar_ciudad

app = Flask(__name__)

HTML_APP_WEB = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Práctica 7 - Integrador de Ciudad</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; }
    input, button { padding: 0.5rem; font-size: 1rem; }
    .card { border: 1px solid #ccc; border-radius: 8px; padding: 1rem; margin-top: 1rem; background: #fafafa; }
    .aviso { color: #8a4b08; background: #fff4e5; padding: 0.5rem; border-radius: 4px; margin-top: 0.5rem; }
    .error { color: #9b1c1c; background: #fde8e8; padding: 0.75rem; border-radius: 4px; margin-top: 1rem; }
    pre { background: #1e1e1e; color: #d4d4d4; padding: 0.75rem; border-radius: 6px; overflow-x: auto; }
  </style>
</head>
<body>
  <h1>Consulta Integrada de Ciudad</h1>
  <form method="get" action="/">
    <input type="text" name="nombre" value="{{ nombre }}" placeholder="Ej. Oaxaca, Puebla">
    <button type="submit">Consultar</button>
  </form>

  {% if error_msg %}
    <div class="error"><strong>HTTP {{ status_code }}:</strong> {{ error_msg }}</div>
  {% endif %}

  {% if datos %}
    <div class="card">
      <h2>{{ datos.ciudad }}{% if datos.pais %}, {{ datos.pais }}{% endif %}</h2>
      <p><strong>Población:</strong> {{ datos.poblacion if datos.poblacion is not none else "No disponible" }}</p>
      <p><strong>Coordenadas:</strong> Lat {{ datos.coordenadas.latitud }}, Lon {{ datos.coordenadas.longitud }}</p>
      <p><strong>Clima:</strong>
        {% if datos.clima.temperatura is not none or datos.clima.descripcion %}
          {{ datos.clima.temperatura }} °C — {{ datos.clima.descripcion or "Sin descripción" }}
        {% else %}
          No disponible
        {% endif %}
      </p>
      <p><strong>Wikipedia:</strong>
        {% if datos.wikipedia.descripcion %}
          <strong>{{ datos.wikipedia.titulo }}:</strong> {{ datos.wikipedia.descripcion }}
          {% if datos.wikipedia.url %}<br><a href="{{ datos.wikipedia.url }}" target="_blank">Ver artículo</a>{% endif %}
        {% else %}
          Información no disponible
        {% endif %}
      </p>
      <p><strong>Fuentes disponibles:</strong> {{ ", ".join(datos.fuentes_disponibles) if datos.fuentes_disponibles else "Ninguna" }}</p>
      {% if datos.avisos %}
        <div class="aviso">
          <strong>Avisos:</strong>
          <ul>
            {% for a in datos.avisos %}<li>{{ a }}</li>{% endfor %}
          </ul>
        </div>
      {% endif %}
    </div>
    <h3>JSON normalizado</h3>
    <pre>{{ json_formateado }}</pre>
  {% endif %}
</body>
</html>
"""


@app.route("/clima", methods=["GET"])
def obtener_clima():
    ciudad_id = request.args.get("id")
    datos = {
        "3995465": {
            "name": "Monterrey",
            "main": {"temp": 25},
            "weather": [{"main": "Haze"}],
            "cod": 200,
        },
        "3530597": {
            "name": "CDMX",
            "main": {"temp": 22},
            "weather": [{"main": "Clear"}],
            "cod": 200,
        },
    }
    return jsonify(datos.get(ciudad_id, {"cod": 404, "message": "Ciudad no encontrada"}))


@app.route("/api/ciudad", methods=["GET"])
def api_ciudad():
    nombre = (request.args.get("nombre") or "").strip()
    if not nombre:
        return jsonify({
            "error": "El parámetro 'nombre' es obligatorio y no puede estar vacío."
        }), 400

    try:
        localizada, payload = integrar_ciudad(nombre)
        if not localizada:
            return jsonify({
                "error": f"No se pudo localizar la ciudad '{nombre}'.",
                "detalle": payload,
            }), 404

        return jsonify(payload), 200
    except Exception as exc:
        return jsonify({
            "error": "Error interno no controlado en el servicio integrador.",
            "detalle": str(exc),
        }), 500


@app.route("/", methods=["GET"])
def app_web():
    import json
    nombre = request.args.get("nombre")
    if nombre is None:
        return render_template_string(HTML_APP_WEB, nombre="", datos=None, error_msg=None, status_code=200, json_formateado="")

    nombre_limpio = nombre.strip()
    if not nombre_limpio:
        return render_template_string(
            HTML_APP_WEB,
            nombre=nombre,
            datos=None,
            error_msg="El parámetro 'nombre' es obligatorio y no puede estar vacío.",
            status_code=400,
            json_formateado="",
        ), 400

    try:
        localizada, payload = integrar_ciudad(nombre_limpio)
        if not localizada:
            return render_template_string(
                HTML_APP_WEB,
                nombre=nombre_limpio,
                datos=payload,
                error_msg=f"No se pudo localizar la ciudad '{nombre_limpio}'.",
                status_code=404,
                json_formateado=json.dumps(payload, indent=2, ensure_ascii=False),
            ), 404

        return render_template_string(
            HTML_APP_WEB,
            nombre=nombre_limpio,
            datos=payload,
            error_msg=None,
            status_code=200,
            json_formateado=json.dumps(payload, indent=2, ensure_ascii=False),
        ), 200
    except Exception as exc:
        return render_template_string(
            HTML_APP_WEB,
            nombre=nombre_limpio,
            datos=None,
            error_msg=f"Error interno no controlado: {exc}",
            status_code=500,
            json_formateado="",
        ), 500


if __name__ == "__main__":
    app.run(port=5000, debug=True)