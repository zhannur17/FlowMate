
import { useRef, useState } from "react";

import {
  ShieldCheck,
  CheckCircle2,
  XCircle,
  LoaderCircle,
  AlertCircle,
  Info,
} from "lucide-react";

import { api } from "../api";
import type { PendingAction } from "../api";

interface ActionConfirmationProps {
  action: PendingAction;
  employeeName: string;
  onUpdate: (action: PendingAction) => void;
}

const fieldLabels: Record<string, string> = {
  equipment: "Equipment",
  reason: "Reason",
  title: "Training title",
  scheduled_at: "Scheduled date",
  duration_minutes: "Duration (minutes)",
  task_id: "Task ID",
  status: "New status",
};

const actionDescriptions: Record<string, string> = {
  request_equipment:
    "This will create an equipment request for manager review.",

  schedule_training:
    "This will add a training session to your schedule.",

  update_task_status:
    "This will update the status of your onboarding task.",
};
const confirmationLabels: Record<string, string> = {
  request_equipment: "Submit request",
  schedule_training: "Confirm schedule",
  update_task_status: "Confirm update",
};

const successLabels: Record<string, string> = {
  request_equipment: "Request submitted",
  schedule_training: "Training scheduled",
  update_task_status: "Task updated",
};
export default function ActionConfirmation({
  action,
  employeeName,
  onUpdate,
}: ActionConfirmationProps) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [uncertain, setUncertain] = useState(false);

  const busyRef = useRef(false);

  const isPending =
    action.status === "pending_confirmation";

  const isExecuted =
    action.status === "executed";

  const isDeclined =
    action.status === "declined";

  async function handleDecision(
    decision: "approve" | "decline"
  ) {
    if (
      busyRef.current ||
      !isPending ||
      uncertain
    ) return;

    busyRef.current = true;
    setBusy(true);
    setError("");

    try {
      const updatedAction =
        decision === "approve"
          ? await api.approveAction(
              action.id,
              action.employee_id
            )
          : await api.declineAction(
              action.id,
              action.employee_id
            );

      onUpdate(updatedAction);
    } catch (err) {
      setUncertain(true);

      setError(
        err instanceof Error
          ? err.message
          : "Unable to verify the action result."
      );
    } finally {
      busyRef.current = false;
      setBusy(false);
    }
  }

  const resultMessage =
    typeof action.result?.message === "string"
      ? action.result.message
      : "";

  const resultError =
    typeof action.result?.error === "string"
      ? action.result.error
      : "";

  return (
    <section
      className={`action-card ${action.status}`}
    >
      <div className="action-header">
        <div className="action-icon">
          {isExecuted ? (
            <CheckCircle2 size={21} />
          ) : isDeclined ? (
            <XCircle size={21} />
          ) : (
            <ShieldCheck size={21} />
          )}
        </div>

        <div className="action-heading">
          <strong>{action.title}</strong>

          <span>
            {isPending
                ? "Review before confirming"
                : isExecuted
                ? successLabels[action.tool] || "Action completed"
                : isDeclined
                ? "Action cancelled"
                : `Action status: ${action.status}`}
          </span>
        </div>
      </div>

      <div className="action-fields">
        <div className="action-field">
          <span>Employee</span>
          <strong>{employeeName}</strong>
        </div>

        {Object.entries(action.arguments)
          .filter(([key]) => key !== "employee_id")
          .map(([key, value]) => (
            <div className="action-field" key={key}>
              <span>
                {fieldLabels[key] || key}
              </span>

              <strong>
                {typeof value === "object"
                  ? JSON.stringify(value)
                  : String(value)}
              </strong>
            </div>
          ))}
      </div>

      {isPending && (
        <>
          <div className="action-notice">
            <Info size={16} />

            <span>
              {actionDescriptions[action.tool] ||
                "This action will modify employee records."}
              {" "}
              Confirmation expires after 10 minutes.
            </span>
          </div>

          <div className="action-buttons">
            <button
              className="button action-decline"
              disabled={busy || uncertain}
              onClick={() =>
                void handleDecision("decline")
              }
            >
              Cancel
            </button>

            <button
              className="button button-primary"
              disabled={busy || uncertain}
              onClick={() =>
                void handleDecision("approve")
              }
            >
              {busy ? (
                <LoaderCircle
                  size={16}
                  className="spinning"
                />
              ) : (
                <ShieldCheck size={16} />
              )}

              {confirmationLabels[action.tool] || "Confirm action"}
            </button>
          </div>
        </>
      )}

      {isExecuted && (
        <div className="action-result success">
          <CheckCircle2 size={18} />

          <span>
            {resultMessage ||
              "The operation was completed successfully."}
          </span>
        </div>
      )}

      {isDeclined && (
        <div className="action-result declined">
          <XCircle size={18} />
          <span>
            Action cancelled. No changes were made.
          </span>
        </div>
      )}

      {["failed", "unknown", "expired"].includes(
        action.status
      ) && (
        <div className="action-result failed">
          <AlertCircle size={18} />

          <span>
            {resultError ||
              "The operation could not be completed."}
          </span>
        </div>
      )}

      {error && (
        <div className="action-result failed" role="alert">
          <AlertCircle size={18} />

          <span>
            {error}. Check employee records before
            submitting another request.
          </span>
        </div>
      )}
    </section>
  );
}
