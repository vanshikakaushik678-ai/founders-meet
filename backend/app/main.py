from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.founders import router as founders_router
from app.routes.businesses import router as businesses_router
from app.routes.opportunities import router as opportunities_router
from app.routes.applications import router as applications_router
from app.routes.connections import router as connections_router
from app.routes.conversations import router as conversations_router
from app.routes.messages import router as messages_router
from app.routes.notifications import router as notifications_router
from app.routes.verification import router as verification_router
from app.routes.reports import router as reports_router
from app.routes.admin import router as admin_router


app = FastAPI(
    title="Founders Meet API",
    description="Backend API for the Founders Meet networking platform",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(founders_router)
app.include_router(businesses_router)
app.include_router(opportunities_router)
app.include_router(applications_router)
app.include_router(connections_router)
app.include_router(conversations_router)
app.include_router(messages_router)
app.include_router(notifications_router)
app.include_router(verification_router)
app.include_router(reports_router)
app.include_router(admin_router)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Founders Meet API",
        "project": "Founders Meet",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}