class SomeClassWithoutDependencies:
    pass


class SomeClassWithParameter:
    def __init__(self, value: int) -> None:
        self.value = value


class SomeClassDependingOnAnother:
    def __init__(self, one: SomeClassWithoutDependencies, two: SomeClassWithParameter) -> None:
        self.one = one
        self.two = two


class SomeClassWithStringAnnotation:
    def __init__(self, dependency: "SomeClassWithoutDependencies") -> None:
        self.dependency = dependency


class SomeClassWithDefault:
    def __init__(self, value: int = 5) -> None:
        self.value = value


class SomeClassWithUntypedParameter:
    def __init__(self, value) -> None:  # параметр без аннотации: так класс собрать нельзя
        self.value = value


class CircularA:
    def __init__(self, b: "CircularB") -> None:
        self.b = b


class CircularB:
    def __init__(self, a: CircularA) -> None:
        self.a = a


class CircularWithDefaultA:
    def __init__(self, b: "CircularWithDefaultB") -> None:
        self.b = b


class CircularWithDefaultB:
    def __init__(self, a: CircularWithDefaultA = None) -> None:  # значение по умолчанию у цикла
        self.a = a
