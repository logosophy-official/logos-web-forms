from __future__ import annotations

from dataclasses import dataclass, field as dc_field
from typing import Any, Mapping

from .abstract import AbstractForm, AbstractResourceLike
from .field import Field


@dataclass(frozen=True)
class ValidationResult:
    clean: dict[str, Any]
    errors: dict[str, list[str]] = dc_field(default_factory=dict)

    @property
    def valid(self) -> bool:
        return not self.errors


class Form(AbstractForm):
    """Formulario como recurso CDI: resolve para si mesmo e valida dados crus."""

    def __init__(self, fields: Mapping[str, Field]) -> None:
        self.fields = dict(fields)
        for name, f in self.fields.items():
            f.name = name

    def resolve(self, context: Any, name: str = 'anonymous') -> 'Form':
        return self

    def validate(self, data: Mapping[str, Any]) -> ValidationResult:
        clean: dict[str, Any] = {}
        errors: dict[str, list[str]] = {}
        for name, f in self.fields.items():
            value, field_errors = f.validate(data)
            if field_errors:
                errors[name] = field_errors
            else:
                clean[name] = value
        return ValidationResult(clean=clean, errors=errors)
