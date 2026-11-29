from sqlalchemy.orm import Session
from database import Link, Movie, Rating, Tag


def get_items(db: Session, model, skip: int = 0, limit: int = 100):
    return db.query(model).offset(skip).limit(limit).all()


def create_item(db: Session, model, **kwargs):
    db_item = model(**kwargs)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item
