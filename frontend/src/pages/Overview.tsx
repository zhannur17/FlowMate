
import { useEffect, useState } from "react";

import {
  Sparkles,
  Circle,
  Target,
  ArrowRight,
} from "lucide-react";

import { api } from "../api";

import type {
  Employee,
  Task,
  Progress,
  Training,
} from "../api";

import type { Page } from "../components/Sidebar";

import PageHeader from "../components/PageHeader";
import ProgressBar from "../components/ProgressBar";
import StatusBadge from "../components/StatusBadge";

interface OverviewProps {
  employee: Employee;
  onNavigate: (page: Page) => void;
}

function formatDate(value: string) {
  return new Date(value.slice(0, 10) + "T00:00:00")
    .toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
}

function formatTime(value: string) {
  return new Date(value).toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
  });
}

export default function Overview({
  employee,
  onNavigate,
}: OverviewProps) {
  const [progress, setProgress] =
    useState<Progress | null>(null);

  const [tasks, setTasks] = useState<Task[]>([]);
  const [training, setTraining] = useState<Training[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadDashboard() {
      setLoading(true);
      setError("");
      setProgress(null);
      setTasks([]);
      setTraining([]);

      try {
        const [
          progressData,
          tasksData,
          trainingData,
        ] = await Promise.all([
          api.progress(employee.id),
          api.tasks(employee.id),
          api.training(employee.id),
        ]);

        if (!cancelled) {
          setProgress(progressData);
          setTasks(tasksData.tasks);
          setTraining(trainingData.training_sessions);
        }
      } catch {
        if (!cancelled) {
          setError(
            "Unable to load your dashboard. Please check the backend connection."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      cancelled = true;
    };
  }, [employee.id]);

  const upcomingTasks = tasks
    .filter((task) => task.status !== "Completed")
    .sort((a, b) =>
      a.deadline.localeCompare(b.deadline)
    )
    .slice(0, 3);

  const upcomingTraining = training
    .filter(
      (session) =>
        session.status === "Scheduled" &&
        new Date(session.scheduled_at).getTime() >= Date.now()
    )
    .sort((a, b) =>
      a.scheduled_at.localeCompare(b.scheduled_at)
    )
    .slice(0, 3);

  return (
    <div className="page overview-page">
      <PageHeader
        title={`Welcome back, ${employee.name}`}
        subtitle={[
          employee.role,
          employee.department,
          employee.location,
          employee.work_format,
        ].join(" · ")}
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
          Loading your workspace...
        </div>
      )}

      {error && (
        <div className="error-state" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && progress && (
        <>
          <section className="overview-stats">
            <div className="panel progress-panel">
              <div className="progress-heading">
                <div className="section-label">
                  <span className="small-icon">
                    <Target size={17} />
                  </span>
                  Onboarding progress
                </div>

                <strong className="progress-value">
                  {Math.round(progress.progress_percentage)}%
                </strong>
              </div>

              <ProgressBar
                value={progress.progress_percentage}
                showLabel={false}
              />

              <p className="muted-text">
                {progress.completed_tasks} of{" "}
                {progress.total_tasks} onboarding tasks
                completed
              </p>
            </div>

            <div className="panel stat-card">
              <span>Total tasks</span>
              <strong>{progress.total_tasks}</strong>
            </div>

            <div className="panel stat-card">
              <span>Completed</span>
              <strong className="text-success">
                {progress.completed_tasks}
              </strong>
            </div>

            <div className="panel stat-card">
              <span>Pending</span>
              <strong className="text-primary">
                {progress.pending_tasks}
              </strong>
            </div>
          </section>

          <section className="overview-columns">
            <div className="panel">
              <div className="panel-header">
                <h2>Upcoming tasks</h2>

                <button
                  className="text-button"
                  onClick={() => onNavigate("tasks")}
                >
                  View all
                  <ArrowRight size={14} />
                </button>
              </div>

              {upcomingTasks.length === 0 ? (
                <div className="empty-state">
                  No pending tasks.
                </div>
              ) : (
                upcomingTasks.map((task) => (
                  <div className="list-row" key={task.id}>
                    <Circle
                      size={17}
                      className="muted-icon"
                    />

                    <div className="row-content">
                      <strong>{task.title}</strong>

                      <span>
                        {task.category} ·{" "}
                        {task.priority} priority
                      </span>
                    </div>

                    <span className="row-date">
                      {formatDate(task.deadline)}
                    </span>
                  </div>
                ))
              )}
            </div>

            <div className="panel">
              <div className="panel-header">
                <h2>Upcoming training</h2>

                <button
                  className="text-button"
                  onClick={() => onNavigate("training")}
                >
                  Full schedule
                </button>
              </div>

              {upcomingTraining.length === 0 ? (
                <div className="empty-state">
                  No upcoming training sessions.
                </div>
              ) : (
                upcomingTraining.map((session) => {
                  const date = new Date(
                    session.scheduled_at
                  );

                  return (
                    <div
                      className="list-row"
                      key={session.id}
                    >
                      <div className="date-tile">
                        <span>
                          {date.toLocaleDateString("en-US", {
                            month: "short",
                          })}
                        </span>

                        <strong>{date.getDate()}</strong>
                      </div>

                      <div className="row-content">
                        <strong>{session.title}</strong>

                        <span>
                          {formatTime(session.scheduled_at)}
                          {" · "}
                          {session.duration_minutes} min
                        </span>
                      </div>

                      <StatusBadge status={session.status} />
                    </div>
                  );
                })
              )}
            </div>
          </section>
        </>
      )}
    </div>
  );
}
