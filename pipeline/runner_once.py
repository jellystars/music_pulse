import logging
from pipeline.extract.lastfm import extract_all_tracks
from pipeline.transform.tracks import transform_tracks
from pipeline.load.postgres import load_tracks
from database.connection import SessionLocal, init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def main():
    init_db()
    logger.info("pipeline starting...")

    raw = extract_all_tracks(max_pages=5)
    transformed = transform_tracks(raw)

    db = SessionLocal()
    result = load_tracks(db, transformed)
    db.close()

    logger.info(f"done — inserted: {result['inserted']}, skipped: {result['skipped']}")

if __name__ == "__main__":
    main()