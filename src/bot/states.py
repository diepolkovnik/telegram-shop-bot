from aiogram.fsm.state import StatesGroup, State

class ShopStates(StatesGroup):
    cart = State()  # храним {product_id: quantity}