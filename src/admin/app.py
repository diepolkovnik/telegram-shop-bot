from fastapi import FastAPI
from sqladmin import Admin, ModelView
from sqlalchemy.ext.asyncio import async_sessionmaker
from ..database import engine, Base
from ..models import User, Product, Order, OrderItem
from ..config import ADMIN_USERNAME, ADMIN_PASSWORD

app = FastAPI(title="Telegram Shop Admin")

admin = Admin(app, engine, title="Админка магазина")

class UserAdmin(ModelView, model=User):
    column_list = ["id", "telegram_id", "username", "full_name"]

class ProductAdmin(ModelView, model=Product):
    column_list = ["id", "name", "price", "description"]

class OrderAdmin(ModelView, model=Order):
    column_list = ["id", "user_id", "total", "status", "created_at"]

admin.add_view(UserAdmin)
admin.add_view(ProductAdmin)
admin.add_view(OrderAdmin)

# Простая базовая авторизация
from starlette.requests import Request
from starlette.responses import RedirectResponse

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    if request.url.path.startswith("/admin"):
        if not request.cookies.get("admin_logged_in"):
            return RedirectResponse("/admin/login")
    return await call_next(request)