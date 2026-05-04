from portfolio_agent.models.portfolio import (  # noqa: F401
    Portfolio,
    BreachFlag,
    DataUnavailableError,
)


def check_limits(portfolio: Portfolio) -> list[BreachFlag]:  # noqa: ARG001
    """Check portfolio concentration, VaR, and liquidity against mandate limits.

    Returns an empty list if no limits are breached.

    Raises:
        DataUnavailableError: If limit configuration cannot be retrieved.
        NotImplementedError: Stub — replace with real risk system integration.
    """
    raise NotImplementedError
