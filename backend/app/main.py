
from fastapi import FastAPI

from app.routes.auth import router as auth_router


app = FastAPI(
    title="Founders Meet API",
    description="Backend API for the Founders Meet networking platform",
    version="1.0.0",
)


app.include_router(auth_router)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Founders Meet API",
        "project": "Founders Meet",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
