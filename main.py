from fastapi import FastAPI, Query
import database
import parser

app = FastAPI(title="Weather Parser API")

@app.on_event("startup")
def startup_event():
    database.init_db()

@app.get("/cities")
def get_cities():
    return {"cities": parser.CITIES}

@app.get("/weather")
def fetch_and_save_weather(
    city: str = Query(default="Красноярск"),
    url: str | None = Query(default=None),
):
    target_url = url or parser.CITIES.get(city)
    if not target_url:
        return {"status": "error", "message": f"Неизвестный город: {city}. Укажите URL."}

    result = parser.get_weather(city, target_url)
    if "error" in result:
        return {"status": "error", "message": result["error"]}

    database.save_weather(result["city"], result["temperature"])
    return {"status": "success", "data": result}

@app.get("/history")
def get_weather_history(limit: int = 20):
    history = database.get_history(limit=limit)
    return {"history": history}

@app.get("/clear")
def clear_data():
    database.clear_history()
    return {"status": "success", "message": "База данных очищена"}
#готово