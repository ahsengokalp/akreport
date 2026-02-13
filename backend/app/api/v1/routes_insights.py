from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.models.review import Review
from app.services.nlp_rules import detect_category, detect_sentiment

router = APIRouter(tags=["insights"])

@router.post("/hotels/{hotel_id}/analyze")
def analyze_hotel_reviews(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        return {"error": "Hotel not found"}

    reviews = db.query(Review).filter(Review.hotel_id == hotel_id).all()

    updated = 0
    for r in reviews:
        cat = detect_category(r.text or "")
        sent = detect_sentiment(r.text or "", r.rating)
        if r.category != cat or r.sentiment != sent:
            r.category = cat
            r.sentiment = sent
            updated += 1

    db.commit()
    return {"message": "analysis completed", "reviews_total": len(reviews), "updated": updated}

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
