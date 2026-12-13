from __future__ import annotations

import asyncio
from typing import Mapping

from logos_cdi.application import AbstractModule, Application
from logos_cdi.builder import ContextBuilder
from logos_web import WebModule

from logos_web_forms import WebFormsModule


class AppModule(AbstractModule):

    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_call('web.form:login', 'forms.form_factory', 'create', {
                'fields': {
                    'email': {'type': 'email', 'required': True},
                    'password': {'type': 'string', 'required': True},
                    'newsletter': {'type': 'boolean', 'required': False, 'initial': True},
                    'bio': {'type': 'html', 'required': False},
                },
            })
            .build()
        )


class NestedModule(AbstractModule):

    def define_context(self, context):
        factory = context.get('forms.form_factory')
        address = factory.create({'street': {'type': 'string', 'required': True}})
        tags = factory.create({'tag': {'type': 'string'}})
        contact = factory.create({
            'phone': {'type': 'string'},
            'email': {'type': 'email'},
        })
        address_form = factory.create({
            'address': {'type': 'object', 'form': address, 'initial': {'street': 'Rua A'}},
        })
        tags_form = factory.create({
            'tags': {'type': 'array', 'item': tags.fields['tag']},
        })
        contact_form = factory.create({
            'contact': {'type': 'typed_object', 'configurations': {
                'personal': contact,
                'work': contact,
            }},
        })
        return (
            ContextBuilder(context)
            .add_parameter('web.form:address', address_form)
            .add_parameter('web.form:tags', tags_form)
            .add_parameter('web.form:contact', contact_form)
            .build()
        )


class StubLoader:

    def __init__(self, templates: dict[str, str]):
        self.cache = templates

    async def load(self) -> Mapping[str, str]:
        return self.cache


class OverrideModule(AbstractModule):
    """Sobrescreve o template do field string registrando outro loader `forms`."""

    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_parameter('web.template_loader:forms', StubLoader({
                'fields/string.html': '<div class="campo">{{ name }} custom</div>',
            }))
            .build()
        )


def make_app(*extra: AbstractModule) -> Application:
    return Application(modules=[WebModule(), WebFormsModule(), AppModule(), *extra])


def make_module(*extra: AbstractModule):
    return make_app(*extra).get('web.template_module:forms')


def test_forms_template_module_resolved_from_context():
    module = make_module()

    assert module.fields('login')['email'] == {'type': 'str', 'required': True, 'initial': None}
    assert module.initials('login') == {'email': None, 'password': None, 'newsletter': True, 'bio': None}


def test_render_field_text():
    html = asyncio.run(make_module().render_field('login', 'email'))

    assert '<label for="email">Email *</label>' in html
    assert 'type="email"' in html
    assert 'id="email"' in html
    assert 'name="email"' in html
    assert 'required' in html


def test_render_field_checkbox_binds_model():
    html = asyncio.run(make_module().render_field('login', 'newsletter'))

    assert 'type="checkbox"' in html
    assert 'x-model="model.newsletter"' in html


def test_render_field_html_is_textarea():
    html = asyncio.run(make_module().render_field('login', 'bio'))

    assert '<textarea' in html


def test_render_full_form():
    html = asyncio.run(make_module().render('login'))

    assert '<form action="" method="post" x-data="{ model: ' in html
    assert 'cdn.jsdelivr.net/npm/alpinejs' in html
    assert 'x-model="model.login.email"' in html
    assert 'name="login.email"' in html
    assert 'name="login.password"' in html
    assert '<button type="submit">Enviar</button>' in html
    assert '</form>' in html


def test_render_object_field_recurses_into_subform():
    html = asyncio.run(make_module(NestedModule()).render('address'))

    assert '<legend>Address</legend>' in html
    assert 'x-model="model.address.address.street"' in html
    assert '"street": "Rua A"' in html


def test_render_array_field_uses_alpine():
    html = asyncio.run(make_module(NestedModule()).render('tags'))

    assert 'data-array="tags.tags"' in html
    assert '<template x-for="(item, i) in model.tags.tags"' in html
    assert '@click="model.tags.tags.push(\'\')"' in html
    assert 'x-model="model.tags.tags[i]"' in html
    assert 'name="tags.tags"' in html


def test_render_typed_object_field_uses_alpine():
    html = asyncio.run(make_module(NestedModule()).render('contact'))

    assert '<select id="contact.contact.type" name="contact.contact.type" x-model="model.contact.contact.type">' in html
    assert '<option value="personal"' in html
    assert '<option value="work"' in html
    assert 'x-show="model.contact.contact.type == \'personal\'"' in html
    assert 'x-show="model.contact.contact.type == \'work\'"' in html
    assert 'x-model="model.contact.contact.phone"' in html


class CustomTemplatesModule(AbstractModule):

    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_parameter('web.template_loader:custom', StubLoader({
                'login_form.html': '<div class="login">{{ body }}<input type="hidden" name="csrf" value="token"></div>',
                'meu_input.html': '<input class="custom" name="{{ name }}" aria-label="{{ label }}">',
            }))
            .build()
        )


def test_render_with_custom_form_template():
    module = make_module(CustomTemplatesModule())

    html = asyncio.run(module.render('login', template='@custom:login_form.html'))
    assert html.startswith('<div class="login">')
    assert 'name="csrf"' in html
    assert 'name="login.email"' in html


def test_render_field_with_custom_template():
    module = make_module(CustomTemplatesModule())

    html = asyncio.run(module.render_field('login', 'password', template='@custom:meu_input.html'))
    assert html == '<input class="custom" name="password" aria-label="Password">'


def test_field_class_template_attribute():
    from logos_web_forms.fields import StringField

    class CustomStringField(StringField):
        template = '@custom:meu_input.html'

    class CustomFieldModule(AbstractModule):

        def define_context(self, context):
            form = context.get('forms.form_factory').create({'password': CustomStringField()})
            return ContextBuilder(context).add_parameter('web.form:custom', form).build()

    module = make_module(CustomTemplatesModule(), CustomFieldModule())

    html = asyncio.run(module.render_field('custom', 'password'))
    assert html == '<input class="custom" name="password" aria-label="Password">'


def test_loader_override_replaces_field_template():
    module = make_module(OverrideModule())

    html = asyncio.run(module.render_field('login', 'password'))
    assert html == '<div class="campo">password custom</div>'


def test_render_with_data_prefills_values():
    module = make_module()

    html = asyncio.run(module.render('login', data={
        'email': 'posted@example.com',
        'bio': 'texto preenchido',
    }))
    assert '"login": {"email": "posted@example.com"' in html
    assert '"bio": "texto preenchido"' in html
    assert 'x-model="model.login.bio"' in html


def test_render_field_with_data():
    module = make_module()

    html = asyncio.run(module.render_field('login', 'email', data={'email': 'x@y.com'}))
    assert 'x-model="model.email"' in html


def test_render_nested_object_with_data():
    html = asyncio.run(make_module(NestedModule()).render(
        'address', data={'address': {'street': 'Rua Nova'}}))

    assert '"street": "Rua Nova"' in html


def test_forms_render_via_shared_templating():
    module = make_app().get('web.template_module:forms')

    html = asyncio.run(module.render('login'))
    assert '<form' in html


def test_forms_functions_auto_awaited_in_template():
    app = make_app()
    templating = app.get('web.templating')

    class StubPageModule(AbstractModule):

        def define_context(self, context):
            return ContextBuilder(context).add_parameter(
                'web.template_loader:page', StubLoader({
                    'page.html': '{{ modules.forms.render("login") }}',
                })
            ).build()

    app = make_app(StubPageModule())
    templating = app.get('web.templating')

    html = asyncio.run(templating.render('@page:page.html', {}))
    assert 'name="login.email"' in html
    assert 'name="login.password"' in html
