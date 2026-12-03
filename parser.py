import requests
from bs4 import BeautifulSoup

CITIES = {
    "Красноярск": "https://www.gismeteo.ru/weather-krasnoyarsk-4674/",
    "Москва": "https://www.gismeteo.ru/weather-moscow-4368/",
    "Санкт-Петербург": "https://www.gismeteo.ru/weather-sankt-peterburg-4079/",
    "Новосибирск": "https://www.gismeteo.ru/weather-novosibirsk-4690/",
    "Екатеринбург": "https://www.gismeteo.ru/weather-ekaterinburg-4517/",
}


def get_weather(city_name: str, city_url: str) -> dict:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(city_url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        weather_value_div = soup.find("div", class_="weather-value")
        if weather_value_div:
            temperature_element = weather_value_div.find("temperature-value")
            if temperature_element and temperature_element.get("value") is not None:
                temperature = float(temperature_element.get("value"))
                return {"city": city_name, "temperature": temperature}

        return {"error": "Не удалось найти элементы температуры на странице"}
    except Exception as e:
        return {"error": f"Ошибка при парсинге: {e}"}
#готово