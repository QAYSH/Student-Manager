import customtkinter as ctk
import os
import threading
import time
import psutil  # Required for Performance Metrics (Lecturer Requirement 4.4)
from dotenv import load_dotenv

# Importing our modular logic from the src folder
from src.api_handler import WeatherDataHandler
from src.data_processor import WeatherProcessor
from src.gui_components import DashboardFrame, ForecastFrame, GraphFrame

# Load environment variables (API Key)
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

class SkyCastApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window Configuration
        self.title("SkyCast Professional Dashboard v1.0")
        self.geometry("1100x750")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("dark-blue")

        # Initialize Handlers
        # api_handler handles network & offline JSON fallback
        self.api = WeatherDataHandler(API_KEY)
        # data_processor handles Pandas, NumPy, and SciPy logic
        self.processor = WeatherProcessor()

        # Configure Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # UI Initialization
        self.create_sidebar()

        # Initialize Content Frames
        self.frame_dashboard = DashboardFrame(self)
        self.frame_forecast = ForecastFrame(self)
        self.frame_graph = GraphFrame(self)
        
        self.current_frame = None
        self.show_frame("dashboard")

    def create_sidebar(self):
        """Creates the navigation sidebar."""
        self.side_panel = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.side_panel.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.side_panel, text="SkyCast\nDashboard", font=("Roboto", 22, "bold")).pack(pady=30)
        
        # Search Section
        self.search_entry = ctk.CTkEntry(self.side_panel, placeholder_text="Enter City...")
        self.search_entry.pack(padx=20, pady=10)
        self.search_entry.bind("<Return>", lambda e: self.run_search())

        self.btn_search = ctk.CTkButton(self.side_panel, text="Search", command=self.run_search)
        self.btn_search.pack(padx=20, pady=10)

        # Navigation Buttons
        ctk.CTkButton(self.side_panel, text="Current Weather", 
                      command=lambda: self.show_frame("dashboard")).pack(pady=10)
        
        ctk.CTkButton(self.side_panel, text="5-Day Forecast", 
                      command=lambda: self.show_frame("forecast")).pack(pady=10)
        
        ctk.CTkButton(self.side_panel, text="Temp Graphs", 
                      command=lambda: self.show_frame("graph")).pack(pady=10)

        # Version Label (Requirement for Standard UI)
        ctk.CTkLabel(self.side_panel, text="v1.0.0", font=("Roboto", 10), text_color="gray").pack(side="bottom", pady=10)

    def show_frame(self, name):
        """Switches between different UI views."""
        if self.current_frame:
            self.current_frame.grid_forget()
            
        if name == "dashboard":
            self.current_frame = self.frame_dashboard
        elif name == "forecast":
            self.current_frame = self.frame_forecast
        elif name == "graph":
            self.current_frame = self.frame_graph
            
        self.current_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

    def run_search(self):
        """Initializes the threaded search process."""
        city = self.search_entry.get()
        if not city:
            return
            
        self.btn_search.configure(state="disabled", text="Fetching...")
        # Use threading to prevent GUI from freezing during API call
        threading.Thread(target=self.fetch_task, args=(city,), daemon=True).start()

    def fetch_task(self, city):
        """Network task running in a background thread."""
        current = self.api.fetch_current_weather(city)
        forecast = self.api.fetch_forecast(city)
        # Return to main thread to update UI
        self.after(0, lambda: self.update_all(current, forecast))

    def update_all(self, current, forecast):
        """
        Coordinates data processing and UI updates.
        Records performance metrics for the technical report.
        """
        start_process = time.time()  # Start timer for Chapter 4.4
        
        self.btn_search.configure(state="normal", text="Search")
        
        if current and forecast:
            unit_symbol = "C" if self.api.units == "metric" else "F"
            
            # --- SCIENTIFIC DATA PROCESSING (Requirement 3.2) ---
            # Returns: DataFrame, Trend-string, R-Value, Average, Max, Min
            df, trend, r_val, avg, mx, mn = self.processor.process_forecast_to_df(forecast)
            
            # --- UI UPDATES ---
            # Update Dashboard with current data and calculated insights
            self.frame_dashboard.update_data(current, unit_symbol, avg, mx)
            
            # Update Forecast list
            self.frame_forecast.update_forecast(forecast, unit_symbol)
            
            # Update Matplotlib Graph
            self.frame_graph.plot_data(df)
            
            # --- PERFORMANCE METRICS LOGGING (Chapter 4.4) ---
            end_process = time.time()
            load_time = (end_process - start_process) * 1000
            # Get current memory usage in MB
            mem_usage = psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)
            
            self.log_performance(current.get('name'), load_time, mem_usage, trend, r_val)
            
        else:
            self.search_entry.delete(0, 'end')
            self.search_entry.configure(placeholder_text="City Not Found!")

    def log_performance(self, city, load_time, memory, trend, r_val):
        """Prints technical metrics to the terminal for documentation."""
        print("\n" + "="*40)
        print(f" TECHNICAL REPORT: {city.upper()}")
        print("="*40)
        print(f"Execution Time:   {load_time:.2f} ms")
        print(f"Memory Footprint: {memory:.2f} MB")
        print(f"SciPy Trend:      {trend}")
        print(f"Regression R:     {r_val:.4f}")
        print("="*40 + "\n")

if __name__ == "__main__":
    app = SkyCastApp()
    app.mainloop()