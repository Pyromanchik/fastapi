from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.advertisement import Advertisement
from app.schemas.advertisement import AdvertisementCreate, AdvertisementUpdate


def create_advertisement(db: Session, data: AdvertisementCreate) -> Advertisement:
    advertisement = Advertisement(**data.model_dump())
    db.add(advertisement)
    db.commit()
    db.refresh(advertisement)
    return advertisement


def get_advertisement_by_id(db: Session, advertisement_id: int) -> Advertisement | None:
    return db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()


def search_advertisements(
    db: Session,
    title: str | None = None,
    author: str | None = None,
    description: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    created_at: str | None = None,
) -> list[Advertisement]:
    query = select(Advertisement)
    if title:
        query = query.where(Advertisement.title.ilike(f"%{title}%"))
    if author:
        query = query.where(Advertisement.author.ilike(f"%{author}%"))
    if description:
        query = query.where(Advertisement.description.ilike(f"%{description}%"))
    if min_price is not None:
        query = query.where(Advertisement.price >= min_price)
    if max_price is not None:
        query = query.where(Advertisement.price <= max_price)
    if created_at is not None:
        try:
            target_date = date.fromisoformat(created_at)
            query = query.where(
                Advertisement.created_at >= target_date,
                Advertisement.created_at < target_date + timedelta(days=1),
            )
        except ValueError:
            pass
    return db.execute(query).scalars().all()


def update_advertisement(
    db: Session, advertisement: Advertisement, data: AdvertisementUpdate
) -> Advertisement:
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(advertisement, field, value)
    db.commit()
    db.refresh(advertisement)
    return advertisement


def delete_advertisement(db: Session, advertisement: Advertisement) -> bool:
    db.delete(advertisement)
    db.commit()
    return True
