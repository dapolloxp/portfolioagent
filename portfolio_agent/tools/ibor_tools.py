from portfolio_agent.models.portfolio import Portfolio, DataUnavailableError  # noqa: F401


def fetch_golden_copy(fund_id: str, as_of_date: str) -> Portfolio:  # noqa: ARG001
    """Fetch validated portfolio snapshot from IBOR.

    Raises:
        PermissionError: If the requesting PM lacks access to this fund.
        DataUnavailableError: If the IBOR system returns no data for the requested date.
        NotImplementedError: Stub — replace with real IBOR integration.
    """
    raise NotImplementedError
