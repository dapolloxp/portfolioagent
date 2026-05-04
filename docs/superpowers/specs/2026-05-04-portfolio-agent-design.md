# Portfolio Agent — Design Spec
**Date:** 2026-05-04  
**Status:** Approved  

---

## Overview

A Hub-and-Spoke portfolio briefing system built with Python ADK, deployed to Vertex AI Agent Engine. A central Orchestrator manages four specialized sub-agents that follow a strict Fetch → Analyze → Synthesize workflow. The final output is a PM-ready markdown briefing structured using the Pyramid Principle.

---

## Architecture

### Pattern
Simplified Parallel Hub-and-Spoke. The Orchestrator wraps each sub-agent as an `AgentTool` and controls all sequencing. No event bus, no Pub/Sub — direct ADK agent calls only.

### Execution Phases

**Phase 1 — Fetch**  
Orchestrator calls the Data Librarian to validate PM permissions and retrieve the portfolio "Golden Copy" (holdings + cash + `as_of_date` timestamp).

**Phase 2 — Analyze (Parallel)**  
Orchestrator calls Risk Sentinel, Quant Analyst, and Event Scout in parallel.  
- If Risk Sentinel returns one or more `BreachFlag`s, Orchestrator makes a second call to Quant Analyst's `drill_down` tool for the specific breaching positions.

**Phase 3 — Synthesize**  
Orchestrator renders a markdown briefing. Every data point references its `source_system_id` and `data_timestamp_utc`. No fabrication — if a tool returns no data, the briefing states it explicitly.

### Project Layout

```
portfolioagent/
├── agents/
│   ├── orchestrator.py      # Hub — controls workflow
│   ├── data_librarian.py    # Ingestion & IBOR
│   ├── risk_sentinel.py     # Compliance & Limits
│   ├── quant_analyst.py     # Performance & Attribution
│   └── event_scout.py       # Corporate Actions & News
├── tools/
│   ├── ibor_tools.py        # Stubs: fetch_golden_copy
│   ├── risk_tools.py        # Stubs: check_limits
│   ├── quant_tools.py       # Stubs: run_attribution, drill_down
│   └── event_tools.py       # Stubs: scan_events
├── models/
│   └── portfolio.py         # Shared dataclasses
├── main.py                  # Vertex AI Agent Engine entry point
└── requirements.txt
```

---

## Data Models

All shared types are Python `dataclass`es in `models/portfolio.py`. These flow between all agents and enforce the audit trail contract.

```python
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
    rule: str          # e.g. "TECH_CONCENTRATION"
    current: float     # observed value, e.g. 0.22
    limit: float       # mandate limit, e.g. 0.20
    severity: str      # "HARD" | "NEAR"

class DataUnavailableError(Exception):
    """Raised by any tool when its data source returns no usable data."""

@dataclass
class AttributionReport:
    top_contributors: list[dict]
    top_detractors: list[dict]
    factor_exposures: dict
    drill_down: dict | None    # populated only when breach drill-down is requested
```

---

## Tool Stubs

All tools raise `NotImplementedError`. The typed signatures define the contract for future real integrations.

```python
# tools/ibor_tools.py
def fetch_golden_copy(fund_id: str, as_of_date: str) -> Portfolio:
    """Fetch validated portfolio snapshot from IBOR. Raises PermissionError if PM lacks access."""
    raise NotImplementedError

# tools/risk_tools.py
def check_limits(portfolio: Portfolio) -> list[BreachFlag]:
    """Check concentration, VaR, and liquidity against mandate limits."""
    raise NotImplementedError

# tools/quant_tools.py
def run_attribution(portfolio: Portfolio) -> AttributionReport:
    """Run Brinson attribution and factor exposure analysis."""
    raise NotImplementedError

def drill_down(portfolio: Portfolio, breach: BreachFlag) -> dict:
    """Identify specific positions driving a limit breach."""
    raise NotImplementedError

# tools/event_tools.py
def scan_events(holdings: list[Holding]) -> list[dict]:
    """Scan for dividends, splits, earnings, and macro events for given holdings."""
    raise NotImplementedError
```

---

## Agent Definitions

Each sub-agent is an ADK `Agent` with `FunctionTool`-wrapped stubs. The Orchestrator uses `AgentTool` to call each sub-agent.

### Sub-Agents

| Agent | Model | Tools | Key Instruction Constraint |
|---|---|---|---|
| `data_librarian` | gemini-2.0-flash | `fetch_golden_copy` | Always include `source_system_id` and `data_timestamp_utc` on every holding |
| `risk_sentinel` | gemini-2.0-flash | `check_limits` | Never infer limits — only use values returned by `check_limits()` |
| `quant_analyst` | gemini-2.0-flash | `run_attribution`, `drill_down` | Run `drill_down` only when a `BreachFlag` is explicitly provided |
| `event_scout` | gemini-2.0-flash | `scan_events` | Return only events with confirmed sources |

### Orchestrator

```python
orchestrator = Agent(
    name="orchestrator",
    model="gemini-2.0-flash",
    instruction="""
    You are the Chief of Staff for portfolio briefings. Follow this exact workflow:
    1. FETCH: Call data_librarian to get the Golden Copy for the requested fund.
    2. ANALYZE: Call risk_sentinel, quant_analyst, and event_scout in parallel.
       - If risk_sentinel returns any BreachFlag, call quant_analyst again with the breach for drill-down.
    3. SYNTHESIZE: Write a markdown briefing using the Pyramid Principle:
       ## Headline, ## Key KPIs, ## Critical Exceptions, ## Contextual Detail
       Every data point must reference its source_system_id and data_timestamp_utc.
       Never fabricate data. If a tool returns no data, say so explicitly.
    """,
    tools=[
        AgentTool(librarian),
        AgentTool(sentinel),
        AgentTool(quant),
        AgentTool(scout),
    ],
)
```

### Entry Point

```python
# main.py
from google.adk.agents import AgentEngine
from agents.orchestrator import orchestrator

app = AgentEngine(agent=orchestrator)
```

---

## Error Handling

Minimal — only system boundary cases:

| Error | Source | Orchestrator Response |
|---|---|---|
| `PermissionError` | `fetch_golden_copy` | Stop workflow, return `"Access denied for fund {fund_id}"` in briefing header |
| `DataUnavailableError` | Any tool | Return empty list/None; Orchestrator states it explicitly in the briefing |
| Unhandled exceptions | Any tool | Bubble up to ADK's default error handling — no custom try/catch in framework |

---

## Audit Trail

Enforced at the model layer:
- Every `Holding` carries `source_system_id` and `data_timestamp_utc` as required fields.
- The Orchestrator's instruction requires every data point in the final briefing to reference these fields.
- When real integrations replace stubs, the audit contract is already enforced by the dataclass.

---

## Output Format

Markdown narrative, Pyramid Principle structure:

```markdown
## Headline
[One-sentence portfolio status]

## Key KPIs
[Table: metric | value | source | timestamp]

## Critical Exceptions
[BreachFlags with severity, current vs limit, drill-down positions if applicable]

## Contextual Detail
[Attribution, factor exposures, relevant corporate actions / macro events]
```

---

## Out of Scope (This Phase)

- Auth/IAM — handled by Vertex AI Agent Engine at deployment
- Retry logic — handled by ADK
- Logging/tracing — added in mock-data phase
- Mock data — next implementation phase after stubs are wired

---

## Technology Stack

| Component | Choice |
|---|---|
| Language | Python 3.11+ |
| Agent Framework | Google ADK |
| Deployment | Vertex AI Agent Engine |
| LLM | gemini-2.0-flash (all agents) |
| Data layer | Stub functions → mock data (next phase) |
