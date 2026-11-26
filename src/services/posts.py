from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Post, User
from ..schemas import PostCreate, PostUpdate

async def post_create(
    post: PostCreate,
    current_user: User,
    session: AsyncSession,
) -> Post:
    post = Post(**post.model_dump())
    post.author_id = current_user.id

    session.add(post)
    await session.commit()
    await session.refresh(post)
    return post

async def post_update(
    post_id: UUID,
    edit: PostUpdate,
    current_user: User,
    session: AsyncSession,
)  -> Post:
    post = await session.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Post not found'
        )

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Unauthorised to update this post',
        )

    edit = edit.model_dump(exclude_unset=True)
    for field in edit:
        setattr(post, field, edit[field])

    await session.commit()
    await session.refresh(post)
    return post

async def post_delete(
    post_id: UUID,
    current_user: User,
    session: AsyncSession,
) -> None:
    post = await session.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Post not found'
        )

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Unauthorised to delete this post',
        )

    await session.delete(post)
    await session.commit()