import httpx
import os
from pydantic import BaseModel, Field, validator
from typing import List
from dotenv import load_dotenv
from tools.age_tool import mcp

load_dotenv()

# Weather API configuration
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
BASE_URL = "http://api.weatherapi.com/v1"


class ForecastDay(BaseModel):
    date: str
    max_temp_c: float
    min_temp_c: float
    condition_text: str


class WeatherInput(BaseModel):
    location: str
    days: int = Field(..., ge=1, le=7,
                      description="Number of forecast days (1–7)")

    @validator("location")
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("location must be nonempty")
        return v.strip()


class WeatherOutput(BaseModel):
    location_name: str
    forecast: List[ForecastDay]


@mcp.tool()
async def weather_tool(input: WeatherInput) -> WeatherOutput:
    url = f"{BASE_URL}/forecast.json"
    params = {
        "key": WEATHER_API_KEY,
        "q": input.location,
        "days": input.days,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, timeout=10.0)
    if resp.status_code != 200:
        raise ValueError(f"Weather API error {resp.status_code}: {resp.text}")

    data = resp.json()
    loc = data["location"]["name"]
    fdays = data["forecast"]["forecastday"]
    fc = []
    for d in fdays:
        fc.append(ForecastDay(
            date=d["date"],
            max_temp_c=d["day"]["maxtemp_c"],
            min_temp_c=d["day"]["mintemp_c"],
            condition_text=d["day"]["condition"]["text"]
        ))
    return WeatherOutput(location_name=loc, forecast=fc)
