import pytest


# Тест: Проверка, что документация открывается
@pytest.mark.asyncio
async def test_docs_availability(client):
    response = await client.get("/docs")
    assert response.status_code == 200


# Тест: Получение всех цен (API должно ответить 200)
@pytest.mark.asyncio
async def test_get_all_prices(client):
    response = await client.get("/prices?ticker=btc_usd")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)  # Должен вернуться список


# Тест: Валидация (забыли передать ticker)
@pytest.mark.asyncio
async def test_missing_ticker(client):
    response = await client.get("/prices")
    assert response.status_code == 422


# Тест: Получение последней цены
@pytest.mark.asyncio
async def test_get_last_price(client):
    response = await client.get("/prices/last?ticker=btc_usd")

    # Тут может быть 200 (если есть данные) или 404 (если база пустая)
    # Главное, чтобы не 500 (ошибка сервера)
    assert response.status_code in [200, 404]


# Тест: Фильтрация по дате
@pytest.mark.asyncio
async def test_filter_prices(client):
    response = await client.get("/prices/filter?ticker=btc_usd&from_ts=1700000000")

    assert response.status_code == 200
    assert isinstance(response.json(), list)