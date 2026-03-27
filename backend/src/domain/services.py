from .entities import TattooQuote
from .repositories import PricingRulesRepository


class TattooPricingService:
    """Pure business logic. Depends only on domain contracts."""

    def __init__(self, rules_repository: PricingRulesRepository) -> None:
        self._rules_repository = rules_repository

    def calculate_quote(
        self,
        style: str,
        area_cm2: float,
        complexity: int,
        color: bool,
    ) -> TattooQuote:
        if area_cm2 <= 0:
            raise ValueError("area_cm2 must be greater than 0")
        if complexity < 1 or complexity > 5:
            raise ValueError("complexity must be between 1 and 5")

        price_per_cm2 = self._rules_repository.get_price_per_cm2(style)
        complexity_multiplier = self._rules_repository.get_complexity_multiplier(complexity)
        color_multiplier = self._rules_repository.get_color_multiplier() if color else 1.0

        base_price = area_cm2 * price_per_cm2
        final_price = base_price * complexity_multiplier * color_multiplier

        return TattooQuote(
            style=style,
            area_cm2=area_cm2,
            complexity=complexity,
            color=color,
            base_price=round(base_price, 2),
            complexity_multiplier=complexity_multiplier,
            color_multiplier=color_multiplier,
            final_price=round(final_price, 2),
        )
