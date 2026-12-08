from __future__ import annotations

from logos_cdi.application import AbstractModule, Application
from logos_cdi.container import Container
from logos_cdi.references import Call
from logos_cdi.resources import Parameter

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import MinLength


class AppModule(AbstractModule):
    def define_context(self, context):
        return context.nested(Container({
            'web.form:login': Call('forms.form_factory', 'create', {
                'fields': Parameter({
                    'email': Parameter({'type': Parameter('email'), 'required': Parameter(True)}),
                    'password': Parameter({'type': Parameter('string'), 'required': Parameter(True)}),
                }),
            }),
            'web.form:registration': Call('forms.form_factory', 'create', {
                'extends': Parameter('web.form:login'),
                'fields': Parameter({
                    'email': Parameter({'type': Parameter('email'), 'required': Parameter(True), 'validators': Parameter([{'type': 'string:email', 'configuration': {}}])}),
                    'name': Parameter({'type': Parameter('string'), 'required': Parameter(True)}),
                }),
            }),
        }))


class TestFormFactoryExtends:
    async def test_derived_form_inherits_base_fields(self):
        app = Application(modules=[WebFormsModule(), AppModule()])
        registration = app.get('web.form:registration')
        assert set(registration.fields) == {'email', 'password', 'name'}

    async def test_derived_form_validates(self):
        app = Application(modules=[WebFormsModule(), AppModule()])
        registration = app.get('web.form:registration')
        ok = await registration.validate({
            'email': 'user@example.com', 'password': 'secret123', 'name': 'Elielton',
        })
        assert ok.valid
        bad = await registration.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert set(bad.errors) == {'name'}

    async def test_derived_form_overrides_base_field(self):
        app = Application(modules=[WebFormsModule(), AppModule()])
        registration = app.get('web.form:registration')
        assert len(registration.fields['email'].validators) == 2

    async def test_base_form_stays_unchanged(self):
        app = Application(modules=[WebFormsModule(), AppModule()])
        login = app.get('web.form:login')
        assert len(login.fields['email'].validators) == 1
        assert set(login.fields) == {'email', 'password'}


class TestSharedFieldInstances:
    async def test_same_field_instance_in_two_forms(self):
        shared = Field(str, required=True, validators=[MinLength(8)])
        first = Form({'email': shared})
        second = Form({'login': shared})
        ok = await first.validate({'email': 'user@example.com'})
        assert ok.valid
        bad = await second.validate({'login': 'abc'})
        assert bad.errors == {'login': ['Must have at least 8 characters.']}
        missing = await second.validate({})
        assert missing.errors == {'login': ['Required field.']}
