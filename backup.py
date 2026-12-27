"""Daily SQLite backups with optional S3-compatible off-site copies.

Configure BACKUP_DIR on persistent storage. For off-site backups, set all
BACKUP_S3_* variables using a bucket owned by the deployment client.
"""
import asyncio
import logging
import os
import sqlite3
import time
from pathlib import Path

log = logging.getLogger("article-bot.backup")
BACKUP_INTERVAL_SECONDS = max(3600, int(os.getenv("BACKUP_INTERVAL_SECONDS", "86400")))
BACKUP_RETENTION_DAYS = max(1, int(os.getenv("BACKUP_RETENTION_DAYS", "7")))


def _s3_configured() -> bool:
    return all(os.getenv(name) for name in (
        "BACKUP_S3_BUCKET", "BACKUP_S3_ACCESS_KEY_ID", "BACKUP_S3_SECRET_ACCESS_KEY"
    ))


def create_backup(database_path: str, backup_dir: str) -> str:
    source = Path(database_path)
    if not source.exists():
        raise FileNotFoundError(f"Database does not exist: {source}")
    destination_dir = Path(backup_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    destination = destination_dir / f"bot-state-{stamp}.sqlite3"
    # SQLite's backup API produces a consistent snapshot, including committed WAL data.
    with sqlite3.connect(str(source), timeout=30) as source_db:
        with sqlite3.connect(str(destination), timeout=30) as backup_db:
            source_db.backup(backup_db)
    return str(destination)


def prune_local_backups(backup_dir: str, retention_days: int = BACKUP_RETENTION_DAYS):
    cutoff = time.time() - retention_days * 86400
    folder = Path(backup_dir)
    if not folder.exists():
        return
    for item in folder.glob("bot-state-*.sqlite3"):
        try:
            if item.is_file() and item.stat().st_mtime < cutoff:
                item.unlink()
        except OSError:
            log.warning("Could not prune an expired backup file")


def upload_s3(path: str):
    import boto3
    bucket = os.environ["BACKUP_S3_BUCKET"]
    region = os.getenv("BACKUP_S3_REGION", "auto")
    endpoint = os.getenv("BACKUP_S3_ENDPOINT_URL") or None
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name=region,
        aws_access_key_id=os.environ["BACKUP_S3_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["BACKUP_S3_SECRET_ACCESS_KEY"],
    )
    key = "telegram-bot-backups/" + Path(path).name
    client.upload_file(path, bucket, key, ExtraArgs={"ServerSideEncryption": "AES256"})
    log.info("Off-site backup uploaded to configured object storage")


async def backup_once(database_path: str, backup_dir: str):
    path = await asyncio.to_thread(create_backup, database_path, backup_dir)
    await asyncio.to_thread(prune_local_backups, backup_dir)
    if _s3_configured():
        try:
            await asyncio.to_thread(upload_s3, path)
        except Exception as exc:
            log.error("Off-site backup upload failed: %s", type(exc).__name__)
    else:
        log.warning("No off-site backup destination configured; snapshot is local to BACKUP_DIR")
    return path


async def backup_loop(database_path: str, backup_dir: str):
    while True:
        try:
            path = await backup_once(database_path, backup_dir)
            log.info("SQLite backup created: %s", Path(path).name)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log.error("Scheduled backup failed: %s", type(exc).__name__)
        await asyncio.sleep(BACKUP_INTERVAL_SECONDS)
