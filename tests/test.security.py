from datetime import datetime, timedelta, timezone
from http import HTTPStatus

from jwt import encode

from fast_zero.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from fast_zero.settings import settings


def test_password_hash_and_verify():
    hashed = get_password_hash('secret')

    assert hashed != 'secret'
    assert verify_password('secret', hashed)
    assert not verify_password('errada', hashed)


def test_get_current_user_invalid_token(client):
    # Cobre o `except DecodeError`
    response = client.get(
        '/users/', headers={'Authorization': 'Bearer token-invalido'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentilas'}
    assert response.headers['WWW-Authenticate'] == 'Bearer'


def test_get_current_user_token_without_sub(client):
    # Cobre o `if not subject_email`
    token = create_access_token({'foo': 'bar'})

    response = client.get(
        '/users/', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentilas'}


def test_get_current_user_user_not_found(client):
    # Token válido, mas o email não existe no banco
    token = create_access_token({'sub': 'naoexiste@example.com'})

    response = client.get(
        '/users/', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_get_current_user_expired_token(client, user):
    expired = encode(
        {
            'sub': user.email,
            'exp': datetime.now(timezone.utc) - timedelta(seconds=1),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    response = client.get(
        '/users/', headers={'Authorization': f'Bearer {expired}'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
