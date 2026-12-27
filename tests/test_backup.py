import sqlite3
import time

import backup


def test_sqlite_backup_is_consistent_and_restorable(tmp_path):
    source = tmp_path / "source.sqlite3"
    backup_dir = tmp_path / "backups"
    with sqlite3.connect(source) as connection:
        connection.execute("CREATE TABLE notes (value TEXT)")
        connection.execute("INSERT INTO notes VALUES ('saved state')")
    snapshot = backup.create_backup(str(source), str(backup_dir))
    with sqlite3.connect(snapshot) as connection:
        assert connection.execute("SELECT value FROM notes").fetchone()[0] == "saved state"


def test_prune_removes_only_expired_snapshots(tmp_path):
    old = tmp_path / "bot-state-old.sqlite3"
    recent = tmp_path / "bot-state-recent.sqlite3"
    unrelated = tmp_path / "keep.txt"
    for path in (old, recent, unrelated):
        path.write_text("x")
    expired = time.time() - 3 * 86400
    import os
    os.utime(old, (expired, expired))
    backup.prune_local_backups(str(tmp_path), retention_days=2)
    assert not old.exists()
    assert recent.exists()
    assert unrelated.exists()


def test_prune_s3_backups_deletes_only_expired_objects():
    from datetime import datetime, timedelta, timezone

    expired_time = datetime.now(timezone.utc) - timedelta(days=9)
    recent_time = datetime.now(timezone.utc) - timedelta(days=2)

    class FakePaginator:
        def paginate(self, **kwargs):
            assert kwargs == {"Bucket": "client-bucket", "Prefix": "telegram-bot-backups/"}
            return [{"Contents": [
                {"Key": "telegram-bot-backups/old.sqlite3", "LastModified": expired_time},
                {"Key": "telegram-bot-backups/recent.sqlite3", "LastModified": recent_time},
            ]}]

    class FakeS3:
        deleted = None

        def get_paginator(self, operation):
            assert operation == "list_objects_v2"
            return FakePaginator()

        def delete_objects(self, **kwargs):
            self.deleted = kwargs

    client = FakeS3()
    backup.prune_s3_backups(client, "client-bucket", retention_days=7)
    assert client.deleted == {
        "Bucket": "client-bucket",
        "Delete": {"Objects": [{"Key": "telegram-bot-backups/old.sqlite3"}]},
    }
