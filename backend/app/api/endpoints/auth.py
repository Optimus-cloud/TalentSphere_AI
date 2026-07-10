from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.db.session import get_db
from app.db import models
from app.core import security
from app.schemas.token import Token
from app.schemas.employee import EmployeeResponse
from app.api.deps import get_current_user

router = APIRouter()

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: str = "Employee"

@router.post("/register", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def register(register_data: RegisterRequest, db: Session = Depends(get_db)):
    """
    Public registration endpoint. Allows creating custom accounts (Admin, HR, etc.).
    """
    existing_user = db.query(models.Employee).filter(models.Employee.email == register_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An employee with this email already exists."
        )
        
    hashed_password = security.get_password_hash(register_data.password)
    
    db_obj = models.Employee(
        email=register_data.email,
        password_hash=hashed_password,
        first_name=register_data.first_name,
        last_name=register_data.last_name,
        role=register_data.role,
        experience_years=3.0, # Default baseline experience
        availability_status="Available"
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    
    # If the role is Manager, automatically create a manager profile
    if db_obj.role == "Manager":
        manager_profile = models.Manager(employee_id=db_obj.id, department_id=None)
        db.add(manager_profile)
        db.commit()
        
    # Log registration action
    audit = models.AuditLog(
        user_id=db_obj.id,
        action="REGISTERED",
        details="User registered via public signup"
    )
    db.add(audit)
    db.commit()
    
    return db_obj

@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    Login endpoint. Returns JWT token if authentication is successful.
    Also logs the successful/unsuccessful login event to the AuditLogs table.
    """
    user = db.query(models.Employee).filter(models.Employee.email == login_data.email).first()
    if not user or not security.verify_password(login_data.password, user.password_hash):
        # Log failure if user exists
        if user:
            audit = models.AuditLog(
                user_id=user.id,
                action="LOGIN_FAILED",
                details="Invalid password attempt"
            )
            db.add(audit)
            db.commit()
            
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
        
    # Write login success log
    audit = models.AuditLog(
        user_id=user.id,
        action="LOGGED_IN",
        details="Successful login"
    )
    db.add(audit)
    db.commit()
    
    access_token = security.create_access_token(subject=user.id, role=user.role)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

@router.get("/me", response_model=EmployeeResponse)
def get_me(current_user: models.Employee = Depends(get_current_user)):
    """
    Get current logged in user details.
    """
    return current_user
