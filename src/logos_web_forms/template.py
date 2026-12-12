from __future__ import annotations

from pathlib import Path
from threading import Lock
from typing import Any, Callable, Mapping

from jinja2 import DictLoader, Environment, select_autoescape
from markupsafe import Markup
from logos_web.abstract import AbstractTemplateModule

#: Template usado para cada classe de field: chave = nome da classe.
FIELD_TEMPLATES: Mapping[str, str] = {
    'StringField': 'string.html',
    'EmailField': 'email.html',
    'HtmlField': 'html.html',
    'IntegerField': 'integer.html',
    'FloatField': 'float.html',
    'BooleanField': 'boolean.html',
    'ObjectField': 'object.html',
    'ArrayField': 'array.html',
    'TypedObjectField': 'typed_object.html',
}

DEFAULT_TEMPLATE = 'field.html'


def default_field_templates() -> dict[str, str]:
    """Carrega os templates empacotados de ``templates/fields/``."""
    directory = Path(__file__).parent / 'templates' / 'fields'
    return {
        path.name: path.read_text(encoding='utf-8')
        for path in sorted(directory.glob('*.html'))
    }


class FormsTemplateModule(AbstractTemplateModule):
    """Funções de template do logos-web-forms: ``{{ modules.forms.<função>() }}``.

    Resolve ``web.form:<nome>`` no contexto CDI sob demanda e renderiza o HTML
    de forms e fields. Cada tipo de field tem seu template Jinja2 em
    ``templates/fields/`` (``string.html``, ``object.html``, ...); templates
    extras ou sobrescritos entram pelo parâmetro ``templates``, no formato
    ``nome_do_arquivo -> fonte``. As funções são síncronas e só leem
    metadados (spec, initial); a validação permanece async no servidor
    (``Form.validate``) e não roda dentro dos templates.
    """

    def __init__(self, context: Any, templates: Mapping[str, str] = None) -> None:
        self.context = context
        self.templates = {**default_field_templates(), **(templates or {})}
        self.env: Environment | None = None
        self.lock = Lock()

    def define_functions(self) -> Mapping[str, Callable]:
        return {
            'render': self.render,
            'render_field': self.render_field,
            'fields': self.fields,
            'initials': self.initials,
        }

    def _form(self, name: str) -> Any:
        return self.context.get(f'web.form:{name}')

    def _environment(self) -> Environment:
        if self.env is None:
            with self.lock:
                if self.env is None:
                    self.env = Environment(
                        loader=DictLoader(self.templates),
                        autoescape=select_autoescape(default_for_string=True, default=True),
                    )
        return self.env

    def render(self, name: str, action: str = '', method: str = 'post') -> str:
        form = self._form(name)
        body = '\n'.join(
            '  ' + self._render_field(f'{name}.{field_name}', field, field.initial)
            for field_name, field in form.fields.items()
        )
        return self._environment().get_template('form.html').render(
            action=action, method=method, body=Markup(body)
        )

    def render_field(self, name: str, field_name: str) -> str:
        form = self._form(name)
        field = form.fields[field_name]
        return self._render_field(field_name, field, field.initial)

    def _render_field(self, name: str, field: Any, value: Any) -> str:
        for klass in type(field).__mro__:
            template_name = FIELD_TEMPLATES.get(klass.__name__)
            if template_name and template_name in self.templates:
                return Markup(self._environment().get_template(template_name).render(
                    **self._field_context(name, field, value)
                ))
        return Markup(self._environment().get_template(DEFAULT_TEMPLATE).render(
            **self._field_context(name, field, value)
        ))

    def _field_context(self, name: str, field: Any, value: Any) -> dict[str, Any]:
        short_name = name.rsplit('.', 1)[-1]
        context: dict[str, Any] = {
            'name': name,
            'id': name,
            'label': short_name.replace('_', ' ').capitalize(),
            'required': field.required,
            'initial': value,
        }
        type_name = type(field).__name__
        if type_name == 'ObjectField':
            initial = value if isinstance(value, Mapping) else {}
            context['children'] = [
                self._render_field(f'{name}.{child_name}', child, initial.get(child_name))
                for child_name, child in field.form.fields.items()
            ]
        elif type_name == 'ArrayField':
            item_value = value[0] if isinstance(value, (list, tuple)) and value else None
            context['item'] = self._render_field(f'{name}.0', field.item, item_value)
        elif type_name == 'TypedObjectField':
            initial = value if isinstance(value, Mapping) else {}
            context['types'] = sorted(field.configurations)
            context['selected'] = initial.get('type')
            context['groups'] = [
                Markup(f'<fieldset data-type="{type_key}">' + '\n'.join(
                    self._render_field(f'{name}.{child_name}', child, payload.get(child_name))
                    for child_name, child in form.fields.items()
                ) + '</fieldset>')
                for type_key, form in sorted(field.configurations.items())
                for payload in [initial if initial.get('type') == type_key else {}]
            ]
        return context

    def fields(self, name: str) -> Mapping[str, Mapping[str, Any]]:
        form = self._form(name)
        return {
            field_name: {
                'type': field.type.__name__ if field.type else None,
                'required': field.required,
                'initial': field.initial,
            }
            for field_name, field in form.fields.items()
        }

    def initials(self, name: str) -> Mapping[str, Any]:
        return self._form(name).initials
