"""Flask app: enter a city name, see its current weather."""

from flask import Flask, render_template, request

from weather import WeatherError, describe_weather_code, geocode, get_current_weather

app = Flask(__name__)


@app.route("/")
def index():
    city = request.args.get("city")
    if city is None:
        return render_template("index.html")

    city = city.strip()
    if not city:
        return render_template("index.html", error="도시 이름을 입력하세요.")

    try:
        place = geocode(city)
        if place is None:
            return render_template(
                "index.html", city=city, error=f"'{city}'을(를) 찾을 수 없습니다."
            )
        weather = get_current_weather(place["latitude"], place["longitude"])
    except WeatherError:
        app.logger.exception("Weather lookup failed for %r", city)
        return render_template(
            "index.html", city=city, error="날씨 정보를 가져오지 못했습니다. 잠시 후 다시 시도하세요."
        )

    description, emoji = describe_weather_code(weather["current"].get("weather_code"))
    return render_template(
        "index.html",
        city=city,
        place=place,
        current=weather["current"],
        units=weather["units"],
        description=description,
        emoji=emoji,
    )


if __name__ == "__main__":
    app.run(debug=True)
