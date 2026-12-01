from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse
import database
import parser

app = FastAPI(title="Weather Parser API")

@app.on_event("startup")
def startup_event():
    database.init_db()

@app.get("/fetch-weather")
def fetch_and_save_weather():
    city_name = "Красноярск" 
    city_url = "https://www.gismeteo.ru/weather-krasnoyarsk-4674/"
    
    result = parser.get_weather(city_name, city_url)
    
    if "error" not in result:
        database.save_weather(result["city"], result["temperature"])
    
    return RedirectResponse(url="/", status_code=303)

@app.get("/clear")
def clear_data():
    database.clear_history()
    
    return RedirectResponse(url="/", status_code=303)


@app.get("/", response_class=HTMLResponse)
def index():
    history = database.get_history(limit=20)
    
    html_content = """
    <html>
        <head>
            <title>Погода в Красноярске</title>
            <meta charset="utf-8">
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; text-align: center; }
                table { margin: 20px auto; border-collapse: collapse; width: 60%; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
                th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
                th { background-color: #4CAF50; color: white; }
                tr:nth-child(even) { background-color: #f2f2f2; }
                
                /* Стили для кнопок */
                .btn { padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px; font-size: 16px; display: inline-block; margin: 0 10px 20px 10px; border: none; cursor: pointer; }
                .btn-parse { background-color: #008CBA; }
                .btn-parse:hover { background-color: #005f7f; }
                .btn-clear { background-color: #f44336; } /* Красная кнопка */
                .btn-clear:hover { background-color: #d32f2f; }
            </style>
        </head>
        <body>
            <h1>История погоды (Gismeteo)</h1>
            
            <!-- Блок с кнопками -->
            <div>
                <a href="/fetch-weather" class="btn btn-parse">▶ Спарсить новые данные</a>
                <a href="/clear" class="btn btn-clear" onclick="return confirm('Вы уверены, что хотите удалить все данные?');">🗑 Очистить таблицу</a>
            </div>
            
            <table>
                <tr>
                    <th>Город</th>
                    <th>Температура (°C)</th>
                    <th>Время парсинга</th>
                </tr>
    """
    
    if not history:
        html_content += "<tr><td colspan='3' style='text-align:center;'>Данных пока нет. Нажмите кнопку «Спарсить».</td></tr>"
    else:
        for row in history:
            html_content += f"""
                <tr>
                    <td>{row['city']}</td>
                    <td>{row['temperature']}</td>
                    <td>{row['parsed_at']}</td>
                </tr>
            """
            
    html_content += """
            </table>
        </body>
    </html>
    """
    
    return html_content