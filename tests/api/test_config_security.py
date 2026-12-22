import asyncio

import pytest
from fastapi import HTTPException
from jose import jwt

from app.api import deps
from app.core.config import _secret_key_for_environment, settings


def test_production_requires_explicit_secret():
    with pytest.raises(RuntimeError, match="must be configured"):
        _secret_key_for_environment({"NEXRA_ENV": "production"})


def test_production_rejects_short_secret():
    with pytest.raises(RuntimeError, match="at least 32"):
        _secret_key_for_environment(
            {"NEXRA_ENV": "production", "SECRET_KEY": "short"}
        )


def test_production_accepts_strong_explicit_secret():
    secret = "s" * 32
    assert _secret_key_for_environment(
        {"NEXRA_ENV": "production", "SECRET_KEY": secret}
    ) == secret


def test_development_uses_random_secret_not_static_default():
    first = _secret_key_for_environment({"NEXRA_ENV": "development"})
    second = _secret_key_for_environment({"NEXRA_ENV": "development"})
    assert len(first) >= 32
    assert first != second
    assert first != "nexra-dev-secret"


def test_jwt_with_malformed_subject_is_rejected_before_database_lookup():
    token = jwt.encode(
        {"sub": "not-an-integer", "role": "team_member"},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    class Database:
        called = False

        async def get(self, *_args):
            self.called = True
            return None

    database = Database()
    with pytest.raises(HTTPException) as error:
        asyncio.run(deps.get_current_user(token=token, db=database))

    assert error.value.status_code == 401
    assert database.called is False
