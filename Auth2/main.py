from fastapi import FastAPI, HTTPException, Depends
import jwt
from datetime import datetime, timedelta, timezone
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash






# create object 
app= FastAPI()

oauth = OAuth2PasswordBearer(tokenUrl="login")
password_hash=PasswordHash.recommended()



    
@app.get('/')
def endpoint():
    return {
        "status":"ok"
    }

# define secret key
SECRET_KEY = "mysecret"
ALGROTHIM = 'HS256'


def hash_password(plain_password:str)->str:
    return password_hash.hash(plain_password)

def verify_password(plain_password:str, hashed_password:str)-> bool:
    return password_hash.verify(plain_password,hashed_password)


# Simulated user record (in production, fetch this from your database)
FAKE_USERS_DB = {
    "admin": {
        "username": "admin",
        "hashed_password": hash_password("1234"),
    }
}



#create token 
def create_token(data:dict)->str:
    encode_to = data.copy()
    expire=  datetime.now(timezone.utc) + timedelta(minutes=15)
    encode_to.update({
        "exp":expire
    })
    token = jwt.encode(encode_to,SECRET_KEY, algorithm=ALGROTHIM)
    return token 



#gernate token 
@app.post("/login")
def login(Creds:OAuth2PasswordRequestForm=Depends()):
    user = FAKE_USERS_DB.get(Creds.username)
    if not user  or not  verify_password(Creds.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail="INVALID CREDITALS"
        )

    token= create_token({
        'sub':Creds.username 
        })    

    return {
        "access_token":token,
        "token_type":"bearer"
    }

# verify token and also get the name
def verify_token(token: str = Depends(oauth)) -> str:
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





