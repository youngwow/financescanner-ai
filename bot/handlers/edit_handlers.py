from datetime import datetime
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from bot.states import ReceiptState
from bot.keyboards import get_draft_keyboard, get_item_edit_keyboard, get_category_keyboard
from bot.handlers.input_handlers import format_draft_text
from core.schemas import CategoryEnum
from db.database import get_session
from db.models import Receipt, Item

router = Router()

@router.callback_query(F.data == "back_to_draft")
async def back_to_draft(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items = data.get("items", [])
    date_str = data.get("date", "Today")
    
    await state.set_state(ReceiptState.editing_draft)
    await callback.message.edit_text(
        format_draft_text(date_str, items),
        reply_markup=get_draft_keyboard(items)
    )

@router.callback_query(F.data.startswith("delete_item_"))
async def delete_item(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    data = await state.get_data()
    items = data.get("items", [])
    
    if 0 <= idx < len(items):
        items.pop(idx)
        await state.update_data(items=items)
        
    date_str = data.get("date", "Today")
    await callback.message.edit_text(
        format_draft_text(date_str, items),
        reply_markup=get_draft_keyboard(items)
    )

@router.callback_query(F.data.startswith("edit_item_"))
async def edit_item(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    data = await state.get_data()
    items = data.get("items", [])
    
    if 0 <= idx < len(items):
        item = items[idx]
        text = f"Editing Item:\nName: {item.get('name')}\nPrice: {item.get('price')}\nQuantity: {item.get('quantity')}\nCategory: {item.get('category')}"
        await callback.message.edit_text(text, reply_markup=get_item_edit_keyboard(idx))

@router.callback_query(F.data.startswith("edit_name_"))
async def edit_name(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    await state.update_data(current_edit_idx=idx)
    await state.set_state(ReceiptState.editing_item_name)
    await callback.message.answer("Please send the new name for this item:")
    await callback.answer()

@router.message(ReceiptState.editing_item_name)
async def process_new_name(message: Message, state: FSMContext):
    data = await state.get_data()
    idx = data.get("current_edit_idx")
    items = data.get("items", [])
    
    if idx is not None and 0 <= idx < len(items):
        items[idx]["name"] = message.text
        await state.update_data(items=items)
        
    await state.set_state(ReceiptState.editing_draft)
    date_str = data.get("date", "Today")
    await message.answer(
        format_draft_text(date_str, items),
        reply_markup=get_draft_keyboard(items)
    )

@router.callback_query(F.data.startswith("edit_price_"))
async def edit_price(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    await state.update_data(current_edit_idx=idx)
    await state.set_state(ReceiptState.editing_item_price)
    await callback.message.answer("Please send the new price for this item (numbers only):")
    await callback.answer()

@router.message(ReceiptState.editing_item_price)
async def process_new_price(message: Message, state: FSMContext):
    try:
        new_price = float(message.text.replace(',', '.'))
        data = await state.get_data()
        idx = data.get("current_edit_idx")
        items = data.get("items", [])
        
        if idx is not None and 0 <= idx < len(items):
            items[idx]["price"] = new_price
            await state.update_data(items=items)
            
        await state.set_state(ReceiptState.editing_draft)
        date_str = data.get("date", "Today")
        await message.answer(
            format_draft_text(date_str, items),
            reply_markup=get_draft_keyboard(items)
        )
    except ValueError:
        await message.answer("Invalid price format. Please enter a number.")

@router.callback_query(F.data.startswith("edit_qty_"))
async def edit_qty(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    await state.update_data(current_edit_idx=idx)
    await state.set_state(ReceiptState.editing_item_quantity)
    await callback.message.answer("Please send the new quantity for this item:")
    await callback.answer()

@router.message(ReceiptState.editing_item_quantity)
async def process_new_qty(message: Message, state: FSMContext):
    try:
        new_qty = float(message.text.replace(',', '.'))
        data = await state.get_data()
        idx = data.get("current_edit_idx")
        items = data.get("items", [])
        
        if idx is not None and 0 <= idx < len(items):
            items[idx]["quantity"] = new_qty
            await state.update_data(items=items)
            
        await state.set_state(ReceiptState.editing_draft)
        date_str = data.get("date", "Today")
        await message.answer(
            format_draft_text(date_str, items),
            reply_markup=get_draft_keyboard(items)
        )
    except ValueError:
        await message.answer("Invalid quantity format. Please enter a number.")

@router.callback_query(F.data.startswith("edit_cat_"))
async def edit_cat(callback: CallbackQuery, state: FSMContext):
    idx = int(callback.data.split("_")[-1])
    await callback.message.edit_text("Select a new category:", reply_markup=get_category_keyboard(idx))

@router.callback_query(F.data.startswith("setcat_"))
async def set_category(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    idx = int(parts[1])
    cat_name = parts[2]
    
    cat_val = getattr(CategoryEnum, cat_name).value
    
    data = await state.get_data()
    items = data.get("items", [])
    
    if 0 <= idx < len(items):
        items[idx]["category"] = cat_val
        await state.update_data(items=items)
        
    date_str = data.get("date", "Today")
    await callback.message.edit_text(
        format_draft_text(date_str, items),
        reply_markup=get_draft_keyboard(items)
    )

@router.callback_query(F.data == "edit_date")
async def edit_date(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ReceiptState.editing_date)
    await callback.message.answer("Please send the new date (YYYY-MM-DD):")
    await callback.answer()

@router.message(ReceiptState.editing_date)
async def process_new_date(message: Message, state: FSMContext):
    new_date = message.text
    await state.update_data(date=new_date)
    await state.set_state(ReceiptState.editing_draft)
    
    data = await state.get_data()
    items = data.get("items", [])
    
    await message.answer(
        format_draft_text(new_date, items),
        reply_markup=get_draft_keyboard(items)
    )

@router.callback_query(F.data == "save_receipt")
async def save_receipt(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items_data = data.get("items", [])
    date_str = data.get("date", "Today")
    
    try:
        parsed_date = datetime.strptime(date_str, "%Y-%m-%d") if date_str != "Today" else datetime.now()
    except ValueError:
        parsed_date = datetime.now()
        
    try:
        async for session in get_session():
            receipt = Receipt(
                user_id=callback.from_user.id,
                date=parsed_date
            )
            for item_data in items_data:
                item = Item(
                    name=item_data.get("name", "Unknown"),
                    price=item_data.get("price", 0.0),
                    quantity=item_data.get("quantity", 1.0),
                    category=item_data.get("category", CategoryEnum.OTHER.value)
                )
                receipt.items.append(item)
                
            session.add(receipt)
            await session.commit()
            break
            
        await callback.message.edit_text("✅ Receipt saved successfully!")
        await state.clear()
        
    except Exception as e:
        await callback.message.answer(f"❌ Failed to save receipt: {e}")
