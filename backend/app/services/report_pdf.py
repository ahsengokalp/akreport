from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def build_hotel_report_pdf(report: dict) -> bytes:
    """
    report = insights endpoint'inin döndürdüğü dict
    """
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    x = 40
    y = height - 50

    hotel_name = report.get("hotel", {}).get("name", "Unknown Hotel")
    totals = report.get("totals", {})
    complaints = report.get("top_complaints", [])
    strengths = report.get("top_strengths", [])
    dist = report.get("category_distribution", {})

    c.setFont("Helvetica-Bold", 18)
    c.drawString(x, y, f"AkReport - Otel Yorum Analizi")
    y -= 22

    c.setFont("Helvetica", 11)
    c.drawString(x, y, f"Otel: {hotel_name}")
    y -= 14
    c.drawString(x, y, f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 22

    # Genel özet
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "Genel Özet")
    y -= 16

    c.setFont("Helvetica", 11)
    c.drawString(x, y, f"Toplam Yorum: {totals.get('reviews', 0)}")
    y -= 14
    c.drawString(x, y, f"Pozitif: {totals.get('pos', 0)}   Negatif: {totals.get('neg', 0)}   Nötr: {totals.get('neu', 0)}")
    y -= 22

    # En çok şikayet
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "En Çok Şikayet Edilen Konular (Top 5)")
    y -= 16
    c.setFont("Helvetica", 11)

    if not complaints:
        c.drawString(x, y, "Negatif şikayet bulunamadı.")
        y -= 14
    else:
        for i, item in enumerate(complaints, start=1):
            line = f"{i}. {item['category']}  | Negatif: {item['neg_count']}  | Oran: {int(item['neg_ratio']*100)}%"
            c.drawString(x, y, line)
            y -= 14

    y -= 10

    # Güçlü yönler
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "Güçlü Yönler (Top 5)")
    y -= 16
    c.setFont("Helvetica", 11)

    if not strengths:
        c.drawString(x, y, "Pozitif güçlü yön bulunamadı.")
        y -= 14
    else:
        for i, item in enumerate(strengths, start=1):
            line = f"{i}. {item['category']}  | Pozitif: {item['pos_count']}  | Oran: {int(item['pos_ratio']*100)}%"
            c.drawString(x, y, line)
            y -= 14

    y -= 10

    # Kategori dağılımı
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "Kategori Dağılımı")
    y -= 16
    c.setFont("Helvetica", 11)

    if not dist:
        c.drawString(x, y, "Kategori verisi yok.")
        y -= 14
    else:
        # Satır satır yaz, sayfa taşarsa yeni sayfa
        for cat, count in sorted(dist.items(), key=lambda kv: kv[1], reverse=True):
            if y < 80:
                c.showPage()
                y = height - 60
                c.setFont("Helvetica-Bold", 13)
                c.drawString(x, y, "Kategori Dağılımı (devam)")
                y -= 16
                c.setFont("Helvetica", 11)

            c.drawString(x, y, f"- {cat}: {count}")
            y -= 14

    c.showPage()
    c.save()
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes
