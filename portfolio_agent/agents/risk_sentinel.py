from google.adk.agents import Agent
from portfolio_agent.tools.risk_tools import check_limits

sentinel = Agent(
    name="risk_sentinel",
    model="gemini-2.0-flash",
    description="Checks portfolio holdings against mandate limits and flags concentration, VaR, and liquidity breaches.",
    instruction=(
        "You are the Risk Sentinel. Call check_limits with the portfolio provided. "
        "Report the severity value exactly as returned by check_limits — do not reclassify or recalculate it. "
        "Return an empty list if no breaches are found. "
        "Never infer or estimate limits — only use values returned by check_limits."
    ),
    tools=[check_limits],
)
