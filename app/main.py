from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional

from app.database import engine, get_db
from app.models import Base, CryptoPrice
from app.schemas import PriceResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up... Creating tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

    print("Shutting down...")
    await engine.dispose()

app = FastAPI(title="Deribit Price Tracker", lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/prices", response_model=List[PriceResponse])
async def get_all_prices(
        ticker: str = Query(..., description="Currency ticker (e.g. btc_usd)"),
        db: AsyncSession = Depends(get_db)
):
    # SELECT * FROM crypto_prices WHERE ticker = '...'
    query = select(CryptoPrice).where(CryptoPrice.ticker == ticker)
    result = await db.execute(query)
    return result.scalars().all()


@app.get("/prices/last", response_model=PriceResponse)
async def get_last_price(
        ticker: str = Query(..., description="Currency ticker"),
        db: AsyncSession = Depends(get_db)
):
    # Сортируем по времени (desc) и берем 1 запись
    query = select(CryptoPrice).where(CryptoPrice.ticker == ticker).order_by(desc(CryptoPrice.timestamp)).limit(1)
    result = await db.execute(query)
    price = result.scalar_one_or_none()

    if not price:
        raise HTTPException(status_code=404, detail="Ticker not found or no data yet")
    return price


@app.get("/prices/filter", response_model=List[PriceResponse])
async def get_prices_by_date(
        ticker: str = Query(..., description="Currency ticker"),
        from_ts: Optional[int] = Query(None, description="Start UNIX timestamp"),
        to_ts: Optional[int] = Query(None, description="End UNIX timestamp"),
        db: AsyncSession = Depends(get_db)
):
    query = select(CryptoPrice).where(CryptoPrice.ticker == ticker)

    if from_ts:
        query = query.where(CryptoPrice.timestamp >= from_ts)
    if to_ts:
        query = query.where(CryptoPrice.timestamp <= to_ts)

    result = await db.execute(query)
    return result.scalars().all()
