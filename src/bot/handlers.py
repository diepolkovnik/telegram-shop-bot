from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy import select
from ..models import User, Product, Order, OrderItem
from ..database import async_session
from .states import ShopStates
from .keyboards import catalog_keyboard, cart_keyboard

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    async with async_session() as session:
        user = await session.get(User, message.from_user.id)
        if not user:
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                full_name=message.from_user.full_name or ""
            )
            session.add(user)
            await session.commit()
    await state.set_state(ShopStates.cart)
    await state.update_data(cart={})
    await message.answer("Добро пожаловать в тестовый магазин!\nВыберите товар:", 
                         reply_markup=await get_catalog_kb())

async def get_catalog_kb():
    async with async_session() as session:
        result = await session.execute(select(Product))
        products = result.scalars().all()
        return catalog_keyboard(products)

@router.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split("_")[1])
    data = await state.get_data()
    cart = data.get("cart", {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    await state.update_data(cart=cart)
    await callback.answer("✅ Добавлено в корзину")

@router.callback_query(F.data == "show_cart")
async def show_cart(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await callback.answer("Корзина пуста")
        return
    async with async_session() as session:
        products = {p.id: p for p in (await session.execute(select(Product))).scalars()}
        text = "🛒 Ваша корзина:\n\n"
        total = 0
        for pid_str, qty in cart.items():
            p = products[int(pid_str)]
            subtotal = p.price * qty
            text += f"{p.name} × {qty} = {subtotal}₽\n"
            total += subtotal
        text += f"\nИтого: {total}₽"
    await callback.message.edit_text(text, reply_markup=cart_keyboard())

@router.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await callback.answer("Корзина пуста")
        return
    async with async_session() as session:
        user = await session.get(User, callback.from_user.id)
        total = 0
        order = Order(user_id=user.id, total=0)
        session.add(order)
        await session.flush()
        for pid_str, qty in cart.items():
            p = await session.get(Product, int(pid_str))
            item = OrderItem(order_id=order.id, product_id=p.id, quantity=qty, price=p.price)
            session.add(item)
            total += p.price * qty
        order.total = total
        await session.commit()
    await state.update_data(cart={})
    await callback.message.edit_text(f"✅ Заказ #{order.id} оформлен!\nСумма: {total}₽\nОплата тестово прошла.")