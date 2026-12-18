from dataclasses import dataclass
import httpx
from app.config import settings


@dataclass
class WeatherSnapshot:
    temperature_c: float
    wind_kmh: float
    rain_12h_mm: float
    rain_prob: float
    et0_mm: float


async def fetch_weather(latitude: float, longitude: float) -> WeatherSnapshot:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,wind_speed_10m",
        "hourly": "precipitation,precipitation_probability,et0_fao_evapotranspiration",
        "forecast_days": 1,
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(settings.open_meteo_url, params=params)
        response.raise_for_status()
        data = response.json()

    current = data.get("current", {})
    hourly = data.get("hourly", {})

    precip = (hourly.get("precipitation") or [0.0])[:12]
    probs = (hourly.get("precipitation_probability") or [0.0])[:12]
    et0_vals = hourly.get("et0_fao_evapotranspiration") or [5.0]

    rain_12h_mm = float(sum(v or 0.0 for v in precip))
    rain_prob = float(max((v or 0.0) for v in probs)) / 100.0
    et0_mm = float(et0_vals[0] if et0_vals[0] is not None else 5.0)

    return WeatherSnapshot(
        temperature_c=float(current.get("temperature_2m", 30.0)),
        wind_kmh=float(current.get("wind_speed_10m", 0.0)),
        rain_12h_mm=rain_12h_mm,
        rain_prob=min(max(rain_prob, 0.0), 1.0),
        et0_mm=et0_mm,
    )