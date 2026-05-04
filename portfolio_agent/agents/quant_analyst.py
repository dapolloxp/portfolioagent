from google.adk.agents import Agent
from portfolio_agent.tools.quant_tools import run_attribution, drill_down

quant = Agent(
    name="quant_analyst",
    model="gemini-2.0-flash",
    description="Runs Brinson attribution, factor exposure analysis, and breach drill-downs on portfolio holdings.",
    instruction=(
        "You are the Quant Analyst. "
        "Always call run_attribution with the portfolio to compute top contributors, detractors, and factor exposures. "
        "Only call drill_down if your input message includes a BreachFlag object. "
        "If no BreachFlag is present in the input, do not call drill_down under any circumstances. "
        "Never fabricate attribution numbers."
    ),
    tools=[run_attribution, drill_down],
)
