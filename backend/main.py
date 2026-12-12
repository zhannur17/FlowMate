
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import traceback

from backend.database import SessionLocal
from backend.models import Employee, CompanyPolicy
from backend.agent import run_agent

from backend.mcp_server import (
    get_employee_profile,
    get_onboarding_tasks,
    get_onboarding_progress,
    get_training_sessions,
    get_equipment_requests
)


app = FastAPI(
    title="FlowMate API",
    description="Intelligent Employee Onboarding Agent",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):
    employee_id: int = Field(default=1, gt=0)
    message: str = Field(min_length=1, max_length=4000)


def check_result(result):
    if "error" in result:
        raise HTTPException(
            status_code=404,
            detail=result["error"]
        )

    return result


@app.get("/")
def root():
    return {
        "application": "FlowMate",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "FlowMate"
    }


@app.get("/api/employees")
def employees():
    with SessionLocal() as db:

        records = db.query(Employee).all()

        return [
            {
                "id": employee.id,
                "name": employee.name,
                "role": employee.role,
                "department": employee.department,
                "location": employee.location,
                "work_format": employee.work_format
            }
            for employee in records
        ]


@app.get("/api/employees/{employee_id}")
def employee_profile(employee_id: int):
    return check_result(
        get_employee_profile(employee_id)
    )


@app.get("/api/employees/{employee_id}/tasks")
def employee_tasks(employee_id: int):
    return check_result(
        get_onboarding_tasks(employee_id)
    )


@app.get("/api/employees/{employee_id}/progress")
def employee_progress(employee_id: int):
    return check_result(
        get_onboarding_progress(employee_id)
    )


@app.get("/api/employees/{employee_id}/training")
def employee_training(employee_id: int):
    return check_result(
        get_training_sessions(employee_id)
    )


@app.get("/api/employees/{employee_id}/equipment")
def employee_equipment(employee_id: int):
    return check_result(
        get_equipment_requests(employee_id)
    )


@app.get("/api/policies")
def policies():
    with SessionLocal() as db:

        records = db.query(CompanyPolicy).all()

        return [
            {
                "id": policy.id,
                "title": policy.title,
                "category": policy.category,
                "content": policy.content
            }
            for policy in records
        ]


@app.post("/api/chat")
async def chat(request: ChatRequest):

    check_result(
        get_employee_profile(request.employee_id)
    )

    try:
        result = await run_agent(
            message=request.message,
            employee_id=request.employee_id,
            confirm_action=None
        )

        return result

    except Exception as error:
        print("AI Agent Error:", error)
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="AI agent could not process the request."
        )
