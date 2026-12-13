"""Database access layer (synchronous SQLAlchemy 2.0; call via asyncio.to_thread)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import create_engine, delete, distinct, func, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from db.models import AssessmentRow, Base, SessionRow, utcnow


@dataclass
class SessionData:
    """Plain (detached) view of a questionnaire session."""

    user_hash: str
    state: str
    lang: str
    data: dict[str, Any]


@dataclass
class HistoryItem:
    created_at: datetime
    risk_level: str


class Repository:
    """All persistence operations."""

    def __init__(self, db_url: str, session_ttl_hours: int = 24) -> None:
        url = make_url(db_url)
        kwargs: dict[str, Any] = {"future": True, "pool_pre_ping": True}
        if not url.drivername.startswith("sqlite"):
            # Serverless Postgres (e.g. Neon) closes idle connections: recycle them quickly.
            kwargs["pool_recycle"] = 240
        if url.drivername.startswith("sqlite"):
            kwargs["connect_args"] = {"check_same_thread": False}
            if url.database and url.database != ":memory:":
                folder = os.path.dirname(os.path.abspath(url.database))
                os.makedirs(folder, exist_ok=True)
        self.engine = create_engine(db_url, **kwargs)
        self._maker = sessionmaker(self.engine, expire_on_commit=False)
        self._ttl = timedelta(hours=session_ttl_hours)

    def init_db(self) -> None:
        """Create tables if they do not exist and drop expired sessions."""
        Base.metadata.create_all(self.engine)
        self.prune_expired()

    # ---- sessions -------------------------------------------------------
    def get_session(self, user_hash: str) -> SessionData | None:
        with self._maker() as db, db.begin():
            row = db.get(SessionRow, user_hash)
            if row is None:
                return None
            if utcnow() - row.updated_at > self._ttl:
                db.delete(row)
                return None
            return SessionData(row.user_hash, row.state, row.lang, dict(row.data or {}))

    def save_session(self, user_hash: str, state: str, lang: str, data: dict[str, Any]) -> None:
        with self._maker() as db, db.begin():
            row = db.get(SessionRow, user_hash)
            if row is None:
                db.add(SessionRow(user_hash=user_hash, state=state, lang=lang, data=data, updated_at=utcnow()))
            else:
                row.state, row.lang, row.data, row.updated_at = state, lang, data, utcnow()

    def delete_session(self, user_hash: str) -> None:
        with self._maker() as db, db.begin():
            db.execute(delete(SessionRow).where(SessionRow.user_hash == user_hash))

    def prune_expired(self) -> int:
        cutoff = utcnow() - self._ttl
        with self._maker() as db, db.begin():
            return db.execute(delete(SessionRow).where(SessionRow.updated_at < cutoff)).rowcount or 0

    # ---- assessments ----------------------------------------------------
    def add_assessment(
        self,
        user_hash: str,
        risk_level: str,
        rule_level: str,
        score: float,
        lang: str,
        answers: dict[str, Any],
    ) -> None:
        with self._maker() as db, db.begin():
            db.add(
                AssessmentRow(
                    user_hash=user_hash,
                    risk_level=risk_level,
                    rule_level=rule_level,
                    score=score,
                    lang=lang,
                    answers=answers,
                )
            )

    def count_recent(self, user_hash: str, hours: int = 24) -> int:
        since = utcnow() - timedelta(hours=hours)
        with self._maker() as db:
            stmt = (
                select(func.count())
                .select_from(AssessmentRow)
                .where(AssessmentRow.user_hash == user_hash, AssessmentRow.created_at >= since)
            )
            return int(db.execute(stmt).scalar_one())

    def history(self, user_hash: str, limit: int = 10) -> list[HistoryItem]:
        with self._maker() as db:
            stmt = (
                select(AssessmentRow.created_at, AssessmentRow.risk_level)
                .where(AssessmentRow.user_hash == user_hash)
                .order_by(AssessmentRow.created_at.desc())
                .limit(limit)
            )
            return [HistoryItem(c, r) for c, r in db.execute(stmt).all()]

    def last_lang(self, user_hash: str) -> str | None:
        with self._maker() as db:
            stmt = (
                select(AssessmentRow.lang)
                .where(AssessmentRow.user_hash == user_hash)
                .order_by(AssessmentRow.created_at.desc())
                .limit(1)
            )
            return db.execute(stmt).scalar_one_or_none()

    def delete_user(self, user_hash: str) -> int:
        """Erase everything stored for this user. Returns number of rows removed."""
        with self._maker() as db, db.begin():
            a = db.execute(delete(AssessmentRow).where(AssessmentRow.user_hash == user_hash)).rowcount or 0
            s = db.execute(delete(SessionRow).where(SessionRow.user_hash == user_hash)).rowcount or 0
            return a + s

    # ---- admin ------------------------------------------------------------
    def stats(self) -> dict[str, int]:
        """Anonymous aggregate counts."""
        with self._maker() as db:
            total = int(db.execute(select(func.count()).select_from(AssessmentRow)).scalar_one())
            users = int(db.execute(select(func.count(distinct(AssessmentRow.user_hash)))).scalar_one())
            by_level = dict(
                db.execute(select(AssessmentRow.risk_level, func.count()).group_by(AssessmentRow.risk_level)).all()
            )
        return {
            "total": total,
            "users": users,
            "low": int(by_level.get("LOW", 0)),
            "mod": int(by_level.get("MODERATE", 0)),
            "high": int(by_level.get("HIGH", 0)),
        }
