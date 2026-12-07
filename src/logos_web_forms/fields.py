from __future__ import annotations

from typing import Any, Sequence

from .abstract import AbstractValidator
from .field import Field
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


#: Tipos de field built-in registrados como servicos forms.field_type:<nome>.
BUILTIN_FIELDS: dict[str, str] = {
    'string': 'logos_web_forms.fields.StringField',
    'email': 'logos_web_forms.fields.EmailField',
    'integer': 'logos_web_forms.fields.IntegerField',
    'float': 'logos_web_forms.fields.FloatField',
    'boolean': 'logos_web_forms.fields.BooleanField',
}
