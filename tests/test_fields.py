from __future__ import annotations

from logos_web_forms.fields import (
    BooleanField, EmailField, FloatField, IntegerField, ObjectField, StringField,
)
from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import Email, MinLength


class TestTypedFields:
    async def test_string_field_coerces(self):
        f = StringField(required=True)
        f.name = 'x'
        value, errors = await f.validate({'x': 'abc'})
        assert value == 'abc' and errors == []

    async def test_email_field_validates_by_default(self):
        f = EmailField()
        f.name = 'x'
        _, errors = await f.validate({'x': 'nope'})
        assert errors
        value, errors = await f.validate({'x': 'user@example.com'})
        assert errors == []

    async def test_email_field_merges_extra_validators(self):
        f = EmailField(validators=[MinLength(20)])
        f.name = 'x'
        _, errors = await f.validate({'x': 'a@b.co'})
        assert len(errors) == 1

    async def test_integer_field_coerces(self):
        f = IntegerField()
        f.name = 'x'
        value, errors = await f.validate({'x': '42'})
        assert value == 42 and errors == []

    async def test_float_field_coerces(self):
        f = FloatField()
        f.name = 'x'
        value, errors = await f.validate({'x': '1.5'})
        assert value == 1.5 and errors == []

    async def test_boolean_field(self):
        f = BooleanField()
        f.name = 'x'
        value, errors = await f.validate({'x': True})
        assert value is True and errors == []


class TestObjectField:
    def _address_field(self):
        address = Form({
            'street': Field(str, required=True),
            'city': Field(str, required=True),
        })
        f = ObjectField(form=address)
        f.name = 'address'
        return f

    async def test_valid_nested(self):
        f = self._address_field()
        value, errors = await f.validate({
            'address': {'street': 'Rua A', 'city': 'Cidade B'},
        })
        assert errors == []
        assert value == {'street': 'Rua A', 'city': 'Cidade B'}

    async def test_invalid_nested_reports_prefixed_errors(self):
        f = self._address_field()
        _, errors = await f.validate({'address': {'street': 'Rua A'}})
        assert errors == ['city: Required field.']

    async def test_required_nested_missing(self):
        address = Form({'street': Field(str, required=True)})
        f = ObjectField(form=address, required=True)
        f.name = 'address'
        _, errors = await f.validate({})
        assert errors == ['Required field.']

    async def test_inside_a_form(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'address': ObjectField(form=Form({
                'city': Field(str, required=True),
            }), required=True),
        })
        ok = await form.validate({'email': 'user@example.com', 'address': {'city': 'Cidade B'}})
        assert ok.valid
        bad = await form.validate({'email': 'user@example.com', 'address': {}})
        assert not bad.valid
        assert bad.errors['address'] == ['city: Required field.']
