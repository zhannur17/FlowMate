
from datetime import datetime

from mcp.server.mcpserver import MCPServer

from backend.database import SessionLocal
from backend.models import (
    Employee,
    OnboardingTask,
    TrainingSession,
    EquipmentRequest
)
from backend.semantic_search import search_policies

mcp = MCPServer("FlowMate")

@mcp.tool()
def get_employee_profile(employee_id: int) -> dict:
    """Retrieve an employee's onboarding profile."""

    with SessionLocal() as db:

        employee = db.get(Employee, employee_id)

        if employee is None:
            return {"error": "Employee not found"}

        return {
            "id": employee.id,
            "name": employee.name,
            "role": employee.role,
            "department": employee.department,
            "location": employee.location,
            "work_format": employee.work_format,
            "start_date": str(employee.start_date)
        }


@mcp.tool()
def get_onboarding_tasks(employee_id: int) -> dict:
    """Retrieve all onboarding tasks for an employee."""

    with SessionLocal() as db:

        employee = db.get(Employee, employee_id)

        if employee is None:
            return {"error": "Employee not found"}

        tasks = db.query(OnboardingTask).filter(
            OnboardingTask.employee_id == employee_id
        ).all()

        return {
            "employee_id": employee_id,
            "tasks": [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "category": task.category,
                    "priority": task.priority,
                    "status": task.status,
                    "deadline": str(task.deadline)
                }
                for task in tasks
            ]
        }


@mcp.tool()
def search_company_policies(query: str) -> dict:
    """Find relevant company policies using semantic search."""

    return {
        "query": query,
        "policies": search_policies(query, top_k=3)
    }


@mcp.tool()
def get_onboarding_progress(employee_id: int) -> dict:
    """Calculate an employee's onboarding completion progress."""

    with SessionLocal() as db:

        employee = db.get(Employee, employee_id)

        if employee is None:
            return {"error": "Employee not found"}

        tasks = db.query(OnboardingTask).filter(
            OnboardingTask.employee_id == employee_id
        ).all()

        total = len(tasks)

        completed = sum(
            task.status == "Completed"
            for task in tasks
        )

        pending = total - completed

        progress = round(
            completed / total * 100, 2
        ) if total else 0

        return {
            "employee_id": employee_id,
            "employee_name": employee.name,
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": pending,
            "progress_percentage": progress
        }

@mcp.tool()
def update_task_status(
    employee_id: int,
    task_id: int,
    status: str
) -> dict:
    """Update the status of an employee's onboarding task."""

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        return {
            "error": "Invalid status",
            "allowed_statuses": allowed_statuses
        }

    with SessionLocal() as db:
        task = db.query(OnboardingTask).filter(
            OnboardingTask.id == task_id,
            OnboardingTask.employee_id == employee_id
        ).first()

        if task is None:
            return {"error": "Task not found"}

        previous_status = task.status
        task.status = status

        db.commit()

        return {
            "success": True,
            "task_id": task.id,
            "title": task.title,
            "previous_status": previous_status,
            "new_status": task.status
        }


@mcp.tool()
def schedule_training(
    employee_id: int,
    title: str,
    scheduled_at: str,
    duration_minutes: int = 60
) -> dict:
    """Schedule a training session using an ISO date and time."""

    if not title.strip():
        return {"error": "Training title is required"}

    if not 15 <= duration_minutes <= 480:
        return {"error": "Invalid training duration"}

    try:
        training_date = datetime.fromisoformat(scheduled_at)
    except ValueError:
        return {
            "error": "Use ISO date format: YYYY-MM-DDTHH:MM:SS"
        }

    if training_date.tzinfo is not None:
        return {"error": "Use employee local time without timezone offset"}

    if training_date <= datetime.now():
        return {"error": "Training must be scheduled in the future"}

    with SessionLocal() as db:
        employee = db.get(Employee, employee_id)

        if employee is None:
            return {"error": "Employee not found"}

        existing = db.query(TrainingSession).filter(
            TrainingSession.employee_id == employee_id,
            TrainingSession.title == title,
            TrainingSession.scheduled_at == training_date
        ).first()

        if existing:
            return {"error": "Training session already exists"}

        session = TrainingSession(
            employee_id=employee_id,
            title=title.strip(),
            scheduled_at=training_date,
            duration_minutes=duration_minutes,
            status="Scheduled"
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        return {
            "success": True,
            "training_id": session.id,
            "title": session.title,
            "scheduled_at": session.scheduled_at.isoformat(),
            "duration_minutes": session.duration_minutes,
            "status": session.status
        }


@mcp.tool()
def request_equipment(
    employee_id: int,
    equipment: str,
    reason: str
) -> dict:
    """Create an equipment request pending manager approval."""

    equipment = equipment.strip()
    reason = reason.strip()

    if not equipment or not reason:
        return {"error": "Equipment and reason are required"}

    if len(equipment) > 150:
        return {"error": "Equipment name is too long"}

    with SessionLocal() as db:
        employee = db.get(Employee, employee_id)

        if employee is None:
            return {"error": "Employee not found"}

        existing = db.query(EquipmentRequest).filter(
            EquipmentRequest.employee_id == employee_id,
            EquipmentRequest.equipment == equipment,
            EquipmentRequest.status == "Pending"
        ).first()

        if existing:
            return {"error": "A pending request already exists"}

        request = EquipmentRequest(
            employee_id=employee_id,
            equipment=equipment,
            reason=reason,
            status="Pending"
        )

        db.add(request)
        db.commit()
        db.refresh(request)

        return {
            "success": True,
            "request_id": request.id,
            "equipment": request.equipment,
            "reason": request.reason,
            "status": request.status,
            "message": "Request submitted for approval"
        }


@mcp.tool()
def get_training_sessions(employee_id: int) -> dict:
    """Retrieve an employee's scheduled training sessions."""

    with SessionLocal() as db:
        if db.get(Employee, employee_id) is None:
            return {"error": "Employee not found"}

        sessions = db.query(TrainingSession).filter(
            TrainingSession.employee_id == employee_id
        ).all()

        return {
            "employee_id": employee_id,
            "training_sessions": [
                {
                    "id": session.id,
                    "title": session.title,
                    "scheduled_at": session.scheduled_at.isoformat(),
                    "duration_minutes": session.duration_minutes,
                    "status": session.status
                }
                for session in sessions
            ]
        }


@mcp.tool()
def get_equipment_requests(employee_id: int) -> dict:
    """Retrieve an employee's equipment requests."""

    with SessionLocal() as db:
        if db.get(Employee, employee_id) is None:
            return {"error": "Employee not found"}

        requests = db.query(EquipmentRequest).filter(
            EquipmentRequest.employee_id == employee_id
        ).all()

        return {
            "employee_id": employee_id,
            "equipment_requests": [
                {
                    "id": request.id,
                    "equipment": request.equipment,
                    "reason": request.reason,
                    "status": request.status
                }
                for request in requests
            ]
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")
