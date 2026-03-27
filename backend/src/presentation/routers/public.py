from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from src.domain.public_range import compute_public_price_range
from src.infrastructure.config import settings
from src.infrastructure.db.models import BodyPart, Studio, Style
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/public", tags=["public"])


class EstimateRangeIn(BaseModel):
    style_id: int
    width_cm: float = Field(gt=0, le=200)
    height_cm: float = Field(gt=0, le=200)
    body_part_id: int | None = None


class EstimateRangeOut(BaseModel):
    price_low: float
    price_high: float
    area_cm2: float
    k_style: float
    k_skin: float
    min_k_place: float
    max_k_place: float


@router.post("/estimate-range", response_model=EstimateRangeOut)
def estimate_range(
    body: EstimateRangeIn,
    db: Annotated[Session, Depends(get_db)],
) -> EstimateRangeOut:
    style = db.query(Style).filter(Style.id == body.style_id).first()
    if style is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Style not found")

    k_skin = 1.0
    if body.body_part_id is not None:
        bp = db.query(BodyPart).filter(BodyPart.id == body.body_part_id).first()
        if bp is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Body part not found")
        k_skin = bp.skin_complexity

    row = db.query(func.min(Studio.k_place), func.max(Studio.k_place)).first()
    min_k = float(row[0]) if row[0] is not None else 1.0
    max_k = float(row[1]) if row[1] is not None else 1.12
    if min_k <= 0:
        min_k = 1.0
    if max_k < min_k:
        max_k = min_k

    area_cm2 = body.width_cm * body.height_cm
    low, high = compute_public_price_range(
        width_cm=body.width_cm,
        height_cm=body.height_cm,
        k_style=style.complexity_multiplier,
        k_skin=k_skin,
        min_k_place=min_k,
        max_k_place=max_k,
        base_per_cm2=settings.client_base_per_cm2,
        low_pct=settings.client_range_low_pct,
        high_pct=settings.client_range_high_pct,
    )
    return EstimateRangeOut(
        price_low=low,
        price_high=high,
        area_cm2=round(area_cm2, 2),
        k_style=style.complexity_multiplier,
        k_skin=k_skin,
        min_k_place=min_k,
        max_k_place=max_k,
    )
