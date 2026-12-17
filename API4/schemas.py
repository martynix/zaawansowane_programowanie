from pydantic import BaseModel


class MovieSchema(BaseModel):
    movieId: int
    title: str
    genres: str


class LinkSchema(BaseModel):
    movieId: int
    imdbId: int
    tmdbId: int | None = None


class RatingSchema(BaseModel):
    userId: int
    movieId: int
    rating: float
    timestamp: int


class TagSchema(BaseModel):
    userId: int
    movieId: int
    tag: str
    timestamp: int
