from __future__ import annotations

from logos_cdi.application import AbstractModule, Application
from logos_cdi.container import Container
from logos_cdi.references import Reference

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.fields import (
    ArrayField, BooleanField, EmailField, FloatField, HtmlField, IntegerField,
    ObjectField, StringField,
)
from logos_web_forms.form import Form
from logos_web_forms.validators import MinLength


class UserModule(AbstractModule):
    """Modulo do usuario: declara seus forms como recursos CDI comuns."""

    def define_context(self, context):
        login = Form({
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        return context.nested(Container({
            'web.form:login': login,
        }))


class TestWebFormsModule:
    def test_field_types_resolve_to_classes(self):
        app = Application(modules=[WebFormsModule()])
        expected = {
            'string': StringField,
            'email': EmailField,
            'html': HtmlField,
            'integer': IntegerField,
            'float': FloatField,
            'boolean': BooleanField,
            'object': ObjectField,
            'array': ArrayField,
        }
        for name, cls in expected.items():
            assert app.get(f'forms.field_type:{name}') is cls

    def test_module_registers_no_forms(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('web.form')
        assert dict(group) == {}

    def test_group_lists_field_types(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('forms.field_type')
        assert set(group) == {'string', 'email', 'html', 'integer', 'float', 'boolean', 'object', 'array', 'typed_object', 'enum'}

    def test_user_declared_form_is_discovered(self):
        app = Application(modules=[WebFormsModule(), UserModule()])
        resolved = app.get('web.form:login')
        assert isinstance(resolved, Form)
        assert set(app.get('web.form')) == {'login'}

    def test_lazy_group_lists_references_not_resolved_instances(self):
        app = Application(modules=[WebFormsModule(), UserModule()])
        group = app.get('web.form')
        assert set(group) == {'login'}
        assert isinstance(group['login'], Reference)

    def test_validator_shortcuts_include_all_validators(self):
        app = Application(modules=[WebFormsModule()])
        assert set(app.get('forms.validator')) == {
            'min_length', 'max_length', 'range', 'email', 'regex',
            'choices', 'type_of', 'custom', 'allowed_tags',
        }

    def test_validator_factory_registered_once(self):
        app = Application(modules=[WebFormsModule()])
        from logos_web_forms.factory import ValidatorFactory
        assert isinstance(app.get('forms.validator_factory'), ValidatorFactory)

    async def test_user_form_validates(self):
        app = Application(modules=[WebFormsModule(), UserModule()])
        form = app.get('web.form:login')
        ok = await form.validate({'password': 'secret123'})
        assert ok.valid
        bad = await form.validate({'password': 'abc'})
        assert not bad.valid
