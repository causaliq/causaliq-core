"""Functional tests for two connections writing one token cache.

The unit tests exercise a stale dictionary inside one connection; these
open two connections to the same file, which is what two workflow jobs or
two processes do when they share a cache.
"""

from pathlib import Path

from causaliq_core.cache import TokenCache


# A file-backed cache is moved into write-ahead logging when opened.
def test_file_cache_uses_write_ahead_logging(tmp_path: Path) -> None:
    with TokenCache(tmp_path / "cache.db") as cache:
        row = cache.conn.execute("PRAGMA journal_mode").fetchone()

    assert str(row[0]).lower() == "wal"


# Two connections agree on a token that neither dictionary held.
def test_two_connections_share_a_new_token(tmp_path: Path) -> None:
    db_path = tmp_path / "shared.db"
    first = TokenCache(db_path)
    second = TokenCache(db_path)
    first.open()
    second.open()

    try:
        first_id = first.get_or_create_token("network")
        second_id = second.get_or_create_token("network")
    finally:
        first.close()
        second.close()

    assert first_id == second_id
    with TokenCache(db_path) as cache:
        assert cache.token_count() == 1


# A connection resolves a token another connection added after it opened.
def test_second_connection_resolves_an_existing_token(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "shared.db"
    first = TokenCache(db_path)
    second = TokenCache(db_path)
    first.open()
    second.open()

    try:
        expected = first.get_or_create_token("alpha")
        second.get_or_create_token("beta")
        assert second.get_or_create_token("alpha") == expected
    finally:
        first.close()
        second.close()

    with TokenCache(db_path) as cache:
        assert cache.token_count() == 2
