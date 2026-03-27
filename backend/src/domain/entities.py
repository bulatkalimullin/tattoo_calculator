from dataclasses import dataclass


@dataclass(frozen=True)
class TattooQuote:
    """Business entity with full pricing details."""

    style: str
    area_cm2: float
    complexity: int
    color: bool
    base_price: float
    complexity_multiplier: float
    color_multiplier: float
    final_price: float
