from fastapi import FastAPI,HTTPException, Depends,Header 
import jwt 
from datetime import datetime,timedelta, timezone

app = FastAPI()

SECRET_KEY="mysecret"
ALGORTHIM="HS256"

# step1. create token: means you create 

def create_token(data:dict):
    payload= data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=1)
    payload.update({
        "exp":expire
    })

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORTHIM)
    return token


# step2. LOgin API (ToKen gernate)
@app.post('/login')
def login(username:str, password:str):
    if username != "admin" or password != "1234":
        raise HTTPException(
            status_code=401,
            detail="Invalid Username and passweod"
        )
    token = create_token({
        "sub":username}
    )

    return {
        "access_token":token
    }

#step 3 verfiying token
def verify_token(token:str = Header(None)):
    try:
        decode = jwt.decode(token, SECRET_KEY, algorithms=[ALGORTHIM])
        return decode
    except:
        raise  HTTPException(
            status_code=401,
            detail= "Invalid or expired Token"
        )
@app.get("/sceure")
def secure(user= Depends(verify_token)):
    return{
        "message":"secure data Acess",
        "user" :user
    }    