"""Seed reference data for Nizhnekamsk MVP. Run after migrations."""

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.infrastructure.db.models import (
    BodyPart,
    Brand,
    Master,
    Material,
    MaterialAverage,
    MaterialCategory,
    PriceLog,
    Studio,
    Style,
    User,
)
from src.infrastructure.db.session import SessionLocal
from src.infrastructure.security import hash_password


def seed() -> None:
    db: Session = SessionLocal()
    try:
        if db.query(Style).first():
            print("Already seeded, skip")
            return

        studio = Studio(name="InkScale Центр", k_place=1.15)
        studio_edge = Studio(name="Нижнекамск окраина", k_place=0.95)
        db.add(studio)
        db.add(studio_edge)
        db.flush()

        user = User(
            email="master@inkscale.local",
            hashed_password=hash_password("password123"),
            is_active=True,
        )
        db.add(user)
        db.flush()

        master = Master(
            user_id=user.id,
            name="Демо Мастер",
            base_rate=2500.0,
            studio_id=studio.id,
        )
        db.add(master)

        styles = [
            Style(name="minimalism", complexity_multiplier=0.8),
            Style(name="old_school", complexity_multiplier=1.1),
            Style(name="realism", complexity_multiplier=1.5),
            Style(name="hyperrealism", complexity_multiplier=1.6),
        ]
        for s in styles:
            db.add(s)

        parts = [
            BodyPart(zone_name="forearm", skin_complexity=1.0),
            BodyPart(zone_name="elbow", skin_complexity=1.2),
            BodyPart(zone_name="ribs", skin_complexity=1.2),
        ]
        for p in parts:
            db.add(p)

        cat_needle = MaterialCategory(name="cartridges")
        cat_ink = MaterialCategory(name="ink")
        cat_film = MaterialCategory(name="film")
        db.add(cat_needle)
        db.add(cat_ink)
        db.add(cat_film)
        db.flush()

        b_kw = Brand(name="Kwadron", origin_country="PL")
        b_wf = Brand(name="World Famous", origin_country="US")
        db.add(b_kw)
        db.add(b_wf)
        db.flush()

        materials = [
            Material(
                brand_id=b_kw.id,
                category_id=cat_needle.id,
                name="Kwadron 1203RL",
                unit_type="cartridge",
                normalized_key="kwadron_1203rl",
            ),
            Material(
                brand_id=b_wf.id,
                category_id=cat_ink.id,
                name="World Famous Black 30ml",
                unit_type="ml",
                normalized_key="world_famous_black_30ml",
            ),
            Material(
                brand_id=b_kw.id,
                category_id=cat_film.id,
                name="Stencil film 10m",
                unit_type="m",
                normalized_key="stencil_film_10m",
            ),
        ]
        for m in materials:
            db.add(m)
        db.flush()

        now = datetime.utcnow()
        seeds = [
            (materials[0].id, 430.0, "seed"),
            (materials[0].id, 440.0, "seed"),
            (materials[1].id, 880.0, "seed"),
            (materials[1].id, 900.0, "seed"),
            (materials[2].id, 1180.0, "seed"),
        ]
        for mid, price, src in seeds:
            db.add(PriceLog(material_id=mid, price=price, source=src, timestamp=now))

        db.flush()
        for m in materials:
            db.merge(
                MaterialAverage(material_id=m.id, median_price=0.0, updated_at=now)
            )
        db.commit()

        db.execute(
            text(
                """
                INSERT INTO material_averages (material_id, median_price, updated_at)
                SELECT material_id,
                       (percentile_cont(0.5) WITHIN GROUP (ORDER BY price))::double precision,
                       NOW()
                FROM price_log
                GROUP BY material_id
                ON CONFLICT (material_id) DO UPDATE SET
                    median_price = EXCLUDED.median_price,
                    updated_at = EXCLUDED.updated_at
                """
            )
        )
        db.commit()
        print("Seed OK")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
