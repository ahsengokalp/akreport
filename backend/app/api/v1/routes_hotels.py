from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.schemas.hotel import HotelCreate, HotelOut

router = APIRouter(prefix="/hotels", tags=["hotels"])


@router.post("", response_model=HotelOut)
def create_hotel(payload: HotelCreate, db: Session = Depends(get_db)):
    exists = (
        db.query(Hotel)
        .filter(Hotel.google_place_id == payload.google_place_id)
        .first()
    )
    if exists:
        raise HTTPException(status_code=409, detail="Bu google_place_id zaten kayıtlı.")

    hotel = Hotel(name=payload.name, google_place_id=payload.google_place_id)
    db.add(hotel)
    db.commit()
    db.refresh(hotel)
    return hotel


@router.get("", response_model=list[HotelOut])
def list_hotels(db: Session = Depends(get_db)):
    return db.query(Hotel).order_by(Hotel.id.desc()).all()
