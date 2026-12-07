from __future__ import annotations

from typing import Any, Mapping, Sequence, Tuple

from .abstract import AbstractValidator
from .field import Field
from .form import Form
from .validators import Choices, Email


def flatten(errors: Mapping[str, list[str]], prefix: str = '') -> list[str]:
    """Achata erros por campo em mensagens 'campo: mensagem'."""
    return [f'{prefix}{name}: {message}'
            for name, messages in errors.items()
            for message in messages]


class StringField(Field):
    validator_group = 'string'
    """Campo de texto simples (str)."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(str, **kwargs)


class EmailField(StringField):
    """Campo de e-mail: ja aplica o validador Email por padrao."""

    def __init__(self, **kwargs: Any) -> None:
        validators: Sequence[AbstractValidator] = [Email(), *kwargs.pop('validators', [])]
        super().__init__(validators=validators, **kwargs)


class IntegerField(Field):
    validator_group = 'number'
    """Campo numerico inteiro (int), com coercion a partir de str."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(int, **kwargs)


class FloatField(Field):
    validator_group = 'number'
    """Campo numerico real (float), com coercion a partir de str/int."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(float, **kwargs)


class BooleanField(Field):
    validator_group = 'any'
    """Campo booleano."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(bool, **kwargs)


class ObjectField(Field):
    validator_group = 'any'
    """Campo aninhado: valida um sub-dicionario contra um Form."""

    def __init__(self, form: Form, **kwargs: Any) -> None:
        self.form = form
        super().__init__(dict, **kwargs)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        result = await self.form.validate(value)
        if result.valid:
            return result.clean, []
        return value, flatten(result.errors)


class ArrayField(Field):
    validator_group = 'any'
    """Campo de lista: valida cada elemento contra um field item."""

    def __init__(self, item: Field, **kwargs: Any) -> None:
        self.item = item
        super().__init__(list, **kwargs)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        pairs = [await self.item.validate_value(element) for element in value]
        errors = [f'{index}: {error}'
                  for index, pair in enumerate(pairs)
                  for error in pair[1]]
        if errors:
            return value, errors
        return [clean for clean, _ in pairs], []


class TypedObjectField(Field):
    validator_group = 'any'
    """Campo polimorfico: object com os fields type e configuration.

    Na declaracao recebe configurations (nome do tipo -> Form). Na
    validacao, o envelope confirma o type contra as chaves conhecidas e
    despacha a configuration para o Form daquele tipo.
    """

    def __init__(self, configurations: Mapping[str, Form], **kwargs: Any) -> None:
        self.configurations = dict(configurations)
        self.envelope = Form({
            'type': Field(str, required=True,
                           validators=[Choices(sorted(self.configurations))]),
            'configuration': Field(dict, required=True),
        })
        super().__init__(dict, **kwargs)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        if not isinstance(value, Mapping):
            return value, ['Must be a mapping with type and configuration.']
        envelope = await self.envelope.validate(value)
        if not envelope.valid:
            return value, flatten(envelope.errors)
        result = await self.configurations[envelope.clean['type']].validate(
            envelope.clean['configuration'])
        if result.valid:
            return {'type': envelope.clean['type'], 'configuration': result.clean}, []
        return value, flatten(result.errors, prefix='configuration.')
