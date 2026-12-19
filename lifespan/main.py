from fastapi import FastAPI
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app:FastAPI):

    # STARTUP
    print("Application starting ...")
    print("Connecting to database ...")

    app.state.database = "Database Connected"

    yield

    # SHUTDOWN

    print("Applicarion shutting down....")
    print("Closing database connection....")

app = FastAPI(lifespan=lifespan)


@app.get("/")
async def home():
    return {"message": "Hello FastAPI"}


@app.get("/database")
async def database():
    return {
        "status": app.state.database
    }