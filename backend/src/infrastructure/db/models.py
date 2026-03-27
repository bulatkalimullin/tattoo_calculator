from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    telegram_id: Mapped[int | None] = mapped_column(Integer, nullable=True, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    master: Mapped["Master | None"] = relationship(back_populates="user", uselist=False)


class Studio(Base):
    __tablename__ = "studios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    k_place: Mapped[float] = mapped_column(Float, default=1.0)

    masters: Mapped[list["Master"]] = relationship(back_populates="studio")


class Master(Base):
    __tablename__ = "masters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    base_rate: Mapped[float] = mapped_column(Float)
    studio_id: Mapped[int | None] = mapped_column(ForeignKey("studios.id"), nullable=True)
    monthly_rent: Mapped[float] = mapped_column(Float, default=0.0)

    user: Mapped["User"] = relationship(back_populates="master")
    studio: Mapped["Studio | None"] = relationship(back_populates="masters")
    estimates: Mapped[list["Estimate"]] = relationship(back_populates="master")
    favorites: Mapped[list["MasterFavorite"]] = relationship(
        back_populates="master", cascade="all, delete-orphan"
    )


class Brand(Base):
    __tablename__ = "brands"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    origin_country: Mapped[str | None] = mapped_column(String(128), nullable=True)

    materials: Mapped[list["Material"]] = relationship(back_populates="brand")


class MaterialCategory(Base):
    __tablename__ = "material_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)

    materials: Mapped[list["Material"]] = relationship(back_populates="category")


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("material_categories.id"))
    name: Mapped[str] = mapped_column(String(512))
    unit_type: Mapped[str] = mapped_column(String(64))
    normalized_key: Mapped[str] = mapped_column(String(512), index=True)

    brand: Mapped["Brand"] = relationship(back_populates="materials")
    category: Mapped["MaterialCategory"] = relationship(back_populates="materials")
    price_logs: Mapped[list["PriceLog"]] = relationship(back_populates="material")
    average: Mapped["MaterialAverage | None"] = relationship(
        back_populates="material", uselist=False
    )
    favorites: Mapped[list["MasterFavorite"]] = relationship(back_populates="material")


class MasterFavorite(Base):
    __tablename__ = "master_favorites"
    __table_args__ = (UniqueConstraint("master_id", "material_id", name="uq_master_favorite"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    master_id: Mapped[int] = mapped_column(ForeignKey("masters.id", ondelete="CASCADE"))
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"))

    master: Mapped["Master"] = relationship(back_populates="favorites")
    material: Mapped["Material"] = relationship(back_populates="favorites")


class ParseRun(Base):
    __tablename__ = "parse_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(32))
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    rows_inserted: Mapped[int] = mapped_column(Integer, default=0)


class PriceAdminAudit(Base):
    __tablename__ = "price_admin_audit"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"))
    old_price: Mapped[float] = mapped_column(Float)
    new_price: Mapped[float] = mapped_column(Float)
    reason: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PriceLog(Base):
    __tablename__ = "price_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"), index=True)
    price: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(128))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    material: Mapped["Material"] = relationship(back_populates="price_logs")


class MaterialAverage(Base):
    __tablename__ = "material_averages"

    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"), primary_key=True)
    median_price: Mapped[float] = mapped_column(Float)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    material: Mapped["Material"] = relationship(back_populates="average")


class Style(Base):
    __tablename__ = "styles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    complexity_multiplier: Mapped[float] = mapped_column(Float)

    estimates: Mapped[list["Estimate"]] = relationship(back_populates="style")


class BodyPart(Base):
    __tablename__ = "body_parts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    zone_name: Mapped[str] = mapped_column(String(255), unique=True)
    skin_complexity: Mapped[float] = mapped_column(Float, default=1.0)

    estimates: Mapped[list["Estimate"]] = relationship(back_populates="body_part")


class Estimate(Base):
    __tablename__ = "estimates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    master_id: Mapped[int] = mapped_column(ForeignKey("masters.id"), index=True)
    style_id: Mapped[int] = mapped_column(ForeignKey("styles.id"))
    body_part_id: Mapped[int | None] = mapped_column(ForeignKey("body_parts.id"), nullable=True)
    total_price: Mapped[float] = mapped_column(Float)
    json_snapshot: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    master: Mapped["Master"] = relationship(back_populates="estimates")
    style: Mapped["Style"] = relationship(back_populates="estimates")
    body_part: Mapped["BodyPart | None"] = relationship(back_populates="estimates")
