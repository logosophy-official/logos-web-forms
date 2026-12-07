from __future__ import annotations

from logos_cdi import Application

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.fields import TypedObjectField
from logos_web_forms.form import Form


class TestTypedObjectField:
    def _field(self):
        return TypedObjectField(configurations={
            'email_service': Form({
                'host': Field(str, required=True),
                'port': Field(int),
            }),
            'webhook_service': Form({
                'url': Field(str, required=True),
            }),
        })

    async def test_valid_typed_object(self):
        f = self._field()
        f.name = 'service'
        value, errors = await f.validate({
            'service': {'type': 'email_service', 'configuration': {'host': 'smtp.x', 'port': 587}},
        })
        assert errors == []
        assert value == {'type': 'email_service', 'configuration': {'host': 'smtp.x', 'port': 587}}

    async def test_unknown_type(self):
        f = self._field()
        f.name = 'service'
        _, errors = await f.validate({
            'service': {'type': 'ftp', 'configuration': {}},
        })
        assert len(errors) == 1
        assert errors[0].startswith('Unknown type:')

    async def test_invalid_configuration_reports_prefixed_errors(self):
        f = self._field()
        f.name = 'service'
        _, errors = await f.validate({
            'service': {'type': 'webhook_service', 'configuration': {}},
        })
        assert errors == ['configuration.url: Required field.']

    async def test_not_a_mapping(self):
        f = self._field()
        f.name = 'service'
        _, errors = await f.validate({'service': 'oops'})
        assert errors == ['Must be a mapping with type and configuration.']


class TestTypedObjectViaFormFactory:
    async def test_spec_with_configurations(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'service': {
                'type': 'typed_object',
                'required': True,
                'configurations': {
                    'email_service': {
                        'host': {'type': 'string', 'required': True},
                        'port': {'type': 'integer'},
                    },
                    'webhook_service': {
                        'url': {'type': 'string', 'required': True},
                    },
                },
            },
        })
        ok = await form.validate({'service': {'type': 'email_service', 'configuration': {'host': 'smtp.x'}}})
        assert ok.valid
        bad = await form.validate({'service': {'type': 'webhook_service', 'configuration': {}}})
        assert not bad.valid
        assert bad.errors['service'] == ['configuration.url: Required field.']

    async def test_unknown_type_via_factory_form(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'service': {
                'type': 'typed_object',
                'required': True,
                'configurations': {
                    'email': {'host': {'type': 'string', 'required': True}},
                },
            },
        })
        bad = await form.validate({'service': {'type': 'sms', 'configuration': {}}})
        assert bad.errors['service'][0].startswith('Unknown type:')
