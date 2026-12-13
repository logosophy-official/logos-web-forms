from __future__ import annotations

import re
from enum import Enum
from typing import Any, Mapping, Optional, Sequence, Tuple

from .abstract import AbstractValidator
from .field import Field
from .form import Form
from .validators import AllowedTags, Choices, Email


class FlattenMixin:
    """Mixin que achata erros por campo em mensagens 'campo: mensagem'."""

    @staticmethod
    def flatten(errors: Mapping[str, list[str]], prefix: str = '') -> list[str]:
        return [f'{prefix}{name}: {message}'
                for name, messages in errors.items()
                for message in messages]


class StringField(Field):
    validator_group = 'string'
    template = '@forms:fields/string.html'
    """Campo de texto simples (str)."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(str, **kwargs)


class EmailField(StringField):
    template = '@forms:fields/email.html'
    """Campo de e-mail: ja aplica o validador Email por padrao."""

    def __init__(self, **kwargs: Any) -> None:
        validators: Sequence[AbstractValidator] = [Email(), *kwargs.pop('validators', [])]
        super().__init__(validators=validators, **kwargs)


class HtmlField(StringField):
    """Campo de HTML seguro: so permite tags de uma whitelist.

    Por padrao aceita um subconjunto seguro de tags de formatacao,
    estrutura e midia (inclui div e img); tags como script, iframe,
    object e outras sao rejeitadas.
    """

    template = '@forms:fields/html.html'

    #: Tags permitidas por padrao.
    default_tags: tuple[str, ...] = (
        'A', 'B', 'I', 'EM', 'STRONG', 'P', 'BR', 'UL', 'OL', 'LI',
        'BLOCKQUOTE', 'CODE', 'PRE', 'SPAN', 'DIV', 'IMG',
        'H1', 'H2', 'H3', 'H4', 'H5', 'H6',
    )

    def __init__(self, allowed: Sequence[str] = default_tags, **kwargs: Any) -> None:
        validators: Sequence[AbstractValidator] = [
            AllowedTags(allowed), *kwargs.pop('validators', []),
        ]
        super().__init__(validators=validators, **kwargs)


class IntegerField(Field):
    validator_group = 'number'
    template = '@forms:fields/integer.html'
    """Campo numerico inteiro (int), com coercion a partir de str."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(int, **kwargs)


class FloatField(Field):
    validator_group = 'number'
    template = '@forms:fields/float.html'
    """Campo numerico real (float), com coercion a partir de str/int."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(float, **kwargs)


class BooleanField(Field):
    validator_group = 'any'
    template = '@forms:fields/boolean.html'
    """Campo booleano."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(bool, **kwargs)


def _member_name(label: str) -> str:
    name = re.sub(r'\W+', '_', str(label).strip()).strip('_').upper()
    if not name or name[0].isdigit():
        name = 'OPTION_' + name
    return name


def _as_enum(options: type[Enum] | Mapping | Sequence) -> type[Enum]:
    """Normaliza Enum, mapping (valor -> label) ou sequencia de valores em Enum.

    Listas e mappings viram um Enum dinamico: o nome do membro vem da label
    (ou do proprio valor, em sequencias); o valor do membro e a chave do
    mapping (o valor postado), preservado. Labels repetidas ou invalidas como
    identificador sao normalizadas/deduplicadas.
    """
    if isinstance(options, type) and issubclass(options, Enum):
        return options
    members: dict[str, Any] = {}
    if isinstance(options, Mapping):
        for value, label in options.items():
            name = _member_name(label)
            candidate = name
            while candidate in members and members[candidate] != value:
                candidate = f'{name}_{len(members)}'
            members[candidate] = value
    else:
        for value in options:
            name = _member_name(value)
            candidate = name
            while candidate in members and members[candidate] != value:
                candidate = f'{name}_{len(members)}'
            members[candidate] = value
    return Enum('Choices', members)


class EnumField(Field):
    """Campo de escolha: valida contra os membros de um Enum.

    Aceita ``enum`` como classe Enum, mapping (valor -> label) ou sequencia
    de valores; listas e mappings viram um Enum dinamico. A validacao aceita o
    membro, o valor do membro ou o nome do membro e sempre resolve para o
    membro. O template padrao (``@forms:fields/enum.html``) renderiza um
    ``<select>`` com os membros como opcoes.
    """

    validator_group = 'any'
    template = '@forms:fields/enum.html'

    def __init__(self, enum: type[Enum] | Mapping | Sequence, **kwargs: Any) -> None:
        self.enum = _as_enum(enum)
        super().__init__(str, **kwargs)

    def _coerce(self, value: Any) -> Tuple[Any, Optional[str]]:
        if isinstance(value, self.enum):
            return value, None
        try:
            return self.enum(value), None
        except ValueError:
            pass
        try:
            return self.enum[value], None
        except (KeyError, TypeError):
            pass
        return value, self.message or 'Must be one of: ' + ', '.join(
            member.name for member in self.enum)


class ObjectField(FlattenMixin, Field):
    validator_group = 'any'
    template = '@forms:fields/object.html'
    """Campo aninhado: valida um sub-dicionario contra um Form."""

    def __init__(self, form: Form, **kwargs: Any) -> None:
        self.form = form
        super().__init__(dict, **kwargs)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        result = await self.form.validate(value)
        if result.valid:
            return result.clean, []
        return value, self.flatten(result.errors)


class ArrayField(Field):
    validator_group = 'any'
    template = '@forms:fields/array.html'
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


class TypedObjectField(FlattenMixin, Field):
    validator_group = 'any'
    template = '@forms:fields/typed_object.html'
    """Campo polimorfico: mapping plano com o campo type e os fields do tipo.

    Na declaracao recebe configurations (nome do tipo -> Form). Na
    validacao, o type e confirmado contra as chaves conhecidas e os campos
    restantes (irmaos do type) sao despachados para o Form daquele tipo.
    """

    def __init__(self, configurations: Mapping[str, Form], **kwargs: Any) -> None:
        self.configurations = dict(configurations)
        self.envelope = Form({
            'type': Field(str, required=True,
                          validators=[Choices(sorted(self.configurations))]),
        })
        super().__init__(dict, **kwargs)

    async def validate_value(self, value: Any) -> Tuple[Any, list[str]]:
        if not isinstance(value, Mapping):
            return value, ['Must be a mapping with type and field values.']
        envelope = await self.envelope.validate({'type': value.get('type')})
        if not envelope.valid:
            return value, self.flatten(envelope.errors)
        type_name = envelope.clean['type']
        payload = {key: val for key, val in value.items() if key != 'type'}
        result = await self.configurations[type_name].validate(payload)
        if result.valid:
            return {'type': type_name, **result.clean}, []
        return value, self.flatten(result.errors)
