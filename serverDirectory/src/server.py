# server.py
from flask import Flask, send_file, jsonify
import sys
import os

app = Flask(__name__)

# Clase Song para manejar metadatos
class Song:
    def __init__(self, song_id, name, path):
        self.id = song_id
        self.name = name
        self.path = path

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")

songs = [
    Song(1, "No pude olvidarte - Binomio de Oro de America", os.path.join(DATA_DIR, "1.mp3")),
    Song(2, "Flow Cabrón - Arcangel, Tali", os.path.join(DATA_DIR, "2.mp3")),
    Song(3, "Cariñito sin mi - Pastor Lopez y su Combo", os.path.join(DATA_DIR, "3.mp3")),
    Song(4, "Loco Paranoico - Silvestre Dangond & Rolando Ochoa", os.path.join(DATA_DIR, "4.mp3")),
    Song(5, "orioN - Bosa, Elena Rose", os.path.join(DATA_DIR, "5.mp3")),
]

SERVER_NAME = sys.argv[1] if len(sys.argv) > 1 else "Server"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 6000

@app.route("/songs")
def get_songs():
    """Devuelve la lista de canciones disponibles en este servidor."""
    return jsonify([{"id": s.id, "name": s.name} for s in songs])

@app.route("/song/<int:song_id>")
def get_song(song_id):
    """Devuelve un archivo de canción al cliente."""
    song = next((s for s in songs if s.id == song_id), None)
    if song and os.path.exists(song.path):
        print(f"[{SERVER_NAME}] Enviando {song.name} al cliente")
        return send_file(song.path, mimetype="audio/mpeg")
    return {"error": "Canción no encontrada"}, 404

if __name__ == "__main__":
    print(f"🎵 Iniciando {SERVER_NAME} en el puerto {PORT}...")
    app.run(host="0.0.0.0", port=PORT)
