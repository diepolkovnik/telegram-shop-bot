from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def catalog_keyboard(products):
    kb = []
    for p in products:
        kb.append([InlineKeyboardButton(text=f"{p.name} — {p.price}₽", callback_data=f"add_{p.id}")])
    kb.append([InlineKeyboardButton(text="Корзина", callback_data="show_cart")])
    kb.append([InlineKeyboardButton(text="Оформить заказ", callback_data="checkout")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def cart_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Очистить корзину", callback_data="clear_cart")],
        [InlineKeyboardButton(text="Назад в каталог", callback_data="back_catalog")],
    ])