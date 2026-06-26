from fastapi import APIRouter, Request, Form, responses, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

# Import your models and services based on your file structure
from app.database.config import get_db 
from app.models.employee import Employee
from app.services.analytics import calculate_professional_stats

router = APIRouter(tags=["employees"])
templates = Jinja2Templates(directory="app/templates")

# --- 1. DASHBOARD ROUTE (High-Performance Filter) ---
@router.get("/dashboard")
async def dashboard(request: Request, db: Session = Depends(get_db)):
    # 1. Fetch all for global stats calculation
    all_employees = db.query(Employee).all()
    stats = calculate_professional_stats(all_employees)
    
    # 2. FILTER: Only get High Performers for the Dashboard table
    # We sort by performance_score descending to show the best at the top
    high_performers = db.query(Employee).filter(Employee.performance_score >= 4.0)\
                        .order_by(Employee.performance_score.desc()).all()
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request, 
        "stats": stats,
        "employees": high_performers, # This fixes the 'improper' list issue
        "active_page": "dashboard"
    })

# --- 2. ANALYTICS / SALARY ROUTE ---
@router.get("/analytics")
async def salary_analytics(request: Request, db: Session = Depends(get_db)):
    db_employees = db.query(Employee).all()
    stats = calculate_professional_stats(db_employees)
    return templates.TemplateResponse("salary.html", {
        "request": request, 
        "stats": stats,
        "active_page": "analytics"
    })

# --- 3. EMPLOYEE LIST VIEW (Full Directory) ---
@router.get("/employees")
async def list_employees(request: Request, db: Session = Depends(get_db)):
    # Shows everyone, unfiltered
    employees = db.query(Employee).all()
    return templates.TemplateResponse("employees.html", {
        "request": request, 
        "employees": employees,
        "active_page": "employees"
    })

# --- 4. ADD EMPLOYEE LOGIC ---
@router.post("/employees/add")
async def add_employee(
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    designation: str = Form(...),
    salary: float = Form(...),
    db: Session = Depends(get_db)
):
    new_employee = Employee(
        name=name,
        email=email,
        department=department,
        designation=designation,
        salary=salary,
        performance_score=0.0  # Default for new hires
    )
    
    db.add(new_employee)
    db.commit()
    
    return responses.RedirectResponse(url="/employees", status_code=303)