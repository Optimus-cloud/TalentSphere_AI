# API Specification Documentation
## Project Name: Enterprise AI Workforce Intelligence Platform

---

## 1. Authentication Headers
All protected API endpoints require an Authorization Header containing a valid JWT Token:
```text
Authorization: Bearer <JWT_ACCESS_TOKEN>
```

---

## 2. API Endpoints Catalog

### 2.1 Authentication Router (`/api/v1/auth`)

#### `POST /login`
- **Request Body:**
  ```json
  {
    "email": "admin@talentsphere.ai",
    "password": "Password@123"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "role": "Admin"
  }
  ```

#### `GET /me`
- **Headers:** Authorization Bearer required.
- **Response (200 OK):**
  ```json
  {
    "id": 1,
    "email": "admin@talentsphere.ai",
    "first_name": "John",
    "last_name": "Doe",
    "role": "Admin",
    "experience_years": 12.0,
    "availability_status": "Available"
  }
  ```

### 2.2 Employees Router (`/api/v1/employees`)

#### `GET /`
- **Query Filters:** `department_id`, `availability_status`, `role`.
- **Response (200 OK):** List of Employee details.

#### `POST /`
- **Role Guards:** Admin, HR.
- **Request Body:** `EmployeeCreate` schema.
- **Response (201 Created):** Created Employee details.

#### `POST /{id}/skills`
- **Role Guards:** Admin, HR, Manager, or Employee modifying self.
- **Request Body:**
  ```json
  {
    "skill_id": 1,
    "proficiency_level": "Expert",
    "experience_years": 3.5
  }
  ```
- **Response (200 OK):** Updated Employee skill profile.

#### `GET /skills/catalog`
- **Response (200 OK):** List of all Skills registered in database.

### 2.3 Projects Router (`/api/v1/projects`)

#### `POST /`
- **Role Guards:** Admin, Manager, Resource Manager.
- **Request Body:** `ProjectCreate` schema (with optional nested skill requirements list).
- **Response (211 Created):** Created Project details.

#### `POST /{id}/assignments`
- **Role Guards:** Admin, Resource Manager.
- **Request Body:**
  ```json
  {
    "project_id": 1,
    "employee_id": 3,
    "assigned_role": "Lead Architect",
    "start_date": "2026-08-01",
    "end_date": "2026-12-31",
    "allocation_percentage": 100
  }
  ```
- **Response (200 OK):** Created Assignment records. Also recalculates employee availability and sends notification alerts.

### 2.4 AI Matching Router (`/api/v1/matching`)

#### `GET /recommend`
- **Role Guards:** Admin, Manager, Resource Manager.
- **Query Params:** `project_id` (INT)
- **Response (200 OK):** List of ranked candidates with match scores (0-100), reasons, detected skill gaps, and course recommendations.

#### `POST /parse-resume`
- **Body Form-Data:** `file` (Binary stream PDF/docx).
- **Response (200 OK):**
  ```json
  {
    "email": "candidate@talentsphere.ai",
    "phone": "123-456-7890",
    "experience_years": 5.0,
    "matched_skills": [
      { "id": 1, "name": "Python", "category": "Backend" }
    ],
    "raw_text_length": 1502
  }
  ```

#### `GET /search`
- **Query Params:** `q` (Natural language search query)
- **Response (200 OK):** Semantic search matches.
