import inspect
from typing import Any, get_type_hints

from blog.exceptions import CircularDependencyException, NotFoundException


class DIContainer:
    def __init__(self) -> None:
        self._resolves: dict[type, Any] = {}
        self._resolving: list[type] = []  # стек типов, которые разрешаются прямо сейчас

    def bind(self, type_: type, resolver: type | object) -> None:
        self._resolves[type_] = resolver

    def singleton(self, type_: type, cls: type) -> None:
        """Привязывает тип к одному объекту, который контейнер сразу собирает из cls."""
        self._resolves[type_] = self.get(cls)

    def get[T](self, type_: type[T]) -> T:
        if type_ in self._resolves and not isinstance(self._resolves[type_], type):
            return self._resolves[type_]

        self._enter(type_)
        try:
            if type_ in self._resolves:
                return self.get(self._resolves[type_])
            return self._create(type_)
        finally:
            self._resolving.pop()

    def has(self, type_: type) -> bool:
        try:
            self.get(type_)
        except NotFoundException:
            return False
        return True

    def _enter(self, type_: type) -> None:
        if type_ in self._resolving:
            chain = [*self._resolving[self._resolving.index(type_) :], type_]
            names = " -> ".join(item.__qualname__ for item in chain)
            raise CircularDependencyException(f"Circular dependency: {names}")
        self._resolving.append(type_)

    def _create[T](self, type_: type[T]) -> T:
        if not self._can_create(type_):
            raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

        constructor = type_.__init__
        if constructor is object.__init__:
            return type_()

        hints = get_type_hints(constructor)
        arguments: dict[str, Any] = {}

        for name, parameter in inspect.signature(constructor).parameters.items():
            if name == "self" or parameter.kind in (
                parameter.VAR_POSITIONAL,
                parameter.VAR_KEYWORD,
            ):
                continue

            if name not in hints:
                raise NotFoundException(
                    f"Cannot resolve parameter without type hint: {type_.__qualname__}.{name}"
                )

            try:
                arguments[name] = self.get(hints[name])
            except CircularDependencyException:
                # цикл это ошибка устройства классов, а не «зависимость недоступна»:
                # значение по умолчанию его не лечит и результат не должен зависеть от входа
                raise
            except NotFoundException:
                if parameter.default is parameter.empty:
                    raise

        return type_(**arguments)

    @staticmethod
    def _can_create(type_: object) -> bool:
        return (
            isinstance(type_, type)
            and type_.__module__ != "builtins"
            and not inspect.isabstract(type_)
            # Конструктор на C (как у sqlite3.Connection) разобрать нельзя: не isfunction
            and (type_.__init__ is object.__init__ or inspect.isfunction(type_.__init__))
        )

    @staticmethod
    def _type_name(type_: object) -> str:
        if isinstance(type_, type):
            return f"{type_.__module__}.{type_.__qualname__}"
        return repr(type_)
