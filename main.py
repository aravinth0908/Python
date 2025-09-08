from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, Session, relationship
from datetime import datetime
import pytz
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side

# ---------------- Database ----------------
DATABASE_URL = "sqlite:///./attendance.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Set IST timezone
IST = pytz.timezone("Asia/Kolkata")

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    code = Column(String, unique=True, index=True)
    status = Column(String, default="Active")
    attendances = relationship("Attendance", back_populates="employee")

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    action = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(IST))
    employee = relationship("Employee", back_populates="attendances")

Base.metadata.create_all(bind=engine)

# ---------------- FastAPI App ----------------
app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- Routes ----------------
@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "employees": employees})

@app.post("/employee/add")
def add_employee(name: str, code: str, db: Session = Depends(get_db)):
    emp = Employee(name=name, code=code)
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return {"message": "Employee added", "employee": emp.name}

@app.post("/attendance/checkin")
def check_in(code: str, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.code == code).first()
    if not emp:
        return {"error": "Employee not found"}
    att = Attendance(employee_id=emp.id, action="Check-In")
    db.add(att)
    db.commit()
    return {"message": f"{emp.name} checked in at {att.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"}

@app.post("/attendance/checkout")
def check_out(code: str, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.code == code).first()
    if not emp:
        return {"error": "Employee not found"}
    att = Attendance(employee_id=emp.id, action="Check-Out")
    db.add(att)
    db.commit()
    return {"message": f"{emp.name} checked out at {att.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"}

@app.get("/attendance/log")
def attendance_log(db: Session = Depends(get_db)):
    records = db.query(Attendance).all()
    return [
        {
            "employee": r.employee.name,
            "action": r.action,
            "date": r.timestamp.strftime("%d-%m-%Y"),
            "time": r.timestamp.strftime("%H:%M:%S")
        }
        for r in records
    ]

@app.get("/attendance/export")
def export_excel(db: Session = Depends(get_db)):
    records = db.query(Attendance).all()

    # Create a new Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Log"

    # Define headers
    headers = ["Employee", "Code", "Action", "Date", "Time"]
    ws.append(headers)

    # Define styles
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    # Apply formatting to headers
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = bold_font
        cell.alignment = center_align
        cell.border = thin_border

    # Add attendance records
    for r in records:
        ws.append([
            r.employee.name,
            r.employee.code,
            r.action,
            r.timestamp.strftime("%d-%m-%Y"),
            r.timestamp.strftime("%H:%M:%S")
        ])

    # Apply formatting to all data cells
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=len(headers)):
        for cell in row:
            cell.alignment = center_align
            cell.border = thin_border

    # Adjust column widths
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if cell.value and len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

    # Save the file
    file_path = "attendance_export.xlsx"
    wb.save(file_path)

    return {"message": f"Exported to {file_path}"}
