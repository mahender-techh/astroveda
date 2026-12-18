from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re
from typing import Any

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import Response

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)

router = APIRouter()


# Telugu Unicode font:
# Windows commonly includes Nirmala UI. For deployment, place a Telugu-capable
# TTF such as NotoSansTelugu-Regular.ttf in app/assets/fonts and set
# ASTROVEDA_TELUGU_FONT to its full path.
def _register_telugu_font() -> str:
    candidates = [
        Path(__import__("os").environ.get("ASTROVEDA_TELUGU_FONT", "")),
        Path(r"C:\Windows\Fonts\Nirmala.ttf"),
        Path(r"C:\Windows\Fonts\Nirmala UI.ttf"),
        Path(__file__).resolve().parents[1] / "assets" / "fonts" / "NotoSansTelugu-Regular.ttf",
    ]

    for path in candidates:
        if str(path) and path.is_file():
            if "AstrovedaTelugu" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("AstrovedaTelugu", str(path), shapable=True))
            return "AstrovedaTelugu"

    raise RuntimeError(
        "Telugu font not found. Install Nirmala UI on Windows or place "
        "NotoSansTelugu-Regular.ttf in app/assets/fonts and retry."
    )


def _safe(value: Any, default: str = "—") -> str:
    if value is None or value == "":
        return default
    return str(value)


def _fmt(value: Any, digits: int = 4) -> str:
    try:
        return f"{float(value):.{digits}f}"
    except (TypeError, ValueError):
        return _safe(value)


def _styles(telugu_font: str) -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "AstroTitle", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=22, leading=27, textColor=colors.HexColor("#6B4325"),
            alignment=TA_CENTER, spaceAfter=3 * mm,
        ),
        "subtitle": ParagraphStyle(
            "AstroSubtitle", parent=base["Normal"], fontName=telugu_font,
            fontSize=10, leading=15, textColor=colors.HexColor("#765A3B"),
            alignment=TA_CENTER, spaceAfter=5 * mm,
        ),
        "heading": ParagraphStyle(
            "AstroHeading", parent=base["Heading2"], fontName=telugu_font,
            fontSize=13, leading=18, textColor=colors.HexColor("#6B4325"),
            spaceBefore=4 * mm, spaceAfter=2 * mm,
        ),
        "body": ParagraphStyle(
            "AstroBody", parent=base["BodyText"], fontName=telugu_font,
            fontSize=8.5, leading=13,
        ),
        "small": ParagraphStyle(
            "AstroSmall", parent=base["BodyText"], fontName=telugu_font,
            fontSize=7.5, leading=10,
        ),
        "center": ParagraphStyle(
            "AstroCenter", parent=base["BodyText"], fontName=telugu_font,
            fontSize=8, leading=11, alignment=TA_CENTER,
        ),
    }


def _p(text: Any, style: ParagraphStyle) -> Paragraph:
    # Paragraph interprets XML markup; escape user-provided text.
    from xml.sax.saxutils import escape
    return Paragraph(escape(_safe(text)), style)


def _make_table(rows: list[list[Any]], widths=None, header=True) -> Table:
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8C6A8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1E5D1")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#56371F")),
        ]
    table.setStyle(TableStyle(commands))
    return table


def build_kundali_pdf(payload: dict[str, Any]) -> bytes:
    chart = payload.get("chart")
    divisional = payload.get("divisional_charts") or {}

    if not isinstance(chart, dict) or not chart.get("houses"):
        raise ValueError("PDF request must include chart data with houses.")

    telugu_font = _register_telugu_font()
    styles = _styles(telugu_font)

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=15 * mm, leftMargin=15 * mm,
        topMargin=15 * mm, bottomMargin=16 * mm,
        title="Astroveda - Bilingual Kundali Report",
        author="Astroveda",
    )

    story: list[Any] = []
    story.append(Paragraph("ASTROVEDA", styles["title"]))
    story.append(Paragraph("జన్మ కుండలి నివేదిక | Bilingual Vedic Birth Chart Report", styles["subtitle"]))
    story.append(Spacer(1, 2 * mm))

    birth = chart.get("birth_details") or {}
    asc = chart.get("ascendant") or {}
    astro = chart.get("astronomy") or {}

    story.append(Paragraph("జన్మ వివరాలు | Birth Details", styles["heading"]))
    details = [
        [_p("వివరం | Field", styles["body"]), _p("విలువ | Value", styles["body"])],
        [_p("పుట్టిన స్థలం | Birth Place", styles["body"]), _p(birth.get("birth_place"), styles["body"])],
        [_p("స్థానిక జనన సమయం | Local Birth Time", styles["body"]), _p(birth.get("birth_datetime_local") or birth.get("birth_datetime"), styles["body"])],
        [_p("అక్షాంశం | Latitude", styles["body"]), _p(payload.get("latitude", birth.get("latitude")), styles["body"])],
        [_p("రేఖాంశం | Longitude", styles["body"]), _p(payload.get("longitude", birth.get("longitude")), styles["body"])],
        [_p("అయనాంశం | Ayanamsha", styles["body"]), _p(chart.get("ayanamsha_mode"), styles["body"])],
        [_p("అయనాంశ విలువ | Ayanamsha Value", styles["body"]), _p(_fmt(astro.get("selected_ayanamsha", chart.get("ayanamsha_degrees")), 8), styles["body"])],
        [_p("లగ్నం | Ascendant", styles["body"]), _p(f'{_safe(asc.get("rashi"))} {_fmt(asc.get("degree_in_rashi"))}°', styles["body"])],
    ]
    story.append(_make_table(details, [70 * mm, 110 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("గ్రహ స్థితులు | Planetary Positions - D1", styles["heading"]))
    planet_header = ["గ్రహం | Planet", "రాశి | Sign", "డిగ్రీ | Degree", "నక్షత్రం | Nakshatra", "పాదం | Pada", "భావం | House"]
    planet_rows = [[_p(x, styles["small"]) for x in planet_header]]
    for planet in chart.get("planets", []):
        planet_rows.append([
            _p(planet.get("planet"), styles["small"]),
            _p(planet.get("rashi"), styles["small"]),
            _p(_fmt(planet.get("degree_in_rashi")), styles["small"]),
            _p(planet.get("nakshatra"), styles["small"]),
            _p(planet.get("pada"), styles["small"]),
            _p(planet.get("house"), styles["small"]),
        ])
    story.append(_make_table(planet_rows, [25*mm, 28*mm, 25*mm, 47*mm, 20*mm, 20*mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("పన్నెండు భావాలు | Twelve Houses - D1", styles["heading"]))
    house_rows = [[_p(x, styles["small"]) for x in ["భావం | House", "రాశి | Sign", "అధిపతి | Lord", "గ్రహాలు | Planets"]]]
    for house in chart.get("houses", []):
        names = ", ".join(p.get("planet", "") for p in house.get("planets", [])) or "—"
        house_rows.append([
            _p(house.get("house_number"), styles["small"]),
            _p(house.get("rashi"), styles["small"]),
            _p(house.get("lord"), styles["small"]),
            _p(names, styles["small"]),
        ])
    story.append(_make_table(house_rows, [25*mm, 40*mm, 35*mm, 65*mm]))

    # Include all available divisional charts, in stable Shodasha Vargas order.
    order = ["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12",
             "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60"]
    available = [(key, divisional[key]) for key in order if key in divisional and isinstance(divisional[key], dict)]
    if available:
        story.append(PageBreak())
        story.append(Paragraph("షోడశ వర్గ చక్రాలు | Shodasha Vargas - 16 Divisional Charts", styles["heading"]))

    for index, (key, varga) in enumerate(available):
        if index:
            story.append(Spacer(1, 5 * mm))
        varga_asc = varga.get("ascendant") or {}
        story.append(Paragraph(
            f'{key} - {_safe(varga.get("chart_type"))} | లగ్నం / Ascendant: '
            f'{_safe(varga_asc.get("rashi"))} ({_fmt(varga_asc.get("degree_in_rashi"))}°)',
            styles["heading"],
        ))
        rows = [[_p(x, styles["small"]) for x in ["గ్రహం | Planet", "రాశి | Sign", "డిగ్రీ | Degree", "భావం | House", "భావాధిపతి | Lord"]]]
        for planet in varga.get("planets", []):
            rows.append([
                _p(planet.get("planet"), styles["small"]),
                _p(planet.get("rashi"), styles["small"]),
                _p(_fmt(planet.get("degree_in_rashi")), styles["small"]),
                _p(planet.get("house"), styles["small"]),
                _p(planet.get("house_lord"), styles["small"]),
            ])
        story.append(_make_table(rows, [35*mm, 40*mm, 35*mm, 30*mm, 55*mm]))
        varga_houses = varga.get("houses", [])
        if varga_houses:
            compact = [[_p(x, styles["small"]) for x in ["భావం | House", "రాశి | Sign", "గ్రహాలు | Planets"]]]
            for house in varga_houses:
                names = ", ".join(p.get("planet", "") for p in house.get("planets", [])) or "—"
                compact.append([
                    _p(house.get("house_number"), styles["small"]),
                    _p(house.get("rashi"), styles["small"]),
                    _p(names, styles["small"]),
                ])
            story.append(Spacer(1, 2 * mm))
            story.append(_make_table(compact, [30*mm, 50*mm, 115*mm]))

    if not available:
        story.append(Paragraph(
            "విభాగ చక్రాల డేటా అందుబాటులో లేదు | Divisional chart data was not included in this request.",
            styles["body"],
        ))

    def footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D8C6A8"))
        canvas.line(15 * mm, 12 * mm, A4[0] - 15 * mm, 12 * mm)
        canvas.setFont(telugu_font, 7)
        canvas.setFillColor(colors.HexColor("#765A3B"))
        canvas.drawString(15 * mm, 7 * mm, "Astroveda | వేద జ్యోతిష్యం")
        canvas.drawRightString(A4[0] - 15 * mm, 7 * mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()


@router.post("/birth-chart/pdf")
def export_birth_chart_pdf(payload: dict[str, Any] = Body(...)):
    """Create a bilingual PDF from the chart data currently shown in the UI."""
    try:
        pdf_bytes = build_kundali_pdf(payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    filename = "Astroveda_Bilingual_Kundali.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
