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
