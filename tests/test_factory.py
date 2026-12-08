from __future__ import annotations

from logos_cdi.application import AbstractModule, Application
from logos_cdi.container import Container
from logos_cdi.references import Call
from logos_cdi.resources import Parameter

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.fields import EmailField, ObjectField
from logos_web_forms.form import Form
from logos_web_forms.validators import MinLength


class TestFieldFactory:
    def test_creates_instance_from_registered_type(self):
        app = Application(modules=[WebFormsModule()])
        field = app.get('forms.field_factory').create('email', required=True)
        assert isinstance(field, EmailField)
        assert field.required is True

    def test_type_not_registered_raises(self):
        import pytest
        from logos_cdi.error import ResourceNotFoundException
        app = Application(modules=[WebFormsModule()])
        with pytest.raises(ResourceNotFoundException):
            app.get('forms.field_factory').create('unknown')


class TestFormFactory:
    def _app(self):
        return Application(modules=[WebFormsModule()])

    def test_creates_form_from_spec(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'email': {'type': 'email', 'required': True},
            'password': {'type': 'string', 'required': True, 'validators': [MinLength(8)]},
        })
        assert isinstance(form, Form)
        assert set(form.fields) == {'email', 'password'}

    async def test_generated_form_validates(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'email': {'type': 'email', 'required': True},
            'password': {'type': 'string', 'required': True, 'validators': [MinLength(8)]},
        })
        ok = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert ok.valid
        bad = await form.validate({'email': 'nope', 'password': 'abc'})
        assert not bad.valid
        assert set(bad.errors) == {'email', 'password'}

    async def test_nested_object_spec(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'email': {'type': 'email', 'required': True},
            'address': {
                'type': 'object',
                'required': True,
                'form': {
                    'street': {'type': 'string', 'required': True},
                    'city': {'type': 'string', 'required': True},
                },
            },
        })
        field = form.fields['address']
        assert isinstance(field, ObjectField)
        ok = await form.validate({
            'email': 'user@example.com',
            'address': {'street': 'Rua A', 'city': 'Cidade B'},
        })
        assert ok.valid
        bad = await form.validate({'email': 'user@example.com', 'address': {'street': 'Rua A'}})
        assert not bad.valid
        assert bad.errors['address'] == ['city: Required field.']

    async def test_nested_array_spec(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'tags': {
                'type': 'array',
                'required': True,
                'item': {'type': 'string', 'validators': [MinLength(2)]},
            },
        })
        ok = await form.validate({'tags': ['ab', 'cd']})
        assert ok.valid
        bad = await form.validate({'tags': ['ab', 'c']})
        assert bad.errors['tags'] == ['1: Must have at least 2 characters.']

    def test_field_instance_passes_through(self):
        factory = self._app().get('forms.form_factory')
        custom = Field(str, required=True)
        form = factory.create({'x': custom})
        assert form.fields['x'] is custom


class TestDeclarativeFormViaContainer:
    async def test_web_form_via_call_to_form_factory(self):

        class UserModule(AbstractModule):
            def define_context(self, context):
                return context.nested(Container({
                    'web.form:login': Call('forms.form_factory', 'create', {
                        'fields': Parameter({
                            'email': Parameter({'type': Parameter('email'), 'required': Parameter(True)}),
                            'password': Parameter({'type': Parameter('string'), 'required': Parameter(True), 'validators': Parameter([MinLength(8)])}),
                        }),
                    }),
                }))

        app = Application(modules=[WebFormsModule(), UserModule()])
        form = app.get('web.form:login')
        assert isinstance(form, Form)
        ok = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert ok.valid
