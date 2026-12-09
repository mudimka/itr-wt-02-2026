import json
import logging
from collections.abc import Callable
from typing import Any
from wsgiref.util import setup_testing_defaults

import pytest

# Побочный эффект импорта http_server: на уровне модуля (при самом `import`, до любого теста)
# выполняются sqlite3.connect(".../blog.sqlite") и создание SqliteUsersRepository, а в таблицу
# маршрутов `routes` попадают действия, которые держат этот репозиторий. Если файла blog.sqlite
# нет, он создаётся пустым, а соединение с настоящей базой остаётся открытым до конца процесса.
# Поэтому тест маршрута, который ходит в базу (например, GET /users/show или POST
# /users/create), работает с настоящими данными разработчика, и тесты зависят друг от друга
# через общую базу.
#
# Способ изоляции: не создавать зависимости при импорте, а передавать репозиторий снаружи, то
# есть сделать функцию `create_application(users_repository)`, которая собирает `routes` и
# возвращает `application`; соединение с настоящей базой открывается только в блоке
# `if __name__ == "__main__"`, а тест передаёт InMemoryUsersRepository. Без изменения кода
# сервера можно подменить действия на время теста через monkeypatch, как ниже
# (test_it_routes_to_action_with_isolated_repository).
import http_server
from blog.http.actions.action import Action
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import Response
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID

Headers = list[tuple[str, str]]


def call(method: str, path: str, query: str = "") -> tuple[str, Headers, dict[str, object]]:
    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
    }
    setup_testing_defaults(environ)

    started: list[tuple[str, Headers]] = []

    def start_response(
        status: str, headers: Headers, exc_info: object = None
    ) -> Callable[[bytes], object]:
        started.append((status, headers))
        return lambda data: None

    body = b"".join(http_server.application(environ, start_response))

    status, headers = started[0]
    return status, headers, json.loads(body)


def test_it_returns_404_for_unknown_route() -> None:
    status, headers, body = call("GET", "/nothing")

    assert status == "404 Not Found"
    assert body == {"success": False, "reason": "Route not found: GET /nothing"}
    assert ("Content-Type", "application/json; charset=utf-8") in headers
    assert not any(name == "Allow" for name, _ in headers)


def test_it_returns_404_for_unknown_route_with_unknown_method() -> None:
    status, _, body = call("PUT", "/nothing")

    assert status == "404 Not Found"
    assert body == {"success": False, "reason": "Route not found: PUT /nothing"}


def test_it_returns_405_with_allow_header_when_method_is_wrong() -> None:
    status, headers, body = call("POST", "/users/show", "username=ivan")

    assert status == "405 Method Not Allowed"
    assert ("Allow", "GET") in headers
    assert ("Content-Type", "application/json; charset=utf-8") in headers
    assert body == {"success": False, "reason": "Method not allowed: POST /users/show"}


def test_it_lists_all_allowed_methods_in_allow_header(monkeypatch: pytest.MonkeyPatch) -> None:
    action = FindByUsername(InMemoryUsersRepository())
    monkeypatch.setitem(http_server.routes["POST"], "/users/show", action)

    status, headers, _ = call("DELETE", "/users/show")

    assert status == "405 Method Not Allowed"
    assert ("Allow", "GET, POST") in headers


def test_it_returns_405_when_delete_route_is_requested_with_get() -> None:
    status, headers, body = call("GET", "/users/delete", "username=ivan")

    assert status == "405 Method Not Allowed"
    assert ("Allow", "DELETE") in headers
    assert body["reason"] == "Method not allowed: GET /users/delete"


def test_it_routes_to_action_with_isolated_repository(monkeypatch: pytest.MonkeyPatch) -> None:
    repository = InMemoryUsersRepository()
    repository.save(User(UUID.random(), "ivan", Name("Ivan", "Nikitin")))
    monkeypatch.setitem(http_server.routes["GET"], "/users/show", FindByUsername(repository))

    status, _, body = call("GET", "/users/show", "username=ivan")

    assert status == "200 OK"
    assert body == {"success": True, "data": {"username": "ivan", "name": "Ivan Nikitin"}}


class BrokenAction(Action):
    def handle(self, request: Request) -> Response:
        raise RuntimeError("secret database password is hunter2")


def test_it_hides_error_details_in_500_and_logs_them(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setitem(http_server.routes["GET"], "/broken", BrokenAction())

    with caplog.at_level(logging.ERROR):
        status, _, body = call("GET", "/broken")

    assert status == "500 Internal Server Error"
    assert body == {"success": False, "reason": "Internal server error"}
    assert "hunter2" not in json.dumps(body)
    assert "secret database password is hunter2" in caplog.text
