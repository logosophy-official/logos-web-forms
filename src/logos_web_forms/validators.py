from __future__ import annotations

import inspect
import re
from html.parser import HTMLParser
from typing import Any, Callable, Optional, Sequence

from .abstract import AbstractValidator


class MinLength(AbstractValidator):
    group = 'string'
    def __init__(self, length: int, message: Optional[str] = None) -> None:
        self.length = length
        self.message = message or f'Must have at least {length} characters.'

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        return None if len(value) >= self.length else self.message


class MaxLength(AbstractValidator):
    group = 'string'
    def __init__(self, length: int, message: Optional[str] = None) -> None:
        self.length = length
        self.message = message or f'Must have at most {length} characters.'

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        return None if len(value) <= self.length else self.message


class Range(AbstractValidator):
    group = 'number'
    def __init__(self, minimum: Optional[float] = None, maximum: Optional[float] = None,
                 message: Optional[str] = None) -> None:
        self.minimum = minimum
        self.maximum = maximum
        self.message = message or f'Must be between {minimum} and {maximum}.'

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        if self.minimum is not None and value < self.minimum:
            return self.message
        if self.maximum is not None and value > self.maximum:
            return self.message
        return None


class Email(AbstractValidator):
    group = 'string'
    def __init__(self, message: Optional[str] = None) -> None:
        self.pattern = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
        self.message = message or 'Must be a valid e-mail address.'

    async def validate(self, value: Any) -> Optional[str]:
        if isinstance(value, str) and self.pattern.match(value):
            return None
        return self.message


class Regex(AbstractValidator):
    group = 'string'
    def __init__(self, pattern: str, message: Optional[str] = None) -> None:
        self.pattern = re.compile(pattern)
        self.message = message or f'Must match {pattern!r}.'

    async def validate(self, value: Any) -> Optional[str]:
        if isinstance(value, str) and self.pattern.match(value):
            return None
        return self.message


class Choices(AbstractValidator):
    group = 'any'
    def __init__(self, choices: Sequence[Any], message: Optional[str] = None) -> None:
        self.choices = list(choices)
        self.message = message or f"Must be one of: {', '.join(map(str, self.choices))}."

    async def validate(self, value: Any) -> Optional[str]:
        return None if value in self.choices else self.message


class TypeOf(AbstractValidator):
    group = 'any'
    def __init__(self, types: type | tuple[type, ...], message: Optional[str] = None) -> None:
        self.types = types
        self.message = message or f'Must be of type {types}.'

    async def validate(self, value: Any) -> Optional[str]:
        return None if isinstance(value, self.types) else self.message


class Custom(AbstractValidator):
    group = 'any'
    """Validador com callable livre: aceita checagem sincrona ou assincrona."""

    def __init__(self, check: Callable[[Any], Any], message: str) -> None:
        self.check = check
        self.message = message

    async def validate(self, value: Any) -> Optional[str]:
        outcome = self.check(value)
        if inspect.isawaitable(outcome):
            outcome = await outcome
        return None if outcome else self.message


class AllowedTags(AbstractValidator):
    group = 'string'
    """Valida que o HTML contem apenas tags de uma whitelist."""

    class _TagCollector(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.tags: list[str] = []

        def handle_starttag(self, tag: str, attrs: list) -> None:
            self.tags.append(tag)

        def handle_startendtag(self, tag: str, attrs: list) -> None:
            self.tags.append(tag)

    def __init__(self, allowed: Sequence[str], message: Optional[str] = None) -> None:
        self.allowed = {tag.lower() for tag in allowed}
        self.message = message or (
            f'Contains tags not allowed: allowed are {sorted(self.allowed)}.'
        )

    async def validate(self, value: Any) -> Optional[str]:
        if not isinstance(value, str):
            return self.message
        parser = self._TagCollector()
        try:
            parser.feed(value)
            parser.close()
        except Exception:
            return self.message
        disallowed = sorted({tag for tag in parser.tags if tag not in self.allowed})
        if disallowed:
            return f'Contains tags not allowed: {", ".join(disallowed)}. Allowed are {sorted(self.allowed)}.'
        return None
