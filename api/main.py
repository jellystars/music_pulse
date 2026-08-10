from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime
from database.connection import get_db
from database.models import (
    DimArtist, DimTrack, DimDate,
    FactListen, AggDailyStat
)

app = FastAPI(title="MusicPulse API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/stats/overview")
def get_overview(db: Session = Depends(get_db)):
    """Total listens, unique artists, unique tracks."""
    total_listens  = db.query(FactListen).count()
    unique_artists = db.query(DimArtist).count()
    unique_tracks  = db.query(DimTrack).count()

    return {
        "total_listens":  total_listens,
        "unique_artists": unique_artists,
        "unique_tracks":  unique_tracks,
    }


def get_date_filter(range: str):
    now = datetime.utcnow()
    if range == "day":
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif range == "month":
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        return None

@app.get("/stats/top-artists")
def get_top_artists(limit: int = 15, range: str = "alltime", db: Session = Depends(get_db)):
    since = get_date_filter(range)
    query = (
        db.query(
            DimArtist.name,
            func.count(FactListen.listen_id).label("listen_count")
        )
        .join(FactListen, FactListen.artist_id == DimArtist.artist_id)
    )
    if since:
        query = query.filter(FactListen.listened_at >= since)
    results = query.group_by(DimArtist.name).order_by(desc("listen_count")).limit(limit).all()
    return [{"artist": r.name, "listens": r.listen_count} for r in results]


@app.get("/stats/top-tracks")
def get_top_tracks(limit: int = 10, range: str = "alltime", db: Session = Depends(get_db)):
    since = get_date_filter(range)
    query = (
        db.query(
            DimTrack.title,
            DimArtist.name.label("artist"),
            func.count(FactListen.listen_id).label("listen_count")
        )
        .join(FactListen, FactListen.track_id == DimTrack.track_id)
        .join(DimArtist, DimArtist.artist_id == DimTrack.artist_id)
    )
    if since:
        query = query.filter(FactListen.listened_at >= since)
    results = query.group_by(DimTrack.title, DimArtist.name).order_by(desc("listen_count")).limit(limit).all()
    return [{"track": r.title, "artist": r.artist, "listens": r.listen_count} for r in results]


@app.get("/stats/listens-by-day")
def get_listens_by_day(db: Session = Depends(get_db)):
    """Today's listens by hour."""
    today = datetime.utcnow().date()
    results = (
        db.query(
            func.extract("hour", FactListen.listened_at).label("hour"),
            func.count(FactListen.listen_id).label("listen_count")
        )
        .filter(func.date(FactListen.listened_at) == today)
        .group_by("hour")
        .order_by("hour")
        .all()
    )
    hour_map = {int(r.hour): r.listen_count for r in results}
    return [{"day": f"{h}:00", "listens": hour_map.get(h, 0)} for h in range(24)]


@app.get("/stats/listens-by-month")
def get_listens_by_month(db: Session = Depends(get_db)):
    """This month's listens by day."""
    now = datetime.utcnow()
    results = (
        db.query(
            func.extract("day", FactListen.listened_at).label("day"),
            func.count(FactListen.listen_id).label("listen_count")
        )
        .filter(
            func.extract("month", FactListen.listened_at) == now.month,
            func.extract("year", FactListen.listened_at) == now.year,
        )
        .group_by("day")
        .order_by("day")
        .all()
    )
    day_map = {int(r.day): r.listen_count for r in results}
    import calendar
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    return [{"month": str(d), "listens": day_map.get(d, 0)} for d in range(1, days_in_month + 1)]

@app.get("/pipeline/status")
def get_pipeline_status(db: Session = Depends(get_db)):
    """Latest pipeline run info."""
    latest = (
        db.query(AggDailyStat)
        .order_by(desc(AggDailyStat.computed_at))
        .first()
    )
    return {
        "last_run": latest.computed_at if latest else None,
        "status":   "healthy" if latest else "no runs yet",
    }

@app.get("/stats/listens-by-year")
def get_listens_by_year(db: Session = Depends(get_db)):
    """Total listens grouped by year."""
    results = (
        db.query(
            DimDate.year,
            func.count(FactListen.listen_id).label("listen_count")
        )
        .join(FactListen, FactListen.date_id == DimDate.date_id)
        .group_by(DimDate.year)
        .order_by(DimDate.year)
        .all()
    )
    return [{"year": r.year, "listens": r.listen_count} for r in results]