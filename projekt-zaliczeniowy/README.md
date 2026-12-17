# Wykrywanie osób na zdjęciach (FastAPI + Celery + RabbitMQ + Redis)

Projekt zaliczeniowy realizujący asynchroniczne wykrywanie osób na obrazach przy użyciu detektora HOG z biblioteki OpenCV, kolejki RabbitMQ, konsumerów Celery oraz Redisa jako backendu wyników.

## Technologie

* **Python 3.12** (izolowane środowisko `.venv`)
* **FastAPI** + **Uvicorn** (REST API i dokumentacja Swagger UI)
* **Celery** (asynchroniczne przetwarzanie zadań)
* **RabbitMQ** (broker / kolejka zadań, Docker)
* **Redis** (zapis statusów i wyników zadań, Docker)
* **OpenCV** (`opencv-python<5`, algorytm `HOGDescriptor`)

## Struktura projektu

* `main.py` – aplikacja FastAPI z endpointami do zlecania analizy i sprawdzania statusu
* `tasks.py` – zadania Celery (`process_local_image`, `process_url_image`) oraz detekcja osób w OpenCV
* `send_1000.py` – skrypt kolejkujący 1000 zdjęć z dysku przez `GET /detect/local`
* `requirements.txt` – lista zależności Pythona (wymagane `opencv-python<5`)
* `zdjecia/` – folder wejściowy ze zdjęciami do analizy (pliki bezpośrednio w folderze, bez podfolderów)
* `wyniki/` – folder wyjściowy ze zdjęciami z zaznaczonymi osobami
* `uploads/` – folder tymczasowy na pliki przesyłane przez `POST /detect/upload`

## Pierwsze przygotowanie środowiska (Windows / Git Bash)

1. Uruchom kontenery Docker z **RabbitMQ** (z włączonym pluginem Management na porcie `15672`) oraz **Redisem**.
2. Przejdź do katalogu projektu i utwórz środowisko wirtualne:

```bash
cd ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy
py -3.12 -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

3. W pliku `requirements.txt` powinna znajdować się wersja `opencv-python<5` (w OpenCV 5.x brakuje `cv2.HOGDescriptor`). W razie problemów z OpenCV uruchom:

```bash
pip uninstall -y opencv-python
pip install "opencv-python<5"
```

## Zbiór danych do prezentacji

Projekt korzysta ze zbioru **INRIA Person detection dataset** dostępnego na Roboflow:
https://universe.roboflow.com/pascal-to-yolo-8yygq/inria-person-detection-dataset/dataset/1

* Liczba zdjęć: **902** (klasa: `person`).
* Zalecany format pobrania: **YOLOv8** (archiwum ZIP na komputer) – rozdziela obrazy (`images/`) od plików etykiet (`labels/`).
* Ponieważ `send_1000.py` używa `os.listdir("zdjecia")`, wszystkie pliki graficzne z podfolderów `train/images`, `valid/images`, `test/images` (które występują w archiwum) należy skopiować **bezpośrednio** do katalogu `zdjecia/`, bez podfolderów.

Przykład w Git Bash:

```bash
cp ~/Downloads/NAZWA_FOLDERU/*/images/* ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy/zdjecia/
ls ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy/zdjecia | wc -l
```

## Instrukcja uruchomienia

W każdym z terminali najpierw przejdź do projektu i aktywuj `.venv`:

```bash
# wszystkie terminale:
cd ~/Desktop/magisterka/1sem/zaawansowane_programowanie/projekt-zaliczeniowy
source .venv/Scripts/activate
```

**Krok 1 – Terminal 1: API (FastAPI / Uvicorn):**

```bash
python -m uvicorn main:app --reload
```

**Krok 2 – Terminal 2: zakolejkowanie 1000 zdjęć (przed włączeniem konsumerów):**

```bash
python send_1000.py
```

Po zakończeniu skryptu otwórz panel RabbitMQ (`http://localhost:15672` → `Queues and Streams` → `celery`), aby pokazać, że w kolumnie **`Ready`** czeka **1000** zadań przy **`Consumers = 0`**.

**Krok 3 – Terminal 3: uruchomienie 6 równoległych konsumerów (Celery):**

```bash
for i in $(seq 1 6); do python -m celery -A tasks worker --loglevel=info --pool=solo -n worker$i@local & done
```

Zatrzymanie uruchomionych w tle konsumerów:

```bash
kill $(jobs -p)
```

*(Alternatywnie z dowolnego terminala: `python -m celery -A tasks control shutdown`. Jeśli jakiś proces nadal działa w tle, wystarczy zamknąć okno Terminala 3.)*

**Dokumentacja API / wyniki w przeglądarce:**

* http://127.0.0.1:8000/docs

**W razie błędów z OpenCV (`AttributeError: module 'cv2' has no attribute 'HOGDescriptor'`):**

```bash
pip uninstall -y opencv-python
pip install "opencv-python<5"
```

## Obsługa Swagger UI (`/docs`)

Po uruchomieniu Terminala 1 otwórz `http://127.0.0.1:8000/docs`. Endpointy zlecające analizę działają asynchronicznie – od razu wrzucają zadanie do kolejki RabbitMQ i zwracają wyłącznie `{"task_id": "..."}`. Wynik z liczbą osób sprawdza się osobnym endpointem statusu.

### 1. Zdjęcie z dysku – `GET /detect/local`

1. Rozwiń `GET /detect/local` → kliknij **Try it out**.
2. W pole `filename` wpisz nazwę pliku znajdującego się w folderze `zdjecia/`.
3. Kliknij **Execute** i skopiuj zwrócone `task_id`.

### 2. Zdjęcie z Internetu (wariant na 4) – `GET /detect/url`

1. Rozwiń `GET /detect/url` → kliknij **Try it out**.
2. W pole `url` wklej bezpośredni link do zdjęcia (np. zakończony `.jpg` lub `.png`).
3. Kliknij **Execute** i skopiuj zwrócone `task_id`.

*(Warto przetestować wybrany link przed prezentacją – część serwisów blokuje pobieranie skryptem bez nagłówka `User-Agent`.)*

### 3. Przesłanie zdjęcia z komputera (wariant na 5) – `POST /detect/upload`

1. Rozwiń `POST /detect/upload` → kliknij **Try it out**.
2. Przy polu `file` wybierz plik graficzny z komputera (API zapisze go w `uploads/` i wrzuci zadanie na kolejkę).
3. Kliknij **Execute** i skopiuj zwrócone `task_id`.

### 4. Sprawdzenie wyniku – `GET /status/{task_id}`

1. Rozwiń `GET /status/{task_id}` → kliknij **Try it out**.
2. Wklej skopiowane `task_id` i kliknij **Execute**.

   * `"status": "PENDING"` – zadanie czeka w kolejce lub jest jeszcze przetwarzane.
   * `"status": "SUCCESS"` – w polu `result` pojawi się liczba wykrytych osób (np. `{"people_count": 2}`).

3. Przetworzone zdjęcia z ramkami zapisują się w folderze `wyniki/`.

## Panel zarządzania RabbitMQ

Panel dostępny jest w przeglądarce pod adresem:

* http://localhost:15672

Domyślny login i hasło w standardowym obrazie RabbitMQ Management (jeśli nie zmieniono ich w konfiguracji Dockera) to `guest` / `guest`.

### Co można podejrzeć?

* **Zakładka `Overview`** – ogólny przepływ wiadomości (wykresy `Queued messages`, `Message rates`) oraz liczba aktywnych połączeń/kanałów.
* **Zakładka `Queues and Streams` → kolejka `celery`**:

  * **`Ready`** – liczba zadań czekających w kolejce na pobranie przez konsumery.
  * **`Unacked`** – liczba zadań pobranych i aktualnie przetwarzanych (może być wyższa niż liczba konsumerów, ponieważ Celery domyślnie pobiera zadania z wyprzedzeniem).
  * **`Total`** – łączna liczba wiadomości w kolejce (`Ready` + `Unacked`).
  * **`Consumers`** – liczba podłączonych konsumerów (przy pętli z 6 workerami `--pool=solo` wyświetli się **`6`**).
  * **`Purge Messages`** (w widoku szczegółowym kolejki) – usuwa zaległe wiadomości, co przydaje się do wyczyszczenia kolejki przed kolejnym pokazem.

### Kolejność pokazu obciążenia (1000 zadań)

1. Uruchom Docker (RabbitMQ, Redis) oraz API w Terminalu 1 – **nie włączaj jeszcze konsumerów**.
2. Uruchom `python send_1000.py` w Terminalu 2 i pokaż w panelu RabbitMQ (`celery`), jak `Ready` rośnie do **1000** przy `Consumers = 0`.
3. Uruchom pętlę z 6 konsumerami w Terminalu 3 – w panelu `Consumers` zmieni się na **`6`**, a kolejka `Ready` zacznie równolegle spadać do `0`.
4. Gotowe obrazy z detekcjami pojawią się w folderze `wyniki/`.