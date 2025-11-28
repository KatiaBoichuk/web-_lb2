# app/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Визначення URL бази даних
# Оскільки test.db знаходиться в корені, використовуємо відносний шлях.
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db" 

# 2. Створення Рушія (Engine)
# Рушій - це основний комунікатор з базою даних.
# connect_args={"check_same_thread": False} необхідний тільки для SQLite 
# для коректної роботи в асинхронному середовищі FastAPI.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# 3. Створення Сесії (SessionLocal)
# SessionLocal - це фабрика для створення об'єктів сесії (з'єднань).
# autocommit=False: Сесія не фіксує транзакції автоматично.
# autoflush=False: Сесія не скидає зміни автоматично.
# bind=engine: Вказуємо, який рушій використовувати для з'єднання.
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine
)

# 4. Створення Базового Класу (Base)
# declarative_base() повертає базовий клас, від якого будуть успадковуватися 
# всі моделі (таблиці) у файлі models.py.
Base = declarative_base()