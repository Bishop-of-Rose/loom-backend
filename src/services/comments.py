from uuid import UUID

from asyncpg.exceptions import ForeignKeyViolationError
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Comment, User
from ..schemas import CommentCreate, CommentUpdate

async def comment_create(
    comment: CommentCreate,
    current_user: User,
    session: AsyncSession,
) -> Comment:
    comment = Comment(**comment.model_dump())
    comment.author_id = current_user.id

    try:
        session.add(comment)
        await session.commit()
        await session.refresh(comment)

    except IntegrityError as e:
        if isinstance(getattr(e.orig, '__cause__', None), ForeignKeyViolationError):
            ref = 'post' if comment.commented is not None else 'comment'
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'Comment reference {ref} not found',
            )

    return comment

async def comment_update(
    comment_id: UUID,
    edit: CommentUpdate,
    current_user: User,
    session: AsyncSession,
) -> Comment:
    comment = await session.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Comment not found'
        )

    if comment.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Unauthorised to update comment',
        )

    comment.content = edit.content
    await session.commit()
    await session.refresh(comment)
    return comment

async def comment_delete(
    comment_id: UUID,
    current_user: User,
    session: AsyncSession,
) -> None:
    comment = await session.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Comment not found'
        )

    if comment.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Unauthorised to delete comment',
        )

    await session.delete(comment)
    await session.commit()