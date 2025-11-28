# main.py

from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import engine, Base, SessionLocal
from app.routers import items # Імпортуємо наш роутер для API

# 1. Ініціалізація додатку FastAPI
app = FastAPI(title="Лабораторна робота №2: FastAPI Backend")

# 2. Створення таблиць у базі даних
# Це гарантує, що всі моделі, імпортовані через Base, будуть створені.
# Запускається при старті додатку.
Base.metadata.create_all(bind=engine)


# 3. Налаштування обслуговування статичних файлів (CSS, JS)
# Монтуємо папку /app/static/ за адресою /static
app.mount(
    "/static", 
    StaticFiles(directory="app/static"), 
    name="static"
)

# 4. Налаштування шаблонів Jinja2 для фронтенду
# Вказуємо папку, де знаходяться HTML-файли (/app/templates/)
templates = Jinja2Templates(directory="app/templates")


# 5. Функція-залежність для отримання сесії БД
# Ця функція використовується у всіх API-маршрутах для забезпечення
# коректного відкриття та закриття з'єднання з БД.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 6. Підключення API маршрутів
# Всі маршрути з items.py будуть доступні, наприклад, за адресою /api/items
app.include_router(items.router, prefix="/api", tags=["items"])


# 7. Маршрут для обслуговування фронтенду (головна сторінка)
@app.get("/", summary="Головна сторінка фронтенду")
async def read_root(request: Request):
    """
    Повертає головний HTML-шаблон index4.html
    """
    # Зверніть увагу: FastAPI/Jinja2 потребує об'єкт Request для рендерингу
    return templates.TemplateResponse(
        "index4.html",  # Ваш HTML файл
        {"request": request, "title": "Лабораторна №2: Інтерфейс"}
    )

# Додаткові маршрути (якщо вони були в courses.py, їх також треба підключити)
# from app.routers import courses
# app.include_router(courses.router, prefix="/api", tags=["courses"])