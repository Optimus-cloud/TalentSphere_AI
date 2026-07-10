import datetime
from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, DateTime, Date, Boolean, Text
)
from sqlalchemy.orm import relationship
from app.db.session import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    code = Column(String(10), nullable=False, unique=True, index=True)
    cost_center = Column(String(20), nullable=False)

    # Relationships
    employees = relationship("Employee", back_populates="department", foreign_keys="[Employee.department_id]")
    managers = relationship("Manager", back_populates="department")


class Manager(Base):
    __tablename__ = "managers"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), unique=True, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    employee = relationship("Employee", back_populates="manager_profile", foreign_keys=[employee_id])
    department = relationship("Department", back_populates="managers")
    managed_projects = relationship("Project", back_populates="project_manager")


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    role = Column(String(30), nullable=False, default="Employee")  # Employee, Manager, Resource Manager, HR, Admin
    
    experience_years = Column(Float, default=0.0)
    availability_status = Column(String(30), default="Available")  # Available, Partially Allocated, Fully Allocated, On Leave
    bench_date = Column(Date, nullable=True)
    resume_url = Column(String(255), nullable=True)
    
    # Foreign Keys
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    manager_id = Column(Integer, ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    
    # Self-referential relationship for reporting manager
    manager = relationship("Employee", remote_side=[id], back_populates="subordinates")
    subordinates = relationship("Employee", back_populates="manager")
    
    # Manager profile if this employee is a manager
    manager_profile = relationship("Manager", back_populates="employee", uselist=False, foreign_keys="[Manager.employee_id]")
    
    skills = relationship("EmployeeSkill", back_populates="employee", cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="employee", cascade="all, delete-orphan")
    assignments = relationship("ProjectAssignment", back_populates="employee", cascade="all, delete-orphan")
    training_recommendations = relationship("TrainingRecommendation", back_populates="employee", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False)  # Frontend, Backend, Cloud, DevOps, Database, AI/ML, PM, QA
    description = Column(Text, nullable=True)

    # Relationships
    employees = relationship("EmployeeSkill", back_populates="skill", cascade="all, delete-orphan")
    project_requirements = relationship("ProjectRequirement", back_populates="skill", cascade="all, delete-orphan")
    training_recommendations = relationship("TrainingRecommendation", back_populates="skill", cascade="all, delete-orphan")


class EmployeeSkill(Base):
    __tablename__ = "employee_skills"

    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), primary_key=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
    proficiency_level = Column(String(20), nullable=False)  # Beginner, Intermediate, Expert, Master
    experience_years = Column(Float, default=0.0)

    # Relationships
    employee = relationship("Employee", back_populates="skills")
    skill = relationship("Skill", back_populates="employees")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    issuing_organization = Column(String(100), nullable=False)
    issue_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=True)
    credential_id = Column(String(100), nullable=True)

    # Relationships
    employee = relationship("Employee", back_populates="certifications")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    client_name = Column(String(100), nullable=False)
    budget = Column(Float, nullable=False, default=0.0)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    priority = Column(String(20), default="Medium")  # Low, Medium, High, Critical
    status = Column(String(20), default="Proposed")  # Proposed, Active, Completed, On Hold
    team_size_target = Column(Integer, default=1)
    description = Column(Text, nullable=True)
    
    # Manager FK
    manager_id = Column(Integer, ForeignKey("managers.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    project_manager = relationship("Manager", back_populates="managed_projects")
    requirements = relationship("ProjectRequirement", back_populates="project", cascade="all, delete-orphan")
    assignments = relationship("ProjectAssignment", back_populates="project", cascade="all, delete-orphan")


class ProjectRequirement(Base):
    __tablename__ = "project_requirements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    min_proficiency = Column(String(20), nullable=False)  # Beginner, Intermediate, Expert, Master
    min_experience_years = Column(Float, default=0.0)
    weight = Column(Float, default=1.0)  # Importance score (e.g. 1.0 to 3.0)

    # Relationships
    project = relationship("Project", back_populates="requirements")
    skill = relationship("Skill", back_populates="project_requirements")


class ProjectAssignment(Base):
    __tablename__ = "project_assignments"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    assigned_role = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    allocation_percentage = Column(Integer, default=100)  # E.g. 50%, 100%
    status = Column(String(20), default="Requested")  # Requested, Approved, Released

    # Relationships
    project = relationship("Project", back_populates="assignments")
    employee = relationship("Employee", back_populates="assignments")


class TrainingRecommendation(Base):
    __tablename__ = "training_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    recommendation_source = Column(String(50), default="AI Matching Engine")  # AI Matching Engine, Manager
    course_name = Column(String(150), nullable=False)
    suggested_provider = Column(String(100), nullable=False)  # Udemy, Coursera, Internal, etc.
    status = Column(String(20), default="Recommended")  # Recommended, In Progress, Completed
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    employee = relationship("Employee", back_populates="training_recommendations")
    skill = relationship("Skill", back_populates="training_recommendations")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(150), nullable=False)
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    details = Column(Text, nullable=True)  # Can store JSON or string info

    # Relationships
    user = relationship("Employee", back_populates="audit_logs")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    type = Column(String(30), default="info")  # info, alert, allocation, warning
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    user = relationship("Employee", back_populates="notifications")
