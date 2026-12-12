
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : `API error: ${response.status}`
    );
  }

  return response.json() as Promise<T>;
}

export interface Employee {
  id: number;
  name: string;
  role: string;
  department: string;
  location: string;
  work_format: string;
  start_date?: string;
}

export interface Task {
  id: number;
  title: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  deadline: string;
}

export interface Progress {
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  progress_percentage: number;
}

export interface Training {
  id: number;
  title: string;
  scheduled_at: string;
  duration_minutes: number;
  status: string;
}

export interface Equipment {
  id: number;
  equipment: string;
  reason: string;
  status: string;
}

export interface Policy {
  id: number;
  title: string;
  category: string;
  content: string;
}

export interface ToolCall {
  tool: string;
  arguments: Record<string, unknown>;
  result: Record<string, unknown>;
}

export type ActionStatus =
  | "pending_confirmation"
  | "executing"
  | "executed"
  | "declined"
  | "expired"
  | "failed"
  | "unknown";

export interface PendingAction {
  id: string;
  tool: string;
  title: string;
  arguments: Record<string, unknown>;
  employee_id: number;
  status: ActionStatus;
  created_at: string;
  result: Record<string, unknown> | null;
}

export interface ChatResponse {
  answer: string;
  tools_used: ToolCall[];
  pending_action?: PendingAction | null;
}

export const api = {
  health: () =>
    request<{ status: string }>("/api/health"),

  employees: () =>
    request<Employee[]>("/api/employees"),

  employee: (id: number) =>
    request<Employee>(`/api/employees/${id}`),

  tasks: (id: number) =>
    request<{ tasks: Task[] }>(
      `/api/employees/${id}/tasks`
    ),

  progress: (id: number) =>
    request<Progress>(
      `/api/employees/${id}/progress`
    ),

  training: (id: number) =>
    request<{ training_sessions: Training[] }>(
      `/api/employees/${id}/training`
    ),

  equipment: (id: number) =>
    request<{ equipment_requests: Equipment[] }>(
      `/api/employees/${id}/equipment`
    ),

  policies: () =>
    request<Policy[]>("/api/policies"),

  chat: (employee_id: number, message: string) =>
    request<ChatResponse>("/api/chat", {
      method: "POST",
      body: JSON.stringify({
        employee_id,
        message,
      }),
    }),

  approveAction: (
    actionId: string,
    employeeId: number
  ) =>
    request<PendingAction>(
      `/api/actions/${encodeURIComponent(actionId)}/approve`,
      {
        method: "POST",
        body: JSON.stringify({
          employee_id: employeeId,
        }),
      }
    ),

  declineAction: (
    actionId: string,
    employeeId: number
  ) =>
    request<PendingAction>(
      `/api/actions/${encodeURIComponent(actionId)}/decline`,
      {
        method: "POST",
        body: JSON.stringify({
          employee_id: employeeId,
        }),
      }
    ),
};
