import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, Link, Movie, Rating, Tag
from main import app, get_db

# tymczasowa baza w pamięci (nie rusza movies.db)
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    db.add(Movie(movieId=1, title="Toy Story (1995)", genres="Animation|Comedy"))
    db.add(Link(movieId=1, imdbId=114709, tmdbId=862))
    db.add(Rating(userId=1, movieId=1, rating=4.5, timestamp=964982703))
    db.add(Tag(userId=1, movieId=1, tag="pixar", timestamp=1445714994))
    db.commit()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)
