import requests

BASE_URL = "http://localhost:5000"
rutas = ["/hola", "/comprar", "/pagar", "/buscar"]

for ruta in rutas:
    url = f"{BASE_URL}{ruta}"
    respuesta = requests.get(url)

    if respuesta.status_code == 200:
        datos = respuesta.json()
        print("Respuesta del servidor:", datos["mensaje"])
    else:
        print("Error al contactar el servidor:", respuesta.status_code)