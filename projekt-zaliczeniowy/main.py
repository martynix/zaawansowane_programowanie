import os
import uuid
from fastapi import FastAPI, UploadFile, File
from celery.result import AsyncResult
from tasks import celery_app, process_local_image, process_url_image

app = FastAPI()
os.makedirs("uploads", exist_ok=True)


# 1. Endpoint GET - zdjęcie z dysku
@app.get("/detect/local")
def detect_local(filename: str = "test.jpg"):
    filepath = os.path.join("zdjecia", filename)
    task = process_local_image.delay(filepath)
    return {"task_id": task.id}


# 2. Endpoint GET - zdjęcie z URL
@app.get("/detect/url")
def detect_url(url: str):
    task = process_url_image.delay(url)
    return {"task_id": task.id}


# 3. Endpoint POST - przesłanie zdjęcia
@app.post("/detect/upload")
async def detect_upload(file: UploadFile = File(...)):
    filepath = os.path.join("uploads", f"{uuid.uuid4().hex}_{file.filename}")
    with open(filepath, "wb") as f:
        f.write(await file.read())

    task = process_local_image.delay(filepath)
    return {"task_id": task.id}


# 4. Endpoint GET - sprawdzanie statusu i wyniku zadania
@app.get("/status/{task_id}")
def get_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    response = {"task_id": task_id, "status": result.status}

    if result.ready():
        response["result"] = result.result

    return response


# wszystkie terminale:
# cd ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy
# source .venv/Scripts/activate

# terminal 1:
# python -m uvicorn main:app --reload

# terminal 2:
# python send_1000.py

# terminal 3:
# for i in $(seq 1 6); do python -m celery -A tasks worker --loglevel=info --pool=solo -n worker$i@local & done

# rabbitMQ:
# http://localhost:15672

# wyniki:
# http://127.0.0.1:8000/docs

# w razie bledow z opencv:
# pip uninstall -y opencv-python
# pip install "opencv-python<5"
