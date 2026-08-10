from fastapi import APIRouter, Depends, HTTPException, Query

from app.crud.advertisement import (
    create_advertisement,
    get_advertisement_by_id,
    search_advertisements,
    update_advertisement,
    delete_advertisement,
)
from app.dependencies import get_db
from app.schemas.advertisement import (
    AdvertisementCreate,
    AdvertisementUpdate,
    AdvertisementResponse,
)

router = APIRouter(prefix="/advertisement", tags=["advertisement"])


@router.post("", response_model=AdvertisementResponse, status_code=201)
def create_adv(data: AdvertisementCreate, db=Depends(get_db)):
    return create_advertisement(db, data)


@router.get("/{advertisement_id}", response_model=AdvertisementResponse)
def get_adv(advertisement_id: int, db=Depends(get_db)):
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return advertisement


@router.get("", response_model=list[AdvertisementResponse])
def search(
    title: str | None = Query(None),
    author: str | None = Query(None),
    description: str | None = Query(None),
    min_price: float | None = Query(None),
    max_price: float | None = Query(None),
    created_at: str | None = Query(None),
    db=Depends(get_db),
):
    return search_advertisements(db, title, author, description, min_price, max_price, created_at)


@router.patch("/{advertisement_id}", response_model=AdvertisementResponse)
def patch_adv(advertisement_id: int, data: AdvertisementUpdate, db=Depends(get_db)):
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return update_advertisement(db, advertisement, data)


@router.delete("/{advertisement_id}", status_code=204)
def delete_adv(advertisement_id: int, db=Depends(get_db)):
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    delete_advertisement(db, advertisement)
    return None
