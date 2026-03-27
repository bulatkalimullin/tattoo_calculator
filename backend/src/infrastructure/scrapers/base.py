from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class RawOffer:
    """Single scraped row mapped later to material_id via normalized_key."""

    normalized_key: str
    title: str
    price: float
    source: str


class DistributorAdapter(ABC):
    name: str

    @abstractmethod
    async def fetch_offers(self) -> list[RawOffer]:
        raise NotImplementedError
