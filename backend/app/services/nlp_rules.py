from collections import Counter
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

def detect_sentiment(text: str, rating: int | None = None) -> str:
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


def analyze_reviews(texts):
    sentiments = Counter()
    cats = Counter()
    pos_by_cat = Counter()
    neg_by_cat = Counter()

    for txt in texts:
        normalized = txt or ""
        s = detect_sentiment(normalized)
        c = detect_category(normalized)

        sentiments[s] += 1
        cats[c] += 1

        if s == "pos":
            pos_by_cat[c] += 1
        elif s == "neg":
            neg_by_cat[c] += 1

    total = len(texts)
    totals = {
        "reviews": total,
        "pos": sentiments["pos"],
        "neg": sentiments["neg"],
        "neu": sentiments["neu"],
    }

    top_complaints = []
    for cat, cnt in neg_by_cat.most_common(5):
        if cnt == 0:
            continue
        top_complaints.append(
            {
                "category": cat,
                "neg_count": cnt,
                "neg_ratio": cnt / max(cats[cat], 1),
            }
        )

    top_strengths = []
    for cat, cnt in pos_by_cat.most_common(5):
        if cnt == 0:
            continue
        top_strengths.append(
            {
                "category": cat,
                "pos_count": cnt,
                "pos_ratio": cnt / max(cats[cat], 1),
            }
        )

    return {
        "totals": totals,
        "category_distribution": dict(cats),
        "top_complaints": top_complaints,
        "top_strengths": top_strengths,
    }
