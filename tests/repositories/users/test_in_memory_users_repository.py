import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User(UUID.random(), username, Name("Ivan", "Ivanov"))


def test_it_saves_and_finds_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()
    repository.save(user)

    found = repository.get(user.uuid)

    assert found == user


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    first = make_user("ivan")
    second = make_user("petr")
    repository.save(first)
    repository.save(second)

    found = repository.get_by_username("petr")

    assert found == second


def test_it_throws_an_exception_when_user_not_found_by_username() -> None:
    repository = InMemoryUsersRepository()

    # match проверяет текст как регулярное выражение (re.search). В тексте "User not found:
    # nobody" только буквы, пробелы и двоеточие, это не спецсимволы регулярок, поэтому
    # экранировать (re.escape) не нужно. Для текста с точкой, скобками или плюсом пришлось бы.
    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")


def test_it_throws_an_exception_when_user_not_found_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    uuid = UUID.random()

    # В строке UUID только шестнадцатеричные цифры и дефисы вне квадратных скобок: для
    # регулярки это обычные символы, поэтому текст тоже можно не экранировать.
    with pytest.raises(UserNotFoundException, match=f"User not found: {uuid}"):
        repository.get(uuid)
