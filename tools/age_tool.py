from datetime import date
from typing import Optional

from pydantic import BaseModel
from fastmcp import FastMCP

mcp = FastMCP(name="UtilityTools")


class AgeInput(BaseModel):
    birth_year: Optional[int] = None
    birth_date: Optional[str] = None


class AgeOutput(BaseModel):
    age_years: int
    exact: bool
    message: Optional[str]


@mcp.tool()
def age_tool(input: AgeInput) -> AgeOutput:
    today = date.today()
    if input.birth_date:
        y, m, d = map(int, input.birth_date.split("-"))
        bd = date(y, m, d)
        if bd > today:
            raise ValueError("birth_date is in the future")
        years = today.year - y
        if (today.month, today.day) < (m, d):
            years -= 1
        return AgeOutput(
            age_years=years,
            exact=True,
            message="Calculated using birth_date"
        )
    else:
        by = input.birth_year
        if by is None:
            raise ValueError("birth_year is required if birth_date not given")
        if by > today.year:
            raise ValueError("birth_year is in the future")
        years = today.year - by
        return AgeOutput(
            age_years=years,
            exact=False,
            message="Calculated using birth_year only"
        )
