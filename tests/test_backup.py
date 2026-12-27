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
