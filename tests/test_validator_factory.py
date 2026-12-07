from __future__ import annotations

from logos_cdi import Application

from logos_web_forms import WebFormsModule
from logos_web_forms.validators import Email, MinLength


class TestValidatorFactory:
    def test_creates_instance_from_registered_type(self):
        app = Application(modules=[WebFormsModule()])
        validator = app.get('forms.validator_factory').create('string:min_length', {'length': 3})
        assert isinstance(validator, MinLength)
        assert validator.length == 3

    def test_group_lists_validator_types(self):
        app = Application(modules=[WebFormsModule()])
        group = app.get('forms.validator_type')
        assert {'string:min_length', 'string:max_length', 'string:regex', 'string:email',
                'number:range', 'any:choices', 'any:type_of', 'any:custom'} <= set(group)


    def test_group_per_type_lists_its_validators(self):
        app = Application(modules=[WebFormsModule()])
        assert set(app.get('forms.validator_type:string')) == {'min_length', 'max_length', 'regex', 'email'}
        assert set(app.get('forms.validator_type:number')) == {'range'}
        assert set(app.get('forms.validator_type:any')) == {'choices', 'type_of', 'custom'}
    def test_type_not_registered_raises(self):
        import pytest
        from logos_cdi import ResourceNotFoundException
        app = Application(modules=[WebFormsModule()])
        with pytest.raises(ResourceNotFoundException):
            app.get('forms.validator_factory').create('string:unknown', {})


class TestValidatorSpecInFormFactory:
    async def test_validator_specs_are_expanded(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'password': {
                'type': 'string',
                'required': True,
                'validators': [
                    {'type': 'string:min_length', 'configuration': {'length': 8}},
                    {'type': 'regex', 'configuration': {'pattern': r'^[a-z]+
                ],
            },
        })
        ok = await form.validate({'password': 'secretwords'})
        assert ok.valid
        bad = await form.validate({'password': 'SHORT1'})
        assert not bad.valid
        assert set(bad.errors['password']) == {
            'Must have at least 8 characters.',
            "Must match '^[a-z]+$'.",
        }

    async def test_validator_instances_pass_through(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'email': {
                'type': 'string',
                'validators': [Email()],
            },
        })
        bad = await form.validate({'email': 'nope'})
        assert bad.errors['email'] == ['Must be a valid e-mail address.']
}},
                ],
            },
        })
        ok = await form.validate({'password': 'secretwords'})
        assert ok.valid
        bad = await form.validate({'password': 'SHORT1'})
        assert not bad.valid
        assert set(bad.errors['password']) == {
            'Must have at least 8 characters.',
            "Must match '^[a-z]+$'.",
        }

    async def test_validator_instances_pass_through(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create({
            'email': {
                'type': 'string',
                'validators': [Email()],
            },
        })
        bad = await form.validate({'email': 'nope'})
        assert bad.errors['email'] == ['Must be a valid e-mail address.']
