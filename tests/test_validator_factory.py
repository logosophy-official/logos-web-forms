from __future__ import annotations

from logos_cdi import Application

from logos_web_forms import WebFormsModule
from logos_web_forms.validators import Email, MinLength


class TestValidatorFactory:
    def test_creates_instance_from_registered_validator(self):
        app = Application(modules=[WebFormsModule()])
        v = app.get('forms.validator_factory').create('min_length', length=8)
        assert isinstance(v, MinLength)
        assert v.length == 8

    def test_validator_not_registered_raises(self):
        import pytest
        from logos_cdi import ResourceNotFoundException
        app = Application(modules=[WebFormsModule()])
        with pytest.raises(ResourceNotFoundException):
            app.get('forms.validator_factory').create('nope')

    def test_group_lists_validators(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('forms.validator')
        assert {'min_length', 'max_length', 'range', 'email', 'regex', 'choices', 'type_of'} <= set(group)


class TestValidatorsInSpec:
    async def test_validator_by_name(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'password': {
                'type': 'string',
                'required': True,
                'validators': [{'min_length': {'length': 8}}],
            },
        })
        ok = await form.validate({'password': 'secret123'})
        assert ok.valid
        bad = await form.validate({'password': 'abc'})
        assert bad.errors['password'] == ['Must have at least 8 characters.']

    async def test_validator_by_name_without_options(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'email': {
                'type': 'string',
                'required': True,
                'validators': ['email'],
            },
        })
        ok = await form.validate({'email': 'user@example.com'})
        assert ok.valid
        bad = await form.validate({'email': 'nope'})
        assert bad.errors['email'] == ['Must be a valid e-mail address.']

    async def test_validator_instance_passes_through(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'email': {
                'type': 'string',
                'required': True,
                'validators': [Email()],
            },
        })
        bad = await form.validate({'email': 'nope'})
        assert bad.errors['email'] == ['Must be a valid e-mail address.']

    async def test_validators_on_array_item_spec(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'tags': {
                'type': 'array',
                'item': {'type': 'string', 'validators': [{'min_length': {'length': 2}}]},
            },
        })
        bad = await form.validate({'tags': ['ab', 'c']})
        assert bad.errors['tags'] == ['1: Must have at least 2 characters.']
