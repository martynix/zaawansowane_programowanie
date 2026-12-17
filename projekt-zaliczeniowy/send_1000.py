import os
import random
import requests

BASE_URL = "http://127.0.0.1:8000/detect/local"
images = [
    f for f in os.listdir("zdjecia") if f.lower().endswith((".jpg", ".jpeg", ".png"))
]

if not images:
    raise SystemExit(
        "Folder zdjecia jest pusty – wrzuć tam przynajmniej jedno zdjęcie."
    )

print(f"Znaleziono {len(images)} zdjęć. Wysyłanie 1000 zadań do kolejki...")
for i in range(1000):
    filename = random.choice(images)
    requests.get(BASE_URL, params={"filename": filename})

print("Gotowe! Wszystkie 1000 zadań zostało zakolejkowanych.")
