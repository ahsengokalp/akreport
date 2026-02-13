from pydantic import BaseModel

class HotelCreate(BaseModel):
    name: str
    google_place_id: str

class HotelOut(BaseModel):
    id: int
    name: str
    google_place_id: str

    class Config:
        from_attributes = True
