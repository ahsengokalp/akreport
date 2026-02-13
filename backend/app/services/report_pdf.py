from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import os

# İstersen Türkçe karakter için font (Windows'ta Arial.ttf yolu değişebilir)
# Alternatif: DejaVuSans (repo'ya koyarsan en garanti)
# pdfmetrics.registerFont(TTFont("DejaVu", "app/assets/DejaVuSans.ttf"))

def generate_report_pdf(
    hotel_name: str,
    insights: dict,
    logo_path: str = "app/assets/logo.png",
) -> bytes:
    """
    insights örnek:
    {
      "totals": {"reviews": 30, "pos": 17, "neg": 11, "neu": 2},
      "category_distribution": {"temizlik": 4, ...},
      "top_complaints": [{"category":"temizlik","neg_count":4,"neg_ratio":1.0}, ...],
      "top_strengths": [{"category":"personel","pos_count":9,"pos_ratio":1.0}, ...]
    }
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="AkReport - Otel İçgörü Raporu",
        author="AkReport"
    )

    styles = getSampleStyleSheet()

    H1 = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0B1B3A"),
        spaceAfter=6,
    )
    SUB = ParagraphStyle(
        "SUB",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#3A4A66"),
        leading=14,
    )
    H2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0B1B3A"),
        spaceBefore=10,
        spaceAfter=6,
    )
    BODY = ParagraphStyle(
        "BODY",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1B2B4A"),
    )
    SMALL = ParagraphStyle(
        "SMALL",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#3A4A66"),
    )

    totals = insights.get("totals", {})
    category_distribution = insights.get("category_distribution", {}) or {}
    top_complaints = insights.get("top_complaints", []) or []
    top_strengths = insights.get("top_strengths", []) or []

    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")

    story = []

    # ===== Header (Logo + Title) =====
    header_row = []

    if os.path.exists(logo_path):
        img = Image(logo_path, width=18*mm, height=18*mm)
        img.hAlign = "LEFT"
        header_row.append(img)
    else:
        header_row.append(Paragraph("<b>Ak</b>", H1))

    title_block = [
        Paragraph("AkReport", H1),
        Paragraph(f"<b>Otel:</b> {hotel_name}<br/><b>Tarih:</b> {now_str}", SUB),
    ]
    header_row.append(title_block)

    header_table = Table([header_row], colWidths=[22*mm, 150*mm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(header_table)

    # İnce çizgi
    story.append(Table([[""]], colWidths=[172*mm], rowHeights=[1]))
    story[-1].setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#E6EEF8")),
    ]))
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Bu rapor, mevcut yorumlardan otomatik olarak üretilen özet içgörüleri içerir. "
        "Amaç; tekrar eden şikayetleri ve güçlü yönleri hızlıca görünür kılmaktır.",
        SMALL
    ))
    story.append(Spacer(1, 12))

    # ===== KPI Cards =====
    kpi_data = [
        ["Toplam Yorum", "Pozitif", "Negatif", "Nötr"],
        [
            str(totals.get("reviews", 0)),
            str(totals.get("pos", 0)),
            str(totals.get("neg", 0)),
            str(totals.get("neu", 0)),
        ]
    ]
    kpi = Table(kpi_data, colWidths=[43*mm, 43*mm, 43*mm, 43*mm], rowHeights=[10*mm, 12*mm])
    kpi.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0B1B3A")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 9),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BACKGROUND", (0,1), (-1,1), colors.HexColor("#F4F8FF")),
        ("TEXTCOLOR", (0,1), (-1,1), colors.HexColor("#0B1B3A")),
        ("FONTNAME", (0,1), (-1,1), "Helvetica-Bold"),
        ("FONTSIZE", (0,1), (-1,1), 14),
        ("BOX", (0,0), (-1,-1), 1, colors.HexColor("#D6E3F5")),
        ("INNERGRID", (0,0), (-1,-1), 1, colors.HexColor("#D6E3F5")),
    ]))
    story.append(kpi)
    story.append(Spacer(1, 14))

    # ===== Top Complaints / Strengths =====
    def build_top_table(items, mode="neg"):
        # mode: neg -> neg_count/neg_ratio, pos -> pos_count/pos_ratio
        rows = [["Kategori", "Adet", "Oran"]]
        for it in items[:5]:
            cat = it.get("category", "-")
            if mode == "neg":
                cnt = it.get("neg_count", 0)
                ratio = it.get("neg_ratio", 0)
            else:
                cnt = it.get("pos_count", 0)
                ratio = it.get("pos_ratio", 0)

            rows.append([cat, str(cnt), f"%{int(round(ratio*100))}"])

        t = Table(rows, colWidths=[90*mm, 40*mm, 40*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E6EEF8")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#0B1B3A")),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,0), 9),
            ("ALIGN", (1,1), (-1,-1), "CENTER"),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("BOX", (0,0), (-1,-1), 1, colors.HexColor("#D6E3F5")),
            ("INNERGRID", (0,0), (-1,-1), 1, colors.HexColor("#D6E3F5")),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FBFF")]),
        ]))
        return t

    story.append(Paragraph("En Çok Şikayet Edilen Alanlar (Top 5)", H2))
    story.append(build_top_table(top_complaints, mode="neg"))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Güçlü Yönler (Top 5)", H2))
    story.append(build_top_table(top_strengths, mode="pos"))
    story.append(Spacer(1, 12))

    # ===== Category Distribution =====
    story.append(Paragraph("Kategori Dağılımı", H2))
    if not category_distribution:
        story.append(Paragraph("Kategori dağılımı bulunamadı.", BODY))
    else:
        ordered = sorted(category_distribution.items(), key=lambda x: x[1], reverse=True)
        lines = "<br/>".join([f"• <b>{k}</b>: {v}" for k, v in ordered[:12]])
        story.append(Paragraph(lines, BODY))

    story.append(Spacer(1, 18))
    story.append(Paragraph("Not: Bu rapor demo amaçlı otomatik analiz çıktısıdır. Gelişmiş sürümde kaynak platform, tarih aralığı ve dil filtresi eklenebilir.", SMALL))

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
