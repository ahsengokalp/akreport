from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.models.review import Review
from app.services.report_pdf import build_hotel_report_pdf
from app.services.nlp_rules import detect_category, detect_sentiment

from collections import Counter

router = APIRouter(tags=["reports"])

def compute_insights(hotel_id: int, db: Session) -> dict:
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        return {"error": "Hotel not found"}

    reviews = db.query(Review).filter(Review.hotel_id == hotel_id).all()
    if not reviews:
        return {"hotel": {"id": hotel_id, "name": hotel.name}, "totals": {"reviews": 0, "pos": 0, "neg": 0, "neu": 0},
                "top_complaints": [], "top_strengths": [], "category_distribution": {}}

    # varsa analizli alanları kullan, yoksa anlık üret
    cat_counts = Counter()
    cat_neg = Counter()
    cat_pos = Counter()
    overall = Counter()

    for r in reviews:
        cat = r.category or detect_category(r.text or "")
        sent = r.sentiment or detect_sentiment(r.text or "", r.rating)

        cat_counts[cat] += 1
        overall[sent] += 1
        if sent == "neg":
            cat_neg[cat] += 1
        elif sent == "pos":
            cat_pos[cat] += 1

    top_complaints = [{"category": c, "neg_count": n, "neg_ratio": round(n / cat_counts[c], 2)}
                      for c, n in cat_neg.most_common(5)]

    top_strengths = [{"category": c, "pos_count": n, "pos_ratio": round(n / cat_counts[c], 2)}
                     for c, n in cat_pos.most_common(5)]

    return {
        "hotel": {"id": hotel.id, "name": hotel.name},
        "totals": {
            "reviews": len(reviews),
            "pos": overall.get("pos", 0),
            "neg": overall.get("neg", 0),
            "neu": overall.get("neu", 0),
        },
        "top_complaints": top_complaints,
        "top_strengths": top_strengths,
        "category_distribution": dict(cat_counts)
    }

@router.get("/hotels/{hotel_id}/report.pdf")
def get_pdf_report(hotel_id: int, db: Session = Depends(get_db)):
    report = compute_insights(hotel_id, db)
    if report.get("error"):
        return report

    pdf_bytes = build_hotel_report_pdf(report)

    filename = f"akreport_hotel_{hotel_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
