from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_session
from ..core.dependencies import get_current_user
from ..models import User
from ..schemas import CommentCreate, CommentUpdate, CommentResponse
from ..services import comment_create, comment_update, comment_delete

router = APIRouter(
    prefix='/comments',
    tags=['Comments'],
)

@router.post('', status_code=status.HTTP_201_CREATED, response_model=CommentResponse)
async def create_comment(
    comment: CommentCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await comment_create(comment, current_user, session)

@router.put('/{comment_id}', response_model=CommentResponse)
async def update_comment(
    comment_id: UUID,
    edit: CommentUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await comment_update(comment_id, edit, current_user, session)

@router.delete('/{comment_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await comment_delete(comment_id, current_user, session)