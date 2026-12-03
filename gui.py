import threading
import tkinter as tk
from tkinter import messagebox, ttk
import requests

API_URL = "http://127.0.0.1:8000"

DEFAULT_CITIES = {
    "Красноярск": "https://www.gismeteo.ru/weather-krasnoyarsk-4674/",
    "Москва": "https://www.gismeteo.ru/weather-moscow-4368/",
    "Санкт-Петербург": "https://www.gismeteo.ru/weather-sankt-peterburg-4079/",
    "Новосибирск": "https://www.gismeteo.ru/weather-novosibirsk-4690/",
    "Екатеринбург": "https://www.gismeteo.ru/weather-ekaterinburg-4517/",
}

cities_map = DEFAULT_CITIES.copy()


def set_status(text: str, color: str = "#333333"):
    status_var.set(text)
    status_label.config(fg=color)


def load_cities():
    global cities_map
    try:
        response = requests.get(f"{API_URL}/cities", timeout=3)
        response.raise_for_status()
        data = response.json()
        cities_map = data.get("cities") or DEFAULT_CITIES
    except requests.exceptions.RequestException:
        cities_map = DEFAULT_CITIES

    city_combo["values"] = list(cities_map.keys())
    if not url_var.get().strip() and city_var.get() in cities_map:
        url_var.set(cities_map[city_var.get()])


def on_city_selected(_event=None):
    selected = city_var.get()
    if selected in cities_map:
        url_var.set(cities_map[selected])


def _load_history_worker():
    try:
        response = requests.get(f"{API_URL}/history", timeout=5)
        response.raise_for_status()
        data = response.json()
        history = data.get("history", [])

        def update_table():
            for item in tree.get_children():
                tree.delete(item)
            for row in history:
                temp = row.get("temperature")
                temp_text = f"{temp} °C" if temp is not None else "—"
                tree.insert("", tk.END, values=(row["city"], temp_text, row["parsed_at"]))
            set_status(f"Загружено записей из weather.db: {len(history)}", "#2E7D32")

        root.after(0, update_table)
    except requests.exceptions.ConnectionError:
        msg = "Сервер FastAPI не запущен! Запустите: uvicorn main:app --reload"
        root.after(0, lambda m=msg: set_status(m, "#C62828"))
    except Exception as e:
        err_msg = str(e)
        root.after(0, lambda m=err_msg: set_status(f"Ошибка загрузки истории: {m}", "#C62828"))


def load_history():
    threading.Thread(target=_load_history_worker, daemon=True).start()


def _fetch_weather_worker(city: str, url: str):
    try:
        response = requests.get(
            f"{API_URL}/weather",
            params={"city": city, "url": url},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        def finish():
            btn_parse.config(state=tk.NORMAL)
            if data.get("status") == "success":
                parsed = data.get("data", {})
                temp = parsed.get("temperature")
                set_status(
                    f"Спарсено и сохранено в weather.db: {parsed.get('city')} — {temp} °C",
                    "#1565C0",
                )
                load_history()
            else:
                msg = data.get("message", "Неизвестная ошибка")
                set_status(f"Ошибка парсинга: {msg}", "#C62828")
                messagebox.showerror("Ошибка парсинга", msg)

        root.after(0, finish)
    except requests.exceptions.ConnectionError:
        def conn_err():
            btn_parse.config(state=tk.NORMAL)
            set_status("Ошибка соединения: запустите uvicorn main:app --reload", "#C62828")
            messagebox.showerror(
                "Ошибка соединения",
                "Сервер FastAPI не запущен!\nЗапустите uvicorn main:app --reload в терминале.",
            )

        root.after(0, conn_err)
    except Exception as e:
        err_msg = str(e)

        def any_err(m=err_msg):
            btn_parse.config(state=tk.NORMAL)
            set_status(f"Ошибка запроса: {m}", "#C62828")
            messagebox.showerror("Ошибка", m)

        root.after(0, any_err)


def fetch_weather():
    city = city_var.get().strip()
    url = url_var.get().strip()
    if not city or not url:
        messagebox.showwarning("Внимание", "Укажите город и ссылку на Gismeteo.")
        return

    btn_parse.config(state=tk.DISABLED)
    set_status(f"Парсим погоду для города: {city}...", "#EF6C00")
    threading.Thread(target=_fetch_weather_worker, args=(city, url), daemon=True).start()


def clear_db():
    if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить все данные из weather.db?"):
        try:
            response = requests.get(f"{API_URL}/clear", timeout=5)
            response.raise_for_status()
            load_history()
            set_status("База данных weather.db очищена", "#C62828")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка соединения", "Сервер FastAPI не запущен!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось очистить БД: {e}")


root = tk.Tk()
root.title("Парсер погоды Gismeteo")
root.geometry("680x440")

top_frame = tk.Frame(root)
top_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

tk.Label(top_frame, text="Город:", font=("Arial", 10)).pack(side=tk.LEFT)
city_var = tk.StringVar(value="Красноярск")
city_combo = ttk.Combobox(top_frame, textvariable=city_var, values=list(cities_map.keys()), width=18)
city_combo.pack(side=tk.LEFT, padx=(5, 10))
city_combo.bind("<<ComboboxSelected>>", on_city_selected)

tk.Label(top_frame, text="URL:", font=("Arial", 10)).pack(side=tk.LEFT)
url_var = tk.StringVar(value=cities_map["Красноярск"])
url_entry = tk.Entry(top_frame, textvariable=url_var)
url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

btn_frame = tk.Frame(root)
btn_frame.pack(pady=8)

btn_parse = tk.Button(
    btn_frame,
    text="Спарсить погоду",
    bg="#4CAF50",
    fg="white",
    font=("Arial", 11, "bold"),
    command=fetch_weather,
)
btn_parse.pack(side=tk.LEFT, padx=8)

btn_clear = tk.Button(
    btn_frame,
    text="Очистить БД",
    bg="#f44336",
    fg="white",
    font=("Arial", 11),
    command=clear_db,
)
btn_clear.pack(side=tk.LEFT, padx=8)

btn_refresh = tk.Button(
    btn_frame,
    text="Обновить таблицу",
    font=("Arial", 11),
    command=load_history,
)
btn_refresh.pack(side=tk.LEFT, padx=8)

status_var = tk.StringVar(value="Готов к работе")
status_label = tk.Label(root, textvariable=status_var, font=("Arial", 10, "bold"), anchor="w")
status_label.pack(fill=tk.X, padx=12, pady=(2, 4))

columns = ("Город", "Температура", "Время")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor=tk.CENTER, width=180)
tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

load_cities()
load_history()

root.mainloop()
#готово