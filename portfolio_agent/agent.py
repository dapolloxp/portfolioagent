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
        "2. ANALYZE: Pass the full portfolio snapshot (as returned by data_librarian) to each of "
        "risk_sentinel, quant_analyst, and event_scout. Call all three in parallel.\n"
        "   - If risk_sentinel returns one or more BreachFlags, call quant_analyst once for each "
        "BreachFlag, passing the portfolio and that specific BreachFlag, to get a drill-down "
        "on the breaching positions.\n\n"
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
        "- If data_librarian raises PermissionError, stop and return a message in this format: "
        "'Access denied for fund <fund_id>. Briefing cannot be generated.' "
        "where <fund_id> is replaced with the actual fund ID from the PM's request."
    ),
    tools=[
        AgentTool(agent=librarian),
        AgentTool(agent=sentinel),
        AgentTool(agent=quant),
        AgentTool(agent=scout),
    ],
)
