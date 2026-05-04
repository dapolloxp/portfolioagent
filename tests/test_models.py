from portfolio_agent.models.portfolio import (
    Holding,
    Portfolio,
    BreachFlag,
    AttributionReport,
    DataUnavailableError,
)


def test_holding_instantiation():
    h = Holding(
        ticker="AAPL",
        quantity=100.0,
        market_value=17500.0,
        sector="Technology",
        source_system_id="IBOR-001",
        data_timestamp_utc="2026-05-04T09:00:00Z",
    )
    assert h.ticker == "AAPL"
    assert h.source_system_id == "IBOR-001"
    assert h.data_timestamp_utc == "2026-05-04T09:00:00Z"


def test_portfolio_instantiation():
    h = Holding(
        ticker="MSFT",
        quantity=50.0,
        market_value=20000.0,
        sector="Technology",
        source_system_id="IBOR-001",
        data_timestamp_utc="2026-05-04T09:00:00Z",
    )
    p = Portfolio(
        fund_id="FUND-X",
        as_of_date="2026-05-04",
        holdings=[h],
        cash=5000.0,
    )
    assert p.fund_id == "FUND-X"
    assert len(p.holdings) == 1
    assert p.cash == 5000.0


def test_breach_flag_instantiation():
    b = BreachFlag(
        rule="TECH_CONCENTRATION",
        current=0.22,
        limit=0.20,
        severity="HARD",
    )
    assert b.rule == "TECH_CONCENTRATION"
    assert b.current == 0.22
    assert b.limit == 0.20
    assert b.severity == "HARD"

    b_near = BreachFlag(rule="LIQUIDITY", current=0.09, limit=0.10, severity="NEAR")
    assert b_near.severity == "NEAR"


def test_attribution_report_drill_down_defaults_none():
    r = AttributionReport(
        top_contributors=[],
        top_detractors=[],
        factor_exposures={},
        drill_down=None,
    )
    assert r.drill_down is None


def test_data_unavailable_error_is_exception():
    err = DataUnavailableError("no data")
    assert isinstance(err, Exception)
    assert str(err) == "no data"
