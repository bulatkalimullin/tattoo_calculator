from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.domain.calculator import compute_session_price
from src.infrastructure.config import settings
from src.infrastructure.db.models import BodyPart, Estimate, Master, MaterialAverage, Style, User
from src.infrastructure.db.session import get_db
from src.presentation.deps import get_current_user
from src.presentation.schemas import EstimateRequest, EstimateResponse

router = APIRouter(prefix="/api/v1", tags=["estimate"])


def _compute(
    body: EstimateRequest,
    db: Session,
) -> tuple[EstimateResponse, dict]:
    master = db.query(Master).filter(Master.id == body.master_id).first()
    if master is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Master not found")
    style = db.query(Style).filter(Style.id == body.style_id).first()
    if style is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Style not found")
    k_skin = 1.0
    if body.body_part_id is not None:
        bp = db.query(BodyPart).filter(BodyPart.id == body.body_part_id).first()
        if bp is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Body part not found")
        k_skin = bp.skin_complexity

    k_place = 1.0
    if master.studio_id is not None and master.studio is not None:
        k_place = master.studio.k_place

    lines: list[tuple[float, float]] = []
    for line in body.materials:
        avg = (
            db.query(MaterialAverage)
            .filter(MaterialAverage.material_id == line.material_id)
            .first()
        )
        if avg is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No average price for material {line.material_id}",
            )
        lines.append((avg.median_price, line.quantity))

    bd = compute_session_price(
        material_lines=lines,
        t_est_hours=body.t_est_hours,
        r_base=master.base_rate,
        k_style=style.complexity_multiplier,
        k_place=k_place,
        k_skin=k_skin,
        logistics_percent=settings.logistics_percent,
    )
    consumables_cost = bd.materials_subtotal + bd.logistics_fix
    net_profit = round(bd.total_price - consumables_cost - body.session_rent, 2)
    snap = {
        "master_id": body.master_id,
        "style_id": body.style_id,
        "body_part_id": body.body_part_id,
        "t_est_hours": body.t_est_hours,
        "session_rent": body.session_rent,
        "materials": [m.model_dump() for m in body.materials],
        "breakdown": {
            "materials_subtotal": bd.materials_subtotal,
            "time_cost": bd.time_cost,
            "k_style": bd.k_style,
            "k_place": bd.k_place,
            "k_skin": bd.k_skin,
            "logistics_fix": bd.logistics_fix,
            "consumables_cost": consumables_cost,
            "net_profit": net_profit,
        },
    }
    return EstimateResponse(total_price=bd.total_price, breakdown=snap), snap


@router.post("/estimate", response_model=EstimateResponse)
def estimate_price(
    body: EstimateRequest,
    db: Annotated[Session, Depends(get_db)],
) -> EstimateResponse:
    res, _ = _compute(body, db)
    return res


@router.post("/estimate/save", response_model=EstimateResponse)
def estimate_save(
    body: EstimateRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> EstimateResponse:
    res, _ = _compute(body, db)
    master = db.query(Master).filter(Master.id == body.master_id).first()
    if master is None:
        raise HTTPException(status_code=404, detail="Master not found")
    if master.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your master profile")
    est = Estimate(
        master_id=body.master_id,
        style_id=body.style_id,
        body_part_id=body.body_part_id,
        total_price=res.total_price,
        json_snapshot=res.breakdown,
    )
    db.add(est)
    db.commit()
    return res
