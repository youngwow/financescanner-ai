import asyncio
from datetime import datetime
from google import genai
from google.genai import types
from core.config import settings
from core.schemas import ItemCategoryResponse, NaturalLanguageReceipt, CategoryEnum

# Initialize the Gemini client
client = genai.Client(api_key=settings.GEMINI_API_KEY)

# Use the model specified in the technical requirements
MODEL_NAME = 'gemini-3-flash-preview'

async def categorize_item(item_name: str) -> ItemCategoryResponse:
    """Categorizes a single item using Gemini Structured Outputs."""
    categories_list = ", ".join([e.value for e in CategoryEnum])
    prompt = f'Define a category for the product: "{item_name}". Use only the list: [{categories_list}]. Give your answer strictly in JSON format.'
    
    response = await client.aio.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ItemCategoryResponse,
            temperature=0.1,
        )
    )
    return response.parsed

async def categorize_items_batch(item_names: list[str]) -> list[ItemCategoryResponse]:
    """Categorizes multiple items concurrently with rate limiting."""
    semaphore = asyncio.Semaphore(5)
    
    async def _categorize_with_sem(name: str):
        async with semaphore:
            return await categorize_item(name)
            
    return await asyncio.gather(*(_categorize_with_sem(name) for name in item_names))

async def parse_natural_language(user_text: str) -> NaturalLanguageReceipt:
    """Parses natural language text into a structured receipt format."""
    current_date = datetime.now().strftime("%Y-%m-%d")
    prompt = f"Extract expense data from text: '{user_text}'. If the date is not specified, use the current one: {current_date}. If the quantity is not specified, count 1. If a merchant/store is mentioned, include it in the item name (e.g., 'Coffee at Starbucks'). Return an array of JSON objects with the fields: name, price, quantity, date."
    
    response = await client.aio.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=NaturalLanguageReceipt,
            temperature=0.1,
        )
    )
    return response.parsed
