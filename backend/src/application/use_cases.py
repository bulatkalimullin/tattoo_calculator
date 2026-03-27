from .dto import CalculateTattooPriceCommand, TattooQuoteResult
from ..domain.services import TattooPricingService


class CalculateTattooPriceUseCase:
    """Application orchestration for quote calculation."""

    def __init__(self, pricing_service: TattooPricingService) -> None:
        self._pricing_service = pricing_service

    def execute(self, command: CalculateTattooPriceCommand) -> TattooQuoteResult:
        quote = self._pricing_service.calculate_quote(
            style=command.style,
            area_cm2=command.area_cm2,
            complexity=command.complexity,
            color=command.color,
        )
        return TattooQuoteResult(
            style=quote.style,
            area_cm2=quote.area_cm2,
            complexity=quote.complexity,
            color=quote.color,
            base_price=quote.base_price,
            complexity_multiplier=quote.complexity_multiplier,
            color_multiplier=quote.color_multiplier,
            final_price=quote.final_price,
        )
