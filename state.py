import operator
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field


class QueryPlan(BaseModel):
    intent: Literal["forecast", "budget", "tickets"] = Field(description="What the user wants")
    region: str | None = Field(default=None, description="City named by the user, else null")
    horizon_days: int = Field(default=7, ge=1, le=30, description="Planning window in days")


class InventraState(TypedDict, total=False):
    session_id: str
    query: str
    last_region: str | None          # memory from the previous question
    intent: str
    regions: list[str]
    horizon_days: int
    data: dict                       # written by the data agent
    weather: dict                    # written by the weather agent
    recommendations: list[dict]
    finance_summary: dict
    answer: str
    trigger_tickets: bool
    tickets: list[dict]
    errors: Annotated[list[str], operator.add]  # parallel nodes can both add to it