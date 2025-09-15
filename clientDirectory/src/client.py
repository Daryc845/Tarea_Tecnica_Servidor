import requests
import os
import threading
import pygame

CACHE_DIR = "clientDirectory/data"
CDN_URL = "http://localhost:8000"  # 🔹 Cliente solo habla con el CDN

# Inicializar pygame mixer
pygame.mixer.init()

# Variable global para el hilo de reproducción
play_thread = None
stop_flag = False


def play_song(file_path):
    """Reproduce una canción en loop hasta que el usuario decida detenerla."""
    global stop_flag
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.play()
    print("▶️ Reproduciendo... (escribe 'stop' para detener)")

    while pygame.mixer.music.get_busy() and not stop_flag:
        pygame.time.Clock().tick(10)

    pygame.mixer.music.stop()


# Ask the user for their location (sent to CDN)
try:
    lat = float(input("Ingresa tu latitud: "))
    lon = float(input("Ingresa tu longitud: "))
    user_location = (lat, lon)
except ValueError:
    print("❌ Valores no válidos. Por favor ingresa valores numéricos para latitud y longitud.")
    exit(1)

# Main loop
while True:
    try:
        # Ask CDN for songs, sending location
        response = requests.get(
            f"{CDN_URL}/songs",
            params={"lat": user_location[0], "lon": user_location[1]},
            timeout=20
        )
        if response.status_code != 200:
            print("⚠️ CDN no responde.")
            break
        songs = response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ No puede conectar a CDN: {e}")
        break

    # Show song menu
    print("\n🎶 Canciones disponibles:")
    for s in songs:
        print(f"{s['id']}. {s['name']}")
    print("0. ❌ Exit")

    try:
        choice = int(input("\nIngresa el ID de la canción que quieres descargar y reproducir: "))
    except ValueError:
        print("❌ Selección no válida. Debe ser un número.")
        continue

    if choice == 0:
        print("👋 Saliendo del programa...")
        break

    selected = next((s for s in songs if s["id"] == choice), None)
    if not selected:
        print("❌ ID de canción inválido.")
        continue

    filename = f"{selected['id']}_{selected['name'].replace(' ', '_')}.mp3"
    cache_path = os.path.join(CACHE_DIR, filename)

    # Check cache
    if not os.path.exists(cache_path):
        # Try downloading from CDN
        song_url = f"{CDN_URL}/song/{selected['id']}"
        try:
            print(f"⬇️ Descargando '{selected['name']}' desde CDN...")
            response = requests.get(
                song_url,
                params={"lat": user_location[0], "lon": user_location[1]},
                timeout=10
            )
            if response.status_code == 200:
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(cache_path, "wb") as f:
                    f.write(response.content)
                print(f"✅ '{selected['name']}' descargada satisfactoriamente via CDN")
            else:
                print(f"⚠️ No es posible descargar '{selected['name']}' (CDN error {response.status_code})")
                continue
        except requests.exceptions.RequestException as e:
            print(f"❌ Error descargando desde CDN: {e}")
            continue
    else:
        print(f"🎶 '{selected['name']}' ya se encuentra en cache local.")

    # Lanzar reproducción en un hilo
    stop_flag = False
    play_thread = threading.Thread(target=play_song, args=(cache_path,))
    play_thread.start()

    # Permitir al usuario detener la canción
    while True:
        cmd = input(">> ")
        if cmd.lower() == "stop":
            stop_flag = True
            if play_thread.is_alive():
                play_thread.join()
            print("⏹️ Reproducción detenida.")
            break
