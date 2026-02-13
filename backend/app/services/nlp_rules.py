import re

CATEGORY_RULES = {
    "temizlik": [r"\btemiz\b", r"\bkirli\b", r"\bpis\b", r"\bkoku\b"],
    "personel": [r"\bpersonel\b", r"\bgüler yüz\b", r"\bilgili\b", r"\bkaba\b"],
    "kahvaltı": [r"\bkahvaltı\b", r"\baçık büfe\b", r"\byetersiz\b"],
    "konum": [r"\bkonum\b", r"\bmerkezi\b", r"\byakın\b", r"\bulaşım\b"],
    "gürültü": [r"\bgürültü\b", r"\bses\b", r"\buyuyamad\b"],
    "fiyat": [r"\bfiyat\b", r"\bpahalı\b", r"\bucuz\b", r"\bperformans\b"],
    "oda": [r"\boda\b", r"\bküçük\b", r"\bgeniş\b", r"\byatak\b"]
}

NEG_WORDS = [r"\bkötü\b", r"\bberbat\b", r"\bkaba\b", r"\byetersiz\b", r"\bpis\b", r"\bkirli\b", r"\buyuyamad\b"]
POS_WORDS = [r"\bharika\b", r"\bmükemmel\b", r"\bgüzel\b", r"\bilgili\b", r"\bgüler yüz\b", r"\btemiz\b", r"\bmemnun\b"]

def detect_category(text: str) -> str:
    if not text:
        return "diğer"
    t = text.lower()
    for cat, patterns in CATEGORY_RULES.items():
        for p in patterns:
            if re.search(p, t):
                return cat
    return "diğer"

def detect_sentiment(text: str, rating: int | None) -> str:
    # rating varsa önce onu kullan (daha stabil)
    if rating is not None:
        if rating <= 2:
            return "neg"
        if rating == 3:
            return "neu"
        return "pos"

    if not text:
        return "neu"

    t = text.lower()
    neg = any(re.search(p, t) for p in NEG_WORDS)
    pos = any(re.search(p, t) for p in POS_WORDS)

    if neg and not pos:
        return "neg"
    if pos and not neg:
        return "pos"
    return "neu"
