from ..domain.repositories import PricingRulesRepository


class InMemoryPricingRulesRepository(PricingRulesRepository):
    """Simple storage for pricing rules. Easy to replace with DB."""

    def __init__(self) -> None:
        self._price_per_cm2 = {
            "minimalism": 7.0,
            "old_school": 9.0,
            "realism": 12.5,
            "blackwork": 10.0,
        }
        self._complexity_multiplier = {
            1: 1.0,
            2: 1.2,
            3: 1.5,
            4: 1.8,
            5: 2.1,
        }
        self._color_multiplier = 1.15

    def get_price_per_cm2(self, style: str) -> float:
        if style not in self._price_per_cm2:
            available = ", ".join(sorted(self._price_per_cm2.keys()))
            raise ValueError(f"Unknown style '{style}'. Available: {available}")
        return self._price_per_cm2[style]

    def get_complexity_multiplier(self, complexity: int) -> float:
        if complexity not in self._complexity_multiplier:
            raise ValueError("complexity must be between 1 and 5")
        return self._complexity_multiplier[complexity]

    def get_color_multiplier(self) -> float:
        return self._color_multiplier
