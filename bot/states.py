from aiogram.fsm.state import State, StatesGroup

class ReceiptState(StatesGroup):
    waiting_for_receipt = State()
    editing_draft = State()
    editing_date = State()
    editing_item_name = State()
    editing_item_price = State()
    editing_item_quantity = State()
