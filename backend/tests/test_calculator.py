from src.domain.calculator import compute_session_price


def test_session_price_formula() -> None:
    bd = compute_session_price(
        material_lines=[(100.0, 2.0), (50.0, 1.0)],
        t_est_hours=2.0,
        r_base=1000.0,
        k_style=1.5,
        k_place=1.1,
        k_skin=1.2,
        logistics_percent=0.04,
    )
    materials = 200 + 50
    time_cost = 2000
    inner = materials + time_cost
    expected_mult = inner * 1.5 * 1.1 * 1.2
    logistics = 0.04 * materials
    assert bd.materials_subtotal == materials
    assert bd.time_cost == 2000.0
    assert abs(bd.total_price - (expected_mult + logistics)) < 0.02
