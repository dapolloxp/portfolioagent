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
        "Never fabricate or estimate holdings data. "
        "If you receive a PermissionError, report it clearly and stop. "
        "If fetch_golden_copy raises any other error, report the error and return no holdings."
    ),
    tools=[fetch_golden_copy],
)
