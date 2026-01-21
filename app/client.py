import aiohttp
import time
from typing import Dict, Any, Optional
from app.config import settings


class DeribitClient:
    """
    Класс для работы с API Deribit.
    Инкапсулирует логику HTTP-запросов.
    """

    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.deribit_url

    async def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Внутренний приватный метод для выполнения GET запросов.
        Создает сессию aiohttp, делает запрос и возвращает JSON.
        """
        url = f"{self.base_url}{endpoint}"
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
            async with session.get(url, params=params) as response:
                response.raise_for_status()  # Если статус не 200, вызовет ошибку
                return await response.json()

    async def get_index_price(self, currency_symbol: str) -> float:
        """
        Получает текущую цену индекса (index_price) для валюты.
        Например: currency_symbol = 'btc_usd'
        """
        endpoint = "/public/get_index_price"
        params = {"index_name": currency_symbol}

        data = await self._get(endpoint, params)

        return data.get("result", {}).get("index_price")

    async def fetch_and_parse(self, ticker: str) -> Dict[str, Any]:
        """
        Метод-фасад: получает цену и формирует словарь, готовый для записи в БД.
        """
        price = await self.get_index_price(ticker)

        return {
            "ticker": ticker,
            "price": price,
            "timestamp": int(time.time())
        }