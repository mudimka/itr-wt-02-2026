import pytest

from blog.commands.arguments import Arguments
from blog.exceptions import ArgumentException


def test_it_throws_an_exception_when_argument_is_absent() -> None:
    arguments = Arguments({})

    with pytest.raises(ArgumentException, match="No such argument: some_key"):
        arguments.get("some_key")


@pytest.mark.parametrize(
    ("input_value", "expected_value"),
    [
        ("some_string", "some_string"),
        (" some_string", "some_string"),
        (" some_string ", "some_string"),
        (123, "123"),
        (12.3, "12.3"),
        (0, "0"),
    ],
)
def test_it_returns_argument_value_by_name(input_value: object, expected_value: str) -> None:
    arguments = Arguments({"some_key": input_value})

    assert arguments.get("some_key") == expected_value


def test_it_skips_empty_values() -> None:
    arguments = Arguments({"some_key": "   "})

    with pytest.raises(ArgumentException):
        arguments.get("some_key")


def test_it_parses_argv() -> None:
    arguments = Arguments.from_argv(["username=ivan", "garbage", "password=a=b"])

    assert arguments.get("username") == "ivan"
    assert arguments.get("password") == "a=b"


def test_it_still_throws_an_exception_without_default_when_argument_is_absent() -> None:
    arguments = Arguments({"other_key": "value"})

    with pytest.raises(ArgumentException, match="No such argument: some_key"):
        arguments.get("some_key")


def test_it_returns_default_when_argument_is_absent() -> None:
    arguments = Arguments({})

    value = arguments.get("some_key", default="x")

    assert value == "x"


def test_it_returns_argument_value_instead_of_default_when_argument_is_present() -> None:
    arguments = Arguments({"some_key": "value"})

    value = arguments.get("some_key", default="x")

    assert value == "value"


def test_it_returns_empty_string_default_when_argument_is_absent() -> None:
    arguments = Arguments({})

    value = arguments.get("some_key", default="")

    assert value == ""


def test_it_keeps_zero_and_skips_empty_value_from_argv() -> None:
    arguments = Arguments.from_argv(["n=0", "e="])

    assert arguments.get("n") == "0"
    assert arguments.get("e", default="missing") == "missing"
