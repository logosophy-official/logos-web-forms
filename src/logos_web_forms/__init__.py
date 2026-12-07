from __future__ import annotations

from typing import Any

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
    """Registra apenas os servicos proprios do logos-web-forms.

    Cada tipo de field built-in e cadastrado como Class em
    'forms.field_type:<tipo>' (a classe, nunca uma instancia).
    Formularios NAO sao cadastrados aqui: o usuario declara
    'web.form:<nome>' no proprio Container, como qualquer recurso CDI.
    Os Groups 'forms.field_type' e 'web.form' (lazy) descobrem tudo
    sem registro manual.
    """

    def define_context(self, context: Any) -> Any:
        resources: dict[str, Any] = {
            'forms.field_type': Group(FIELD_TYPE_PATTERN, lazy=True),
            'web.form': Group(FORM_PATTERN, lazy=True),
        }
        for name, class_path in BUILTIN_FIELDS.items():
            resources[f'forms.field_type:{name}'] = Class(class_path)
        return context.nested(Container(resources))


__all__ = [
    'AbstractField',
    'AbstractForm',
    'AbstractValidator',
    'BUILTIN_FIELDS',
    'BooleanField',
    'EmailField',
    'Field',
    'FloatField',
    'Form',
    'IntegerField',
    'StringField',
    'ValidationResult',
    'WebFormsModule',
]
