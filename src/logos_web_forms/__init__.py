from __future__ import annotations

from typing import Any

from logos_cdi import AbstractModule, Class, Container, Group

from .abstract import AbstractField, AbstractForm, AbstractValidator
from .field import Field
from .fields import (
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
    """Registra, de forma declarativa, os servicos do logos-web-forms.

    O Container e literal: nenhum recurso e cadastrado em loop ou via
    API imperativa. Formularios sao declarados pelo usuario no proprio
    Container ('web.form:<nome>') e descobertos pelo Group 'web.form'.
    """

    def define_context(self, context: Any) -> Any:
        return context.nested(Container({
            'forms.field_type': Group(FIELD_TYPE_PATTERN, lazy=True),
            'web.form': Group(FORM_PATTERN, lazy=True),
            'forms.field_type:string': Class('logos_web_forms.fields.StringField'),
            'forms.field_type:email': Class('logos_web_forms.fields.EmailField'),
            'forms.field_type:integer': Class('logos_web_forms.fields.IntegerField'),
            'forms.field_type:float': Class('logos_web_forms.fields.FloatField'),
            'forms.field_type:boolean': Class('logos_web_forms.fields.BooleanField'),
        }))


__all__ = [
    'AbstractField',
    'AbstractForm',
    'AbstractValidator',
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
