import json

from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.http.helpers import make_request


def make_repository() -> InMemoryUsersRepository:
    repository = InMemoryUsersRepository()
    repository.save(User(UUID.random(), "ivan", Name("Ivan", "Nikitin")))
    return repository


def test_it_returns_error_response_if_no_username_provided() -> None:
    action = DeleteUser(make_repository())

    response = action.handle(make_request("DELETE", "/users/delete"))

    assert response.status == 400
    assert json.loads(response.body()) == {
        "success": False,
        "reason": "No such query param in the request: username",
    }


def test_it_returns_error_response_if_user_not_found() -> None:
    action = DeleteUser(make_repository())

    response = action.handle(make_request("DELETE", "/users/delete", query="username=petr"))

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: petr"}


def test_it_returns_successful_response_and_deletes_user() -> None:
    action = DeleteUser(make_repository())

    response = action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    assert response.status == 200
    assert json.loads(response.body()) == {"success": True, "data": {}}


def test_it_returns_404_on_repeated_delete() -> None:
    action = DeleteUser(make_repository())
    action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    response = action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: ivan"}


def test_deleted_user_is_not_found_by_show_action() -> None:
    repository = make_repository()
    DeleteUser(repository).handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    response = FindByUsername(repository).handle(
        make_request("GET", "/users/show", query="username=ivan")
    )

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: ivan"}
