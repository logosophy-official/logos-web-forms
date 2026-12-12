from __future__ import annotations

from logos_cdi.application import AbstractModule, Application
from logos_cdi.container import Container
from logos_cdi.references import Call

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

    async def test_html_spec_via_factory(self):
        from logos_web_forms.fields import HtmlField
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'bio': {'type': 'html', 'required': True},
        })
        assert isinstance(form.fields['bio'], HtmlField)
        ok = await form.validate({'bio': '<p>Hello <b>world</b></p>'})
        assert ok.valid
        bad = await form.validate({'bio': '<script>x</script>'})
        assert not bad.valid
        assert 'script' in bad.errors['bio'][0]

    async def test_html_spec_with_custom_allowed_tags(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'bio': {
                'type': 'html',
                'allowed': ['b', 'i'],
            },
        })
        bad = await form.validate({'bio': '<p>x</p>'})
        assert not bad.valid
        ok = await form.validate({'bio': '<b>x</b>'})
        assert ok.valid

    def test_spec_accepts_initial_value(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'country': {'type': 'string', 'initial': 'BR'},
        })
        assert form.fields['country'].initial == 'BR'

    def test_spec_not_mapping_raises_descriptive_error(self):
        import pytest
        factory = self._app().get('forms.form_factory')
        with pytest.raises(TypeError, match='Field spec must be a mapping'):
            factory.create({'x': 'not-a-spec'})

    def test_spec_missing_type_raises_descriptive_error(self):
        import pytest
        factory = self._app().get('forms.form_factory')
        with pytest.raises(KeyError, match='missing required key "type"'):
            factory.create({'x': {'required': True}})

    def test_validator_spec_missing_type_raises_descriptive_error(self):
        import pytest
        factory = self._app().get('forms.form_factory')
        with pytest.raises(KeyError, match='Validator spec missing required key "type"'):
            factory.create({'x': {'type': 'string', 'validators': [{'configuration': {}}]}})

    def test_validator_spec_without_configuration_defaults_to_empty(self):
        factory = self._app().get('forms.form_factory')
        form = factory.create({
            'x': {'type': 'string', 'validators': [{'type': 'any:choices', 'configuration': {'choices': ['a']}}]},
        })
        assert len(form.fields['x'].validators) == 1


class TestDeclarativeFormViaContainer:
    async def test_web_form_via_call_to_form_factory(self):

        class UserModule(AbstractModule):
            def define_context(self, context):
                return context.nested(Container({
                    'web.form:login': Call('forms.form_factory', 'create', {
                        'fields': {
                            'email': {'type': 'email', 'required': True},
                            'password': {'type': 'string', 'required': True, 'validators': [MinLength(8)]},
                        },
                    }),
                }))

        app = Application(modules=[WebFormsModule(), UserModule()])
        form = app.get('web.form:login')
        assert isinstance(form, Form)
        ok = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert ok.valid
