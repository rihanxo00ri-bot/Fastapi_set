from fastapi import FastAPI, Depends, HTTPException

app = FastAPI()

# 1. Fake database (a simple Python list)
# Every record has a "tenant_id" showing which company owns it.
EMPLOYEES = [
    {"id": 1, "name": "Rihan", "tenant_id": 101},  # Company A
    {"id": 2, "name": "Aman", "tenant_id": 101},   # Company A
    {"id": 3, "name": "John", "tenant_id": 102},   # Company B
    {"id": 4, "name": "David", "tenant_id": 102},  # Company B
]

# 2. Fake authentication dependency (simulates reading a verified JWT)
# In real life, you decode the JWT and extract tenant_id from it.
# Never trust a tenant_id sent by the user in query params or body!
def get_current_user():
    return {"user_id": "user_123", "tenant_id": 101}  # Logged in as Company A


# 3. Get ALL employees (ONLY for the logged-in user's company)
@app.get("/employees")
def get_employees(current_user: dict = Depends(get_current_user)):
    my_employees = [
        emp for emp in EMPLOYEES
        if emp["tenant_id"] == current_user["tenant_id"]
    ]
    return my_employees


# 4. Get ONE employee by ID (with tenant check!)
@app.get("/employees/{employee_id}")
def get_employee(employee_id: int, current_user: dict = Depends(get_current_user)):
    for emp in EMPLOYEES:
        # Check BOTH the employee ID AND the tenant_id
        if emp["id"] == employee_id and emp["tenant_id"] == current_user["tenant_id"]:
            return emp

    # If the ID belongs to another company (like ID 3), return 404
    raise HTTPException(status_code=404, detail="Employee not found")