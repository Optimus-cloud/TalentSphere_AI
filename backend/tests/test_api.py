import pytest

def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_login_success(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "Password@123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["role"] == "Employee"

def test_login_failure(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "WrongPassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_get_me(client):
    # Log in
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Get profile
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "emp@test.com"
    assert data["role"] == "Employee"
    assert data["first_name"] == "Employee"

def test_rbac_create_employee_forbidden(client):
    # Log in as normal employee
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Attempt to create employee (should fail with 403)
    response = client.post(
        "/api/v1/employees/",
        json={
            "email": "new_emp@test.com",
            "password": "Password@123",
            "first_name": "New",
            "last_name": "User",
            "role": "Employee",
            "experience_years": 1.0
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
    assert "Access forbidden" in response.json()["detail"]

def test_rbac_create_employee_success(client):
    # Log in as admin
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Attempt to create employee (should succeed)
    response = client.post(
        "/api/v1/employees/",
        json={
            "email": "new_emp@test.com",
            "password": "Password@123",
            "first_name": "New",
            "last_name": "User",
            "role": "Employee",
            "experience_years": 1.0
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new_emp@test.com"
    assert data["first_name"] == "New"

def test_create_department(client):
    # Log in as admin
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Create dept
    response = client.post(
        "/api/v1/departments/",
        json={
            "name": "Quality Assurance",
            "code": "QA",
            "cost_center": "CC-999"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Quality Assurance"
    assert data["code"] == "QA"

def test_create_project_and_matching(client):
    # Log in as admin
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # 1. Create a dept first
    client.post(
        "/api/v1/departments/",
        json={"name": "Engineering Team", "code": "ENGT", "cost_center": "CC-ENGT"},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # 2. Create Project
    response = client.post(
        "/api/v1/projects/",
        json={
            "name": "Backend Scaling Project",
            "client_name": "Retailer Co",
            "budget": 200000.0,
            "start_date": "2026-08-01",
            "end_date": "2026-12-31",
            "priority": "High",
            "status": "Proposed",
            "team_size_target": 2,
            "description": "A python backend service needing scale."
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    proj_id = response.json()["id"]
    
    # 3. Call matching engine recommendations for this project
    match_response = client.get(
        f"/api/v1/matching/recommend?project_id={proj_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert match_response.status_code == 200
    results = match_response.json()
    assert isinstance(results, list)
    if len(results) > 0:
        assert "match_score" in results[0]
        assert "email" in results[0]
        assert "recommended_courses" in results[0]

def test_resume_parser_mock(client):
    # Log in as normal employee
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Upload mock resume text
    resume_text = (
        "Johnathan Doe\n"
        "Email: john.doe@ust.com\n"
        "Phone: 999-888-7777\n"
        "I have 6 years of experience in software development.\n"
        "Specialized in Python and Docker and Cloud."
    )
    
    response = client.post(
        "/api/v1/matching/parse-resume",
        files={"file": ("resume.txt", resume_text, "text/plain")},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "john.doe@ust.com"
    assert data["experience_years"] == 6.0
    assert "matched_skills" in data

def test_semantic_search(client):
    # Log in
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "emp@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Call semantic search
    response = client.get(
        "/api/v1/matching/search?q=Python+developer+with+Docker+experience",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if len(data) > 0:
        assert "search_score" in data[0]
        assert "employee_id" in data[0]

def test_dashboard_endpoints(client):
    # Log in as admin
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # 1. Summary
    resp = client.get("/api/v1/dashboard/summary", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert "utilization_rate" in resp.json()
    
    # 2. Bench
    resp = client.get("/api/v1/dashboard/bench", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    
    # 3. Predictions
    resp = client.get("/api/v1/dashboard/predictions", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert "predicted_30_days" in resp.json()

def test_reporting_endpoints(client):
    # Log in as admin
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "Password@123"}
    )
    token = login_response.json()["access_token"]
    
    # Allocations Report
    resp = client.get("/api/v1/reports/allocations", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    
    # Skills Matrix Report
    resp = client.get("/api/v1/reports/skills-matrix", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
