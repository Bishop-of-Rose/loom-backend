from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_session
from ..core.dependencies import get_current_user
from ..models import User
from ..schemas import VoteBase
from ..services import vote_get, vote_toggle

router = APIRouter(
    prefix='/vote',
    tags=['Vote'],
)

@router.get('')
async def get_vote(
    target: VoteBase,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    return await vote_get(target, current_user, session)

@router.put('')
async def toggle_vote(
    target: VoteBase,
    choice: Literal['LIKE', 'DISLIKE'] | None = None,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    return await vote_toggle(target, choice, current_user, session)