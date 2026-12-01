import requests
from bs4 import BeautifulSoup

def get_weather(city_name, city_url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        response = requests.get(city_url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        weather_value_div = soup.find('div', class_='weather-value')
        if weather_value_div:
            temperature_element = weather_value_div.find('temperature-value')
            if temperature_element:
                temperature = temperature_element.get('value')
                return {"city": city_name, "temperature": temperature}
        return {"error": "Не удалось найти элементы на странице"}
    except Exception as e:
        return {"error": f"Ошибка сети: {e}"}