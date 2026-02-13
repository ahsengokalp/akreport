from sqlalchemy import Column, Integer, String
from app.core.database import Base

class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    google_place_id = Column(String, nullable=False, unique=True, index=True)
