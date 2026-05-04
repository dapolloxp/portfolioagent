import pytest
from portfolio_agent.tools.ibor_tools import fetch_golden_copy
from portfolio_agent.tools.risk_tools import check_limits
from portfolio_agent.tools.quant_tools import run_attribution, drill_down
from portfolio_agent.tools.event_tools import scan_events


def test_fetch_golden_copy_is_stub():
    with pytest.raises(NotImplementedError):
        fetch_golden_copy(fund_id="FUND-X", as_of_date="2026-05-04")


def test_check_limits_is_stub():
    with pytest.raises(NotImplementedError):
        check_limits(portfolio=None)


def test_run_attribution_is_stub():
    with pytest.raises(NotImplementedError):
        run_attribution(portfolio=None)


def test_drill_down_is_stub():
    with pytest.raises(NotImplementedError):
        drill_down(portfolio=None, breach=None)


def test_scan_events_is_stub():
    with pytest.raises(NotImplementedError):
        scan_events(holdings=[])
