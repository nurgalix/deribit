import asyncio

from celery import Celery
from celery.schedules import crontab

from app.client import DeribitClient
from app.config import settings
from app.database import SyncSessionLocal
from app.models import CryptoPrice

celery_app = Celery("deribit_worker", broker=settings.redis_url)

celery_app.conf.beat_schedule = {
    'fetch_prices-every-minute': {
        'task': 'app.tasks.fetch_prices_task',
        'schedule': crontab(minute='*'),
    }
}

celery_app.conf.timezone = 'UTC'

@celery_app.task
def fetch_prices_task():
    """
    Эта функция будет запускаться Celery-воркером.
    """
    print("Starting fetch_prices_task...")
    tickers = ["btc_usd", "eth_usd"]

    try:
        data_list = asyncio.run(get_data_from_exchange(tickers))
    except Exception as e:
        print(e)
        return

    session = SyncSessionLocal()
    try:
        for item in data_list:
            price_record = CryptoPrice(
                ticker=item["ticker"],
                price=item["price"],
                timestamp=item["timestamp"],
            )
            session.add(price_record)
        session.commit()
        print(f"Saved {len(data_list)} records")
    except Exception as e:
        session.rollback()
        print(e)
    finally:
        session.close()

async def get_data_from_exchange(tickers):
    """
    Асинхронная обертка для клиента
    """
    client = DeribitClient()
    tasks = [client.fetch_and_parse(ticker) for ticker in tickers]
    return await asyncio.gather(*tasks)