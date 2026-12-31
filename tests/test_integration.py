import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def db():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to a migrated disposable database")
    engine = create_engine(url)
    try:
        with engine.connect() as conn:
            conn.begin()
            yield conn
    finally:
        engine.dispose()


def test_constraints(db):
    a, b = sorted(db.scalars(text("INSERT INTO users (tg_id) VALUES (101),(102) RETURNING id")))
    team = db.scalar(
        text("INSERT INTO teams (owner_id,name) VALUES (:a,'test') RETURNING id"), {"a": a}
    )
    params = {"a": a, "b": b, "team": team}

    def reject(sql, name):
        with pytest.raises(IntegrityError) as error, db.begin_nested():
            db.execute(text(sql), params)
        assert error.value.orig.diag.constraint_name == name

    social = "INSERT INTO social_matches (user1_id,user2_id,status) VALUES "
    reject(social + "(:a,:b,'invalid')", "ck_social_matches_status")
    reject(social + "(:b,:a,'active')", "ck_social_matches_order")
    db.execute(text(social + "(:a,:b,'closed')"), params)
    reject(
        "INSERT INTO social_likes (from_user_id,to_user_id) VALUES (:a,:a)",
        "ck_social_likes_no_self",
    )
    join = "INSERT INTO team_members (team_id,user_id) VALUES (:team,:b)"
    db.execute(text(join), params)
    reject(join, "uq_team_members_one_active")
    db.execute(text("UPDATE team_members SET left_at=now() WHERE team_id=:team"), params)
    db.execute(text(join), params)


async def test_redis_connection():
    from redis.asyncio import Redis

    url = os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Set TEST_REDIS_URL to a disposable Redis")
    async with Redis.from_url(url) as client:
        assert await client.ping()


def test_upgrade_with_existing_matches(db):
    from alembic.config import Config
    from alembic.migration import MigrationContext
    from alembic.operations import Operations
    from alembic.script import ScriptDirectory

    revision = ScriptDirectory.from_config(Config("alembic.ini")).get_revision("a6c231ae8701")
    # Use the fixture transaction so even the schema changes are rolled back.
    with Operations.context(MigrationContext.configure(db)):
        revision.module.downgrade()
        a, b, c = sorted(
            db.scalars(text("INSERT INTO users (tg_id) VALUES (201),(202),(203) RETURNING id"))
        )
        db.execute(
            text(
                "INSERT INTO social_matches (user1_id,user2_id,status) "
                "VALUES (:a,:b,'active'),(:a,:c,'closed')"
            ),
            {"a": a, "b": b, "c": c},
        )
        rows = text("SELECT * FROM social_matches WHERE user1_id=:a ORDER BY id")
        before = db.execute(rows, {"a": a}).all()
        with pytest.raises(IntegrityError) as error, db.begin_nested():
            db.execute(
                text("UPDATE social_matches SET status='legacy' WHERE user1_id=:a"), {"a": a}
            )
            revision.module.upgrade()
        assert error.value.orig.diag.constraint_name == "ck_social_matches_status"
        revision.module.upgrade()
        assert db.execute(rows, {"a": a}).all() == before
