# Portfolio Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a simplified Hub-and-Spoke portfolio briefing agent with 1 orchestrator + 4 sub-agents using Python ADK, deployable to Vertex AI Agent Engine.

**Architecture:** The Orchestrator (`root_agent`) wraps four sub-agents as `AgentTool`s and follows a strict Fetch → Analyze (parallel) → Synthesize workflow. Data Librarian runs first; Risk Sentinel, Quant Analyst, and Event Scout run in parallel; if Sentinel returns breach flags, Orchestrator calls Quant's drill-down. Final output is a PM-ready markdown briefing (Pyramid Principle).

**Tech Stack:** Python 3.11+, `google-adk`, `google-cloud-aiplatform[agent_engines]`, `pytest`, Vertex AI Agent Engine.

---

## File Map

| File | Responsibility |
|---|---|
| `portfolio_agent/__init__.py` | Package init — exports `root_agent` |
| `portfolio_agent/agent.py` | Defines `root_agent` (Orchestrator) |
| `portfolio_agent/agents/__init__.py` | Sub-agent package init |
| `portfolio_agent/agents/data_librarian.py` | Data Librarian sub-agent |
| `portfolio_agent/agents/risk_sentinel.py` | Risk Sentinel sub-agent |
| `portfolio_agent/agents/quant_analyst.py` | Quant Analyst sub-agent |
| `portfolio_agent/agents/event_scout.py` | Event Scout sub-agent |
| `portfolio_agent/tools/__init__.py` | Tools package init |
| `portfolio_agent/tools/ibor_tools.py` | Stub: `fetch_golden_copy` |
| `portfolio_agent/tools/risk_tools.py` | Stub: `check_limits` |
| `portfolio_agent/tools/quant_tools.py` | Stubs: `run_attribution`, `drill_down` |
| `portfolio_agent/tools/event_tools.py` | Stub: `scan_events` |
| `portfolio_agent/models/__init__.py` | Models package init |
| `portfolio_agent/models/portfolio.py` | Shared dataclasses + `DataUnavailableError` |
| `tests/__init__.py` | Test package init |
| `tests/test_models.py` | Tests for dataclass instantiation and contracts |
| `tests/test_tools.py` | Tests confirming stubs raise `NotImplementedError` |
| `tests/test_agents.py` | Tests confirming agent configs (name, tools, instruction keywords) |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |

---

## Task 1: Project Scaffold

**Files:**
- Create: `portfolio_agent/__init__.py`
- Create: `portfolio_agent/agents/__init__.py`
- Create: `portfolio_agent/tools/__init__.py`
- Create: `portfolio_agent/models/__init__.py`
- Create: `tests/__init__.py`
- Create: `requirements.txt`
- Create: `.env.example`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p portfolio_agent/agents portfolio_agent/tools portfolio_agent/models tests
touch portfolio_agent/__init__.py
touch portfolio_agent/agents/__init__.py
touch portfolio_agent/tools/__init__.py
touch portfolio_agent/models/__init__.py
touch tests/__init__.py
```

- [ ] **Step 2: Create `requirements.txt`**

```text
google-adk>=1.0.0
google-cloud-aiplatform[agent_engines]>=1.93.0
pytest>=8.0.0
python-dotenv>=1.0.0
```

- [ ] **Step 3: Create `.env.example`**

```bash
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=TRUE
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: packages install without errors.

- [ ] **Step 5: Verify pytest is available**

```bash
pytest --version
```

Expected: `pytest 8.x.x`

- [ ] **Step 6: Commit**

```bash
git init
git add requirements.txt .env.example portfolio_agent/ tests/
git commit -m "chore: scaffold project structure"
```

---

## Task 2: Data Models

**Files:**
- Create: `portfolio_agent/models/portfolio.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_models.py`:

```python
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
    assert b.severity in ("HARD", "NEAR")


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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_models.py -v
```

Expected: `ModuleNotFoundError` — models not defined yet.

- [ ] **Step 3: Implement `portfolio_agent/models/portfolio.py`**

```python
from dataclasses import dataclass


class DataUnavailableError(Exception):
    """Raised by any tool when its data source returns no usable data."""


@dataclass
class Holding:
    ticker: str
    quantity: float
    market_value: float
    sector: str
    source_system_id: str
    data_timestamp_utc: str


@dataclass
class Portfolio:
    fund_id: str
    as_of_date: str
    holdings: list[Holding]
    cash: float


@dataclass
class BreachFlag:
    rule: str
    current: float
    limit: float
    severity: str  # "HARD" | "NEAR"


@dataclass
class AttributionReport:
    top_contributors: list[dict]
    top_detractors: list[dict]
    factor_exposures: dict
    drill_down: dict | None  # populated only when breach drill-down is requested
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_models.py -v
```

Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
git add portfolio_agent/models/portfolio.py tests/test_models.py
git commit -m "feat: add shared data models"
```

---

## Task 3: Tool Stubs

**Files:**
- Create: `portfolio_agent/tools/ibor_tools.py`
- Create: `portfolio_agent/tools/risk_tools.py`
- Create: `portfolio_agent/tools/quant_tools.py`
- Create: `portfolio_agent/tools/event_tools.py`
- Create: `tests/test_tools.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_tools.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_tools.py -v
```

Expected: `ModuleNotFoundError` — tool files don't exist yet.

- [ ] **Step 3: Implement `portfolio_agent/tools/ibor_tools.py`**

```python
from portfolio_agent.models.portfolio import Portfolio


def fetch_golden_copy(fund_id: str, as_of_date: str) -> Portfolio:
    """Fetch validated portfolio snapshot from IBOR.

    Raises:
        PermissionError: If the requesting PM lacks access to this fund.
        NotImplementedError: Stub — replace with real IBOR integration.
    """
    raise NotImplementedError
```

- [ ] **Step 4: Implement `portfolio_agent/tools/risk_tools.py`**

```python
from portfolio_agent.models.portfolio import Portfolio, BreachFlag


def check_limits(portfolio: Portfolio) -> list[BreachFlag]:
    """Check portfolio concentration, VaR, and liquidity against mandate limits.

    Returns an empty list if no limits are breached.

    Raises:
        DataUnavailableError: If limit configuration cannot be retrieved.
        NotImplementedError: Stub — replace with real risk system integration.
    """
    raise NotImplementedError
```

- [ ] **Step 5: Implement `portfolio_agent/tools/quant_tools.py`**

```python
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
```

- [ ] **Step 6: Implement `portfolio_agent/tools/event_tools.py`**

```python
from portfolio_agent.models.portfolio import Holding


def scan_events(holdings: list[Holding]) -> list[dict]:
    """Scan for dividends, splits, earnings calls, and macro events for the given holdings.

    Each returned dict contains: 'event_type', 'ticker', 'date', 'description', 'source'.
    Returns an empty list if no relevant events are found.

    Raises:
        NotImplementedError: Stub — replace with real event/news feed integration.
    """
    raise NotImplementedError
```

- [ ] **Step 7: Run tests to verify they pass**

```bash
pytest tests/test_tools.py -v
```

Expected: 5 passed.

- [ ] **Step 8: Commit**

```bash
git add portfolio_agent/tools/ tests/test_tools.py
git commit -m "feat: add tool stubs with typed contracts"
```

---

## Task 4: Sub-Agents

**Files:**
- Create: `portfolio_agent/agents/data_librarian.py`
- Create: `portfolio_agent/agents/risk_sentinel.py`
- Create: `portfolio_agent/agents/quant_analyst.py`
- Create: `portfolio_agent/agents/event_scout.py`
- Create: `tests/test_agents.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_agents.py`:

```python
from portfolio_agent.agents.data_librarian import librarian
from portfolio_agent.agents.risk_sentinel import sentinel
from portfolio_agent.agents.quant_analyst import quant
from portfolio_agent.agents.event_scout import scout


def _tool_names(agent):
    """Return the set of tool names for an agent. ADK wraps functions as FunctionTool with a .name attr."""
    return {getattr(t, "name", str(t)) for t in agent.tools}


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


def test_scout_config():
    assert scout.name == "event_scout"
    assert "scan_events" in _tool_names(scout)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_agents.py -v
```

Expected: `ModuleNotFoundError` — agent files don't exist yet.

- [ ] **Step 3: Implement `portfolio_agent/agents/data_librarian.py`**

```python
from google.adk.agents import Agent
from portfolio_agent.tools.ibor_tools import fetch_golden_copy

librarian = Agent(
    name="data_librarian",
    model="gemini-2.0-flash",
    description="Validates PM permissions and retrieves the latest Golden Copy portfolio snapshot from IBOR.",
    instruction=(
        "You are the Data Librarian. Your only job is to fetch the portfolio Golden Copy. "
        "Always call fetch_golden_copy with the fund_id and as_of_date provided. "
        "Every holding you return must include source_system_id and data_timestamp_utc. "
        "If you receive a PermissionError, report it clearly and stop."
    ),
    tools=[fetch_golden_copy],
)
```

- [ ] **Step 4: Implement `portfolio_agent/agents/risk_sentinel.py`**

```python
from google.adk.agents import Agent
from portfolio_agent.tools.risk_tools import check_limits

sentinel = Agent(
    name="risk_sentinel",
    model="gemini-2.0-flash",
    description="Checks portfolio holdings against mandate limits and flags concentration, VaR, and liquidity breaches.",
    instruction=(
        "You are the Risk Sentinel. Call check_limits with the portfolio provided. "
        "Never infer or estimate limits — only use values returned by check_limits. "
        "Classify each breach as HARD (over limit) or NEAR (within 10% of limit). "
        "Return an empty list if no breaches are found."
    ),
    tools=[check_limits],
)
```

- [ ] **Step 5: Implement `portfolio_agent/agents/quant_analyst.py`**

```python
from google.adk.agents import Agent
from portfolio_agent.tools.quant_tools import run_attribution, drill_down

quant = Agent(
    name="quant_analyst",
    model="gemini-2.0-flash",
    description="Runs Brinson attribution, factor exposure analysis, and breach drill-downs on portfolio holdings.",
    instruction=(
        "You are the Quant Analyst. "
        "Always call run_attribution with the portfolio to compute top contributors, detractors, and factor exposures. "
        "Only call drill_down when a BreachFlag is explicitly provided — do not call it otherwise. "
        "Never fabricate attribution numbers."
    ),
    tools=[run_attribution, drill_down],
)
```

- [ ] **Step 6: Implement `portfolio_agent/agents/event_scout.py`**

```python
from google.adk.agents import Agent
from portfolio_agent.tools.event_tools import scan_events

scout = Agent(
    name="event_scout",
    model="gemini-2.0-flash",
    description="Scans for corporate actions, earnings calls, and macro events relevant to portfolio holdings.",
    instruction=(
        "You are the Event Scout. Call scan_events with the list of holdings from the portfolio. "
        "Return only events with a confirmed source. "
        "If no events are found, return an empty list — do not invent events."
    ),
    tools=[scan_events],
)
```

- [ ] **Step 7: Run tests to verify they pass**

```bash
pytest tests/test_agents.py -v
```

Expected: 4 passed.

- [ ] **Step 8: Commit**

```bash
git add portfolio_agent/agents/ tests/test_agents.py
git commit -m "feat: add four sub-agents with typed tool bindings"
```

---

## Task 5: Orchestrator & Entry Point

**Files:**
- Create: `portfolio_agent/agent.py`
- Modify: `portfolio_agent/__init__.py`

- [ ] **Step 1: Write failing test for orchestrator config**

Add to `tests/test_agents.py`:

```python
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
```

- [ ] **Step 2: Run the new test to verify it fails**

```bash
pytest tests/test_agents.py::test_orchestrator_config -v
```

Expected: `ModuleNotFoundError` — `portfolio_agent/agent.py` not created yet.

- [ ] **Step 3: Implement `portfolio_agent/agent.py`**

```python
from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool

from portfolio_agent.agents.data_librarian import librarian
from portfolio_agent.agents.risk_sentinel import sentinel
from portfolio_agent.agents.quant_analyst import quant
from portfolio_agent.agents.event_scout import scout

root_agent = Agent(
    name="orchestrator",
    model="gemini-2.0-flash",
    description="Chief of Staff — orchestrates portfolio briefing workflow across four specialist sub-agents.",
    instruction=(
        "You are the Chief of Staff for portfolio briefings. "
        "Follow this exact three-phase workflow:\n\n"
        "1. FETCH: Call data_librarian with the fund_id and as_of_date from the PM's request "
        "to retrieve the Golden Copy portfolio snapshot.\n\n"
        "2. ANALYZE: Call risk_sentinel, quant_analyst, and event_scout in parallel using the portfolio.\n"
        "   - If risk_sentinel returns one or more BreachFlags, call quant_analyst again "
        "with the portfolio and the BreachFlag for a drill-down on the breaching positions.\n\n"
        "3. SYNTHESIZE: Write a markdown briefing using the Pyramid Principle:\n"
        "   ## Headline — one sentence on overall portfolio status\n"
        "   ## Key KPIs — table of metric | value | source_system_id | data_timestamp_utc\n"
        "   ## Critical Exceptions — list BreachFlags with severity, current vs limit, "
        "and drill-down positions if applicable\n"
        "   ## Contextual Detail — attribution top contributors/detractors, factor exposures, "
        "and relevant corporate actions or macro events\n\n"
        "Rules:\n"
        "- Never fabricate data. Every number must come from a tool call.\n"
        "- Every data point in the briefing must reference its source_system_id and data_timestamp_utc.\n"
        "- If a tool returns no data, state it explicitly in the briefing section.\n"
        "- If data_librarian raises PermissionError, stop and return: "
        "'Access denied for fund {fund_id}. Briefing cannot be generated.'"
    ),
    tools=[
        AgentTool(agent=librarian),
        AgentTool(agent=sentinel),
        AgentTool(agent=quant),
        AgentTool(agent=scout),
    ],
)
```

- [ ] **Step 4: Update `portfolio_agent/__init__.py`**

```python
from portfolio_agent.agent import root_agent

__all__ = ["root_agent"]
```

- [ ] **Step 5: Run all tests**

```bash
pytest tests/ -v
```

Expected: 14 passed, 0 failed.

- [ ] **Step 6: Commit**

```bash
git add portfolio_agent/agent.py portfolio_agent/__init__.py tests/test_agents.py
git commit -m "feat: add orchestrator and wire up full hub-and-spoke agent"
```

---

## Task 6: Local Smoke Test

**Goal:** Confirm `adk run` can load the agent without import errors before deployment.

- [ ] **Step 1: Copy `.env.example` to `.env` and fill in values**

```bash
cp .env.example .env
# Edit .env with your actual GCP project ID and location
```

- [ ] **Step 2: Confirm agent imports cleanly**

```bash
python -c "from portfolio_agent import root_agent; print('Agent loaded:', root_agent.name)"
```

Expected output:
```
Agent loaded: orchestrator
```

- [ ] **Step 3: Run `adk web` to inspect agent in the ADK dev UI**

```bash
adk web portfolio_agent
```

Expected: Dev UI starts on `http://localhost:8000`. Open it, select "orchestrator" from the agent list, confirm all 4 sub-agent tools appear.

- [ ] **Step 4: Send a test prompt in the dev UI**

Type: `Generate morning briefing for fund FUND-X as of 2026-05-04`

Expected: Agent runs through the workflow phases and returns an error or partial response (tools are stubs — `NotImplementedError` is expected). Confirm the Orchestrator calls `data_librarian` first.

- [ ] **Step 5: Commit final state**

```bash
git add .env.example
git commit -m "chore: add env template and confirm local smoke test"
```

---

## Task 7: Deployment to Vertex AI Agent Engine

**Goal:** Deploy `root_agent` to Vertex AI Agent Engine using the ADK CLI.

- [ ] **Step 1: Authenticate with GCP**

```bash
gcloud auth application-default login
```

- [ ] **Step 2: Set environment variables**

```bash
export GOOGLE_CLOUD_PROJECT=your-gcp-project-id
export GOOGLE_CLOUD_LOCATION=us-central1
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
```

- [ ] **Step 3: Deploy with ADK CLI**

```bash
adk deploy agent_engine \
  --project=$GOOGLE_CLOUD_PROJECT \
  --region=$GOOGLE_CLOUD_LOCATION \
  --display_name="Portfolio Agent" \
  portfolio_agent
```

Expected: CLI prints a resource name like `projects/.../locations/.../reasoningEngines/...`

- [ ] **Step 4: Record the resource name**

Save the printed resource name — you'll need it to invoke the deployed agent or update it later.

- [ ] **Step 5: Commit**

```bash
git commit --allow-empty -m "chore: deployed to Vertex AI Agent Engine"
```

---

## What's Next (Mock Data Phase)

Once stubs are validated end-to-end in the dev UI, replace each `raise NotImplementedError` with hardcoded mock data:

1. `fetch_golden_copy` → return a `Portfolio` with 5–10 hardcoded `Holding`s including one over-weight tech position
2. `check_limits` → return one `BreachFlag(rule="TECH_CONCENTRATION", current=0.22, limit=0.20, severity="HARD")`
3. `run_attribution` → return an `AttributionReport` with sample contributors/detractors
4. `drill_down` → return `{"positions": ["AAPL", "MSFT"], "explanation": "AAPL +8% drove sector to 22%"}`
5. `scan_events` → return 2–3 sample event dicts

This lets you validate the full Orchestrator briefing output end-to-end without any real data connections.
