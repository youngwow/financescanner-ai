import aiohttp
from typing import Optional, Dict, Any
from core.config import settings

async def process_receipt_image(image_bytes: bytes) -> Optional[Dict[str, Any]]:
    """
    Sends the receipt image to proverkacheka.com API for processing.
    """
    url = "https://proverkacheka.com/api/v1/check/get"
    
    data = aiohttp.FormData()
    data.add_field('token', settings.PROVERKACHEKA_TOKEN)
    data.add_field('qrfile', image_bytes, filename='receipt.jpg', content_type='image/jpeg')

    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json"
    }
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(headers=headers, timeout=timeout) as session:
        try:
            async with session.post(url, data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    try:
                        raw_items = result["data"]["json"]["items"]
                        items = []
                        for item in raw_items:
                            # FNS API price is typically in kopecks (cents), so we divide by 100
                            price = float(item.get("price", 0)) / 100.0
                            quantity = float(item.get("quantity", 1.0))
                            items.append({
                                "name": item.get("name", "Unknown"),
                                "price": price,
                                "quantity": quantity
                            })
                        return {"status": "success", "items": items}
                    except (KeyError, TypeError) as e:
                        print(f"Failed to parse receipt items: {e}, Response: {result}")
                        return None
                else:
                    text = await response.text()
                    print(f"HTTP Error {response.status}: {text}")
                    return None
        except Exception as e:
            print(f"Exception during API call: {e}")
            return None
