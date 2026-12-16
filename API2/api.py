# pip install fastapi uvicorn pika requests opencv-python numpy
# docker run -d -p 5672:5672 -p 15672:15672 rabbitmq:3-management

from fastapi import FastAPI
import pika
import json
import random
import os

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WYNIKI_DIR = os.path.join(BASE_DIR, "wyniki")
os.makedirs(WYNIKI_DIR, exist_ok=True)


@app.get("/analyze_img")
def analyze_img(url: str):
    id_zadania = random.randint(1000, 99999)

    connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
    channel = connection.channel()
    channel.queue_declare(queue="zdjecia")

    wiadomosc = json.dumps({"id": id_zadania, "url": url})
    channel.basic_publish(exchange="", routing_key="zdjecia", body=wiadomosc)
    connection.close()

    return {"id": id_zadania, "status": "wrzucono do kolejki"}


@app.get("/check")
def check(id: str):
    pliki = os.listdir(WYNIKI_DIR)

    for plik in pliki:
        if plik.startswith(f"{id}-"):
            bez_rozszerzenia = plik.split(".")[0]
            liczba_osob = bez_rozszerzenia.split("-")[1]
            return {"status": "gotowe", "liczba_osob": int(liczba_osob), "plik": plik}

    return {"status": "jeszcze sie analizuje"}


# py -m uvicorn api:app --reload
