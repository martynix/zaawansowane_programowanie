import pika
import json
import requests
import cv2
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WYNIKI_DIR = os.path.join(BASE_DIR, "wyniki")
os.makedirs(WYNIKI_DIR, exist_ok=True)

hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())


def obsluz_wiadomosc(ch, method, properties, body):
    dane = json.loads(body)
    id_zadania = dane["id"]
    url = dane["url"]
    print(f"Analizuje zdjecie o id: {id_zadania} | URL: {url}")

    headers = {"User-Agent": "Mozilla/5.0"}
    odpowiedz = requests.get(url, headers=headers)

    if odpowiedz.status_code != 200:
        print(f"Blad pobierania zdjecia! Kod HTTP: {odpowiedz.status_code}")
        return

    obraz_tablica = np.frombuffer(odpowiedz.content, np.uint8)
    img = cv2.imdecode(obraz_tablica, cv2.IMREAD_COLOR)

    if img is None:
        print("Nie udalo sie zdekodowac obrazu (zly link lub brak dostepu).")
        return

    max_szerokosc = 800
    if img.shape[1] > max_szerokosc:
        skala = max_szerokosc / img.shape[1]
        img = cv2.resize(img, (max_szerokosc, int(img.shape[0] * skala)))

    boxes, weights = hog.detectMultiScale(
        img, winStride=(4, 4), padding=(8, 8), scale=1.05
    )

    pewne_prostokaty = []
    for box, weight in zip(boxes, weights):
        if weight > 0.5:
            pewne_prostokaty.append(box)

    liczba_osob = len(pewne_prostokaty)

    for x, y, w, h in pewne_prostokaty:
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)

    nazwa_pliku = os.path.join(WYNIKI_DIR, f"{id_zadania}-{liczba_osob}.jpg")
    cv2.imwrite(nazwa_pliku, img)
    print(f"Gotowe! Zapisano: {nazwa_pliku} (wykryto osob: {liczba_osob})")


connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
channel = connection.channel()
channel.queue_declare(queue="zdjecia")

channel.basic_consume(
    queue="zdjecia", on_message_callback=obsluz_wiadomosc, auto_ack=True
)
print("Consumer czeka na zadania...")
channel.start_consuming()

# py -m uvicorn api:app --reload

# python -m pip install "opencv-python<5"
# python consumer.py

# http://127.0.0.1:8000/analyze_img?url=TUTAJ_LINK_DO_ZDJECIA
# http://127.0.0.1:8000/check?id=48211

# http://127.0.0.1:8000/analyze_img?url=https://static.deon.pl/storage/image/core_files/2021/3/21/a457fb72ae5e383c2b8d7fe240e8d3dc/jpg/deon/articles-thumb-xlarge-breakpoint-default/dzieki-tej-akcji-okazesz-solidarnosc-z-osobami-z-zespolem-downa.jpg
