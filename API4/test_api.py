# --- MOVIES ---


def test_get_movie(client):
    response = client.get("/movies/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Toy Story (1995)"


def test_create_movie(client):
    new_movie = {"movieId": 2, "title": "Jumanji (1995)", "genres": "Adventure"}
    response = client.post("/movies", json=new_movie)
    assert response.status_code == 201
    assert response.json()["title"] == "Jumanji (1995)"


def test_update_movie(client):
    updated = {"movieId": 1, "title": "Toy Story 2", "genres": "Animation"}
    response = client.put("/movies/1", json=updated)
    assert response.status_code == 200
    assert response.json()["title"] == "Toy Story 2"


def test_delete_movie(client):
    response = client.delete("/movies/1")
    assert response.status_code == 200
    assert client.get("/movies/1").status_code == 404


# --- LINKS ---


def test_get_link(client):
    response = client.get("/links/1")
    assert response.status_code == 200
    assert response.json()["imdbId"] == 114709


def test_create_link(client):
    new_link = {"movieId": 2, "imdbId": 113497, "tmdbId": 8844}
    response = client.post("/links", json=new_link)
    assert response.status_code == 201
    assert response.json()["imdbId"] == 113497


def test_update_link(client):
    updated = {"movieId": 1, "imdbId": 999999, "tmdbId": 1234}
    response = client.put("/links/1", json=updated)
    assert response.status_code == 200
    assert response.json()["imdbId"] == 999999


def test_delete_link(client):
    response = client.delete("/links/1")
    assert response.status_code == 200
    assert client.get("/links/1").status_code == 404


# --- RATINGS ---


def test_get_rating(client):
    response = client.get("/ratings/1")
    assert response.status_code == 200
    assert response.json()["rating"] == 4.5


def test_create_rating(client):
    new_rating = {"userId": 2, "movieId": 1, "rating": 5.0, "timestamp": 1700000000}
    response = client.post("/ratings", json=new_rating)
    assert response.status_code == 201
    assert response.json()["rating"] == 5.0


def test_update_rating(client):
    updated = {"userId": 1, "movieId": 1, "rating": 2.0, "timestamp": 1700000001}
    response = client.put("/ratings/1", json=updated)
    assert response.status_code == 200
    assert response.json()["rating"] == 2.0


def test_delete_rating(client):
    response = client.delete("/ratings/1")
    assert response.status_code == 200
    assert client.get("/ratings/1").status_code == 404


# --- TAGS ---


def test_get_tag(client):
    response = client.get("/tags/1")
    assert response.status_code == 200
    assert response.json()["tag"] == "pixar"


def test_create_tag(client):
    new_tag = {"userId": 2, "movieId": 1, "tag": "classic", "timestamp": 1700000000}
    response = client.post("/tags", json=new_tag)
    assert response.status_code == 201
    assert response.json()["tag"] == "classic"


def test_update_tag(client):
    updated = {"userId": 1, "movieId": 1, "tag": "funny", "timestamp": 1700000001}
    response = client.put("/tags/1", json=updated)
    assert response.status_code == 200
    assert response.json()["tag"] == "funny"


def test_delete_tag(client):
    response = client.delete("/tags/1")
    assert response.status_code == 200
    assert client.get("/tags/1").status_code == 404
