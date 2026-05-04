from portfolio_agent.agents.data_librarian import librarian
from portfolio_agent.agents.risk_sentinel import sentinel
from portfolio_agent.agents.quant_analyst import quant
from portfolio_agent.agents.event_scout import scout


def _tool_names(agent):
    """Return the set of tool names for an agent.
    ADK wraps functions as FunctionTool with a .name attr; plain callables expose __name__."""
    return {getattr(t, "name", None) or getattr(t, "__name__", str(t)) for t in agent.tools}


def test_librarian_config():
    assert librarian.name == "data_librarian"
    assert "fetch_golden_copy" in _tool_names(librarian)
    assert "source_system_id" in librarian.instruction
    assert "data_timestamp_utc" in librarian.instruction


def test_sentinel_config():
    assert sentinel.name == "risk_sentinel"
    assert "check_limits" in _tool_names(sentinel)
    assert "infer" in sentinel.instruction.lower()


def test_quant_config():
    assert quant.name == "quant_analyst"
    names = _tool_names(quant)
    assert "run_attribution" in names
    assert "drill_down" in names
    assert "fabricate" in quant.instruction.lower()


def test_scout_config():
    assert scout.name == "event_scout"
    assert "scan_events" in _tool_names(scout)
    assert "invent" in scout.instruction.lower()
