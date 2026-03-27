from src.domain.stats import median_sorted, remove_outliers_gt_percent_from_mean


def test_outliers_removed() -> None:
    prices = [200.0, 200.0, 200.0, 200.0, 500.0]
    cleaned = remove_outliers_gt_percent_from_mean(prices, deviation=0.4)
    assert 500.0 not in cleaned
    assert len(cleaned) == 4


def test_median() -> None:
    assert median_sorted([1.0, 3.0, 2.0]) == 2.0
    assert median_sorted([1.0, 2.0, 3.0, 4.0]) == 2.5
