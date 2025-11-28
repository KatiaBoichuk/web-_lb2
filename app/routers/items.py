# app/routers/items.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Імпортуємо всі необхідні компоненти з нашого додатку
from app import models, schemas
from app.database import SessionLocal # Імпортуємо SessionLocal

# 1. Ініціалізація APIRouter
# Цей об'єкт дозволяє нам визначити маршрути в окремому файлі.
router = APIRouter()

# 2. Функція-залежність для отримання сесії БД
# Ця ж функція використовується в main.py, але тут ми її перевизначаємо,
# щоб мати можливість використовувати її як залежність у маршрутах.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =======================================================
# 3. МАРШРУТ POST: Створення нового елемента
# Відповідає за обробку даних, надісланих з форми фронтенду.
# URL: /api/items (через prefix у main.py)
# =======================================================
@router.post(
    "/items/", 
    response_model=schemas.Item, 
    status_code=status.HTTP_201_CREATED
)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    """
    Приймає дані з фронтенду (ItemCreate), зберігає їх у БД та повертає 
    створений елемент.
    """
    
    # Створюємо екземпляр моделі SQLAlchemy на основі даних Pydantic схеми
    db_item = models.Item(name=item.name, description=item.description)
    
    # Додаємо об'єкт до сесії бази даних
    db.add(db_item)
    
    # Фіксуємо (зберігаємо) зміни в базі даних
    db.commit()
    
    # Оновлюємо об'єкт db_item, щоб отримати ID, присвоєний базою даних
    db.refresh(db_item)
    
    # Повертаємо об'єкт. FastAPI автоматично серіалізує його
    # відповідно до response_model=schemas.Item.
    return db_item


# =======================================================
# 4. МАРШРУТ GET: Отримання списку всіх елементів
# Відповідає за заповнення таблиці на фронтенді.
# URL: /api/items/
# =======================================================
@router.get(
    "/items/", 
    response_model=List[schemas.Item]
)
def read_items(db: Session = Depends(get_db)):
    """
    Отримує всі елементи з бази даних.
    """
    
    # Виконуємо запит до БД, отримуємо всі об'єкти Item
    items = db.query(models.Item).all()
    
    # Повертаємо список об'єктів. FastAPI серіалізує їх.
    return items

# Ви можете додати інші маршрути:
# @router.get("/items/{item_id}") # Отримати один елемент за ID
# @router.delete("/items/{item_id}") # Видалити елемент