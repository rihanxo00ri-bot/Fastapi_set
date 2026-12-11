from fastapi import FastAPI, HTTPException

app = FastAPI()

products = [
    {"id": 1, "name": "laptop", "price": 50000},
    {"id": 2, "name": "laptop2", "price": 90000},
]


# 1. Get all products
@app.get("/products")
def get_products():
    return products


# 2. Get single product
@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product
    raise HTTPException(
        status_code=404,
        detail=f"Product with id {product_id} doesn't exist.",
    )


# 3. Add product
@app.post("/products", status_code=201)
def add_product(product: dict):
    products.append(product)
    return product


# 4. Update single piece of data (price)
@app.patch("/products/{product_id}")
def update_product(product_id: int, price: int):
    for product in products:
        if product["id"] == product_id:
            product["price"] = price
            return {
                "message": "Price updated successfully",
                "product": product,
            }
    raise HTTPException(
        status_code=404,
        detail=f"Product with id {product_id} doesn't exist.",
    )


# 5. Delete product
@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            products.remove(product)
            return {"message": f"Product with id {product_id} deleted."}
    raise HTTPException(
        status_code=404,
        detail=f"Product with id {product_id} doesn't exist.",
    )