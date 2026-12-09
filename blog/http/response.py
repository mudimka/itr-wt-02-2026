import json
from abc import ABC, abstractmethod
from collections.abc import Mapping
from http import HTTPStatus
from typing import Any
from wsgiref.types import StartResponse


class Response(ABC):
    SUCCESS: bool = True
    status: int = 200

    def body(self) -> bytes:
        data = {"success": self.SUCCESS} | self.payload()
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    def send(self, start_response: StartResponse) -> list[bytes]:
        body = self.body()
        start_response(
            f"{self.status} {HTTPStatus(self.status).phrase}",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
                *self.extra_headers(),
            ],
        )
        return [body]

    def extra_headers(self) -> list[tuple[str, str]]:
        return []

    @abstractmethod
    def payload(self) -> dict[str, Any]: ...


class SuccessfulResponse(Response):
    SUCCESS = True

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def payload(self) -> dict[str, Any]:
        return {"data": self._data}


class ErrorResponse(Response):
    SUCCESS = False

    def __init__(
        self,
        reason: str = "Something goes wrong",
        status: int = 400,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        self._reason = reason
        self.status = status
        self._headers = dict(headers or {})

    def extra_headers(self) -> list[tuple[str, str]]:
        return list(self._headers.items())

    def payload(self) -> dict[str, Any]:
        return {"reason": self._reason}
