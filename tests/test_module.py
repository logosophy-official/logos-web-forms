from __future__ import annotations

from logos_cdi import Application, Reference

from logos_web_forms import EmailField, Field, Form, StringField, WebFormsModule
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

    def test_builtin_field_types_registered_as_services(self):
        app = Application(modules=[WebFormsModule()])
        for name, cls in [('string', StringField), ('email', EmailField)]:
            field = app.get(f'forms.field_type:{name}')
            assert isinstance(field, cls)

    def test_field_types_are_singletons(self):
        app = Application(modules=[WebFormsModule()])
        assert app.get('forms.field_type:email') is app.get('forms.field_type:email')

    def test_group_lists_field_types(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('forms.field_type')
        assert {'string', 'email', 'integer', 'float', 'boolean'} <= set(group)

    async def test_declarative_form_with_field_references(self):
        app = Application(modules=[WebFormsModule({
            'login': {
                'email': Reference('forms.field_type:email'),
                'name': Reference('forms.field_type:string'),
            },
        })])
        form = app.get('web.form:login')
        ok = await form.validate({'email': 'user@example.com', 'name': 'Elielton'})
        assert ok.valid
        bad = await form.validate({'email': 'nope', 'name': 'Elielton'})
        assert not bad.valid
        assert 'email' in bad.errors

    def test_custom_field_type_registration(self):
        app = Application(modules=[WebFormsModule(
            field_types={'slug': 'logos_web_forms.fields.StringField'},
        )])
        assert 'slug' in app.get('forms.field_type')
