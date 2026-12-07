from __future__ import annotations

from typing import Any, Mapping

from logos_cdi import AbstractModule, Container, Group, Parameter, Service, Singleton

from .fields import BUILTIN_FIELDS
from .form import Form


class WebFormsModule(AbstractModule):
    """Modulo CDI do logos-web-forms.

    Registra:
    - cada tipo de field built-in como servico \'forms.field_type:<tipo>\' (Singleton),
      agrupados por \'forms.field_type\' (Group lazy, zero registro manual);
    - formularios como \'web.form:<nome>\': instancias prontas de Form ou
      declarativos (mapping nome -> Reference/Field), resolvidos via Service.
    """

    def __init__(self, forms: Mapping[str, Any] | None = None,
                 field_types: Mapping[str, str] | None = None) -> None:
        self.forms = dict(forms or {})
        self.field_types = {**BUILTIN_FIELDS, **dict(field_types or {})}

    def define_context(self, context: Any) -> Any:
        resources: dict[str, Any] = {
            'forms.field_type': Group(r'forms\.field_type\:(?P<name>.*)', lazy=True),
            'web.form': Group(r'web\.form\:(?P<name>.*)', lazy=True),
        }
        for name, path in self.field_types.items():
            resources[f'forms.field_type:{name}'] = Singleton(path, {})
        for name, form in self.forms.items():
            resources[f'web.form:{name}'] = self._form_resource(form)
        return context.nested(Container(resources))

    @staticmethod
    def _form_resource(form: Any) -> Any:
        if isinstance(form, Form):
            return form
        # Form declarativo: mapping nome -> Reference('forms.field_type:...') ou Field.
        return Service('logos_web_forms.form.Form', {'fields': Parameter(dict(form))})
