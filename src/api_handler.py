import requests
import json
import os

class WeatherDataHandler:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url_weather = "https://api.openweathermap.org/data/2.5/weather"
        self.base_url_forecast = "https://api.openweathermap.org/data/2.5/forecast"
        self.units = "metric" 
        if not os.path.exists('data'): 
            os.makedirs('data')

    def fetch_current_weather(self, city):
        city_clean = city.lower().replace(" ", "_")
        cache_path = f"data/cache_curr_{city_clean}.json"
        try:
            params = {"q": city, "appid": self.api_key, "units": self.units}
            response = requests.get(self.base_url_weather, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            with open(cache_path, 'w') as f: 
                json.dump(data, f)
            return data
        except Exception:
            if os.path.exists(cache_path):
                with open(cache_path, 'r') as f: 
                    return json.load(f)
            return None

    def fetch_forecast(self, city):
        city_clean = city.lower().replace(" ", "_")
        cache_path = f"data/cache_fore_{city_clean}.json"
        try:
            params = {"q": city, "appid": self.api_key, "units": self.units}
            response = requests.get(self.base_url_forecast, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            with open(cache_path, 'w') as f: 
                json.dump(data, f)
            return data
        except Exception:
            if os.path.exists(cache_path):
                with open(cache_path, 'r') as f: 
                    return json.load(f)
            return None