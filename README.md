# Weather App with OpenWeather API

A command-line weather app built with Python that fetches real-time weather data and a 5-day forecast for any city using the OpenWeather REST API.

## Features
- Current weather: temperature, feels like, min/max, humidity, pressure, wind, sunrise and sunset
- 5-day forecast with daily min/max, average humidity and conditions
- Switch between Celsius and Fahrenheit
- Error handling: invalid city, invalid API key, no internet, timeouts

## Setup
1. Install Python 3 and the requests library:

       pip install requests

2. Get a free API key from https://openweathermap.org/api
3. Provide the key in one of three ways:
   - Set the `OPENWEATHER_API_KEY` environment variable
   - Save it in a file named `api_key.txt` in the project folder
   - Paste it when the program asks

Note: Never upload your API key to GitHub.

## How to Run

    python weather_app.py

## Concepts Used
REST API integration, HTTP requests with query parameters, JSON parsing, dictionaries, data grouping, date/time handling and exception handling.

## Author
[Tumhara Naam]
