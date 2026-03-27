"""ARQ worker: weekly price parse (Monday 03:00, server local time)."""

from arq import cron
from arq.connections import RedisSettings

from src.infrastructure.config import settings
from src.infrastructure.db.session import SessionLocal
from src.infrastructure.parse_job import run_weekly_parse_async
from src.infrastructure.scrapers import (
    DistributorAAdapter,
    DistributorBAdapter,
    DistributorCAdapter,
)


def _adapters() -> list:
    return [
        DistributorAAdapter(settings.distributor_a_url),
        DistributorBAdapter(settings.distributor_b_url),
        DistributorCAdapter(settings.distributor_c_url),
    ]


async def weekly_parse(_ctx: dict) -> int | None:
    db = SessionLocal()
    try:
        return await run_weekly_parse_async(db, _adapters())
    finally:
        db.close()


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    cron_jobs = [
        cron(weekly_parse, hour=3, minute=0, weekday="mon"),
    ]
