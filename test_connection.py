import aiohttp
import asyncio


async def main():
    # Прямая ссылка для проверки
    url = "https://www.deribit.com/api/v2/public/get_index_price?index_name=btc_usd"

    print(f"Attempting to connect to {url}...")

    # 1. Отключаем проверку SSL
    connector = aiohttp.TCPConnector(ssl=False)

    # 2. Добавляем User-Agent (притворяемся обычным клиентом, а не скриптом)
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
            async with session.get(url) as response:
                print(f"Status Code: {response.status}")
                if response.status == 200:
                    data = await response.json()
                    print("Success! Data received:")
                    print(data)
                else:
                    print(f"Error text: {await response.text()}")
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")


if __name__ == "__main__":
    asyncio.run(main())