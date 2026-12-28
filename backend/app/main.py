
from fastapi import FastAPI

app = FastAPI(
    title="Founders Meet API",
    description="Backend API for the Founders Meet networking platform",
    version="1.0.0",
)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Founders Meet API",
        "project": "Founders Meet",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
