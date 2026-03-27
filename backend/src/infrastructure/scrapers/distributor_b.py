import httpx

from .base import DistributorAdapter, RawOffer


class DistributorBAdapter(DistributorAdapter):
    name = "distributor_b"

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    async def fetch_offers(self) -> list[RawOffer]:
        if not self._base_url:
            return [
                RawOffer(
                    normalized_key="world_famous_black_30ml",
                    title="World Famous Black 30ml",
                    price=890.0,
                    source=self.name,
                )
            ]
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.get(f"{self._base_url}/items")
            r.raise_for_status()
        return [
            RawOffer(
                normalized_key="world_famous_black_30ml",
                title="World Famous Black 30ml",
                price=890.0,
                source=self.name,
            )
        ]
