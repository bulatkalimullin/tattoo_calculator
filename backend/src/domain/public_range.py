"""Public client-facing price fork: base city rate × area × style × skin × k_place band."""


def compute_public_price_range(
    *,
    width_cm: float,
    height_cm: float,
    k_style: float,
    k_skin: float,
    min_k_place: float,
    max_k_place: float,
    base_per_cm2: float,
    low_pct: float,
    high_pct: float,
) -> tuple[float, float]:
    if width_cm <= 0 or height_cm <= 0:
        raise ValueError("dimensions must be positive")
    area_cm2 = width_cm * height_cm
    base = base_per_cm2 * area_cm2
    low = base * k_style * k_skin * min_k_place * low_pct
    high = base * k_style * k_skin * max_k_place * high_pct
    return round(low, 2), round(high, 2)
