import hashlib
import json
import time
import inspect
from functools import wraps
from typing import Any, Callable, Dict, Optional, Union

# Global state to store the configured cache backend
_cache_backend: Optional[Union["InMemoryBackend", "RedisBackend"]] = None

class InMemoryBackend:
    def __init__(self):
        self.store: Dict[str, tuple[Any, float]] = {}

    async def get(self, key: str) -> Optional[Any]:
        if key in self.store:
            value, expiry = self.store[key]
            if expiry > time.time():
                return value
            else:
                del self.store[key]
        return None

    async def set(self, key: str, value: Any, ttl: int):
        self.store[key] = (value, time.time() + ttl)

    async def clear(self):
        self.store.clear()


class RedisBackend:
    def __init__(self, host: str, port: int, db: int):
        import redis.asyncio as aioredis
        self.redis = aioredis.Redis(host=host, port=port, db=db, decode_responses=True)

    async def get(self, key: str) -> Optional[Any]:
        val = await self.redis.get(key)
        if val:
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return val
        return None

    async def set(self, key: str, value: Any, ttl: int):
        serialized = json.dumps(value)
        await self.redis.setex(key, ttl, serialized)

    async def clear(self):
        await self.redis.flushdb()


async def init_cache(backend_url: str = "memory") -> Union[InMemoryBackend, RedisBackend]:
    global _cache_backend
    if backend_url == "memory":
        _cache_backend = InMemoryBackend()
    elif backend_url.startswith("redis://"):
        # simple parsing of redis url e.g. redis://localhost:6379/0
        parts = backend_url.replace("redis://", "").split("/")
        host_port = parts[0].split(":")
        host = host_port[0]
        port = int(host_port[1]) if len(host_port) > 1 else 6379
        db = int(parts[1]) if len(parts) > 1 else 0
        _cache_backend = RedisBackend(host=host, port=port, db=db)
    else:
        raise ValueError(f"Unsupported backend URL: {backend_url}")
    return _cache_backend


def get_cache_backend() -> Union[InMemoryBackend, RedisBackend]:
    global _cache_backend
    if _cache_backend is None:
        raise RuntimeError("Cache has not been initialized. Call init_cache() first.")
    return _cache_backend


def generate_cache_key(func_name: str, args: tuple, kwargs: dict) -> str:
    """Generates a stable cache key based on the function name and arguments."""
    # Convert args and kwargs to a sorted, serializable format
    serialized_args = []
    for arg in args:
        try:
            serialized_args.append(json.dumps(arg, sort_keys=True))
        except (TypeError, ValueError):
            serialized_args.append(str(arg))

    serialized_kwargs = {}
    for k, v in sorted(kwargs.items()):
        try:
            serialized_kwargs[k] = json.dumps(v, sort_keys=True)
        except (TypeError, ValueError):
            serialized_kwargs[k] = str(v)

    raw_key = f"{func_name}:{serialized_args}:{serialized_kwargs}"
    return hashlib.md5(raw_key.encode('utf-8')).hexdigest()


def cache(ttl: int = 60):
    """
    Decorator to cache FastAPI/Python async function results.
    """
    def decorator(func: Callable[..., Any]):
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            backend = get_cache_backend()
            key = generate_cache_key(func.__name__, args, kwargs)
            
            # Try to fetch from cache
            cached_val = await backend.get(key)
            if cached_val is not None:
                return cached_val

            # Compute result
            result = await func(*args, **kwargs)
            
            # Save to cache
            await backend.set(key, result, ttl)
            return result
        return wrapper
    return decorator
