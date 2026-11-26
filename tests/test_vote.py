from typing import Literal, Any

import pytest
from httpx2 import AsyncClient

@pytest.mark.parametrize('choice', [
    'LIKE',
    'DISLIKE'
])
async def test_create_vote_success(
    client: AsyncClient,
    auth_header: dict[str, str],
    created_post: dict[str, Any],
    choice: Literal['LIKE', 'DISLIKE']
):
    target = {'post_id': created_post['id']}
    res = await client.put(f'/vote?choice={choice}', headers=auth_header, json=target)
    assert res.status_code == 200
    assert res.json().get('message') == f'{choice} successfully created'

@pytest.mark.parametrize('choice', [
    'LIKE',
    'DISLIKE'
])
async def test_update_vote_success(
    client: AsyncClient,
    auth_header: dict[str, str],
    created_voted_post: tuple[dict[str, Any], Literal['LIKE', 'DISLIKE']],
    choice: Literal['LIKE', 'DISLIKE']
):
    target = {'post_id': created_voted_post[0]['id']}
    res = await client.put(f'/vote?choice={choice}', headers=auth_header, json=target)
    assert res.status_code == 200
    assert res.json().get('message') == f'{created_voted_post[1]} successfully updated to {choice}'

async def test_delete_vote_success(
    client: AsyncClient,
    auth_header: dict[str, str],
    created_voted_post: tuple[dict[str, Any], Literal['LIKE', 'DISLIKE']],
):
    target = {'post_id': created_voted_post[0]['id']}
    res = await client.put('/vote', headers=auth_header, json=target)
    assert res.status_code == 200
    assert res.json().get('message') == f'{created_voted_post[1]} successfully deleted'