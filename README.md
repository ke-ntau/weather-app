# Weather App

A simple weather app built with Python. Search for any city and see the current
temperature, conditions and wind speed. Data comes from the free
[Open-Meteo](https://open-meteo.com/) API (no API key needed).

## Features

- Search by city name, with Refresh button and Enter-to-search
- Weather icon and card colour change with the conditions
- Input validation (letters only, no numbers)
- Friendly error messages if the server or internet is unavailable

## Project structure

```text
weather_app/
├── backend/
│   ├── main.py             FastAPI server: talks to Open-Meteo, returns clean JSON
│   └── requirements.txt
├── frontend/
│   ├── main.py             Flet app: the user interface
│   ├── requirements.txt
│   └── assets/             Icons and images
├── .gitignore
└── README.md
```

## How it works

```text
Flet app (frontend) --> FastAPI server (backend) --> Open-Meteo API
```

## Setup

1. Create and activate a virtual environment:

   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```

2. Install the libraries:

   ```bash
   python -m pip install flet requests fastapi uvicorn
   ```

## Run the app

Open two terminals (both with the virtual environment active).

## Terminal 1: backend

```bash
cd backend
python -m uvicorn main:app --reload
```

**Terminal 2: frontend** (from the project root)

```bash
python frontend/main.py
```

## Technologies

- Python 3
- Flet (user interface)
- FastAPI and Uvicorn (backend)
- Requests (HTTP calls)
- Open-Meteo API (weather data)

## Author

Ofentse Modisha, FNB App Academy - Introduction to Python: Mobile and Web application development / University of Johannesburg, 2026
