from __future__ import annotations

import json
from typing import Any, Callable, Mapping

from markupsafe import Markup
from logos_web.abstract import AbstractTemplating, AbstractTemplateModule

#: Template padrao para fields sem ``template`` de classe: os arquivos ficam
#: em ``templates/fields/`` do módulo, registrados como ``web.template_loader:forms``
#: e visíveis no Jinja2 como ``@forms:fields/<nome>``.
DEFAULT_TEMPLATE = '@forms:fields/field.html'

FORM_TEMPLATE = '@forms:fields/form.html'


class FormsTemplateModule(AbstractTemplateModule):
    """Funções de template do logos-web-forms: ``{{ modules.forms.<função>() }}``.

    Renderiza forms e fields pela engine compartilhada (``web.templating``),
    como qualquer módulo do logos-web: os templates ficam em
    ``templates/fields/`` do pacote, registrados como
    ``web.template_loader:forms`` e referenciados como ``@forms:fields/...``.
    Qualquer módulo pode sobrescrever um template registrando um
    ``web.template_loader`` que apresente o mesmo caminho namespacado.

    As funções ``render``/``render_field`` são async (o template chamador as
    aguarda com o auto-await do Jinja2); só leem metadados (spec, initial) — a
    validação permanece async no servidor (``Form.validate``) e não roda
    dentro dos templates.
    """

    def __init__(self, context: Any, templating: AbstractTemplating) -> None:
        self.context = context
        self.templating = templating

    def define_functions(self) -> Mapping[str, Callable]:
        return {
            'render': self.render,
            'render_field': self.render_field,
            'fields': self.fields,
            'initials': self.initials,
        }

    def _form(self, name: str) -> Any:
        return self.context.get(f'web.form:{name}')

    async def render(self, name: str, action: str = '', method: str = 'post',
                     template: str = None, data: Mapping[str, Any] = None) -> str:
        """Renderiza o form inteiro; com ``template``, usa outro wrapper
        (ex.: ``@meu_modulo:forms/login.html``) em vez de ``@forms:fields/form.html``.
        O template recebe ``action``, ``method`` e ``body`` (fields renderizados).

        Com ``data``, preenche os inputs com esses valores (ex.: dados postados
        ou entidade em edicao); o que nao estiver em ``data`` cai no ``initial``
        declarado na spec do field.
        """
        form = self._form(name)
        data = data or {}
        body = '\n'.join([
            '  ' + await self._render_field(
                f'{name}.{field_name}', field, data.get(field_name, field.initial))
            for field_name, field in form.fields.items()
        ])
        return await self.templating.render(template or FORM_TEMPLATE, {
            'action': action,
            'method': method,
            'body': Markup(body),
            'state': Markup(json.dumps(self._build_state(name, form, data), ensure_ascii=False)),
        })

    def _build_state(self, name: str, form: Any, data: Mapping[str, Any]) -> dict[str, Any]:
        """Estado inicial do Alpine: valores por caminho pontuado (name do input),
        desaninhados em JSON para casar com ``model.{{ name }}`` dos templates."""
        flat: dict[str, Any] = {}
        for field_name, field in form.fields.items():
            value = data.get(field_name, field.initial)
            if type(field).__name__ == 'ArrayField' and not isinstance(value, list):
                value = [] if value is None else [value]
            if value is not None:
                flat[f'{name}.{field_name}'] = value
        state: dict[str, Any] = {}
        for path, value in flat.items():
            parts = path.split('.')
            node = state
            for part in parts[:-1]:
                node = node.setdefault(part, {})
            node[parts[-1]] = value
        return state

    async def render_field(self, name: str, field_name: str, template: str = None,
                            data: Mapping[str, Any] = None) -> str:
        """Renderiza um field; com ``template``, usa o caminho dado
        (ex.: ``@meu_modulo:fields/meu_input.html``) em vez do template do tipo.
        O contexto segue o padrão: name, id, label, required, initial; com
        ``data``, o valor vem de ``data[field_name]`` (ou do ``initial``)."""
        form = self._form(name)
        field = form.fields[field_name]
        value = (data or {}).get(field_name, field.initial)
        if template is not None or getattr(field, 'template', None) is not None:
            return await self.templating.render(
                template or field.template,
                await self._field_context(field_name, field, value))
        return await self._render_field(field_name, field, value)

    async def _render_field(self, name: str, field: Any, value: Any,
                            model: str = None) -> str:
        template = getattr(field, 'template', None) or DEFAULT_TEMPLATE
        return await self.templating.render(
            template,
            await self._field_context(name, field, value, model or name),
        )

    async def _field_context(self, name: str, field: Any, value: Any,
                            model: str = None) -> dict[str, Any]:
        short_name = name.rsplit('.', 1)[-1]
        context: dict[str, Any] = {
            'name': name,
            'id': name,
            'model': model or name,
            'label': short_name.replace('_', ' ').capitalize(),
            'required': field.required,
            'initial': value,
        }
        type_name = type(field).__name__
        if type_name == 'ObjectField':
            initial = value if isinstance(value, Mapping) else {}
            context['children'] = [
                await self._render_field(f'{name}.{child_name}', child, initial.get(child_name))
                for child_name, child in field.form.fields.items()
            ]
        elif type_name == 'ArrayField':
            context['item'] = await self._render_field(
                f'{name}', field.item, None, model=f'{name}[i]')
        elif type_name == 'EnumField':
            context['choices'] = [
                {'value': str(member.value), 'label': member.name.replace('_', ' ').title()}
                for member in field.enum
            ]
            if isinstance(value, field.enum):
                context['selected'] = str(value.value)
            elif value is not None:
                context['selected'] = str(value)
        elif type_name == 'TypedObjectField':
            initial = value if isinstance(value, Mapping) else {}
            groups: list[Markup] = []
            for type_key, form in sorted(field.configurations.items()):
                payload = initial if initial.get('type') == type_key else {}
                children = '\n'.join([
                    await self._render_field(f'{name}.{child_name}', child, payload.get(child_name))
                    for child_name, child in form.fields.items()
                ])
                groups.append(Markup(f'<fieldset data-type="{type_key}" x-show="model.{name}.type == \'{type_key}\'">{children}</fieldset>'))
            context['types'] = sorted(field.configurations)
            context['selected'] = initial.get('type')
            context['groups'] = groups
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
