import requests
from bs4 import BeautifulSoup

def get_weather(city_url):
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        
        response = requests.get(city_url, headers=headers)
        response.raise_for_status()  # Проверка на ошибки HTTP (404, 500 и т.д.)

        
        soup = BeautifulSoup(response.text, 'html.parser')

        
        weather_value_div = soup.find('div', class_='weather-value')
        
        if weather_value_div:
            temperature_element = weather_value_div.find('temperature-value')
            if temperature_element:
                temperature = temperature_element.get('value')
                return temperature
            else:
                print("Элемент temperature-value не найден внутри weather-value")
                return None
        else:
            print("Элемент weather-value не найден на странице")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Сетевая ошибка: {e}")
        return None
    except Exception as e:
        print(f"Неизвестная ошибка при парсинге: {e}")
        return None

if __name__ == "__main__":
    
    test_url = "https://www.gismeteo.ru/weather-krasnoyarsk-4674/"
    
    print(f"Парсим: {test_url}")
    temp = get_weather(test_url)
    
    if temp is not None:
        print(f"Текущая температура: {temp}°C")
    else:
        print("Не удалось получить температуру. Проверьте URL или селекторы.")