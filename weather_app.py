"""
Project 05: Weather App with Live OpenWeather API (CLI)
Features:
  1. Current weather: temperature, feels like, humidity, wind, conditions
  2. 5-day forecast (daily min/max, humidity, conditions)
  3. Celsius / Fahrenheit switch
  4. Handles errors: wrong city, invalid API key, no internet, timeout

Setup:
  pip install requests
  Get a free API key from https://openweathermap.org/api
  Then either:
    - set environment variable OPENWEATHER_API_KEY, or
    - save the key in a file named api_key.txt (same folder), or
    - just paste it when the program asks.
  (Never upload your API key to GitHub!)
"""

import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

BASE_URL = "https://api.openweathermap.org/data/2.5"
TIMEOUT = 10


# ---------- API key ----------
def get_api_key():
    key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
    if key:
        return key
    if os.path.exists("api_key.txt"):
        with open("api_key.txt", "r", encoding="utf-8") as f:
            key = f.read().strip()
        if key:
            return key
    return input("Enter your OpenWeather API key: ").strip()


# ---------- API request ----------
def fetch_json(endpoint, city, api_key, units):
    """Call the OpenWeather API and return parsed JSON (or None on error)."""
    url = f"{BASE_URL}/{endpoint}"
    params = {"q": city, "appid": api_key, "units": units}

    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        if response.status_code == 401:
            print("Error: Invalid API key. New keys can take up to 1-2 hours to activate.")
        elif response.status_code == 404:
            print(f"Error: City '{city}' not found. Check the spelling.")
        elif response.status_code == 429:
            print("Error: Too many requests. Please wait a minute and try again.")
        elif response.status_code != 200:
            print(f"Error: API returned status {response.status_code}.")
        else:
            return response.json()  # JSON -> Python dict
    except requests.exceptions.ConnectionError:
        print("Error: No internet connection.")
    except requests.exceptions.Timeout:
        print("Error: The request timed out.")
    except requests.exceptions.RequestException as err:
        print(f"Request failed: {err}")
    return None


# ---------- Display: current weather ----------
def show_current(city, api_key, units):
    data = fetch_json("weather", city, api_key, units)
    if data is None:
        return

    deg = "°C" if units == "metric" else "°F"
    speed = "m/s" if units == "metric" else "mph"

    name = data["name"]
    country = data["sys"].get("country", "")
    main = data["main"]
    weather = data["weather"][0]
    wind = data["wind"]["speed"]
    city_tz = timezone(timedelta(seconds=data["timezone"]))
    sunrise = datetime.fromtimestamp(data["sys"]["sunrise"], tz=city_tz)
    sunset = datetime.fromtimestamp(data["sys"]["sunset"], tz=city_tz)

    print("\n" + "=" * 40)
    print(f"  Weather in {name}, {country}")
    print("=" * 40)
    print(f"  Condition   : {weather['description'].title()}")
    print(f"  Temperature : {main['temp']:.1f}{deg}")
    print(f"  Feels like  : {main['feels_like']:.1f}{deg}")
    print(f"  Min / Max   : {main['temp_min']:.1f}{deg} / {main['temp_max']:.1f}{deg}")
    print(f"  Humidity    : {main['humidity']}%")
    print(f"  Pressure    : {main['pressure']} hPa")
    print(f"  Wind speed  : {wind} {speed}")
    print(f"  Sunrise     : {sunrise:%I:%M %p} (local time of city)")
    print(f"  Sunset      : {sunset:%I:%M %p} (local time of city)")
    print("=" * 40)


# ---------- Display: forecast ----------
def show_forecast(city, api_key, units):
    data = fetch_json("forecast", city, api_key, units)
    if data is None:
        return

    deg = "°C" if units == "metric" else "°F"
    days = defaultdict(lambda: {"temps": [], "humidity": [], "desc": []})

    # The API gives data every 3 hours; group it by date
    for entry in data["list"]:
        date = entry["dt_txt"].split(" ")[0]
        days[date]["temps"].append(entry["main"]["temp"])
        days[date]["humidity"].append(entry["main"]["humidity"])
        days[date]["desc"].append(entry["weather"][0]["description"])

    print(f"\n5-Day Forecast for {data['city']['name']}, {data['city']['country']}")
    print("-" * 66)
    print(f"{'Date':<14}{'Min':>8}{'Max':>8}{'Humidity':>11}   Condition")
    print("-" * 66)

    for date, info in sorted(days.items())[:5]:
        day_name = datetime.strptime(date, "%Y-%m-%d").strftime("%a %d %b")
        avg_humidity = sum(info["humidity"]) / len(info["humidity"])
        # Most common description of the day
        condition = max(set(info["desc"]), key=info["desc"].count).title()
        print(f"{day_name:<14}{min(info['temps']):>7.1f}°{max(info['temps']):>7.1f}°"
              f"{avg_humidity:>10.0f}%   {condition}")
    print("-" * 66)
    print(f"(Temperatures in {deg})")


# ---------- Main menu ----------
def main():
    print("=== Weather App (OpenWeather API) ===")
    api_key = get_api_key()
    if not api_key:
        print("No API key provided. Exiting.")
        return

    units = "metric"  # metric = Celsius, imperial = Fahrenheit

    while True:
        unit_name = "Celsius" if units == "metric" else "Fahrenheit"
        print("\n1. Current weather")
        print("2. 5-day forecast")
        print(f"3. Switch units (now: {unit_name})")
        print("4. Exit")
        choice = input("Choose an option: ").strip()

        if choice in ("1", "2"):
            city = input("Enter city name (e.g. Delhi, Mumbai, London): ").strip()
            if not city:
                print("City name cannot be empty.")
                continue
            if choice == "1":
                show_current(city, api_key, units)
            else:
                show_forecast(city, api_key, units)
        elif choice == "3":
            units = "imperial" if units == "metric" else "metric"
            print("Units changed.")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
