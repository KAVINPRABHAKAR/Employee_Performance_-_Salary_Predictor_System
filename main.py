from fastapi import FastAPI, Request, Depends, HTTPException, Form, status
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, StreamingResponse # Added StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
import io # Added for data streaming
import pandas as pd # Added for Excel/CSV processing

# Import custom modules
from app.database.config import engine, Base, get_db
from app.models.employee import Employee
from app.services.analytics import calculate_professional_stats, get_market_prediction

# Initialize Database Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="HR Elite Analytics System")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# --- AUTHENTICATION LOGIC ---

def is_logged_in(request: Request):
    """Helper to check session cookie"""
    user = request.cookies.get("session_user")
    return user == "admin"

# --- LOGIN/LOGOUT ROUTES ---

@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login_action(username: str = Form(...), password: str = Form(...)):
    clean_user = username.strip().lower()
    clean_pass = password.strip()
    
    if clean_user == "admin" and clean_pass == "elite2026":
        # Redirect to dashboard on success
        response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
        response.set_cookie(key="session_user", value="admin", httponly=True, samesite="lax", path="/")
        return response
    
    return RedirectResponse(url="/login?error=invalid", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/logout")
async def logout_action():
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("session_user", path="/")
    return response

# --- DASHBOARD & DIRECTORY ---

@app.get("/")
async def dashboard(request: Request, db: Session = Depends(get_db)):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    employees = db.query(Employee).all()
    stats = calculate_professional_stats(employees)
    top_performers = db.query(Employee).order_by(desc(Employee.performance_score)).limit(5).all()
    return templates.TemplateResponse("dashboard.html", {
        "request": request, "stats": stats, "employees": top_performers, "breadcrumb": "Executive Dashboard"
    })

@app.get("/employees")
async def employee_list(request: Request, db: Session = Depends(get_db), search: str = None, dept_filter: str = None):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    query = db.query(Employee)
    if search:
        query = query.filter(or_(Employee.name.ilike(f"%{search}%"), Employee.email.ilike(f"%{search}%")))
    if dept_filter:
        query = query.filter(Employee.department == dept_filter)
    employees = query.order_by(Employee.name).all()
    return templates.TemplateResponse("employees.html", {
        "request": request, "employees": employees, "breadcrumb": "Employee Directory", 
        "search_term": search, "current_dept": dept_filter
    })

# --- ADD, PROFILE, EDIT & UPDATE ---

@app.post("/employees/add")
async def add_employee_action(
    db: Session = Depends(get_db),
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    designation: str = Form(...),
    salary: float = Form(...),
    performance_score: float = Form(...)
):
    """Handles the 'Add New Employee' modal submission"""
    new_emp = Employee(
        name=name, 
        email=email, 
        department=department, 
        designation=designation, 
        salary=salary, 
        performance_score=performance_score
    )
    db.add(new_emp)
    db.commit()
    return RedirectResponse(url="/employees", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/employees/view/{emp_id}")
async def view_profile(request: Request, emp_id: int, db: Session = Depends(get_db)):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp: return RedirectResponse(url="/employees")
    return templates.TemplateResponse("profile.html", {"request": request, "employee": emp, "breadcrumb": "Employee Profile"})

@app.get("/employees/edit/{emp_id}")
async def edit_page(request: Request, emp_id: int, db: Session = Depends(get_db)):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp: return RedirectResponse(url="/employees")
    return templates.TemplateResponse("edit_employee.html", {"request": request, "emp": emp, "breadcrumb": "Edit Personnel File"})

@app.post("/employees/update/{emp_id}")
async def update_employee_action(
    emp_id: int, 
    db: Session = Depends(get_db),
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    designation: str = Form(...),
    salary: float = Form(...),
    performance_score: float = Form(...)
):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if emp:
        emp.name, emp.email, emp.department = name, email, department
        emp.designation, emp.salary, emp.performance_score = designation, salary, performance_score
        db.commit()
    return RedirectResponse(url="/employees", status_code=status.HTTP_303_SEE_OTHER)

# --- SALARY PREDICTOR ---

@app.get("/employees/predict/{emp_id}")
async def get_prediction_api(emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp: return {"error": "Not Found"}
    
    prediction_data = get_market_prediction(emp.salary, emp.performance_score, emp.department)
    
    return {
        "name": emp.name,
        "role": emp.designation,
        "current": emp.salary,
        "predicted": prediction_data["predicted_salary"],
        "status": prediction_data["status"]
    }

@app.get("/salary-predictor")
async def salary_predictor_page(request: Request):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    return templates.TemplateResponse("salary_predictor.html", {"request": request, "breadcrumb": "Salary Predictor Tool"})

# --- DELETE, ANALYTICS & EXPORTS ---

@app.get("/employees/delete/{emp_id}")
async def delete_employee(request: Request, emp_id: int, db: Session = Depends(get_db)):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if emp:
        db.delete(emp)
        db.commit()
    return RedirectResponse(url="/employees", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/analytics")
async def analytics_view(request: Request, db: Session = Depends(get_db)):
    if not is_logged_in(request): return RedirectResponse(url="/login")
    employees = db.query(Employee).all()
    stats = calculate_professional_stats(employees)
    return templates.TemplateResponse("salary.html", {"request": request, "stats": stats, "breadcrumb": "Financial Analytics"})

@app.get("/analytics/export/excel")
async def export_excel(db: Session = Depends(get_db)):
    """FIX: Generates Excel file from Employee data"""
    employees = db.query(Employee).all()
    data = [{"Name": e.name, "Email": e.email, "Dept": e.department, "Role": e.designation, "Salary": e.salary} for e in employees]
    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Employees')
    output.seek(0)
    return StreamingResponse(output, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=HR_Report.xlsx"})

@app.get("/analytics/export/csv")
async def export_csv(db: Session = Depends(get_db)):
    """FIX: Generates CSV file from Employee data"""
    employees = db.query(Employee).all()
    data = [{"Name": e.name, "Email": e.email, "Dept": e.department, "Role": e.designation, "Salary": e.salary} for e in employees]
    df = pd.DataFrame(data)
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    return StreamingResponse(io.BytesIO(stream.getvalue().encode()), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=HR_Report.csv"})