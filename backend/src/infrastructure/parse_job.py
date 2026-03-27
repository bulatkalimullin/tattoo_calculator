"""Weekly parse: scrape, dedupe, outlier filter, write price_log, refresh medians."""

from collections import defaultdict
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.domain.stats import remove_outliers_gt_percent_from_mean
from src.infrastructure.db.models import Material, ParseRun, PriceLog
from src.infrastructure.scrapers.base import DistributorAdapter, RawOffer


def _group_offers(offers: list[RawOffer]) -> dict[str, list[RawOffer]]:
    by_key: dict[str, list[RawOffer]] = defaultdict(list)
    for o in offers:
        by_key[o.normalized_key].append(o)
    return by_key


def apply_parse_batch(db: Session, offers: list[RawOffer]) -> int:
    """Map offers to materials, filter outliers per key, log prices, refresh averages."""
    if not offers:
        return 0

    keys = list({o.normalized_key for o in offers})
    materials = db.query(Material).filter(Material.normalized_key.in_(keys)).all()
    key_to_id = {m.normalized_key: m.id for m in materials}

    grouped = _group_offers(offers)
    inserted = 0
    now = datetime.utcnow()

    for norm_key, group in grouped.items():
        mid = key_to_id.get(norm_key)
        if mid is None:
            continue
        prices = [o.price for o in group]
        cleaned = remove_outliers_gt_percent_from_mean(prices, deviation=0.4)
        if not cleaned:
            cleaned = prices
        ok = set(cleaned)
        for o in group:
            if o.price in ok:
                db.add(
                    PriceLog(
                        material_id=mid,
                        price=o.price,
                        source=o.source,
                        timestamp=now,
                    )
                )
                inserted += 1

    db.commit()
    refresh_material_medians_sql(db)
    return inserted


def refresh_material_medians_sql(db: Session) -> None:
    """Median over last 7 days via PostgreSQL percentile_cont."""
    db.execute(
        text(
            """
            INSERT INTO material_averages (material_id, median_price, updated_at)
            SELECT material_id,
                   (percentile_cont(0.5) WITHIN GROUP (ORDER BY price))::double precision,
                   NOW()
            FROM price_log
            WHERE timestamp >= NOW() - INTERVAL '7 days'
            GROUP BY material_id
            ON CONFLICT (material_id) DO UPDATE SET
                median_price = EXCLUDED.median_price,
                updated_at = EXCLUDED.updated_at
            """
        )
    )
    db.commit()


async def run_all_adapters(adapters: list[DistributorAdapter]) -> list[RawOffer]:
    out: list[RawOffer] = []
    for a in adapters:
        part = await a.fetch_offers()
        out.extend(part)
    return out


async def run_weekly_parse_async(db: Session, adapters: list[DistributorAdapter]) -> int:
    started = datetime.utcnow()
    status = "success"
    err_msg: str | None = None
    n = 0
    try:
        offers = await run_all_adapters(adapters)
        n = apply_parse_batch(db, offers)
    except Exception as e:
        status = "error"
        err_msg = str(e)[:4000]
    finally:
        db.add(
            ParseRun(
                started_at=started,
                finished_at=datetime.utcnow(),
                status=status,
                error_message=err_msg,
                rows_inserted=n,
            )
        )
        db.commit()
    return n
