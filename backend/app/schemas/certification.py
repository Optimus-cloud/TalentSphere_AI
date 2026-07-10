from typing import Optional
from pydantic import BaseModel, Field
import datetime

class CertificationBase(BaseModel):
    name: str = Field(..., max_length=150, examples=["AWS Certified Solutions Architect"])
    issuing_organization: str = Field(..., max_length=100, examples=["Amazon Web Services"])
    issue_date: datetime.date
    expiry_date: Optional[datetime.date] = None
    credential_id: Optional[str] = Field(None, max_length=100)

class CertificationCreate(CertificationBase):
    pass

class CertificationResponse(CertificationBase):
    id: int
    employee_id: int

    class Config:
        from_attributes = True
