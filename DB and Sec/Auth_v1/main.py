from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.util.init_db import create_tables


@asynccontextmanager
async def lifespan(app : FastAPI):
    #initialize db at start
    create_tables()
    yield #separation point...before yield it'll do things at the start of application and after yield it does things after app closes


app=FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "Running"}


