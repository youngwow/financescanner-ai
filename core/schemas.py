from enum import Enum
from typing import Optional, List
import datetime
from pydantic import BaseModel, Field, field_validator

class CategoryEnum(str, Enum):
    HOUSING = "Жилье"
    FOOD = "Продукты"
    HEALTH = "Здоровье"
    TRANSPORT = "Транспорт"
    COMMUNICATION = "Связь и интернет"
    TAXES = "Налоги"
    EDUCATION = "Образование"
    ENTERTAINMENT = "Развлечения"
    RESTAURANTS = "Кафе и рестораны"
    SHOPPING = "Шоппинг"
    BEAUTY = "Красота и уход"
    HOBBY = "Хобби"
    SAFETY_NET = "Подушка безопасности"
    INVESTMENTS = "Инвестиции и накопления"
    DEBTS = "Долги"
    CHARITY = "Подарки и благотворительность"
    OTHER = "Прочее"

class ItemCategoryResponse(BaseModel):
    category: CategoryEnum = Field(description="Product category from the list")

    @field_validator("category", mode="before")
    @classmethod
    def validate_category(cls, value: str) -> str:
        allowed_values = [e.value for e in CategoryEnum]
        if value not in allowed_values:
            return CategoryEnum.OTHER.value
        return value

class ExtractedItem(BaseModel):
    """Schema for an individual item in a text request"""
    name: Optional[str] = Field(default=None, description="Item or service name (null if not specified)")
    price: Optional[float] = Field(default=None, description="Price per unit (null if not specified)")
    quantity: float = Field(default=1.0, description="Quantity (defaults to 1.0)")

class NaturalLanguageReceipt(BaseModel):
    """Schema for the entire user text message"""
    items: List[ExtractedItem] = Field(description="List of found items in the text")
    date: Optional[datetime.date] = Field(
        default=None, 
        description="Purchase date in YYYY-MM-DD format (null if not specified)"
    )
