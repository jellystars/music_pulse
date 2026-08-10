import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from pipeline.extract.lastfm import extract_all_tracks
from pipeline.transform.tracks import transform_tracks
from pipeline.load.postgres import load_tracks
from database.connection import SessionLocal, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline():
    """Full ETL pipeline — extract, transform, load."""
    logger.info("pipeline starting...")

    try:
        # extract
        logger.info("extracting from Last.fm...")
        raw = extract_all_tracks(max_pages=999)

        # transform
        logger.info("transforming tracks...")
        transformed = transform_tracks(raw)

        # load
        logger.info("loading into database...")
        db = SessionLocal()
        result = load_tracks(db, transformed)
        db.close()

        logger.info(
            f"pipeline complete — "
            f"inserted: {result['inserted']}, "
            f"skipped: {result['skipped']}, "
            f"agg_rows: {result['agg_rows']}"
        )

    except Exception as e:
        logger.error(f"pipeline failed: {e}")
        raise


def start_scheduler():
    """Run pipeline once immediately, then schedule daily at 3am."""
    init_db()

    logger.info("running initial pipeline...")
    run_pipeline()

    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_pipeline,
        trigger="cron",
        hour=3,
        minute=0,
        id="daily_pipeline",
    )

    logger.info("scheduler started — pipeline runs daily at 3:00 AM")
    scheduler.start()


if __name__ == "__main__":
    start_scheduler()