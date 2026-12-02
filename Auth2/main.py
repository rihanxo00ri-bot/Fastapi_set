from fastapi import FastAPI, HTTPException, Depends, Header
import jwt
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

# Import logger and Enums from debug.py
from debug import logger, AuthError, UserRole

app = FastAPI()


class login_Schema(BaseModel):
    name: str
    password: str


SECRET_KEY = "mysecret"
ALGROTHIM = "HS256"


@app.get("/")
def endpoint():
    logger.info("Health check '/' called")
    return {"status": "ok"}


def create_token(data: dict) -> str:
    encode_to = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=1)
    encode_to.update({"exp": expire})
    logger.debug("Encoding JWT payload=%s", encode_to)
    return jwt.encode(encode_to, SECRET_KEY, algorithm=ALGROTHIM)


@app.post("/login")
def login(Creds: login_Schema):
    logger.info("Login request received for user='%s'", Creds.name)

    if Creds.name != UserRole.ADMIN.value or Creds.password != "1234":
        logger.warning(
            "Login failed for user='%s' | reason=%s",
            Creds.name,
            AuthError.INVALID_CREDENTIALS.value,
        )
        raise HTTPException(
            status_code=401,
            detail=AuthError.INVALID_CREDENTIALS.value,
        )

    token = create_token({"sub": Creds.name, "role": UserRole.ADMIN.value})
    logger.info("Login successful for user='%s'", Creds.name)
    return {"access_token": token}


def verify_token(token: str = Header(...)) -> dict:
    raw_token = token.removeprefix("Bearer ").strip()
    logger.debug("Decoding incoming token...")

    try:
        decode_to = jwt.decode(raw_token, SECRET_KEY, algorithms=[ALGROTHIM])
    except ExpiredSignatureError:
        logger.warning("Auth failed | reason=%s", AuthError.TOKEN_EXPIRED.value)
        raise HTTPException(status_code=401, detail=AuthError.TOKEN_EXPIRED.value)
    except InvalidTokenError as exc:
        logger.error(
            "Auth failed | reason=%s | details=%s",
            AuthError.INVALID_TOKEN.value,
            str(exc),
        )
        raise HTTPException(status_code=401, detail=AuthError.INVALID_TOKEN.value)

    username = decode_to.get("sub")
    if not username:
        logger.warning("Auth failed | reason=%s", AuthError.INVALID_PAYLOAD.value)
        raise HTTPException(status_code=401, detail=AuthError.INVALID_PAYLOAD.value)

    logger.info("Token verified for user='%s'", username)
    return decode_to


@app.get("/home")
def home(user_data: dict = Depends(verify_token)):
    logger.info("Accessing /home for user='%s'", user_data.get("sub"))
    return {
        "name": user_data.get("sub"),
        "role": user_data.get("role"),
        "secret": "you will soon get secret message",
    }