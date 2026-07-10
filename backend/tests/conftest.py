import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add backend root to PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import Base, get_db
from app.main import app
from app.core.security import get_password_hash
from app.db import models

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """
    Initializes the database schema and seeds a test department, an Admin, 
    and a regular Employee for testing authentication and RBAC.
    """
    # Ensure fresh tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    hashed_pwd = get_password_hash("Password@123")
    
    # Department
    dept = models.Department(name="Test Dept", code="TST", cost_center="CC-TST")
    db.add(dept)
    db.commit()
    db.refresh(dept)
    
    # Admin User
    admin = models.Employee(
        email="admin@test.com", 
        password_hash=hashed_pwd, 
        first_name="Admin", 
        last_name="User",
        role="Admin", 
        experience_years=10.0, 
        availability_status="Available", 
        department_id=dept.id
    )
    
    # Regular Employee
    emp = models.Employee(
        email="emp@test.com", 
        password_hash=hashed_pwd, 
        first_name="Employee", 
        last_name="User",
        role="Employee", 
        experience_years=2.0, 
        availability_status="Available", 
        department_id=dept.id
    )
    
    db.add_all([admin, emp])
    db.commit()
    db.close()
    
    yield
    
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """
    Yields a database session with transaction management to ensure tests 
    don't persist changes.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    """
    Overrides FastAPI's get_db dependency with our mock transaction session,
    providing a TestClient for testing HTTP requests.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
