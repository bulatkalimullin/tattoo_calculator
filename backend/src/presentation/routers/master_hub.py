from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.infrastructure.db.models import Material, MaterialAverage, Master, MasterFavorite
from src.infrastructure.db.session import get_db
from src.presentation.deps import get_current_master

router = APIRouter(prefix="/api/v1/master", tags=["master_hub"])


class MasterSelfOut(BaseModel):
    id: int
    name: str
    base_rate: float


@router.get("/me", response_model=MasterSelfOut)
def master_me(
    master: Annotated[Master, Depends(get_current_master)],
) -> MasterSelfOut:
    return MasterSelfOut(id=master.id, name=master.name, base_rate=master.base_rate)


class FavoriteOut(BaseModel):
    id: int
    material_id: int
    name: str


class FavoritePriceRow(BaseModel):
    material_id: int
    name: str
    median_now: float
    median_prev_week: float | None
    price_up: bool


class AddFavoriteIn(BaseModel):
    material_id: int = Field(gt=0)


@router.get("/favorites", response_model=list[FavoriteOut])
def list_favorites(
    db: Annotated[Session, Depends(get_db)],
    master: Annotated[Master, Depends(get_current_master)],
) -> list[FavoriteOut]:
    rows = (
        db.query(MasterFavorite, Material)
        .join(Material, Material.id == MasterFavorite.material_id)
        .filter(MasterFavorite.master_id == master.id)
        .all()
    )
    return [
        FavoriteOut(id=fav.id, material_id=mat.id, name=mat.name) for fav, mat in rows
    ]


@router.post("/favorites", response_model=FavoriteOut)
def add_favorite(
    body: AddFavoriteIn,
    db: Annotated[Session, Depends(get_db)],
    master: Annotated[Master, Depends(get_current_master)],
) -> FavoriteOut:
    mat = db.query(Material).filter(Material.id == body.material_id).first()
    if mat is None:
        raise HTTPException(status_code=404, detail="Material not found")
    exists = (
        db.query(MasterFavorite)
        .filter(
            MasterFavorite.master_id == master.id,
            MasterFavorite.material_id == body.material_id,
        )
        .first()
    )
    if exists:
        return FavoriteOut(id=exists.id, material_id=mat.id, name=mat.name)
    fav = MasterFavorite(master_id=master.id, material_id=body.material_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return FavoriteOut(id=fav.id, material_id=mat.id, name=mat.name)


@router.delete("/favorites/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    material_id: int,
    db: Annotated[Session, Depends(get_db)],
    master: Annotated[Master, Depends(get_current_master)],
) -> None:
    fav = (
        db.query(MasterFavorite)
        .filter(
            MasterFavorite.master_id == master.id,
            MasterFavorite.material_id == material_id,
        )
        .first()
    )
    if fav:
        db.delete(fav)
        db.commit()


@router.get("/favorites/prices", response_model=list[FavoritePriceRow])
def favorites_dashboard(
    db: Annotated[Session, Depends(get_db)],
    master: Annotated[Master, Depends(get_current_master)],
) -> list[FavoritePriceRow]:
    favs = (
        db.query(MasterFavorite, Material)
        .join(Material, Material.id == MasterFavorite.material_id)
        .filter(MasterFavorite.master_id == master.id)
        .all()
    )
    out: list[FavoritePriceRow] = []
    for _, mat in favs:
        avg = db.query(MaterialAverage).filter(MaterialAverage.material_id == mat.id).first()
        median_now = avg.median_price if avg else 0.0
        prev_row = db.execute(
            text(
                """
                SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY price)::float
                FROM price_log
                WHERE material_id = :mid
                  AND timestamp >= NOW() - INTERVAL '14 days'
                  AND timestamp < NOW() - INTERVAL '7 days'
                """
            ),
            {"mid": mat.id},
        ).first()
        median_prev = float(prev_row[0]) if prev_row and prev_row[0] is not None else None
        up = False
        if median_prev is not None and median_prev > 0 and median_now > median_prev * 1.02:
            up = True
        out.append(
            FavoritePriceRow(
                material_id=mat.id,
                name=mat.name,
                median_now=median_now,
                median_prev_week=median_prev,
                price_up=up,
            )
        )
    return out
