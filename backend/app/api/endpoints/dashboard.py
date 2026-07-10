from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
import datetime
from typing import Dict, Any, List

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker

router = APIRouter()

# Permissions
admin_mgr_hr_or_rm = RoleChecker(["Admin", "Manager", "Resource Manager", "HR"])

@router.get("/summary", response_model=Dict[str, Any])
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Get high-level organizational resource utilization metrics.
    """
    total_employees = db.query(models.Employee).filter(models.Employee.role == "Employee").count()
    if total_employees == 0:
        return {
            "total_employees": 0,
            "utilization_rate": 0.0,
            "status_counts": {},
            "active_projects_count": 0
        }

    # Count by availability status
    status_counts = db.query(
        models.Employee.availability_status, 
        func.count(models.Employee.id)
    ).filter(models.Employee.role == "Employee").group_by(models.Employee.availability_status).all()
    
    status_dict = {status: count for status, count in status_counts}
    
    # Calculate exact average allocation percentage based on active assignments
    today = datetime.date.today()
    active_allocations = db.query(
        models.ProjectAssignment.employee_id,
        func.sum(models.ProjectAssignment.allocation_percentage).label("total_alloc")
    ).filter(
        models.ProjectAssignment.status == "Approved",
        models.ProjectAssignment.start_date <= today,
        models.ProjectAssignment.end_date >= today
    ).group_by(models.ProjectAssignment.employee_id).all()
    
    allocation_sum = sum([min(alloc.total_alloc, 100) for alloc in active_allocations])
    avg_utilization = round(allocation_sum / total_employees, 1)

    active_projects = db.query(models.Project).filter(models.Project.status == "Active").count()
    bench_count = status_dict.get("Available", 0)

    return {
        "total_employees": total_employees,
        "utilization_rate": avg_utilization,
        "status_counts": {
            "Available": status_dict.get("Available", 0),
            "Partially Allocated": status_dict.get("Partially Allocated", 0),
            "Fully Allocated": status_dict.get("Fully Allocated", 0),
            "On Leave": status_dict.get("On Leave", 0),
        },
        "bench_count": bench_count,
        "bench_ratio": round((bench_count / total_employees) * 100, 1) if total_employees > 0 else 0,
        "active_projects_count": active_projects
    }

@router.get("/bench", response_model=List[Dict[str, Any]])
def get_bench_resources(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    List all employees currently on the bench (Available status).
    """
    bench_employees = db.query(models.Employee).filter(
        models.Employee.role == "Employee",
        models.Employee.availability_status == "Available"
    ).all()
    
    results = []
    for emp in bench_employees:
        # Get primary skills
        primary_skills = [es.skill.name for es in sorted(emp.skills, key=lambda x: x.experience_years, reverse=True)[:3]]
        
        results.append({
            "employee_id": emp.id,
            "first_name": emp.first_name,
            "last_name": emp.last_name,
            "email": emp.email,
            "experience_years": emp.experience_years,
            "bench_date": emp.bench_date,
            "department_name": emp.department.name if emp.department else "N/A",
            "skills": primary_skills
        })
    return results

@router.get("/skills-distribution", response_model=List[Dict[str, Any]])
def get_skills_distribution(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Get headcount of employees grouped by technical skills.
    """
    skills_count = db.query(
        models.Skill.name,
        models.Skill.category,
        func.count(models.EmployeeSkill.employee_id).label("count")
    ).join(
        models.EmployeeSkill, models.Skill.id == models.EmployeeSkill.skill_id
    ).group_by(models.Skill.name, models.Skill.category).order_by(func.count(models.EmployeeSkill.employee_id).desc()).all()
    
    return [
        {"skill_name": name, "category": category, "employee_count": count} 
        for name, category, count in skills_count
    ]

@router.get("/departments-utilization", response_model=List[Dict[str, Any]])
def get_departments_utilization(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Get headcount and utilization metrics grouped by department.
    """
    depts = db.query(models.Department).all()
    results = []
    today = datetime.date.today()
    
    for dept in depts:
        employees = db.query(models.Employee).filter(
            models.Employee.role == "Employee",
            models.Employee.department_id == dept.id
        ).all()
        
        headcount = len(employees)
        if headcount == 0:
            results.append({
                "department_id": dept.id,
                "department_name": dept.name,
                "department_code": dept.code,
                "headcount": 0,
                "utilization_rate": 0.0
            })
            continue
            
        # Sum current active allocations for these employees
        allocated_sum = 0
        for emp in employees:
            allocs = db.query(models.ProjectAssignment).filter(
                models.ProjectAssignment.employee_id == emp.id,
                models.ProjectAssignment.status == "Approved",
                models.ProjectAssignment.start_date <= today,
                models.ProjectAssignment.end_date >= today
            ).all()
            allocated_sum += min(sum([a.allocation_percentage for a in allocs]), 100)
            
        dept_util = round(allocated_sum / headcount, 1)
        results.append({
            "department_id": dept.id,
            "department_name": dept.name,
            "department_code": dept.code,
            "headcount": headcount,
            "utilization_rate": dept_util
        })
        
    return results

@router.get("/hiring-needs", response_model=Dict[str, Any])
def get_hiring_needs_and_gaps(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Supply vs Demand Gaps.
    Analyzes project requirements (demand) vs. active employee skills (supply) 
    to highlight critical skill deficits.
    """
    # 1. Calculate Demand: Frequency of required skills in proposed/active projects
    requirements = db.query(
        models.Skill.name,
        func.count(models.ProjectRequirement.id).label("demand_count")
    ).join(
        models.ProjectRequirement, models.Skill.id == models.ProjectRequirement.skill_id
    ).join(
        models.Project, models.ProjectRequirement.project_id == models.Project.id
    ).filter(
        models.Project.status.in_(["Proposed", "Active"])
    ).group_by(models.Skill.name).all()
    
    demand = {name: count for name, count in requirements}
    
    # 2. Calculate Supply: How many employees have these skills
    skills_supply = db.query(
        models.Skill.name,
        func.count(models.EmployeeSkill.employee_id).label("supply_count")
    ).join(
        models.EmployeeSkill, models.Skill.id == models.EmployeeSkill.skill_id
    ).group_by(models.Skill.name).all()
    
    supply = {name: count for name, count in skills_supply}
    
    # Compare
    heatmaps = []
    hiring_needs = []
    
    all_skills = set(list(demand.keys()) + list(supply.keys()))
    for sk in all_skills:
        dem_c = demand.get(sk, 0)
        sup_c = supply.get(sk, 0)
        gap = dem_c - sup_c
        
        heatmaps.append({
            "skill": sk,
            "demand": dem_c,
            "supply": sup_c,
            "gap": gap
        })
        
        # If demand exceeds supply, it indicates a training or hiring need
        if gap > 0:
            hiring_needs.append({
                "skill": sk,
                "urgency": "Critical" if gap >= 3 else "Medium" if gap >= 1 else "Low",
                "deficit": gap,
                "project_demand": dem_c,
                "available_resources": sup_c
            })
            
    # Sort hiring needs by deficit descending
    hiring_needs.sort(key=lambda x: x["deficit"], reverse=True)
    heatmaps.sort(key=lambda x: x["demand"], reverse=True)
    
    return {
        "hiring_needs": hiring_needs,
        "skill_gap_heatmap": heatmaps
    }

@router.get("/predictions", response_model=Dict[str, Any])
def get_utilization_predictions(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_hr_or_rm)
):
    """
    Predictive Analytics: Forecasts the number of bench resources in 30, 60, and 90 days.
    Calculates based on scheduled project releases (assignment end dates).
    """
    today = datetime.date.today()
    total_employees = db.query(models.Employee).filter(models.Employee.role == "Employee").count()
    
    if total_employees == 0:
        return {"current_bench": 0, "predicted_30_days": 0, "predicted_60_days": 0, "predicted_90_days": 0}
        
    # Get current bench count
    current_bench = db.query(models.Employee).filter(
        models.Employee.role == "Employee",
        models.Employee.availability_status == "Available"
    ).count()
    
    # Forecast loops
    predicted_counts = {}
    
    for offset in [30, 60, 90]:
        future_date = today + datetime.timedelta(days=offset)
        bench_forecast = 0
        
        employees = db.query(models.Employee).filter(models.Employee.role == "Employee").all()
        for emp in employees:
            # Check if this employee will have any active assignments on future_date
            active_future_allocations = db.query(models.ProjectAssignment).filter(
                models.ProjectAssignment.employee_id == emp.id,
                models.ProjectAssignment.status == "Approved",
                models.ProjectAssignment.start_date <= future_date,
                models.ProjectAssignment.end_date >= future_date
            ).all()
            
            # If no assignments are scheduled for this date, they are predicted to be on the bench
            total_future_alloc = sum([a.allocation_percentage for a in active_future_allocations])
            if total_future_alloc == 0:
                bench_forecast += 1
                
        predicted_counts[f"predicted_{offset}_days"] = bench_forecast
        
    return {
        "current_bench": current_bench,
        "predicted_30_days": predicted_counts["predicted_30_days"],
        "predicted_60_days": predicted_counts["predicted_60_days"],
        "predicted_90_days": predicted_counts["predicted_90_days"],
        "total_workforce": total_employees
    }
