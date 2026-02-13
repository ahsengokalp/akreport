from datetime import datetime, timedelta
import random

POS = [
    "Personel çok ilgiliydi, tekrar gelirim.",
    "Konum mükemmel, her yere yakın.",
    "Kahvaltı çok güzeldi, çeşit boldu.",
    "Oda temiz ve düzenliydi.",
    "Fiyat/performans çok iyi.",
]
NEG = [
    "Oda temizliği yetersizdi.",
    "Kahvaltı zayıftı, çeşit azdı.",
    "Gürültü vardı, uyuyamadık.",
    "Banyo kötü kokuyordu.",
    "Fiyat pahalı geldi.",
]
NEU = [
    "Genel olarak ortalamaydı.",
    "İdare eder, çok beklentiyle gitmeyin.",
    "Kısa süreli konaklama için uygun.",
]


def generate_fake_reviews(hotel_name: str, count: int = 30):
    out = []
    now = datetime.utcnow()
    for i in range(count):
        t = random.random()
        if t < 0.45:
            text = random.choice(POS)
            rating = random.choice([4, 5])
        elif t < 0.85:
            text = random.choice(NEG)
            rating = random.choice([1, 2, 3])
        else:
            text = random.choice(NEU)
            rating = random.choice([3, 4])

        out.append(
            {
                "text": f"{text}",
                "rating": rating,
                "source": "demo",
                "author": f"guest_{i + 1}",
                "created_at": now - timedelta(days=random.randint(0, 120)),
            }
        )
    return out
