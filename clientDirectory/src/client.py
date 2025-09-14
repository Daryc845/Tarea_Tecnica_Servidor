import requests
from math import sqrt
import os
import time

# Approximate server locations (lat, lon)
servers = {
    "EstadosUnidos": {"location": (40.7, -74.0), "url": "http://localhost:5001"},
    "Europa": {"location": (48.8, 2.3), "url": "http://localhost:5002"},
    "Colombia": {"location": (4.6, -74.0), "url": "http://localhost:5003"},
}

CACHE_DIR = "clientDirectory/data"


# Function to calculate simple Euclidean distance
def distance(p1, p2):
    return sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


# Order servers by proximity to the user
def ordered_servers(user_location):
    return sorted(
        servers.keys(), key=lambda s: distance(user_location, servers[s]["location"])
    )


# Try to connect to the closest available server
def connect_to_server(user_location):
    for server in ordered_servers(user_location):
        base_url = servers[server]["url"]
        print(f"🌍 Trying to connect with server {server}...")

        try:
            response = requests.get(f"{base_url}/songs", timeout=5)
            if response.status_code == 200:
                songs = response.json()
                if not songs:
                    print(f"⚠️ No songs available on {server}")
                    continue
                print(f"✅ Connected to {server}")
                return server, base_url, songs
            else:
                print(f"⚠️ {server} responded with error {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ Could not connect with {server}: {e}")

    return None, None, None


# Ask the user for their location safely
try:
    lat = float(input("Enter your latitude: "))
    lon = float(input("Enter your longitude: "))
    user_location = (lat, lon)
except ValueError:
    print("❌ Invalid input. Please enter numeric values for latitude and longitude.")
    exit(1)


# Main loop
while True:
    server, base_url, songs = connect_to_server(user_location)

    if not server:
        print("🚨 No servers available at the moment. Exiting...")
        break

    # Show song menu
    print("\n🎶 Available songs:")
    for s in songs:
        print(f"{s['id']}. {s['name']}")
    print("0. ❌ Exit")

    try:
        choice = int(input("\nEnter the ID of the song you want to download: "))
    except ValueError:
        print("❌ Invalid choice. Must be a number.")
        continue

    if choice == 0:
        print("👋 Exiting program...")
        break

    selected = next((s for s in songs if s["id"] == choice), None)
    if not selected:
        print("❌ Invalid song ID.")
        continue

    filename = f"{selected['id']}_{selected['name'].replace(' ', '_')}.mp3"
    cache_path = os.path.join(CACHE_DIR, filename)

    # Check cache
    if os.path.exists(cache_path):
        print(f"🎶 '{selected['name']}' already in cache. No download needed.")
        continue

    # Try downloading the song
    song_url = f"{base_url}/song/{selected['id']}"
    try:
        response = requests.get(song_url, timeout=10)
        if response.status_code == 200:
            os.makedirs(CACHE_DIR, exist_ok=True)
            with open(cache_path, "wb") as f:
                f.write(response.content)
            print(f"✅ '{selected['name']}' successfully downloaded from {server}")
        else:
            print(f"⚠️ Could not download '{selected['name']}' from {server}")
            print("🔄 Retrying with another server...")
            time.sleep(1)
            continue
    except requests.exceptions.RequestException as e:
        print(f"❌ Error downloading from {server}: {e}")
        print("🔄 Retrying with another server...")
        time.sleep(1)
        continue
