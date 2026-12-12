
import { useEffect, useState } from "react";
import { Sparkles } from "lucide-react";

import { api } from "../api";
import type {
  Employee,
  Training as TrainingSession,
} from "../api";

import type { Page } from "../components/Sidebar";

import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";

interface TrainingProps {
  employee: Employee;
  onNavigate: (page: Page) => void;
}

export default function Training({
  employee,
  onNavigate,
}: TrainingProps) {
  const [sessions, setSessions] =
    useState<TrainingSession[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    setLoading(true);
    setError("");
    setSessions([]);

    api.training(employee.id)
      .then((data) => {
        if (!cancelled) {
          setSessions(data.training_sessions);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load training sessions.");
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

  const upcoming = sessions.filter(
    (session) =>
      session.status === "Scheduled" &&
      new Date(session.scheduled_at).getTime() >= Date.now()
  ).length;

  const completed = sessions.filter(
    (session) => session.status === "Completed"
  ).length;

  const sortedSessions = [...sessions].sort((a, b) => {
    const completedDifference =
      Number(a.status === "Completed") -
      Number(b.status === "Completed");

    return (
      completedDifference ||
      a.scheduled_at.localeCompare(b.scheduled_at)
    );
  });

  return (
    <div className="page training-page">
      <PageHeader
        title="Training"
        subtitle={`Onboarding sessions scheduled for ${employee.name}`}
        action={
          <button
            className="button button-outline"
            onClick={() => onNavigate("assistant")}
          >
            <Sparkles size={16} />
            Schedule via AI
          </button>
        }
      />

      {loading && (
        <div className="loading-state">
          Loading training sessions...
        </div>
      )}

      {error && (
        <div className="error-state" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="section-summary">
            {upcoming} upcoming · {completed} completed
          </div>

          <section className="panel training-list">
            {sortedSessions.length === 0 ? (
              <div className="empty-state">
                No training sessions scheduled.
              </div>
            ) : (
              sortedSessions.map((session) => {
                const date = new Date(session.scheduled_at);

                return (
                  <div
                    className="list-row training-row"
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
                        {date.toLocaleDateString("en-US", {
                          year: "numeric",
                          month: "short",
                          day: "numeric",
                        })}
                        {" · "}
                        {date.toLocaleTimeString("en-US", {
                          hour: "numeric",
                          minute: "2-digit",
                        })}
                        {" · "}
                        {session.duration_minutes} min
                      </span>
                    </div>

                    <StatusBadge status={session.status} />
                  </div>
                );
              })
            )}
          </section>
        </>
      )}
    </div>
  );
}
