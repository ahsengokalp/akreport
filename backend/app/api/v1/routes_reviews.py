from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.models.review import Review
from app.services.fake_reviews import generate_fake_reviews

router = APIRouter(tags=["reviews"])


class SyncRequest(BaseModel):
    count: int = 30


@router.post("/hotels/{hotel_id}/generate-fake-reviews")
def generate_reviews(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    fake_data = generate_fake_reviews(hotel_name=hotel.name, count=30)

    for item in fake_data:
        review = Review(
            hotel_id=hotel_id,
            text=item["text"],
            rating=item["rating"],
            created_at=item.get("created_at"),
        )
        db.add(review)

    db.commit()
    return {"message": "Fake reviews generated"}


@router.post("/hotels/{hotel_id}/sync-reviews")
def sync_reviews(hotel_id: int, payload: SyncRequest, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    fake_list = generate_fake_reviews(hotel_name=hotel.name, count=payload.count)

    created = 0
    for item in fake_list:
        r = Review(
            hotel_id=hotel.id,
            rating=item.get("rating"),
            text=item["text"],
            created_at=item.get("created_at"),
        )
        db.add(r)
        created += 1

    db.commit()
    return {"status": "ok", "created": created, "hotel_id": hotel_id}


@router.get("/hotels/{hotel_id}/reviews")
def list_reviews(hotel_id: int, db: Session = Depends(get_db)):
    rows = (
        db.query(Review)
        .filter(Review.hotel_id == hotel_id)
        .order_by(Review.id.desc())
        .limit(50)
        .all()
    )
    return [
        {"id": r.id, "rating": r.rating, "text": r.text, "sentiment": r.sentiment}
        for r in rows
    ]
