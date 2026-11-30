import flet as ft
import requests

# ---------- CONSTANTS ----------
BACKEND_URL = "http://127.0.0.1:8000/weather"


def is_valid_city(city):
    """A city name has letters, and only letters, spaces, dots, apostrophes or hyphens."""
    if not city.strip():
        return False
    return all(ch.isalpha() or ch in " .'-" for ch in city)


def main(page: ft.Page):
    # ---------- PAGE SETTINGS ----------
    page.title = "Weather App"
    page.padding = 20
    page.window.width = 400
    page.window.height = 700

    # ---------- UI CONTROLS ----------
    city_input = ft.TextField(
        label="Enter a city",
        value="Johannesburg",
        expand=True,
    )
    search_button = ft.Button(content="Search")
    refresh_button = ft.IconButton(icon=ft.Icons.REFRESH, tooltip="Refresh")

    status_text = ft.Text("", color=ft.Colors.RED)

    weather_icon = ft.Icon(ft.Icons.WB_SUNNY, size=80, color=ft.Colors.ORANGE)
    city_text = ft.Text("--", size=28, weight=ft.FontWeight.BOLD)
    temperature_text = ft.Text("--", size=50, weight=ft.FontWeight.BOLD)
    conditions_text = ft.Text("--", size=20)
    wind_text = ft.Text("--", size=16)

    weather_card = ft.Container(
        content=ft.Column(
            [weather_icon, city_text, temperature_text, conditions_text, wind_text],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=30,
        border_radius=20,
        bgcolor=ft.Colors.BLUE_50,
    )

    def show_status(message, color):
        """Show a message under the search bar."""
        status_text.value = message
        status_text.color = color
        page.update()

    # ---------- FUNCTIONS ----------
    def load_weather(e=None):
        """Ask the backend for the weather and update the card."""
        city = city_input.value.strip()
        if not is_valid_city(city):
            show_status(
                "Please enter a valid city name (letters only, no numbers).",
                ft.Colors.RED,
            )
            return

        show_status("Loading...", ft.Colors.GREY)

        print("DEBUG requesting weather for:", city)
        try:
            response = requests.get(BACKEND_URL, params={
                                    "city": city}, timeout=15)
            print("DEBUG backend status:", response.status_code)
            data = response.json()
            print("DEBUG backend data:", data)

        except requests.exceptions.ConnectionError as error:
            print("DEBUG connection error:", error)
            show_status(
                "Can't connect to the weather server. "
                "Make sure the backend is running and you are online.",
                ft.Colors.RED,
            )
            return

        except requests.exceptions.Timeout as error:
            print("DEBUG timeout:", error)
            show_status(
                "The request took too long. Please try again.",
                ft.Colors.RED,
            )
            return

        except ValueError as error:
            print("DEBUG bad response:", error)
            show_status(
                "The server sent a response we couldn't read. Please try again.",
                ft.Colors.RED,
            )
            return

        except requests.exceptions.RequestException as error:
            print("DEBUG request error:", error)
            show_status(
                "Something went wrong with the request. Please try again.",
                ft.Colors.RED,
            )
            return

        if response.status_code == 200:
            city_text.value = f"{data['city']}, {data['country']}"
            temperature_text.value = f"{data['temperature']}°C"
            conditions_text.value = data["conditions"]
            wind_text.value = f"Wind: {data['wind_speed']} km/h"
            show_status("", ft.Colors.RED)
        else:
            show_status(
                data.get("detail", "Something went wrong."), ft.Colors.RED)

    # ---------- CONNECT BUTTONS ----------
    search_button.on_click = load_weather
    refresh_button.on_click = load_weather
    city_input.on_submit = load_weather  # pressing Enter also searches

    # ---------- LAYOUT ----------
    page.add(
        ft.Text("Weather App", size=32, weight=ft.FontWeight.BOLD),
        ft.Row([city_input, search_button, refresh_button]),
        status_text,
        weather_card,
    )

    # Load weather as soon as the app opens
    load_weather()


ft.run(main)
