# load_balancer.py
from flask import Flask, jsonify, Response
import sys
import requests

app = Flask(__name__)

# Servidores detrás de cada balanceador
BALANCERS = {
    "BalanceadorEstadosUnidos": [
        {"name": "ServerEstadosUnidos-A", "url": "http://localhost:6001", "connections": 0},
        {"name": "ServerEstadosUnidos-B", "url": "http://localhost:6002", "connections": 0},
    ],
    "BalanceadorEuropa": [
        {"name": "ServerEuropa-A", "url": "http://localhost:7001", "connections": 0},
        {"name": "ServerEuropa-B", "url": "http://localhost:7002", "connections": 0},
    ],
}

# Parámetro de entrada para elegir balanceador
BALANCER_NAME = sys.argv[1] if len(sys.argv) > 1 else "BalanceadorEstadosUnidos"


def least_connections(servers):
    """Selecciona el servidor con menos conexiones activas."""
    return min(servers, key=lambda s: s["connections"])


def release_connection(server):
    """Disminuye el contador de conexiones cuando termina la request."""
    server["connections"] = max(0, server["connections"] - 1)


def try_servers(path, stream=False):
    """
    Intenta conectar con los servidores de un balanceador en orden de menos carga.
    Si uno falla, prueba con el siguiente hasta quedarse sin servidores.
    """
    servers = BALANCERS[BALANCER_NAME].copy()
    tried = []

    while servers:
        server = least_connections(servers)
        servers.remove(server)
        server["connections"] += 1
        tried.append(server["name"])
        print(f"[{BALANCER_NAME}] Intentando {path} → {server['name']}")

        try:
            response = requests.get(f"{server['url']}{path}", stream=stream, timeout=5)
            if response.status_code == 200:
                print(f"[{BALANCER_NAME}] ✅ Conexión exitosa con {server['name']}")
                return response
            else:
                print(f"[{BALANCER_NAME}] ⚠️ {server['name']} devolvió {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[{BALANCER_NAME}] ❌ Error en {server['name']}: {e}")
        finally:
            release_connection(server)

    print(f"[{BALANCER_NAME}] ❌ Ningún servidor disponible. Intentados: {tried}")
    return None


@app.route("/songs")
def get_songs():
    """Devuelve lista de canciones desde el servidor disponible con menos carga."""
    response = try_servers("/songs", stream=False)
    if response:
        return jsonify(response.json()), response.status_code
    return {"error": "Ningún servidor disponible"}, 503


@app.route("/song/<int:song_id>")
def get_song(song_id):
    """Devuelve un archivo de canción desde el servidor disponible con menos carga."""
    response = try_servers(f"/song/{song_id}", stream=True)
    if response:
        return Response(
            response.iter_content(chunk_size=1024),
            content_type=response.headers.get("Content-Type", "audio/mpeg")
        )
    return {"error": "Ningún servidor disponible"}, 503


if __name__ == "__main__":
    port_map = {
        "BalanceadorEstadosUnidos": 5001,
        "BalanceadorEuropa": 5002,
    }
    port = port_map.get(BALANCER_NAME, 5000)
    print(f"⚖️  Iniciando {BALANCER_NAME} en el puerto {port}...")
    app.run(host="0.0.0.0", port=port)


if __name__ == "__main__":
    port_map = {
        "BalanceadorEstadosUnidos": 5001,
        "BalanceadorEuropa": 5002,
    }
    port = port_map.get(BALANCER_NAME, 5000)
    print(f"⚖️  Iniciando {BALANCER_NAME} en el puerto {port}...")
    app.run(host="0.0.0.0", port=port)
