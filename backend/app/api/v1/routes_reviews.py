from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.review import Review
from app.models.hotel import Hotel
from app.services.fake_reviews import generate_fake_reviews

router = APIRouter(tags=["reviews"])

@router.post("/hotels/{hotel_id}/generate-fake-reviews")
def generate_reviews(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        return {"error": "Hotel not found"}

    fake_data = generate_fake_reviews(30)

    for item in fake_data:
        review = Review(
            hotel_id=hotel_id,
            text=item["text"],
            rating=item["rating"]
        )
        db.add(review)

    db.commit()

    return {"message": "Fake reviews generated"}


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
