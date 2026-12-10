from http import HTTPStatus
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

# ---------- POST /users/ ----------


def test_create_user(client):
    response = client.post(
        '/users/',
        json={
            'username': 'alice',
            'email': 'alice@example.com',
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        'id': 1,
        'username': 'alice',
        'email': 'alice@example.com',
    }


def test_create_user_duplicate_username(client, user):
    response = client.post(
        '/users/',
        json={
            'username': user.username,
            'email': 'outro@example.com',
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Email or Username already exists'}


def test_create_user_duplicate_email(client, user):
    response = client.post(
        '/users/',
        json={
            'username': 'outro',
            'email': user.email,
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Email or Username already exists'}


def test_create_user_integrity_error(client):
    # O select prévio normalmente evita o conflito; aqui simulamos a
    # condição de corrida (outro request grava entre o select e o commit).
    with patch.object(
        Session,
        'commit',
        side_effect=IntegrityError('stmt', {}, Exception('unique')),
    ):
        response = client.post(
            '/users/',
            json={
                'username': 'alice',
                'email': 'alice@example.com',
                'password': 'secret',
            },
        )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Email already exists'}


# ---------- GET /users/ ----------


def test_read_users(client, user, token):
    response = client.get(
        '/users/', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'users': [
            {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            }
        ],
    }


def test_read_users_with_skip_and_limit(client, user, other_user, token):
    headers = {'Authorization': f'Bearer {token}'}

    response = client.get('/users/?skip=0&limit=1', headers=headers)
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['users']) == 1

    response = client.get('/users/?skip=1&limit=1', headers=headers)
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['users']) == 1

    response = client.get('/users/?skip=2&limit=1', headers=headers)
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'users': []}


def test_read_users_without_token(client):
    response = client.get('/users/')

    assert response.status_code == HTTPStatus.UNAUTHORIZED


# ---------- GET /users/{user_id} ----------


def test_read_user(client, user):
    response = client.get(f'/users/{user.id}')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': user.id,
        'username': user.username,
        'email': user.email,
    }


def test_read_user_not_found(client):
    response = client.get('/users/999')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'User not found'}


# ---------- PUT /users/{user_id} ----------


def test_update_user(client, user, token):
    response = client.put(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'bob',
            'email': 'bob@example.com',
            'password': 'mynewpassword',
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': user.id,
        'username': 'bob',
        'email': 'bob@example.com',
    }


def test_update_user_wrong_user(client, other_user, token):
    response = client.put(
        f'/users/{other_user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'bob',
            'email': 'bob@example.com',
            'password': 'mynewpassword',
        },
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Not enough permissions'}


def test_update_user_integrity_error(client, user, token):
    # Cria o "fausto"
    client.post(
        '/users/',
        json={
            'username': 'fausto',
            'email': 'fausto@example.com',
            'password': 'secret',
        },
    )

    # Tenta renomear o usuário logado para um username que já existe
    response = client.put(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'fausto',
            'email': 'bob@example.com',
            'password': 'mynewpassword',
        },
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Email already exists'}


# ---------- DELETE /users/{user_id} ----------


def test_delete_user(client, user, token):
    response = client.delete(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'User deleted'}


def test_delete_user_wrong_user(client, other_user, token):
    response = client.delete(
        f'/users/{other_user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Not enough permissions'}
