
from datetime import datetime, timezone
from time import monotonic
from uuid import uuid4

from backend.agent import (
    ACTION_TOOLS,
    parse_tool_result
)
from backend.mcp_client import create_mcp_client


PENDING_ACTIONS = {}

ACTION_TTL = 600

ACTION_LABELS = {
    "request_equipment": "Submit equipment request",
    "schedule_training": "Schedule training session",
    "update_task_status": "Update onboarding task"
}


def create_pending_action(name, arguments, employee_id):

    if name not in ACTION_TOOLS:
        raise ValueError("Unsupported action")

    action_id = str(uuid4())

    arguments = arguments.copy()
    arguments["employee_id"] = employee_id

    action = {
        "id": action_id,
        "tool": name,
        "title": ACTION_LABELS[name],
        "arguments": arguments,
        "employee_id": employee_id,
        "status": "pending_confirmation",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "expires_at_internal": monotonic() + ACTION_TTL,
        "result": None
    }

    PENDING_ACTIONS[action_id] = action

    return public_action(action)


def public_action(action):

    return {
        key: value
        for key, value in action.items()
        if key != "expires_at_internal"
    }


def get_action(action_id, employee_id):

    action = PENDING_ACTIONS.get(action_id)

    if action is None:
        raise KeyError("Action not found")

    if action["employee_id"] != employee_id:
        raise KeyError("Action not found")

    if (
        action["status"] == "pending_confirmation"
        and monotonic() > action["expires_at_internal"]
    ):
        action["status"] = "expired"

    return action


async def approve_action(action_id, employee_id):

    action = get_action(action_id, employee_id)

    if action["status"] != "pending_confirmation":
        raise ValueError(
            f"Action status: {action['status']}"
        )

    if action["tool"] not in ACTION_TOOLS:
        raise ValueError("Unsupported action")

    # Prevent duplicate execution.
    action["status"] = "executing"

    try:

        async with create_mcp_client() as mcp:

            raw_result = await mcp.call_tool(
                action["tool"],
                action["arguments"]
            )

            result = parse_tool_result(raw_result)

        action["result"] = result

        if (
            "error" in result
            or result.get("success") is False
            or result.get("executed") is False
        ):
            action["status"] = "failed"
        else:
            action["status"] = "executed"

    except Exception:

        action["status"] = "unknown"

        action["result"] = {
            "error": (
                "Execution could not be verified. "
                "Check employee records before retrying."
            )
        }

    return public_action(action)


def decline_action(action_id, employee_id):

    action = get_action(action_id, employee_id)

    if action["status"] != "pending_confirmation":
        raise ValueError(
            f"Action status: {action['status']}"
        )

    action["status"] = "declined"

    action["result"] = {
        "executed": False,
        "message": "Action declined by the employee."
    }

    return public_action(action)
