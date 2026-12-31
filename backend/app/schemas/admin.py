from pydantic import BaseModel


class UserStatusUpdate(BaseModel):
    is_active: bool


class AdminStatsResponse(BaseModel):
    total_users: int
    active_users: int
    total_businesses: int
    pending_verifications: int
    pending_reports: int
