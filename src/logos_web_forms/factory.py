from __future__ import annotations

from typing import Any, Mapping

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


class FormFactory:
    """Gera um Form a partir de uma spec declarativa de fields.

    Cada spec e um mapping com a chave type (nome do tipo registrado)
    e as options do field; specs de item (array) e form (object) sao
    expandidas recursivamente. Usa internamente o FieldFactory.
    """

    def __init__(self, field_factory: FieldFactory) -> None:
        self.field_factory = field_factory

    def create(self, fields: Mapping[str, Any]) -> Form:
        return Form({name: self._build_field(spec) for name, spec in fields.items()})

    def _build_field(self, spec: Any) -> Field:
        if isinstance(spec, Field):
            return spec
        options = dict(spec)
        if isinstance(options.get('item'), Mapping):
            options['item'] = self._build_field(options['item'])
        if isinstance(options.get('form'), Mapping):
            options['form'] = self.create(options['form'])
        if 'configurations' in options:
            options['configurations'] = {
                name: self.create(spec) if isinstance(spec, Mapping) else spec
                for name, spec in options['configurations'].items()
            }
        type_name = options.pop('type')
        return self.field_factory.create(type_name, **options)
