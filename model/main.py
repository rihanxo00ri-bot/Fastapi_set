from fastapi import FastAPI
from pydantic import BaseModel, Field


app = FastAPI()

class ProductCreate(BaseModel):
    name:str
    price:float =Field(gt=0)
    description: str |None =None
    quantity:int = Field(gt=0)
    internal_cost:float = Field(gt=0)
    


class ProductResponse(BaseModel):
     id:int
     name:str
     price:float
     description:str | None
     quantity:int    


 # creatinjg an endpoint for request model

products = []

@app.post("/products", response_model= ProductResponse)
async def create_product(product:ProductCreate):
     new_product ={
          "id" : len(products)+1,
          "name": product.name,
        "price": product.price,
        "description": product.description,
        "quantity": product.quantity,
        "internal_cost": product.internal_cost

     }

     products.append(new_product)

     return new_product

@app.get("/home", response_model=list[ProductResponse])
async def home():
   
          return products
     
  