import httpx

from .base import DistributorAdapter, RawOffer


class DistributorCAdapter(DistributorAdapter):
    name = "distributor_c"

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    async def fetch_offers(self) -> list[RawOffer]:
        if self._base_url:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.get(f"{self._base_url}/shop")
                r.raise_for_status()
        return [
            RawOffer(
                normalized_key="kwadron_1203rl",
                title="Квадрон 1203 RL",
                price=450.0,
                source=self.name,
            ),
            RawOffer(
                normalized_key="stencil_film_10m",
                title="Stencil film 10m",
                price=1200.0,
                source=self.name,
            ),
        ]
