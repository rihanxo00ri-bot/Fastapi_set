from fastapi import FastAPI, Depends

app = FastAPI()

#dependcy fucntion

def pagination(skip: int = 0, limit: int = 10):

    return {
        "skip": skip,
        "limit": limit
    }



@app.get("/products")
async def get_products(
    params: dict = Depends(pagination)
):

    return {
        "message": "Products fetched",
        "pagination": params
    }

@app.get("/users")
async def get_users(
    params: dict = Depends(pagination)
):

    return {
        "message": "Users fetched",
        "pagination": params
    }