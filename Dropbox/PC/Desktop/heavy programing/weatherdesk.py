import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes -> description
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow",
    80: "Rain showers", 81: "Heavy rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm with hail",
}


def describe(code):
    return WEATHER_CODES.get(code, "Unknown")


def get_coordinates(city):
    """Convert a city name into latitude/longitude."""
    response = requests.get(
        GEOCODE_URL, params={"name": city, "count": 1}, timeout=10
    )
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        raise ValueError(f"City '{city}' not found.")
    place = results[0]
    return place["latitude"], place["longitude"], place["name"], place.get("country", "")


def get_weather(lat, lon, units="metric"):
    """Fetch current weather and a 5-day forecast."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
                   "wind_speed_10m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_sum",
        "timezone": "auto",
        "forecast_days": 5,
    }
    if units == "imperial":
        params.update({
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "precipitation_unit": "inch",
        })
    response = requests.get(FORECAST_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def display(data, city, country, units):
    t_unit = "°F" if units == "imperial" else "°C"
    w_unit = "mph" if units == "imperial" else "km/h"
    p_unit = "in" if units == "imperial" else "mm"

    cur = data["current"]
    print(f"\n=== Weather in {city}, {country} ===")
    print(f"Condition  : {describe(cur['weather_code'])}")
    print(f"Temperature: {cur['temperature_2m']}{t_unit} "
          f"(feels like {cur['apparent_temperature']}{t_unit})")
    print(f"Humidity   : {cur['relative_humidity_2m']}%")
    print(f"Wind       : {cur['wind_speed_10m']} {w_unit}")

    print("\n--- 5-Day Forecast ---")
    daily = data["daily"]
    for i, date in enumerate(daily["time"]):
        print(
            f"{date}: {describe(daily['weather_code'][i]):<22} "
            f"{daily['temperature_2m_min'][i]}{t_unit} to "
            f"{daily['temperature_2m_max'][i]}{t_unit}  "
            f"Rain: {daily['precipitation_sum'][i]} {p_unit}"
        )


def main():
    print("Weather App (type 'quit' to exit)")
    units = "metric"

    while True:
        city = input("\nEnter city name (or 'units' to switch °C/°F): ").strip()

        if city.lower() in ("quit", "exit"):
            print("Goodbye!")
            break
        if city.lower() == "units":
            units = "imperial" if units == "metric" else "metric"
            print(f"Units set to {units}")
            continue
        if not city:
            continue

        try:
            lat, lon, name, country = get_coordinates(city)
            data = get_weather(lat, lon, units)
            display(data, name, country, units)
        except ValueError as err:
            print(f"Error: {err}")
        except requests.exceptions.ConnectionError:
            print("Error: no internet connection.")
        except requests.exceptions.Timeout:
            print("Error: the request timed out.")