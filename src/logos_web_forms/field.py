from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence, Tuple

from .abstract import AbstractField, AbstractValidator

_MISSING = object()


class Field(AbstractField):
    """Campo de formulario: tipo, obrigatoriedade, default e validadores.

    validate(data) extrai o valor do mapping pelo nome e delega para
    validate_value(value), que valida um unico valor. Subclasses como
    Object e Array sobrescrevem validate_value para compor validacao.
    """

    def __init__(self, type: Optional[type] = None, *, required: bool = False,
                 default: Any = None, validators: Sequence[AbstractValidator] = (),
                 message: Optional[str] = None) -> None:
        self.type = type
        self.required = required
        self.default = default
        self.validators = tuple(validators)
        self.message = message

    async def validate(self, data: Mapping[str, Any]) -> Tuple[Any, list[str]]:
        name = getattr(self, 'name', None)
        value = data.get(name, _MISSING) if name is not None else _MISSING
        if value is _MISSING:
            if self.required:
                return self.default, ['Required field.']
            return self.default, []
        return await self.validate_value(value)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        if value is None and not self.required:
            return None, []
        if self.type is not None and not isinstance(value, self.type):
            try:
                value = self.type(value)
            except (TypeError, ValueError):
                msg = self.message or f"Must be of type {self.type.__name__}."
                return self.default, [msg]
        errors: list[str] = []
        for validator in self.validators:
            error = await validator.validate(value)
            if error is not None:
                errors.append(error)
        return value, errors
