from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

from .abstract import AbstractField, AbstractValidator

_MISSING = object()


class Field(AbstractField):
    """Campo de formulario: tipo, obrigatoriedade, default e validadores."""

    def __init__(self, type: Optional[type] = None, *, required: bool = False,
                 default: Any = None, validators: Sequence[AbstractValidator] = (),
                 message: Optional[str] = None) -> None:
        self.type = type
        self.required = required
        self.default = default
        self.validators = tuple(validators)
        self.message = message

    def validate(self, data: Mapping[str, Any]) -> tuple[Any, list[str]]:
        name = getattr(self, 'name', None)
        value = data.get(name, _MISSING) if name is not None else _MISSING
        if value is _MISSING:
            if self.required:
                return self.default, ['Required field.']
            return self.default, []
        if value is None and not self.required:
            return None, []
        errors: list[str] = []
        if self.type is not None and not isinstance(value, self.type):
            try:
                value = self.type(value)
            except (TypeError, ValueError):
                msg = self.message or f"Must be of type {self.type.__name__}."
                return self.default, [msg]
        for validator in self.validators:
            error = validator.validate(value)
            if error is not None:
                errors.append(error)
        return value, errors
