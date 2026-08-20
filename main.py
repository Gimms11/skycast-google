import os
from dotenv import load_dotenv
from skycast_google import Weather

load_dotenv()

API_KEY_GOOGLE = os.getenv("API_KEY_GOOGLE")

location_name = input("Enter location name: ")

weather = Weather(api_key=API_KEY_GOOGLE)

print(weather.request_forecast_text(city=location_name))