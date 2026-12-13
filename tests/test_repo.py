from datetime import timedelta

import pytest

pytest.importorskip("sqlalchemy")

from sqlalchemy import update  # noqa: E402

from db.models import AssessmentRow, SessionRow, utcnow  # noqa: E402
from db.repo import Repository  # noqa: E402


@pytest.fixture()
def repo(tmp_path):
    r = Repository(f"sqlite:///{tmp_path}/test.db", session_ttl_hours=24)
    r.init_db()
    return r


def test_session_roundtrip_and_overwrite(repo):
    assert repo.get_session("u") is None
    repo.save_session("u", "age", "ar", {"answers": {"sex": "male"}})
    s = repo.get_session("u")
    assert (s.state, s.lang, s.data) == ("age", "ar", {"answers": {"sex": "male"}})
    repo.save_session("u", "sex", "en", {"answers": {}})
    assert repo.get_session("u").state == "sex"
    repo.delete_session("u")
    assert repo.get_session("u") is None


def test_expired_session_is_dropped(repo):
    repo.save_session("u", "age", "en", {})
    with repo._maker() as db, db.begin():
        db.execute(update(SessionRow).values(updated_at=utcnow() - timedelta(hours=48)))
    assert repo.get_session("u") is None


def test_prune_expired(repo):
    repo.save_session("old", "age", "en", {})
    repo.save_session("new", "age", "en", {})
    with repo._maker() as db, db.begin():
        db.execute(update(SessionRow).where(SessionRow.user_hash == "old").values(updated_at=utcnow() - timedelta(hours=48)))
    assert repo.prune_expired() == 1 and repo.get_session("new") is not None


def test_assessments_count_history_and_lang(repo):
    for lvl in ("LOW", "HIGH"):
        repo.add_assessment("u", lvl, lvl, 1.0, "am", {"symptoms": []})
    assert repo.count_recent("u") == 2 and repo.count_recent("other") == 0
    assert [h.risk_level for h in repo.history("u")] == ["HIGH", "LOW"]
    assert repo.last_lang("u") == "am" and repo.last_lang("nobody") is None


def test_old_assessments_do_not_count_toward_limit(repo):
    repo.add_assessment("u", "LOW", "LOW", 0, "en", {})
    with repo._maker() as db, db.begin():
        db.execute(update(AssessmentRow).values(created_at=utcnow() - timedelta(hours=30)))
    assert repo.count_recent("u", 24) == 0


def test_delete_user_removes_everything(repo):
    repo.add_assessment("u", "LOW", "LOW", 0, "en", {})
    repo.save_session("u", "age", "en", {})
    repo.add_assessment("keep", "LOW", "LOW", 0, "en", {})
    assert repo.delete_user("u") == 2
    assert repo.history("u") == [] and repo.get_session("u") is None
    assert len(repo.history("keep")) == 1


def test_stats(repo):
    repo.add_assessment("a", "LOW", "LOW", 0, "en", {})
    repo.add_assessment("a", "HIGH", "HIGH", 0, "en", {})
    repo.add_assessment("b", "MODERATE", "LOW", 0, "en", {})
    assert repo.stats() == {"total": 3, "users": 2, "low": 1, "mod": 1, "high": 1}
