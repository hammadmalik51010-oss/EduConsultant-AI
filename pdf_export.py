from datetime import date
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

FONT_DIR = Path(__file__).resolve().parent / "fonts"
# Bundled fonts so that Turkish letters (ş, ğ, İ) print correctly.
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold")

DISCLAIMER = ("Specific admission requirements, minimum GPA thresholds, and application deadlines are not "
              "available in the current EduConsult AI database; please check the official university links "
              "provided above for these details.")

CELL = ParagraphStyle("cell", fontName="DejaVu", fontSize=7, leading=9)
HEAD = ParagraphStyle("head", parent=CELL, fontName="DejaVu-Bold", textColor=colors.white)
TITLE = ParagraphStyle("title", parent=CELL, fontName="DejaVu-Bold", fontSize=14, leading=18)
BODY = ParagraphStyle("body", parent=CELL, fontSize=9, leading=13)


def _p(text, style=CELL):
    return Paragraph(escape(str(text or "—")), style)


def _page_number(canvas, doc):
    canvas.setFont("DejaVu", 7)
    canvas.drawRightString(landscape(A4)[0] - 10 * mm, 6 * mm, f"Page {doc.page}")


def build_pdf(records):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), leftMargin=10 * mm, rightMargin=10 * mm,
                            topMargin=10 * mm, bottomMargin=12 * mm,
                            title="Istanbul University Fees")
    notes = {}
    rows = [[_p(h, HEAD) for h in ("University", "Program", "Level", "Tuition", "Fee basis / status",
                                   "Language / duration", "Year", "Note", "Official link")]]
    for r in records:
        amount = r.get("tuition_amount")
        fee = "Not confirmed" if amount is None else f'{amount:,.0f} {r.get("currency") or ""}'
        note = (r.get("notes") or "").strip()
        number = notes.setdefault(note, len(notes) + 1) if note else ""
        url = r.get("source_url")
        link = Paragraph(f'<a href={quoteattr(url)} color="blue">Open link</a>', CELL) if url else _p("")
        rows.append([
            _p(f'{r.get("university")} ({r.get("university_type")})'), _p(r.get("program")),
            _p(r.get("study_level")), _p(fee),
            _p(f'{r.get("fee_basis") or "—"} / {r.get("fee_status") or "—"}'),
            _p(f'{r.get("language") or "—"} / {r.get("duration") or "—"}'), _p(r.get("academic_year")), _p(number), link,
        ])
    table = LongTable(rows, repeatRows=1,
                      colWidths=[w * mm for w in (40, 58, 18, 22, 54, 36, 18, 11, 20)])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#c5ded8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef7f5")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story = [Paragraph("Istanbul University Fees", TITLE),
             _p(f"{len(records)} program records • Downloaded {date.today():%d %B %Y}", BODY),
             Spacer(1, 4 * mm), table, Spacer(1, 5 * mm), _p(DISCLAIMER, BODY)]
    if notes:
        story += [Spacer(1, 5 * mm), Paragraph("<b>Notes</b>", BODY)]
        story += [_p(f"{number}. {note}") for note, number in notes.items()]
    doc.build(story, onFirstPage=_page_number, onLaterPages=_page_number)
    return buffer.getvalue()
