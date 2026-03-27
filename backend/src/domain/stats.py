def remove_outliers_gt_percent_from_mean(prices: list[float], deviation: float = 0.4) -> list[float]:
    """Drop values that deviate more than ``deviation`` from the arithmetic mean."""
    if not prices:
        return []
    if len(prices) == 1:
        return list(prices)
    mean = sum(prices) / len(prices)
    if mean == 0:
        return list(prices)
    lo, hi = mean * (1 - deviation), mean * (1 + deviation)
    return [p for p in prices if lo <= p <= hi]


def median_sorted(values: list[float]) -> float:
    if not values:
        raise ValueError("empty values")
    s = sorted(values)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return float(s[mid])
    return float((s[mid - 1] + s[mid]) / 2)
