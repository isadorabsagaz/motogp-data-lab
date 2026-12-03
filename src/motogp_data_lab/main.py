import logging
import argparse
from datetime import datetime, timezone
from src.motogp_data_lab import config, validation
from src.motogp_data_lab.api_client import get_stats, reset_stats
from src.motogp_data_lab.ingestion import collect_season
from src.motogp_data_lab.report import render_report
from src.motogp_data_lab.storage import MongoStorage

logger = logging.getLogger(__name__)
REPORT_PATH = "docs/data_quality_report.md"

def parse_args():
    parser = argparse.ArgumentParser(description="Collect season data")
    parser.add_argument("--season", type=int, default=2025, help="Season year")
    parser.add_argument("--category", type=str, default="MotoGP", help="category's name without the ™")
    parser.add_argument("--event", type=str, default=None, help="event's short_name - ex. THA")
    parser.add_argument("--force", action="store_true", help="Force overwrite of existing data")
    parser.add_argument("command", nargs="?", choices=["collect", "validate"], default="collect")
    return parser.parse_args()

def run_collect(storage, args):
    logger.info("[ARGS] Collecting season=%s category=%s event=%s force=%s", args.season, args.category, args.event,
                args.force)

    storage.ping()
    logger.info("MongoDB connected")

    storage.ensure_indexes()
    logger.info("MongoDB indexes created")

    # Só abre o run depois do ping: sem Mongo não há onde gravá-lo.
    reset_stats()
    run_id, started_at = storage.start_run(vars(args))
    logger.info("Run %s started", run_id)

    try:
        stats = collect_season(storage=storage, season_year=args.season, category_name=args.category,
                               event_short=args.event, force=args.force)
        stats["api"] = get_stats()

        storage.finish_run(run_id=run_id, status="success", started_at=started_at, stats=stats)
        logger.info("Season Collection completed (run %s, %s requests)", run_id, stats["api"]["requests"])

    except Exception as ex:
        # Loga antes do finish_run: se o finish_run também falhar, o erro original já ficou registrado.
        logger.exception("Pipeline failed")
        # collect_season não chegou a devolver as contagens; as da API existem mesmo assim.
        storage.finish_run(
            run_id=run_id, status="failed", started_at=started_at,
            stats={"api": get_stats()}, error=f"{type(ex).__name__}: {ex}",
        )
        raise

def run_validate(storage):
    logger.info("[ARGS] Running %d validation rules", len(validation.ALL_RULES))

    storage.ping()
    validation_results = validation.run_validate_all(storage.db)
    text = render_report(validation_results, storage.db.name, datetime.now(timezone.utc))

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(text)

    logger.info("[VALIDATE] %d rules run | File saved in %s", len(validation_results), REPORT_PATH)

def main():
    args = parse_args()

    logging.basicConfig(
        level=config.LOG_LEVEL.upper(),
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )

    storage = MongoStorage(config.MONGO_URI, config.MONGO_DB)

    try:
        if args.command == "validate":
            run_validate(storage)
        else:
            run_collect(storage, args)
    finally:
        storage.close()

if __name__ == "__main__":
    main()
