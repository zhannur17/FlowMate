
import { useEffect, useState } from "react";
import {
  Circle,
  CheckCircle2,
  Clock,
  Sparkles,
} from "lucide-react";

import { api } from "../api";
import type { Employee, Task } from "../api";
import type { Page } from "../components/Sidebar";

import PageHeader from "../components/PageHeader";
import ProgressBar from "../components/ProgressBar";

interface MyTasksProps {
  employee: Employee;
  onNavigate: (page: Page) => void;
}

export default function MyTasks({
  employee,
  onNavigate,
}: MyTasksProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [statusFilter, setStatusFilter] = useState("All");
  const [priorityFilter, setPriorityFilter] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    setLoading(true);
    setError("");
    setTasks([]);

    api.tasks(employee.id)
      .then((data) => {
        if (!cancelled) {
          setTasks(data.tasks);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load onboarding tasks.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [employee.id]);

  const completed = tasks.filter(
    (task) => task.status === "Completed"
  ).length;

  const progress = tasks.length
    ? (completed / tasks.length) * 100
    : 0;

  const filteredTasks = tasks
    .filter((task) => {
      const matchesStatus =
        statusFilter === "All" ||
        task.status === statusFilter;

      const matchesPriority =
        priorityFilter === "All" ||
        task.priority === priorityFilter;

      return matchesStatus && matchesPriority;
    })
    .sort((a, b) => {
      const completedDifference =
        Number(a.status === "Completed") -
        Number(b.status === "Completed");

      return (
        completedDifference ||
        a.deadline.localeCompare(b.deadline)
      );
    });

  function formatDate(value: string) {
    if (!value || value === "None") return "No deadline";

    return new Date(value + "T00:00:00")
      .toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
      });
  }

  return (
    <div className="page tasks-page">
      <PageHeader
        title="My Tasks"
        subtitle={`Your onboarding checklist — ${employee.name}`}
        action={
          <button
            className="button button-outline"
            onClick={() => onNavigate("assistant")}
          >
            <Sparkles size={16} />
            Ask AI Assistant
          </button>
        }
      />

      {loading && (
        <div className="loading-state">
          Loading tasks...
        </div>
      )}

      {error && (
        <div className="error-state" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="task-toolbar">
            <div className="task-progress-summary">
              <span>
                {completed} of {tasks.length} completed
                ({Math.round(progress)}%)
              </span>

              <ProgressBar
                value={progress}
                showLabel={false}
              />
            </div>

            <div className="task-filters">
              <div className="segmented-control">
                {["All", "Pending", "In Progress", "Completed"]
                  .map((status) => (
                    <button
                      key={status}
                      className={
                        statusFilter === status
                          ? "selected"
                          : ""
                      }
                      onClick={() => setStatusFilter(status)}
                    >
                      {status}
                    </button>
                  ))}
              </div>

              <select
                className="filter-select"
                aria-label="Filter tasks by priority"
                value={priorityFilter}
                onChange={(event) =>
                  setPriorityFilter(event.target.value)
                }
              >
                <option value="All">All priorities</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
            </div>
          </div>

          <section className="panel task-list">
            {filteredTasks.length === 0 ? (
              <div className="empty-state">
                No tasks match the selected filters.
              </div>
            ) : (
              filteredTasks.map((task) => (
                <div
                  key={task.id}
                  className={`task-row ${
                    task.status === "Completed"
                      ? "task-completed"
                      : ""
                  }`}
                >
                  {task.status === "Completed" ? (
                    <CheckCircle2
                      size={19}
                      className="text-primary"
                    />
                  ) : task.status === "In Progress" ? (
                    <Clock
                      size={19}
                      className="text-primary"
                    />
                  ) : (
                    <Circle
                      size={19}
                      className="muted-icon"
                    />
                  )}

                  <div className="task-title">
                    <strong>{task.title}</strong>
                    <span>{task.status}</span>
                  </div>

                  <span className="category-label">
                    {task.category}
                  </span>

                  <span
                    className={`priority-label ${task.priority.toLowerCase()}`}
                  >
                    <span className="priority-dot" />
                    {task.priority}
                  </span>

                  <span className="row-date">
                    {formatDate(task.deadline)}
                  </span>
                </div>
              ))
            )}
          </section>
        </>
      )}
    </div>
  );
}
