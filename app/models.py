# app/models.py

from sqlalchemy import Column, Integer, String
from app.database import Base # Імпортуємо базовий клас з налаштувань БД

class Item(Base):
    """
    Модель даних для таблиці 'items' у базі даних.
    Цей клас відображає (мапить) Python-об'єкти на рядки таблиці.
    """
    
    # 1. Визначення назви таблиці в базі даних
    __tablename__ = "items"

    # 2. Визначення стовпців (полів)
    
    # ID: Первинний ключ, автоінкрементне ціле число
    id = Column(Integer, primary_key=True, index=True)
    
    # Name: Рядок (текст), обов'язкове поле (nullable=False)
    name = Column(String, index=True, nullable=False)
    
    # Description: Рядок, опціональне поле (nullable=True - за замовчуванням)
    description = Column(String)
    
    # Ви можете додати інші поля, якщо вони потрібні для вашої ЛР №1, 
    # наприклад:
    # quantity = Column(Integer, default=0)
    # is_active = Column(Boolean, default=True)

    # 3. Метод для зручного представлення об'єкта
    def __repr__(self):
        return f"<Item(id={self.id}, name='{self.name}', description='{self.description}')>"