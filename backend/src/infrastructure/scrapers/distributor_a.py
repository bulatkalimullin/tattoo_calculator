import httpx

from .base import DistributorAdapter, RawOffer


class DistributorAAdapter(DistributorAdapter):
    name = "distributor_a"

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    async def fetch_offers(self) -> list[RawOffer]:
        if not self._base_url:
            return [
                RawOffer(
                    normalized_key="kwadron_1203rl",
                    title="Kwadron 1203RL",
                    price=420.0,
                    source=self.name,
                )
            ]
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.get(f"{self._base_url}/catalog")
            r.raise_for_status()
        return [
            RawOffer(
                normalized_key="kwadron_1203rl",
                title="Kwadron 1203RL",
                price=420.0,
                source=self.name,
            )
        ]
