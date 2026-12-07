from __future__ import annotations

from logos_cdi import AbstractModule, Application, Container

from logos_web_forms import (
    BUILTIN_FIELDS,
    EmailField,
    Field,
    FloatField,
    Form,
    IntegerField,
    StringField,
    BooleanField,
    WebFormsModule,
)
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
    def test_registers_only_builtin_field_types_as_classes(self):
        app = Application(modules=[WebFormsModule()])
        expected = {
            'string': StringField,
            'email': EmailField,
            'integer': IntegerField,
            'float': FloatField,
            'boolean': BooleanField,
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
        assert set(group) == set(BUILTIN_FIELDS)

    def test_user_declared_form_is_discovered(self):
        app = Application(modules=[WebFormsModule(), UserModule()])
        assert app.get('web.form:login') is app.get('web.form').get('login')
        resolved = app.get('web.form:login')
        assert isinstance(resolved, Form)

    async def test_user_form_validates(self):
        app = Application(modules=[WebFormsModule(), UserModule()])
        form = app.get('web.form:login')
        ok = await form.validate({'password': 'secret123'})
        assert ok.valid
        bad = await form.validate({'password': 'abc'})
        assert not bad.valid
