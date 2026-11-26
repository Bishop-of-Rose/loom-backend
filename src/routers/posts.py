from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_session
from ..core.dependencies import get_current_user
from ..models import User
from ..schemas import PostCreate, PostResponse, PostUpdate
from ..services import post_create, post_update, post_delete

router = APIRouter(prefix='/posts', tags=['Posts'])

@router.post('', status_code=status.HTTP_201_CREATED, response_model=PostResponse)
async def create_post(
    post: PostCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await post_create(post, current_user, session)

@router.put('/{post_id}', response_model=PostResponse)
async def update_post(
    post_id: UUID,
    edit: PostUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await post_update(post_id, edit, current_user, session)

@router.delete('/{post_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await post_delete(post_id, current_user, session)