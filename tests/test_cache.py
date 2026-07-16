import pytest
import asyncio
from fastapi_cache_helper import cache, init_cache, get_cache_backend

@pytest.fixture(autouse=True)
async def setup_cache():
    await init_cache("memory")
    yield
    # clear store after test
    backend = get_cache_backend()
    await backend.clear()

@pytest.mark.asyncio
async def test_cache_decorator():
    call_count = 0

    @cache(ttl=2)
    async def get_val(x: int):
        nonlocal call_count
        call_count += 1
        return x * 2

    # First call: should compute
    res1 = await get_val(5)
    assert res1 == 10
    assert call_count == 1

    # Second call: should read from cache
    res2 = await get_val(5)
    assert res2 == 10
    assert call_count == 1

    # Call with different arg: should compute
    res3 = await get_val(10)
    assert res3 == 20
    assert call_count == 2

    # Wait for TTL to expire
    await asyncio.sleep(2.1)

    # Call again: cache expired, should compute
    res4 = await get_val(5)
    assert res4 == 10
    assert call_count == 3
