from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.infrastructure.db.models import BodyPart, Master, Material, Style
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])


class MaterialOut(BaseModel):
    id: int
    name: str
    normalized_key: str
    brand_id: int


class MasterOut(BaseModel):
    id: int
    name: str
    base_rate: float


@router.get("/materials", response_model=list[MaterialOut])
def list_materials(db: Annotated[Session, Depends(get_db)]) -> list[MaterialOut]:
    materials = db.query(Material).all()
    return [
        MaterialOut(id=m.id, name=m.name, normalized_key=m.normalized_key, brand_id=m.brand_id)
        for m in materials
    ]


@router.get("/styles", response_model=list[dict])
def list_styles(db: Annotated[Session, Depends(get_db)]) -> list[dict]:
    styles = db.query(Style).all()
    return [{"id": s.id, "name": s.name, "complexity_multiplier": s.complexity_multiplier} for s in styles]


@router.get("/body-parts", response_model=list[dict])
def list_body_parts(db: Annotated[Session, Depends(get_db)]) -> list[dict]:
    parts = db.query(BodyPart).all()
    return [{"id": p.id, "zone_name": p.zone_name, "skin_complexity": p.skin_complexity} for p in parts]


@router.get("/masters", response_model=list[MasterOut])
def list_masters(db: Annotated[Session, Depends(get_db)]) -> list[MasterOut]:
    masters = db.query(Master).all()
    return [MasterOut(id=m.id, name=m.name, base_rate=m.base_rate) for m in masters]
