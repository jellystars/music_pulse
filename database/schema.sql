-- dimension tables (who, what, and when)
CREATE TABLE IF NOT EXISTS dim_artist (
    artist_id   SERIAL PRIMARY KEY,
    name        VARCHAR(255) UNIQUE NOT NULL,
    mbid        VARCHAR(100),
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dim_track (
    track_id    SERIAL PRIMARY KEY,
    title       VARCHAR(255) NOT NULL,
    artist_id   INT REFERENCES dim_artist(artist_id),
    mbid        VARCHAR(100),
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id         SERIAL PRIMARY KEY,
    full_date       DATE UNIQUE NOT NULL,
    day_of_week     VARCHAR(10),
    week            INT,
    month           INT,
    month_name      VARCHAR(10),
    quarter         INT,
    year            INT
);

-- fact table (what happened)
CREATE TABLE IF NOT EXISTS fact_listens (
    listen_id       SERIAL PRIMARY KEY,
    track_id        INT REFERENCES dim_track(track_id),
    artist_id       INT REFERENCES dim_artist(artist_id),
    date_id         INT REFERENCES dim_date(date_id),
    listened_at     TIMESTAMP NOT NULL,
    UNIQUE(track_id, listened_at)
);

-- aggregation table (pre computed analytics)
CREATE TABLE IF NOT EXISTS agg_daily_stats (
    stat_id         SERIAL PRIMARY KEY,
    date_id         INT REFERENCES dim_date(date_id),
    artist_id       INT REFERENCES dim_artist(artist_id),
    total_listens   INT,
    unqiue_tracks   INT,
    computed_at     TIMESTAMP DEFAULT NOW()
);