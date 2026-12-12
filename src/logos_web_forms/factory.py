from __future__ import annotations

from typing import Any, Mapping, Optional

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
    """Cria instancias de validator a partir dos tipos registrados.

    A instancia carrega o nome do recurso em resource_name, usado como
    prefixo nas mensagens de erro do field.
    """

    def __init__(self, context: Any) -> None:
        self.context = context

    def create(self, type_name: str, configuration: Mapping[str, Any]) -> AbstractValidator:
        cls = self.context.get(f'forms.validator_type:{type_name}')
        validator = cls(**configuration)
        validator.resource_name = type_name.rsplit(':', 1)[-1]
        return validator


class FormFactory:
    """Gera um Form a partir de uma spec declarativa de fields.

    Cada spec e um mapping com a chave type (nome do tipo registrado)
    e as options do field; specs de item (array), form (object) e
    configurations (typed_object) sao expandidas recursivamente, e os
    validators seguem o formato {type, configuration}. Usa internamente
    o FieldFactory e o ValidatorFactory.
    """

    def __init__(self, context: Any, field_factory: FieldFactory,
                 validator_factory: ValidatorFactory) -> None:
        self.context = context
        self.field_factory = field_factory
        self.validator_factory = validator_factory

    def create(self, fields: Mapping[str, Any], extends: Optional[str] = None) -> Form:
        """Gera um Form da spec; com extends, deriva do form base registrado.

        O nome em extends e um recurso do contexto (ex.: web.form:login);
        fields com o mesmo nome sobrescrevem os do base apenas na derivacao.
        """
        built = Form({name: self._build_field(spec) for name, spec in fields.items()})
        if extends is None:
            return built
        return self.context.get(extends).extend(built.fields)

    def _build_field(self, spec: Any) -> Field:
        if isinstance(spec, Field):
            return spec
        if not isinstance(spec, Mapping):
            raise TypeError(f'Field spec must be a mapping or Field, got {type(spec).__name__}: {spec!r}')
        options = dict(spec)
        if isinstance(options.get('item'), Mapping):
            options['item'] = self._build_field(options['item'])
        if isinstance(options.get('form'), Mapping):
            options['form'] = self.create(options['form'])
        if 'configurations' in options:
            options['configurations'] = {
                name: self.create(config) if isinstance(config, Mapping) else config
                for name, config in options['configurations'].items()
            }
        if 'validators' in options:
            options['validators'] = [
                validator if isinstance(validator, AbstractValidator)
                else self._build_validator(validator)
                for validator in options['validators']
            ]
        if 'type' not in options:
            raise KeyError(f'Field spec missing required key "type": {spec!r}')
        type_name = options.pop('type')
        return self.field_factory.create(type_name, **options)

    def _build_validator(self, spec: Any) -> AbstractValidator:
        if not isinstance(spec, Mapping):
            raise TypeError(f'Validator spec must be a mapping, got {type(spec).__name__}: {spec!r}')
        if 'type' not in spec:
            raise KeyError(f'Validator spec missing required key "type": {spec!r}')
        return self.validator_factory.create(spec['type'], spec.get('configuration', {}))
