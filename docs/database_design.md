# Database Schema Design
## Project Name: Enterprise AI Workforce Intelligence Platform

---

## 1. Normalization & Relational Design
The database design follows **Third Normal Form (3NF)** rules to eliminate redundancy and maintain integrity:
- **1NF:** All attributes contain atomic values.
- **2NF:** Mapped on primary keys, with partial dependency removed (bridging relationship tables like `employee_skills` represent many-to-many joins cleanly).
- **3NF:** Non-key fields depend solely on the primary key (e.g. employee department metadata is decoupled into the `departments` table).

---

## 2. Table Specifications & Indexes

### 2.1 Employees Table
Holds basic personal details, security credentials, and department keys:
- `id` (INT, Primary Key, Auto-Increment)
- `email` (VARCHAR(100), Unique, INDEX)
- `password_hash` (VARCHAR(255))
- `first_name` (VARCHAR(50))
- `last_name` (VARCHAR(50))
- `role` (VARCHAR(30)) — Admin, HR, Manager, Resource Manager, Employee
- `experience_years` (FLOAT)
- `availability_status` (VARCHAR(30)) — Available, Partially Allocated, Fully Allocated, On Leave
- `bench_date` (DATE, Nullable)
- `resume_url` (VARCHAR(255), Nullable)
- `department_id` (INT, Foreign Key -> `departments.id`)
- `manager_id` (INT, Foreign Key -> `employees.id`, Self-Referential)

### 2.2 Skills Table
Core inventory of organizational skills:
- `id` (INT, Primary Key, Auto-Increment)
- `name` (VARCHAR(100), Unique, INDEX)
- `category` (VARCHAR(50))
- `description` (TEXT, Nullable)

### 2.3 Employee Skills Table (Bridge Table)
Links employees to their skillsets:
- `employee_id` (INT, Primary Key, Foreign Key -> `employees.id` on delete CASCADE)
- `skill_id` (INT, Primary Key, Foreign Key -> `skills.id` on delete CASCADE)
- `proficiency_level` (VARCHAR(20)) — Beginner, Intermediate, Expert, Master
- `experience_years` (FLOAT)

### 2.4 Certifications Table
Employee certification credentials:
- `id` (INT, Primary Key, Auto-Increment)
- `employee_id` (INT, Foreign Key -> `employees.id` on delete CASCADE)
- `name` (VARCHAR(150))
- `issuing_organization` (VARCHAR(100))
- `issue_date` (DATE)
- `expiry_date` (DATE, Nullable)
- `credential_id` (VARCHAR(100), Nullable)

### 2.5 Projects Table
Details client deliverables:
- `id` (INT, Primary Key, Auto-Increment)
- `name` (VARCHAR(100), INDEX)
- `client_name` (VARCHAR(100))
- `budget` (FLOAT)
- `start_date` (DATE)
- `end_date` (DATE)
- `priority` (VARCHAR(20)) — Low, Medium, High, Critical
- `status` (VARCHAR(20)) — Proposed, Active, Completed, On Hold
- `team_size_target` (INT)
- `manager_id` (INT, Foreign Key -> `managers.id` on delete SET NULL)

### 2.6 Project Requirements Table
Skills required for a project:
- `id` (INT, Primary Key, Auto-Increment)
- `project_id` (INT, Foreign Key -> `projects.id` on delete CASCADE)
- `skill_id` (INT, Foreign Key -> `skills.id` on delete CASCADE)
- `min_proficiency` (VARCHAR(20))
- `min_experience_years` (FLOAT)
- `weight` (FLOAT)

### 2.7 Project Assignments Table
Allocates employees to projects:
- `id` (INT, Primary Key, Auto-Increment)
- `project_id` (INT, Foreign Key -> `projects.id` on delete CASCADE)
- `employee_id` (INT, Foreign Key -> `employees.id` on delete CASCADE)
- `assigned_role` (VARCHAR(50))
- `start_date` (DATE)
- `end_date` (DATE)
- `allocation_percentage` (INT)
- `status` (VARCHAR(20)) — Requested, Approved, Released

### 2.8 Training Recommendations Table
L&D recommended paths:
- `id` (INT, Primary Key, Auto-Increment)
- `employee_id` (INT, Foreign Key -> `employees.id` on delete CASCADE)
- `skill_id` (INT, Foreign Key -> `skills.id` on delete CASCADE)
- `course_name` (VARCHAR(150))
- `suggested_provider` (VARCHAR(100))
- `status` (VARCHAR(20)) — Recommended, In Progress, Completed
- `created_at` (DATETIME)
