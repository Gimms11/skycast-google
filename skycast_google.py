import requests


class Weather:
    """A client for retrieving weather forecast data using Google Maps Geocoding and Weather APIs."""

    def __init__(self, api_key: str):
        """Initialize the Weather client with a Google API key.

        Args:
            api_key: Google API key with access to Geocoding and Weather APIs.

        Raises:
            ValueError: If no valid API key is provided.
        """
        if not api_key or not str(api_key).strip():
            raise ValueError("Google API key is missing or invalid.")
        self.api_key = str(api_key).strip()

    def request_city(self, city: str):
        """Geocode a city or location name to retrieve formatted address and coordinates.

        Args:
            city: Name of the city or location.

        Returns:
            tuple[str, float, float]: Formatted address, latitude, and longitude.

        Raises:
            ValueError: If city name is empty, API key is invalid, or location is not found.
            ConnectionError: If a network error occurs during the request.
            RuntimeError: If the Geocoding API returns an error status.
        """
        if not city or not str(city).strip():
            raise ValueError("City name cannot be empty.")

        try:
            response = requests.get(
                "https://maps.googleapis.com/maps/api/geocode/json",
                params={"address": city.strip(), "key": self.api_key},
                timeout=10,
            )
            response.raise_for_status()
            city_data = response.json()
        except requests.RequestException as e:
            raise ConnectionError(f"Network error while resolving city location: {e}")

        status = city_data.get("status")
        if status == "REQUEST_DENIED":
            msg = city_data.get("error_message", "Invalid API key or missing Geocoding API permissions.")
            raise ValueError(f"Authentication error: {msg}")
        if status == "ZERO_RESULTS" or not city_data.get("results"):
            raise ValueError(f"Location not found: '{city}'")
        if status != "OK":
            msg = city_data.get("error_message", status)
            raise RuntimeError(f"Geocoding API error: {msg}")

        first_result = city_data["results"][0]
        latitude = first_result["geometry"]["location"]["lat"]
        longitude = first_result["geometry"]["location"]["lng"]
        formatted_address = first_result["formatted_address"]

        return formatted_address, latitude, longitude

    def request_forecast(self, city: str, days: int = 7):
        """Retrieve daily weather forecast for a given city or location.

        Args:
            city: Name of the city or location.
            days: Number of forecast days to request (default is 7).

        Returns:
            tuple[list[dict], str]: List of daily forecast data dicts and the resolved location name.

        Raises:
            ConnectionError: If a network error occurs during the request.
            RuntimeError: If the Weather API returns an error response.
        """
        location_name, latitude, longitude = self.request_city(city=city)

        forecast_url = "https://weather.googleapis.com/v1/forecast/days:lookup"
        params = {
            "key": self.api_key,
            "location.latitude": latitude,
            "location.longitude": longitude,
            "days": days,
        }

        forecast_days = []

        while True:
            try:
                response = requests.get(forecast_url, params=params, timeout=10)
                data = response.json()
            except requests.RequestException as e:
                raise ConnectionError(f"Network error while fetching weather forecast: {e}")

            if response.status_code != 200:
                msg = data.get("error", {}).get("message", response.text)
                raise RuntimeError(f"Weather API error ({response.status_code}): {msg}")

            forecast_days.extend(data.get("forecastDays", []))

            next_page_token = data.get("nextPageToken")
            if not next_page_token or next_page_token == params.get("pageToken"):
                break
            params["pageToken"] = next_page_token

        return forecast_days, location_name

    def request_forecast_text(self, city: str, days: int = 7) -> str:
        """Retrieve and format daily weather forecast as a human-readable text string.

        Args:
            city: Name of the city or location.
            days: Number of forecast days to request (default is 7).

        Returns:
            str: Formatted multi-line string containing the weather forecast.
        """
        forecast_days, location_name = self.request_forecast(city=city, days=days)

        if not forecast_days:
            return f"No forecast data available for {location_name}."

        text = f"Weather forecast for the next {len(forecast_days)} days in {location_name}:\n\n"

        for day in forecast_days:
            display_date = day.get("displayDate", {})
            date_str = f"{display_date.get('day', 0):02d}/{display_date.get('month', 0):02d}/{display_date.get('year', 0)}"

            condition = day.get("daytimeForecast", {}).get("weatherCondition", {}).get("description", {}).get("text", "N/A")
            max_temp = day.get("maxTemperature", {}).get("degrees", "N/A")
            min_temp = day.get("minTemperature", {}).get("degrees", "N/A")
            unit = day.get("maxTemperature", {}).get("unit", "CELSIUS")

            text += f"- {date_str}: {condition} | Min: {min_temp}°{unit} / Max: {max_temp}°{unit}\n"

        return text
