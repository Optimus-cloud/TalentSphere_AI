from typing import Optional
from pydantic import BaseModel, Field
import datetime

class NotificationBase(BaseModel):
    title: str = Field(..., max_length=150, examples=["Project Assignment"])
    message: str = Field(..., examples=["You have been allocated to the Cloud Migration Project."])
    type: str = Field(default="info", examples=["info"])  # info, alert, allocation, warning
    is_read: bool = Field(default=False)

class NotificationCreate(NotificationBase):
    user_id: int

class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True
