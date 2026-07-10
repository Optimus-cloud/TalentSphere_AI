from typing import Optional
from pydantic import BaseModel, Field
import datetime
from app.schemas.skill import SkillResponse

class TrainingRecommendationBase(BaseModel):
    employee_id: int
    skill_id: int
    course_name: str = Field(..., max_length=150, examples=["Docker and Kubernetes: The Complete Guide"])
    suggested_provider: str = Field(..., max_length=100, examples=["Udemy"])
    recommendation_source: str = Field(default="AI Matching Engine", examples=["AI Matching Engine"])
    status: str = Field(default="Recommended", examples=["Recommended"])  # Recommended, In Progress, Completed

class TrainingRecommendationCreate(TrainingRecommendationBase):
    pass

class TrainingRecommendationUpdate(BaseModel):
    status: Optional[str] = None

class TrainingRecommendationResponse(TrainingRecommendationBase):
    id: int
    skill: SkillResponse
    created_at: datetime.datetime

    class Config:
        from_attributes = True
