import os
from fastapi import FastAPI

app = FastAPI(title="ship-it")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"env": os.getenv("APP_ENV", "unknown")}

@app.get("/version")
def version():
    return {"version": os.getenv("APP_VERSION", "dev")}


