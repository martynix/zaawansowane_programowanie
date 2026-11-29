import pandas as pd
from sqlalchemy import func
from sqlalchemy.orm import Session
from database import Base, Link, Movie, Rating, SessionLocal, Tag, engine


def load_data():
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    sources = [
        ("movies.csv", Movie),
        ("links.csv", Link),
        ("ratings.csv", Rating),
        ("tags.csv", Tag),
    ]

    try:
        for csv_path, model in sources:
            # Sprawdzamy, czy tabela jest już wypełniona, aby uniknąć duplikatów
            existing_count = db.query(func.count()).select_from(model).scalar()
            if existing_count > 0:
                print(
                    f"Tabela '{model.__tablename__}' ma już {existing_count} rekordów — pomijam."
                )
                continue

            print(f"Wczytywanie {csv_path} do tabeli '{model.__tablename__}'...")
            df = pd.read_csv(csv_path)

            # W links.csv kolumna tmdbId ma braki (NaN) -> zamiana na Int64 daje czyste int/NULL w SQLite
            if model is Link and "tmdbId" in df.columns:
                df["tmdbId"] = df["tmdbId"].astype("Int64")

            df.to_sql(
                model.__tablename__,
                con=engine,
                if_exists="append",
                index=False,
                chunksize=1000,
            )
            print(f"Załadowano {len(df)} rekordów do '{model.__tablename__}'.")

    finally:
        db.close()


if __name__ == "__main__":
    load_data()
