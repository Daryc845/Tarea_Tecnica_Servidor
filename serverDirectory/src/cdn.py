# cdn.py
from flask import Flask, jsonify, Response, request
import requests
from math import sqrt

app = Flask(__name__)

# Simulación de servidores detrás del CDN
servers = {
    "EstadosUnidos": {"location": (40.7, -74.0), "url": "http://localhost:5001"},
    "Europa": {"location": (48.8, 2.3), "url": "http://localhost:5002"}
}


def distance(p1, p2):
    return sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def ordered_servers(user_location):
    """Devuelve los servidores ordenados por cercanía"""
    return sorted(
        servers.items(),
        key=lambda kv: distance(user_location, kv[1]["location"])
    )

def get_user_location():
    """Lee lat/lon de los parámetros de la request"""
    try:
        lat = float(request.args.get("lat"))   # ahora es obligatorio que el cliente lo envíe
        lon = float(request.args.get("lon"))
        return (lat, lon)
    except (TypeError, ValueError):
        # Si vienen parámetros inválidos o no enviados, usar Bogotá
        return (4.6, -74.0)


@app.route("/songs")
def cdn_songs():
    user_location = get_user_location()
    print(f"[CDN] Ubicación del usuario: {user_location}")
    for name, server in ordered_servers(user_location):
        url = f"{server['url']}/songs"
        print(f"[CDN] Intentando conectar a {name} → {url}")
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print(f"[CDN] Conectado con éxito a {name}")
                data = response.json()  # ✅ Se cierra la respuesta aquí
                return jsonify(data), 200
            else:
                print(f"[CDN] Error {response.status_code} al conectar con {name}")
        except requests.exceptions.RequestException as e:
            print(f"[CDN] No se pudo conectar a {name}: {e}")

    print("[CDN] ❌ Ningún servidor disponible")
    return jsonify({"error": "Ningun servidor disponible"}), 503


@app.route("/song/<int:song_id>")
def cdn_song(song_id):
    user_location = get_user_location()
    for name, server in ordered_servers(user_location):
        url = f"{server['url']}/song/{song_id}"
        print(f"[CDN] Intentando conectar a {name} → {url}")
        try:
            response = requests.get(url, stream=True, timeout=4)
            if response.status_code == 200:
                print(f"[CDN] Conectado con éxito a {name}")
                return Response(
                    response.iter_content(chunk_size=1024),
                    content_type=response.headers.get("Content-Type", "audio/mpeg")
                )
            else:
                print(f"[CDN] Error {response.status_code} al conectar con {name}")
        except requests.exceptions.RequestException as e:
            print(f"[CDN] No se pudo conectar a {name}: {e}")

    print("[CDN] ❌ Ningún servidor disponible")
    return {"error": "No servers available"}, 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
