"""HIVE: a local, provenance-aware document index.

This module stores source text and metadata in SQLite. Search results always
carry source IDs and line numbers so users can verify the original material.
It does not fetch remote content, infer facts, or train a model.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import sqlite3
from typing import Any


_TOKEN = re.compile(r"[\w'-]+", re.UNICODE)
MAX_SOURCE_CONTENT_BYTES = 10 * 1024 * 1024
MAX_METADATA_BYTES = 64 * 1024
MAX_SOURCE_ID_CHARS = 128
MAX_TITLE_CHARS = 200
MAX_SOURCE_TYPE_CHARS = 48
MAX_TIMESTAMP_CHARS = 40
MAX_QUERY_CHARS = 4096
MAX_QUERY_TERMS = 64
_RFC3339 = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"([.][0-9]{1,6})?(Z|[+-]([01][0-9]|2[0-3]):[0-5][0-9])$"
)


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant: {value}")


def _tokens(value: str) -> list[str]:
    return [item.casefold() for item in _TOKEN.findall(value)]


@dataclass(frozen=True)
class Source:
    source_id: str
    title: str
    source_type: str
    observed_at: str
    content: str
    metadata: dict[str, Any]


class HiveKnowledgeBase:
    """Small local knowledge base with auditable, line-level search results."""

    def __init__(self, path: str | Path = "hive_knowledge.db"):
        self.path = str(path)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS hive_sources (
                source_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                source_type TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                ingested_at TEXT NOT NULL
            )
        """)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "HiveKnowledgeBase":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def add_document(
        self,
        source_id: str,
        title: str,
        content: str,
        source_type: str = "document",
        observed_at: str | None = None,
        metadata: dict[str, Any] | None = None,
        replace_existing: bool = False,
    ) -> dict[str, Any]:
        """Add a source; replacement requires an explicit opt-in flag."""
        values = (source_id, title, content, source_type)
        if any(not isinstance(value, str) or not value.strip() for value in values):
            raise ValueError("source_id, title, content and source_type are required")
        source_id, title, source_type = source_id.strip(), title.strip(), source_type.strip()
        if len(source_id) > MAX_SOURCE_ID_CHARS:
            raise ValueError("source_id exceeds 128 characters")
        if len(title) > MAX_TITLE_CHARS:
            raise ValueError("title exceeds 200 characters")
        if len(source_type) > MAX_SOURCE_TYPE_CHARS:
            raise ValueError("source_type exceeds 48 characters")
        if len(content.encode("utf-8")) > MAX_SOURCE_CONTENT_BYTES:
            raise ValueError("content exceeds 10 MiB UTF-8")
        timestamp = observed_at or datetime.now(timezone.utc).isoformat()
        if (not isinstance(timestamp, str) or len(timestamp) > MAX_TIMESTAMP_CHARS
                or not _RFC3339.fullmatch(timestamp)):
            raise ValueError("observed_at must be a bounded RFC 3339 timestamp with timezone")
        try:
            parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("observed_at must be a valid timezone-aware ISO date/time") from exc
        if parsed_timestamp.tzinfo is None:
            raise ValueError("observed_at must include a timezone")
        timestamp = parsed_timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if metadata is not None and not isinstance(metadata, dict):
            raise ValueError("metadata must be an object")
        if type(replace_existing) is not bool:
            raise ValueError("replace_existing must be a boolean")
        try:
            metadata_json = json.dumps(
                metadata or {}, ensure_ascii=False, sort_keys=True, allow_nan=False
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("metadata must contain finite JSON-compatible values") from exc
        if len(metadata_json.encode("utf-8")) > MAX_METADATA_BYTES:
            raise ValueError("metadata exceeds 64 KiB UTF-8")
        values = (source_id, title, source_type, timestamp,
                  content, metadata_json, datetime.now(timezone.utc).isoformat())
        if replace_existing:
            self.db.execute("""
                INSERT INTO hive_sources
                  (source_id,title,source_type,observed_at,content,metadata_json,ingested_at)
                VALUES (?,?,?,?,?,?,?)
                ON CONFLICT(source_id) DO UPDATE SET
                  title=excluded.title,
                  source_type=excluded.source_type,
                  observed_at=excluded.observed_at,
                  content=excluded.content,
                  metadata_json=excluded.metadata_json,
                  ingested_at=excluded.ingested_at
            """, values)
        else:
            try:
                self.db.execute("""
                    INSERT INTO hive_sources
                      (source_id,title,source_type,observed_at,content,metadata_json,ingested_at)
                    VALUES (?,?,?,?,?,?,?)
                """, values)
            except sqlite3.IntegrityError as exc:
                exists = self.db.execute(
                    "SELECT 1 FROM hive_sources WHERE source_id=?", (source_id,)
                ).fetchone()
                if exists is not None:
                    raise FileExistsError(
                        f"HIVE source already exists: {source_id}; use replace_existing=True only for an intentional re-index"
                    ) from exc
                raise
        self.db.commit()
        return {"source_id": source_id.strip(), "title": title.strip(),
                "line_count": len(content.splitlines()), "status": "indexed"}

    def verify(self) -> dict[str, Any]:
        """Audit SQLite integrity and bounded HIVE record invariants without exposing content."""
        issues: list[str] = []
        try:
            checks = [row[0] for row in self.db.execute("PRAGMA quick_check")]
            if checks != ["ok"]:
                issues.append("sqlite_integrity")
        except sqlite3.DatabaseError:
            issues.append("sqlite_integrity")
            checks = []

        checked = 0
        try:
            rows = self.db.execute(
                "SELECT source_id, title, source_type, observed_at, content, metadata_json FROM hive_sources"
            )
            for row in rows:
                checked += 1
                try:
                    if not row["source_id"] or len(row["source_id"]) > MAX_SOURCE_ID_CHARS:
                        raise ValueError
                    if not row["title"] or len(row["title"]) > MAX_TITLE_CHARS:
                        raise ValueError
                    if not row["source_type"] or len(row["source_type"]) > MAX_SOURCE_TYPE_CHARS:
                        raise ValueError
                    if len(row["content"].encode("utf-8")) > MAX_SOURCE_CONTENT_BYTES:
                        raise ValueError
                    if not _RFC3339.fullmatch(row["observed_at"]):
                        raise ValueError
                    timestamp = datetime.fromisoformat(row["observed_at"].replace("Z", "+00:00"))
                    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                        raise ValueError
                    metadata = json.loads(row["metadata_json"], parse_constant=_reject_json_constant)
                    if not isinstance(metadata, dict) or len(row["metadata_json"].encode("utf-8")) > MAX_METADATA_BYTES:
                        raise ValueError
                except (AttributeError, TypeError, ValueError, UnicodeError, json.JSONDecodeError):
                    issues.append("record_invariant")
                    break
        except sqlite3.DatabaseError:
            issues.append("source_table")

        return {
            "status": "ok" if not issues else "failed",
            "source_count_checked": checked,
            "issue_count": len(issues),
            "issues": sorted(set(issues)),
        }

    def get_source(self, source_id: str) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT * FROM hive_sources WHERE source_id=?", (source_id,)
        ).fetchone()
        if row is None:
            return None
        return self._as_source(row)

    def list_sources(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT * FROM hive_sources ORDER BY ingested_at DESC"
        ).fetchall()
        return [self._as_source(row, include_content=False) for row in rows]

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Rank matching lines and return exact source/line provenance."""
        if not isinstance(query, str):
            raise ValueError("query must be text")
        if len(query) > MAX_QUERY_CHARS:
            raise ValueError("query exceeds 4096 characters")
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer between 1 and 100")
        terms = list(dict.fromkeys(_tokens(query)))
        if len(terms) > MAX_QUERY_TERMS:
            raise ValueError("query exceeds 64 unique search terms")
        if not terms:
            return []

        rows = self.db.execute("SELECT * FROM hive_sources")
        hits: list[dict[str, Any]] = []
        for row in rows:
            source = self._as_source(row)
            for line_number, line in enumerate(source["content"].splitlines(), 1):
                line_terms = _tokens(line)
                if not line_terms:
                    continue
                counts = Counter(line_terms)
                matched = [term for term in terms if counts[term]]
                if not matched:
                    continue
                score = sum(counts[term] for term in matched) / len(terms)
                hits.append({
                    "source_id": source["source_id"],
                    "title": source["title"],
                    "source_type": source["source_type"],
                    "observed_at": source["observed_at"],
                    "line": line_number,
                    "excerpt": line.strip()[:500],
                    "matched_terms": matched,
                    "score": round(score, 3),
                    "evidence_class": "SOURCE_TEXT",
                    "metadata": source["metadata"],
                })
        hits.sort(key=lambda item: (-item["score"], item["title"], item["line"]))
        return hits[:limit]

    @staticmethod
    def _as_source(row: sqlite3.Row, include_content: bool = True) -> dict[str, Any]:
        result = {
            "source_id": row["source_id"],
            "title": row["title"],
            "source_type": row["source_type"],
            "observed_at": row["observed_at"],
            "metadata": json.loads(row["metadata_json"]),
        }
        if include_content:
            result["content"] = row["content"]
        return result
