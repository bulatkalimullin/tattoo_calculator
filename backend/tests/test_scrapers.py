import pytest

from src.infrastructure.scrapers import (
    DistributorAAdapter,
    DistributorBAdapter,
    DistributorCAdapter,
)


@pytest.mark.asyncio
async def test_adapters_return_offers_without_url() -> None:
    a = DistributorAAdapter("")
    b = DistributorBAdapter("")
    c = DistributorCAdapter("")
    oa = await a.fetch_offers()
    ob = await b.fetch_offers()
    oc = await c.fetch_offers()
    assert len(oa) >= 1
    assert len(ob) >= 1
    assert len(oc) >= 1
    assert all(o.normalized_key for o in oa + ob + oc)
