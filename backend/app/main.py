from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, engine

from app.models.hotel import Hotel
from app.models.review import Review

print("TABLES:", list(Base.metadata.tables.keys()))
Base.metadata.create_all(bind=engine)

from app.api.v1.routes_health import router as health_router
from app.api.v1.routes_hotels import router as hotels_router
from app.api.v1.routes_insights import router as insights_router
from app.api.v1.routes_reviews import router as reviews_router
from app.api.v1 import routes_reports

app = FastAPI(title=settings.APP_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router, prefix="/api/v1")
app.include_router(hotels_router, prefix="/api/v1")
app.include_router(insights_router, prefix="/api/v1")
app.include_router(reviews_router, prefix="/api/v1")
app.include_router(routes_reports.router, prefix="/api/v1")
