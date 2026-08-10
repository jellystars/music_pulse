export default function PipelineStatus({ status }) {
  if (!status) return null;
  const healthy = status.status === "healthy";
  return (
    <div className="flex items-center gap-2">
      <div className="w-2 h-2 rounded-full" style={{ backgroundColor: healthy ? "#a6e3a1" : "#f38ba8" }} />
      <span className="text-xs font-mono" style={{ color: "#555" }}>
        PIPELINE {healthy ? "HEALTHY" : "NO RUNS"} —{" "}
        {status.last_run ? `last run ${new Date(status.last_run).toLocaleString()}` : "never run"}
      </span>
    </div>
  );
}