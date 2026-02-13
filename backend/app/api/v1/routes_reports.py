from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.hotel import Hotel
from app.models.review import Review
from app.services.nlp_rules import analyze_reviews
from app.services.report_pdf import generate_report_pdf

router = APIRouter(tags=["reports"])

@router.get("/hotels/{hotel_id}/report.pdf")
def get_report_pdf(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    reviews = db.query(Review).filter(Review.hotel_id == hotel_id).all()
    insights = analyze_reviews([r.text for r in reviews]) if reviews else {
        "totals": {"reviews": 0, "pos": 0, "neg": 0, "neu": 0},
        "category_distribution": {},
        "top_complaints": [],
        "top_strengths": [],
    }

    pdf_bytes = generate_report_pdf(hotel_name=hotel.name, insights=insights)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="akreport_{hotel_id}.pdf"'}
    )
