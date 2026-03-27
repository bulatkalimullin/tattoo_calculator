from dataclasses import asdict
from typing import Any

from ..application.dto import CalculateTattooPriceCommand
from ..application.use_cases import CalculateTattooPriceUseCase


class TattooCalculatorController:
    """Input adapter. Converts transport dict to command and result."""

    def __init__(self, use_case: CalculateTattooPriceUseCase) -> None:
        self._use_case = use_case

    def calculate(self, payload: dict[str, Any]) -> dict[str, Any]:
        command = CalculateTattooPriceCommand(
            style=str(payload["style"]),
            area_cm2=float(payload["area_cm2"]),
            complexity=int(payload["complexity"]),
            color=bool(payload["color"]),
        )
        result = self._use_case.execute(command)
        return asdict(result)
