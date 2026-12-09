from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class DummyUsersRepository(UsersRepository):
    def save(self, user: User) -> None:
        pass

    def get(self, uuid: UUID) -> User:
        raise UserNotFoundException("Not found")

    def get_by_username(self, username: str) -> User:
        return User(UUID.random(), "user123", Name("first", "last"))

    def delete(self, uuid: UUID) -> None:
        pass
