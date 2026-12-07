from __future__ import annotations

from typing import Any, Mapping, Optional

from logos_cdi import AbstractModule, Class, Container, Group

from .abstract import AbstractField, AbstractForm, AbstractValidator
from .field import Field
from .fields import (
    BUILTIN_FIELDS,
    BooleanField,
    EmailField,
    FloatField,
    IntegerField,
    StringField,
)
from .form import Form, ValidationResult

FIELD_TYPE_PATTERN = r'forms\.field_type\:(?P<name>.*)'
FORM_PATTERN = r'web\.form\:(?P<name>.*)'


class WebFormsModule(AbstractModule):
    """Registra tipos de field e formularios como recursos CDI.

    - \'forms.field_type:<tipo>\' aponta apenas para a CLASSE (Class, sem
      instanciar); a criacao de instancias cabera a um factory.
    - \'web.form:<nome>\' registra instancias prontas de Form.
    - \'forms.field_type\' e \'web.form\' sao Groups lazy: qualquer
      consumidor descobre os recursos sem registro manual.
    """

    def __init__(
        self,
        forms: Optional[Mapping[str, Form]] = None,
        field_types: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.forms = dict(forms or {})
        self.field_types = {**BUILTIN_FIELDS, **dict(field_types or {})}

    def define_context(self, context: Any) -> Any:
        resources: dict[str, Any] = {
            'forms.field_type': Group(FIELD_TYPE_PATTERN, lazy=True),
            'web.form': Group(FORM_PATTERN, lazy=True),
        }
        self._register_field_types(resources)
        self._register_forms(resources)
        return context.nested(Container(resources))

    def _register_field_types(self, resources: dict[str, Any]) -> None:
        for name, class_path in self.field_types.items():
            resources[f'forms.field_type:{name}'] = Class(class_path)

    def _register_forms(self, resources: dict[str, Any]) -> None:
        for name, form in self.forms.items():
            if not isinstance(form, Form):
                raise TypeError(
                    f'web.form:{name} deve ser uma instancia de Form; '
                    'criacao via factory de field types ainda nao disponivel.'
                )
            resources[f'web.form:{name}'] = form


__all__ = [
    'AbstractField',
    'AbstractForm',
    'AbstractValidator',
    'BUILTIN_FIELDS',
    'BooleanField',
    'EmailField',
    'Field',
    'FieldFactory',  # placeholder removido abaixo
    'FloatField',
    'Form',
    'IntegerField',
    'StringField',
    'ValidationResult',
    'WebFormsModule',
]
