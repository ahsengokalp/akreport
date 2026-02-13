import random
import time

sample_reviews = [
    ("Temizlik çok kötüydü, odalar pis kokuyordu.", 1),
    ("Personel çok ilgili ve güler yüzlüydü.", 5),
    ("Kahvaltı yetersizdi.", 2),
    ("Konumu harika, her yere yakın.", 5),
    ("Oda küçüktü ama temizdi.", 3),
    ("Gürültüden uyuyamadık.", 1),
    ("Fiyat performans olarak iyiydi.", 4),
]

def generate_fake_reviews(count=20):
    reviews = []

    for i in range(count):
        text, rating = random.choice(sample_reviews)

        reviews.append({
            "author_name": f"User{i}",
            "rating": rating,
            "text": text,
            "time": int(time.time()),
            "relative_time_description": "1 gün önce"
        })

    return reviews
