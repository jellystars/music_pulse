import { useState, useEffect } from "react";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer,
} from "recharts";
import {
  Disc3, Radio, Clock3, Flame, Headphones,
 ListMusic, ChevronDown,
} from "lucide-react";
import {
  fetchOverview, fetchTopArtists, fetchTopTracks, fetchByDay,
  fetchByMonth, fetchByYear, fetchPipelineStatus,
} from "../api";

const RANGE_OPTIONS = [
  { key: "day",   label: "daily"  },
  { key: "month",  label: "monthly"   },
  { key: "alltime", label: "all time" },
];

function CustomTooltip({ active, payload, label }) {
  if (active && payload && payload.length) {
    return (
      <div className="mp-tooltip">
        <span className="mp-tooltip-day">{label}</span>
        <span className="mp-tooltip-val">{payload[0].value} listens</span>
      </div>
    );
  }
  return null;
}

export default function MusicPulseDashboard() {
  const [range,    setRange]    = useState("day");
  const [open,     setOpen]     = useState(false);
  const [overview, setOverview] = useState(null);
  const [artists,  setArtists]  = useState([]);
  const [tracks,   setTracks]   = useState([]);
  const [byYear,   setByYear]    = useState([]);
  const [byMonth,  setByMonth]  = useState([]);
  const [byDay,   setByDay] = useState([]);
  const [pipeline, setPipeline] = useState(null);
  const [loading,  setLoading]  = useState(true);

  // runs once on load for static data
  useEffect(() => {
    Promise.all([
      fetchOverview(),
      fetchByYear(),
      fetchByMonth(),
      fetchByDay(),
      fetchPipelineStatus(),
    ]).then(([ov, yr, month, day, pipe]) => {
      setOverview(ov);
      setByYear(yr.map(y => ({ x: String(y.year), listens: y.listens })));
      setByMonth(month.map(m => ({ x: m.month, listens: m.listens })));
      setByDay(day.map(d => ({ x: d.day, listens: d.listens })));
      setPipeline(pipe);
      setLoading(false);
    });
  }, []);

  // re-runs when range changes
  useEffect(() => {
    Promise.all([
      fetchTopArtists(range),
      fetchTopTracks(range),
    ]).then(([ar, tr]) => {
      setArtists(ar);
      setTracks(tr);
    });
  }, [range]);

  const chartData = range === "alltime" ? byYear : range === "month" ? byMonth : byDay;
  const maxPlays  = artists[0]?.listens ?? 1;
  const rangeLabel = RANGE_OPTIONS.find(r => r.key === range).label;

  if (loading) return (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh", fontFamily: "monospace", color: "#6b6592" }}>
      loading pipeline data...
    </div>
  );

  const statCards = [
    { label: "total scrobbles",  value: overview.total_listens.toLocaleString(),  icon: Disc3,      tape: "pink"   },
    { label: "unique artists",   value: overview.unique_artists.toLocaleString(), icon: Headphones, tape: "mint"   },
    { label: "unique tracks",    value: overview.unique_tracks.toLocaleString(),  icon: Flame,      tape: "yellow" },
  ];

  return (
    <div className="mp-root">
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Klee+One:wght@400;600&family=Nunito:wght@400;600;700;800&family=Space+Mono:wght@400;700&display=swap');
        * { box-sizing: border-box; }
        .mp-root {
          --bg: #f3effa; --paper: #fffdf9; --ink: #332f5c; --ink-soft: #6b6592;
          --pink: #f5a9c8; --pink-deep: #e8739e; --mint: #a8dfc8; --mint-deep: #5fae8e;
          --yellow: #fce38a; --line: #e3daf0;
          font-family: 'Nunito', sans-serif;
          background: var(--bg);
          background-image: radial-gradient(circle at 8px 8px, rgba(255,255,255,0.6) 1.5px, transparent 1.6px);
          background-size: 26px 26px;
          color: var(--ink);
          padding: 24px 28px 16px;
          max-width: 100%;
          min-height: 100vh;
          border-radius: 0;
          border: none;
          position: relative;
        }
        .mp-topbar { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; flex-wrap: wrap; gap: 10px; }
        .mp-title { font-family: 'Klee One', cursive; font-size: 22px; margin: 0; }
        .mp-title-sub { font-size: 12.5px; color: var(--ink-soft); margin-top: 2px; }
        .mp-topbar-right { display: flex; align-items: center; gap: 8px; }
        .mp-live { display: flex; align-items: center; gap: 6px; font-family: 'Space Mono', monospace; font-size: 11px; background: #fff; border: 1px dashed var(--mint-deep); color: var(--mint-deep); padding: 5px 10px; border-radius: 999px; white-space: nowrap; }
        .mp-live-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--mint-deep); animation: mp-pulse 1.6s infinite ease-in-out; }
        @keyframes mp-pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.25; } }
        .mp-dropdown { position: relative; }
        .mp-dropdown-btn { display: flex; align-items: center; gap: 6px; font-family: 'Nunito', sans-serif; font-size: 12px; font-weight: 800; color: var(--pink-deep); background: #fff; border: 1px solid var(--pink); padding: 6px 10px 6px 12px; border-radius: 999px; cursor: pointer; box-shadow: 0 2px 0 var(--pink); white-space: nowrap; }
        .mp-dropdown-chevron { transition: transform 0.15s ease; }
        .mp-dropdown-chevron.open { transform: rotate(180deg); }
        .mp-dropdown-backdrop { position: fixed; inset: 0; z-index: 20; }
        .mp-dropdown-menu { position: absolute; top: calc(100% + 6px); right: 0; background: var(--paper); border: 1px solid var(--line); border-radius: 14px; box-shadow: 0 4px 0 var(--line); padding: 6px; z-index: 21; min-width: 130px; }
        .mp-dropdown-item { display: flex; align-items: center; gap: 6px; width: 100%; text-align: left; background: none; border: none; font-family: 'Nunito', sans-serif; font-size: 12.5px; font-weight: 700; color: var(--ink-soft); padding: 7px 10px; border-radius: 9px; cursor: pointer; }
        .mp-dropdown-item:hover { background: #f8effc; color: var(--ink); }
        .mp-dropdown-item.active { background: var(--pink); color: #fff; }
        .mp-dropdown-item-dot { width: 5px; height: 5px; border-radius: 50%; background: currentColor; opacity: 0.6; flex-shrink: 0; }
        .mp-stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 18px; }
        @media (max-width: 560px) { .mp-stats-grid { grid-template-columns: repeat(2, 1fr); } }
        .mp-stat-card { position: relative; background: var(--paper); border: 1px solid var(--line); border-radius: 16px; padding: 14px 14px 12px; box-shadow: 0 3px 0 var(--line); }
        .mp-stat-card::before { content: ""; position: absolute; top: -6px; left: 16px; width: 30px; height: 12px; border-radius: 3px; transform: rotate(-4deg); opacity: 0.85; }
        .mp-stat-card.pink::before { background: var(--pink); }
        .mp-stat-card.mint::before { background: var(--mint); }
        .mp-stat-card.yellow::before { background: var(--yellow); }
        .mp-stat-icon { color: var(--ink-soft); margin-bottom: 8px; }
        .mp-stat-value { font-family: 'Space Mono', monospace; font-size: 19px; font-weight: 700; }
        .mp-stat-label { font-size: 11px; color: var(--ink-soft); margin-top: 2px; }
        .mp-card { background: var(--paper); border: 1px solid var(--line); border-radius: 18px; padding: 16px 18px 10px; margin-bottom: 16px; box-shadow: 0 3px 0 var(--line); }
        .mp-card-head { display: flex; align-items: center; gap: 8px; font-family: 'Klee One', cursive; font-size: 15px; margin-bottom: 8px; color: var(--ink); }
        .mp-tooltip { background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 6px 10px; font-size: 11px; box-shadow: 0 2px 6px rgba(51,47,92,0.12); display: flex; flex-direction: column; gap: 2px; }
        .mp-tooltip-day { font-family: 'Space Mono', monospace; color: var(--ink-soft); }
        .mp-tooltip-val { font-weight: 800; color: var(--pink-deep); }
        .mp-bottom-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
        @media (max-width: 560px) { .mp-bottom-grid { grid-template-columns: 1fr; } }
        .mp-artist-row { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px dashed var(--line); }
        .mp-artist-row:last-child { border-bottom: none; }
        .mp-rank { font-family: 'Space Mono', monospace; font-size: 11px; color: var(--ink-soft); width: 16px; }
        .mp-artist-name { font-size: 13px; font-weight: 700; width: 92px; flex-shrink: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .mp-bar-track { flex: 1; height: 8px; background: #f1ecfa; border-radius: 999px; overflow: hidden; }
        .mp-bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--pink), var(--pink-deep)); }
        .mp-plays { font-family: 'Space Mono', monospace; font-size: 11px; color: var(--ink-soft); width: 30px; text-align: right; }
        .mp-track-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px dashed var(--line); font-size: 12.5px; }
        .mp-track-row:last-child { border-bottom: none; }
        .mp-track-name { font-weight: 700; }
        .mp-track-artist { color: var(--ink-soft); font-size: 11.5px; }
        .mp-track-plays { font-family: 'Space Mono', monospace; font-size: 10.5px; color: var(--mint-deep); white-space: nowrap; }
        .mp-footer { border-top: 1px dashed var(--line); margin-top: 4px; padding-top: 10px; font-family: 'Space Mono', monospace; font-size: 10.5px; color: var(--ink-soft); line-height: 1.7; text-align: center; }
      `}</style>

      {/* Header */}
      <div className="mp-topbar">
        <div>
          <h1 className="mp-title">hiiii !! ₍₍⚞(˶ˆᗜˆ˵)⚟⁾⁾</h1>
          <div className="mp-title-sub">here's what you've been listening to:</div>
        </div>
        <div className="mp-topbar-right">
          <div className="mp-dropdown">
            <button className="mp-dropdown-btn" onClick={() => setOpen(o => !o)}>
              {rangeLabel}
              <ChevronDown size={14} className={`mp-dropdown-chevron${open ? " open" : ""}`} />
            </button>
            {open && (
              <>
                <div className="mp-dropdown-backdrop" onClick={() => setOpen(false)} />
                <div className="mp-dropdown-menu">
                  {RANGE_OPTIONS.map(opt => (
                    <button key={opt.key} className={`mp-dropdown-item${opt.key === range ? " active" : ""}`}
                      onClick={() => { setRange(opt.key); setOpen(false); }}>
                      <span className="mp-dropdown-item-dot" />
                      {opt.label}
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>
          <div className="mp-live">
            <span className="mp-live-dot" />
            pipeline live
          </div>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="mp-stats-grid">
        {statCards.map(s => {
          const Icon = s.icon;
          return (
            <div key={s.label} className={`mp-stat-card ${s.tape}`}>
              <Icon size={16} className="mp-stat-icon" />
              <div className="mp-stat-value">{s.value}</div>
              <div className="mp-stat-label">{s.label}</div>
            </div>
          );
        })}
      </div>

      {/* Chart */}
      <div className="mp-card">
        <div className="mp-card-head">
          <Radio size={16} />
          listening activity — {rangeLabel}
        </div>
        <ResponsiveContainer width="100%" height={180}>
          <LineChart data={chartData} margin={{ top: 10, right: 6, left: -18, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 4" stroke="#e3daf0" vertical={false} />
            <XAxis dataKey="x" tick={{ fontSize: 10, fill: "#6b6592", fontFamily: "Space Mono, monospace" }}
              axisLine={{ stroke: "#e3daf0" }} tickLine={false} />
            <YAxis tick={{ fontSize: 10, fill: "#6b6592", fontFamily: "Space Mono, monospace" }}
              axisLine={false} tickLine={false} width={100} />
            <Tooltip content={<CustomTooltip />} />
            <Line type="monotone" dataKey="listens" stroke="#e8739e" strokeWidth={2.5} fill="url(#mpFill)" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Bottom Grid */}
      <div className="mp-bottom-grid">
        <div className="mp-card">
          <div className="mp-card-head"><ListMusic size={16} /> top artists</div>
          {artists.map((a, i) => (
            <div className="mp-artist-row" key={a.artist}>
              <span className="mp-rank">#{i + 1}</span>
              <span className="mp-artist-name" title={a.artist}>{a.artist}</span>
              <div className="mp-bar-track">
                <div className="mp-bar-fill" style={{ width: `${(a.listens / maxPlays) * 100}%` }} />
              </div>
              <span className="mp-plays">{a.listens}</span>
            </div>
          ))}
        </div>

        <div className="mp-card">
          <div className="mp-card-head"><Clock3 size={16} /> top tracks</div>
          {tracks.map((t, i) => (
            <div className="mp-track-row" key={i}>
              <div>
                <div className="mp-track-name">{t.track}</div>
                <div className="mp-track-artist">{t.artist}</div>
              </div>
              <span className="mp-track-plays">{t.listens}x</span>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="mp-footer">
        pipeline: last.fm → postgres → fastapi
        <br />
        last sync: {pipeline?.last_run ? new Date(pipeline.last_run).toLocaleString() : "never"}
      </div>
    </div>
  );
}