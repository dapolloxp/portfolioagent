from portfolio_agent.models.portfolio import Portfolio, BreachFlag, AttributionReport, DataUnavailableError  # noqa: F401
from typing import TypedDict


class DrillDownResult(TypedDict):
    positions: list[str]
    explanation: str


def run_attribution(portfolio: Portfolio) -> AttributionReport:  # noqa: ARG001
    """Run Brinson attribution and factor exposure analysis.

    Raises:
        DataUnavailableError: If benchmark or factor data is unavailable.
        NotImplementedError: Stub — replace with real quant system integration.
    """
    raise NotImplementedError


def drill_down(portfolio: Portfolio, breach: BreachFlag) -> DrillDownResult:  # noqa: ARG001
    """Identify specific positions driving a mandate limit breach.

    Returns a dict with keys: 'positions' (list), 'explanation' (str).

    Raises:
        NotImplementedError: Stub — replace with real quant system integration.
    """
    raise NotImplementedError
