
interface ProgressBarProps {
  value: number;
  showLabel?: boolean;
}

export default function ProgressBar({
  value,
  showLabel = true,
}: ProgressBarProps) {
  const progress = Math.min(100, Math.max(0, value));

  return (
    <div className="progress-component">
      {showLabel && (
        <div className="progress-label">
          {Math.round(progress)}%
        </div>
      )}

      <div
        className="progress-track"
        role="progressbar"
        aria-label="Onboarding progress"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={progress}
      >
        <div
          className="progress-fill"
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  );
}
