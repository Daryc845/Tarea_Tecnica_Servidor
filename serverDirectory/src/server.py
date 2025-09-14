from flask import Flask, send_file, jsonify
import sys
import os

app = Flask(__name__)

# Class Song to store metadata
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

# Server name passed as an argument
SERVER_NAME = sys.argv[1] if len(sys.argv) > 1 else "Server"

@app.route("/songs")
def get_songs():
    """Return the list of songs available on this server."""
    return jsonify([{"id": s.id, "name": s.name} for s in songs])

@app.route("/song/<int:song_id>")
def get_song(song_id):
    """Send a song file to the client."""
    song = next((s for s in songs if s.id == song_id), None)
    if song and os.path.exists(song.path):
        print(f"[{SERVER_NAME}] Sending {song.name} to client")
        return send_file(song.path, mimetype="audio/mpeg")
    return {"error": "Song not found"}, 404

if __name__ == "__main__":
    port_map = {
        "EstadosUnidos": 5001,
        "Europa": 5002,
        "Colombia": 5003,
    }
    port = port_map.get(SERVER_NAME, 5000)
    app.run(host="0.0.0.0", port=port)
