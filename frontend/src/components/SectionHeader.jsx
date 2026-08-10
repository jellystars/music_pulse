export default function SectionHeader({ title }) {
  return (
    <h2 className="text-xs font-mono tracking-widest uppercase mb-4" style={{ color: "#555" }}>
      {title}
    </h2>
  );
}