from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http")
async def execution_time_midlleware(request:Request, call_next):
    # 1. Reuest ana par
    start_time = time.perf_counter()
    print(f"Request:{request.method}{request.url.path}")

    response = await call_next(request)

    process_time = time.perf_counter() - start_time

    # 4. Response mein custom header add karo
    response.headers["X-Process-Time"] = str(process_time)

    print(f"Execution time: {process_time:.4f} seconds")

        # 5. Response return karo
    return response



@app.get("/products")
async def get_products():
    time.sleep(0.5)

    return {
        "products": ["Laptop", "Phone"]
    }


@app.get("/users")
async def get_users():
    return {
        "users": ["Rihan", "Alex"]
    }
