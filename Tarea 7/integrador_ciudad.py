import os
from urllib.parse import quote
import requests

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
GEONAMES_USERNAME = os.getenv("GEONAMES_USERNAME", "")

GEONAMES_URL = os.getenv("GEONAMES_URL", "http://api.geonames.org/searchJSON")
OPENWEATHER_URL = os.getenv("OPENWEATHER_URL", "https://api.openweathermap.org/data/2.5/weather")
WIKIPEDIA_URL = os.getenv("WIKIPEDIA_URL", "https://es.wikipedia.org/api/rest_v1/page/summary")


def _consultar_geonames(nombre_ciudad, timeout=10):
    if not GEONAMES_USERNAME:
        return None, "Falta configurar GEONAMES_USERNAME en variables de entorno"

    params = {
        "q": nombre_ciudad,
        "maxRows": 1,
        "featureClass": "P",
        "lang": "es",
        "username": GEONAMES_USERNAME,
    }
    resp = requests.get(GEONAMES_URL, params=params, timeout=timeout)
    if resp.status_code in (401, 403, 429):
        return None, f"GeoNames rechazó la solicitud o alcanzó límite (HTTP {resp.status_code})"
    resp.raise_for_status()

    data = resp.json()
    if "status" in data and "message" in data["status"]:
        return None, f"GeoNames reportó un error: {data['status']['message']}"

    geonames = data.get("geonames") or []
    if not geonames:
        return None, "Ciudad no localizada en GeoNames"

    item = geonames[0]
    lat = item.get("lat")
    lng = item.get("lng")
    poblacion = item.get("population")
    pais = item.get("countryName")
    ciudad = item.get("name")

    avisos_parciales = []
    if poblacion is None:
        avisos_parciales.append("Dato 'poblacion' no disponible en GeoNames")
    if lat is None or lng is None:
        avisos_parciales.append("Coordenadas incompletas en GeoNames")

    return {
        "ciudad": ciudad,
        "pais": pais,
        "poblacion": poblacion,
        "coordenadas": {
            "latitud": float(lat) if lat is not None else None,
            "longitud": float(lng) if lng is not None else None,
        },
        "_avisos": avisos_parciales,
    }, None


def _consultar_openweather(nombre_ciudad, coords=None, timeout=10):
    if not OPENWEATHER_API_KEY:
        return None, "Falta configurar OPENWEATHER_API_KEY en variables de entorno"

    params = {
        "units": "metric",
        "lang": "es",
        "appid": OPENWEATHER_API_KEY,
    }
    if coords and coords.get("latitud") is not None and coords.get("longitud") is not None:
        params["lat"] = coords["latitud"]
        params["lon"] = coords["longitud"]
    else:
        params["q"] = nombre_ciudad

    resp = requests.get(OPENWEATHER_URL, params=params, timeout=timeout)
    if resp.status_code in (401, 403, 429):
        return None, f"OpenWeather rechazó la solicitud o alcanzó límite (HTTP {resp.status_code})"
    if resp.status_code == 404:
        return None, "Ciudad no encontrada en OpenWeather"
    resp.raise_for_status()

    data = resp.json()
    if str(data.get("cod")) == "404":
        return None, "Ciudad no encontrada en OpenWeather"

    main = data.get("main") or {}
    weather_list = data.get("weather") or []
    temp = main.get("temp")
    desc = weather_list[0].get("description") if weather_list else None

    avisos_parciales = []
    if temp is None:
        avisos_parciales.append("Dato 'temperatura' no disponible en OpenWeather")
    if not desc:
        avisos_parciales.append("Dato 'descripcion' del clima no disponible en OpenWeather")

    return {
        "temperatura": temp,
        "descripcion": desc,
        "_avisos": avisos_parciales,
    }, None


def _consultar_wikipedia(nombre_ciudad, timeout=10):
    titulo_url = quote(nombre_ciudad.strip().replace(" ", "_"))
    url = f"{WIKIPEDIA_URL}/{titulo_url}"
    headers = {"User-Agent": "Practica7SistemasDistribuidos/1.0"}

    resp = requests.get(url, headers=headers, timeout=timeout)
    if resp.status_code in (401, 403, 429):
        return None, f"Wikipedia rechazó la solicitud o alcanzó límite (HTTP {resp.status_code})"
    if resp.status_code == 404:
        return None, "Información no disponible en Wikipedia"
    resp.raise_for_status()

    data = resp.json()
    extracto = data.get("extract")
    titulo = data.get("title")
    page_url = (data.get("content_urls") or {}).get("desktop", {}).get("page")

    if not extracto:
        return None, "Wikipedia no tiene resumen disponible para esta consulta"

    return {
        "titulo": titulo,
        "descripcion": extracto,
        "url": page_url,
    }, None


def integrar_ciudad(nombre_ciudad, timeout=10):
    avisos = []
    fuentes_disponibles = []

    geo_data = None
    clima_data = None
    wiki_data = None

    # 1. GeoNames
    try:
        geo_data, err_geo = _consultar_geonames(nombre_ciudad, timeout=timeout)
        if err_geo:
            avisos.append(err_geo)
        else:
            fuentes_disponibles.append("GeoNames")
            avisos.extend(geo_data.pop("_avisos", []))
    except requests.exceptions.Timeout:
        avisos.append("Se agotó el tiempo de espera (timeout) al consultar GeoNames")
    except requests.exceptions.ConnectionError:
        avisos.append("No fue posible establecer conexión con GeoNames")
    except requests.exceptions.RequestException as e:
        avisos.append(f"Error de red en GeoNames: {e}")

    # Si GeoNames se consultó y explícitamente no encontró la ciudad, evitamos consultar clima con coordenadas inválidas
    ciudad_no_encontrada_en_geo = any("no localizada en GeoNames" in a for a in avisos)

    # 2. OpenWeather
    if ciudad_no_encontrada_en_geo:
        avisos.append("No se consultó OpenWeather porque la ciudad no cuenta con coordenadas válidas")
    else:
        try:
            coords = geo_data.get("coordenadas") if geo_data else None
            clima_data, err_clima = _consultar_openweather(nombre_ciudad, coords=coords, timeout=timeout)
            if err_clima:
                avisos.append(err_clima)
            else:
                fuentes_disponibles.append("OpenWeather")
                avisos.extend(clima_data.pop("_avisos", []))
        except requests.exceptions.Timeout:
            avisos.append("Se agotó el tiempo de espera (timeout) al consultar OpenWeather")
        except requests.exceptions.ConnectionError:
            avisos.append("No fue posible establecer conexión con OpenWeather")
        except requests.exceptions.RequestException as e:
            avisos.append(f"Error de red en OpenWeather: {e}")

    # 3. Wikipedia (se consulta de forma independiente para que falle sin tumbar lo demás)
    try:
        wiki_data, err_wiki = _consultar_wikipedia(nombre_ciudad, timeout=timeout)
        if err_wiki:
            avisos.append(err_wiki)
        else:
            fuentes_disponibles.append("Wikipedia")
    except requests.exceptions.Timeout:
        avisos.append("Se agotó el tiempo de espera (timeout) al consultar Wikipedia")
    except requests.exceptions.ConnectionError:
        avisos.append("No fue posible establecer conexión con Wikipedia")
    except requests.exceptions.RequestException as e:
        avisos.append(f"Error de red en Wikipedia: {e}")

    # Determinar si la ciudad fue localizada en al menos una fuente geográfica/climática
    localizada = bool(geo_data or clima_data)

    resultado = {
        "ciudad": (geo_data or {}).get("ciudad") or nombre_ciudad,
        "pais": (geo_data or {}).get("pais"),
        "poblacion": (geo_data or {}).get("poblacion"),
        "coordenadas": (geo_data or {}).get("coordenadas") or {"latitud": None, "longitud": None},
        "clima": clima_data if clima_data else {"temperatura": None, "descripcion": None},
        "wikipedia": wiki_data if wiki_data else {"titulo": None, "descripcion": None, "url": None},
        "fuentes_disponibles": fuentes_disponibles,
        "avisos": avisos,
    }

    return localizada, resultado