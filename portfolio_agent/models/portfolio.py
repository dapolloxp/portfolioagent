from dataclasses import dataclass, field
from typing import Literal, TypedDict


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
    severity: Literal["HARD", "NEAR"]


@dataclass
class AttributionReport:
    top_contributors: list[dict]
    top_detractors: list[dict]
    factor_exposures: dict
    drill_down: dict | None = field(default=None)  # populated only when breach drill-down is requested


class DrillDownResult(TypedDict):
    positions: list[str]
    explanation: str
