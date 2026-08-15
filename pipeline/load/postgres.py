from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert
from database.models import DimArtist, DimTrack, DimDate, FactListen, AggDailyStat
from datetime import datetime


def upsert_artist(db: Session, name: str, mbid: str | None) -> DimArtist:
    """Insert artist if not exists, return artist record."""
    artist = db.query(DimArtist).filter_by(name=name).first()
    if not artist:
        artist = DimArtist(name=name, mbid=mbid)
        db.add(artist)
        db.flush()
    return artist


def upsert_track(db: Session, title: str, artist_id: int, mbid: str | None) -> DimTrack:
    """Insert track if not exists, return track record."""
    track = db.query(DimTrack).filter_by(title=title, artist_id=artist_id).first()
    if not track:
        track = DimTrack(title=title, artist_id=artist_id, mbid=mbid)
        db.add(track)
        db.flush()
    return track


def upsert_date(db: Session, date_record: dict) -> DimDate:
    """Insert date dimension record if not exists, return date record."""
    date = db.query(DimDate).filter_by(full_date=date_record["full_date"]).first()
    if not date:
        date = DimDate(**date_record)
        db.add(date)
        db.flush()
    return date


def insert_listen(db: Session, track_id: int, artist_id: int, date_id: int, listened_at: datetime) -> bool:
    """Insert a listen fact record. Returns True if inserted, False if duplicate."""
    existing = db.query(FactListen).filter_by(
        track_id=track_id,
        listened_at=listened_at
    ).first()

    if existing:
        return False

    listen = FactListen(
        track_id=track_id,
        artist_id=artist_id,
        date_id=date_id,
        listened_at=listened_at,
    )
    db.add(listen)
    return True


def compute_daily_aggregates(db: Session) -> int:
    """
    Recompute daily stats per artist and store in agg_daily_stats.
    Returns number of aggregate rows written.
    """
    # clear existing aggregates and recompute fresh
    db.query(AggDailyStat).delete()

    from sqlalchemy import func
    from database.models import FactListen, DimDate

    results = (
        db.query(
            FactListen.date_id,
            FactListen.artist_id,
            func.count(FactListen.listen_id).label("total_listens"),
            func.count(func.distinct(FactListen.track_id)).label("unique_tracks"),
        )
        .group_by(FactListen.date_id, FactListen.artist_id)
        .all()
    )

    for row in results:
        agg = AggDailyStat(
            date_id=row.date_id,
            artist_id=row.artist_id,
            total_listens=row.total_listens,
            unique_tracks=row.unique_tracks,
        )
        db.add(agg)

    db.flush()
    return len(results)


def load_tracks(db: Session, transformed_tracks: list[dict]) -> dict:
    inserted = 0
    skipped  = 0
    batch_size = 100

    for i, record in enumerate(transformed_tracks):
        artist = upsert_artist(db, record["artist"], record["artist_mbid"])
        track  = upsert_track(db, record["title"], artist.artist_id, record["track_mbid"])
        date   = upsert_date(db, record["date_record"])

        was_inserted = insert_listen(
            db,
            track_id=track.track_id,
            artist_id=artist.artist_id,
            date_id=date.date_id,
            listened_at=record["listened_at"],
        )

        if was_inserted:
            inserted += 1
        else:
            skipped += 1

        # commit every 100 records instead of all at once at the end
        if (i + 1) % batch_size == 0:
            db.commit()
            print(f"  loaded {i + 1}/{len(transformed_tracks)}")

    agg_rows = compute_daily_aggregates(db)
    db.commit()

    return {"inserted": inserted, "skipped": skipped, "agg_rows": agg_rows}