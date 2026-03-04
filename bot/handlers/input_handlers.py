import io
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from bot.states import ReceiptState
from bot.keyboards import get_draft_keyboard
from services.ai_service import parse_natural_language, categorize_items_batch
from services.qr_service import process_receipt_image

router = Router()

def format_draft_text(date_str: str, items: list) -> str:
    total = sum(float(item.get("price", 0) or 0) * float(item.get("quantity", 1) or 1) for item in items)
    
    text = f"📅 Date: {date_str}\n"
    text += f"💰 Total: {total:.2f}\n"
    text += "🛒 Items:\n"
    for item in items:
        name = item.get("name") or "Unknown"
        price = item.get("price") or 0.0
        qty = item.get("quantity") or 1.0
        cat = item.get("category") or "Прочее"
        text += f"• {name} — {price} x {qty} ({cat})\n"
    return text

@router.message(F.text, ~F.state(ReceiptState.editing_item_name), ~F.state(ReceiptState.editing_item_price), ~F.state(ReceiptState.editing_item_quantity), ~F.state(ReceiptState.editing_date))
async def handle_text_receipt(message: Message, state: FSMContext):
    await message.answer("Analyzing your expense...")
    
    try:
        parsed = await parse_natural_language(message.text)
        items_dicts = []
        
        item_names = [item.name for item in parsed.items if item.name]
        categories = await categorize_items_batch(item_names)
        
        cat_map = {name: cat.category.value for name, cat in zip(item_names, categories)}
        
        for item in parsed.items:
            items_dicts.append({
                "name": item.name,
                "price": item.price or 0.0,
                "quantity": item.quantity or 1.0,
                "category": cat_map.get(item.name, "Прочее")
            })
            
        date_str = parsed.date.strftime("%Y-%m-%d") if parsed.date else "Today"
        
        await state.set_state(ReceiptState.editing_draft)
        await state.update_data(items=items_dicts, date=date_str)
        
        text = format_draft_text(date_str, items_dicts)
        await message.answer(text, reply_markup=get_draft_keyboard(items_dicts))
        
    except Exception as e:
        await message.answer(f"Failed to process request: {e}")

@router.message(F.photo)
async def handle_photo_receipt(message: Message, state: FSMContext):
    await message.answer("Processing image...")
    
    try:
        photo = message.photo[-1]
        file = await message.bot.get_file(photo.file_id)
        image_bytes = io.BytesIO()
        await message.bot.download_file(file.file_path, image_bytes)
        
        receipt_data = await process_receipt_image(image_bytes.getvalue())
        if not receipt_data or "items" not in receipt_data:
            await message.answer("Failed to fetch receipt data from the image.")
            return
            
        items_dicts = []
        item_names = [item["name"] for item in receipt_data["items"]]
        categories = await categorize_items_batch(item_names)
        
        cat_map = {name: cat.category.value for name, cat in zip(item_names, categories)}
        
        for item in receipt_data["items"]:
            items_dicts.append({
                "name": item["name"],
                "price": item["price"],
                "quantity": item["quantity"],
                "category": cat_map.get(item["name"], "Прочее")
            })
            
        date_str = "Today" 
        
        await state.set_state(ReceiptState.editing_draft)
        await state.update_data(items=items_dicts, date=date_str)
        
        text = format_draft_text(date_str, items_dicts)
        await message.answer(text, reply_markup=get_draft_keyboard(items_dicts))
        
    except Exception as e:
        await message.answer(f"Failed to process image: {e}")