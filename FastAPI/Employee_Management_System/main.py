
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import (
    create_engine, Column, Integer, String, Boolean,
    Date, ForeignKey, Numeric, UniqueConstraint, func
)
from sqlalchemy.orm import (
    sessionmaker, declarative_base, relationship, Session,
    joinedload
)
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from datetime import date
from decimal import Decimal
from typing import Literal


# ==================================================
# 1. DATABASE CONNECTION
# ==================================================

DATABASE_URL = "mysql+pymysql://root:Firoz%40123@127.0.0.1:3306/employee_db"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI(
    title="Employee Management System",
    description="Employee, Department, Salary and Attendance APIs",
    version="2.0"
)


# ==================================================
# 2. DATABASE MODELS
# ==================================================

# DEPARTMENT TABLE

class Department(Base):

    __tablename__ = "departments"

    department_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    department_name = Column(
        String(100),
        unique=True,
        nullable=False
    )

    description = Column(
        String(255),
        nullable=True
    )

    employees = relationship(
        "Employee",
        back_populates="department"
    )


# EMPLOYEE TABLE

class Employee(Base):

    __tablename__ = "employees"

    employee_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(100),
        unique=True,
        nullable=False
    )

    department_id = Column(
        Integer,
        ForeignKey("departments.department_id"),
        nullable=False
    )

    joining_date = Column(
        Date,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    department = relationship(
        "Department",
        back_populates="employees"
    )

    salary_records = relationship(
        "SalaryRecord",
        back_populates="employee",
        order_by="SalaryRecord.effective_from"
    )

    attendance_records = relationship(
        "Attendance",
        back_populates="employee"
    )


# SALARY RECORDS TABLE

class SalaryRecord(Base):

    __tablename__ = "salary_records"

    salary_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    employee_id = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        nullable=False
    )

    salary = Column(
        Numeric(12, 2),
        nullable=False
    )

    effective_from = Column(
        Date,
        nullable=False
    )

    effective_to = Column(
        Date,
        nullable=True
    )

    employee = relationship(
        "Employee",
        back_populates="salary_records"
    )


# ATTENDANCE TABLE

class Attendance(Base):

    __tablename__ = "attendance"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "attendance_date",
            name="uq_employee_attendance_date"
        ),
    )

    attendance_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    employee_id = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        nullable=False
    )

    attendance_date = Column(
        Date,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False
    )

    employee = relationship(
        "Employee",
        back_populates="attendance_records"
    )


# CREATE DATABASE TABLES

Base.metadata.create_all(bind=engine)


# ==================================================
# 3. PYDANTIC SCHEMAS
# ==================================================

# DEPARTMENT SCHEMAS

class DepartmentCreate(BaseModel):

    department_name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class DepartmentResponse(BaseModel):

    department_id: int
    department_name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


# EMPLOYEE SCHEMAS

class EmployeeCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department_id: int
    joining_date: date
    salary: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class EmployeeUpdate(BaseModel):

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department_id: int
    joining_date: date
    salary: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class EmployeeResponse(BaseModel):

    employee_id: int
    name: str
    email: str
    department_id: int
    department_name: str
    joining_date: date
    salary: Decimal
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# ATTENDANCE SCHEMAS

class AttendanceCreate(BaseModel):

    attendance_date: date
    status: Literal["Present", "Absent", "Leave"]


class AttendanceResponse(BaseModel):

    attendance_id: int
    employee_id: int
    attendance_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


# ==================================================
# 4. HELPER FUNCTIONS
# ==================================================

def get_current_salary(employee):

    current_records = [
        record for record in employee.salary_records
        if record.effective_to is None
    ]

    if not current_records:
        return Decimal("0.00")

    return current_records[0].salary


def employee_response(employee):

    return {
        "employee_id": employee.employee_id,
        "name": employee.name,
        "email": employee.email,
        "department_id": employee.department_id,
        "department_name": employee.department.department_name,
        "joining_date": employee.joining_date,
        "salary": get_current_salary(employee),
        "is_active": employee.is_active
    }


def get_active_employee(db, employee_id):

    employee = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).filter(
        Employee.employee_id == employee_id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Active employee not found"
        )

    return employee


def rollback_on_error(db, error):

    db.rollback()
    raise error


# ==================================================
# 5. ADD DEPARTMENT
# ==================================================

@app.post(
    "/departments",
    response_model=DepartmentResponse,
    status_code=201
)
def add_department(
    department: DepartmentCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(Department).filter(
        func.lower(Department.department_name)
        == department.department_name.strip().lower()
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Department already exists"
        )

    new_department = Department(
        department_name=department.department_name.strip(),
        description=department.description
    )

    try:
        db.add(new_department)
        db.commit()
        db.refresh(new_department)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create department"
        )

    return new_department


# ==================================================
# 6. GET ALL DEPARTMENTS
# ==================================================

@app.get(
    "/departments",
    response_model=list[DepartmentResponse]
)
def get_departments(db: Session = Depends(get_db)):

    return db.query(Department).order_by(
        Department.department_id
    ).all()


# ==================================================
# 7. ADD EMPLOYEE
# ==================================================

@app.post(
    "/employees",
    response_model=EmployeeResponse,
    status_code=201
)
def add_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(Employee).filter(
        Employee.email == employee.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    department = db.query(Department).filter(
        Department.department_id == employee.department_id
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    new_employee = Employee(
        name=employee.name,
        email=employee.email,
        department_id=employee.department_id,
        joining_date=employee.joining_date,
        is_active=True
    )

    try:
        db.add(new_employee)
        db.flush()

        initial_salary = SalaryRecord(
            employee_id=new_employee.employee_id,
            salary=employee.salary,
            effective_from=employee.joining_date,
            effective_to=None
        )

        db.add(initial_salary)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to add employee"
        )

    new_employee = get_active_employee(
        db, new_employee.employee_id
    )

    return employee_response(new_employee)


# ==================================================
# 8. GET ALL ACTIVE EMPLOYEES
# ==================================================

@app.get("/employees", response_model=list[EmployeeResponse])
def get_employees(db: Session = Depends(get_db)):

    employees = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).filter(
        Employee.is_active == True
    ).all()

    return [
        employee_response(employee)
        for employee in employees
    ]


# ==================================================
# 9. GET EMPLOYEE BY ID
# ==================================================

@app.get(
    "/employees/{id}",
    response_model=EmployeeResponse
)
def get_employee(
    id: int,
    db: Session = Depends(get_db)
):

    employee = get_active_employee(db, id)

    return employee_response(employee)


# ==================================================
# 10. UPDATE EMPLOYEE
# ==================================================

@app.put(
    "/employees/{id}",
    response_model=EmployeeResponse
)
def update_employee(
    id: int,
    employee: EmployeeUpdate,
    db: Session = Depends(get_db)
):

    existing = get_active_employee(db, id)

    department = db.query(Department).filter(
        Department.department_id == employee.department_id
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    duplicate_email = db.query(Employee).filter(
        Employee.email == employee.email,
        Employee.employee_id != id
    ).first()

    if duplicate_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    try:
        # Update employee information

        existing.name = employee.name
        existing.email = employee.email
        existing.department_id = employee.department_id
        existing.joining_date = employee.joining_date

        # Update salary history only when salary changes

        current_salary = get_current_salary(existing)

        if employee.salary != current_salary:

            today = date.today()

            latest_record = max(
                (
                    record for record in existing.salary_records
                    if record.effective_to is None
                ),
                key=lambda record: record.effective_from,
                default=None
            )

            if latest_record:
                if today <= latest_record.effective_from:
                    raise HTTPException(
                        status_code=400,
                        detail="Salary change date must be after the current salary effective date"
                    )

                latest_record.effective_to = today

            new_salary = SalaryRecord(
                employee_id=id,
                salary=employee.salary,
                effective_from=today,
                effective_to=None
            )

            db.add(new_salary)

        db.commit()

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update employee"
        )

    updated_employee = get_active_employee(db, id)

    return employee_response(updated_employee)


# ==================================================
# 11. SOFT DELETE EMPLOYEE
# ==================================================

@app.delete("/employees/{id}")
def delete_employee(
    id: int,
    db: Session = Depends(get_db)
):

    employee = get_active_employee(db, id)

    try:
        employee.is_active = False

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to deactivate employee"
        )

    return {
        "message": "Employee deactivated successfully",
        "employee_id": id,
        "is_active": False
    }


# ==================================================
# 12. GET EMPLOYEES BY DEPARTMENT
# ==================================================

@app.get(
    "/employees/department/{name}",
    response_model=list[EmployeeResponse]
)
def get_department_employees(
    name: str,
    db: Session = Depends(get_db)
):

    employees = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).join(
        Department
    ).filter(
        func.lower(Department.department_name) == name.lower(),
        Employee.is_active == True
    ).all()

    return [
        employee_response(employee)
        for employee in employees
    ]


# ==================================================
# 13. MARK ATTENDANCE
# ==================================================

@app.post(
    "/attendance/{id}",
    response_model=AttendanceResponse,
    status_code=201
)
def mark_attendance(
    id: int,
    attendance: AttendanceCreate,
    db: Session = Depends(get_db)
):

    employee = get_active_employee(db, id)

    existing = db.query(Attendance).filter(
        Attendance.employee_id == id,
        Attendance.attendance_date == attendance.attendance_date
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Attendance already marked for this date"
        )

    new_attendance = Attendance(
        employee_id=id,
        attendance_date=attendance.attendance_date,
        status=attendance.status
    )

    try:
        db.add(new_attendance)
        db.commit()
        db.refresh(new_attendance)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Unable to mark attendance. Check for duplicate records."
        )

    return new_attendance


# ==================================================
# 14. GET ATTENDANCE RECORDS
# ==================================================

@app.get(
    "/attendance",
    response_model=list[AttendanceResponse]
)
def get_attendance(
    employee_id: int | None = None,
    attendance_date: date | None = None,
    db: Session = Depends(get_db)
):

    query = db.query(Attendance)

    if employee_id is not None:
        query = query.filter(
            Attendance.employee_id == employee_id
        )

    if attendance_date is not None:
        query = query.filter(
            Attendance.attendance_date == attendance_date
        )

    return query.order_by(
        Attendance.attendance_date.desc()
    ).all()


# ==================================================
# 15. HIGH SALARY EMPLOYEES
# ==================================================

@app.get(
    "/high-salary-employees",
    response_model=list[EmployeeResponse]
)
def high_salary_employees(
    salary: Decimal = 50000,
    db: Session = Depends(get_db)
):

    if salary < 0:
        raise HTTPException(
            status_code=400,
            detail="Salary threshold cannot be negative"
        )

    employees = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).filter(
        Employee.is_active == True,
        Employee.salary_records.any(
            (SalaryRecord.effective_to.is_(None)) &
            (SalaryRecord.salary > salary)
        )
    ).all()

    return [
        employee_response(employee)
        for employee in employees
        if get_current_salary(employee) > salary
    ]


# ==================================================
# 16. SEARCH EMPLOYEE BY NAME
# ==================================================

@app.get(
    "/search-employee/{name}",
    response_model=list[EmployeeResponse]
)
def search_employee(
    name: str,
    db: Session = Depends(get_db)
):

    employees = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).filter(
        Employee.name.ilike(f"%{name}%"),
        Employee.is_active == True
    ).all()

    return [
        employee_response(employee)
        for employee in employees
    ]


# ==================================================
# 17. GET EMPLOYEE SALARY HISTORY
# ==================================================

@app.get("/employees/{id}/salary-history")
def get_salary_history(
    id: int,
    db: Session = Depends(get_db)
):

    employee = get_active_employee(db, id)

    records = db.query(SalaryRecord).filter(
        SalaryRecord.employee_id == id
    ).order_by(
        SalaryRecord.effective_from.desc()
    ).all()

    return records


# ==================================================
# 18. GET DEACTIVATED EMPLOYEES
# ==================================================

@app.get("/inactive-employees")
def get_inactive_employees(db: Session = Depends(get_db)):

    employees = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.salary_records)
    ).filter(
        Employee.is_active == False
    ).all()

    return [
        employee_response(employee)
        for employee in employees
    ]
