import customtkinter as ctk
import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Header
        self.label_city = ctk.CTkLabel(self, text="SkyCast Dashboard", font=("Roboto Medium", 40), text_color="#3B8ED0")
        self.label_city.grid(row=0, column=0, columnspan=3, pady=(30, 5))
        self.label_date = ctk.CTkLabel(self, text="", font=("Roboto", 12), text_color="gray")
        self.label_date.grid(row=1, column=0, columnspan=3, pady=(0, 20))

        # Main Temp Card
        self.frame_main_temp = ctk.CTkFrame(self, fg_color="#242424", corner_radius=15)
        self.frame_main_temp.grid(row=2, column=0, columnspan=3, padx=40, pady=10, sticky="ew")
        self.label_temp_big = ctk.CTkLabel(self.frame_main_temp, text="--°C", font=("Roboto", 90, "bold"))
        self.label_temp_big.pack(pady=(20, 0))
        self.label_desc_big = ctk.CTkLabel(self.frame_main_temp, text="Search for a city...", font=("Roboto Medium", 18))
        self.label_desc_big.pack(pady=(0, 20))

        # --- ROW 1: CURRENT STATS ---
        self.card_humidity = self.create_stat_card("Humidity", "-- %", 3, 0)
        self.card_wind = self.create_stat_card("Wind Speed", "-- m/s", 3, 1)
        self.card_pressure = self.create_stat_card("Pressure", "-- hPa", 3, 2)

        # --- ROW 2: SCIENTIFIC INSIGHTS (The New Part) ---
        # Adding a separator label
        ctk.CTkLabel(self, text="WEEKLY FORECAST INSIGHTS", font=("Roboto Bold", 12), text_color="#3B8ED0").grid(row=4, column=0, columnspan=3, pady=(20, 0))
        
        self.card_feels = self.create_stat_card("Feels Like", "--°C", 5, 0)
        self.card_avg = self.create_stat_card("Avg Forecast", "--°C", 5, 1)
        self.card_max = self.create_stat_card("Max Forecast", "--°C", 5, 2)

    def create_stat_card(self, title, initial_value, row_idx, col_idx):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=row_idx, column=col_idx, pady=20)
        ctk.CTkLabel(container, text=title, font=("Roboto", 11), text_color="gray").pack()
        lbl_val = ctk.CTkLabel(container, text=initial_value, font=("Roboto Medium", 18))
        lbl_val.pack(pady=2)
        return lbl_val

    def update_data(self, data, symbol, avg, mx):
        self.label_city.configure(text=f"{data['name']}, {data['sys']['country']}")
        self.label_date.configure(text=datetime.datetime.now().strftime("%A, %d %B %Y"))
        self.label_temp_big.configure(text=f"{int(data['main']['temp'])}°{symbol}")
        self.label_desc_big.configure(text=data['weather'][0]['description'].title())
        
        # Update Row 1
        self.card_humidity.configure(text=f"{data['main']['humidity']} %")
        self.card_wind.configure(text=f"{data['wind']['speed']} m/s")
        self.card_pressure.configure(text=f"{data['main']['pressure']} hPa")
        
        # Update Row 2 (Insights)
        self.card_feels.configure(text=f"{int(data['main']['feels_like'])}°{symbol}")
        self.card_avg.configure(text=f"{int(avg)}°{symbol}")
        self.card_max.configure(text=f"{int(mx)}°{symbol}")

class ForecastFrame(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="5-Day Forecast (12-Hour Intervals)", font=("Roboto Medium", 24)).pack(pady=20, padx=40, anchor="w")
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=40)

    def update_forecast(self, data, symbol):
        for widget in self.container.winfo_children(): widget.destroy()
        for item in data['list'][::4]:
            row = ctk.CTkFrame(self.container, fg_color="transparent")
            row.pack(fill="x", pady=10)
            dt = datetime.datetime.strptime(item['dt_txt'], "%Y-%m-%d %H:%M:%S")
            ctk.CTkLabel(row, text=dt.strftime("%a %H:%M"), font=("Roboto", 15, "bold"), width=120).pack(side="left")
            ctk.CTkLabel(row, text=item['weather'][0]['description'].title()).pack(side="left", expand=True)
            ctk.CTkLabel(row, text=f"{int(item['main']['temp'])}°{symbol}", font=("Roboto", 15, "bold"), width=80).pack(side="right")

class GraphFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Temperature Trend", font=("Roboto Medium", 24)).pack(pady=20)
        
        self.figure = Figure(figsize=(7, 4), dpi=100)
        self.figure.patch.set_facecolor('#1a1a1a')
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('#242424')
        
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True, padx=20, pady=20)

    def plot_data(self, df):
        self.ax.clear()
        plot_df = df.head(12)
        
        # FIX: Using numeric index for X axis to ensure the line draws correctly
        x = range(len(plot_df))
        y = plot_df['temp']
        labels = plot_df['datetime'].dt.strftime('%H:%M')

        self.ax.plot(x, y, marker='o', markersize=5, color='#3B8ED0', linewidth=2)
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(labels, rotation=45, color='gray', fontsize=8)
        
        self.ax.set_title("Upcoming Temperature (Next 36 Hours)", color="white", fontsize=10)
        self.ax.tick_params(axis='y', colors='gray', labelsize=8)
        self.ax.grid(True, linestyle='--', alpha=0.2)
        
        self.figure.tight_layout()
        self.canvas.draw()