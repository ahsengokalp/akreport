from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.models.review import Review
from app.services.nlp_rules import analyze_reviews

router = APIRouter(tags=["insights"])


@router.post("/hotels/{hotel_id}/analyze")
def analyze(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    reviews = db.query(Review).filter(Review.hotel_id == hotel_id).all()
    if not reviews:
        return {
            "status": "ok",
            "hotel_id": hotel_id,
            "message": "No reviews",
            "insights": empty_insights(),
        }

    insights = analyze_reviews([r.text for r in reviews])
    return {"status": "ok", "hotel_id": hotel_id, "insights": insights}


def empty_insights():
    return {
        "totals": {"reviews": 0, "pos": 0, "neg": 0, "neu": 0},
        "category_distribution": {},
        "top_complaints": [],
        "top_strengths": [],
    }

@router.get("/hotels/{hotel_id}/insights")
def get_insights(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        return {"error": "Hotel not found"}

    reviews = db.query(Review).filter(Review.hotel_id == hotel_id).all()
    if not reviews:
        return {"hotel_id": hotel_id, "message": "no reviews"}

    # Kategori bazında neg/pos say
    cat_counts = Counter()
    cat_neg = Counter()
    cat_pos = Counter()

    for r in reviews:
        cat = r.category or "diğer"
        cat_counts[cat] += 1
        if r.sentiment == "neg":
            cat_neg[cat] += 1
        elif r.sentiment == "pos":
            cat_pos[cat] += 1

    total = len(reviews)
    overall = Counter([r.sentiment or "neu" for r in reviews])

    # En çok şikayet (neg sayısı en yüksek)
    top_complaints = [{"category": c, "neg_count": n, "neg_ratio": round(n / cat_counts[c], 2)}
                      for c, n in cat_neg.most_common(5)]

    # En iyi taraf (pos sayısı en yüksek)
    top_strengths = [{"category": c, "pos_count": n, "pos_ratio": round(n / cat_counts[c], 2)}
                     for c, n in cat_pos.most_common(5)]

    return {
        "hotel": {"id": hotel.id, "name": hotel.name},
        "totals": {
            "reviews": total,
            "pos": overall.get("pos", 0),
            "neg": overall.get("neg", 0),
            "neu": overall.get("neu", 0),
        },
        "top_complaints": top_complaints,
        "top_strengths": top_strengths,
        "category_distribution": dict(cat_counts)
    }
