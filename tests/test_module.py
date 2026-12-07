from __future__ import annotations

from logos_cdi import Application

from logos_web_forms import EmailField, Field, Form, StringField, WebFormsModule
from logos_web_forms.fields import BooleanField, FloatField, IntegerField
from logos_web_forms.validators import MinLength


class TestWebFormsModule:
    def test_registers_web_form_resources(self):
        login = Form({'password': Field(str, required=True, validators=[MinLength(8)])})
        app = Application(modules=[WebFormsModule({'login': login})])
        resolved = app.get('web.form:login')
        assert resolved is login

    def test_group_lists_forms(self):
        login = Form({'password': Field(str, required=True)})
        app = Application(modules=[WebFormsModule({'login': login})])
        group = app.get('web.form')
        assert 'login' in group
        assert group['login'] is login

    def test_field_types_resolve_to_classes(self):
        app = Application(modules=[WebFormsModule()])
        expected = {
            'string': StringField,
            'email': EmailField,
            'integer': IntegerField,
            'float': FloatField,
            'boolean': BooleanField,
        }
        for name, cls in expected.items():
            resolved = app.get(f'forms.field_type:{name}')
            assert resolved is cls, name

    def test_group_lists_field_types(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('forms.field_type')
        assert {'string', 'email', 'integer', 'float', 'boolean'} <= set(group)

    def test_no_shared_instances_between_forms(self):
        # Tipos apontam para classes; cada form cria seus proprios fields.
        app = Application(modules=[WebFormsModule()])
        email_cls = app.get('forms.field_type:email')
        f1 = email_cls()
        f1.name = 'email_login'
        f2 = email_cls()
        f2.name = 'email_signup'
        assert f1 is not f2
        assert f1.name == 'email_login' and f2.name == 'email_signup'

    def test_custom_field_type_registration(self):
        app = Application(modules=[WebFormsModule(
            field_types={'slug': 'logos_web_forms.fields.StringField'},
        )])
        assert 'slug' in app.get('forms.field_type')

    def test_declarative_spec_rejected_until_factory(self):
        import pytest
        with pytest.raises(TypeError):
            Application(modules=[WebFormsModule({'login': {'email': 'email'}})])
