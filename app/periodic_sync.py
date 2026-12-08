"""Long-running, fault-tolerant AIFA synchronization worker."""

from __future__ import annotations

import logging
import time

from .config import SYNC_INTERVAL_SECONDS
from .database import SessionLocal, initialize_database
from .services import run_sync

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def sync_once() -> None:
    try:
        with SessionLocal() as session:
            result = run_sync(session)
        logger.info("AIFA periodic sync completed: %s", result)
    except Exception:
        # Keep serving the last successful snapshot when AIFA is unavailable.
        logger.exception("AIFA periodic sync failed; keeping the existing snapshot")


def main() -> None:
    if SYNC_INTERVAL_SECONDS < 60:
        raise ValueError("SYNC_INTERVAL_SECONDS must be at least 60")
    initialize_database()
    logger.info("Starting AIFA sync worker; interval: %s seconds", SYNC_INTERVAL_SECONDS)
    while True:
        sync_once()
        time.sleep(SYNC_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
