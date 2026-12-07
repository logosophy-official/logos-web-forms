from __future__ import annotations

from typing import Any, Mapping

from logos_cdi import AbstractModule, Class, Container, Group

from .form import Form


class WebFormsModule(AbstractModule):
    """Modulo CDI do logos-web-forms.

    Registra:
    - cada tipo de field como forms.field_type:<tipo> apontando apenas para a
      CLASSE (Class, sem instanciar); a criacao de instancias cabera a um factory;
    - o Group forms.field_type (lazy) para descoberta sem registro manual;
    - formularios como web.form:<nome> (instancias prontas de Form),
      agrupados por web.form (Group lazy).
    """

    def __init__(self, forms: Mapping[str, Any] | None = None,
                 field_types: Mapping[str, str] | None = None) -> None:
        self.forms = dict(forms or {})
        self.field_types = dict(field_types or {})

    def define_context(self, context: Any) -> Any:
        from .fields import BUILTIN_FIELDS
        field_types = {**BUILTIN_FIELDS, **self.field_types}
        resources: dict[str, Any] = {
            'forms.field_type': Group(r'forms\.field_type\:(?P<name>.*)', lazy=True),
            'web.form': Group(r'web\.form\:(?P<name>.*)', lazy=True),
        }
        for name, path in field_types.items():
            resources[f'forms.field_type:{name}'] = Class(path)
        for name, form in self.forms.items():
            if not isinstance(form, Form):
                raise TypeError(
                    f"web.form:{name} deve ser uma instancia de Form; "
                    "criacao via factory de field types ainda nao disponivel."
                )
            resources[f'web.form:{name}'] = form
        return context.nested(Container(resources))
