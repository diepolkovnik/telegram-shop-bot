import asyncio
from sqlalchemy import delete
from src.database import async_session, init_db
from src.models import Product

async def seed():
    # Создаём таблицы
    await init_db()

    async with async_session() as session:
        # Очищаем таблицу (чтобы можно было запускать seed несколько раз)
        await session.execute(delete(Product))
        
        # Добавляем тестовые товары
        products = [
            Product(name="Ноутбук Lenovo", price=75000, description="Игровой"),
            Product(name="Смартфон iPhone 16", price=125000, description="Новый"),
            Product(name="Наушники AirPods Max", price=45000, description=None),
            Product(name="Кофемашина DeLonghi", price=32000, description=None),
            Product(name="Монитор 27\" 4K", price=28000, description=None),
        ]
        
        session.add_all(products)
        await session.commit()
    
    print("✅ Тестовые данные успешно загружены! (5 товаров в БД)")

if __name__ == "__main__":
    asyncio.run(seed())