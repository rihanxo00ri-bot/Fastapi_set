from fastapi import FastAPI , Request
import time


app = FastAPI()

@app.middleware("http")
async def timing_middleware(request:Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    process_time =time.perf_counter()-start_time

    response.headers["X-Process-Time"]= str(process_time)

    return response

@app.get("/")
async def home():
    return {"message": "Hello FastAPI"}


@app.get("/products")
async def get_products():
    return {"products": ["Laptop", "Mobile"]}