from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence, Tuple

from .abstract import AbstractValidator
from .field import Field, _MISSING
from .form import Form
from .validators import Email


class StringField(Field):
    """Campo de texto simples (str)."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(str, **kwargs)


class EmailField(StringField):
    """Campo de e-mail: ja aplica o validador Email por padrao."""

    def __init__(self, **kwargs: Any) -> None:
        validators: Sequence[AbstractValidator] = [Email(), *kwargs.pop('validators', [])]
        super().__init__(validators=validators, **kwargs)


class IntegerField(Field):
    """Campo numerico inteiro (int), com coercion a partir de str."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(int, **kwargs)


class FloatField(Field):
    """Campo numerico real (float), com coercion a partir de str/int."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(float, **kwargs)


class BooleanField(Field):
    """Campo booleano."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(bool, **kwargs)


class ObjectField(Field):
    """Campo aninhado: valida um sub-dicionario contra um Form."""

    def __init__(self, form: Form, **kwargs: Any) -> None:
        self.form = form
        super().__init__(dict, **kwargs)

    async def validate(self, data: Mapping[str, Any]) -> Tuple[Any, list[str]]:
        name = getattr(self, 'name', None)
        value = data.get(name, _MISSING) if name is not None else _MISSING
        if value is _MISSING:
            if self.required:
                return self.default, ['Required field.']
            return self.default, []
        result = await self.form.validate(value)
        if result.valid:
            return result.clean, []
        errors = [
            f'{sub_name}: {message}'
            for sub_name, messages in result.errors.items()
            for message in messages
        ]
        return value, errors
