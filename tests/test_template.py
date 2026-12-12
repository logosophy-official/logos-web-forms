from __future__ import annotations

import asyncio
from typing import Mapping

from logos_cdi.application import AbstractModule, Application
from logos_cdi.builder import ContextBuilder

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


def make_app(*extra: AbstractModule) -> Application:
    return Application(modules=[WebFormsModule(), AppModule(), *extra])


def make_module(*extra: AbstractModule):
    return make_app(*extra).get('web.template_module:forms')


def test_forms_template_module_resolved_from_context():
    module = make_module()

    assert module.fields('login')['email'] == {'type': 'str', 'required': True, 'initial': None}
    assert module.initials('login') == {'email': None, 'password': None, 'newsletter': True, 'bio': None}


def test_render_field_text():
    html = make_module().render_field('login', 'email')

    assert '<label for="email">Email *</label>' in html
    assert 'type="email"' in html
    assert 'id="email"' in html
    assert 'name="email"' in html
    assert 'required' in html


def test_render_field_checkbox_checked():
    html = make_module().render_field('login', 'newsletter')

    assert 'type="checkbox"' in html
    assert 'checked' in html


def test_render_field_html_is_textarea():
    html = make_module().render_field('login', 'bio')

    assert '<textarea' in html


def test_render_full_form():
    html = make_module().render('login')

    assert '<form action="" method="post">' in html
    assert 'name="login.email"' in html
    assert 'name="login.password"' in html
    assert '<button type="submit">Enviar</button>' in html
    assert '</form>' in html


def test_render_object_field_recurses_into_subform():
    html = make_module(NestedModule()).render('address')

    assert '<legend>Address</legend>' in html
    assert 'name="address.address.street"' in html
    assert 'value="Rua A"' in html


def test_render_array_field_renders_item_template():
    html = make_module(NestedModule()).render('tags')

    assert 'data-array="tags.tags"' in html
    assert 'name="tags.tags.0"' in html


def test_render_typed_object_field_renders_type_select_and_groups():
    html = make_module(NestedModule()).render('contact')

    assert 'name="contact.contact.type"' in html
    assert '<option value="personal"' in html
    assert '<option value="work"' in html
    assert '<fieldset data-type="personal">' in html
    assert '<fieldset data-type="work">' in html
    assert 'name="contact.contact.phone"' in html


def test_custom_template_overrides_field_render():
    module = make_module()
    module.templates['string.html'] = '<div class="campo">{{ name }} custom</div>'

    html = module.render_field('login', 'password')
    assert html == '<div class="campo">password custom</div>'


def test_forms_render_in_template():
    from logos_web.template import Jinja2Templating, TemplateLoader
    from logos_web_forms.template import FormsTemplateModule

    class StubLoader(TemplateLoader):

        def __init__(self, templates: dict[str, str]):
            super().__init__(loaders={})
            self.cache = templates

        async def load(self) -> Mapping[str, str]:
            return self.cache

    templating = Jinja2Templating(
        StubLoader({
            'form.html': '{{ modules.forms.render("login") }}',
        }),
        modules={'forms': FormsTemplateModule(make_app())},
    )

    html = asyncio.run(templating.render('form.html', {}))
    assert 'name="login.email"' in html
    assert 'name="login.password"' in html
