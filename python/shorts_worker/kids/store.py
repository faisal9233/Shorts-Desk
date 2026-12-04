"""A separate kids database. It refuses the Shorts Desk database names."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from shorts_worker.kids.plan import PROTECTED_DATABASES

KIDS_DB_NAME = "kids-animation.sqlite"


def assert_kids_database(path: Path) -> None:
    name = path.name.lower()
    if name in PROTECTED_DATABASES or "shorts.sqlite" in name:
        raise RuntimeError("The kids module will not open, overwrite, or delete the Shorts Desk database.")
    if path.suffix.lower() != ".sqlite":
        raise RuntimeError("The kids database file must end in .sqlite.")


def open_kids_db(path: Path) -> sqlite3.Connection:
    assert_kids_database(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS episodes (
          id TEXT PRIMARY KEY,
          format TEXT NOT NULL,
          status TEXT NOT NULL,
          frames_done INTEGER NOT NULL,
          frames_total INTEGER NOT NULL,
          output_name TEXT NOT NULL,
          created_at TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS frames (
          episode_id TEXT NOT NULL,
          frame_index INTEGER NOT NULL,
          bytes INTEGER NOT NULL,
          PRIMARY KEY (episode_id, frame_index)
        )
        """
    )
    connection.commit()
    return connection
