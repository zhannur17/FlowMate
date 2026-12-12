
interface StatusBadgeProps {
  status: string;
}

export default function StatusBadge({
  status,
}: StatusBadgeProps) {
  const normalized = status.toLowerCase();

  let tone = "neutral";

  if (["completed", "approved"].includes(normalized)) {
    tone = "success";
  } else if (["pending", "required"].includes(normalized)) {
    tone = "warning";
  } else if (
    ["scheduled", "in progress", "in review"].includes(normalized)
  ) {
    tone = "primary";
  } else if (["rejected", "cancelled"].includes(normalized)) {
    tone = "danger";
  }

  return (
    <span className={`status-badge ${tone}`}>
      <span className="status-dot" />
      {status}
    </span>
  );
}
