const API = "http://localhost:8000";

export const fetchOverview    = () => fetch(`${API}/stats/overview`).then(r => r.json());
export const fetchTopArtists = (range = "alltime") => fetch(`${API}/stats/top-artists?range=${range}`).then(r => r.json());
export const fetchTopTracks  = (range = "alltime") => fetch(`${API}/stats/top-tracks?range=${range}`).then(r => r.json());
export const fetchByDay       = () => fetch(`${API}/stats/listens-by-day`).then(r => r.json());
export const fetchByMonth     = () => fetch(`${API}/stats/listens-by-month`).then(r => r.json());
export const fetchPipelineStatus = () => fetch(`${API}/pipeline/status`).then(r => r.json());
export const fetchByYear = () => fetch(`${API}/stats/listens-by-year`).then(r => r.json());