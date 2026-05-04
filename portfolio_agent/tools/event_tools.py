from portfolio_agent.models.portfolio import Holding


def scan_events(holdings: list[Holding]) -> list[dict]:  # noqa: ARG001
    """Scan for dividends, splits, earnings calls, and macro events for the given holdings.

    Each returned dict contains: 'event_type', 'ticker', 'date', 'description', 'source'.
    Returns an empty list if no relevant events are found.

    Raises:
        NotImplementedError: Stub — replace with real event/news feed integration.
    """
    raise NotImplementedError
