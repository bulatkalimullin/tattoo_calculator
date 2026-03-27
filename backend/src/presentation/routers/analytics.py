from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.infrastructure.db.session import get_db
from src.presentation.schemas import AnalyticsPoint, AnalyticsResponse

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/{material_id}", response_model=AnalyticsResponse)
def material_analytics(
    material_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> AnalyticsResponse:
    rows = db.execute(
        text(
            """
            SELECT to_char(date_trunc('day', timestamp), 'YYYY-MM-DD') AS day,
                   percentile_cont(0.5) WITHIN GROUP (ORDER BY price)::float AS med
            FROM price_log
            WHERE material_id = :mid
              AND timestamp >= NOW() - INTERVAL '90 days'
            GROUP BY date_trunc('day', timestamp)
            ORDER BY day
            """
        ),
        {"mid": material_id},
    ).fetchall()
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No price history")
    points = [AnalyticsPoint(t=r[0], price=float(r[1])) for r in rows]
    return AnalyticsResponse(material_id=material_id, points=points)
