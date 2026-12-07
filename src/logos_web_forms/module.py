from __future__ import annotations

from typing import Any, Mapping

from logos_cdi import AbstractModule, Container, Group

from .form import Form


class WebFormsModule(AbstractModule):
    """Registra formularios como recursos web.form:<nome> e um Group web.form."""

    def __init__(self, forms: Mapping[str, Form]) -> None:
        self.forms = dict(forms)

    def define_context(self, context: Any) -> Any:
        resources: dict[str, Any] = {
            'web.form': Group(r'web\.form\:(?P<name>.*)', lazy=True),
        }
        for name, form in self.forms.items():
            resources[f'web.form:{name}'] = form
        return context.nested(Container(resources))
