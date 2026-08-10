from sqlalchemy import (
    Column, Integer, String, DateTime, Date,
    ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class DimArtist(Base):
    __tablename__ = "dim_artist"

    artist_id  = Column(Integer, primary_key=True)
    name       = Column(String(255), unique=True, nullable=False)
    mbid       = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tracks  = relationship("DimTrack", back_populates="artist")
    listens = relationship("FactListen", back_populates="artist")


class DimTrack(Base):
    __tablename__ = "dim_track"

    track_id   = Column(Integer, primary_key=True)
    title      = Column(String(255), nullable=False)
    artist_id  = Column(Integer, ForeignKey("dim_artist.artist_id"))
    mbid       = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    artist  = relationship("DimArtist", back_populates="tracks")
    listens = relationship("FactListen", back_populates="track")


class DimDate(Base):
    __tablename__ = "dim_date"

    date_id     = Column(Integer, primary_key=True)
    full_date   = Column(Date, unique=True, nullable=False)
    day_of_week = Column(String(10))
    week        = Column(Integer)
    month       = Column(Integer)
    month_name  = Column(String(10))
    quarter     = Column(Integer)
    year        = Column(Integer)


class FactListen(Base):
    __tablename__ = "fact_listens"

    listen_id   = Column(Integer, primary_key=True)
    track_id    = Column(Integer, ForeignKey("dim_track.track_id"))
    artist_id   = Column(Integer, ForeignKey("dim_artist.artist_id"))
    date_id     = Column(Integer, ForeignKey("dim_date.date_id"))
    listened_at = Column(DateTime, nullable=False)

    track  = relationship("DimTrack", back_populates="listens")
    artist = relationship("DimArtist", back_populates="listens")

    __table_args__ = (
        UniqueConstraint("track_id", "listened_at", name="uq_track_listen"),
    )


class AggDailyStat(Base):
    __tablename__ = "agg_daily_stats"

    stat_id       = Column(Integer, primary_key=True)
    date_id       = Column(Integer, ForeignKey("dim_date.date_id"))
    artist_id     = Column(Integer, ForeignKey("dim_artist.artist_id"))
    total_listens = Column(Integer)
    unique_tracks = Column(Integer)
    computed_at   = Column(DateTime, default=datetime.utcnow)