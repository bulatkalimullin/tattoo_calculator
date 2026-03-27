from io import BytesIO
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from src.infrastructure.db.session import get_db
from src.presentation.routers.estimate import _compute
from src.presentation.schemas import EstimateRequest

router = APIRouter(prefix="/api/v1", tags=["pdf"])


@router.post("/estimate/pdf")
def estimate_pdf(
    body: EstimateRequest,
    db: Annotated[Session, Depends(get_db)],
) -> StreamingResponse:
    res, _ = _compute(body, db)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.drawString(72, 800, "InkScale NK — расчёт сеанса")
    c.drawString(72, 770, f"Итого: {res.total_price:.2f} ₽")
    y = 730
    for k, v in res.breakdown.items():
        if isinstance(v, dict):
            for kk, vv in v.items():
                c.drawString(72, y, f"{kk}: {vv}")
                y -= 16
        else:
            c.drawString(72, y, f"{k}: {v}")
            y -= 16
        if y < 72:
            c.showPage()
            y = 800
    c.save()
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="estimate.pdf"'},
    )
