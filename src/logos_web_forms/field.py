from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence, Tuple

from .abstract import AbstractField, AbstractValidator


class Field(AbstractField):
    """Campo de formulario: tipo, obrigatoriedade, default e validadores.

    validate(data) extrai o valor pelo nome e delega a validate_value(value),
    que valida um unico valor. Subclasses compostas (object, array,
    typed_object) sobrescrevem validate_value.
    """

    #: Grupo de validadores aceitos por este field; None aceita qualquer um.
    validator_group: Optional[str] = None

    def __init__(self, type: Optional[type] = None, *, required: bool = False,
                 default: Any = None, validators: Sequence[AbstractValidator] = (),
                 message: Optional[str] = None) -> None:
        self.type = type
        self.required = required
        self.default = default
        self.message = message
        self.validators = self._accepted(validators)

    def _accepted(self, validators: Sequence[AbstractValidator]) -> tuple[AbstractValidator, ...]:
        for validator in validators:
            group = getattr(validator, 'group', 'any')
            if self.validator_group is not None and group not in ('any', self.validator_group):
                raise TypeError(
                    f"{type(self).__name__} accepts {self.validator_group!r} or 'any' "
                    f"validators, got {group!r}: {type(validator).__name__}")
        return tuple(validators)

    async def validate(self, data: Mapping[str, Any]) -> Tuple[Any, list[str]]:
        if getattr(self, 'name', None) not in data:
            return self.default, ['Required field.'] if self.required else []
        return await self.validate_value(data[self.name])

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        if value is None and not self.required:
            return None, []
        value, error = self._coerce(value)
        if error is not None:
            return value, [error]
        return value, await self._run_validators(value)

    def _coerce(self, value: Any) -> Tuple[Any, Optional[str]]:
        if self.type is None or isinstance(value, self.type):
            return value, None
        try:
            return self.type(value), None
        except (TypeError, ValueError):
            return self.default, self.message or f'Must be of type {self.type.__name__}.'

    async def _run_validators(self, value: Any) -> list[str]:
        errors: list[str] = []
        for validator in self.validators:
            error = await validator.validate(value)
            if error is None:
                continue
            resource_name = getattr(validator, 'resource_name', None)
            errors.append(f'{resource_name}: {error}' if resource_name else error)
        return errors
