from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

import database
import schemas

database.Base.metadata.create_all(bind=database.engine)

app = FastAPI()


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- MOVIES ---


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(database.Movie).filter(database.Movie.movieId == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@app.post("/movies", status_code=201)
def create_movie(movie: schemas.MovieSchema, db: Session = Depends(get_db)):
    new_movie = database.Movie(
        movieId=movie.movieId,
        title=movie.title,
        genres=movie.genres,
    )
    db.add(new_movie)
    db.commit()
    db.refresh(new_movie)
    return new_movie


@app.put("/movies/{movie_id}")
def update_movie(
    movie_id: int, movie: schemas.MovieSchema, db: Session = Depends(get_db)
):
    db_movie = (
        db.query(database.Movie).filter(database.Movie.movieId == movie_id).first()
    )
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    db_movie.title = movie.title
    db_movie.genres = movie.genres
    db.commit()
    db.refresh(db_movie)
    return db_movie


@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    db_movie = (
        db.query(database.Movie).filter(database.Movie.movieId == movie_id).first()
    )
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    db.delete(db_movie)
    db.commit()
    return {"message": "Movie deleted"}


# --- LINKS ---


@app.get("/links/{movie_id}")
def get_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.query(database.Link).filter(database.Link.movieId == movie_id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    return link


@app.post("/links", status_code=201)
def create_link(link: schemas.LinkSchema, db: Session = Depends(get_db)):
    new_link = database.Link(
        movieId=link.movieId,
        imdbId=link.imdbId,
        tmdbId=link.tmdbId,
    )
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    return new_link


@app.put("/links/{movie_id}")
def update_link(movie_id: int, link: schemas.LinkSchema, db: Session = Depends(get_db)):
    db_link = db.query(database.Link).filter(database.Link.movieId == movie_id).first()
    if not db_link:
        raise HTTPException(status_code=404, detail="Link not found")

    db_link.imdbId = link.imdbId
    db_link.tmdbId = link.tmdbId
    db.commit()
    db.refresh(db_link)
    return db_link


@app.delete("/links/{movie_id}")
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    db_link = db.query(database.Link).filter(database.Link.movieId == movie_id).first()
    if not db_link:
        raise HTTPException(status_code=404, detail="Link not found")

    db.delete(db_link)
    db.commit()
    return {"message": "Link deleted"}


# --- RATINGS ---


@app.get("/ratings/{rating_id}")
def get_rating(rating_id: int, db: Session = Depends(get_db)):
    rating = db.query(database.Rating).filter(database.Rating.id == rating_id).first()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found")
    return rating


@app.post("/ratings", status_code=201)
def create_rating(rating: schemas.RatingSchema, db: Session = Depends(get_db)):
    new_rating = database.Rating(
        userId=rating.userId,
        movieId=rating.movieId,
        rating=rating.rating,
        timestamp=rating.timestamp,
    )
    db.add(new_rating)
    db.commit()
    db.refresh(new_rating)
    return new_rating


@app.put("/ratings/{rating_id}")
def update_rating(
    rating_id: int, rating: schemas.RatingSchema, db: Session = Depends(get_db)
):
    db_rating = (
        db.query(database.Rating).filter(database.Rating.id == rating_id).first()
    )
    if not db_rating:
        raise HTTPException(status_code=404, detail="Rating not found")

    db_rating.userId = rating.userId
    db_rating.movieId = rating.movieId
    db_rating.rating = rating.rating
    db_rating.timestamp = rating.timestamp
    db.commit()
    db.refresh(db_rating)
    return db_rating


@app.delete("/ratings/{rating_id}")
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    db_rating = (
        db.query(database.Rating).filter(database.Rating.id == rating_id).first()
    )
    if not db_rating:
        raise HTTPException(status_code=404, detail="Rating not found")

    db.delete(db_rating)
    db.commit()
    return {"message": "Rating deleted"}


# --- TAGS ---


@app.get("/tags/{tag_id}")
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    tag = db.query(database.Tag).filter(database.Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@app.post("/tags", status_code=201)
def create_tag(tag: schemas.TagSchema, db: Session = Depends(get_db)):
    new_tag = database.Tag(
        userId=tag.userId,
        movieId=tag.movieId,
        tag=tag.tag,
        timestamp=tag.timestamp,
    )
    db.add(new_tag)
    db.commit()
    db.refresh(new_tag)
    return new_tag


@app.put("/tags/{tag_id}")
def update_tag(tag_id: int, tag: schemas.TagSchema, db: Session = Depends(get_db)):
    db_tag = db.query(database.Tag).filter(database.Tag.id == tag_id).first()
    if not db_tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    db_tag.userId = tag.userId
    db_tag.movieId = tag.movieId
    db_tag.tag = tag.tag
    db_tag.timestamp = tag.timestamp
    db.commit()
    db.refresh(db_tag)
    return db_tag


@app.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    db_tag = db.query(database.Tag).filter(database.Tag.id == tag_id).first()
    if not db_tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    db.delete(db_tag)
    db.commit()
    return {"message": "Tag deleted"}


# bash:
# python -m venv .venv
# pip install -r requirements.txt
# pytest -v
# uvicorn main:app --reload
# http://127.0.0.1:8000/docs
