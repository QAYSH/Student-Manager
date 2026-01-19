import pandas as pd
import numpy as np
from scipy import stats
import os

class WeatherProcessor:
    @staticmethod
    def process_forecast_to_df(forecast_data):
        if not forecast_data or 'list' not in forecast_data:
            return None, "Stable", 0, 0, 0, 0
        
        raw_list = []
        for item in forecast_data['list']:
            raw_list.append({
                'datetime': item['dt_txt'],
                'temp': item['main']['temp'],
                'humidity': item['main']['humidity']
            })
            
        df = pd.DataFrame(raw_list)
        df['datetime'] = pd.to_datetime(df['datetime'])
        
        # --- CALCULATIONS FOR DASHBOARD ---
        avg_temp = df['temp'].mean()
        max_temp = df['temp'].max()
        min_temp = df['temp'].min()
        
        # Scientific Trend using SciPy
        x = np.arange(len(df)) 
        y = df['temp'].values
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        trend = "Warming" if slope > 0.01 else "Cooling" if slope < -0.01 else "Stable"
        
        return df, trend, r_value, avg_temp, max_temp, min_temp