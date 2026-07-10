import os
import sys
import datetime
from sqlalchemy.orm import Session

# Add current directory to path to allow running the script directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.db.session import engine, SessionLocal, Base
from app.db import models
from app.core.security import get_password_hash

def seed_db():
    print("Dropping existing tables...")
    Base.metadata.drop_all(bind=engine)

    print("Recreating database tables...")
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        print("Inserting Departments...")
        depts = [
            models.Department(name="Software Engineering", code="ENG", cost_center="CC-101"),
            models.Department(name="Data & AI", code="DAI", cost_center="CC-102"),
            models.Department(name="Cloud & DevOps", code="CLD", cost_center="CC-103"),
            models.Department(name="Product & PMO", code="PMO", cost_center="CC-104"),
            models.Department(name="Human Resources", code="HRD", cost_center="CC-105")
        ]
        db.add_all(depts)
        db.commit()
        for d in depts:
            db.refresh(d)
        
        dept_map = {d.code: d.id for d in depts}

        print("Inserting Skills...")
        skills_data = [
            # Backend
            ("Python", "Backend", "Core programming language for backend and AI/ML."),
            ("FastAPI", "Backend", "Modern, fast (high-performance) web framework for building APIs."),
            ("Java", "Backend", "Object-oriented language for enterprise applications."),
            ("Go", "Backend", "Google-designed compiled programming language for microservices."),
            ("Node.js", "Backend", "JavaScript runtime built on Chrome's V8 engine."),
            # Frontend
            ("JavaScript", "Frontend", "Scripting language for web pages."),
            ("TypeScript", "Frontend", "Strict syntactical superset of JavaScript adding static typing."),
            ("React", "Frontend", "A JavaScript library for building user interfaces."),
            ("Angular", "Frontend", "A component-based framework for building scalable web applications."),
            ("HTML/CSS", "Frontend", "Markup and styling for web development."),
            # Database
            ("PostgreSQL", "Database", "Powerful, open-source object-relational database system."),
            ("Redis", "Database", "In-memory data structure store used as a database, cache, and message broker."),
            # Cloud & DevOps
            ("Docker", "Cloud", "Platform for containerizing applications."),
            ("Kubernetes", "Cloud", "Container orchestration system for automating application deployment."),
            ("AWS", "Cloud", "Amazon Web Services cloud platform."),
            ("Terraform", "Cloud", "Infrastructure as Code tool for building and versioning infrastructure."),
            # AI / ML
            ("PyTorch", "AI/ML", "Open-source machine learning library based on the Torch library."),
            ("Pandas", "AI/ML", "Fast, powerful, flexible and easy to use open-source data analysis tool."),
            ("Scikit-learn", "AI/ML", "Machine learning library for the Python programming language."),
            ("Sentence Transformers", "AI/ML", "Python framework for state-of-the-art sentence, text and image embeddings."),
            # PM / Agile
            ("Project Management", "PM/Agile", "Planning, organizing, and managing resources to complete project goals."),
            ("Agile/Scrum", "PM/Agile", "Iterative approach to software delivery and project management.")
        ]
        
        skills = [models.Skill(name=n, category=c, description=d) for n, c, d in skills_data]
        db.add_all(skills)
        db.commit()
        for s in skills:
            db.refresh(s)
            
        skill_map = {s.name: s.id for s in skills}

        print("Inserting Employees...")
        # Password for all: Password@123
        hashed_pwd = get_password_hash("Password@123")
        
        # Admins, HR, Resource Managers
        admin = models.Employee(
            email="admin@talentsphere.ai", password_hash=hashed_pwd, first_name="John", last_name="Doe",
            role="Admin", experience_years=12.0, availability_status="Available", department_id=dept_map["ENG"]
        )
        hr = models.Employee(
            email="hr@talentsphere.ai", password_hash=hashed_pwd, first_name="Jane", last_name="Smith",
            role="HR", experience_years=8.0, availability_status="Available", department_id=dept_map["HRD"]
        )
        rm = models.Employee(
            email="rm@talentsphere.ai", password_hash=hashed_pwd, first_name="Robert", last_name="Manager",
            role="Resource Manager", experience_years=15.0, availability_status="Available", department_id=dept_map["PMO"]
        )
        db.add_all([admin, hr, rm])
        db.commit()
        
        # Managers
        mgr1 = models.Employee(
            email="manager1@talentsphere.ai", password_hash=hashed_pwd, first_name="Alice", last_name="Johnson",
            role="Manager", experience_years=10.0, availability_status="Available", department_id=dept_map["ENG"]
        )
        mgr2 = models.Employee(
            email="manager2@talentsphere.ai", password_hash=hashed_pwd, first_name="David", last_name="Lee",
            role="Manager", experience_years=11.0, availability_status="Available", department_id=dept_map["DAI"]
        )
        db.add_all([mgr1, mgr2])
        db.commit()
        db.refresh(mgr1)
        db.refresh(mgr2)
        
        # Add to managers table
        manager_profiles = [
            models.Manager(employee_id=mgr1.id, department_id=dept_map["ENG"]),
            models.Manager(employee_id=mgr2.id, department_id=dept_map["DAI"])
        ]
        db.add_all(manager_profiles)
        db.commit()
        for mp in manager_profiles:
            db.refresh(mp)
            
        mgr_profile_map = {mp.employee_id: mp.id for mp in manager_profiles}

        # Engineers/Developers
        employees_data = [
            # (email, first, last, role, exp, availability, bench_date_offset, dept_code, manager_employee_id)
            ("emp1@talentsphere.ai", "Sarah", "Connor", "Employee", 6.5, "Fully Allocated", None, "ENG", mgr1.id),
            ("emp2@talentsphere.ai", "James", "Kemp", "Employee", 4.0, "Available", 0, "ENG", mgr1.id),  # on bench today
            ("emp3@talentsphere.ai", "Michael", "Vance", "Employee", 3.0, "Available", -10, "ENG", mgr1.id), # on bench for 10 days
            ("emp4@talentsphere.ai", "Emma", "Watson", "Employee", 2.0, "Partially Allocated", None, "ENG", mgr1.id),
            ("emp5@talentsphere.ai", "Daniel", "Craig", "Employee", 7.0, "Fully Allocated", None, "DAI", mgr2.id),
            ("emp6@talentsphere.ai", "Jessica", "Alba", "Employee", 5.5, "Available", -5, "DAI", mgr2.id), # on bench for 5 days
            ("emp7@talentsphere.ai", "Chris", "Evans", "Employee", 4.5, "Available", 0, "CLD", mgr1.id), # on bench today
            ("emp8@talentsphere.ai", "Scarlett", "Johansson", "Employee", 8.0, "Fully Allocated", None, "CLD", mgr1.id),
            ("emp9@talentsphere.ai", "Tom", "Holland", "Employee", 1.5, "Available", -30, "ENG", mgr1.id), # on bench for 30 days
            ("emp10@talentsphere.ai", "Zendaya", "Coleman", "Employee", 3.5, "Partially Allocated", None, "DAI", mgr2.id),
            ("emp11@talentsphere.ai", "Robert", "Downey", "Employee", 14.0, "Fully Allocated", None, "ENG", mgr1.id)
        ]
        
        employees = []
        for email, first, last, role, exp, avail, bench_offset, dept_code, mgr_emp_id in employees_data:
            b_date = None
            if bench_offset is not None:
                b_date = datetime.date.today() + datetime.timedelta(days=bench_offset)
                
            emp = models.Employee(
                email=email, password_hash=hashed_pwd, first_name=first, last_name=last,
                role=role, experience_years=exp, availability_status=avail, bench_date=b_date,
                department_id=dept_map[dept_code], manager_id=mgr_emp_id
            )
            employees.append(emp)
            
        db.add_all(employees)
        db.commit()
        for e in employees:
            db.refresh(e)
            
        emp_map = {e.email: e.id for e in employees}

        print("Inserting Employee Skills mappings...")
        emp_skills_data = {
            "emp1@talentsphere.ai": [("Python", "Expert", 5.0), ("FastAPI", "Expert", 3.0), ("PostgreSQL", "Intermediate", 4.0), ("Docker", "Intermediate", 2.0)],
            "emp2@talentsphere.ai": [("TypeScript", "Expert", 3.5), ("React", "Expert", 3.5), ("HTML/CSS", "Master", 4.0), ("JavaScript", "Expert", 4.0)],
            "emp3@talentsphere.ai": [("Java", "Intermediate", 2.5), ("PostgreSQL", "Intermediate", 2.0), ("Docker", "Beginner", 1.0)],
            "emp4@talentsphere.ai": [("Python", "Intermediate", 1.5), ("React", "Intermediate", 1.0), ("JavaScript", "Intermediate", 1.5)],
            "emp5@talentsphere.ai": [("Python", "Master", 6.0), ("Pandas", "Expert", 4.5), ("Scikit-learn", "Expert", 4.0), ("PyTorch", "Intermediate", 2.0), ("PostgreSQL", "Intermediate", 3.0)],
            "emp6@talentsphere.ai": [("Python", "Expert", 5.0), ("Sentence Transformers", "Intermediate", 1.5), ("Pandas", "Expert", 4.0), ("Scikit-learn", "Intermediate", 3.0)],
            "emp7@talentsphere.ai": [("Docker", "Expert", 4.0), ("Kubernetes", "Intermediate", 2.5), ("AWS", "Intermediate", 3.0), ("Terraform", "Intermediate", 2.0)],
            "emp8@talentsphere.ai": [("AWS", "Expert", 6.0), ("Terraform", "Expert", 5.0), ("Kubernetes", "Expert", 4.0), ("Docker", "Expert", 5.0), ("Go", "Intermediate", 2.0)],
            "emp9@talentsphere.ai": [("HTML/CSS", "Intermediate", 1.5), ("JavaScript", "Intermediate", 1.5), ("TypeScript", "Beginner", 0.5)],
            "emp10@talentsphere.ai": [("Python", "Intermediate", 3.0), ("Pandas", "Intermediate", 2.5), ("PostgreSQL", "Intermediate", 2.0)],
            "emp11@talentsphere.ai": [("Java", "Master", 12.0), ("Project Management", "Expert", 8.0), ("Agile/Scrum", "Master", 10.0), ("PostgreSQL", "Expert", 8.0)]
        }
        
        emp_skills_list = []
        for email, sks in emp_skills_data.items():
            emp_id = emp_map[email]
            for sk_name, prof, exp in sks:
                es = models.EmployeeSkill(
                    employee_id=emp_id, skill_id=skill_map[sk_name],
                    proficiency_level=prof, experience_years=exp
                )
                emp_skills_list.append(es)
        db.add_all(emp_skills_list)
        db.commit()

        print("Inserting Certifications...")
        certifications_data = [
            ("emp1@talentsphere.ai", "AWS Certified Developer - Associate", "Amazon Web Services", 2024, 5, 12),
            ("emp5@talentsphere.ai", "TensorFlow Developer Certificate", "Google", 2025, 2, 28),
            ("emp7@talentsphere.ai", "Certified Kubernetes Administrator (CKA)", "The Linux Foundation", 2024, 9, 15),
            ("emp8@talentsphere.ai", "AWS Certified Solutions Architect - Professional", "Amazon Web Services", 2023, 11, 20),
            ("emp11@talentsphere.ai", "Project Management Professional (PMP)", "Project Management Institute", 2022, 6, 30)
        ]
        
        certs = []
        for email, name, org, y, m, d in certifications_data:
            issue = datetime.date(y, m, d)
            expiry = datetime.date(y + 3, m, d)  # valid for 3 years
            c = models.Certification(
                employee_id=emp_map[email], name=name, issuing_organization=org,
                issue_date=issue, expiry_date=expiry, credential_id=f"CERT-{org.upper()[:3]}-{y}{m:02d}{d:02d}"
            )
            certs.append(c)
        db.add_all(certs)
        db.commit()

        print("Inserting Projects...")
        proj_data = [
            # (name, client, budget, start_offset, end_offset, priority, status, size, desc, mgr_emp_id)
            ("AI Customer Assistant", "Internal Innovation", 150000.0, -30, 90, "High", "Active", 4, "Deploying LLM agents for customer service automation.", mgr2.id),
            ("Cloud Migration", "Major Healthcare Client", 450000.0, -10, 180, "Critical", "Active", 5, "Migrating legacy monolithic workloads to AWS using microservices.", mgr1.id),
            ("Web Dashboard Redesign", "Retail Giant", 850000.0, 15, 120, "Medium", "Proposed", 3, "Upgrading UI/UX using React, TypeScript, and modern design standards.", mgr1.id),
            ("Enterprise Data Lake", "Finance Firm", 600000.0, -60, -5, "High", "Completed", 6, "Building a secure transactional database lake on AWS using PySpark and Postgres.", mgr2.id),
            ("Microservices Platform Build", "Logistics Co", 350000.0, 30, 240, "High", "Proposed", 4, "Structuring Go/FastAPI APIs and Kubernetes pipeline.", mgr1.id)
        ]
        
        projects = []
        for name, client, budget, start_off, end_off, priority, status, size, desc, mgr_id in proj_data:
            s_date = datetime.date.today() + datetime.timedelta(days=start_off)
            e_date = datetime.date.today() + datetime.timedelta(days=end_off)
            p = models.Project(
                name=name, client_name=client, budget=budget, start_date=s_date, end_date=e_date,
                priority=priority, status=status, team_size_target=size, description=desc,
                manager_id=mgr_profile_map[mgr_id]
            )
            projects.append(p)
        db.add_all(projects)
        db.commit()
        for p in projects:
            db.refresh(p)
            
        proj_map = {p.name: p.id for p in projects}

        print("Inserting Project Requirements (Desired Skills)...")
        # mapping of projects and requirements
        reqs_data = {
            "AI Customer Assistant": [
                ("Python", "Expert", 3.0, 3.0),
                ("Sentence Transformers", "Intermediate", 1.0, 2.0),
                ("Scikit-learn", "Intermediate", 2.0, 1.5),
                ("PostgreSQL", "Intermediate", 2.0, 1.0)
            ],
            "Cloud Migration": [
                ("AWS", "Expert", 4.0, 3.0),
                ("Terraform", "Expert", 3.0, 2.5),
                ("Docker", "Expert", 3.0, 2.0),
                ("Kubernetes", "Intermediate", 2.0, 1.5)
            ],
            "Web Dashboard Redesign": [
                ("React", "Expert", 3.0, 3.0),
                ("TypeScript", "Intermediate", 2.0, 2.5),
                ("HTML/CSS", "Expert", 3.0, 2.0)
            ],
            "Microservices Platform Build": [
                ("Go", "Intermediate", 2.0, 2.5),
                ("FastAPI", "Intermediate", 2.0, 2.0),
                ("Kubernetes", "Intermediate", 2.0, 2.0),
                ("Docker", "Expert", 3.0, 1.5)
            ]
        }
        
        reqs = []
        for p_name, sks in reqs_data.items():
            p_id = proj_map[p_name]
            for sk_name, prof, exp, wt in sks:
                pr = models.ProjectRequirement(
                    project_id=p_id, skill_id=skill_map[sk_name],
                    min_proficiency=prof, min_experience_years=exp, weight=wt
                )
                reqs.append(pr)
        db.add_all(reqs)
        db.commit()

        print("Inserting Project Assignments...")
        # E.g. sarah and daniel are active.
        assignments_data = [
            ("AI Customer Assistant", "emp1@talentsphere.ai", "Lead AI Engineer", -30, 90, 100, "Approved"),
            ("AI Customer Assistant", "emp5@talentsphere.ai", "NLP Research Engineer", -30, 90, 100, "Approved"),
            ("Cloud Migration", "emp8@talentsphere.ai", "Solutions Architect", -10, 180, 100, "Approved"),
            ("Cloud Migration", "emp4@talentsphere.ai", "Cloud Engineer Junior", -10, 180, 50, "Approved"),
            ("Web Dashboard Redesign", "emp10@talentsphere.ai", "UI Support Developer", 15, 120, 50, "Requested")
        ]
        
        assigns = []
        for p_name, email, role, start_off, end_off, alloc, status in assignments_data:
            s_date = datetime.date.today() + datetime.timedelta(days=start_off)
            e_date = datetime.date.today() + datetime.timedelta(days=end_off)
            a = models.ProjectAssignment(
                project_id=proj_map[p_name], employee_id=emp_map[email],
                assigned_role=role, start_date=s_date, end_date=e_date,
                allocation_percentage=alloc, status=status
            )
            assigns.append(a)
        db.add_all(assigns)
        db.commit()

        print("Inserting Training Recommendations...")
        recs = [
            models.TrainingRecommendation(
                employee_id=emp_map["emp3@talentsphere.ai"], skill_id=skill_map["Docker"],
                recommendation_source="AI Matching Engine", course_name="Docker and Kubernetes: The Complete Guide",
                suggested_provider="Udemy", status="Recommended"
            ),
            models.TrainingRecommendation(
                employee_id=emp_map["emp6@talentsphere.ai"], skill_id=skill_map["Sentence Transformers"],
                recommendation_source="AI Matching Engine", course_name="Advanced NLP with Sentence Embeddings",
                suggested_provider="Coursera", status="In Progress"
            )
        ]
        db.add_all(recs)
        db.commit()

        print("Inserting Audit Logs...")
        logs = [
            models.AuditLog(user_id=emp_map["emp1@talentsphere.ai"], action="LOGGED_IN", ip_address="192.168.1.100", details="Successful login from web app"),
            models.AuditLog(user_id=rm.id, action="PROJECT_ASSIGNMENT_CREATE", ip_address="192.168.1.10", details="Assigned Solutions Architect to Cloud Migration Project")
        ]
        db.add_all(logs)
        db.commit()

        print("Inserting Notifications...")
        notifs = [
            models.Notification(user_id=emp_map["emp3@talentsphere.ai"], title="Training Assigned", message="You have a new AI training recommendation for Docker.", type="info"),
            models.Notification(user_id=emp_map["emp8@talentsphere.ai"], title="Project Assignment", message="You have been allocated to the Cloud Migration Project.", type="allocation")
        ]
        db.add_all(notifs)
        db.commit()

        print("Database seeded successfully with enterprise records!")

    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
