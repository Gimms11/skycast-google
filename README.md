# skycast-google

A lightweight Python client for Google Maps Geocoding and Weather forecast APIs.

## Installation

```bash
pip install skycast-google
```

*(This automatically installs dependencies like `requests`).*

## Quick Start

```python
import os
from skycast_google import Weather

# Initialize with your Google API Key
api_key = os.getenv("API_KEY_GOOGLE")
weather = Weather(api_key=api_key)

# Get 7-day forecast text
forecast_text = weather.request_forecast_text(city="Lima", days=7)
print(forecast_text)
```

### Get Raw Forecast Data

```python
forecast_days, location_name = weather.request_forecast(city="Ica", days=7)

for day in forecast_days:
    date = day["displayDate"]
    condition = day["daytimeForecast"]["weatherCondition"]["description"]["text"]
    print(f"{date['day']}/{date['month']}/{date['year']}: {condition}")
```

## License

MIT
