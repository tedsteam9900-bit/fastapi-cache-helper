import uvicorn
from fastapi import FastAPI
from fastapi_cache_helper import cache, init_cache

app = FastAPI(title="FastAPI Cache Helper Demo")

@app.on_event("startup")
async def startup_event():
    # Initialize caching using local in-memory backend for demo purposes
    await init_cache(backend_url="memory")

@app.get("/")
async def root():
    return {"message": "Welcome to fastapi-cache-helper demo page!"}

@app.get("/slow-endpoint")
@cache(ttl=30)
async def slow_endpoint(name: str = "World"):
    import asyncio
    # Simulate a slow database query or API call
    await asyncio.sleep(2)
    return {"message": f"Hello, {name}!", "status": "computed", "timestamp": time_stamp()}

def time_stamp():
    import time
    return time.time()

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
