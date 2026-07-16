# fastapi-cache-helper

A lightweight, fast, and robust caching decorator for FastAPI endpoints. Supports both Redis and local in-memory caching backends, featuring customizable TTLs, key serialization, and dynamic bypass. controls.

## Features
- **In-Memory & Redis Backends**: Seamlessly switch between local memory or a Redis database.
- **Easy Decorator Syntax**: Cache FastAPI routes with a simple `@cache()` decorator.
- **Custom Key Generator**: Automatically handles route arguments (path parameters, query parameters, bodies).
- **Fast and Asynchronous**: Full async support to ensure minimal overhead on response times.

## Installation
```bash
pip install fastapi redis pytest
```

## Quick Start

```python
from fastapi import FastAPI
from fastapi_cache_helper import cache, init_cache

app = FastAPI()

# Initialize cache configuration
@app.on_event("startup")
async def startup():
    # Use "memory" or "redis://localhost:6379"
    await init_cache(backend_url="memory")

@app.get("/items/{item_id}")
@cache(ttl=60)
async def read_item(item_id: int, q: str = None):
    # This response will be cached for 60 seconds
    return {"item_id": item_id, "q": q, "status": "computed"}
```

## Running Tests
```bash
pytest
```
