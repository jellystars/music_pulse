export default function StatCard({ label, value, sub }) {
  return (
    <div className="p-5 rounded-xl" style={{ backgroundColor: "#111118", border: "1px solid #1e1e2e" }}>
      <p className="text-xs tracking-widest uppercase mb-2" style={{ color: "#555" }}>{label}</p>
      <p className="text-3xl font-mono font-bold" style={{ color: "#c9b8ff" }}>{value}</p>
      {sub && <p className="text-xs mt-1" style={{ color: "#444" }}>{sub}</p>}
    </div>
  );
}