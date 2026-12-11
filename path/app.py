from fastapi import FastAPI, HTTPException

app = FastAPI()

products = [
    {"id": 1, "name": "laptop", "price": 50000},
    {"id": 2, "name": "laptop2", "price": 90000},
    {"id": 3, "name": "phone", "price": 25000},
    {"id": 4, "name": "headphones", "price": 3000},
]


# 1. Get all products (with optional Query Parameters)
@app.get("/products")
def get_products(
    search: str | None = None,
    max_price: int | None = None,
    limit: int = 10,
):
    results = products

    # Filter 1: Search by name (case-insensitive)
    if search:
        results = [p for p in results if search.lower() in p["name"].lower()]

    # Filter 2: Filter by max_price
    if max_price is not None:
        results = [p for p in results if p["price"] <= max_price]

    # Pagination: Limit number of returned items
    return results[:limit]