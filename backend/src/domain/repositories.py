from abc import ABC, abstractmethod


class PricingRulesRepository(ABC):
    """Abstraction for pricing rules source."""

    @abstractmethod
    def get_price_per_cm2(self, style: str) -> float:
        raise NotImplementedError

    @abstractmethod
    def get_complexity_multiplier(self, complexity: int) -> float:
        raise NotImplementedError

    @abstractmethod
    def get_color_multiplier(self) -> float:
        raise NotImplementedError
