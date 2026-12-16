from fastapi import FastAPI
from pydantic import BaseModel, Field, EmailStr


app = FastAPI()

users=[]

class UserCreate(BaseModel):
    username:str = Field(min_length=3)
    email:EmailStr
    password:str = Field(min_length=8)
    age: int =Field(ge=18)


class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    age:int


@app.post("/register", response_model=UserResponse)  
async def user_resigster(user: UserCreate):
    new_user = {
        "id":len(users) +1,
        "username":user.username,
        "email": user.email,
        "password": user.password,
         "age":user.age

    }

    users.append(new_user)
    return new_user


