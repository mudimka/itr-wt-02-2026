import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def test_it_deletes_user() -> None:
    repository = InMemoryUsersRepository()
    user = User(UUID.random(), "ivan", Name("Ivan", "Ivanov"))
    repository.save(user)

    repository.delete(user.uuid)

    with pytest.raises(UserNotFoundException, match=f"User not found: {user.uuid}"):
        repository.get(user.uuid)


def test_it_throws_an_exception_when_deleting_unknown_user() -> None:
    repository = InMemoryUsersRepository()
    uuid = UUID.random()

    with pytest.raises(UserNotFoundException, match=f"User not found: {uuid}"):
        repository.delete(uuid)
