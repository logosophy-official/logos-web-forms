from __future__ import annotations

import asyncio
from enum import Enum

from logos_cdi.application import AbstractModule, Application
from logos_cdi.builder import ContextBuilder
from logos_web import WebModule

from logos_web_forms import WebFormsModule


class Color(Enum):
    RED = 'red'
    GREEN = 'green'
    BLUE = 'blue'


class EnumModule(AbstractModule):

    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_call('web.form:cor', 'forms.form_factory', 'create', {
                'fields': {
                    'color': {'type': 'enum', 'enum': Color, 'required': True},
                },
            })
            .build()
        )


def make_app() -> Application:
    return Application(modules=[WebModule(), WebFormsModule(), EnumModule()])


def test_field_type_enum_registered():
    assert make_app().get('forms.field_type:enum') is not None


async def test_validate_accepts_member():
    form = make_app().get('web.form:cor')
    result = await form.validate({'color': Color.RED})
    assert result.valid
    assert result.clean['color'] is Color.RED


async def test_validate_accepts_member_value():
    form = make_app().get('web.form:cor')
    result = await form.validate({'color': 'green'})
    assert result.valid
    assert result.clean['color'] is Color.GREEN


async def test_validate_accepts_member_name():
    form = make_app().get('web.form:cor')
    result = await form.validate({'color': 'BLUE'})
    assert result.valid
    assert result.clean['color'] is Color.BLUE


async def test_validate_rejects_unknown_value():
    form = make_app().get('web.form:cor')
    result = await form.validate({'color': 'yellow'})
    assert not result.valid
    assert 'Must be one of: RED, GREEN, BLUE' in result.errors['color'][0]


async def test_validate_required():
    form = make_app().get('web.form:cor')
    result = await form.validate({})
    assert not result.valid


class ListEnumModule(AbstractModule):

    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_call('web.form:tamanho', 'forms.form_factory', 'create', {
                'fields': {
                    'size': {'type': 'enum', 'enum': ['small', 'medium', 'large'], 'required': True},
                },
            })
            .add_call('web.form:pais', 'forms.form_factory', 'create', {
                'fields': {
                    'country': {
                        'type': 'enum',
                        'enum': {'us': 'United States', 'br': 'Brasil'},
                        'required': True,
                    },
                },
            })
            .build()
        )


def test_enum_from_list_renders_values():
    app = Application(modules=[WebModule(), WebFormsModule(), ListEnumModule()])
    module = app.get('web.template_module:forms')

    html = asyncio.run(module.render('tamanho'))
    assert '<option value="small">Small</option>' in html
    assert '<option value="medium">Medium</option>' in html
    assert '<option value="large">Large</option>' in html


async def test_enum_from_list_of_values():
    app = Application(modules=[WebModule(), WebFormsModule(), ListEnumModule()])
    form = app.get('web.form:tamanho')

    result = await form.validate({'size': 'medium'})
    assert result.valid
    assert result.clean['size'].value == 'medium'

    result = await form.validate({'size': 'giant'})
    assert not result.valid


async def test_enum_from_label_value_mapping():
    app = Application(modules=[WebModule(), WebFormsModule(), ListEnumModule()])
    form = app.get('web.form:pais')

    result = await form.validate({'country': 'us'})
    assert result.valid
    assert result.clean['country'].name == 'UNITED_STATES'

    result = await form.validate({'country': 'UNITED_STATES'})
    assert result.valid


def test_render_enum_from_mapping_preserves_labels():
    app = Application(modules=[WebModule(), WebFormsModule(), ListEnumModule()])
    module = app.get('web.template_module:forms')

    html = asyncio.run(module.render('pais'))
    assert '<option value="us">United States</option>' in html
    assert '<option value="br">Brasil</option>' in html


def test_render_enum_select():
    module = make_app().get('web.template_module:forms')

    html = asyncio.run(module.render('cor'))
    assert '<select id="cor.color" name="cor.color" x-model="model.cor.color" required>' in html
    assert '<option value="red">Red</option>' in html
    assert '<option value="green">Green</option>' in html
    assert '<option value="blue">Blue</option>' in html
