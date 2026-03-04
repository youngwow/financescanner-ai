from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup
from core.schemas import CategoryEnum
from typing import List, Dict, Any

def get_draft_keyboard(items: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    for idx, item in enumerate(items):
        name = item.get("name") or "Unknown"
        price = item.get("price") or 0.0
        qty = item.get("quantity") or 1.0
        btn_text = f"✏️ {name} - {price}x{qty}"
        builder.button(text=btn_text, callback_data=f"edit_item_{idx}")
        builder.button(text="🗑", callback_data=f"delete_item_{idx}")
        
    builder.button(text="📅 Edit Date", callback_data="edit_date")
    builder.button(text="💾 Save", callback_data="save_receipt")
    
    sizes = [2] * len(items) + [2]
    builder.adjust(*sizes)
    return builder.as_markup()

def get_item_edit_keyboard(item_idx: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Name", callback_data=f"edit_name_{item_idx}")
    builder.button(text="💰 Price", callback_data=f"edit_price_{item_idx}")
    builder.button(text="📦 Quantity", callback_data=f"edit_qty_{item_idx}")
    builder.button(text="🏷 Category", callback_data=f"edit_cat_{item_idx}")
    builder.button(text="◀️ Back to Draft", callback_data="back_to_draft")
    builder.adjust(2, 2, 1)
    return builder.as_markup()

def get_category_keyboard(item_idx: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in CategoryEnum:
        builder.button(text=cat.value, callback_data=f"setcat_{item_idx}_{cat.name}")
    builder.button(text="◀️ Back", callback_data=f"edit_item_{item_idx}")
    builder.adjust(2)
    return builder.as_markup()
