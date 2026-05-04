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
