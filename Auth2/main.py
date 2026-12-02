from fastapi import FastAPI, HTTPException, Depends, Header
import jwt
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError



# create object 
app= FastAPI()


#define schema 
class login_Schema(BaseModel):
    name:str
    password:str
    
@app.get('/')
def endpoint():
    return {
        "status":"ok"
    }

# define secret key
SECRET_KEY = "mysecret"
ALGROTHIM = 'HS256'

#create token 
def create_token(data:dict)->str:
    encode_to = data.copy()
    expire=  datetime.now(timezone.utc) + timedelta(minutes=1)
    encode_to.update({
        "exp":expire
    })
    token = jwt.encode(encode_to,SECRET_KEY, algorithm=ALGROTHIM)
    return token 

#gernate token 
@app.post("/login")
def login(Creds:login_Schema):
    if Creds.name != "admin" or  Creds.password != "1234":
        raise HTTPException(
            status_code=401,
            detail="INVALID CREDITALS"
        )

    token= create_token({
        'sub':Creds.name 
        })    

    return {
        "access_token":token
    }

# verify token and also get the name
def verify_token(token: str = Header(...)) -> str:
    raw_token = token.removeprefix("Bearer ").strip()
    try:
        decode_to = jwt.decode(raw_token, SECRET_KEY, algorithms=[ALGROTHIM])
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Your token is expired")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = decode_to.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    return username


@app.get("/home")
def home(user=Depends(verify_token)):
    secret_message={
        "name":user,
        "secret": "you wll soon get secret message"
    }

    return secret_message





