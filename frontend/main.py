import flet as ft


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

    # The weather card (placeholder data for now)
    weather_icon = ft.Icon(ft.Icons.WB_SUNNY, size=80, color=ft.Colors.ORANGE)
    city_text = ft.Text("Johannesburg", size=28, weight=ft.FontWeight.BOLD)
    temperature_text = ft.Text("27°C", size=50, weight=ft.FontWeight.BOLD)
    conditions_text = ft.Text("Clear sky", size=20)
    wind_text = ft.Text("Wind: 9 km/h", size=16)

    weather_card = ft.Container(
        content=ft.Column(
            [weather_icon, city_text, temperature_text, conditions_text, wind_text],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=30,
        border_radius=20,
        bgcolor=ft.Colors.BLUE_50,
    )

    # ---------- LAYOUT ----------
    page.add(
        ft.Text("Weather App", size=32, weight=ft.FontWeight.BOLD),
        ft.Row([city_input, search_button]),
        weather_card,
    )


ft.run(main)
