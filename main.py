
from fastapi import FastAPI

app = FastAPI(title="Smart Wedding Planning System")

@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Wedding Planning System API"
    }

@app.get("/health")
def health():
    return {
        "status": "Running"
    }
