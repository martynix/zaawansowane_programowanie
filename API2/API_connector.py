from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from crud import create_item, get_items
from database import Base, Link, Movie, Rating, Tag, SessionLocal, engine

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- MOVIES ---
@app.get("/movies")
def read_movies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_items(db, Movie, skip=skip, limit=limit)


@app.post("/movies")
def add_movie(movieId: int, title: str, genres: str, db: Session = Depends(get_db)):
    return create_item(db, Movie, movieId=movieId, title=title, genres=genres)


# --- RATINGS ---
@app.get("/ratings")
def read_ratings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_items(db, Rating, skip=skip, limit=limit)


@app.post("/ratings")
def add_rating(
    userId: int,
    movieId: int,
    rating: float,
    timestamp: int,
    db: Session = Depends(get_db),
):
    return create_item(
        db, Rating, userId=userId, movieId=movieId, rating=rating, timestamp=timestamp
    )


# --- LINKS ---
@app.get("/links")
def read_links(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_items(db, Link, skip=skip, limit=limit)


@app.post("/links")
def add_link(
    movieId: int, imdbId: int, tmdbId: int | None = None, db: Session = Depends(get_db)
):
    return create_item(db, Link, movieId=movieId, imdbId=imdbId, tmdbId=tmdbId)


# --- TAGS ---
@app.get("/tags")
def read_tags(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_items(db, Tag, skip=skip, limit=limit)


@app.post("/tags")
def add_tag(
    userId: int, movieId: int, tag: str, timestamp: int, db: Session = Depends(get_db)
):
    return create_item(
        db, Tag, userId=userId, movieId=movieId, tag=tag, timestamp=timestamp
    )


# pip install fastapi uvicorn sqlalchemy pandas
# python -m uvicorn API_connector:app --reload
# http://127.0.0.1:8000/docs
