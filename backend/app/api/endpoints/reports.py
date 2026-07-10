from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import datetime
from typing import List, Dict, Any

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker

router = APIRouter()

# Permissions
admin_mgr_hr_or_rm = RoleChecker(["Admin", "Manager", "Resource Manager", "HR"])

@router.get("/allocations", response_model=List[Dict[str, Any]])
def get_project_allocation_report(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Report showing all projects and their active resource assignments.
    """
    projects = db.query(models.Project).all()
    results = []
    
    for proj in projects:
        assignments = []
        for assign in proj.assignments:
            assignments.append({
                "assignment_id": assign.id,
                "employee_id": assign.employee.id,
                "first_name": assign.employee.first_name,
                "last_name": assign.employee.last_name,
                "email": assign.employee.email,
                "role": assign.assigned_role,
                "allocation_percentage": assign.allocation_percentage,
                "start_date": assign.start_date,
                "end_date": assign.end_date,
                "status": assign.status
            })
            
        results.append({
            "project_id": proj.id,
            "project_name": proj.name,
            "client_name": proj.client_name,
            "status": proj.status,
            "priority": proj.priority,
            "start_date": proj.start_date,
            "end_date": proj.end_date,
            "budget": proj.budget,
            "assignments": assignments
        })
        
    return results

@router.get("/skills-matrix", response_model=List[Dict[str, Any]])
def get_skills_matrix_report(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Pivot report showing all employees and their proficiency levels for all skills.
    """
    employees = db.query(models.Employee).filter(models.Employee.role == "Employee").all()
    skills = db.query(models.Skill).all()
    
    matrix = []
    for emp in employees:
        emp_skills = {es.skill_id: es.proficiency_level for es in emp.skills}
        
        skills_profile = {}
        for sk in skills:
            skills_profile[sk.name] = emp_skills.get(sk.id, "N/A")
            
        matrix.append({
            "employee_id": emp.id,
            "employee_name": f"{emp.first_name} {emp.last_name}",
            "email": emp.email,
            "department": emp.department.name if emp.department else "N/A",
            "experience_years": emp.experience_years,
            "skills": skills_profile
        })
        
    return matrix

@router.get("/bench-report", response_model=List[Dict[str, Any]])
def get_bench_report(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Bench resources list with aging metrics (days spent idle).
    """
    bench_employees = db.query(models.Employee).filter(
        models.Employee.role == "Employee",
        models.Employee.availability_status == "Available"
    ).all()
    
    today = datetime.date.today()
    results = []
    
    for emp in bench_employees:
        days_on_bench = 0
        if emp.bench_date:
            days_on_bench = (today - emp.bench_date).days
            
        skills_str = ", ".join([f"{es.skill.name} ({es.proficiency_level})" for es in emp.skills])
        
        results.append({
            "employee_id": emp.id,
            "employee_name": f"{emp.first_name} {emp.last_name}",
            "email": emp.email,
            "department": emp.department.name if emp.department else "N/A",
            "experience_years": emp.experience_years,
            "bench_start_date": emp.bench_date,
            "days_on_bench": max(days_on_bench, 0),
            "skills": skills_str or "None listed"
        })
        
    # Sort by longest days on bench first
    results.sort(key=lambda x: x["days_on_bench"], reverse=True)
    return results

@router.get("/training-recommendations", response_model=List[Dict[str, Any]])
def get_training_recommendations_report(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Report on suggested training programs and employee status progression.
    """
    recs = db.query(models.TrainingRecommendation).all()
    results = []
    
    for r in recs:
        results.append({
            "recommendation_id": r.id,
            "employee_id": r.employee.id,
            "employee_name": f"{r.employee.first_name} {r.employee.last_name}",
            "email": r.employee.email,
            "department": r.employee.department.name if r.employee.department else "N/A",
            "skill_needed": r.skill.name,
            "course_name": r.course_name,
            "suggested_provider": r.suggested_provider,
            "source": r.recommendation_source,
            "status": r.status,
            "assigned_date": r.created_at
        })
        
    return results
