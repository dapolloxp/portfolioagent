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


def test_orchestrator_config():
    from portfolio_agent.agent import root_agent
    assert root_agent.name == "orchestrator"
    names = _tool_names(root_agent)
    assert "data_librarian" in names
    assert "risk_sentinel" in names
    assert "quant_analyst" in names
    assert "event_scout" in names
    assert "FETCH" in root_agent.instruction
    assert "ANALYZE" in root_agent.instruction
    assert "SYNTHESIZE" in root_agent.instruction
    assert "Never fabricate" in root_agent.instruction
    assert "Headline" in root_agent.instruction
    assert "Key KPIs" in root_agent.instruction
    assert "Critical Exceptions" in root_agent.instruction
    assert "Contextual Detail" in root_agent.instruction
    assert "source_system_id" in root_agent.instruction
    assert "data_timestamp_utc" in root_agent.instruction
