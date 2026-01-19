import requests

class WeatherDataHandler:
    """
    Handles all API communications with OpenWeatherMap.
    Fulfills the 'Networking' requirement of the project proposal.
    """
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url_weather = "https://api.openweathermap.org/data/2.5/weather"
        self.base_url_forecast = "https://api.openweathermap.org/data/2.5/forecast"
        self.units = "metric" 

    def fetch_current_weather(self, city):
        """Fetches real-time weather data for the Dashboard."""
        try:
            params = {"q": city, "appid": self.api_key, "units": self.units}
            response = requests.get(self.base_url_weather, params=params, timeout=10)
            response.raise_for_status() 
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching current weather: {e}")
            return None

    def fetch_forecast(self, city):
        """Fetches 5-day forecast data for the List and Graph views."""
        try:
            params = {"q": city, "appid": self.api_key, "units": self.units}
            response = requests.get(self.base_url_forecast, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast: {e}")
            return None