from typing import Literal

from asyncpg.exceptions import ForeignKeyViolationError
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import User, Vote
from ..schemas import VoteBase

async def vote_get(
    target: VoteBase,
    current_user: User,
    session: AsyncSession
) -> Literal['LIKE', 'DISLIKE'] | None:
    stmt = select(Vote).where(
        Vote.author_id == current_user.id,
        Vote.post_id == target.post_id,
        Vote.comment_id == target.comment_id,
    )
    vote = (await session.scalars(stmt)).one_or_none()
    if vote is None:
        return None

    return vote.type

async def vote_toggle(
    target: VoteBase,
    choice: Literal['LIKE', 'DISLIKE'] | None,
    current_user: User,
    session: AsyncSession
) -> dict[str, str]:
    stmt = select(Vote).where(
        Vote.author_id == current_user.id,
        Vote.post_id == target.post_id,
        Vote.comment_id == target.comment_id,
    )
    vote = (await session.scalars(stmt)).one_or_none()
    if vote is None:
        if choice is None:
            message = 'Vote already deleted or does not exist'

        else:
            vote = Vote(**target.model_dump(), author_id=current_user.id, type=choice)
            session.add(vote)
            message = f'{vote.type} successfully created'

    else:
        if choice is None:
            await session.delete(vote)
            message = f'{vote.type} successfully deleted'

        else:
            vote.type, choice = choice, vote.type
            message = f'{choice} successfully updated to {vote.type}'

    try:
        await session.commit()

    except IntegrityError as e:
        if isinstance(getattr(e.orig, '__cause__', None), ForeignKeyViolationError):
            ref = 'post' if target.post_id is not None else 'comment'
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'Vote reference {ref} not found',
            )

    return {'message': message}