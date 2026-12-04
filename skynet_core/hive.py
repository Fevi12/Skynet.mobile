"""HIVE: a local, provenance-aware document index.

This module stores source text and metadata in SQLite. Search results always
carry source IDs and line numbers so users can verify the original material.
It does not fetch remote content, infer facts, or train a model.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import sqlite3
from typing import Any


_TOKEN = re.compile(r"[\w'-]+", re.UNICODE)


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
        timestamp = observed_at or datetime.now(timezone.utc).isoformat()
        if not isinstance(timestamp, str) or not timestamp.strip():
            raise ValueError("observed_at must be a non-empty ISO date/time string")
        if metadata is not None and not isinstance(metadata, dict):
            raise ValueError("metadata must be an object")
        if type(replace_existing) is not bool:
            raise ValueError("replace_existing must be a boolean")
        source_id = source_id.strip()
        if not replace_existing and self.db.execute(
                "SELECT 1 FROM hive_sources WHERE source_id=?", (source_id,)
        ).fetchone() is not None:
            raise FileExistsError(
                f"HIVE source already exists: {source_id}; use replace_existing=True only for an intentional re-index"
            )
        metadata_json = json.dumps(metadata or {}, ensure_ascii=False, sort_keys=True)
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
        """, (source_id, title.strip(), source_type.strip(), timestamp,
              content, metadata_json, datetime.now(timezone.utc).isoformat()))
        self.db.commit()
        return {"source_id": source_id.strip(), "title": title.strip(),
                "line_count": len(content.splitlines()), "status": "indexed"}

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
        terms = list(dict.fromkeys(_tokens(query)))
        if not terms:
            return []
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer between 1 and 100")

        rows = self.db.execute("SELECT * FROM hive_sources").fetchall()
        hits: list[dict[str, Any]] = []
        for row in rows:
            source = self._as_source(row)
            for line_number, line in enumerate(source["content"].splitlines(), 1):
                line_terms = _tokens(line)
                if not line_terms:
                    continue
                counts = {term: line_terms.count(term) for term in terms}
                matched = [term for term, count in counts.items() if count]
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
