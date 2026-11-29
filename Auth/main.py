from datetime import datetime, timedelta,timezone
import os
from fastapi import FastAPI , HTTPException, Depends, Header, status
import jwt
from pydantic import BaseModel

app= FastAPI()

# Use an enviromnent variable in real app
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-secret-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15

# Dummy user for learning (in production, fetch user & verify hashed password from DB)
DEMO_USER = {"username": "admin", "password": "1234"}


class LoginRequest(BaseModel):
    username:str
    password:str


def create_access_token(subject:str) ->str:
    now = datetime.now(timezone.utc)   
    payload={
        "sub":subject,
        "iat":now,
        "exp":now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(authorization:str |None= Header(default=None)) ->str:
    if not authorization or not authorization.startswith("Bearer "):
      raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or malformed Bearer token",
        )  

    token = authorization.removeprefix("Bearer ").strip()

    try:
        # Explicitly passing `algorithms` is required for signature verification safety
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing subject",
            )
        return username
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )