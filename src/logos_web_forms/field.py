from __future__ import annotations

from typing import Any, Optional, Sequence, Tuple

from .abstract import AbstractField, AbstractValidator


class Field(AbstractField):
    """Campo de formulario: valida um unico valor com tipo, default e validadores.

    O campo nao conhece o proprio nome: quem extrai o valor do dict de
    entrada e o Form, que tambem decide obrigatoriedade. Subclasses
    compostas (object, array, typed_object) sobrescrevem validate_value.
    """

    #: Grupo de validadores aceitos por este field; None aceita qualquer um.
    validator_group: Optional[str] = None

    def __init__(self, type: Optional[type] = None, *, required: bool = False,
                 default: Any = None, validators: Sequence[AbstractValidator] = (),
                 message: Optional[str] = None, initial: Any = None) -> None:
        self.type = type
        self.required = required
        self.default = default
        self.initial = initial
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

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        if value is None and not self.required:
            return None, []
        value, error = self._coerce(value)
        if error is not None:
            return value, [error]
        return value, await self._run_validators(value)

    def _coerce(self, value: Any) -> Tuple[Any, Optional[str]]:
        if value is None:
            if self.type is None:
                return None, None
            return None, self.message or f'Must be of type {self.type.__name__}.'
        if self.type is bool and isinstance(value, str):
            lowered = value.strip().lower()
            if lowered in ('true', '1', 'yes', 'on'):
                return True, None
            if lowered in ('false', '0', 'no', 'off', ''):
                return False, None
            return value, self.message or f'Must be of type {self.type.__name__}.'
        if self.type is int and isinstance(value, bool):
            return value, self.message or f'Must be of type {self.type.__name__}.'
        if self.type is None or isinstance(value, self.type):
            return value, None
        try:
            return self.type(value), None
        except (TypeError, ValueError):
            return value, self.message or f'Must be of type {self.type.__name__}.'

    async def _run_validators(self, value: Any) -> list[str]:
        errors: list[str] = []
        for validator in self.validators:
            error = await validator.validate(value)
            if error is None:
                continue
            resource_name = getattr(validator, 'resource_name', None)
            errors.append(f'{resource_name}: {error}' if resource_name else error)
        return errors
