from http import HTTPStatus

from tests.conftest import TodoFactory


def test_create_todo(client, token):
    response = client.post(
        '/todos/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'title': 'Test Todo',
            'description': 'This is a test todo item.',
            'state': 'draft',
        },
    )
    assert response.status_code == HTTPStatus.CREATED

    data = response.json()
    assert data['id'] == 1
    assert data['title'] == 'Test Todo'
    assert data['description'] == 'This is a test todo item.'
    assert data['state'] == 'draft'
    assert 'created_at' in data
    assert 'updated_at' in data


def test_todos_should_return_5_todos(session, client, token, user):
    expected_todos = 5
    session.bulk_save_objects(
        TodoFactory.create_batch(expected_todos, user_id=user.id)
    )
    session.commit()

    response = client.get(
        '/todos/', headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_list_todos_pagination_should_return_2_todos(
    session, client, token, user
):
    expected_todos = 2
    session.bulk_save_objects(TodoFactory.create_batch(5, user_id=user.id))
    session.commit()

    response = client.get(
        '/todos/?offset=1&limit=2',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_list_todos_filter_title_should_return_5_todos(
    session, client, token, user
):
    expected_todos = 5
    session.bulk_save_objects(
        TodoFactory.create_batch(expected_todos, user_id=user.id, title='Todo')
    )
    session.commit()

    response = client.get(
        '/todos/?title=Todo',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_list_todos_filter_description_should_return_5_todos(
    session, client, token, user
):
    expected_todos = 5
    session.bulk_save_objects(
        TodoFactory.create_batch(
            expected_todos, user_id=user.id, description='Description'
        )
    )
    session.commit()

    response = client.get(
        '/todos/?description=Description',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_list_todos_filter_state_should_return_5_todos(
    session, client, token, user
):
    expected_todos = 5
    session.bulk_save_objects(
        TodoFactory.create_batch(expected_todos, user_id=user.id, state='done')
    )
    session.commit()

    response = client.get(
        '/todos/?state=done',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_combination_of_filters_should_return_5_todos(
    session, client, token, user
):
    expected_todos = 5
    session.bulk_save_objects(
        TodoFactory.create_batch(
            expected_todos,
            user_id=user.id,
            title='Todo',
            description='Description',
            state='done',
        )
    )
    session.commit()

    response = client.get(
        '/todos/?title=Todo&description=Description&state=done',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['todos']) == expected_todos


def test_delete_todo(session, client, user, token):
    todo = TodoFactory(user_id=user.id)
    session.add(todo)
    session.commit()
    session.refresh(todo)

    response = client.delete(
        f'/todos/{todo.id}', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Task has been deleted successfully'}


def test_delete_todo_error(client, token):
    response = client.delete(
        '/todos/9999', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Task not found'}


def test_patch_todo_error(client, token):
    response = client.patch(
        '/todos/10',
        json={},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Task not found'}


def test_patch_todo(session, client, user, token):
    todo = TodoFactory(user_id=user.id)
    session.add(todo)
    session.commit()

    response = client.patch(
        f'/todos/{todo.id}',
        json={'title': 'teste!'},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['title'] == 'teste!'


def test_patch_todo_keeps_unsent_fields(session, client, user, token):
    todo = TodoFactory(
        user_id=user.id,
        title='Original',
        description='Descrição original',
        state='draft',
    )
    session.add(todo)
    session.commit()

    response = client.patch(
        f'/todos/{todo.id}',
        json={'state': 'done'},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK

    data = response.json()
    assert data['title'] == 'Original'
    assert data['description'] == 'Descrição original'
    assert data['state'] == 'done'
    assert 'created_at' in data
    assert 'updated_at' in data


def test_get_todo(session, client, user, token):
    todo = TodoFactory(user_id=user.id)
    session.add(todo)
    session.commit()

    response = client.get(
        f'/todos/{todo.id}', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.OK

    data = response.json()
    assert data['id'] == todo.id
    assert 'created_at' in data
    assert 'updated_at' in data


def test_get_todo_not_found(client, token):
    response = client.get(
        '/todos/9999', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Task not found'}
