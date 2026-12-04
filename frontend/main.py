import flet as ft
import requests
from datetime import datetime

# ---------- CONSTANTS ----------
BACKEND_URL = "https://weather-app-api-dn12.onrender.com/weather"

# ---------- COLOUR THEME (change colours here, in one place) ----------
PRIMARY = ft.Colors.BLUE_700
ERROR = ft.Colors.RED_700
MUTED = ft.Colors.GREY_600


# ---------- HELPER FUNCTIONS ----------
def is_valid_city(city):
    """A city name has letters, and only letters, spaces, dots, apostrophes or hyphens."""
    if not city.strip():
        return False
    return all(ch.isalpha() or ch in " .'-" for ch in city)


def get_weather_style(code):
    """Return (icon, icon colour, card colour) for a weather code."""
    if code in (0, 1):
        return ft.Icons.WB_SUNNY, ft.Colors.ORANGE_600, ft.Colors.AMBER_50
    if code in (2, 3):
        return ft.Icons.WB_CLOUDY, ft.Colors.BLUE_GREY_400, ft.Colors.BLUE_GREY_50
    if code in (45, 48):
        return ft.Icons.DEHAZE, ft.Colors.GREY_500, ft.Colors.GREY_100
    if code in (51, 53, 55):
        return ft.Icons.GRAIN, ft.Colors.LIGHT_BLUE_600, ft.Colors.LIGHT_BLUE_50
    if code in (61, 63, 65, 80, 81, 82):
        return ft.Icons.UMBRELLA, ft.Colors.BLUE_600, ft.Colors.BLUE_50
    if code in (71, 73, 75):
        return ft.Icons.AC_UNIT, ft.Colors.CYAN_400, ft.Colors.CYAN_50
    if code in (95, 96, 99):
        return ft.Icons.THUNDERSTORM, ft.Colors.DEEP_PURPLE_400, ft.Colors.DEEP_PURPLE_50
    return ft.Icons.HELP_OUTLINE, ft.Colors.GREY_500, ft.Colors.GREY_100


def main(page: ft.Page):
    # ---------- PAGE SETTINGS ----------
    page.title = "Weather App"
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.theme = ft.Theme(color_scheme_seed=PRIMARY)
    page.window.width = 400
    page.window.height = 720

    # ---------- UI CONTROLS ----------
    city_input = ft.TextField(
        label="City",
        value="Johannesburg",
        prefix_icon=ft.Icons.LOCATION_ON,
        border=ft.OutlineInputBorder(border_radius=12),
        expand=True,
    )
    search_button = ft.Button(content="Search", icon=ft.Icons.SEARCH)
    refresh_button = ft.IconButton(
        icon=ft.Icons.REFRESH, icon_color=PRIMARY, tooltip="Refresh"
    )

    progress_ring = ft.ProgressRing(
        width=18, height=18, stroke_width=2, visible=False)
    status_text = ft.Text("", size=14)

    weather_icon = ft.Icon(ft.Icons.WB_SUNNY, size=90,
                           color=ft.Colors.ORANGE_600)
    city_text = ft.Text("--", size=26, weight=ft.FontWeight.BOLD)
    temperature_text = ft.Text("--", size=56, weight=ft.FontWeight.BOLD)
    conditions_text = ft.Text("--", size=20, color=MUTED)
    wind_text = ft.Text("--", size=16, color=MUTED)
    updated_text = ft.Text("", size=12, color=MUTED)

    weather_card = ft.Container(
        content=ft.Column(
            [
                weather_icon,
                city_text,
                temperature_text,
                conditions_text,
                ft.Row(
                    [ft.Icon(ft.Icons.AIR, size=20, color=MUTED), wind_text],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        padding=30,
        border_radius=24,
        bgcolor=ft.Colors.BLUE_50,
        animate_opacity=300,
    )

    # ---------- FUNCTIONS ----------
    def show_status(message, color, loading=False):
        """Show a message under the search bar, with an optional spinner."""
        status_text.value = message
        status_text.color = color
        progress_ring.visible = loading
        page.update()

    def load_weather(e=None):
        """Ask the backend for the weather and update the card."""
        city = city_input.value.strip()
        if not is_valid_city(city):
            show_status(
                "Please enter a valid city name (letters only, no numbers).", ERROR
            )
            weather_card.opacity = 0.4
            page.update()
            return

        show_status(
            "Loading... (the first request may take up to a minute)",
            MUTED,
            loading=True,
        )

        print("DEBUG requesting weather for:", city)
        try:
            response = requests.get(BACKEND_URL, params={
                                    "city": city}, timeout=60)
            print("DEBUG backend status:", response.status_code)
            data = response.json()
            print("DEBUG backend data:", data)

        except requests.exceptions.ConnectionError as error:
            print("DEBUG connection error:", error)
            show_status(
                "Can't connect to the weather server. "
                "Make sure the backend is running and you are online.",
                ERROR,
            )
            weather_card.opacity = 0.4
            page.update()
            return

        except requests.exceptions.Timeout as error:
            print("DEBUG timeout:", error)
            show_status("The request took too long. Please try again.", ERROR)
            weather_card.opacity = 0.4
            page.update()
            return

        except ValueError as error:
            print("DEBUG bad response:", error)
            show_status(
                "The server sent a response we couldn't read. Please try again.", ERROR
            )
            weather_card.opacity = 0.4
            page.update()
            return

        except requests.exceptions.RequestException as error:
            print("DEBUG request error:", error)
            show_status(
                "Something went wrong with the request. Please try again.", ERROR
            )
            weather_card.opacity = 0.4
            page.update()
            return

        if response.status_code == 200:
            icon, icon_color, card_color = get_weather_style(
                data.get("weather_code"))
            weather_icon.icon = icon
            weather_icon.color = icon_color
            weather_card.bgcolor = card_color
            weather_card.opacity = 1

            city_text.value = f"{data['city']}, {data['country']}"
            temperature_text.value = f"{data['temperature']}°C"
            conditions_text.value = data["conditions"]
            wind_text.value = f"{data['wind_speed']} km/h"
            updated_text.value = f"Updated at {datetime.now().strftime('%H:%M')}"
            show_status("", ERROR)
        else:
            show_status(data.get("detail", "Something went wrong."), ERROR)
            weather_card.opacity = 0.4
            page.update()

    # ---------- CONNECT BUTTONS ----------
    search_button.on_click = load_weather
    refresh_button.on_click = load_weather
    city_input.on_submit = load_weather  # pressing Enter also searches

    # ---------- LAYOUT ----------
    page.add(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.WB_SUNNY, color=PRIMARY, size=32),
                        ft.Text("Weather App", size=30,
                                weight=ft.FontWeight.BOLD),
                    ],
                ),
                ft.Row([city_input, refresh_button]),
                ft.Row([search_button, progress_ring, status_text], wrap=True),
                weather_card,
                ft.Row([updated_text], alignment=ft.MainAxisAlignment.CENTER),
            ],
            spacing=18,
        )
    )

    # Load weather as soon as the app opens
    load_weather()


ft.run(main)
