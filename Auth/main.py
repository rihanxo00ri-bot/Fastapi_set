from fastapi import FastAPI,HTTPException, Depends,Header 
import jwt 
from datetime import datetime,timedelta, timezone
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


SECRET_KEY="mysecret"
ALGORTHIM="HS256"


class LoginUser(BaseModel):
    username:str
    password:str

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
def login(credetentias:LoginUser):
    if credetentias.username != "admin" or credetentias.password != "1234":
        raise HTTPException(
            status_code=401,
            detail="Invalid Username and passweod"
        )
    token = create_token({
        "sub":credetentias.username}
    )

    return {
        "access_token":token
    }

#step 3 verfiying token
def verify_token(token:str = Depends(oauth2_scheme)):
    try:
        decode = jwt.decode(token, SECRET_KEY, algorithms=[ALGORTHIM])
        return decode
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Your Token is experied",
             headers={"WWW-Authenticate": "Bearer"}
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate":"Bearer"}
        )
       
@app.get("/sceure")
def secure(user= Depends(verify_token)):
    return{
        "message":"secure data Acess",
        "user" :user
    }    