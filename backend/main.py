
import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import traceback
from backend.rate_limiter import check_rate_limit

from backend.database import SessionLocal
from backend.models import Employee, CompanyPolicy
from backend.agent import run_agent
from backend.actions import (
    create_pending_action,
    approve_action,
    decline_action
)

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


allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_url = os.getenv("FRONTEND_URL", "").strip()

if frontend_url:
    allowed_origins.append(
        frontend_url.rstrip("/")
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):
    employee_id: int = Field(default=1, gt=0)
    message: str = Field(min_length=1, max_length=4000)

class ActionDecision(BaseModel):
    employee_id: int = Field(gt=0)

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
async def chat(request: ChatRequest, http_request: Request):

    client_ip = (
        http_request.client.host
        if http_request.client
        else "unknown"
    )

    check_rate_limit(client_ip)

    check_result(
        get_employee_profile(request.employee_id)
    )

    try:

        result = await run_agent(
            message=request.message,
            employee_id=request.employee_id,
            confirm_action=None
        )

        proposed_action = result.pop(
            "proposed_action",
            None
        )

        if proposed_action is not None:

            result["pending_action"] = (
                create_pending_action(
                    name=proposed_action["tool"],
                    arguments=proposed_action["arguments"],
                    employee_id=request.employee_id
                )
            )

        else:
            result["pending_action"] = None

        return result

    except Exception as error:

        print("AI Agent Error:", error)
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="AI agent could not process the request."
        )


@app.post("/api/actions/{action_id}/approve")
async def approve(
    action_id: str,
    request: ActionDecision
):

    try:

        return await approve_action(
            action_id,
            request.employee_id
        )

    except KeyError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@app.post("/api/actions/{action_id}/decline")
async def decline(
    action_id: str,
    request: ActionDecision
):

    try:

        return decline_action(
            action_id,
            request.employee_id
        )

    except KeyError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

