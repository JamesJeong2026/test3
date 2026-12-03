"""Open-Meteo API helpers: city geocoding and current weather lookup."""

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 5

# WMO weather interpretation codes -> (Korean description, emoji)
WEATHER_CODES = {
    0: ("맑음", "☀️"),
    1: ("대체로 맑음", "🌤️"),
    2: ("부분적으로 흐림", "⛅"),
    3: ("흐림", "☁️"),
    45: ("안개", "🌫️"),
    48: ("서리 안개", "🌫️"),
    51: ("약한 이슬비", "🌦️"),
    53: ("이슬비", "🌦️"),
    55: ("강한 이슬비", "🌦️"),
    56: ("약한 어는 이슬비", "🌧️"),
    57: ("강한 어는 이슬비", "🌧️"),
    61: ("약한 비", "🌧️"),
    63: ("비", "🌧️"),
    65: ("강한 비", "🌧️"),
    66: ("약한 어는 비", "🌧️"),
    67: ("강한 어는 비", "🌧️"),
    71: ("약한 눈", "🌨️"),
    73: ("눈", "🌨️"),
    75: ("강한 눈", "❄️"),
    77: ("싸락눈", "🌨️"),
    80: ("약한 소나기", "🌦️"),
    81: ("소나기", "🌧️"),
    82: ("강한 소나기", "⛈️"),
    85: ("약한 눈 소나기", "🌨️"),
    86: ("강한 눈 소나기", "❄️"),
    95: ("뇌우", "⛈️"),
    96: ("약한 우박을 동반한 뇌우", "⛈️"),
    99: ("강한 우박을 동반한 뇌우", "⛈️"),
}


# Open-Meteo only exact-matches names of 2 characters or fewer, and its Korean
# data uses official names (e.g. "서울특별시"). Map common short names to those.
# Every target below was checked against the Open-Meteo geocoding API.
KOREAN_CITY_ALIASES = {
    "서울": "서울특별시",
    "부산": "부산광역시",
    "대구": "대구광역시",
    "인천": "인천광역시",
    "광주": "광주광역시",
    "대전": "대전광역시",
    "울산": "울산광역시",
    "제주": "제주시",
    "수원": "수원시",
    "창원": "창원시",
    "전주": "전주시",
    "청주": "청주시",
    "춘천": "춘천시",
    "강릉": "강릉시",
}
# Also accept the "~시" form for the metropolitan cities, e.g. "서울시", "부산시".
# "광주시" is skipped: it is a real, different city in 경기도 (Gyeonggi-do).
KOREAN_CITY_ALIASES.update(
    {
        short + "시": full
        for short, full in KOREAN_CITY_ALIASES.items()
        if full.endswith(("특별시", "광역시")) and short != "광주"
    }
)


class WeatherError(Exception):
    """Raised when the weather service cannot be reached or returns an error."""


def _get_json(url: str, params: dict) -> dict:
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        raise WeatherError(str(exc)) from exc


def geocode(city: str) -> dict | None:
    """Return the best match for a city name, or None if nothing matched."""
    query = KOREAN_CITY_ALIASES.get(city, city)
    data = _get_json(
        GEOCODING_URL,
        {"name": query, "count": 1, "language": "ko", "format": "json"},
    )
    results = data.get("results")
    if not results:
        return None
    place = results[0]
    return {
        "name": place.get("name", city),
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_current_weather(latitude: float, longitude: float) -> dict:
    """Return current weather values and their units for a location."""
    data = _get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,apparent_temperature,"
            "relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
        },
    )
    if "current" not in data:
        raise WeatherError("Response is missing current weather data")
    return {"current": data["current"], "units": data.get("current_units", {})}


def describe_weather_code(code: int) -> tuple[str, str]:
    """Map a WMO weather code to a (description, emoji) pair."""
    return WEATHER_CODES.get(code, ("알 수 없음", "❓"))
