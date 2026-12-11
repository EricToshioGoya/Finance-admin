"""Request-scoped dependencies shared by every router."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session as DbSession


def get_db(request: Request) -> Iterator[DbSession]:
    """One transaction per request: commit on success, roll back on any error."""
    db: DbSession = request.app.state.session_factory()
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


# scope="function": the transaction ends before the response is sent.
Db = Annotated[DbSession, Depends(get_db, scope="function")]
