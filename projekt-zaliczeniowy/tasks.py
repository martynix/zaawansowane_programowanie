import os
import uuid
import cv2
import numpy as np
import requests
from celery import Celery

# Logika konsumera (workera): pobiera zdjęcie, wykrywa osoby za pomocą OpenCV,
# rysuje prostokąty, zapisuje wynik na dysku i zwraca liczbę osób.

# konfiguracja Celery (RabbitMQ jako kolejka, Redis jako magazyn wyników)
celery_app = Celery(
    "tasks",
    broker="amqp://guest:guest@localhost:5672//",
    backend="redis://localhost:6379/0",
)

hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

os.makedirs("wyniki", exist_ok=True)


def detect_and_save(image):
    boxes, _ = hog.detectMultiScale(image, winStride=(8, 8))

    for x, y, w, h in boxes:
        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    output_path = f"wyniki/{uuid.uuid4().hex}.jpg"
    cv2.imwrite(output_path, image)

    return len(boxes)


@celery_app.task
def process_local_image(filepath: str):
    image = cv2.imread(filepath)
    if image is None:
        return {"error": "Nie znaleziono zdjęcia na dysku"}
    count = detect_and_save(image)
    return {"people_count": count}


@celery_app.task
def process_url_image(url: str):
    response = requests.get(url, timeout=10)
    img_array = np.frombuffer(response.content, np.uint8)
    image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    if image is None:
        return {"error": "Nie udało się pobrać zdjęcia z URL"}
    count = detect_and_save(image)
    return {"people_count": count}
