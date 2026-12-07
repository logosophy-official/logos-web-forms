from __future__ import annotations

import inspect
import re
from typing import Any, Callable, Optional, Sequence

from .abstract import AbstractValidator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class MinLength(AbstractValidator):
    def __init__(self, length: int, message: Optional[str] = None) -> None:
        self.length = length
        self.message = message or f"Must have at least {length} characters."

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        if len(value) < self.length:
            return self.message
        return None


class MaxLength(AbstractValidator):
    def __init__(self, length: int, message: Optional[str] = None) -> None:
        self.length = length
        self.message = message or f"Must have at most {length} characters."

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        if len(value) > self.length:
            return self.message
        return None


class Range(AbstractValidator):
    def __init__(self, minimum: Optional[float] = None, maximum: Optional[float] = None,
                 message: Optional[str] = None) -> None:
        self.minimum = minimum
        self.maximum = maximum
        self.message = message or f"Must be between {minimum} and {maximum}."

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        if self.minimum is not None and value < self.minimum:
            return self.message
        if self.maximum is not None and value > self.maximum:
            return self.message
        return None


class Email(AbstractValidator):
    def __init__(self, message: Optional[str] = None) -> None:
        self.message = message or "Must be a valid e-mail address."

    async def validate(self, value: Any) -> Optional[str]:
        if not isinstance(value, str) or not _EMAIL_RE.match(value):
            return self.message
        return None


class Regex(AbstractValidator):
    def __init__(self, pattern: str, message: Optional[str] = None) -> None:
        self.pattern = re.compile(pattern)
        self.message = message or f"Must match {pattern!r}."

    async def validate(self, value: Any) -> Optional[str]:
        if not isinstance(value, str) or not self.pattern.match(value):
            return self.message
        return None


class Choices(AbstractValidator):
    def __init__(self, choices: Sequence[Any], message: Optional[str] = None) -> None:
        self.choices = set(choices)
        self.message = message or f"Must be one of: {', '.join(map(str, self.choices))}."

    async def validate(self, value: Any) -> Optional[str]:
        if value not in self.choices:
            return self.message
        return None


class TypeOf(AbstractValidator):
    def __init__(self, types: type | tuple[type, ...], message: Optional[str] = None) -> None:
        self.types = types
        self.message = message or f"Must be of type {types}."

    async def validate(self, value: Any) -> Optional[str]:
        if not isinstance(value, self.types):
            return self.message
        return None


class Custom(AbstractValidator):
    """Validador com callable livre: aceita checagem sincrona ou assincrona."""

    def __init__(self, check: Callable[[Any], Any], message: str) -> None:
        self.check = check
        self.message = message

    async def validate(self, value: Any) -> Optional[str]:
        outcome = self.check(value)
        if inspect.isawaitable(outcome):
            outcome = await outcome
        if not outcome:
            return self.message
        return None
