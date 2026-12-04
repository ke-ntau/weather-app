import requests
from fastapi import FastAPI, HTTPException

# ---------- CONSTANTS ----------
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Rain showers",
    82: "Heavy rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with hail",
}

# ---------- APP ----------
app = FastAPI(title="Weather API")


# ---------- BACKEND FUNCTIONS ----------
def describe_weather(code):
    """Turn a weather code number into words."""
    return WEATHER_CODES.get(code, "Unknown conditions")


def is_valid_city(city):
    """A city name has letters, and only letters, spaces, dots, apostrophes or hyphens."""
    if not city.strip():
        return False
    return all(ch.isalpha() or ch in " .'-" for ch in city)


def get_coordinates(city):
    """Turn a city name into latitude, longitude, and the proper name."""
    params = {"name": city, "count": 1}
    response = requests.get(GEOCODING_URL, params=params, timeout=10)
    response.raise_for_status()
    print("DEBUG geocoding status:", response.status_code)

    data = response.json()
    print("DEBUG geocoding data:", data)

    if "results" not in data:
        return None  # city not found

    place = data["results"][0]
    return {
        "city": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_weather(city):
    """Get the current weather for a city name."""
    place = get_coordinates(city)
    if place is None:
        return None

    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,weather_code,wind_speed_10m",
    }
    response = requests.get(FORECAST_URL, params=params, timeout=10)
    response.raise_for_status()
    print("DEBUG forecast status:", response.status_code)

    data = response.json()
    print("DEBUG forecast data:", data)

    current = data["current"]
    return {
        "city": place["city"],
        "country": place["country"],
        "temperature": current["temperature_2m"],
        "conditions": describe_weather(current["weather_code"]),
        "weather_code": current["weather_code"],
        "wind_speed": current["wind_speed_10m"],
    }


# ---------- ENDPOINTS ----------
@app.get("/")
def home():
    return {"message": "Weather API is running"}


@app.get("/weather")
def weather(city: str):
    if not is_valid_city(city):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid city name (letters only, no numbers).",
        )

    try:
        result = get_weather(city)
    except requests.exceptions.RequestException as error:
        print("DEBUG network error:", error)
        raise HTTPException(
            status_code=503,
            detail="Could not reach the weather service. Please try again in a moment.",
        )
    except (ValueError, KeyError) as error:
        print("DEBUG unexpected data:", repr(error))
        raise HTTPException(
            status_code=502,
            detail="The weather service sent an unexpected reply. Please try again.",
        )

    if result is None:
        raise HTTPException(
            status_code=404, detail=f"City '{city}' not found.")

    return result
