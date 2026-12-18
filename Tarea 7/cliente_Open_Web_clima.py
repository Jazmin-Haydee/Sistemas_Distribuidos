import requests

API_REST_URL = "http://127.0.0.1:5000/api/ciudad"


def mostrar_respuesta_integrada(data):
    print("\n=== Resultado Integrado ===")
    print("Ciudad:", data.get("ciudad"))
    print("País:", data.get("pais"))
    print("Población:", data.get("poblacion"))

    coords = data.get("coordenadas") or {}
    print(f"Coordenadas: lat={coords.get('latitud')}, lon={coords.get('longitud')}")

    clima = data.get("clima") or {}
    print(f"Clima: {clima.get('temperatura')} °C - {clima.get('descripcion')}")

    wiki = data.get("wikipedia") or {}
    if wiki.get("descripcion"):
        print(f"Wikipedia ({wiki.get('titulo')}): {wiki.get('descripcion')}")
        if wiki.get("url"):
            print("URL:", wiki.get("url"))
    else:
        print("Wikipedia: Información no disponible")

    print("Fuentes disponibles:", ", ".join(data.get("fuentes_disponibles") or []) or "Ninguna")
    avisos = data.get("avisos") or []
    if avisos:
        print("Avisos:")
        for aviso in avisos:
            print("  -", aviso)


def consultar_ciudad_consola(nombre_ciudad, timeout=15):
    try:
        resp = requests.get(API_REST_URL, params={"nombre": nombre_ciudad}, timeout=timeout)
        cuerpo = resp.json()

        if resp.status_code == 200:
            mostrar_respuesta_integrada(cuerpo)
        elif resp.status_code == 400:
            print("Aviso de validación (HTTP 400):", cuerpo.get("error"))
        elif resp.status_code == 404:
            print("Ciudad no encontrada (HTTP 404):", cuerpo.get("error"))
            if isinstance(cuerpo.get("detalle"), dict):
                for aviso in cuerpo["detalle"].get("avisos") or []:
                    print("  -", aviso)
        else:
            print(f"Error del servidor (HTTP {resp.status_code}):", cuerpo.get("error", cuerpo))
    except requests.exceptions.ConnectionError:
        print("Error de conexión: no se pudo conectar con el servidor en http://127.0.0.1:5000.")
    except requests.exceptions.Timeout:
        print("Error: se agotó el tiempo de espera al consultar la API REST.")
    except Exception as e:
        print("Error inesperado en el cliente de consola:", e)


if __name__ == "__main__":
    print("=== Cliente de Consola: GeoNames + OpenWeather + Wikipedia ===")
    ciudad = input("Escribe el nombre de la ciudad (ej. Oaxaca, Puebla, CiudadXYZ999): ")
    consultar_ciudad_consola(ciudad)