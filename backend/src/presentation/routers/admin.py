from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.infrastructure.config import settings
from src.infrastructure.db.models import MaterialAverage, ParseRun, PriceAdminAudit
from src.infrastructure.db.session import SessionLocal, get_db
from src.infrastructure.parse_job import run_weekly_parse_async
from src.infrastructure.scrapers import (
    DistributorAAdapter,
    DistributorBAdapter,
    DistributorCAdapter,
)

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def _adapters() -> list:
    return [
        DistributorAAdapter(settings.distributor_a_url),
        DistributorBAdapter(settings.distributor_b_url),
        DistributorCAdapter(settings.distributor_c_url),
    ]


async def _parse_task() -> None:
    db = SessionLocal()
    try:
        await run_weekly_parse_async(db, _adapters())
    finally:
        db.close()


@router.post("/parse")
async def trigger_parse(
    background_tasks: BackgroundTasks,
    x_admin_token: Annotated[str | None, Header()] = None,
) -> dict[str, str]:
    if x_admin_token != settings.parse_admin_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    background_tasks.add_task(_parse_task)
    return {"status": "scheduled"}


class ParseRunOut(BaseModel):
    id: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    error_message: str | None
    rows_inserted: int


class MaterialPricePatch(BaseModel):
    price: float = Field(gt=0)
    reason: str | None = Field(default=None, max_length=500)


def _admin_ok(x_admin_token: str | None) -> None:
    if x_admin_token != settings.parse_admin_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")


@router.get("/parse-runs", response_model=list[ParseRunOut])
def list_parse_runs(
    db: Annotated[Session, Depends(get_db)],
    x_admin_token: Annotated[str | None, Header()] = None,
    limit: int = 50,
) -> list[ParseRunOut]:
    _admin_ok(x_admin_token)
    rows = (
        db.query(ParseRun).order_by(ParseRun.started_at.desc()).limit(min(limit, 200)).all()
    )
    return [
        ParseRunOut(
            id=r.id,
            started_at=r.started_at,
            finished_at=r.finished_at,
            status=r.status,
            error_message=r.error_message,
            rows_inserted=r.rows_inserted,
        )
        for r in rows
    ]


@router.patch("/materials/{material_id}/price")
def patch_material_median(
    material_id: int,
    body: MaterialPricePatch,
    db: Annotated[Session, Depends(get_db)],
    x_admin_token: Annotated[str | None, Header()] = None,
) -> dict[str, float]:
    _admin_ok(x_admin_token)
    avg = (
        db.query(MaterialAverage)
        .filter(MaterialAverage.material_id == material_id)
        .first()
    )
    old = float(avg.median_price) if avg else 0.0
    if avg is None:
        avg = MaterialAverage(material_id=material_id, median_price=body.price, updated_at=datetime.utcnow())
        db.add(avg)
    else:
        avg.median_price = body.price
        avg.updated_at = datetime.utcnow()
    db.add(
        PriceAdminAudit(
            material_id=material_id,
            old_price=old,
            new_price=body.price,
            reason=body.reason,
            created_at=datetime.utcnow(),
        )
    )
    db.commit()
    return {"material_id": material_id, "median_price": body.price}
