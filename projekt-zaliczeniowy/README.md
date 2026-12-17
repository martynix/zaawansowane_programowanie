# Projekt: Liczenie osób na zdjęciu

Proste API do asynchronicznego wykrywania i liczenia osób na zdjęciach z wykorzystaniem kolejkowania zadań.

## Wykorzystane narzędzia

* **FastAPI** – obsługa endpointów API.
* **Celery + RabbitMQ** – kolejkowanie zadań i równoległe uruchamianie wielu konsumerów (workerów).
* **Redis** – bardzo szybka baza danych typu klucz–wartość działająca w pamięci RAM (taki wspólny słownik dostępny przez sieć). W tym projekcie służy jako magazyn wyników – gdy konsumer skończy analizować zdjęcie, zapisuje tam status i liczbę wykrytych osób, żeby endpoint `/status/{task_id}` mógł je potem odczytać.
* **OpenCV (HOG)** – wbudowany detektor osób, który rysuje prostokąty wokół wykrytych postaci i zapisuje wynikowe zdjęcia w folderze `wyniki/`.

## Zbiór danych do prezentacji

Do testowania i prezentacji wykorzystano zbiór **INRIA Person Detection Dataset** (wersja udostępniona na platformie Roboflow):

* **Źródło:** <https://universe.roboflow.com/pascal-to-yolo-8yygq/inria-person-detection-dataset/dataset/1>
* **Opis:** zbiór 902 zdjęć do wykrywania osób (klasa `person`), pobrany w formacie YOLO, z którego same pliki graficzne zostały przeniesione bezpośrednio do folderu `zdjecia/`.

## Struktura projektu

```
projekt-zaliczeniowy/
├── zdjecia/
│   └── test.jpg          # przykładowe zdjęcie testowe
├── wyniki/               # zapisane zdjęcia z ramkami
├── uploads/              # zdjęcia przesłane przez POST (tworzy się automatycznie)
├── docker-compose.yml
├── requirements.txt
├── tasks.py
├── main.py
├── send_1000.py
└── README.md
```

## Endpointy API

* `GET /detect/local?filename=test.jpg` – kolejkuje analizę zdjęcia z dysku (folder `zdjecia/`) i zwraca `task_id`.
* `GET /detect/url?url=...` – kolejkuje analizę zdjęcia z podanego adresu URL i zwraca `task_id`.
* `POST /detect/upload` – przyjmuje plik zdjęcia, kolejkuje jego analizę i zwraca `task_id`.
* `GET /status/{task_id}` – zwraca status zadania oraz wynik (`people_count`), gdy analiza się zakończy.

## Jak uruchomić (Git Bash / Windows)

```bash
# 0. Uruchomienie RabbitMQ i Redisa (Docker)
docker compose up -d

# wszystkie terminale:
cd ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy
source .venv/Scripts/activate

# terminal 1 (API):
python -m uvicorn main:app --reload

# terminal 2 (konsumery Celery):
python -m celery -A tasks worker --loglevel=info --pool=threads --concurrency=8

# terminal 3 (zakolejkowanie 1000 zdjęć):
python send_1000.py

# wyniki / testowanie API:
# http://127.0.0.1:8000/docs

# panel RabbitMQ (login/hasło: guest/guest):
# http://localhost:15672

# w razie bledow z opencv (AttributeError: module 'cv2' has no attribute 'HOGDescriptor'):
pip uninstall -y opencv-python
pip install "opencv-python<5"
```

## Obsługa Swagger UI (`/docs`)

Po uruchomieniu API (Terminal 1) otwórz w przeglądarce: **`http://127.0.0.1:8000/docs`**. Ponieważ zadania przetwarzane są asynchronicznie, endpointy `/detect/...` **nie zwracają od razu liczby osób** – wrzucają zadanie do kolejki RabbitMQ i oddają wyłącznie jego identyfikator (`task_id`).

1. **Wariant z dysku (`GET /detect/local`):** rozwiń endpoint → kliknij **`Try it out`** → w pole `filename` wpisz nazwę pliku z folderu `zdjecia/` → kliknij **`Execute`** i skopiuj zwrócone `task_id`.
2. **Wariant z Internetu (`GET /detect/url`):** rozwiń endpoint → kliknij **`Try it out`** → w pole `url` wklej bezpośredni link do zdjęcia (np. zakończony `.jpg` lub `.png`) → kliknij **`Execute`** i skopiuj `task_id`.
3. **Wariant z przesłaniem pliku (`POST /detect/upload`):** rozwiń endpoint → kliknij **`Try it out`** → przy polu `file` wybierz dowolne zdjęcie z komputera → kliknij **`Execute`** i skopiuj `task_id`.
4. **Odczyt wyniku (`GET /status/{task_id}`):** rozwiń ten endpoint → kliknij **`Try it out`** → wklej skopiowane `task_id` (bez cudzysłowu) → kliknij **`Execute`**.
   * Jeśli konsumer skończył analizę, zobaczysz `"status": "SUCCESS"` oraz liczbę osób w polu `result.people_count`.
   * Jeśli zobaczysz `"status": "PENDING"`, zadanie nadal czeka w kolejce lub jest przetwarzane – upewnij się, że działa Terminal 2 (`celery`), i kliknij **`Execute`** ponownie po chwili.
   * Wynik możesz też sprawdzić bezpośrednio w pasku przeglądarki: `http://127.0.0.1:8000/status/TU_WKLEJ_TASK_ID`.

## Panel zarządzania RabbitMQ

Aby otworzyć panel RabbitMQ (wymaga uruchomionego kontenera z `docker compose up -d`):

1. Wejdź w przeglądarce na adres **`http://localhost:15672`**.
2. Zaloguj się domyślnymi danymi: login **`guest`**, hasło **`guest`**.

Co warto tam podejrzeć (zwłaszcza podczas uruchamiania `send_1000.py`):

* **Zakładka `Overview`:** ogólny podgląd ruchu w kolejce — na wykresach `Queued messages` oraz `Message rates` widać na żywo tempo wrzucania (`publish`) i odbierania (`deliver`) wiadomości.
* **Zakładka `Queues and Streams` → kolejka `celery`:**
  * **`Ready`** – liczba zadań czekających aktualnie w kolejce na wolnego konsumera (podczas testu 1000 zdjęć bez włączonego workera rośnie do 1000).
  * **`Unacked`** – liczba zadań pobranych właśnie przez konsumery Celery, które są w trakcie przetwarzania.
  * **`Total`** – suma zadań oczekujących i aktualnie przetwarzanych.
  * **Sekcja `Consumers`:** liczba aktywnych konsumerów/workerów podłączonych do kolejki.
* **Czyszczenie kolejki (opcjonalnie przed pokazem):** na dole strony kolejki `celery` znajduje się sekcja **`Purge Messages`** — kliknięcie **`Purge`** usuwa wszystkie zalegające wiadomości, jeśli chcesz zacząć test od zera.