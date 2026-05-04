from portfolio_agent.models.portfolio import Portfolio, BreachFlag, AttributionReport


def run_attribution(portfolio: Portfolio) -> AttributionReport:
    """Run Brinson attribution and factor exposure analysis.

    Raises:
        DataUnavailableError: If benchmark or factor data is unavailable.
        NotImplementedError: Stub — replace with real quant system integration.
    """
    raise NotImplementedError


def drill_down(portfolio: Portfolio, breach: BreachFlag) -> dict:
    """Identify specific positions driving a mandate limit breach.

    Returns a dict with keys: 'positions' (list), 'explanation' (str).

    Raises:
        NotImplementedError: Stub — replace with real quant system integration.
    """
    raise NotImplementedError
