import json

import pytest

from blog.http.actions.users.create_user import CreateUser
from blog.repositories.users.in_memory import InMemoryUsersRepository
from tests.http.helpers import make_request


def create(body: object) -> tuple[int, dict[str, object], InMemoryUsersRepository]:
    repository = InMemoryUsersRepository()
    response = CreateUser(repository).handle(make_request("POST", "/users/create", body=body))
    return response.status, json.loads(response.body()), repository


def test_it_creates_user() -> None:
    status, body, repository = create(
        {"username": "ivan", "first_name": "Ivan", "last_name": "Nikitin"}
    )

    assert status == 200
    assert body["success"] is True
    assert repository.get_by_username("ivan").name.first_name == "Ivan"


@pytest.mark.parametrize("username", [5, ["a"]], ids=["number", "list"])
def test_it_returns_400_when_username_is_not_a_string(username: object) -> None:
    status, body, _ = create({"username": username, "first_name": "Ivan", "last_name": "Nikitin"})

    assert status == 400
    assert body == {"success": False, "reason": "Field must be a string: username"}


def test_it_returns_400_when_first_name_is_not_a_string() -> None:
    status, body, _ = create({"username": "ivan", "first_name": 7, "last_name": "Nikitin"})

    assert status == 400
    assert body == {"success": False, "reason": "Field must be a string: first_name"}
