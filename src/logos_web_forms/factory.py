from __future__ import annotations

from typing import Any, Mapping

from .abstract import AbstractValidator
from .abstract import AbstractValidator
from .field import Field
from .form import Form


class FieldFactory:
    """Cria instancias de field a partir dos tipos registrados.

    O recurso forms.field_type:<tipo> aponta apenas para a classe;
    quem materializa a instancia com options e este factory.
    """

    def __init__(self, context: Any) -> None:
        self.context = context

    def create(self, type_name: str, **options: Any) -> Field:
        cls = self.context.get(f'forms.field_type:{type_name}')
        return cls(**options)


class ValidatorFactory:
    """Cria instancias de validador a partir dos tipos registrados.

    O recurso forms.validator:<nome> aponta apenas para a classe;
    quem materializa a instancia com options e este factory.
    """

    def __init__(self, context: Any) -> None:
        self.context = context

    def create(self, name: str, **options: Any) -> AbstractValidator:
        cls = self.context.get(f'forms.validator:{name}')
        return cls(**options)


class ValidatorFactory:
    """Cria instancias de validator a partir dos tipos registrados.

    O recurso forms.validator_type:<nome> aponta apenas para a classe;
    quem materializa a instancia com options e este factory.
    """

    def __init__(self, context: Any) -> None:
        self.context = context

    def create(self, type_name: str, configuration: Mapping[str, Any]) -> AbstractValidator:
        cls = self.context.get(f'forms.validator_type:{type_name}')
        return cls(**configuration)


class FormFactory:
    """Gera um Form a partir de uma spec declarativa de fields.

    Cada spec e um mapping com a chave type (nome do tipo registrado)
    e as options do field; specs de item (array) e form (object) sao
    expandidas recursivamente. Usa internamente o FieldFactory.
    """

    def __init__(self, field_factory: FieldFactory,
                 validator_factory: ValidatorFactory) -> None:
        self.field_factory = field_factory
        self.validator_factory = validator_factory

    def create(self, fields: Mapping[str, Any]) -> Form:
        return Form({name: self._build_field(spec) for name, spec in fields.items()})

    def _build_validator(self, spec: Any) -> AbstractValidator:
        if isinstance(spec, AbstractValidator):
            return spec
        if isinstance(spec, str):
            return self.validator_factory.create(spec)
        ((name, options),) = spec.items()
        return self.validator_factory.create(name, **options)

    def _build_field(self, spec: Any) -> Field:
        if isinstance(spec, Field):
            return spec
        options = dict(spec)
        if isinstance(options.get('item'), Mapping):
            options['item'] = self._build_field(options['item'])
        if isinstance(options.get('form'), Mapping):
            options['form'] = self.create(options['form'])
        if 'validators' in options:
            options['validators'] = [
                self._build_validator(v) for v in options['validators']
            ]
        if 'configurations' in options:
            options['configurations'] = {
                name: self.create(spec) if isinstance(spec, Mapping) else spec
                for name, spec in options['configurations'].items()
            }
        if 'validators' in options:
            options['validators'] = [
                validator if isinstance(validator, AbstractValidator)
                else self.validator_factory.create(
                    validator['type'], validator['configuration']
                )
                for validator in options['validators']
            ]
        type_name = options.pop('type')
        return self.field_factory.create(type_name, **options)
