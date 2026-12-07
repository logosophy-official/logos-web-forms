from __future__ import annotations

from typing import Any, Mapping, Sequence

from .abstract import AbstractValidator
from .field import Field
from .form import Form
from .validators import Choices, Email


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

    async def validate_value(self, value: Any) -> tuple[Any, list[str]]:
        result = await self.form.validate(value)
        if result.valid:
            return result.clean, []
        errors = [
            f'{sub_name}: {message}'
            for sub_name, messages in result.errors.items()
            for message in messages
        ]
        return value, errors


class ArrayField(Field):
    """Campo de lista: valida cada elemento contra um field item."""

    def __init__(self, item: Field, **kwargs: Any) -> None:
        self.item = item
        super().__init__(list, **kwargs)

    async def validate_value(self, value: Any) -> tuple[Any, list[str]]:
        clean: list[Any] = []
        errors: list[str] = []
        for index, element in enumerate(value):
            element_clean, element_errors = await self.item.validate_value(element)
            if element_errors:
                errors.extend(f'{index}: {error}' for error in element_errors)
            else:
                clean.append(element_clean)
        if errors:
            return value, errors
        return clean, []


class TypedObjectField(Field):
    """Campo polimorfico: object com type e configuration.

    Na declaracao recebe um mapeamento configurations (nome do tipo ->
    Form). Ao receber os dados, o valor de type seleciona contra qual
    Form a configuration e validada.
    """

    def __init__(self, configurations: Mapping[str, Form], **kwargs: Any) -> None:
        self.configurations = dict(configurations)
        self.type_validator = Choices(sorted(self.configurations))
        self.envelope = Form({
            'type': Field(str, required=True, validators=[self.type_validator]),
            'configuration': Field(dict, required=True),
        })
        super().__init__(dict, **kwargs)

    async def validate_value(self, value: Any) -> tuple[Any, list[str]]:
        if not isinstance(value, Mapping):
            return value, ['Must be a mapping with type and configuration.']
        envelope = await self.envelope.validate(value)
        if not envelope.valid:
            errors = [
                f'{field_name}: {message}'
                for field_name, messages in envelope.errors.items()
                for message in messages
            ]
            return value, errors
        data_type = envelope.clean['type']
        configuration = envelope.clean['configuration']
        result = await self.configurations[data_type].validate(configuration)
        if result.valid:
            return {'type': data_type, 'configuration': result.clean}, []
        errors = [
            f'configuration.{sub_name}: {message}'
            for sub_name, messages in result.errors.items()
            for message in messages
        ]
        return value, errors

