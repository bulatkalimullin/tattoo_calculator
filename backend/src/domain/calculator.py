"""Session pricing: P_total = (materials + time) * K_style * K_place * K_skin + L_fix."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SessionPriceBreakdown:
    materials_subtotal: float
    time_cost: float
    base_before_multipliers: float
    k_style: float
    k_place: float
    k_skin: float
    logistics_fix: float
    total_price: float


def compute_session_price(
    *,
    material_lines: list[tuple[float, float]],
    t_est_hours: float,
    r_base: float,
    k_style: float,
    k_place: float,
    k_skin: float,
    logistics_percent: float,
) -> SessionPriceBreakdown:
    """P_total = ((sum(M*Q) + T_est*R_base) * K_style * K_place * K_skin) + L_fix.

    L_fix = logistics_percent * sum(M*Q).
    """
    if t_est_hours < 0:
        raise ValueError("t_est_hours must be non-negative")
    if r_base < 0:
        raise ValueError("r_base must be non-negative")
    for m_avg, qty in material_lines:
        if m_avg < 0 or qty < 0:
            raise ValueError("material averages and quantities must be non-negative")

    materials_subtotal = sum(m_avg * qty for m_avg, qty in material_lines)
    time_cost = t_est_hours * r_base
    inner = materials_subtotal + time_cost
    multiplied = inner * k_style * k_place * k_skin
    logistics_fix = logistics_percent * materials_subtotal
    total = multiplied + logistics_fix

    return SessionPriceBreakdown(
        materials_subtotal=round(materials_subtotal, 2),
        time_cost=round(time_cost, 2),
        base_before_multipliers=round(inner, 2),
        k_style=k_style,
        k_place=k_place,
        k_skin=k_skin,
        logistics_fix=round(logistics_fix, 2),
        total_price=round(total, 2),
    )
